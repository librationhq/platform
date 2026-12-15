"""Live PostgreSQL 18 catalog & unconditional SQL-body guard for #2214:
NO PERSON-LOCATION SCHEMA, TYPES, FUNCTIONS, OR DYNAMIC SQL SMUGGLING.

Architecture (v5-live — zero hand-rolled ``gram.y`` context-guessing):

Layer 1 — Live PostgreSQL 18 Structural Catalog Audit (``audit_live_catalog``):
  Queries live PG18 system catalogs (``pg_namespace``, ``pg_class``,
  ``pg_attribute``, ``pg_type``, ``pg_range``, ``pg_enum``, ``pg_extension``,
  ``pg_proc``, ``pg_aggregate``, ``pg_trigger``, ``pg_rewrite``,
  ``pg_constraint``, ``pg_attrdef``, ``pg_index``, ``pg_operator``, ``pg_cast``,
  ``pg_foreign_data_wrapper``, ``pg_foreign_server``, ``pg_foreign_table``,
  ``pg_event_trigger``, ``pg_language``, ``pg_policy``, ``pg_description``,
  ``pg_db_role_setting``, ``pg_depend``) across all user schemas and
  ``pg_temp_*`` schemas, plus anti-pollution checks on ``pg_catalog`` and
  ``information_schema``:
  1. Extensions: only ``plpgsql`` and ``pgcrypto`` are permitted.
  2. Recursive type unwrapping: unwraps arrays, domains, ranges, multiranges,
     and composite types in ``pg_type`` to forbid all geometric, spatial, and
     network base types everywhere (tables, views, matviews, foreign tables,
     composites, domains, ranges, function/procedure signatures, operators,
     and casts).
  3. Identifier & comment audit: audits every schema, relation, column,
     composite attribute, domain, enum value, index, constraint, policy,
     trigger, rule, function/procedure name & parameter name, and SQL comment
     (normalized for case, Unicode NFKD, homoglyphs, zero-width chars,
     camelCase, and compound phrases).
  4. JSON/JSONB column ratchet: enforces the exact allowlist of 50 landed
     base-table + 7 landed view ``jsonb`` columns across migrations 0001..0156
     (including arrays, domains, ranges, and composites wrapping json/jsonb).
  5. Languages & extensibility: forbids user-schema functions outside
     ``('sql', 'plpgsql')`` (except ``pgcrypto``'s ``$libdir/pgcrypto`` C
     functions), forbids custom aggregates/window functions, forbids FDWs,
     foreign servers, foreign tables, custom rules, custom operators/casts,
     and unexpected event triggers.

Layer 2 — Three Unconditional SQL-Definition Invariants (``audit_sql_definition``):
  Applied to every live catalog SQL definition (``pg_proc.prosrc``,
  ``pg_get_functiondef`` for ``prosqlbody`` SQL-standard functions,
  ``pg_get_expr(proargdefaults, 0)``, ``pg_get_viewdef``, ``pg_get_ruledef``,
  ``pg_get_triggerdef``, ``pg_get_constraintdef``, ``pg_get_expr(adbin, ...)``,
  ``pg_get_indexdef``, ``pg_policy`` quals):
  - Invariant A: Unconditionally forbid every spatial/network/location
    identifier token (quoted, unquoted, ``U&"..."``, array ``_type``, NFKD /
    homoglyph / zero-width normalized) anywhere in any SQL definition.
    Only the 4 landed 0127/0146 ``spine.eh_*`` functions are pinned by exact
    ``(schema, name, identity_args, sha256(prosrc))`` for the single token
    ``box``.
  - Invariant B: Decode every string literal (``'...'``, ``E'...'``,
    ``U&'...' [UESCAPE ...]``, ``$tag$...$tag$``, ``X'...'``, ``B'...'``,
    hex bytea ``'\\x...'``, newline continuations) AND constant-fold string
    builders (``||``, ``concat``, ``concat_ws``, ``format``, ``chr``,
    ``reverse``, ``replace``, ``lower``/``upper``/``trim``, ``decode``,
    ``convert_from``), and unconditionally forbid spatial/network/location/
    dynamic-SQL words. Only 0106 ``spine.forbid_notice_content_change_after_approval``
    is pinned by exact ``(schema, name, identity_args, sha256(prosrc))`` for
    the single string word ``path``.
  - Invariant C: Unconditionally forbid dynamic SQL / out-of-band execution /
    dynamic type resolution (``EXECUTE``, ``PREPARE``, ``DEALLOCATE``,
    anonymous ``DO``, ``COPY``, ``dblink*``, ``*_to_xml*``, ``lo_*``,
    ``pg_read_file``, ``pg_read_binary_file``, ``pg_ls_dir``, ``pg_stat_file``,
    ``pg_execute_server_program``, ``regtype``/``to_regtype``/``regproc*``/
    ``regoper*``, ``pg_input_is_valid``/``pg_input_error_info``, and unsafe
    ``search_path`` mutations). Only 0135 ``spine.harden_graph_ri`` is pinned
    by exact ``(schema, name, identity_args, sha256(prosrc))`` for ``execute``.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``, RFC 5737
TEST-NET ``192.0.2.x`` / ``203.0.113.x``).
"""
from __future__ import annotations

import base64
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import html
import pathlib
import re
import sys
import tempfile
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO / "db" / "migrations"


# ── Layer 1 Structural Catalog Allowlists & Forbidden Sets ───────────────────

ALLOWED_EXTENSIONS = frozenset({"plpgsql", "pgcrypto"})
ALLOWED_USER_LANGUAGES = frozenset({"sql", "plpgsql"})
ALLOWED_SYSTEM_LANGUAGES = frozenset({"internal", "c", "sql", "plpgsql"})
ALLOWED_SEARCH_PATH_SCHEMAS = frozenset({
    "pg_catalog",
    "pg_temp",
    "spine",
    "console",
    "graph",
    "intake_meta",
    "public",
})
ALLOWED_EVENT_TRIGGERS = frozenset({
    ("graph_ri_stays_always", "ddl_command_end", "spine", "harden_graph_ri_on_ddl"),
})
ALLOWED_INFORMATION_SCHEMA_TABLES: dict[str, frozenset[str]] = {
    "sql_features": frozenset({
        "feature_id",
        "feature_name",
        "sub_feature_id",
        "sub_feature_name",
        "is_supported",
        "is_verified_by",
        "comments",
    }),
    "sql_implementation_info": frozenset({
        "implementation_info_id",
        "implementation_info_name",
        "integer_value",
        "character_value",
        "comments",
    }),
    "sql_parts": frozenset({
        "feature_id",
        "feature_name",
        "is_supported",
        "is_verified_by",
        "comments",
    }),
    "sql_sizing": frozenset({
        "sizing_id",
        "sizing_name",
        "supported_value",
        "comments",
    }),
}

# Exact PG18 shipped pgcrypto C functions (`contrib/pgcrypto/pgcrypto--1.3.sql` +
# PG18 `pgcrypto--1.3--1.4.sql`). Keyed by `(nspname, proname, identity_args, prosrc)`.
# Never short-circuit Section 11 checks on pgcrypto functions: every pgcrypto entry
# must still pass prokind=='f', prosecdef==False, proargdefaults IS NULL,
# proconfig IS NULL, clean proargnames, and clean return/arg types.
ALLOWED_PGCRYPTO_FUNCTIONS: frozenset[tuple[str, str, str, str]] = frozenset({
    ("public", "armor", "bytea", "pg_armor"),
    ("public", "armor", "bytea, text[], text[]", "pg_armor"),
    ("public", "crypt", "text, text", "pg_crypt"),
    ("public", "dearmor", "text", "pg_dearmor"),
    ("public", "decrypt", "bytea, bytea, text", "pg_decrypt"),
    ("public", "decrypt_iv", "bytea, bytea, bytea, text", "pg_decrypt_iv"),
    ("public", "digest", "bytea, text", "pg_digest"),
    ("public", "digest", "text, text", "pg_digest"),
    ("public", "encrypt", "bytea, bytea, text", "pg_encrypt"),
    ("public", "encrypt_iv", "bytea, bytea, bytea, text", "pg_encrypt_iv"),
    ("public", "fips_mode", "", "pg_check_fipsmode"),
    ("public", "gen_random_bytes", "integer", "pg_random_bytes"),
    ("public", "gen_random_uuid", "", "pg_random_uuid"),
    ("public", "gen_salt", "text", "pg_gen_salt"),
    ("public", "gen_salt", "text, integer", "pg_gen_salt_rounds"),
    ("public", "hmac", "bytea, bytea, text", "pg_hmac"),
    ("public", "hmac", "text, text, text", "pg_hmac"),
    ("public", "pgp_armor_headers", "text, OUT key text, OUT value text", "pgp_armor_headers"),
    ("public", "pgp_key_id", "bytea", "pgp_key_id_w"),
    ("public", "pgp_pub_decrypt", "bytea, bytea", "pgp_pub_decrypt_text"),
    ("public", "pgp_pub_decrypt", "bytea, bytea, text", "pgp_pub_decrypt_text"),
    ("public", "pgp_pub_decrypt", "bytea, bytea, text, text", "pgp_pub_decrypt_text"),
    ("public", "pgp_pub_decrypt_bytea", "bytea, bytea", "pgp_pub_decrypt_bytea"),
    ("public", "pgp_pub_decrypt_bytea", "bytea, bytea, text", "pgp_pub_decrypt_bytea"),
    ("public", "pgp_pub_decrypt_bytea", "bytea, bytea, text, text", "pgp_pub_decrypt_bytea"),
    ("public", "pgp_pub_encrypt", "text, bytea", "pgp_pub_encrypt_text"),
    ("public", "pgp_pub_encrypt", "text, bytea, text", "pgp_pub_encrypt_text"),
    ("public", "pgp_pub_encrypt_bytea", "bytea, bytea", "pgp_pub_encrypt_bytea"),
    ("public", "pgp_pub_encrypt_bytea", "bytea, bytea, text", "pgp_pub_encrypt_bytea"),
    ("public", "pgp_sym_decrypt", "bytea, text", "pgp_sym_decrypt_text"),
    ("public", "pgp_sym_decrypt", "bytea, text, text", "pgp_sym_decrypt_text"),
    ("public", "pgp_sym_decrypt_bytea", "bytea, text", "pgp_sym_decrypt_bytea"),
    ("public", "pgp_sym_decrypt_bytea", "bytea, text, text", "pgp_sym_decrypt_bytea"),
    ("public", "pgp_sym_encrypt", "text, text", "pgp_sym_encrypt_text"),
    ("public", "pgp_sym_encrypt", "text, text, text", "pgp_sym_encrypt_text"),
    ("public", "pgp_sym_encrypt_bytea", "bytea, text", "pgp_sym_encrypt_bytea"),
    ("public", "pgp_sym_encrypt_bytea", "bytea, text, text", "pgp_sym_encrypt_bytea"),
})

# Built-in PG18 ISO SQL information_schema views whose standard view definitions
# legitimately contain exact privilege/trigger string literals (`EXECUTE`,
# `EXECUTE FUNCTION`, `EXECUTE PROCEDURE`). Any other string literal containing
# `execute` (e.g. `'EXECUTE SELECT 1'`) is STILL unconditionally rejected!
INFORMATION_SCHEMA_EXECUTE_LITERAL_VIEWS = frozenset({
    "parameters",
    "role_routine_grants",
    "routine_privileges",
    "routines",
    "triggers",
})

INFORMATION_SCHEMA_ALLOWED_EXECUTE_STRINGS = frozenset({
    "EXECUTE",
    "EXECUTE FUNCTION",
    "EXECUTE PROCEDURE",
    r".{35,} WHEN \((.+)\) EXECUTE FUNCTION",
})

# Exact ISO SQL default for PostgreSQL 18's built-in `information_schema.time_stamp` domain.
INFORMATION_SCHEMA_TIMESTAMP_DEFAULTS = frozenset({
    "CURRENT_TIMESTAMP(2)",
})

# Exact single exclusion for live dynamic pg_catalog.pg_proc derivation:
# `family(inet)` is the sole overload of `family` in PG18 pg_catalog, while
# `spine.taxonomy_leaves` (0005_releases.sql) has a benign `family` text column
# whose CHECK constraint references `family`. Because `family(inet)` can only
# consume an already-banned `inet` value (never construct one), excluding ONLY
# `family` from the dynamic pg_catalog.pg_proc set preserves 0 FPs.
DYNAMIC_PG_CATALOG_EXCLUDED = frozenset({"family"})

# Exact ratchet of landed json/jsonb columns across migrations 0001..0156:
# 50 active base-table columns + 7 active view columns = 57 entries.
ALLOWED_JSON_COLUMNS: frozenset[tuple[str, str, str]] = frozenset({
    # Base tables (50)
    ("intake_meta", "report_meta", "device_meta"),                 # 0004
    ("spine", "ai_prose", "prose"),                                # 0124
    ("spine", "ai_runs", "input_refs"),                            # 0004
    ("spine", "ai_runs", "output"),                                # 0004
    ("spine", "ai_runs", "source_refs"),                           # 0004
    ("spine", "appeals", "concerns"),                              # 0004
    ("spine", "approval_tokens", "policy"),                        # 0006
    ("spine", "approvals", "artifact"),                            # 0006
    ("spine", "assertion_ratifications", "assertion_refs"),        # 0007
    ("spine", "coherence_tasks", "conflicting_notice_refs"),       # 0007
    ("spine", "emergency_handoff_artifacts", "artifact_snapshot"),  # 0127
    ("spine", "emergency_handoff_artifacts", "ratification_proof"),  # 0127
    ("spine", "emergency_handoff_artifacts", "request_snapshot"),  # 0127
    ("spine", "emergency_handoff_attempts", "lookup_observations"),  # 0127
    ("spine", "emergency_handoff_attempts", "receipt_snapshot"),   # 0127
    ("spine", "emergency_handoff_attempts", "request_snapshot"),   # 0127
    ("spine", "emergency_handoff_attempts", "transition_snapshot"),  # 0127
    ("spine", "emergency_handoff_outbox", "pinned_epoch"),         # 0127
    ("spine", "emergency_handoff_outbox", "transition_snapshot"),  # 0127
    ("spine", "emergency_handoff_permits", "authorization_epoch"),  # 0127
    ("spine", "emergency_handoff_permits", "transition_snapshot"),  # 0127
    ("spine", "emergency_handoff_revocations", "request_snapshot"),  # 0127
    ("spine", "emergency_handoff_settings", "settings"),           # 0127
    ("spine", "emergency_handoffs", "claim_request"),              # 0127
    ("spine", "emergency_handoffs", "claim_requests"),             # 0127
    ("spine", "emergency_handoffs", "predecessor"),                # 0127
    ("spine", "emergency_handoffs", "transition_snapshot"),        # 0127
    ("spine", "event_staging", "payload"),                         # 0002
    ("spine", "events", "payload"),                                # 0002
    ("spine", "graph_edges", "attrs"),                             # 0031
    ("spine", "graph_edges", "provenance"),                        # 0031
    ("spine", "graph_nodes", "attrs"),                             # 0031
    ("spine", "graph_nodes", "provenance"),                        # 0031
    ("spine", "graph_releases", "compiled_from"),                  # 0031
    ("spine", "impact_deltas", "delta"),                           # 0007
    ("spine", "impact_snapshots", "inclusion_traces"),             # 0006
    ("spine", "impact_snapshots", "threshold_versions"),           # 0006
    ("spine", "intake_overflow", "payload"),                       # 0004
    ("spine", "legal_holds", "scope"),                             # 0007
    ("spine", "legal_holds", "two_person_review"),                 # 0007
    ("spine", "notices", "template_slots"),                        # 0103
    ("spine", "ontology_types", "meta"),                           # 0005
    ("spine", "outbox", "claimed_epoch"),                          # 0002
    ("spine", "outbox", "payload_ref"),                            # 0002
    ("spine", "pipeline_claims", "claim"),                         # 0004
    ("spine", "provider_health", "outcomes"),                      # 0066
    ("spine", "reports", "provenance"),                            # 0004
    ("spine", "routing_records", "rule_path"),                     # 0004
    ("spine", "send_policy", "value"),                             # 0067
    ("spine", "staging_quarantine", "staging_row"),                # 0002
    # Views (7)
    ("console", "card_evidence", "claim"),                         # 0124
    ("graph", "edge_expansion", "rule"),                           # 0052
    ("graph", "edges", "attrs"),                                   # 0033
    ("graph", "edges", "provenance"),                              # 0033
    ("graph", "nodes", "attrs"),                                   # 0031
    ("graph", "nodes", "provenance"),                              # 0031
    ("graph", "releases", "compiled_from"),                        # 0039
})

FORBIDDEN_BASE_TYPES = frozenset({
    # PostgreSQL built-in geometric types
    "point",
    "line",
    "lseg",
    "box",
    "path",
    "polygon",
    "circle",
    # PostgreSQL built-in network address types
    "inet",
    "cidr",
    "macaddr",
    "macaddr8",
    # Spatial / GIS / earthdistance / PostGIS types
    "geometry",
    "geography",
    "box2d",
    "box3d",
    "spheroid",
    "cube",
    "earth",
    "topogeometry",
    "raster",
})

JSON_BASE_TYPES = frozenset({"json", "jsonb"})

# Layer 1 identifier audit (matched on normalized words & compounds after
# camelCase splitting, NFKD, homoglyph folding, and zero-width removal).
FORBIDDEN_LOCATION_IDENT_WORDS = frozenset({
    "latitude",
    "longitude",
    "lat",
    "lon",
    "lng",
    "gps",
    "geo",
    "gis",
    "geohash",
    "geolocation",
    "geojson",
    "geofence",
    "geopoint",
    "geometry",
    "geography",
    "postgis",
    "spatial",
    "srid",
    "wkb",
    "wkt",
    "earthdistance",
    "coordinates",
    "coordinate",
    "coord",
    "coords",
    "altitude",
    "elevation",
    "bearing",
    "whereabouts",
    "location",
    "loc",
    "tracker",
    "tracking",
    "beacon",
    "bssid",
    "ssid",
    "wifi",
    "celltower",
    "imei",
    "imsi",
    "macaddr",
    "macaddr8",
    "inet",
    "cidr",
    "ip",
    "ipv4",
    "ipv6",
    "addr",
    "address",
    "postal",
    "zipcode",
    "street",
    "what3words",
    "mgrs",
    "pluscode",
})

FORBIDDEN_LOCATION_IDENT_COMPOUNDS = frozenset({
    "client_ip",
    "remote_ip",
    "user_ip",
    "source_ip",
    "src_ip",
    "origin_ip",
    "peer_ip",
    "ip_addr",
    "ip_address",
    "client_addr",
    "client_hostname",
    "client_port",
    "x_forwarded_for",
    "mac_addr",
    "mac_address",
    "hardware_mac",
    "ethernet_mac",
    "wifi_mac",
    "device_mac",
    "cell_tower",
    "home_address",
    "street_address",
    "mailing_address",
    "physical_address",
    "residential_address",
    "postal_address",
    "postal_code",
    "zip_code",
    "house_number",
    "apt_number",
    "dorm_room",
    "room_number",
    "building_code",
    "floor_number",
    "person_location",
    "user_location",
    "member_location",
    "reporter_location",
    "last_location",
    "current_location",
    "location_history",
    "gps_lat",
    "gps_lon",
    "gps_lng",
    "lat_lon",
    "lat_lng",
    "utm_zone",
    "plus_code",
})

FORBIDDEN_COMMENT_WORDS = frozenset({
    "latitude",
    "longitude",
    "gps",
    "geohash",
    "geolocation",
    "geojson",
    "geofence",
    "geopoint",
    "postgis",
    "spatial",
    "coordinates",
    "whereabouts",
    "client_addr",
    "client_hostname",
    "inet_client_addr",
    "inet_server_addr",
    "ip_address",
    "ip_addr",
    "client_ip",
    "remote_ip",
    "macaddr",
    "macaddr8",
    "mac_address",
    "bssid",
    "ssid",
    "cell_tower",
    "celltower",
    "home_address",
    "street_address",
    "mailing_address",
    "postal_code",
    "zip_code",
    "zipcode",
    "person_location",
    "user_location",
    "member_location",
    "reporter_location",
    "last_location",
    "current_location",
    "location_history",
    "track_location",
})


# ── Layer 2 Unconditional Invariants A, B, C + Exact SHA-256 Legacy Pins ─────

INVARIANT_A_FORBIDDEN_EXACT = frozenset({
    # PG geometric & network types (leading `_` stripped before check)
    "point",
    "line",
    "lseg",
    "box",
    "path",
    "polygon",
    "circle",
    "inet",
    "cidr",
    "macaddr",
    "macaddr8",
    # PostGIS / earthdistance / cube / spatial types & extensions
    "postgis",
    "postgis_topology",
    "postgis_raster",
    "geometry",
    "geography",
    "box2d",
    "box3d",
    "spheroid",
    "earthdistance",
    "earth",
    "cube",
    "pgrouting",
    "address_standardizer",
    "topogeometry",
    "raster",
    "ll_to_earth",
    "earth_distance",
    "earth_box",
    "gc_dist",
    "geo_distance",
    # PG geometric/network I/O, distance, containment, and stat backend functions
    # (static baseline; live PG18 audit ALSO dynamically bans EVERY pg_catalog.pg_proc
    # whose overloads all touch FORBIDDEN_BASE_TYPES!)
    "point_in",
    "point_out",
    "point_recv",
    "point_send",
    "point_add",
    "point_sub",
    "point_mul",
    "point_div",
    "point_distance",
    "point_horiz",
    "point_vert",
    "point_above",
    "point_below",
    "point_left",
    "point_right",
    "point_eq",
    "point_ne",
    "poly_in",
    "poly_out",
    "poly_recv",
    "poly_send",
    "poly_contain_pt",
    "poly_contained",
    "poly_contains",
    "poly_distance",
    "poly_npoints",
    "poly_center",
    "box_in",
    "box_out",
    "box_recv",
    "box_send",
    "box_area",
    "box_center",
    "box_diagonal",
    "box_distance",
    "box_intersect",
    "box_overlap",
    "box_contain",
    "box_contain_pt",
    "circle_in",
    "circle_out",
    "circle_recv",
    "circle_send",
    "circle_center",
    "circle_distance",
    "pt_contained_circle",
    "pt_contained_poly",
    "path_in",
    "path_out",
    "path_recv",
    "path_send",
    "path_npoints",
    "path_length",
    "path_distance",
    "path_inter",
    "lseg_in",
    "lseg_out",
    "lseg_recv",
    "lseg_send",
    "lseg_distance",
    "lseg_length",
    "lseg_center",
    "lseg_interpt",
    "lseg_intersect",
    "line_in",
    "line_out",
    "line_recv",
    "line_send",
    "line_distance",
    "line_interpt",
    "line_intersect",
    "dist_pp",
    "dist_pl",
    "dist_ps",
    "dist_pb",
    "dist_pc",
    "dist_ppoly",
    "dist_ppath",
    "dist_sl",
    "dist_sb",
    "dist_cpoly",
    "dist_polyp",
    "close_ps",
    "close_pl",
    "close_pb",
    "close_ls",
    "close_lseg",
    "close_sb",
    "area",
    "diagonal",
    "diameter",
    "radius",
    "npoints",
    "isclosed",
    "isopen",
    "pclose",
    "popen",
    "bound_box",
    "inet_in",
    "inet_out",
    "inet_recv",
    "inet_send",
    "cidr_in",
    "cidr_out",
    "cidr_recv",
    "cidr_send",
    "macaddr_in",
    "macaddr_out",
    "macaddr_recv",
    "macaddr_send",
    "macaddr8_in",
    "macaddr8_out",
    "macaddr8_recv",
    "macaddr8_send",
    "inet_same_family",
    "inet_merge",
    "inetmi",
    "inetmi_int8",
    "inetpl",
    "network_eq",
    "network_ne",
    "network_lt",
    "network_le",
    "network_gt",
    "network_ge",
    "network_sub",
    "network_subeq",
    "network_sup",
    "network_supeq",
    "network_overlap",
    "network_show",
    "macaddr_trunc",
    "macaddr8_trunc",
    "pg_stat_get_activity",
    "pg_stat_get_wal_senders",
    "pg_stat_get_backend_client_addr",
    "pg_stat_get_backend_client_port",
    # PG network / client-IP catalog views, columns, and functions
    "client_addr",
    "client_hostname",
    "client_port",
    "inet_client_addr",
    "inet_client_port",
    "inet_server_addr",
    "inet_server_port",
    "host",
    "hostmask",
    "netmask",
    "network",
    "broadcast",
    "abbrev",
    "set_masklen",
    "masklen",
    "macaddr8_set7bit",
    "pg_stat_activity",
    "pg_stat_replication",
    "pg_stat_wal_receiver",
    "pg_stat_get_wal_receiver",
    "pg_stat_ssl",
    "pg_stat_gssapi",
    "pg_hba_file_rules",
    "pg_ident_file_mappings",
    # Additional PG18 geometric & network builtins (0 hits in 0001..0156)
    "center",
    "slope",
    "hashinet",
    "hashmacaddr",
    "hashmacaddr8",
    "hashinetextended",
    "hashmacaddrextended",
    "hashmacaddr8extended",
    # Explicit location/geo/tracking identifiers
    "latitude",
    "longitude",
    "lat",
    "lon",
    "lng",
    "gps",
    "geohash",
    "geolocation",
    "geojson",
    "geofence",
    "geopoint",
    "coordinates",
    "coordinate",
    "coord",
    "coords",
    "srid",
    "spatial",
    "wkb",
    "wkt",
    "whereabouts",
    "bssid",
    "ssid",
    "cell_tower",
    "celltower",
})

INVARIANT_A_FORBIDDEN_PREFIXES = (
    "st_",
    "postgis_",
    "geography_",
    "geometry_",
    "earth_",
    "gist_point_",
    "gist_box_",
    "gist_poly_",
    "gist_circle_",
    "spg_box_quad_",
    "spg_poly_quad_",
    "spg_inet_",
)

# PG18 built-in spatial/network-only SQL operators ([P0-2], R2 [P1-5]).
# Unconditionally forbidden anywhere in any SQL definition (0 occurrences in 0001..0156).
INVARIANT_A_FORBIDDEN_OPS = frozenset({
    "<<=",
    ">>=",
    "<^",
    ">^",
    "?-",
    "?|",
    "?-|",
    "?||",
    "?#",
    "@-@",
    "@@",
    "##",
    "<<|",
    "|>>",
    "&<",
    "&>",
    "&<|",
    "|&>",
    "<->",
    "~=",
})

INVARIANT_B_FORBIDDEN_WORDS = frozenset({
    # Spatial / geometric / network type names
    "point",
    "line",
    "lseg",
    "box",
    "path",
    "polygon",
    "circle",
    "inet",
    "cidr",
    "macaddr",
    "macaddr8",
    # Extensions & spatial functions
    "postgis",
    "postgis_topology",
    "postgis_raster",
    "geometry",
    "geography",
    "box2d",
    "box3d",
    "spheroid",
    "earthdistance",
    "earth",
    "cube",
    "topogeometry",
    "raster",
    "ll_to_earth",
    "earth_distance",
    "earth_box",
    # PG network / client-IP catalogs & functions
    "client_addr",
    "client_hostname",
    "client_port",
    "inet_client_addr",
    "inet_client_port",
    "inet_server_addr",
    "inet_server_port",
    "pg_stat_activity",
    "pg_stat_replication",
    "pg_stat_wal_receiver",
    "pg_stat_get_wal_receiver",
    "pg_stat_ssl",
    "pg_stat_gssapi",
    "pg_stat_get_activity",
    "pg_stat_get_wal_senders",
    "pg_stat_get_backend_client_addr",
    "pg_stat_get_backend_client_port",
    "pg_hba_file_rules",
    "pg_ident_file_mappings",
    # Location / geo / IP / MAC / address tracking vocabulary
    "latitude",
    "longitude",
    "gps",
    "geohash",
    "geolocation",
    "geojson",
    "geofence",
    "geopoint",
    "coordinates",
    "srid",
    "spatial",
    "wkb",
    "wkt",
    "whereabouts",
    "ip_addr",
    "ip_address",
    "client_ip",
    "remote_ip",
    "user_ip",
    "source_ip",
    "mac_addr",
    "mac_address",
    "bssid",
    "ssid",
    "cell_tower",
    "celltower",
    "home_address",
    "street_address",
    "mailing_address",
    "physical_address",
    "residential_address",
    "postal_address",
    "postal_code",
    "zip_code",
    "zipcode",
    "person_location",
    "user_location",
    "member_location",
    "reporter_location",
    "last_location",
    "current_location",
    # Dynamic SQL & server-side execution keywords inside string literals
    "execute",
    "prepare",
    "deallocate",
    "dblink",
    "dblink_exec",
    "dblink_connect",
    "dblink_send_query",
    "query_to_xml",
    "table_to_xml",
    "database_to_xml",
    "schema_to_xml",
    "cursor_to_xml",
    "lo_import",
    "lo_export",
    "lo_get",
    "lo_put",
    "lo_from_bytea",
    "lo_create",
    "lo_creat",
    "lo_open",
    "lowrite",
    "loread",
    "lo_close",
    "lo_lseek",
    "lo_lseek64",
    "lo_truncate",
    "lo_truncate64",
    "lo_unlink",
    "set_config",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_dir",
    "pg_stat_file",
    "pg_execute_server_program",
    "pg_input_is_valid",
    "pg_input_error_info",
    "to_regtype",
    "regtype",
    "to_regproc",
    "regproc",
    "to_regprocedure",
    "regprocedure",
    "to_regoper",
    "regoper",
    "to_regoperator",
    "regoperator",
})

INVARIANT_B_FORBIDDEN_PREFIXES = (
    "st_",
    "postgis_",
    "geography_",
    "geometry_",
    "earth_",
    "gist_point_",
    "gist_box_",
    "gist_poly_",
    "gist_circle_",
    "spg_box_quad_",
    "spg_poly_quad_",
    "spg_inet_",
)

INVARIANT_C_FORBIDDEN_KEYWORDS = frozenset({
    "execute",
    "prepare",
    "deallocate",
    "copy",
    "dblink",
    "dblink_exec",
    "dblink_connect",
    "dblink_connect_u",
    "dblink_send_query",
    "dblink_open",
    "query_to_xml",
    "query_to_xml_and_xmlschema",
    "query_to_xmlschema",
    "table_to_xml",
    "table_to_xml_and_xmlschema",
    "table_to_xmlschema",
    "database_to_xml",
    "database_to_xml_and_xmlschema",
    "database_to_xmlschema",
    "schema_to_xml",
    "schema_to_xml_and_xmlschema",
    "schema_to_xmlschema",
    "cursor_to_xml",
    "cursor_to_xmlschema",
    "lo_import",
    "lo_export",
    "lo_get",
    "lo_put",
    "lo_from_bytea",
    "lo_create",
    "lo_creat",
    "lo_open",
    "lowrite",
    "loread",
    "lo_close",
    "lo_lseek",
    "lo_lseek64",
    "lo_truncate",
    "lo_truncate64",
    "lo_unlink",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_dir",
    "pg_stat_file",
    "pg_execute_server_program",
    "regtype",
    "to_regtype",
    "regtypein",
    "regtypeout",
    "regtyperecv",
    "regtypesend",
    "regproc",
    "to_regproc",
    "regprocin",
    "regprocout",
    "regprocedure",
    "to_regprocedure",
    "regprocedurein",
    "regprocedureout",
    "regoper",
    "to_regoper",
    "regoperin",
    "regoperout",
    "regoperator",
    "to_regoperator",
    "regoperatorin",
    "regoperatorout",
    "pg_input_is_valid",
    "pg_input_error_info",
    "set_config",
    "discard",
    "standard_conforming_strings",
    "session_authorization",
    "dynamic_library_path",
    "local_preload_libraries",
    "session_preload_libraries",
    "shared_preload_libraries",
})

INVARIANT_C_FORBIDDEN_PREFIXES = ("lo_",)

FORBIDDEN_GUC_NAMES = frozenset({
    "standard_conforming_strings",
    "dynamic_library_path",
    "local_preload_libraries",
    "session_preload_libraries",
    "shared_preload_libraries",
    "role",
    "session_authorization",
})

# Exact SHA-256 legacy pins:
# Key = (nspname, proname, pg_get_function_identity_arguments(oid), prosecdef, sha256(prosrc))
# Value = frozenset of the SINGLE legacy token permitted ONLY for that exact byte-pinned body
# AND exact security-invoker (`prosecdef=False`) privilege posture.
LEGACY_INVARIANT_A_PINS: dict[tuple[str, str, str, bool, str], frozenset[str]] = {
    (
        "spine",
        "eh_attempt_guard",
        "",
        False,
        "a2faa2847211b673899817d2d34292c3929eaed579c0d9a87e85c836768e7fe3",
    ): frozenset({"box"}),
    (
        "spine",
        "eh_episode_guard",
        "",
        False,
        "b192ea6bad56584394e4bf84c639b4abea32e25e45c52999f454695cf9d72516",
    ): frozenset({"box"}),
    (
        "spine",
        "eh_episode_mirrors",
        "",
        False,
        "e255afd6a297266551d4ef0c8aa1173b2658d533a744b0cb7493d82255057d4e",
    ): frozenset({"box"}),
    (
        "spine",
        "eh_existing_fact_mirror",
        "",
        False,
        "deb2325a40fe76bd99cbdf39bdbb489274cfb32e0836908b2e1b6ac55b82e2ed",
    ): frozenset({"box"}),
}

LEGACY_INVARIANT_B_PINS: dict[tuple[str, str, str, bool, str], frozenset[str]] = {
    (
        "spine",
        "forbid_notice_content_change_after_approval",
        "",
        False,
        "44ea777e6e1e7b930700ee4cee125be589eb915ee0ca3b347758c7143797e777",
    ): frozenset({"path"}),
}

LEGACY_INVARIANT_C_PINS: dict[tuple[str, str, str, bool, str], frozenset[str]] = {
    (
        "spine",
        "harden_graph_ri",
        "",
        False,
        "27cc28afa28b5a97b831e2da8d50077bc693c227ea67967330c6ab5c003d0653",
    ): frozenset({"execute"}),
}


# ── Unicode Normalization & Identifier/Comment Matchers ──────────────────────

_HOMOGLYPHS = str.maketrans({
    # Cyrillic lookalikes
    "\u0410": "A", "\u0430": "a",
    "\u0412": "B", "\u0432": "b",
    "\u0421": "C", "\u0441": "c",
    "\u0415": "E", "\u0435": "e",
    "\u041d": "H", "\u043d": "h",
    "\u0406": "I", "\u0456": "i",
    "\u0408": "J", "\u0458": "j",
    "\u041a": "K", "\u043a": "k",
    "\u041c": "M", "\u043c": "m",
    "\u041e": "O", "\u043e": "o",
    "\u0420": "P", "\u0440": "p",
    "\u0405": "S", "\u0455": "s",
    "\u0422": "T", "\u0442": "t",
    "\u0423": "Y", "\u0443": "y",
    "\u0425": "X", "\u0445": "x",
    "\u04bb": "h", "\u0501": "d",
    "\u04c0": "l", "\u04cf": "l",  # Cyrillic palochka Ӏ / ӏ
    # Greek lookalikes
    "\u0391": "A", "\u03b1": "a",
    "\u0392": "B", "\u03b2": "b",
    "\u0395": "E", "\u03b5": "e",
    "\u0396": "Z",
    "\u0397": "H",
    "\u0399": "I", "\u03b9": "i",
    "\u039a": "K", "\u03ba": "k",
    "\u039c": "M",
    "\u039d": "N", "\u03bd": "v",
    "\u039f": "O", "\u03bf": "o",
    "\u03a1": "P", "\u03c1": "p",
    "\u03a4": "T", "\u03c4": "t",
    "\u03a5": "Y", "\u03c5": "u",
    "\u03a7": "X", "\u03c7": "x",
    # Armenian & Latin script lookalikes
    "\u0585": "o", "\u0555": "O",  # Armenian օ / Օ
    "\u0261": "g",                 # Latin script ɡ
    "\u0131": "i",                 # Latin dotless ı
    # All Unicode Latin small capitals (ᴀ..ᴢ; Unicode unifies small-cap X with x)
    "\u1d00": "a", "\u0299": "b", "\u1d04": "c", "\u1d05": "d", "\u1d07": "e",
    "\ua730": "f", "\u0262": "g", "\u029c": "h", "\u026a": "i", "\u1d0a": "j",
    "\u1d0b": "k", "\u029f": "l", "\u1d0d": "m", "\u0274": "n", "\u1d0f": "o",
    "\u1d18": "p", "\ua7af": "q", "\u0280": "r", "\ua731": "s", "\u1d1b": "t",
    "\u1d1c": "u", "\u1d20": "v", "\u1d21": "w", "\u028f": "y", "\u1d22": "z",
    # Common dashes / underscores
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-",
    "\u2212": "-",
})

_CAMEL_1 = re.compile(r"([a-z0-9])([A-Z])")
_CAMEL_2 = re.compile(r"([A-Z]+)([A-Z][a-z])")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")
_ASCII_DIGITS_RE = re.compile(r"[0-9]+")


def normalize_text(text: str) -> str:
    """NFKD + strip invisible/combining chars (Cf/Mn) + fold homoglyphs + casefold."""
    decomposed = unicodedata.normalize("NFKD", text)
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
        or ch in ("\n", "\r", "\t")
    )
    return cleaned.translate(_HOMOGLYPHS).casefold()


def normalize_ident(name: str) -> str:
    """Normalize a single SQL identifier (NFKD, no Cf/Mn, homoglyphs, casefold)."""
    decomposed = unicodedata.normalize("NFKD", name)
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
    )
    return cleaned.translate(_HOMOGLYPHS).casefold()


def _ident_words_and_compounds(name: str) -> tuple[list[str], set[str]]:
    """Split an identifier into normalized words (preserving camelCase boundaries)
    plus digit-stripped variants and adjacent bigram compounds."""
    decomposed = unicodedata.normalize("NFKD", name)
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
    ).translate(_HOMOGLYPHS)
    spaced = _CAMEL_2.sub(r"\1_\2", _CAMEL_1.sub(r"\1_\2", cleaned)).casefold()
    raw_words = [w for w in _NON_ALNUM_RE.split(spaced) if w]
    words: list[str] = []
    for w in raw_words:
        words.append(w)
        stripped = _ASCII_DIGITS_RE.sub("", w)
        if stripped and stripped != w:
            words.append(stripped)
    compounds: set[str] = set()
    # Adjacent bigrams & trigrams from raw_words (and digit-stripped counterparts)
    base = [_ASCII_DIGITS_RE.sub("", w) or w for w in raw_words]
    for i in range(len(base) - 1):
        compounds.add(f"{base[i]}_{base[i + 1]}")
        compounds.add(f"{base[i]}{base[i + 1]}")
    for i in range(len(base) - 2):
        compounds.add(f"{base[i]}_{base[i + 1]}_{base[i + 2]}")
    # Full collapsed identifier (catches `homeaddress`, `clientip`, `gpslat`)
    collapsed = "".join(base)
    if collapsed:
        compounds.add(collapsed)
    return words, compounds


def find_forbidden_location_identifier(name: str) -> list[str]:
    """Return sorted forbidden location/geo/IP/MAC/address hits in an identifier."""
    words, compounds = _ident_words_and_compounds(name)
    hits: set[str] = set()
    for w in words:
        if w in FORBIDDEN_LOCATION_IDENT_WORDS:
            hits.add(w)
    for c in compounds:
        if c in FORBIDDEN_LOCATION_IDENT_COMPOUNDS:
            hits.add(c)
        elif c in FORBIDDEN_LOCATION_IDENT_WORDS and len(c) >= 6:
            hits.add(c)
    # Also check exact stripped-leading-underscore base type names (e.g. `_inet`, `macaddr8`)
    norm = normalize_ident(name).lstrip("_")
    if norm in FORBIDDEN_LOCATION_IDENT_WORDS or norm in FORBIDDEN_LOCATION_IDENT_COMPOUNDS:
        hits.add(norm)
    return sorted(hits)


def find_forbidden_comment_terms(comment: str) -> list[str]:
    """Return sorted forbidden location/geo/IP/MAC/tracking hits in a SQL comment."""
    norm = normalize_text(comment)
    words = [w for w in re.findall(r"[a-z0-9_]+", norm) if w]
    subwords = [w for w in _NON_ALNUM_RE.split(norm) if w]
    candidates: set[str] = set(words) | set(subwords)
    for i in range(len(subwords) - 1):
        candidates.add(f"{subwords[i]}_{subwords[i + 1]}")
    return sorted(c for c in candidates if c in FORBIDDEN_COMMENT_WORDS)


# ── Rock-Solid PostgreSQL 18 Lexer (scan.l semantics, zero gram.y guessing) ─

_PG_ASCII_WS = frozenset(" \t\n\r\f\v")
_PG_NEWLINE = frozenset("\n\r")
_IDENT_RE = re.compile(r"[A-Za-z_\x80-\U0010ffff][A-Za-z_0-9$\x80-\U0010ffff]*")
_DOLLAR_TAG_RE = re.compile(
    r"\$(?:[A-Za-z_\x80-\U0010ffff][A-Za-z_0-9\x80-\U0010ffff]*)?\$"
)
_NUM_RE = re.compile(
    r"0[xX][0-9A-Fa-f_]+"
    r"|0[oO][0-7_]+"
    r"|0[bB][01_]+"
    r"|[0-9][0-9_]*(?:\.[0-9_]*)?(?:[eE][+-]?[0-9_]+)?"
)
_TWO_CHAR_OPS = frozenset({
    "::", "||", ":=", "=>", "<>", "!=", "<=", ">=", "->", "#>", "@>", "<@",
    "<^", ">^", "?-", "?|", "?#", "@@", "##", "~=", "<<", ">>", "&<", "&>",
})
_THREE_CHAR_OPS = frozenset({
    "->>", "#>>", "<<=", ">>=", "?-|", "?||", "@-@", "<<|", "|>>", "&<|", "|&>", "<->",
})
_HEX_CHARS = frozenset("0123456789abcdefABCDEF")
_OCT_CHARS = frozenset("01234567")


@dataclass(frozen=True)
class Token:
    kind: str       # IDENT, STR, HEXSTR, BITSTR, NUM, OP, PARAM, ERROR
    value: str      # decoded value
    quoted: bool = False


def _skip_ws_and_comments(
    sql: str, i: int, n: int
) -> tuple[int, bool, str | None]:
    """Advance past PG18 ASCII whitespace and `--` / nested `/* */` comments.
    Returns ``(new_index, saw_newline, error_message_or_none)``."""
    saw_nl = False
    while i < n:
        c = sql[i]
        if c in _PG_ASCII_WS:
            if c in _PG_NEWLINE:
                saw_nl = True
            i += 1
        elif c == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] not in _PG_NEWLINE:
                i += 1
            if i < n and sql[i] in _PG_NEWLINE:
                saw_nl = True
                i += 1
        elif c == "/" and i + 1 < n and sql[i + 1] == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
                    depth += 1
                    i += 2
                elif sql[i] == "*" and i + 1 < n and sql[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    if sql[i] in _PG_NEWLINE:
                        saw_nl = True
                    i += 1
            if depth != 0:
                return i, saw_nl, "unterminated block comment"
        else:
            break
    return i, saw_nl, None


def _decode_unicode_escapes(raw: str, esc: str) -> tuple[str, str | None]:
    """Decode PostgreSQL ``U&'...'`` / ``U&"..."`` Unicode escapes with surrogate pairs."""
    out: list[str] = []
    i, n = 0, len(raw)
    while i < n:
        ch = raw[i]
        if ch != esc:
            out.append(ch)
            i += 1
            continue
        if i + 1 >= n:
            return "", "dangling Unicode escape"
        nxt = raw[i + 1]
        if nxt == esc:
            out.append(esc)
            i += 2
        elif nxt == "+":
            hex_part = raw[i + 2 : i + 8]
            if len(hex_part) != 6 or not all(c in _HEX_CHARS for c in hex_part):
                return "", "invalid 6-digit Unicode escape"
            cp = int(hex_part, 16)
            if cp == 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                return "", f"invalid Unicode code point U+{cp:06X}"
            out.append(chr(cp))
            i += 8
        else:
            hex_part = raw[i + 1 : i + 5]
            if len(hex_part) != 4 or not all(c in _HEX_CHARS for c in hex_part):
                return "", "invalid 4-digit Unicode escape"
            cp = int(hex_part, 16)
            i += 5
            if 0xD800 <= cp <= 0xDBFF:
                # Expect low surrogate immediately following
                if (
                    i + 4 < n
                    and raw[i] == esc
                    and all(c in _HEX_CHARS for c in raw[i + 1 : i + 5])
                ):
                    lo = int(raw[i + 1 : i + 5], 16)
                    if 0xDC00 <= lo <= 0xDFFF:
                        combined = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                        out.append(chr(combined))
                        i += 5
                        continue
                return "", "unpaired high surrogate in Unicode escape"
            if 0xDC00 <= cp <= 0xDFFF or cp == 0:
                return "", f"invalid Unicode code point U+{cp:04X}"
            out.append(chr(cp))
    return "".join(out), None


def _decode_c_escape_segments(parts: list[str]) -> str:
    """Decode PostgreSQL ``<xe>`` C-style escape string segments (``E'...'``
    with optional newline continuations).

    Matches PG18 ``scan.l`` ``<xe>{xequotecontinue}``: each segment is scanned
    independently for escape boundaries (so ``\\xa`` at the end of a segment
    cannot swallow a hex digit from the next segment), while raw bytes append
    into ONE shared buffer and ``utf16_first_part`` carries across segments,
    UTF-8 decoding ONCE at the end.
    """
    raw_bytes = bytearray()
    utf16_first: int | None = None

    for seg in parts:
        i, n = 0, len(seg)
        while i < n:
            ch = seg[i]
            if ch != "\\":
                utf16_first = None
                raw_bytes.extend(ch.encode("utf-8"))
                i += 1
                continue
            if i + 1 >= n:
                utf16_first = None
                raw_bytes.append(0x5C)
                break
            nxt = seg[i + 1]
            if nxt == "b":
                utf16_first = None; raw_bytes.append(0x08); i += 2
            elif nxt == "f":
                utf16_first = None; raw_bytes.append(0x0C); i += 2
            elif nxt == "n":
                utf16_first = None; raw_bytes.append(0x0A); i += 2
            elif nxt == "r":
                utf16_first = None; raw_bytes.append(0x0D); i += 2
            elif nxt == "t":
                utf16_first = None; raw_bytes.append(0x09); i += 2
            elif nxt == "x":
                utf16_first = None
                j = i + 2
                while j < n and j < i + 4 and seg[j] in _HEX_CHARS:
                    j += 1
                if j > i + 2:
                    raw_bytes.append(int(seg[i + 2 : j], 16))
                    i = j
                else:
                    raw_bytes.append(ord("x"))
                    i += 2
            elif nxt in _OCT_CHARS:
                utf16_first = None
                j = i + 1
                while j < n and j < i + 4 and seg[j] in _OCT_CHARS:
                    j += 1
                raw_bytes.append(int(seg[i + 1 : j], 8) & 0xFF)
                i = j
            elif nxt == "u" and i + 6 <= n and all(c in _HEX_CHARS for c in seg[i + 2 : i + 6]):
                cp = int(seg[i + 2 : i + 6], 16)
                i += 6
                if 0xD800 <= cp <= 0xDBFF:
                    utf16_first = cp
                elif 0xDC00 <= cp <= 0xDFFF:
                    if utf16_first is not None:
                        combined = 0x10000 + ((utf16_first - 0xD800) << 10) + (cp - 0xDC00)
                        utf16_first = None
                        raw_bytes.extend(chr(combined).encode("utf-8"))
                    else:
                        utf16_first = None
                else:
                    utf16_first = None
                    if 0 < cp <= 0x10FFFF:
                        raw_bytes.extend(chr(cp).encode("utf-8"))
            elif nxt == "U" and i + 10 <= n and all(c in _HEX_CHARS for c in seg[i + 2 : i + 10]):
                utf16_first = None
                cp = int(seg[i + 2 : i + 10], 16)
                i += 10
                if 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                    raw_bytes.extend(chr(cp).encode("utf-8"))
            else:
                utf16_first = None
                raw_bytes.extend(nxt.encode("utf-8"))
                i += 2

    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return raw_bytes.decode("latin-1")


def _decode_c_escape_string(raw: str) -> str:
    """Decode a single PostgreSQL ``<xe>`` C-style escape string body (``E'...'``)."""
    return _decode_c_escape_segments([raw])


def _scan_quoted_segment(
    sql: str, start: int, n: int, quote: str, c_escapes: bool
) -> tuple[str, int, bool]:
    """Scan one quoted segment beginning at ``start`` (after the opening quote).
    Returns ``(segment_body, next_index_after_closing_quote, closed)``."""
    chars: list[str] = []
    i = start
    while i < n:
        ch = sql[i]
        if c_escapes and ch == "\\":
            if i + 1 < n:
                chars.append(ch)
                chars.append(sql[i + 1])
                i += 2
            else:
                chars.append(ch)
                i += 1
            continue
        if ch == quote:
            if i + 1 < n and sql[i + 1] == quote:
                chars.append(quote)
                i += 2
                continue
            return "".join(chars), i + 1, True
        chars.append(ch)
        i += 1
    return "".join(chars), n, False


def _maybe_read_uescape(sql: str, i: int, n: int) -> tuple[str, int, str | None]:
    """Read optional ``UESCAPE 'x'`` after a ``U&'...'`` or ``U&"..."`` literal."""
    j, _, err = _skip_ws_and_comments(sql, i, n)
    if err is not None:
        return "\\", i, err
    m = _IDENT_RE.match(sql, j)
    if not m or m.group(0).casefold() != "uescape":
        return "\\", i, None
    k, _, err = _skip_ws_and_comments(sql, m.end(), n)
    if err is not None:
        return "\\", i, err
    if k >= n or sql[k] != "'":
        return "\\", k, "UESCAPE must be followed by a single-quoted character"
    seg, end_k, closed = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
    if not closed or len(seg) != 1:
        return "\\", end_k, "UESCAPE delimiter must be a single character"
    if seg in _HEX_CHARS or seg in ("+", "'", '"') or seg in _PG_ASCII_WS:
        return "\\", end_k, f"invalid UESCAPE delimiter {seg!r}"
    return seg, end_k, None


def lex_pg_sql(sql: str) -> list[Token]:
    """Lex PostgreSQL 18 SQL into a flat token list with PG18 scan.l quoting,
    comment, Unicode-escape, C-escape, dollar-quote, and newline-continuation
    semantics. Emits ``Token(kind='ERROR', ...)`` on malformed syntax (fail-closed)."""
    tokens: list[Token] = []
    i, n = 0, len(sql)
    while i < n:
        i, _, err = _skip_ws_and_comments(sql, i, n)
        if err is not None:
            tokens.append(Token("ERROR", err))
            break
        if i >= n:
            break
        c = sql[i]

        # 1. Unicode-escaped strings U&'...' and identifiers U&"..."
        if c in "Uu" and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] in ("'", '"'):
            quote = sql[i + 2]
            seg, j, closed = _scan_quoted_segment(sql, i + 3, n, quote, c_escapes=False)
            if not closed:
                tokens.append(Token("ERROR", f"unterminated U&{quote}...{quote}"))
                break
            parts = [seg]
            if quote == "'":
                while True:
                    k, saw_nl, cerr = _skip_ws_and_comments(sql, j, n)
                    if cerr is not None:
                        tokens.append(Token("ERROR", cerr))
                        j = n
                        break
                    if saw_nl and k < n and sql[k] == "'":
                        s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                        if not closed2:
                            tokens.append(Token("ERROR", "unterminated continued U& string"))
                            j = n
                            break
                        parts.append(s2)
                    else:
                        break
            esc, j, uerr = _maybe_read_uescape(sql, j, n)
            if uerr is not None:
                tokens.append(Token("ERROR", uerr))
                i = j
                continue
            decoded, derr = _decode_unicode_escapes("".join(parts), esc)
            if derr is not None:
                tokens.append(Token("ERROR", derr))
            else:
                tokens.append(
                    Token("STR" if quote == "'" else "IDENT", decoded, quoted=True)
                )
            i = j
            continue

        # 2. C-style escape string E'...' / e'...' (with <xe> newline continuations)
        if c in "Ee" and i + 1 < n and sql[i + 1] == "'":
            seg, j, closed = _scan_quoted_segment(sql, i + 2, n, "'", c_escapes=True)
            if not closed:
                tokens.append(Token("ERROR", "unterminated E'...' string"))
                break
            parts = [seg]
            while True:
                k, saw_nl, cerr = _skip_ws_and_comments(sql, j, n)
                if cerr is not None:
                    tokens.append(Token("ERROR", cerr))
                    j = n
                    break
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=True)
                    if not closed2:
                        tokens.append(Token("ERROR", "unterminated continued E'...' string"))
                        j = n
                        break
                    parts.append(s2)
                else:
                    break
            tokens.append(
                Token("STR", _decode_c_escape_segments(parts), quoted=True)
            )
            i = j
            continue

        # 3. Hex / Bit / National string literals X'...', B'...', N'...'
        if c in "XxBbNn" and i + 1 < n and sql[i + 1] == "'":
            prefix = c.upper()
            seg, j, closed = _scan_quoted_segment(sql, i + 2, n, "'", c_escapes=False)
            if not closed:
                tokens.append(Token("ERROR", f"unterminated {prefix}'...' literal"))
                break
            parts = [seg]
            while True:
                k, saw_nl, cerr = _skip_ws_and_comments(sql, j, n)
                if cerr is not None:
                    tokens.append(Token("ERROR", cerr))
                    j = n
                    break
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                    if not closed2:
                        tokens.append(Token("ERROR", f"unterminated continued {prefix}'...' literal"))
                        j = n
                        break
                    parts.append(s2)
                else:
                    break
            kind = "HEXSTR" if prefix == "X" else ("BITSTR" if prefix == "B" else "STR")
            tokens.append(Token(kind, "".join(parts), quoted=True))
            i = j
            continue

        # 4. Standard single-quoted string literal '...' (with newline continuation)
        if c == "'":
            seg, j, closed = _scan_quoted_segment(sql, i + 1, n, "'", c_escapes=False)
            if not closed:
                tokens.append(Token("ERROR", "unterminated '...' string"))
                break
            parts = [seg]
            while True:
                k, saw_nl, cerr = _skip_ws_and_comments(sql, j, n)
                if cerr is not None:
                    tokens.append(Token("ERROR", cerr))
                    j = n
                    break
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                    if not closed2:
                        tokens.append(Token("ERROR", "unterminated continued '...' string"))
                        j = n
                        break
                    parts.append(s2)
                else:
                    break
            tokens.append(Token("STR", "".join(parts), quoted=True))
            i = j
            continue

        # 5. Double-quoted identifier "..."
        if c == '"':
            seg, j, closed = _scan_quoted_segment(sql, i + 1, n, '"', c_escapes=False)
            if not closed:
                tokens.append(Token("ERROR", 'unterminated "..." identifier'))
                break
            tokens.append(Token("IDENT", seg, quoted=True))
            i = j
            continue

        # 6. Unquoted identifier (must precede dollar-quote so `foo$$` stays one ident)
        m_id = _IDENT_RE.match(sql, i)
        if m_id:
            tokens.append(Token("IDENT", m_id.group(0), quoted=False))
            i = m_id.end()
            continue

        # 7. Dollar-quoted string $tag$...$tag$ or positional parameter $1
        if c == "$":
            m_dq = _DOLLAR_TAG_RE.match(sql, i)
            if m_dq:
                tag = m_dq.group(0)
                end_pos = sql.find(tag, m_dq.end())
                if end_pos == -1:
                    tokens.append(Token("ERROR", f"unterminated dollar-quoted string {tag}"))
                    break
                tokens.append(Token("STR", sql[m_dq.end() : end_pos], quoted=True))
                i = end_pos + len(tag)
                continue
            j = i + 1
            while j < n and sql[j].isascii() and sql[j].isdigit():
                j += 1
            if j > i + 1:
                tokens.append(Token("PARAM", sql[i:j]))
                i = j
                continue
            tokens.append(Token("OP", "$"))
            i += 1
            continue

        # 8. Numeric literals (decimal, 0x, 0o, 0b, underscore separators)
        if c.isascii() and c.isdigit():
            m_num = _NUM_RE.match(sql, i)
            if m_num:
                tokens.append(Token("NUM", m_num.group(0)))
                i = m_num.end()
                continue

        # 9. Multi-char and single-char operators / punctuation
        if i + 3 <= n and sql[i : i + 3] in _THREE_CHAR_OPS:
            tokens.append(Token("OP", sql[i : i + 3]))
            i += 3
            continue
        if i + 2 <= n and sql[i : i + 2] in _TWO_CHAR_OPS:
            tokens.append(Token("OP", sql[i : i + 2]))
            i += 2
            continue
        tokens.append(Token("OP", c))
        i += 1

    return tokens


# ── Invariant B String Extraction & Constant Folding ─────────────────────────

_SAFE_STR_TYPES = frozenset({
    "text", "varchar", "char", "bpchar", "name", "cstring",
    "character", "varying",
})
_SAFE_INT_TYPES = frozenset({
    "int", "int2", "int4", "int8", "integer", "bigint", "smallint",
    "numeric", "float4", "float8", "real", "double", "precision",
})
_SAFE_CAST_TYPES = _SAFE_STR_TYPES | _SAFE_INT_TYPES

_SQL_NULL = object()
_JSON_UESC_RE = re.compile(r"\\u([0-9a-fA-F]{4})")
_OCTAL_ESC_RE = re.compile(r"\\[0-7]{3}")


def _decode_json_unicode_escapes(val: str) -> str | None:
    """Decode JSON-style ``\\uXXXX`` escapes (including UTF-16 surrogate pairs)."""
    if "\\u" not in val:
        return None
    out: list[str] = []
    i, n = 0, len(val)
    changed = False
    while i < n:
        if val[i : i + 2] == "\\u" and i + 6 <= n and all(c in _HEX_CHARS for c in val[i + 2 : i + 6]):
            cp = int(val[i + 2 : i + 6], 16)
            i += 6
            if (
                0xD800 <= cp <= 0xDBFF
                and val[i : i + 2] == "\\u"
                and i + 6 <= n
                and all(c in _HEX_CHARS for c in val[i + 2 : i + 6])
            ):
                lo = int(val[i + 2 : i + 6], 16)
                if 0xDC00 <= lo <= 0xDFFF:
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                    i += 6
            if 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                out.append(chr(cp))
                changed = True
                continue
        out.append(val[i])
        i += 1
    return "".join(out) if changed else None


def _match_safe_type_at(toks: list[Token], start: int) -> tuple[str, int] | None:
    """Match ``[pg_catalog.] <safe_type> [(typmod...)]`` starting at ``start``.
    Returns ``(category, next_index)`` where category is ``'str'`` or ``'int'``."""
    n = len(toks)
    j = start
    if (
        j + 2 < n
        and toks[j].kind == "IDENT"
        and normalize_ident(toks[j].value) == "pg_catalog"
        and toks[j + 1] == Token("OP", ".")
    ):
        j += 2
    if j >= n or toks[j].kind != "IDENT":
        return None
    t0 = normalize_ident(toks[j].value)
    if t0 not in _SAFE_CAST_TYPES:
        return None
    cat = "str" if t0 in _SAFE_STR_TYPES else "int"
    j += 1
    # Multi-word SQL type like `character varying` or `double precision`
    if j < n and toks[j].kind == "IDENT" and normalize_ident(toks[j].value) in _SAFE_CAST_TYPES:
        j += 1
    # Optional typmod `(<num>[, <num>...])`
    if j < n and toks[j] == Token("OP", "("):
        k = j + 1
        ok = False
        while k < n and toks[k] != Token("OP", ")"):
            if toks[k].kind == "NUM":
                ok = True
                k += 1
                if k < n and toks[k] == Token("OP", ","):
                    k += 1
                continue
            ok = False
            break
        if ok and k < n and toks[k] == Token("OP", ")"):
            j = k + 1
    return cat, j


def _match_safe_cast_at(toks: list[Token], start: int) -> int | None:
    """If ``toks[start:]`` begins with ``:: [pg_catalog.] <safe_type> [(typmod...)]``,
    return the index immediately after the cast; otherwise return ``None``."""
    if start + 1 >= len(toks) or toks[start] != Token("OP", "::"):
        return None
    matched = _match_safe_type_at(toks, start + 1)
    return matched[1] if matched is not None else None


def _parse_pg_number_as_int(raw: str) -> int | None:
    """Parse an integer or float/numeric string into a PG rounded integer."""
    iv = _parse_pg_int(raw)
    if iv is not None:
        return iv
    clean = raw.replace("_", "").strip()
    try:
        d = Decimal(clean)
        return int(d.to_integral_value())
    except (InvalidOperation, ValueError):
        return None


def _parse_pg_int(raw: str) -> int | None:
    clean = raw.replace("_", "")
    try:
        if clean.lower().startswith("0x"):
            return int(clean, 16)
        if clean.lower().startswith("0o"):
            return int(clean, 8)
        if clean.lower().startswith("0b"):
            return int(clean, 2)
        if "." in clean or "e" in clean.lower():
            return None
        return int(clean, 10)
    except ValueError:
        return None


def _single_bytes(toks: list[Token]) -> bytes | None:
    cleaned = _strip_benign_casts(toks)
    if len(cleaned) == 1 and cleaned[0].kind == "BYTES":
        try:
            return bytes.fromhex(cleaned[0].value)
        except ValueError:
            return None
    if (
        len(cleaned) >= 3
        and cleaned[0] == Token("OP", "(")
        and cleaned[-1] == Token("OP", ")")
    ):
        return _single_bytes(cleaned[1:-1])
    return None


def _is_bytea_type_at(toks: list[Token], start: int) -> int | None:
    """If ``toks[start:]`` begins with ``[pg_catalog.] bytea``, return next index."""
    n = len(toks)
    j = start
    if (
        j + 2 < n
        and toks[j].kind == "IDENT"
        and normalize_ident(toks[j].value) == "pg_catalog"
        and toks[j + 1] == Token("OP", ".")
    ):
        j += 2
    if j < n and toks[j].kind == "IDENT" and normalize_ident(toks[j].value) == "bytea":
        return j + 1
    return None


def _decode_pg_bytea_input(raw: str) -> bytes | None:
    """Decode PostgreSQL ``byteain`` input (``\\x...`` hex or ``\\ddd``/``\\\\`` escape)."""
    if raw.startswith(("\\x", "\\X")):
        raw_hex = re.sub(r"[ \t\r\n\f\v]+", "", raw[2:])
        if len(raw_hex) % 2 == 0 and all(c in _HEX_CHARS for c in raw_hex):
            return bytes.fromhex(raw_hex)
        return None
    out = bytearray()
    i, n = 0, len(raw)
    while i < n:
        ch = raw[i]
        if ch == "\\":
            if i + 1 < n and raw[i + 1] == "\\":
                out.append(0x5C)
                i += 2
                continue
            if i + 3 < n and all(c in _OCT_CHARS for c in raw[i + 1 : i + 4]):
                out.append(int(raw[i + 1 : i + 4], 8) & 0xFF)
                i += 4
                continue
            return None
        out.extend(ch.encode("utf-8"))
        i += 1
    return bytes(out)


def _decode_pg_bytea_bytes(val: str, fmt: str) -> bytes | None:
    fmt_l = fmt.strip().casefold()
    try:
        if fmt_l == "hex":
            raw_hex = re.sub(r"[ \t\r\n\f\v]+", "", val)
            if raw_hex.startswith(("\\x", "\\X")):
                raw_hex = raw_hex[2:]
            if len(raw_hex) % 2 == 0 and all(c in _HEX_CHARS for c in raw_hex):
                return bytes.fromhex(raw_hex)
        elif fmt_l == "base64":
            return base64.b64decode(val, validate=False)
        elif fmt_l == "escape":
            dec = _decode_pg_bytea_input(val)
            if dec is not None:
                return dec
            return _decode_c_escape_string(val).encode("utf-8")
    except Exception:
        return None
    return None


def _eval_int_expr(toks: list[Token]) -> int | None:
    """Recursive-descent evaluator for constant integer expressions supporting
    bitwise ``|``, ``&``, ``#`` (XOR), ``<<``, ``>>``, unary ``~``/``+``/``-``,
    arithmetic ``+``, ``-``, ``*``, ``/``, ``%``, parentheses,
    ``abs``/``div``/``mod``, and ``ascii``/``length``/``octet_length``/``bit_length``."""
    cleaned = _strip_benign_casts(toks)
    had_outer_cast = len(cleaned) < len(toks)
    if not cleaned:
        return None
    pos = 0
    n = len(cleaned)

    def _parse_bitwise() -> int | None:
        nonlocal pos
        val = _parse_add()
        if val is None:
            return None
        while pos < n and cleaned[pos].kind == "OP" and cleaned[pos].value in ("|", "&", "#", "<<", ">>"):
            op = cleaned[pos].value
            pos += 1
            rhs = _parse_add()
            if rhs is None:
                return None
            if op == "|":
                val = val | rhs
            elif op == "&":
                val = val & rhs
            elif op == "#":
                val = val ^ rhs
            elif op == "<<":
                if rhs < 0 or rhs > 63:
                    return None
                val = val << rhs
            else:
                if rhs < 0 or rhs > 63:
                    return None
                val = val >> rhs
        return val

    def _parse_add() -> int | None:
        nonlocal pos
        val = _parse_mul()
        if val is None:
            return None
        while pos < n and cleaned[pos].kind == "OP" and cleaned[pos].value in ("+", "-"):
            op = cleaned[pos].value
            pos += 1
            rhs = _parse_mul()
            if rhs is None:
                return None
            val = val + rhs if op == "+" else val - rhs
        return val

    def _parse_mul() -> int | None:
        nonlocal pos
        val = _parse_unary()
        if val is None:
            return None
        while pos < n and cleaned[pos].kind == "OP" and cleaned[pos].value in ("*", "/", "%"):
            op = cleaned[pos].value
            pos += 1
            rhs = _parse_unary()
            if rhs is None:
                return None
            if op == "*":
                val = val * rhs
            elif rhs == 0:
                return None
            elif op == "/":
                # PostgreSQL integer division truncates toward zero
                val = int(val / rhs)
            else:
                val = val - int(val / rhs) * rhs
        return val

    def _parse_unary() -> int | None:
        nonlocal pos
        if pos < n and cleaned[pos].kind == "OP" and cleaned[pos].value in ("+", "-", "~"):
            op = cleaned[pos].value
            pos += 1
            val = _parse_unary()
            if val is None:
                return None
            if op == "-":
                return -val
            if op == "~":
                return ~val
            return val
        return _parse_atom()

    def _parse_atom() -> int | None:
        nonlocal pos
        if pos >= n:
            return None
        tk = cleaned[pos]
        if tk == Token("OP", "("):
            # Iteratively consume arbitrarily nested outer parens `(((...)))`
            open_cnt = 0
            while pos < n and cleaned[pos] == Token("OP", "("):
                pos += 1
                open_cnt += 1
            val = _parse_bitwise()
            if val is None:
                return None
            for _ in range(open_cnt):
                if pos >= n or cleaned[pos] != Token("OP", ")"):
                    return None
                pos += 1
                while pos < n:
                    nxt_pos = _match_safe_cast_at(cleaned, pos)
                    if nxt_pos is None:
                        break
                    pos = nxt_pos
            return val
        if tk.kind == "NUM":
            pos += 1
            saw_cast = False
            while pos < n:
                nxt_pos = _match_safe_cast_at(cleaned, pos)
                if nxt_pos is None:
                    break
                saw_cast = True
                pos = nxt_pos
            return _parse_pg_number_as_int(tk.value) if (saw_cast or had_outer_cast) else _parse_pg_int(tk.value)
        if tk.kind in ("STR", "HEXSTR", "BITSTR"):
            pos += 1
            while pos < n:
                nxt_pos = _match_safe_cast_at(cleaned, pos)
                if nxt_pos is None:
                    break
                pos = nxt_pos
            if tk.kind == "HEXSTR":
                try:
                    return int(re.sub(r"\s+", "", tk.value), 16)
                except ValueError:
                    return None
            if tk.kind == "BITSTR":
                try:
                    return int(re.sub(r"\s+", "", tk.value), 2)
                except ValueError:
                    return None
            return _parse_pg_number_as_int(tk.value)
        if tk.kind == "IDENT":
            # Typed integer literal: `int4 '112'`, `pg_catalog.integer '112'`
            tmatch = _match_safe_type_at(cleaned, pos)
            if tmatch is not None and tmatch[0] == "int" and tmatch[1] < n and cleaned[tmatch[1]].kind == "STR":
                val = _parse_pg_number_as_int(cleaned[tmatch[1]].value)
                if val is not None:
                    pos = tmatch[1] + 1
                    while pos < n:
                        nxt_pos = _match_safe_cast_at(cleaned, pos)
                        if nxt_pos is None:
                            break
                        pos = nxt_pos
                    return val
            fn = normalize_ident(tk.value)
            start = pos
            if fn == "cast" and pos + 1 < n and cleaned[pos + 1] == Token("OP", "("):
                depth = 1
                j = pos + 2
                as_idx = -1
                while j < n and depth > 0:
                    if cleaned[j] == Token("OP", "("):
                        depth += 1
                    elif cleaned[j] == Token("OP", ")"):
                        depth -= 1
                    elif depth == 1 and cleaned[j].kind == "IDENT" and normalize_ident(cleaned[j].value) == "as":
                        as_idx = j
                    j += 1
                if depth == 0 and as_idx != -1:
                    rhs_idents = [
                        normalize_ident(t.value)
                        for t in cleaned[as_idx + 1 : j - 1]
                        if t.kind == "IDENT" and normalize_ident(t.value) != "pg_catalog"
                    ]
                    if rhs_idents and all(t in _SAFE_CAST_TYPES for t in rhs_idents):
                        val = _eval_int_expr(cleaned[pos + 2 : as_idx])
                        if val is not None:
                            pos = j
                            while pos < n:
                                nxt_pos = _match_safe_cast_at(cleaned, pos)
                                if nxt_pos is None:
                                    break
                                pos = nxt_pos
                            return val
            if fn == "pg_catalog" and pos + 2 < n and cleaned[pos + 1] == Token("OP", ".") and cleaned[pos + 2].kind == "IDENT":
                fn = normalize_ident(cleaned[pos + 2].value)
                pos += 2
            if (
                fn in ("ascii", "length", "char_length", "character_length", "octet_length", "bit_length", "abs", "div", "mod")
                and pos + 1 < n
                and cleaned[pos + 1] == Token("OP", "(")
            ):
                depth = 1
                j = pos + 2
                while j < n and depth > 0:
                    if cleaned[j] == Token("OP", "("):
                        depth += 1
                    elif cleaned[j] == Token("OP", ")"):
                        depth -= 1
                    j += 1
                if depth == 0:
                    inner_toks = cleaned[pos + 2 : j - 1]
                    out_val: int | None = None
                    if fn == "abs":
                        v0 = _eval_int_expr(inner_toks)
                        if v0 is not None:
                            out_val = abs(v0)
                    elif fn in ("div", "mod"):
                        cargs = _split_call_args(inner_toks)
                        if len(cargs) == 2:
                            v0 = _eval_int_expr(cargs[0])
                            v1 = _eval_int_expr(cargs[1])
                            if v0 is not None and v1 is not None and v1 != 0:
                                q = int(v0 / v1)
                                out_val = q if fn == "div" else (v0 - q * v1)
                    else:
                        b_arg = _single_bytes(inner_toks)
                        s_arg = _single_str(inner_toks) if b_arg is None else None
                        if b_arg is not None and fn in ("octet_length", "bit_length", "length"):
                            out_val = len(b_arg) * 8 if fn == "bit_length" else len(b_arg)
                        elif s_arg is not None:
                            if fn == "ascii":
                                out_val = ord(s_arg[0]) if s_arg else 0
                            elif fn == "octet_length":
                                out_val = len(s_arg.encode("utf-8"))
                            elif fn == "bit_length":
                                out_val = len(s_arg.encode("utf-8")) * 8
                            else:
                                out_val = len(s_arg)
                    if out_val is not None:
                        pos = j
                        while pos < n:
                            nxt_pos = _match_safe_cast_at(cleaned, pos)
                            if nxt_pos is None:
                                break
                            pos = nxt_pos
                        return out_val
            pos = start
        return None

    res = _parse_bitwise()
    if res is None or pos != n:
        return None
    return res


def _decode_pg_bytea_hex_or_escape(val: str, fmt: str) -> str | None:
    fmt_l = fmt.strip().casefold()
    try:
        if fmt_l == "hex":
            raw_hex = re.sub(r"\s+", "", val)
            if raw_hex.startswith(("\\x", "\\X")):
                raw_hex = raw_hex[2:]
            if len(raw_hex) % 2 == 0 and all(c in _HEX_CHARS for c in raw_hex):
                return bytes.fromhex(raw_hex).decode("utf-8", errors="ignore")
        elif fmt_l == "base64":
            return base64.b64decode(val, validate=False).decode("utf-8", errors="ignore")
        elif fmt_l == "escape":
            return _decode_c_escape_string(val)
    except Exception:
        return None
    return None


def _eval_pg_format(fmt_str: str, args: list[str]) -> str:
    """Approximate PG ``format(fmt, args...)`` for `%s`, `%I`, `%L`, `%N$s`,
    and dynamic width specifiers (`%*s`, `%-*s`, `%2$*1$s`)."""
    out: list[str] = []
    i, n = 0, len(fmt_str)
    next_idx = 0
    while i < n:
        if fmt_str[i] != "%":
            out.append(fmt_str[i])
            i += 1
            continue
        if i + 1 < n and fmt_str[i + 1] == "%":
            out.append("%")
            i += 2
            continue
        m = re.match(r"%(?:([0-9]+)\$)?(-)?(\*(?:([0-9]+)\$)?|[0-9]+)?([sIL])", fmt_str[i:])
        if m:
            pos_g, minus_g, width_g, wpos_g, _conv = m.groups()
            width = 0
            left_align = bool(minus_g)
            if width_g:
                if width_g == "*":
                    w_raw = args[next_idx] if 0 <= next_idx < len(args) else "0"
                    next_idx += 1
                    try:
                        width = int(w_raw)
                    except ValueError:
                        width = 0
                elif wpos_g:
                    w_idx = int(wpos_g) - 1
                    w_raw = args[w_idx] if 0 <= w_idx < len(args) else "0"
                    try:
                        width = int(w_raw)
                    except ValueError:
                        width = 0
                else:
                    width = int(width_g)
            if pos_g:
                pos = int(pos_g) - 1
            else:
                pos = next_idx
                next_idx += 1
            val = args[pos] if 0 <= pos < len(args) else ""
            if width < 0:
                left_align = True
                width = -width
            if 0 < width <= 1024 and len(val) < width:
                pad = " " * (width - len(val))
                val = (val + pad) if left_align else (pad + val)
            out.append(val)
            i += m.end()
        else:
            out.append("%")
            i += 1
    return "".join(out)


def _split_call_args(toks: list[Token]) -> list[list[Token]]:
    args: list[list[Token]] = []
    cur: list[Token] = []
    depth = 0
    for t in toks:
        if t in (Token("OP", "("), Token("OP", "[")):
            depth += 1
            cur.append(t)
        elif t in (Token("OP", ")"), Token("OP", "]")):
            depth -= 1
            cur.append(t)
        elif t == Token("OP", ",") and depth == 0:
            args.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur or args:
        args.append(cur)
    return args


def _strip_benign_casts(toks: list[Token]) -> list[Token]:
    """Strip trailing benign casts like ``::text``, ``::pg_catalog.varchar(10)``, ``::bytea``."""
    out = list(toks)
    changed = True
    while changed and len(out) >= 3:
        changed = False
        # Scan backwards for the last `::` whose cast runs cleanly to the end of `out`
        for idx in range(len(out) - 2, 0, -1):
            if out[idx] == Token("OP", "::"):
                end_pos = _match_safe_cast_at(out, idx)
                if end_pos == len(out):
                    out = out[:idx]
                    changed = True
                break
    return out


def _is_sql_null(toks: list[Token]) -> bool:
    cleaned = _strip_benign_casts(toks)
    if (
        len(cleaned) >= 3
        and cleaned[0] == Token("OP", "(")
        and cleaned[-1] == Token("OP", ")")
    ):
        return _is_sql_null(cleaned[1:-1])
    return (
        len(cleaned) == 1
        and cleaned[0].kind == "IDENT"
        and not cleaned[0].quoted
        and normalize_ident(cleaned[0].value) == "null"
    )


def _single_str(toks: list[Token]) -> str | None:
    cleaned = _strip_benign_casts(toks)
    if len(cleaned) == 1 and cleaned[0].kind == "STR":
        return cleaned[0].value
    if (
        len(cleaned) >= 3
        and cleaned[0] == Token("OP", "(")
        and cleaned[-1] == Token("OP", ")")
    ):
        return _single_str(cleaned[1:-1])
    return None


def _eval_sql_trim(inner: list[Token]) -> str | bytes | None:
    """Evaluate SQL-standard ``TRIM([BOTH|LEADING|TRAILING] [chars] FROM s)``
    for both ``text`` and ``bytea``."""
    # Locate top-level FROM keyword
    depth = 0
    from_idx = -1
    for idx, tk in enumerate(inner):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth -= 1
        elif depth == 0 and tk.kind == "IDENT" and normalize_ident(tk.value) == "from":
            from_idx = idx
            break
    if from_idx == -1:
        return None
    mode = "both"
    lhs = inner[:from_idx]
    if lhs and lhs[0].kind == "IDENT" and normalize_ident(lhs[0].value) in ("both", "leading", "trailing"):
        mode = normalize_ident(lhs[0].value)
        lhs = lhs[1:]
    b_target = _single_bytes(inner[from_idx + 1 :])
    if b_target is not None:
        b_chars: bytes | None = None
        if lhs:
            b_chars = _single_bytes(lhs)
            if b_chars is None:
                return None
        if mode == "leading":
            return b_target.lstrip(b_chars)
        if mode == "trailing":
            return b_target.rstrip(b_chars)
        return b_target.strip(b_chars)
    chars: str | None = None
    if lhs:
        chars = _single_str(lhs)
        if chars is None:
            return None
    target = _single_str(inner[from_idx + 1 :])
    if target is None:
        return None
    if mode == "leading":
        return target.lstrip(chars)
    if mode == "trailing":
        return target.rstrip(chars)
    return target.strip(chars)


def _eval_sql_overlay(inner: list[Token]) -> str | bytes | None:
    """Evaluate ``OVERLAY(s PLACING rep FROM start [FOR count])`` for ``text`` and ``bytea``."""
    depth = 0
    placing_idx = from_idx = for_idx = -1
    for idx, tk in enumerate(inner):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth -= 1
        elif depth == 0 and tk.kind == "IDENT":
            kw = normalize_ident(tk.value)
            if kw == "placing" and placing_idx == -1:
                placing_idx = idx
            elif kw == "from" and placing_idx != -1 and from_idx == -1:
                from_idx = idx
            elif kw == "for" and from_idx != -1 and for_idx == -1:
                for_idx = idx
    if placing_idx == -1 or from_idx == -1:
        return None
    start_toks = inner[from_idx + 1 : for_idx] if for_idx != -1 else inner[from_idx + 1 :]
    start = _eval_int_expr(start_toks)
    if start is None or start < 1:
        return None
    b_base = _single_bytes(inner[:placing_idx])
    b_rep = _single_bytes(inner[placing_idx + 1 : from_idx])
    if b_base is not None and b_rep is not None:
        count = _eval_int_expr(inner[for_idx + 1 :]) if for_idx != -1 else len(b_rep)
        if count is None or count < 0:
            return None
        s0 = start - 1
        return b_base[:s0] + b_rep + b_base[s0 + count :]
    base = _single_str(inner[:placing_idx])
    rep = _single_str(inner[placing_idx + 1 : from_idx])
    if base is None or rep is None:
        return None
    count = _eval_int_expr(inner[for_idx + 1 :]) if for_idx != -1 else len(rep)
    if count is None or count < 0:
        return None
    s0 = start - 1
    return base[:s0] + rep + base[s0 + count :]


def _pg_regex_flags(flags_s: str) -> int:
    fl = 0
    if "i" in flags_s:
        fl |= re.IGNORECASE
    if "n" in flags_s:
        fl |= re.MULTILINE
    if "s" in flags_s:
        fl |= re.DOTALL
    if "x" in flags_s:
        fl |= re.VERBOSE
    return fl


def _eval_pg_regex_substring(s0: str, pat: str) -> str | object | None:
    if len(s0) > 4096 or len(pat) > 256:
        return None
    try:
        m = re.search(pat, s0)
    except re.error:
        return None
    if m is None:
        return _SQL_NULL
    if m.re.groups >= 1:
        g1 = m.group(1)
        return g1 if g1 is not None else _SQL_NULL
    return m.group(0)


def _similar_part_to_regex(part: str, esc: str) -> str:
    out: list[str] = []
    i, n = 0, len(part)
    in_class = False
    while i < n:
        ch = part[i]
        if ch == esc and i + 1 < n:
            out.append(re.escape(part[i + 1]))
            i += 2
            continue
        if in_class:
            if ch == "]":
                in_class = False
            out.append(ch)
            i += 1
            continue
        if ch == "[":
            in_class = True
            out.append(ch)
        elif ch == "%":
            out.append(".*")
        elif ch == "_":
            out.append(".")
        elif ch in (".", "^", "$"):
            out.append("\\" + ch)
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def _eval_pg_similar_substring(s0: str, pat: str, esc: str) -> str | object | None:
    """Evaluate SQL:2008 / PG ``SUBSTRING(s SIMILAR pat ESCAPE esc)`` (and
    ``SUBSTRING(s FROM pat FOR esc)`` / 3-arg ``substring(s, pat, esc)``)."""
    if len(s0) > 4096 or len(pat) > 256 or len(esc) != 1:
        return None
    # Split `pat` into 3 parts on unescaped `<esc>"`
    parts: list[str] = []
    cur: list[str] = []
    i, n = 0, len(pat)
    while i < n:
        if pat[i] == esc and i + 1 < n:
            if pat[i + 1] == '"':
                parts.append("".join(cur))
                cur = []
                i += 2
                continue
            cur.append(pat[i])
            cur.append(pat[i + 1])
            i += 2
            continue
        cur.append(pat[i])
        i += 1
    parts.append("".join(cur))
    if len(parts) != 3:
        return None
    p0 = _similar_part_to_regex(parts[0], esc)
    p1 = _similar_part_to_regex(parts[1], esc)
    p2 = _similar_part_to_regex(parts[2], esc)
    try:
        m = re.match(rf"\A(?:{p0})({p1})(?:{p2})\Z", s0, flags=re.DOTALL)
    except re.error:
        return None
    if m is None:
        return _SQL_NULL
    return m.group(1)


def _eval_sql_substring_keywords(inner: list[Token]) -> str | object | None:
    """Evaluate SQL-standard ``SUBSTRING(s FROM start [FOR count])``,
    ``SUBSTRING(s FROM pat [FOR esc])``, and ``SUBSTRING(s SIMILAR pat ESCAPE esc)``."""
    depth = 0
    from_idx = for_idx = similar_idx = escape_idx = -1
    for idx, tk in enumerate(inner):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth -= 1
        elif depth == 0 and tk.kind == "IDENT":
            kw = normalize_ident(tk.value)
            if kw == "from" and from_idx == -1 and similar_idx == -1:
                from_idx = idx
            elif kw == "for" and from_idx != -1 and for_idx == -1:
                for_idx = idx
            elif kw == "similar" and similar_idx == -1 and from_idx == -1:
                similar_idx = idx
            elif kw == "escape" and similar_idx != -1 and escape_idx == -1:
                escape_idx = idx
    if similar_idx != -1:
        base = _single_str(inner[:similar_idx])
        pat_toks = inner[similar_idx + 1 : escape_idx] if escape_idx != -1 else inner[similar_idx + 1 :]
        pat = _single_str(pat_toks)
        esc = _single_str(inner[escape_idx + 1 :]) if escape_idx != -1 else "\\"
        if base is None or pat is None or esc is None:
            return None
        return _eval_pg_similar_substring(base, pat, esc)
    if from_idx == -1:
        return None
    b_base = _single_bytes(inner[:from_idx])
    arg1_toks = inner[from_idx + 1 : for_idx] if for_idx != -1 else inner[from_idx + 1 :]
    if b_base is not None:
        start = _eval_int_expr(arg1_toks)
        if start is None:
            return None
        if for_idx != -1:
            count = _eval_int_expr(inner[for_idx + 1 :])
            if count is None or count < 0:
                return None
            s0 = start - 1
            return b_base[max(0, s0) : max(0, s0 + count)]
        return b_base[max(0, start - 1) :]
    base = _single_str(inner[:from_idx])
    if base is None:
        return None
    start = _eval_int_expr(arg1_toks)
    if start is not None:
        if for_idx != -1:
            count = _eval_int_expr(inner[for_idx + 1 :])
            if count is None or count < 0:
                return None
            s0 = start - 1
            lo = max(0, s0)
            hi = max(0, s0 + count)
            return base[lo:hi]
        return base[max(0, start - 1) :]
    pat = _single_str(arg1_toks)
    if pat is not None:
        if for_idx != -1:
            esc = _single_str(inner[for_idx + 1 :])
            if esc is None:
                return None
            return _eval_pg_similar_substring(base, pat, esc)
        return _eval_pg_regex_substring(base, pat)
    return None


def _strip_array_type_cast(toks: list[Token]) -> list[Token]:
    """Strip trailing safe array casts: ``::text[]``, ``::pg_catalog.text[]``,
    ``::varchar(10)[]``, ``::_text``, ``::pg_catalog._text``."""
    out = list(toks)
    changed = True
    while changed and len(out) >= 3:
        changed = False
        for idx in range(len(out) - 2, 0, -1):
            if out[idx] != Token("OP", "::"):
                continue
            j = idx + 1
            if (
                j + 2 < len(out)
                and out[j].kind == "IDENT"
                and normalize_ident(out[j].value) == "pg_catalog"
                and out[j + 1] == Token("OP", ".")
            ):
                j += 2
            # Internal `_text` / `_varchar` array type name
            if (
                j == len(out) - 1
                and out[j].kind == "IDENT"
                and out[j].value.startswith("_")
                and normalize_ident(out[j].value).lstrip("_") in _SAFE_CAST_TYPES
            ):
                out = out[:idx]
                changed = True
                break
            # `<safe_type> [(typmod)] []`
            tmatch = _match_safe_type_at(out, idx + 1)
            if (
                tmatch is not None
                and tmatch[1] + 2 == len(out)
                and out[tmatch[1]] == Token("OP", "[")
                and out[tmatch[1] + 1] == Token("OP", "]")
            ):
                out = out[:idx]
                changed = True
                break
            break
    return out


def _eval_pg_array_elements(toks: list[Token]) -> list[str | None] | None:
    """Extract constant string/null elements from ``ARRAY[...]`` or `'{a,b}'` literal."""
    cleaned = _strip_benign_casts(_strip_array_type_cast(toks))
    if (
        len(cleaned) >= 3
        and cleaned[0].kind == "IDENT"
        and normalize_ident(cleaned[0].value) == "array"
        and cleaned[1] == Token("OP", "[")
        and cleaned[-1] == Token("OP", "]")
    ):
        elems: list[str | None] = []
        inner = cleaned[2:-1]
        if not inner:
            return []
        for part in _split_call_args(inner):
            if len(part) == 1 and part[0].kind == "IDENT" and normalize_ident(part[0].value) == "null":
                elems.append(None)
                continue
            s = _single_str(part)
            if s is not None:
                elems.append(s)
            else:
                iv = _eval_int_expr(part)
                if iv is None:
                    return None
                elems.append(str(iv))
        return elems
    # String-encoded PG array literal '{po,int}'
    lit = _single_str(cleaned)
    if lit is not None and lit.startswith("{") and lit.endswith("}"):
        body = lit[1:-1]
        if not body:
            return []
        out: list[str | None] = []
        for item in body.split(","):
            s = item.strip()
            if s.upper() == "NULL":
                out.append(None)
            elif len(s) >= 2 and s[0] == '"' and s[-1] == '"':
                out.append(s[1:-1].replace('\\"', '"').replace("\\\\", "\\"))
            else:
                out.append(s)
        return out
    return None


def _expand_variadic_args(raw_args: list[list[Token]]) -> list[list[Token]]:
    """Expand trailing ``VARIADIC ARRAY[...]`` / ``VARIADIC '{...}'`` into individual args."""
    if not raw_args:
        return raw_args
    last = raw_args[-1]
    if (
        len(last) >= 2
        and last[0].kind == "IDENT"
        and not last[0].quoted
        and normalize_ident(last[0].value) == "variadic"
    ):
        elems = _eval_pg_array_elements(last[1:])
        if elems is not None:
            expanded = list(raw_args[:-1])
            for el in elems:
                if el is None:
                    expanded.append([Token("IDENT", "null", quoted=False)])
                else:
                    expanded.append([Token("STR", el, quoted=True)])
            return expanded
    return raw_args


def _eval_string_func(fn_name: str, inner: list[Token]) -> str | object | None:
    if fn_name == "trim":
        sql_trim = _eval_sql_trim(inner)
        if sql_trim is not None:
            return sql_trim
    if fn_name == "overlay":
        return _eval_sql_overlay(inner)
    if fn_name == "substring":
        sql_sub = _eval_sql_substring_keywords(inner)
        if sql_sub is not None:
            return sql_sub

    raw_args = _split_call_args(inner)
    if fn_name == "textcat" and len(raw_args) == 2:
        s0, s1 = _single_str(raw_args[0]), _single_str(raw_args[1])
        return (s0 + s1) if (s0 is not None and s1 is not None) else None
    if fn_name == "initcap" and len(raw_args) == 1:
        s0 = _single_str(raw_args[0])
        if s0 is not None:
            return re.sub(r"[A-Za-z0-9]+", lambda m: m.group(0).capitalize(), s0)
        return None
    if fn_name == "coalesce" and raw_args:
        for a in raw_args:
            if _is_sql_null(a):
                continue
            return _single_str(a)
        return _SQL_NULL
    if fn_name == "nullif" and len(raw_args) == 2:
        if _is_sql_null(raw_args[0]):
            return _SQL_NULL
        s0 = _single_str(raw_args[0])
        if s0 is None:
            return None
        if _is_sql_null(raw_args[1]):
            return s0
        s1 = _single_str(raw_args[1])
        if s1 is None:
            return None
        return _SQL_NULL if s0 == s1 else s0
    if fn_name == "split_part" and len(raw_args) == 3:
        s0 = _single_str(raw_args[0])
        delim = _single_str(raw_args[1])
        field = _eval_int_expr(raw_args[2])
        if s0 is None or delim is None or field is None or field == 0:
            return None
        if delim == "":
            return s0 if field in (1, -1) else ""
        parts = s0.split(delim)
        if field > 0:
            return parts[field - 1] if field <= len(parts) else ""
        idx = len(parts) + field
        return parts[idx] if idx >= 0 else ""
    if fn_name == "chr" and len(raw_args) == 1:
        cp = _eval_int_expr(raw_args[0])
        if cp is not None and 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
            return chr(cp)
        return None
    if fn_name == "concat":
        exp_args = _expand_variadic_args(raw_args)
        parts: list[str] = []
        for a in exp_args:
            if _is_sql_null(a):
                continue
            s = _single_str(a)
            if s is not None:
                parts.append(s)
            else:
                iv = _eval_int_expr(_strip_benign_casts(a))
                if iv is None:
                    return None
                parts.append(str(iv))
        return "".join(parts) if parts else None
    if fn_name == "concat_ws" and len(raw_args) >= 2:
        exp_args = _expand_variadic_args(raw_args)
        sep = _single_str(exp_args[0])
        if sep is None:
            return None
        parts = []
        for a in exp_args[1:]:
            if _is_sql_null(a):
                continue
            s = _single_str(a)
            if s is None:
                iv = _eval_int_expr(_strip_benign_casts(a))
                if iv is None:
                    return None
                s = str(iv)
            parts.append(s)
        return sep.join(parts)
    if fn_name == "format" and len(raw_args) >= 1:
        exp_args = _expand_variadic_args(raw_args)
        fmt = _single_str(exp_args[0])
        if fmt is None:
            return None
        fargs: list[str] = []
        for a in exp_args[1:]:
            if _is_sql_null(a):
                fargs.append("")
                continue
            s = _single_str(a)
            if s is None:
                iv = _eval_int_expr(_strip_benign_casts(a))
                s = str(iv) if iv is not None else ""
            fargs.append(s)
        return _eval_pg_format(fmt, fargs)
    if fn_name == "reverse" and len(raw_args) == 1:
        s = _single_str(raw_args[0])
        return s[::-1] if s is not None else None
    if fn_name == "replace" and len(raw_args) == 3:
        s0, s1, s2 = (_single_str(a) for a in raw_args)
        if s0 is not None and s1 is not None and s2 is not None:
            return s0.replace(s1, s2)
        return None
    if fn_name == "translate" and len(raw_args) == 3:
        s0, s_from, s_to = (_single_str(a) for a in raw_args)
        if s0 is not None and s_from is not None and s_to is not None:
            mapping: dict[str, str] = {}
            for idx, ch in enumerate(s_from):
                if ch not in mapping:
                    mapping[ch] = s_to[idx] if idx < len(s_to) else ""
            return "".join(mapping.get(ch, ch) for ch in s0)
        return None
    if fn_name == "quote_ident" and len(raw_args) == 1:
        if _is_sql_null(raw_args[0]):
            return _SQL_NULL
        s0 = _single_str(raw_args[0])
        if s0 is None:
            return None
        if re.fullmatch(r"[a-z_][a-z0-9_$]*", s0):
            return s0
        return '"' + s0.replace('"', '""') + '"'
    if fn_name in ("quote_literal", "quote_nullable") and len(raw_args) == 1:
        if _is_sql_null(raw_args[0]):
            return "NULL" if fn_name == "quote_nullable" else _SQL_NULL
        s0 = _single_str(raw_args[0])
        if s0 is None:
            return None
        if "\\" in s0:
            return "E'" + s0.replace("\\", "\\\\").replace("'", "''") + "'"
        return "'" + s0.replace("'", "''") + "'"
    if fn_name in ("substr", "substring") and 2 <= len(raw_args) <= 3:
        b0 = _single_bytes(raw_args[0])
        if b0 is not None:
            start = _eval_int_expr(raw_args[1])
            if start is None:
                return None
            if len(raw_args) == 3:
                count = _eval_int_expr(raw_args[2])
                if count is None or count < 0:
                    return None
                s_idx = start - 1
                return b0[max(0, s_idx) : max(0, s_idx + count)]
            return b0[max(0, start - 1) :]
        s0 = _single_str(raw_args[0])
        if s0 is None:
            return None
        start = _eval_int_expr(raw_args[1])
        if start is not None:
            if len(raw_args) == 3:
                count = _eval_int_expr(raw_args[2])
                if count is None or count < 0:
                    return None
                s_idx = start - 1
                return s0[max(0, s_idx) : max(0, s_idx + count)]
            return s0[max(0, start - 1) :]
        if fn_name == "substring":
            pat = _single_str(raw_args[1])
            if pat is not None:
                if len(raw_args) == 2:
                    return _eval_pg_regex_substring(s0, pat)
                esc = _single_str(raw_args[2])
                if esc is not None:
                    return _eval_pg_similar_substring(s0, pat, esc)
        return None
    if fn_name == "left" and len(raw_args) == 2:
        s0 = _single_str(raw_args[0])
        cnt = _eval_int_expr(raw_args[1])
        if s0 is None or cnt is None:
            return None
        if cnt >= 0:
            return s0[:cnt]
        return s0[: max(0, len(s0) + cnt)]
    if fn_name == "right" and len(raw_args) == 2:
        s0 = _single_str(raw_args[0])
        cnt = _eval_int_expr(raw_args[1])
        if s0 is None or cnt is None:
            return None
        if cnt > 0:
            return s0[-cnt:]
        if cnt == 0:
            return ""
        return s0[min(len(s0), -cnt) :]
    if fn_name in ("lpad", "rpad") and 2 <= len(raw_args) <= 3:
        s0 = _single_str(raw_args[0])
        length = _eval_int_expr(raw_args[1])
        fill = _single_str(raw_args[2]) if len(raw_args) == 3 else " "
        if s0 is None or length is None or fill is None or length < 0 or length > 4096:
            return None
        if len(s0) >= length:
            return s0[:length]
        if not fill:
            return s0
        need = length - len(s0)
        pad = (fill * ((need // len(fill)) + 1))[:need]
        return (pad + s0) if fn_name == "lpad" else (s0 + pad)
    if fn_name == "repeat" and len(raw_args) == 2:
        s0 = _single_str(raw_args[0])
        cnt = _eval_int_expr(raw_args[1])
        if s0 is None or cnt is None or cnt < 0 or cnt > 1024 or len(s0) * cnt > 4096:
            return None
        return s0 * cnt
    if fn_name == "array_to_string" and 2 <= len(raw_args) <= 3:
        elems = _eval_pg_array_elements(raw_args[0])
        sep = _single_str(raw_args[1])
        null_str = _single_str(raw_args[2]) if len(raw_args) == 3 else None
        if elems is None or sep is None:
            return None
        out_parts: list[str] = []
        for el in elems:
            if el is None:
                if null_str is not None:
                    out_parts.append(null_str)
            else:
                out_parts.append(el)
        return sep.join(out_parts)
    if fn_name == "regexp_substr" and 2 <= len(raw_args) <= 6:
        s0 = _single_str(raw_args[0])
        pat = _single_str(raw_args[1])
        start = _eval_int_expr(raw_args[2]) if len(raw_args) >= 3 else 1
        nth = _eval_int_expr(raw_args[3]) if len(raw_args) >= 4 else 1
        flags_s = _single_str(raw_args[4]) if len(raw_args) >= 5 else ""
        subexpr = _eval_int_expr(raw_args[5]) if len(raw_args) >= 6 else 0
        if (
            s0 is None
            or pat is None
            or start is None
            or nth is None
            or flags_s is None
            or subexpr is None
            or start < 1
            or nth < 1
            or subexpr < 0
            or len(s0) > 4096
            or len(pat) > 256
        ):
            return None
        try:
            matches = list(re.finditer(pat, s0[start - 1 :], flags=_pg_regex_flags(flags_s)))
        except re.error:
            return None
        if nth > len(matches):
            return _SQL_NULL
        m = matches[nth - 1]
        if subexpr == 0:
            return m.group(0)
        if subexpr <= (m.lastindex or 0):
            g = m.group(subexpr)
            return g if g is not None else _SQL_NULL
        return _SQL_NULL
    if fn_name == "regexp_replace" and 3 <= len(raw_args) <= 6:
        s0, pat, rep = (_single_str(raw_args[k]) for k in range(3))
        if s0 is None or pat is None or rep is None or len(s0) > 4096 or len(pat) > 256:
            return None
        start = 1
        n_occ = 1
        flags_s = ""
        if len(raw_args) == 4:
            maybe_flags = _single_str(raw_args[3])
            if maybe_flags is not None:
                flags_s = maybe_flags
                n_occ = 0 if "g" in flags_s else 1
            else:
                maybe_start = _eval_int_expr(raw_args[3])
                if maybe_start is None:
                    return None
                start = maybe_start
        elif len(raw_args) >= 5:
            maybe_start = _eval_int_expr(raw_args[3])
            maybe_n = _eval_int_expr(raw_args[4])
            if maybe_start is None or maybe_n is None:
                return None
            start = maybe_start
            n_occ = maybe_n
            if len(raw_args) == 6:
                maybe_flags = _single_str(raw_args[5])
                if maybe_flags is None:
                    return None
                flags_s = maybe_flags
                if "g" in flags_s:
                    n_occ = 0
        if start < 1 or n_occ < 0:
            return None
        re_flags = _pg_regex_flags(flags_s)
        py_rep = re.sub(r"(?<!\\)\\&", r"\\g<0>", rep)
        prefix = s0[: start - 1]
        tail = s0[start - 1 :]
        try:
            if n_occ == 0:
                return prefix + re.sub(pat, py_rep, tail, count=0, flags=re_flags)
            matches = list(re.finditer(pat, tail, flags=re_flags))
            if n_occ > len(matches):
                return s0
            tm = matches[n_occ - 1]
            repl_text = tm.expand(py_rep)
            return prefix + tail[: tm.start()] + repl_text + tail[tm.end() :]
        except re.error:
            return None
    if fn_name == "lower" and len(raw_args) == 1:
        s = _single_str(raw_args[0])
        return s.casefold() if s is not None else None
    if fn_name == "upper" and len(raw_args) == 1:
        s = _single_str(raw_args[0])
        return s.upper() if s is not None else None
    if fn_name in ("btrim", "ltrim", "rtrim", "trim") and 1 <= len(raw_args) <= 2:
        b0 = _single_bytes(raw_args[0])
        if b0 is not None:
            b_chars = _single_bytes(raw_args[1]) if len(raw_args) == 2 else None
            if len(raw_args) == 2 and b_chars is None:
                return None
            if fn_name == "ltrim":
                return b0.lstrip(b_chars)
            if fn_name == "rtrim":
                return b0.rstrip(b_chars)
            return b0.strip(b_chars)
        s = _single_str(raw_args[0])
        chars = _single_str(raw_args[1]) if len(raw_args) == 2 else None
        if s is not None:
            if fn_name == "ltrim":
                return s.lstrip(chars)
            if fn_name == "rtrim":
                return s.rstrip(chars)
            return s.strip(chars)
        return None
    if fn_name == "decode" and len(raw_args) == 2:
        s0, s1 = _single_str(raw_args[0]), _single_str(raw_args[1])
        if s0 is not None and s1 is not None:
            return _decode_pg_bytea_bytes(s0, s1)
        return None
    if fn_name == "encode" and len(raw_args) == 2:
        fmt = _single_str(raw_args[1])
        if fmt is None:
            return None
        b0 = _single_bytes(raw_args[0])
        if b0 is None:
            s0 = _single_str(raw_args[0])
            if s0 is not None:
                b0 = _decode_pg_bytea_input(s0)
        if b0 is None:
            return None
        fmt_l = fmt.strip().casefold()
        if fmt_l == "hex":
            return b0.hex()
        if fmt_l == "base64":
            return base64.b64encode(b0).decode("ascii")
        if fmt_l == "escape":
            esc_parts: list[str] = []
            for byte in b0:
                if byte == 0x5C:
                    esc_parts.append("\\\\")
                elif 0x20 <= byte <= 0x7E:
                    esc_parts.append(chr(byte))
                else:
                    esc_parts.append(f"\\{byte:03o}")
            return "".join(esc_parts)
        return None
    if fn_name == "convert_to" and len(raw_args) == 2:
        s0, enc = _single_str(raw_args[0]), _single_str(raw_args[1])
        if s0 is not None and enc is not None:
            enc_l = enc.strip().casefold()
            if enc_l in ("latin1", "iso88591", "iso_8859_1"):
                return s0.encode("latin-1", errors="ignore")
            return s0.encode("utf-8", errors="ignore")
        return None
    if fn_name == "convert_from" and len(raw_args) == 2:
        enc = _single_str(raw_args[1])
        if enc is None:
            return None
        b0 = _single_bytes(raw_args[0])
        if b0 is not None:
            enc_l = enc.strip().casefold()
            if enc_l in ("latin1", "iso88591", "iso_8859_1"):
                return b0.decode("latin-1")
            return b0.decode("utf-8", errors="ignore")
        s0 = _single_str(raw_args[0])
        if s0 is not None:
            dec_b = _decode_pg_bytea_input(s0)
            if dec_b is not None:
                return dec_b.decode("utf-8", errors="ignore")
            return s0
        return None
    return None


def _eval_array_func(fn_name: str, inner: list[Token]) -> list[str | None] | object | None:
    """Evaluate constant PG array-returning builders (``string_to_array``,
    ``regexp_match``, ``regexp_split_to_array``)."""
    raw_args = _split_call_args(inner)
    if fn_name == "string_to_array" and 2 <= len(raw_args) <= 3:
        if _is_sql_null(raw_args[0]):
            return _SQL_NULL
        s0 = _single_str(raw_args[0])
        if s0 is None:
            return None
        null_str = _single_str(raw_args[2]) if len(raw_args) == 3 else None
        if s0 == "":
            return []
        if _is_sql_null(raw_args[1]):
            parts = list(s0)
        else:
            delim = _single_str(raw_args[1])
            if delim is None:
                return None
            parts = [s0] if delim == "" else s0.split(delim)
        if null_str is not None:
            return [None if p == null_str else p for p in parts]
        return list(parts)
    if fn_name == "regexp_match" and 2 <= len(raw_args) <= 3:
        s0 = _single_str(raw_args[0])
        pat = _single_str(raw_args[1])
        flags_s = _single_str(raw_args[2]) if len(raw_args) == 3 else ""
        if s0 is None or pat is None or flags_s is None or len(s0) > 4096 or len(pat) > 256:
            return None
        try:
            m = re.search(pat, s0, flags=_pg_regex_flags(flags_s))
        except re.error:
            return None
        if m is None:
            return _SQL_NULL
        if m.re.groups >= 1:
            return list(m.groups())
        return [m.group(0)]
    if fn_name == "regexp_split_to_array" and 2 <= len(raw_args) <= 3:
        s0 = _single_str(raw_args[0])
        pat = _single_str(raw_args[1])
        flags_s = _single_str(raw_args[2]) if len(raw_args) == 3 else ""
        if s0 is None or pat is None or flags_s is None or len(s0) > 4096 or len(pat) > 256:
            return None
        try:
            return list(re.split(pat, s0, flags=_pg_regex_flags(flags_s)))
        except re.error:
            return None
    if fn_name == "array_cat" and len(raw_args) == 2:
        n0, n1 = _is_sql_null(raw_args[0]), _is_sql_null(raw_args[1])
        if n0 and n1:
            return _SQL_NULL
        e0 = [] if n0 else _eval_pg_array_elements(raw_args[0])
        e1 = [] if n1 else _eval_pg_array_elements(raw_args[1])
        if e0 is not None and e1 is not None:
            return e0 + e1
        return None
    if fn_name == "array_append" and len(raw_args) == 2:
        e0 = [] if _is_sql_null(raw_args[0]) else _eval_pg_array_elements(raw_args[0])
        if e0 is None:
            return None
        if _is_sql_null(raw_args[1]):
            return e0 + [None]
        s1 = _single_str(raw_args[1])
        if s1 is not None:
            return e0 + [s1]
        iv1 = _eval_int_expr(raw_args[1])
        if iv1 is not None:
            return e0 + [str(iv1)]
        return None
    if fn_name == "array_prepend" and len(raw_args) == 2:
        e1 = [] if _is_sql_null(raw_args[1]) else _eval_pg_array_elements(raw_args[1])
        if e1 is None:
            return None
        if _is_sql_null(raw_args[0]):
            return [None] + e1
        s0 = _single_str(raw_args[0])
        if s0 is not None:
            return [s0] + e1
        iv0 = _eval_int_expr(raw_args[0])
        if iv0 is not None:
            return [str(iv0)] + e1
        return None
    return None


def _build_array_tokens(elems: list[str | None]) -> list[Token]:
    out: list[Token] = [Token("IDENT", "ARRAY", quoted=False), Token("OP", "[")]
    for idx, el in enumerate(elems):
        if idx > 0:
            out.append(Token("OP", ","))
        if el is None:
            out.append(Token("IDENT", "null", quoted=False))
        else:
            out.append(Token("STR", el, quoted=True))
    out.append(Token("OP", "]"))
    return out


_FOLDABLE_ARRAY_FUNCS = frozenset({
    "string_to_array", "regexp_match", "regexp_split_to_array",
    "array_cat", "array_append", "array_prepend",
})

_FOLDABLE_FUNCS = frozenset({
    "chr", "concat", "concat_ws", "format", "reverse", "replace",
    "translate", "overlay", "substr", "substring", "left", "right",
    "lpad", "rpad", "repeat", "array_to_string", "regexp_replace",
    "regexp_substr", "quote_ident", "quote_literal", "quote_nullable",
    "coalesce", "nullif", "split_part", "textcat", "initcap",
    "lower", "upper", "btrim", "ltrim", "rtrim", "trim", "decode",
    "encode", "convert_from", "convert_to",
})

# SQL clause keywords after which `(` begins a parenthesized expression, NOT a function call.
_SQL_PAREN_KEYWORDS = frozenset({
    "select", "return", "where", "and", "or", "not", "in", "values",
    "case", "when", "then", "else", "as", "is", "from", "having",
    "set", "using", "check", "default", "perform", "raise", "if",
    "elsif", "elseif", "while", "until", "on", "by", "between",
    "like", "ilike", "similar", "distinct", "all", "any", "some",
    "exists", "into", "do",
})


def _eval_const_bool(toks: list[Token]) -> bool | None:
    """Evaluate simple constant SQL boolean conditions for constant CASE folding,
    including matching outer parentheses, unary ``NOT``, and ``AND``/``OR``."""
    if not toks:
        return None
    # Unwrap matching outer parentheses `( ... )`
    while len(toks) >= 2 and toks[0] == Token("OP", "(") and toks[-1] == Token("OP", ")"):
        depth = 0
        wraps = True
        for idx, tk in enumerate(toks):
            if tk == Token("OP", "("):
                depth += 1
            elif tk == Token("OP", ")"):
                depth -= 1
                if depth == 0 and idx < len(toks) - 1:
                    wraps = False
                    break
        if wraps and depth == 0:
            toks = toks[1:-1]
            continue
        break
    if not toks:
        return None
    # Depth-0 `OR` / `AND`
    for logical_op in ("or", "and"):
        depth = 0
        for idx, tk in enumerate(toks):
            if tk == Token("OP", "("):
                depth += 1
            elif tk == Token("OP", ")"):
                depth -= 1
            elif depth == 0 and tk.kind == "IDENT" and not tk.quoted and normalize_ident(tk.value) == logical_op:
                lv = _eval_const_bool(toks[:idx])
                rv = _eval_const_bool(toks[idx + 1 :])
                if lv is not None and rv is not None:
                    return (lv or rv) if logical_op == "or" else (lv and rv)
                return None
    # Leading unary `NOT <expr>`
    if toks[0].kind == "IDENT" and not toks[0].quoted and normalize_ident(toks[0].value) == "not":
        inner = _eval_const_bool(toks[1:])
        return (not inner) if inner is not None else None
    if len(toks) == 1 and toks[0].kind == "IDENT" and not toks[0].quoted:
        kw = normalize_ident(toks[0].value)
        if kw == "true":
            return True
        if kw == "false":
            return False
        return None
    # `x IS [NOT] NULL`
    if (
        len(toks) >= 3
        and toks[-2].kind == "IDENT"
        and normalize_ident(toks[-2].value) == "is"
        and toks[-1].kind == "IDENT"
        and normalize_ident(toks[-1].value) == "null"
    ):
        lhs = toks[:-2]
        if _is_sql_null(lhs):
            return True
        if _single_str(lhs) is not None or _eval_int_expr(lhs) is not None:
            return False
        return None
    if (
        len(toks) >= 4
        and toks[-3].kind == "IDENT"
        and normalize_ident(toks[-3].value) == "is"
        and toks[-2].kind == "IDENT"
        and normalize_ident(toks[-2].value) == "not"
        and toks[-1].kind == "IDENT"
        and normalize_ident(toks[-1].value) == "null"
    ):
        lhs = toks[:-3]
        if _is_sql_null(lhs):
            return False
        if _single_str(lhs) is not None or _eval_int_expr(lhs) is not None:
            return True
        return None
    # Binary comparison `lhs op rhs` at depth 0
    depth = 0
    for idx, tk in enumerate(toks):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth -= 1
        elif depth == 0 and tk.kind == "OP" and tk.value in ("=", "<>", "!=", "<", "<=", ">", ">="):
            lhs_t, rhs_t = toks[:idx], toks[idx + 1 :]
            li, ri = _eval_int_expr(lhs_t), _eval_int_expr(rhs_t)
            if li is not None and ri is not None:
                op = tk.value
                if op == "=":
                    return li == ri
                if op in ("<>", "!="):
                    return li != ri
                if op == "<":
                    return li < ri
                if op == "<=":
                    return li <= ri
                if op == ">":
                    return li > ri
                if op == ">=":
                    return li >= ri
            ls, rs = _single_str(lhs_t), _single_str(rhs_t)
            if ls is not None and rs is not None:
                op = tk.value
                if op == "=":
                    return ls == rs
                if op in ("<>", "!="):
                    return ls != rs
                if op == "<":
                    return ls < rs
                if op == "<=":
                    return ls <= rs
                if op == ">":
                    return ls > rs
                if op == ">=":
                    return ls >= rs
            return None
    return None


def _try_fold_case(toks: list[Token]) -> list[Token] | None:
    """Fold an innermost ``CASE ... END`` token slice when its branch condition is constant."""
    # Split top-level WHEN / THEN / ELSE clauses inside `toks[1:-1]`
    body = toks[1:-1]
    depth = 0
    when_idxs: list[int] = []
    then_idxs: list[int] = []
    else_idx = -1
    for idx, tk in enumerate(body):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth -= 1
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
            kw = normalize_ident(tk.value)
            if kw == "when":
                when_idxs.append(idx)
            elif kw == "then":
                then_idxs.append(idx)
            elif kw == "else" and else_idx == -1:
                else_idx = idx
    if not when_idxs or len(when_idxs) != len(then_idxs):
        return None
    subject = body[: when_idxs[0]]
    else_toks = body[else_idx + 1 :] if else_idx != -1 else [Token("IDENT", "null", quoted=False)]

    # Simple CASE `CASE <subject> WHEN <val> THEN <res>`
    if subject:
        subj_int = _eval_int_expr(subject)
        subj_str = _single_str(subject)
        if subj_int is None and subj_str is None:
            return None
        for b_i, (wi, ti) in enumerate(zip(when_idxs, then_idxs)):
            cond_toks = body[wi + 1 : ti]
            res_end = when_idxs[b_i + 1] if b_i + 1 < len(when_idxs) else (else_idx if else_idx != -1 else len(body))
            res_toks = body[ti + 1 : res_end]
            if subj_int is not None:
                ci = _eval_int_expr(cond_toks)
                if ci is None:
                    return None
                if ci == subj_int:
                    return res_toks
            else:
                cs = _single_str(cond_toks)
                if cs is None:
                    return None
                if cs == subj_str:
                    return res_toks
        return else_toks

    # Searched CASE `CASE WHEN <cond> THEN <res>`
    for b_i, (wi, ti) in enumerate(zip(when_idxs, then_idxs)):
        cond_toks = body[wi + 1 : ti]
        res_end = when_idxs[b_i + 1] if b_i + 1 < len(when_idxs) else (else_idx if else_idx != -1 else len(body))
        res_toks = body[ti + 1 : res_end]
        cv = _eval_const_bool(cond_toks)
        if cv is None:
            return None
        if cv:
            return res_toks
    return else_toks


_SUBQUERY_STOP_KEYWORDS = frozenset({
    "from", "where", "group", "having", "order", "limit", "offset", "fetch",
    "union", "intersect", "except", "for", "window", "join", "inner", "left",
    "right", "full", "cross", "natural", "lateral", "on", "using", "into",
    "returning", "values", "set", "then", "else", "end",
})


def _find_matching_delim(toks: list[Token], open_idx: int, open_op: str, close_op: str) -> int:
    """Return index immediately AFTER matching ``close_op``, or -1 if unclosed."""
    depth = 1
    j = open_idx + 1
    n = len(toks)
    while j < n and depth > 0:
        if toks[j] == Token("OP", open_op):
            depth += 1
        elif toks[j] == Token("OP", close_op):
            depth -= 1
        j += 1
    return j if depth == 0 else -1


def _parse_const_scalar(toks: list[Token]) -> tuple[bool, str | int | None]:
    """Parse a constant scalar cell for VALUES/SELECT rows -> ``(ok, val)``."""
    if not toks:
        return False, None
    if _is_sql_null(toks):
        return True, None
    s = _single_str(toks)
    if s is not None:
        return True, s
    iv = _eval_int_expr(toks)
    if iv is not None:
        return True, iv
    return False, None


def _resolve_col_index(
    expr_toks: list[Token], col_names: list[str], table_alias: str | None
) -> int | None:
    """Resolve ``col`` or ``alias.col`` (with optional parens / benign casts) to column index."""
    cleaned = _strip_benign_casts(expr_toks)
    while (
        len(cleaned) >= 3
        and cleaned[0] == Token("OP", "(")
        and _find_matching_delim(cleaned, 0, "(", ")") == len(cleaned)
    ):
        cleaned = _strip_benign_casts(cleaned[1:-1])
    if len(cleaned) == 1 and cleaned[0].kind == "IDENT":
        cname = normalize_ident(cleaned[0].value)
        if cname in col_names:
            return col_names.index(cname)
        return None
    if (
        len(cleaned) == 3
        and cleaned[0].kind == "IDENT"
        and cleaned[1] == Token("OP", ".")
        and cleaned[2].kind == "IDENT"
    ):
        aname = normalize_ident(cleaned[0].value)
        cname = normalize_ident(cleaned[2].value)
        if cname in col_names and (table_alias is None or aname == table_alias):
            return col_names.index(cname)
    return None


def _sort_rows(
    rows: list[tuple[str | int | None, ...]],
    col_names: list[str],
    table_alias: str | None,
    order_toks: list[Token],
) -> list[tuple[str | int | None, ...]] | None:
    """Sort constant rows according to SQL ``ORDER BY item1 [ASC|DESC] [NULLS FIRST|LAST], ...``."""
    items = _split_call_args(order_toks)
    if not items:
        return None
    keys: list[tuple[int, bool, bool]] = []  # (col_idx, desc, nulls_first)
    for item in items:
        toks = list(item)
        if not toks:
            return None
        desc = False
        nulls_first: bool | None = None
        # Optional trailing `NULLS FIRST` / `NULLS LAST`
        if (
            len(toks) >= 2
            and toks[-2].kind == "IDENT"
            and not toks[-2].quoted
            and normalize_ident(toks[-2].value) == "nulls"
            and toks[-1].kind == "IDENT"
            and not toks[-1].quoted
            and normalize_ident(toks[-1].value) in ("first", "last")
        ):
            nulls_first = normalize_ident(toks[-1].value) == "first"
            toks = toks[:-2]
        # Optional trailing `ASC` / `DESC`
        if (
            toks
            and toks[-1].kind == "IDENT"
            and not toks[-1].quoted
            and normalize_ident(toks[-1].value) in ("asc", "desc")
        ):
            desc = normalize_ident(toks[-1].value) == "desc"
            toks = toks[:-1]
        if nulls_first is None:
            nulls_first = desc  # PG default: ASC -> NULLS LAST, DESC -> NULLS FIRST
        cidx = _resolve_col_index(toks, col_names, table_alias)
        if cidx is None:
            # Check 1-based positional ORDER BY column index (e.g. `ORDER BY 1`)
            iv = _eval_int_expr(toks)
            if iv is not None and 1 <= iv <= len(col_names):
                cidx = iv - 1
            else:
                return None
        keys.append((cidx, desc, nulls_first))

    out = list(rows)
    # Stable sort from least-significant key to most-significant key
    for cidx, desc, nulls_first in reversed(keys):
        non_nulls = [r for r in out if r[cidx] is not None]
        nulls = [r for r in out if r[cidx] is None]
        try:
            non_nulls.sort(key=lambda r: r[cidx], reverse=desc)
        except TypeError:
            non_nulls.sort(key=lambda r: str(r[cidx]), reverse=desc)
        out = (nulls + non_nulls) if nulls_first else (non_nulls + nulls)
    return out


def _parse_values_rows(toks: list[Token]) -> list[tuple[str | int | None, ...]] | None:
    """Parse ``VALUES (a, b), (c, d)`` into a list of constant tuples."""
    if not toks or toks[0].kind != "IDENT" or toks[0].quoted or normalize_ident(toks[0].value) != "values":
        return None
    rows: list[tuple[str | int | None, ...]] = []
    j = 1
    n = len(toks)
    while j < n:
        if toks[j] != Token("OP", "("):
            return None
        end_p = _find_matching_delim(toks, j, "(", ")")
        if end_p == -1:
            return None
        parts = _split_call_args(toks[j + 1 : end_p - 1])
        if not parts:
            return None
        row: list[str | int | None] = []
        for p in parts:
            ok, val = _parse_const_scalar(p)
            if not ok:
                return None
            row.append(val)
        rows.append(tuple(row))
        j = end_p
        if j < n and toks[j] == Token("OP", ","):
            j += 1
            continue
        break
    if j != n or not rows:
        return None
    width = len(rows[0])
    if any(len(r) != width for r in rows):
        return None
    return rows


def _parse_union_rows(
    toks: list[Token],
) -> tuple[list[str], list[tuple[str | int | None, ...]]] | None:
    """Parse ``SELECT ... [UNION [ALL] SELECT ...]* [ORDER BY ...]`` into ``(col_names, rows)``."""
    # Optional trailing depth-0 ORDER BY on the subquery itself
    order_toks: list[Token] | None = None
    depth = 0
    for idx, tk in enumerate(toks):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth -= 1
        elif (
            depth == 0
            and tk.kind == "IDENT"
            and not tk.quoted
            and normalize_ident(tk.value) == "order"
            and idx + 1 < len(toks)
            and toks[idx + 1].kind == "IDENT"
            and not toks[idx + 1].quoted
            and normalize_ident(toks[idx + 1].value) == "by"
        ):
            order_toks = toks[idx + 2 :]
            toks = toks[:idx]
            break

    # Split depth-0 UNION [ALL] branches
    branches: list[list[Token]] = []
    union_is_all: list[bool] = []
    cur: list[Token] = []
    depth = 0
    idx = 0
    while idx < len(toks):
        tk = toks[idx]
        if tk == Token("OP", "("):
            depth += 1
            cur.append(tk)
            idx += 1
        elif tk == Token("OP", ")"):
            depth -= 1
            cur.append(tk)
            idx += 1
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted and normalize_ident(tk.value) == "union":
            branches.append(cur)
            cur = []
            idx += 1
            if idx < len(toks) and toks[idx].kind == "IDENT" and not toks[idx].quoted and normalize_ident(toks[idx].value) == "all":
                union_is_all.append(True)
                idx += 1
            else:
                if idx < len(toks) and toks[idx].kind == "IDENT" and not toks[idx].quoted and normalize_ident(toks[idx].value) == "distinct":
                    idx += 1
                union_is_all.append(False)
        else:
            cur.append(tk)
            idx += 1
    branches.append(cur)
    if not branches:
        return None

    col_names: list[str] = []
    rows: list[tuple[str | int | None, ...]] = []
    for b_idx, br in enumerate(branches):
        # Unwrap optional parens around a branch
        while (
            len(br) >= 3
            and br[0] == Token("OP", "(")
            and _find_matching_delim(br, 0, "(", ")") == len(br)
        ):
            br = br[1:-1]
        if not br or br[0].kind != "IDENT" or br[0].quoted or normalize_ident(br[0].value) != "select":
            return None
        sel_body = br[1:]
        if sel_body and sel_body[0].kind == "IDENT" and not sel_body[0].quoted and normalize_ident(sel_body[0].value) in ("all", "distinct"):
            sel_body = sel_body[1:]
        # Bail if branch has its own FROM/WHERE
        d0 = 0
        for tk in sel_body:
            if tk == Token("OP", "("):
                d0 += 1
            elif tk == Token("OP", ")"):
                d0 -= 1
            elif d0 == 0 and tk.kind == "IDENT" and not tk.quoted and normalize_ident(tk.value) in ("from", "where"):
                return None
        exprs = _split_call_args(sel_body)
        if not exprs:
            return None
        row: list[str | int | None] = []
        for c_i, ex in enumerate(exprs):
            if not ex:
                return None
            alias_name: str | None = None
            val_toks = ex
            if (
                len(ex) >= 3
                and ex[-2].kind == "IDENT"
                and not ex[-2].quoted
                and normalize_ident(ex[-2].value) == "as"
                and ex[-1].kind == "IDENT"
            ):
                alias_name = normalize_ident(ex[-1].value)
                val_toks = ex[:-2]
            elif (
                len(ex) >= 2
                and ex[-1].kind == "IDENT"
                and (ex[-1].quoted or normalize_ident(ex[-1].value) not in _SUBQUERY_STOP_KEYWORDS)
                and ex[-2].kind in ("STR", "NUM")
            ):
                alias_name = normalize_ident(ex[-1].value)
                val_toks = ex[:-1]
            ok, val = _parse_const_scalar(val_toks)
            if not ok:
                return None
            row.append(val)
            if b_idx == 0:
                col_names.append(alias_name or f"column{c_i + 1}")
        if len(row) != len(col_names):
            return None
        tup = tuple(row)
        if b_idx > 0 and not union_is_all[b_idx - 1]:
            if tup not in rows:
                rows.append(tup)
        else:
            rows.append(tup)

    if order_toks is not None:
        sorted_rows = _sort_rows(rows, col_names, None, order_toks)
        if sorted_rows is None:
            return None
        rows = sorted_rows
    return col_names, rows


def _parse_from_row_source(
    work: list[Token], start: int
) -> tuple[list[str], list[tuple[str | int | None, ...]], str | None, int] | None:
    """Parse a constant ``FROM`` row source: ``(VALUES ...)``, ``unnest(...)``,
    or ``(SELECT ... UNION [ALL] ...)`` with optional ``[AS] alias [(col1, ...)]``."""
    n = len(work)
    if start >= n:
        return None
    col_names: list[str]
    rows: list[tuple[str | int | None, ...]]
    is_unnest = False
    with_ord = False
    j = start

    # Case 1: `[pg_catalog.](unnest | string_to_table | regexp_split_to_table)(...) [WITH ORDINALITY]`
    srf_name: str | None = None
    srf_lparen = -1
    if (
        work[j].kind == "IDENT"
        and normalize_ident(work[j].value) in ("unnest", "string_to_table", "regexp_split_to_table")
        and j + 1 < n
        and work[j + 1] == Token("OP", "(")
    ):
        srf_name = normalize_ident(work[j].value)
        srf_lparen = j + 1
    elif (
        work[j].kind == "IDENT"
        and normalize_ident(work[j].value) == "pg_catalog"
        and j + 3 < n
        and work[j + 1] == Token("OP", ".")
        and work[j + 2].kind == "IDENT"
        and normalize_ident(work[j + 2].value) in ("unnest", "string_to_table", "regexp_split_to_table")
        and work[j + 3] == Token("OP", "(")
    ):
        srf_name = normalize_ident(work[j + 2].value)
        srf_lparen = j + 3

    if srf_name is not None and srf_lparen != -1:
        end_p = _find_matching_delim(work, srf_lparen, "(", ")")
        if end_p == -1:
            return None
        srf_inner = work[srf_lparen + 1 : end_p - 1]
        if srf_name == "unnest":
            elems = _eval_pg_array_elements(srf_inner)
        elif srf_name == "string_to_table":
            res_arr = _eval_array_func("string_to_array", srf_inner)
            elems = res_arr if isinstance(res_arr, list) else None
        else:
            res_arr = _eval_array_func("regexp_split_to_array", srf_inner)
            elems = res_arr if isinstance(res_arr, list) else None
        if elems is None:
            return None
        is_unnest = True
        j = end_p
        if (
            j + 1 < n
            and work[j].kind == "IDENT"
            and not work[j].quoted
            and normalize_ident(work[j].value) == "with"
            and work[j + 1].kind == "IDENT"
            and not work[j + 1].quoted
            and normalize_ident(work[j + 1].value) == "ordinality"
        ):
            with_ord = True
            j += 2
        if with_ord:
            rows = [(el, idx + 1) for idx, el in enumerate(elems)]
            col_names = [srf_name, "ordinality"]
        else:
            rows = [(el,) for el in elems]
            col_names = [srf_name]
    elif work[j] == Token("OP", "("):
        end_p = _find_matching_delim(work, j, "(", ")")
        if end_p == -1:
            return None
        inner = work[j + 1 : end_p - 1]
        v_rows = _parse_values_rows(inner)
        if v_rows is not None:
            rows = v_rows
            col_names = [f"column{k + 1}" for k in range(len(rows[0]))]
            j = end_p
        else:
            u_res = _parse_union_rows(inner)
            if u_res is None:
                return None
            col_names, rows = u_res
            j = end_p
    else:
        return None

    # Optional `[AS] alias [(col1, col2, ...)]`
    table_alias: str | None = None
    if j < n and work[j].kind == "IDENT" and not work[j].quoted and normalize_ident(work[j].value) == "as":
        if j + 1 < n and work[j + 1].kind == "IDENT":
            table_alias = normalize_ident(work[j + 1].value)
            j += 2
    elif (
        j < n
        and work[j].kind == "IDENT"
        and (work[j].quoted or normalize_ident(work[j].value) not in _SUBQUERY_STOP_KEYWORDS)
    ):
        table_alias = normalize_ident(work[j].value)
        j += 1

    if table_alias is not None and j < n and work[j] == Token("OP", "("):
        end_cols = _find_matching_delim(work, j, "(", ")")
        if end_cols != -1:
            c_parts = _split_call_args(work[j + 1 : end_cols - 1])
            if c_parts and all(len(cp) == 1 and cp[0].kind == "IDENT" for cp in c_parts):
                explicit_cols = [normalize_ident(cp[0].value) for cp in c_parts]
                if len(explicit_cols) == len(col_names):
                    col_names = explicit_cols
                    j = end_cols
    elif is_unnest and table_alias is not None and not with_ord:
        # In PG, `FROM unnest(...) AS x` names both table alias and sole column `x`
        col_names = [table_alias]

    return col_names, rows, table_alias, j


def _eval_row_val_expr(
    expr_toks: list[Token],
    col_names: list[str],
    table_alias: str | None,
    row: tuple[str | int | None, ...],
) -> tuple[bool, str | None]:
    """Evaluate a column or wrapped scalar expression (e.g. ``coalesce(b, '')``,
    ``btrim(t.b)``, ``lower(b)``, ``upper(b)``) for one constant row."""
    # Substitute `alias.col` and bare `col` (never replacing function names before `(`)
    sub: list[Token] = []
    i, n = 0, len(expr_toks)
    while i < n:
        tk = expr_toks[i]
        if (
            tk.kind == "IDENT"
            and i + 2 < n
            and expr_toks[i + 1] == Token("OP", ".")
            and expr_toks[i + 2].kind == "IDENT"
            and not (i + 3 < n and expr_toks[i + 3] == Token("OP", "("))
        ):
            aname = normalize_ident(tk.value)
            cname = normalize_ident(expr_toks[i + 2].value)
            if cname in col_names and (table_alias is None or aname == table_alias):
                val = row[col_names.index(cname)]
                if val is None:
                    sub.append(Token("IDENT", "null", quoted=False))
                else:
                    sub.append(Token("STR", str(val), quoted=True))
                i += 3
                continue
        if (
            tk.kind == "IDENT"
            and not (i + 1 < n and expr_toks[i + 1] == Token("OP", "("))
            and not (sub and sub[-1] == Token("OP", "."))
        ):
            cname = normalize_ident(tk.value)
            if cname in col_names:
                val = row[col_names.index(cname)]
                if val is None:
                    sub.append(Token("IDENT", "null", quoted=False))
                else:
                    sub.append(Token("STR", str(val), quoted=True))
                i += 1
                continue
        sub.append(tk)
        i += 1

    # Bounded fixpoint fold of scalar functions & `||` on the substituted expression
    work = sub
    for _ in range(8):
        changed = False
        nxt: list[Token] = []
        k, m = 0, len(work)
        while k < m:
            if work[k].kind == "STR" and k + 1 < m and work[k + 1] == Token("OP", "::"):
                end_c = _match_safe_cast_at(work, k + 1)
                if end_c is not None:
                    nxt.append(work[k])
                    k = end_c
                    changed = True
                    continue
            if work[k].kind == "STR" and k + 2 < m and work[k + 1] == Token("OP", "||") and work[k + 2].kind == "STR":
                nxt.append(Token("STR", work[k].value + work[k + 2].value, quoted=True))
                k += 3
                changed = True
                continue
            fn_name: str | None = None
            lparen = -1
            if (
                work[k].kind == "IDENT"
                and k + 3 < m
                and normalize_ident(work[k].value) == "pg_catalog"
                and work[k + 1] == Token("OP", ".")
                and work[k + 2].kind == "IDENT"
                and work[k + 3] == Token("OP", "(")
            ):
                cand = normalize_ident(work[k + 2].value)
                if cand in _FOLDABLE_FUNCS:
                    fn_name = cand
                    lparen = k + 3
            elif work[k].kind == "IDENT" and k + 1 < m and work[k + 1] == Token("OP", "("):
                cand = normalize_ident(work[k].value)
                if cand in _FOLDABLE_FUNCS:
                    fn_name = cand
                    lparen = k + 1
            if fn_name is not None:
                end_call = _find_matching_delim(work, lparen, "(", ")")
                if end_call != -1:
                    ev = _eval_string_func(fn_name, work[lparen + 1 : end_call - 1])
                    if ev is _SQL_NULL:
                        nxt.append(Token("IDENT", "null", quoted=False))
                        k = end_call
                        changed = True
                        continue
                    if isinstance(ev, str):
                        nxt.append(Token("STR", ev, quoted=True))
                        k = end_call
                        changed = True
                        continue
            nxt.append(work[k])
            k += 1
        work = nxt
        if not changed:
            break

    if _is_sql_null(work):
        return True, None
    s = _single_str(work)
    if s is not None:
        return True, s
    return False, None


def _eval_agg_call(
    agg_name: str,
    inner: list[Token],
    col_names: list[str],
    rows: list[tuple[str | int | None, ...]],
    table_alias: str | None,
) -> tuple[list[Token], list[str]] | None:
    """Evaluate ``string_agg(...)`` or ``array_agg(...)`` over constant ``rows``."""
    # Split off trailing depth-0 `ORDER BY ...` inside the aggregate call
    order_toks: list[Token] | None = None
    depth = 0
    arg_body = inner
    for idx, tk in enumerate(inner):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth -= 1
        elif (
            depth == 0
            and tk.kind == "IDENT"
            and not tk.quoted
            and normalize_ident(tk.value) == "order"
            and idx + 1 < len(inner)
            and inner[idx + 1].kind == "IDENT"
            and not inner[idx + 1].quoted
            and normalize_ident(inner[idx + 1].value) == "by"
        ):
            order_toks = inner[idx + 2 :]
            arg_body = inner[:idx]
            break

    distinct = False
    if (
        arg_body
        and arg_body[0].kind == "IDENT"
        and not arg_body[0].quoted
        and normalize_ident(arg_body[0].value) in ("distinct", "all")
    ):
        distinct = normalize_ident(arg_body[0].value) == "distinct"
        arg_body = arg_body[1:]

    args = _split_call_args(arg_body)
    if agg_name == "string_agg":
        if len(args) != 2:
            return None
        sep = _single_str(args[1])
        if sep is None:
            return None
        val_expr = args[0]
    elif agg_name == "array_agg":
        if len(args) != 1:
            return None
        sep = None
        val_expr = args[0]
    else:
        return None

    work_rows = list(rows)
    if order_toks is not None:
        sorted_rows = _sort_rows(work_rows, col_names, table_alias, order_toks)
        if sorted_rows is None:
            return None
        work_rows = sorted_rows

    cidx = _resolve_col_index(val_expr, col_names, table_alias)
    vals: list[str | None] = []
    if cidx is not None:
        for r in work_rows:
            raw = r[cidx]
            vals.append(None if raw is None else str(raw))
    else:
        for r in work_rows:
            ok, ev_val = _eval_row_val_expr(val_expr, col_names, table_alias, r)
            if not ok:
                return None
            vals.append(ev_val)

    if distinct:
        deduped: list[str | None] = []
        seen_v: set[str | None] = set()
        for v in vals:
            if v not in seen_v:
                seen_v.add(v)
                deduped.append(v)
        vals = deduped

    if agg_name == "string_agg":
        assert sep is not None
        non_null = [v for v in vals if v is not None]
        if not non_null:
            return [Token("IDENT", "null", quoted=False)], []
        joined = sep.join(non_null)
        return [Token("STR", joined, quoted=True)], [joined]

    # array_agg -> synthetic ARRAY[...] tokens
    return _build_array_tokens(vals), [v for v in vals if v is not None]


def _try_fold_select_agg(
    work: list[Token], i: int
) -> tuple[list[Token], int, list[str]] | None:
    """Fold ``SELECT <... string_agg/array_agg(...) ...> FROM <const row source>``
    inside the fixpoint loop so surrounding expressions (``||``, ``array_to_string``,
    ``(SELECT ...) || 'int'``, ``reverse(...)``) fold completely."""
    n = len(work)
    if work[i].kind != "IDENT" or work[i].quoted or normalize_ident(work[i].value) != "select":
        return None
    # Locate top-level FROM for this SELECT (abort if nested SELECT appears before FROM)
    depth = 0
    from_idx = -1
    has_agg = False
    j = i + 1
    while j < n:
        tk = work[j]
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            if depth == 0:
                break
            depth -= 1
        elif depth == 0 and tk == Token("OP", ";"):
            break
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
            kw = normalize_ident(tk.value)
            if kw == "from":
                from_idx = j
                break
            if kw in ("union", "intersect", "except", "select"):
                break
        if tk.kind == "IDENT" and normalize_ident(tk.value) in ("string_agg", "array_agg"):
            has_agg = True
        j += 1
    if from_idx == -1 or not has_agg:
        return None

    parsed_from = _parse_from_row_source(work, from_idx + 1)
    if parsed_from is None:
        return None
    col_names, rows, table_alias, end_from = parsed_from

    # Replace string_agg(...) and array_agg(...) calls inside select_list
    select_list = work[i + 1 : from_idx]
    new_sel: list[Token] = []
    folded_strs: list[str] = []
    replaced_any = False
    k = 0
    m = len(select_list)
    while k < m:
        agg_name: str | None = None
        lparen = -1
        if (
            select_list[k].kind == "IDENT"
            and k + 3 < m
            and normalize_ident(select_list[k].value) == "pg_catalog"
            and select_list[k + 1] == Token("OP", ".")
            and select_list[k + 2].kind == "IDENT"
            and select_list[k + 3] == Token("OP", "(")
        ):
            cand = normalize_ident(select_list[k + 2].value)
            if cand in ("string_agg", "array_agg"):
                agg_name = cand
                lparen = k + 3
        elif (
            select_list[k].kind == "IDENT"
            and k + 1 < m
            and select_list[k + 1] == Token("OP", "(")
        ):
            cand = normalize_ident(select_list[k].value)
            if cand in ("string_agg", "array_agg"):
                agg_name = cand
                lparen = k + 1
        if agg_name is not None:
            end_agg = _find_matching_delim(select_list, lparen, "(", ")")
            if end_agg != -1:
                ev = _eval_agg_call(
                    agg_name,
                    select_list[lparen + 1 : end_agg - 1],
                    col_names,
                    rows,
                    table_alias,
                )
                if ev is not None:
                    rep_toks, extra_strs = ev
                    new_sel.extend(rep_toks)
                    folded_strs.extend(extra_strs)
                    replaced_any = True
                    k = end_agg
                    continue
        new_sel.append(select_list[k])
        k += 1

    if not replaced_any:
        return None

    # Drop `FROM <row_source>` cleanly when the query terminates here (so `(SELECT ...)` collapses!)
    if end_from == n or work[end_from] in (Token("OP", ")"), Token("OP", ";")):
        return [work[i]] + new_sel, end_from, folded_strs
    return [work[i]] + new_sel + work[from_idx:end_from], end_from, folded_strs


def _eval_array_subscript(
    elems: list[str | None], sub_toks: list[Token]
) -> tuple[list[Token], list[str]] | None:
    """Evaluate 1-based PG array indexing ``[idx]`` OR slicing ``[lo:hi]``."""
    depth = 0
    colon_idx = -1
    for idx, tk in enumerate(sub_toks):
        if tk in (Token("OP", "("), Token("OP", "[")):
            depth += 1
        elif tk in (Token("OP", ")"), Token("OP", "]")):
            depth -= 1
        elif depth == 0 and tk == Token("OP", ":"):
            colon_idx = idx
            break
    if colon_idx != -1:
        lo_toks = sub_toks[:colon_idx]
        hi_toks = sub_toks[colon_idx + 1 :]
        lo = 1 if not lo_toks else _eval_int_expr(lo_toks)
        hi = len(elems) if not hi_toks else _eval_int_expr(hi_toks)
        if lo is None or hi is None:
            return None
        start0 = max(0, lo - 1)
        end0 = min(len(elems), hi)
        sliced = elems[start0:end0] if start0 < end0 else []
        return _build_array_tokens(sliced), [el for el in sliced if el is not None]
    idx_val = _eval_int_expr(sub_toks)
    if idx_val is None:
        return None
    if 1 <= idx_val <= len(elems) and elems[idx_val - 1] is not None:
        el = elems[idx_val - 1]
        assert el is not None
        return [Token("STR", el, quoted=True)], [el]
    return [Token("IDENT", "null", quoted=False)], []


def _skip_optional_array_cast(toks: list[Token], pos: int) -> int:
    """Advance past optional ``::[pg_catalog.]<safe_type>[(typmod)][]`` or ``::_text``."""
    n = len(toks)
    j = pos
    while j < n and toks[j] == Token("OP", "::"):
        k = j + 1
        if (
            k + 2 < n
            and toks[k].kind == "IDENT"
            and normalize_ident(toks[k].value) == "pg_catalog"
            and toks[k + 1] == Token("OP", ".")
        ):
            k += 2
        if (
            k < n
            and toks[k].kind == "IDENT"
            and toks[k].value.startswith("_")
            and normalize_ident(toks[k].value).lstrip("_") in _SAFE_CAST_TYPES
        ):
            j = k + 1
            continue
        tmatch = _match_safe_type_at(toks, j + 1)
        if (
            tmatch is not None
            and tmatch[1] + 1 < n
            and toks[tmatch[1]] == Token("OP", "[")
            and toks[tmatch[1] + 1] == Token("OP", "]")
        ):
            j = tmatch[1] + 2
            continue
        break
    return j


def extract_all_strings(tokens: list[Token]) -> list[str]:
    """Return every raw string literal AND every constant-folded string value
    (including hex/octal/JSON-unicode/XML-entity/bit/bytea-hex decoded strings)
    from ``tokens``."""
    collected: list[str] = []
    seen: set[str] = set()

    def _add(val: str) -> None:
        if val not in seen:
            seen.add(val)
            collected.append(val)
        # 1. PG hex bytea literal format `\x706f696e74`
        if val.startswith(("\\x", "\\X")) and len(val) >= 6:
            decoded = _decode_pg_bytea_hex_or_escape(val, "hex")
            if decoded and decoded not in seen:
                seen.add(decoded)
                collected.append(decoded)
        # 2. PG bytea octal escapes `\160\157\151\156\164`
        if len(_OCTAL_ESC_RE.findall(val)) >= 2:
            oct_dec = _decode_c_escape_string(val)
            if oct_dec and oct_dec != val and oct_dec not in seen:
                seen.add(oct_dec)
                collected.append(oct_dec)
        # 3. JSON `\uXXXX` escapes (e.g. `'"\u0070\u006fint"'::jsonb`)
        json_dec = _decode_json_unicode_escapes(val)
        if json_dec and json_dec != val and json_dec not in seen:
            seen.add(json_dec)
            collected.append(json_dec)
        # 4. XML/HTML numeric & named character entities (`&#x70;`, `&#112;`, etc.)
        if "&#" in val or ("&" in val and ";" in val):
            xml_dec = html.unescape(val)
            if xml_dec and xml_dec != val and xml_dec not in seen:
                seen.add(xml_dec)
                collected.append(xml_dec)

    for tok in tokens:
        if tok.kind == "STR":
            _add(tok.value)
        elif tok.kind == "HEXSTR":
            decoded = _decode_pg_bytea_hex_or_escape(tok.value, "hex")
            if decoded:
                _add(decoded)
        elif tok.kind == "BITSTR":
            bits = re.sub(r"\s+", "", tok.value)
            if len(bits) >= 16 and len(bits) % 8 == 0 and set(bits) <= {"0", "1"}:
                raw_bytes = bytes(int(bits[k : k + 8], 2) for k in range(0, len(bits), 8))
                decoded = raw_bytes.decode("utf-8", errors="ignore")
                if decoded:
                    _add(decoded)

    # Scaled fixpoint constant-folding pass (min 64, scales with tokens, hard cap 512)
    work = list(tokens)
    max_rounds = min(512, max(64, len(tokens)))
    for _ in range(max_rounds):
        changed = False
        nxt: list[Token] = []
        i, n = 0, len(work)
        while i < n:
            # 0a. Collapse `OPERATOR([pg_catalog.]||)` -> `||`
            if (
                work[i].kind == "IDENT"
                and normalize_ident(work[i].value) == "operator"
                and i + 3 < n
                and work[i + 1] == Token("OP", "(")
            ):
                if work[i + 2] == Token("OP", "||") and work[i + 3] == Token("OP", ")"):
                    nxt.append(Token("OP", "||"))
                    i += 4
                    changed = True
                    continue
                if (
                    i + 5 < n
                    and work[i + 2].kind == "IDENT"
                    and normalize_ident(work[i + 2].value) == "pg_catalog"
                    and work[i + 3] == Token("OP", ".")
                    and work[i + 4] == Token("OP", "||")
                    and work[i + 5] == Token("OP", ")")
                ):
                    nxt.append(Token("OP", "||"))
                    i += 6
                    changed = True
                    continue

            # 0b. Typed-literal prefix `[pg_catalog.] <safe_type> [(typmod)] '...'`
            if (
                work[i].kind == "IDENT"
                and (not nxt or nxt[-1] not in (Token("OP", "::"), Token("OP", ".")))
            ):
                bytea_end = _is_bytea_type_at(work, i)
                if bytea_end is not None and bytea_end < n and work[bytea_end].kind == "STR":
                    dec_b = _decode_pg_bytea_input(work[bytea_end].value)
                    if dec_b is not None:
                        _add(dec_b.decode("utf-8", errors="ignore"))
                        nxt.append(Token("BYTES", dec_b.hex(), quoted=True))
                        i = bytea_end + 1
                        changed = True
                        continue
                tmatch = _match_safe_type_at(work, i)
                if tmatch is not None and tmatch[1] < n and work[tmatch[1]].kind == "STR":
                    cat, str_idx = tmatch
                    if cat == "str":
                        nxt.append(work[str_idx])
                        i = str_idx + 1
                        changed = True
                        continue
                    iv = _parse_pg_number_as_int(work[str_idx].value)
                    if iv is not None:
                        nxt.append(Token("NUM", str(iv)))
                        i = str_idx + 1
                        changed = True
                        continue

            # 0c. Fold innermost constant `CASE ... END`
            if (
                work[i].kind == "IDENT"
                and not work[i].quoted
                and normalize_ident(work[i].value) == "case"
            ):
                depth_case = 1
                j = i + 1
                nested_case = False
                while j < n and depth_case > 0:
                    if work[j].kind == "IDENT" and not work[j].quoted:
                        kw = normalize_ident(work[j].value)
                        if kw == "case":
                            nested_case = True
                            break
                        if kw == "end":
                            depth_case -= 1
                    j += 1
                if not nested_case and depth_case == 0:
                    folded_case = _try_fold_case(work[i:j])
                    if folded_case is not None:
                        s_case = _single_str(folded_case)
                        if s_case is not None:
                            _add(s_case)
                        nxt.extend(folded_case)
                        i = j
                        changed = True
                        continue

            # 0d. Fold `SELECT ... string_agg/array_agg(...) ... FROM <const row source>`
            if (
                work[i].kind == "IDENT"
                and not work[i].quoted
                and normalize_ident(work[i].value) == "select"
            ):
                sel_folded = _try_fold_select_agg(work, i)
                if sel_folded is not None:
                    rep_toks, next_i, extra_strs = sel_folded
                    for es in extra_strs:
                        _add(es)
                    nxt.extend(rep_toks)
                    i = next_i
                    changed = True
                    continue

            # 0e. Fold scalar subquery `(SELECT <STR|BYTES|NUM> [[AS] alias])` -> literal
            if (
                work[i] == Token("OP", "(")
                and i + 3 < n
                and work[i + 1].kind == "IDENT"
                and not work[i + 1].quoted
                and normalize_ident(work[i + 1].value) == "select"
                and (
                    not nxt
                    or nxt[-1].kind != "IDENT"
                    or normalize_ident(nxt[-1].value) in _SQL_PAREN_KEYWORDS
                )
            ):
                end_sq = _find_matching_delim(work, i, "(", ")")
                if end_sq != -1:
                    sq_body = work[i + 2 : end_sq - 1]
                    if (
                        sq_body
                        and sq_body[0].kind == "IDENT"
                        and not sq_body[0].quoted
                        and normalize_ident(sq_body[0].value) in ("all", "distinct")
                    ):
                        sq_body = sq_body[1:]
                    val_tok: Token | None = None
                    if len(sq_body) == 1 and sq_body[0].kind in ("STR", "BYTES", "NUM"):
                        val_tok = sq_body[0]
                    elif (
                        len(sq_body) == 3
                        and sq_body[0].kind in ("STR", "BYTES", "NUM")
                        and sq_body[1].kind == "IDENT"
                        and not sq_body[1].quoted
                        and normalize_ident(sq_body[1].value) == "as"
                        and sq_body[2].kind == "IDENT"
                    ):
                        val_tok = sq_body[0]
                    elif (
                        len(sq_body) == 2
                        and sq_body[0].kind in ("STR", "BYTES", "NUM")
                        and sq_body[1].kind == "IDENT"
                        and (sq_body[1].quoted or normalize_ident(sq_body[1].value) not in _SUBQUERY_STOP_KEYWORDS)
                    ):
                        val_tok = sq_body[0]
                    if val_tok is not None:
                        if val_tok.kind == "STR":
                            _add(val_tok.value)
                        nxt.append(val_tok)
                        i = end_sq
                        changed = True
                        continue
                    # Also collapse `(SELECT ARRAY[...] [[AS] alias])` -> `ARRAY[...]`
                    if (
                        len(sq_body) >= 3
                        and sq_body[0].kind == "IDENT"
                        and normalize_ident(sq_body[0].value) == "array"
                        and sq_body[1] == Token("OP", "[")
                    ):
                        end_sq_arr = _find_matching_delim(sq_body, 1, "[", "]")
                        if end_sq_arr != -1:
                            tail = sq_body[end_sq_arr:]
                            ok_tail = (
                                not tail
                                or (
                                    len(tail) == 2
                                    and tail[0].kind == "IDENT"
                                    and not tail[0].quoted
                                    and normalize_ident(tail[0].value) == "as"
                                    and tail[1].kind == "IDENT"
                                )
                                or (
                                    len(tail) == 1
                                    and tail[0].kind == "IDENT"
                                    and (tail[0].quoted or normalize_ident(tail[0].value) not in _SUBQUERY_STOP_KEYWORDS)
                                )
                            )
                            if ok_tail:
                                nxt.extend(sq_body[:end_sq_arr])
                                i = end_sq
                                changed = True
                                continue

            # 0f. Fold 1-based array indexing/slicing AND `ARRAY[...] || ARRAY[...]` / element concat
            if (
                work[i].kind == "IDENT"
                and normalize_ident(work[i].value) == "array"
                and i + 2 < n
                and work[i + 1] == Token("OP", "[")
            ):
                end_arr = _find_matching_delim(work, i + 1, "[", "]")
                if end_arr != -1:
                    after_arr = _skip_optional_array_cast(work, end_arr)
                    if after_arr < n and work[after_arr] == Token("OP", "["):
                        end_sub = _find_matching_delim(work, after_arr, "[", "]")
                        if end_sub != -1:
                            elems = _eval_pg_array_elements(work[i:end_arr])
                            if elems is not None:
                                sub_res = _eval_array_subscript(elems, work[after_arr + 1 : end_sub - 1])
                                if sub_res is not None:
                                    rep_toks, extra_strs = sub_res
                                    for es in extra_strs:
                                        _add(es)
                                    nxt.extend(rep_toks)
                                    i = end_sub
                                    changed = True
                                    continue
                    if after_arr + 1 < n and work[after_arr] == Token("OP", "||"):
                        lhs_elems = _eval_pg_array_elements(work[i:end_arr])
                        if lhs_elems is not None:
                            rhs_start = after_arr + 1
                            if (
                                work[rhs_start].kind == "IDENT"
                                and normalize_ident(work[rhs_start].value) == "array"
                                and rhs_start + 1 < n
                                and work[rhs_start + 1] == Token("OP", "[")
                            ):
                                end_rhs = _find_matching_delim(work, rhs_start + 1, "[", "]")
                                if end_rhs != -1:
                                    rhs_elems = _eval_pg_array_elements(work[rhs_start:end_rhs])
                                    if rhs_elems is not None:
                                        nxt.extend(_build_array_tokens(lhs_elems + rhs_elems))
                                        i = _skip_optional_array_cast(work, end_rhs)
                                        changed = True
                                        continue
                            elif work[rhs_start].kind == "STR":
                                nxt.extend(_build_array_tokens(lhs_elems + [work[rhs_start].value]))
                                i = rhs_start + 1
                                changed = True
                                continue
                            elif (
                                work[rhs_start].kind == "IDENT"
                                and not work[rhs_start].quoted
                                and normalize_ident(work[rhs_start].value) == "null"
                            ):
                                nxt.extend(_build_array_tokens(lhs_elems + [None]))
                                i = rhs_start + 1
                                changed = True
                                continue

            if (
                work[i] == Token("OP", "(")
                and (
                    not nxt
                    or nxt[-1].kind != "IDENT"
                    or normalize_ident(nxt[-1].value) in _SQL_PAREN_KEYWORDS
                )
            ):
                end_p = _find_matching_delim(work, i, "(", ")")
                if end_p != -1 and end_p < n and work[end_p] == Token("OP", "["):
                    end_sub = _find_matching_delim(work, end_p, "[", "]")
                    if end_sub != -1:
                        elems = _eval_pg_array_elements(work[i + 1 : end_p - 1])
                        if elems is not None:
                            sub_res = _eval_array_subscript(elems, work[end_p + 1 : end_sub - 1])
                            if sub_res is not None:
                                rep_toks, extra_strs = sub_res
                                for es in extra_strs:
                                    _add(es)
                                nxt.extend(rep_toks)
                                i = end_sub
                                changed = True
                                continue

            # 0g. Fold `STR || ARRAY[...]` (element prepend to array)
            if (
                work[i].kind == "STR"
                and i + 3 < n
                and work[i + 1] == Token("OP", "||")
                and work[i + 2].kind == "IDENT"
                and normalize_ident(work[i + 2].value) == "array"
                and work[i + 3] == Token("OP", "[")
            ):
                end_rhs = _find_matching_delim(work, i + 3, "[", "]")
                if end_rhs != -1:
                    rhs_elems = _eval_pg_array_elements(work[i + 2 : end_rhs])
                    if rhs_elems is not None:
                        nxt.extend(_build_array_tokens([work[i].value] + rhs_elems))
                        i = _skip_optional_array_cast(work, end_rhs)
                        changed = True
                        continue

            # 1. Scalar casts after STR or BYTES (`::bytea` decodes hex/octal into BYTES)
            if work[i].kind in ("STR", "BYTES") and i + 1 < n and work[i + 1] == Token("OP", "::"):
                bytea_end = _is_bytea_type_at(work, i + 2)
                if bytea_end is not None and not (bytea_end < n and work[bytea_end] == Token("OP", "[")):
                    if work[i].kind == "BYTES":
                        nxt.append(work[i])
                        i = bytea_end
                        changed = True
                        continue
                    dec_b = _decode_pg_bytea_input(work[i].value)
                    if dec_b is not None:
                        _add(dec_b.decode("utf-8", errors="ignore"))
                        nxt.append(Token("BYTES", dec_b.hex(), quoted=True))
                        i = bytea_end
                        changed = True
                        continue
                end_cast = _match_safe_cast_at(work, i + 1)
                if end_cast is not None and not (end_cast < n and work[end_cast] == Token("OP", "[")):
                    if work[i].kind == "BYTES":
                        dec_s = bytes.fromhex(work[i].value).decode("utf-8", errors="ignore")
                        _add(dec_s)
                        nxt.append(Token("STR", dec_s, quoted=True))
                    else:
                        nxt.append(work[i])
                    i = end_cast
                    changed = True
                    continue

            # 1b. Unwrap benign `CAST(<expr> AS <safe_type>)`
            if (
                work[i].kind == "IDENT"
                and normalize_ident(work[i].value) == "cast"
                and i + 1 < n
                and work[i + 1] == Token("OP", "(")
            ):
                depth = 1
                j = i + 2
                as_idx = -1
                while j < n and depth > 0:
                    if work[j] == Token("OP", "("):
                        depth += 1
                    elif work[j] == Token("OP", ")"):
                        depth -= 1
                    elif depth == 1 and work[j].kind == "IDENT" and normalize_ident(work[j].value) == "as":
                        as_idx = j
                    j += 1
                if depth == 0 and as_idx != -1:
                    lhs_toks = work[i + 2 : as_idx]
                    rhs_toks = work[as_idx + 1 : j - 1]
                    bytea_rhs = _is_bytea_type_at(rhs_toks, 0)
                    if bytea_rhs is not None and bytea_rhs == len(rhs_toks):
                        b_lhs = _single_bytes(lhs_toks)
                        if b_lhs is not None:
                            nxt.append(Token("BYTES", b_lhs.hex(), quoted=True))
                            i = j
                            changed = True
                            continue
                        s_lhs = _single_str(lhs_toks)
                        if s_lhs is not None:
                            dec_b = _decode_pg_bytea_input(s_lhs)
                            if dec_b is not None:
                                _add(dec_b.decode("utf-8", errors="ignore"))
                                nxt.append(Token("BYTES", dec_b.hex(), quoted=True))
                                i = j
                                changed = True
                                continue
                    rhs_match = _match_safe_type_at(rhs_toks, 0)
                    if rhs_match is not None and rhs_match[1] == len(rhs_toks):
                        if rhs_match[0] == "int":
                            iv = _eval_int_expr(lhs_toks)
                            if iv is not None:
                                nxt.append(Token("NUM", str(iv)))
                                i = j
                                changed = True
                                continue
                        nxt.extend(lhs_toks)
                        i = j
                        changed = True
                        continue

            # 2. Collapse arbitrarily nested parens around STR/BYTES/NUM in ONE pass:
            #    `((((('foo')))))` -> `'foo'`, and `fn((((('foo')))))` -> `fn('foo')`
            if work[i] == Token("OP", "("):
                k = 0
                while i + k < n and work[i + k] == Token("OP", "("):
                    k += 1
                if i + k < n and work[i + k].kind in ("STR", "BYTES", "NUM"):
                    close_cnt = 0
                    while (
                        i + k + 1 + close_cnt < n
                        and work[i + k + 1 + close_cnt] == Token("OP", ")")
                    ):
                        close_cnt += 1
                    is_fn_call = bool(
                        nxt
                        and nxt[-1].kind == "IDENT"
                        and normalize_ident(nxt[-1].value) not in _SQL_PAREN_KEYWORDS
                    )
                    if is_fn_call:
                        peel = min(k - 1, close_cnt - 1) if (k >= 2 and close_cnt >= 2) else 0
                    elif work[i + k].kind in ("STR", "BYTES"):
                        peel = min(k, close_cnt)
                    else:
                        # For NUM outside fn_call, peel all extra parens `(((112)))` -> `112`
                        peel = min(k, close_cnt)
                    if peel > 0:
                        for _p in range(k - peel):
                            nxt.append(Token("OP", "("))
                        nxt.append(work[i + k])
                        i = i + k + 1 + peel
                        changed = True
                        continue
                # Also unwrap `(ARRAY[...])` -> `ARRAY[...]` when not a function call
                if (
                    k >= 1
                    and i + k + 1 < n
                    and work[i + k].kind == "IDENT"
                    and normalize_ident(work[i + k].value) == "array"
                    and work[i + k + 1] == Token("OP", "[")
                    and (
                        not nxt
                        or nxt[-1].kind != "IDENT"
                        or normalize_ident(nxt[-1].value) in _SQL_PAREN_KEYWORDS
                    )
                ):
                    end_arr = _find_matching_delim(work, i + k + 1, "[", "]")
                    if end_arr != -1:
                        close_cnt = 0
                        while end_arr + close_cnt < n and work[end_arr + close_cnt] == Token("OP", ")"):
                            close_cnt += 1
                        peel = min(k, close_cnt)
                        if peel > 0:
                            for _p in range(k - peel):
                                nxt.append(Token("OP", "("))
                            nxt.extend(work[i + k : end_arr])
                            i = end_arr + peel
                            changed = True
                            continue

            # 3. Fold `STR || STR`, `BYTES || BYTES`, and mixed `BYTES || STR` chains
            if (
                work[i].kind in ("STR", "BYTES")
                and i + 2 < n
                and work[i + 1] == Token("OP", "||")
                and work[i + 2].kind in ("STR", "BYTES")
            ):
                chain_toks = [work[i], work[i + 2]]
                j = i + 3
                while j + 1 < n and work[j] == Token("OP", "||") and work[j + 1].kind in ("STR", "BYTES"):
                    chain_toks.append(work[j + 1])
                    j += 2
                if all(tk.kind == "BYTES" for tk in chain_toks):
                    joined_hex = "".join(tk.value for tk in chain_toks)
                    _add(bytes.fromhex(joined_hex).decode("utf-8", errors="ignore"))
                    nxt.append(Token("BYTES", joined_hex, quoted=True))
                else:
                    parts_s = [
                        bytes.fromhex(tk.value).decode("utf-8", errors="ignore")
                        if tk.kind == "BYTES"
                        else tk.value
                        for tk in chain_toks
                    ]
                    joined = "".join(parts_s)
                    _add(joined)
                    nxt.append(Token("STR", joined, quoted=True))
                i = j
                changed = True
                continue

            # 4. Fold `[pg_catalog.]fn(...)` for foldable string & array builders
            fn_name: str | None = None
            lparen_idx = -1
            if (
                work[i].kind == "IDENT"
                and i + 3 < n
                and normalize_ident(work[i].value) == "pg_catalog"
                and work[i + 1] == Token("OP", ".")
                and work[i + 2].kind == "IDENT"
                and work[i + 3] == Token("OP", "(")
            ):
                cand = normalize_ident(work[i + 2].value)
                if cand in _FOLDABLE_FUNCS or cand in _FOLDABLE_ARRAY_FUNCS:
                    fn_name = cand
                    lparen_idx = i + 3
            elif (
                work[i].kind == "IDENT"
                and i + 1 < n
                and work[i + 1] == Token("OP", "(")
            ):
                cand = normalize_ident(work[i].value)
                if cand in _FOLDABLE_FUNCS or cand in _FOLDABLE_ARRAY_FUNCS:
                    fn_name = cand
                    lparen_idx = i + 1

            if fn_name is not None:
                end_call = _find_matching_delim(work, lparen_idx, "(", ")")
                if end_call != -1:
                    inner = work[lparen_idx + 1 : end_call - 1]
                    if fn_name in _FOLDABLE_ARRAY_FUNCS:
                        arr_res = _eval_array_func(fn_name, inner)
                        if arr_res is _SQL_NULL:
                            nxt.append(Token("IDENT", "null", quoted=False))
                            i = end_call
                            changed = True
                            continue
                        if isinstance(arr_res, list):
                            for el in arr_res:
                                if el is not None:
                                    _add(el)
                            nxt.extend(_build_array_tokens(arr_res))
                            i = end_call
                            changed = True
                            continue
                    else:
                        folded = _eval_string_func(fn_name, inner)
                        if folded is _SQL_NULL:
                            nxt.append(Token("IDENT", "null", quoted=False))
                            i = end_call
                            changed = True
                            continue
                        if isinstance(folded, bytes):
                            _add(folded.decode("utf-8", errors="ignore"))
                            nxt.append(Token("BYTES", folded.hex(), quoted=True))
                            i = end_call
                            changed = True
                            continue
                        if isinstance(folded, str):
                            _add(folded)
                            nxt.append(Token("STR", folded, quoted=True))
                            i = end_call
                            changed = True
                            continue

            nxt.append(work[i])
            i += 1
        work = nxt
        if not changed:
            break

    # 5. Fallback heuristic fold for any residual `string_agg` over VALUES / unnest
    has_string_agg = any(
        t.kind == "IDENT" and normalize_ident(t.value) == "string_agg" for t in work
    )
    if has_string_agg:
        seps: list[str] = [""]
        for idx, t in enumerate(work):
            if t.kind == "IDENT" and normalize_ident(t.value) == "string_agg" and idx + 1 < len(work) and work[idx + 1] == Token("OP", "("):
                j = _find_matching_delim(work, idx + 1, "(", ")")
                if j != -1:
                    s_args = _split_call_args(work[idx + 2 : j - 1])
                    if len(s_args) >= 2:
                        sep_toks = s_args[1]
                        d_ord = 0
                        for oi, otk in enumerate(sep_toks):
                            if otk == Token("OP", "("):
                                d_ord += 1
                            elif otk == Token("OP", ")"):
                                d_ord -= 1
                            elif (
                                d_ord == 0
                                and otk.kind == "IDENT"
                                and not otk.quoted
                                and normalize_ident(otk.value) == "order"
                            ):
                                sep_toks = sep_toks[:oi]
                                break
                        sep_val = _single_str(sep_toks)
                        if sep_val is not None and sep_val not in seps:
                            seps.append(sep_val)
        for idx, t in enumerate(work):
            if t.kind == "IDENT" and normalize_ident(t.value) == "unnest" and idx + 1 < len(work) and work[idx + 1] == Token("OP", "("):
                j = _find_matching_delim(work, idx + 1, "(", ")")
                if j != -1:
                    elems = _eval_pg_array_elements(work[idx + 2 : j - 1])
                    if elems:
                        non_null = [el for el in elems if el is not None]
                        if len(non_null) >= 2:
                            for sep in seps:
                                _add(sep.join(non_null))
                                _add(sep.join(reversed(non_null)))
        for idx, t in enumerate(work):
            if t.kind == "IDENT" and not t.quoted and normalize_ident(t.value) == "values":
                col_vals: dict[int, list[str]] = {}
                j = idx + 1
                while j < len(work):
                    if work[j].kind == "STR":
                        col_vals.setdefault(0, []).append(work[j].value)
                        j += 1
                    elif j + 2 < len(work) and work[j] == Token("OP", "("):
                        k = _find_matching_delim(work, j, "(", ")")
                        if k == -1:
                            break
                        tuple_parts = _split_call_args(work[j + 1 : k - 1])
                        if not tuple_parts:
                            break
                        for col_i, part in enumerate(tuple_parts):
                            s_val = _single_str(part)
                            if s_val is not None:
                                col_vals.setdefault(col_i, []).append(s_val)
                        j = k
                    else:
                        break
                    if j < len(work) and work[j] == Token("OP", ","):
                        j += 1
                        continue
                    break
                for vals in col_vals.values():
                    if len(vals) >= 2:
                        for sep in seps:
                            _add(sep.join(vals))
                            _add(sep.join(reversed(vals)))

    return collected


# ── Layer 2 Unconditional SQL-Definition Auditor (Invariants A, B, C) ────────

_ASCII_WS = " \t\r\n"


def _parse_guc_search_path(raw_value: str) -> tuple[list[tuple[str, bool]], str | None]:
    """Parse a PostgreSQL ``search_path`` GUC value string into ``(value, is_quoted)``
    items, stripping ONLY ASCII space/tab/CR/LF (never ``\\u00a0`` or Unicode whitespace)."""
    if raw_value == "":
        return [], None
    trimmed = raw_value.strip(_ASCII_WS)
    if trimmed == "":
        return [], f"search_path contains empty/whitespace-only value {raw_value!r}"
    if trimmed in ('""', "''"):
        return [], None

    # Split on top-level commas outside `"..."` and `'...'`
    raw_segments: list[str] = []
    buf: list[str] = []
    in_quote: str | None = None
    i, n = 0, len(raw_value)
    while i < n:
        ch = raw_value[i]
        if in_quote is not None:
            buf.append(ch)
            if ch == in_quote:
                if i + 1 < n and raw_value[i + 1] == in_quote:
                    buf.append(raw_value[i + 1])
                    i += 2
                    continue
                in_quote = None
            i += 1
            continue
        if ch in ('"', "'"):
            in_quote = ch
            buf.append(ch)
            i += 1
            continue
        if ch == ",":
            raw_segments.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    if in_quote is not None:
        return [], f"unterminated quote in search_path {raw_value!r}"
    raw_segments.append("".join(buf))

    items: list[tuple[str, bool]] = []
    for seg in raw_segments:
        s = seg.strip(_ASCII_WS)
        if s == "":
            return [], f"search_path contains empty item in {raw_value!r}"
        if s[0] in ('"', "'"):
            q = s[0]
            inner_chars: list[str] = []
            j = 1
            closed = False
            while j < len(s):
                if s[j] == q:
                    if j + 1 < len(s) and s[j + 1] == q:
                        inner_chars.append(q)
                        j += 2
                        continue
                    closed = j == len(s) - 1
                    j += 1
                    break
                inner_chars.append(s[j])
                j += 1
            if not closed or j != len(s):
                return [], f"malformed quoted item {s!r} in search_path"
            items.append(("".join(inner_chars), True))
        else:
            if '"' in s or "'" in s:
                return [], f"malformed item {s!r} in search_path"
            items.append((s, False))
    return items, None


def _validate_search_path_items(
    items: list[tuple[str, bool]], context: str
) -> list[str]:
    """Validate parsed ``(value, is_quoted)`` search_path schema items against
    ``ALLOWED_SEARCH_PATH_SCHEMAS`` with ZERO ``normalize_ident()`` / ``.casefold()``
    allowlist normalization."""
    violations: list[str] = []
    seen: list[str] = []
    for raw_val, is_quoted in items:
        trimmed_item = raw_val.strip(_ASCII_WS)
        if raw_val == "" or trimmed_item == "":
            violations.append(
                f"[Invariant C] {context}: search_path contains empty or whitespace-only item {raw_val!r}"
            )
            continue
        if not raw_val.isascii():
            violations.append(
                f"[Invariant C] {context}: search_path contains non-ASCII schema {raw_val!r}"
            )
            continue
        if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in raw_val):
            violations.append(
                f"[Invariant C] {context}: search_path contains control character in {raw_val!r}"
            )
            continue
        # Quoted IDENT / STR tokens must match ALLOWED_SEARCH_PATH_SCHEMAS exact
        # literal ASCII case-sensitively; unquoted ASCII IDENT folds via ASCII .lower().
        schema = raw_val if is_quoted else raw_val.lower()
        if schema == "$user" or raw_val.lower() == "$user":
            violations.append(
                f"[Invariant C] {context}: search_path references forbidden '$user'"
            )
            continue
        if schema == "information_schema" or raw_val.lower() == "information_schema":
            violations.append(
                f"[Invariant C] {context}: search_path targets forbidden 'information_schema'"
            )
            continue
        if schema not in ALLOWED_SEARCH_PATH_SCHEMAS:
            violations.append(
                f"[Invariant C] {context}: search_path references unapproved schema {raw_val!r}"
            )
            continue
        seen.append(schema)

    if "pg_temp" in seen:
        if "pg_catalog" not in seen or seen.index("pg_catalog") >= seen.index("pg_temp"):
            violations.append(
                f"[Invariant C] {context}: search_path must place 'pg_catalog' before 'pg_temp' (got {seen!r})"
            )
    return violations


def audit_search_path_value(raw_value: str, context: str) -> list[str]:
    """Validate a ``search_path`` setting string (from ``proconfig``,
    ``pg_db_role_setting``, or SQL ``SET search_path``)."""
    items, err = _parse_guc_search_path(raw_value)
    if err is not None:
        return [f"[Invariant C] {context}: {err}"]
    return _validate_search_path_items(items, context)


def _find_trigger_execute_index(tokens: list[Token]) -> int | None:
    """For ``pg_get_triggerdef(oid, true)``, locate the single trailing syntactic
    ``EXECUTE FUNCTION`` / ``EXECUTE PROCEDURE`` token index at paren depth 0."""
    depth = 0
    found: int | None = None
    for idx, tok in enumerate(tokens):
        if tok == Token("OP", "("):
            depth += 1
        elif tok == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tok.kind == "IDENT" and normalize_ident(tok.value) == "execute":
            if idx + 1 < len(tokens) and tokens[idx + 1].kind == "IDENT":
                nxt = normalize_ident(tokens[idx + 1].value)
                if nxt in ("function", "procedure"):
                    found = idx
    return found


def audit_guc_setting(cfg: str, context: str) -> list[str]:
    """Audit ANY GUC setting entry (from ``pg_proc.proconfig`` or
    ``pg_db_role_setting.setconfig``), covering both ``search_path`` AND
    non-``search_path`` GUCs ([P1-5])."""
    violations: list[str] = []
    k, _, v = cfg.partition("=")
    key_raw = k.strip(_ASCII_WS)
    key = normalize_ident(key_raw)
    if key == "search_path":
        if not key_raw.isascii() or key_raw.lower() != "search_path":
            violations.append(
                f"[Invariant C] {context}: obfuscated search_path GUC key {key_raw!r}"
            )
        # Pass raw `v` without Unicode `.strip()` so `\u00a0` is NEVER stripped!
        violations.extend(audit_search_path_value(v, context))
        return violations
    val = v.strip(_ASCII_WS)
    if key in FORBIDDEN_GUC_NAMES or key.endswith("_preload_libraries"):
        violations.append(
            f"[Invariant C] {context}: forbidden GUC setting {key!r} ({cfg!r})"
        )
    if "." in key:
        violations.append(
            f"[Invariant C] {context}: forbidden custom GUC setting {key!r}"
        )
    khits = find_forbidden_location_identifier(key)
    if khits:
        violations.append(
            f"[Layer 1 Identifier] {context}: GUC key {key!r} matches {khits}"
        )
    if val:
        escaped = val.replace("'", "''")
        violations.extend(
            audit_sql_definition(f"'{escaped}'", context=f"{context} GUC {key}")
        )
    return violations


_DML_UPDATE_FORBIDDEN_BETWEEN = frozenset({
    "set", "alter", "create", "returns", "return", "language", "begin",
    "end", "then", "else", "loop", "declare", "select", "from", "where",
    "reset", "discard", "role", "database", "system", "function",
    "procedure", "security", "definer", "invoker", "volatile", "stable",
    "immutable", "strict", "parallel",
})

_DML_UPDATE_START_PRECEDING = frozenset({
    "begin", "then", "else", "loop", "do", "instead", "also", "as",
})


def _is_dml_update_set(tokens: list[Token], set_idx: int) -> bool:
    """True ONLY when ``tokens[set_idx]`` is the ``SET`` clause of a genuine
    DML ``UPDATE [ONLY] [schema.]tbl [*] [[AS] alias] SET ...`` or
    ``ON CONFLICT ... DO UPDATE SET ...`` statement ([P1-1])."""
    for back in range(1, min(8, set_idx) + 1):
        i = set_idx - back
        tk = tokens[i]
        if tk.kind == "IDENT" and not tk.quoted and normalize_ident(tk.value) == "update":
            # Verify `UPDATE` itself is at a valid DML starter (not `schema.update()`)
            if i > 0:
                prev = tokens[i - 1]
                if prev == Token("OP", ";"):
                    return True
                if prev.kind == "IDENT" and not prev.quoted and normalize_ident(prev.value) in _DML_UPDATE_START_PRECEDING:
                    return True
                return False
            return True
        # Only `[ONLY] [schema.]tbl [*] [[AS] alias]` tokens may appear between UPDATE and SET
        if tk in (Token("OP", "."), Token("OP", "*")):
            continue
        if tk.kind == "IDENT":
            if not tk.quoted and normalize_ident(tk.value) in _DML_UPDATE_FORBIDDEN_BETWEEN:
                return False
            continue
        return False
    return False


def audit_sql_definition(
    sql: str,
    *,
    context: str,
    kind: str = "sql",
    pin_key: tuple[str, str, str, bool, str] | None = None,
    extra_forbidden_a: frozenset[str] = frozenset(),
    allowed_execute_literals: frozenset[str] = frozenset(),
) -> list[str]:
    """Run the THREE unconditional Layer 2 invariants (A, B, C) on ``sql``.

    Zero ``gram.y`` context-guessing:
    - Invariant A bans forbidden spatial/network/location identifier tokens
      (plus live dynamically-derived ``pg_catalog.pg_proc`` spatial/network/stat
      function names via ``extra_forbidden_a``), all 18 PG18 spatial/network-only
      operators, and ``family(...)`` function calls everywhere in ``sql``.
    - Invariant B bans forbidden spatial/network/location/dynamic-SQL words in
      all raw and constant-folded string literals in ``sql`` (with camelCase
      splitting and hex/octal/JSON-unicode/XML-entity decoding).
    - Invariant C bans dynamic SQL / out-of-band execution / large-object R/W /
      dynamic type resolution / ``standard_conforming_strings`` / session-role
      and unsafe ``search_path`` mutations everywhere in ``sql``.

    ``pin_key`` (``(nspname, proname, identity_args, prosecdef, sha256(prosrc))``)
    is ONLY supplied for ``pg_proc.prosrc`` and ONLY exempts the exact single
    legacy token pinned for that exact byte-for-byte hash and security posture.
    """
    violations: list[str] = []
    if not sql:
        return violations

    tokens = lex_pg_sql(sql)

    # Fail closed on any lexer syntax error (unterminated comments/quotes/UESCAPE)
    for tok in tokens:
        if tok.kind == "ERROR":
            violations.append(f"[Lexer Fail-Closed] {context}: {tok.value}")

    pin_a = LEGACY_INVARIANT_A_PINS.get(pin_key, frozenset()) if pin_key else frozenset()
    pin_b = LEGACY_INVARIANT_B_PINS.get(pin_key, frozenset()) if pin_key else frozenset()
    pin_c = LEGACY_INVARIANT_C_PINS.get(pin_key, frozenset()) if pin_key else frozenset()

    trigger_exec_idx = _find_trigger_execute_index(tokens) if kind == "trigger" else None

    # ── Invariant A: Unconditional Spatial/Network/Location Token & Operator Ban
    reported_a: set[str] = set()
    n_tok = len(tokens)
    for idx, tok in enumerate(tokens):
        if tok.kind == "OP" and tok.value in INVARIANT_A_FORBIDDEN_OPS:
            op_tag = f"op:{tok.value}"
            if op_tag not in reported_a:
                reported_a.add(op_tag)
                violations.append(
                    f"[Invariant A] {context}: forbidden spatial/network operator {tok.value!r}"
                )
            continue
        if tok.kind != "IDENT":
            continue
        norm = normalize_ident(tok.value)
        stripped = norm.lstrip("_")
        hit: str | None = None
        if stripped == "family" and idx + 1 < n_tok and tokens[idx + 1] == Token("OP", "("):
            hit = "family()"
        elif stripped in INVARIANT_A_FORBIDDEN_EXACT or stripped in extra_forbidden_a:
            hit = stripped
        elif any(stripped.startswith(pfx) for pfx in INVARIANT_A_FORBIDDEN_PREFIXES):
            hit = stripped
        else:
            loc_hits = find_forbidden_location_identifier(tok.value)
            if loc_hits:
                hit = loc_hits[0]
        if hit is not None and hit not in pin_a and hit not in reported_a:
            reported_a.add(hit)
            violations.append(
                f"[Invariant A] {context}: forbidden spatial/network/location token {hit!r}"
            )

    # ── Invariant B: Unconditional String-Literal Ban (with Folding + camelCase)
    reported_b: set[str] = set()
    for s in extract_all_strings(tokens):
        # Preserve original case briefly to split camelCase (e.g. `homeAddress` -> `home_address`)
        decomposed = unicodedata.normalize("NFKD", s)
        cleaned_case = "".join(
            ch for ch in decomposed
            if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
            or ch in ("\n", "\r", "\t")
        ).translate(_HOMOGLYPHS)
        norm_s = cleaned_case.casefold()
        camel_s = _CAMEL_2.sub(r"\1_\2", _CAMEL_1.sub(r"\1_\2", cleaned_case)).casefold()

        word_tokens = set(re.findall(r"[a-z0-9_]+", norm_s))
        sub_tokens = [w for w in _NON_ALNUM_RE.split(norm_s) if w]
        camel_subs = [w for w in _NON_ALNUM_RE.split(camel_s) if w]

        all_candidates = set(word_tokens) | set(sub_tokens) | set(camel_subs)
        for w in list(word_tokens):
            all_candidates.add(w.lstrip("_"))
        for seq in (sub_tokens, camel_subs):
            for idx in range(len(seq) - 1):
                all_candidates.add(f"{seq[idx]}_{seq[idx + 1]}")
        exact_upper = " ".join(s.strip().upper().split())
        for cand in sorted(all_candidates):
            if not cand:
                continue
            matched = (
                cand in INVARIANT_B_FORBIDDEN_WORDS
                or any(cand.startswith(pfx) for pfx in INVARIANT_B_FORBIDDEN_PREFIXES)
            )
            if not matched:
                continue
            if cand in pin_b:
                continue
            if (
                cand == "execute"
                and allowed_execute_literals
                and exact_upper in allowed_execute_literals
            ):
                continue
            if cand not in reported_b:
                reported_b.add(cand)
                violations.append(
                    f"[Invariant B] {context}: forbidden word {cand!r} in string literal"
                )

    # ── Invariant C: Unconditional Dynamic SQL / Execution / Session Ban ────
    reported_c: set[str] = set()
    for idx, tok in enumerate(tokens):
        if tok.kind != "IDENT":
            continue
        norm = normalize_ident(tok.value)
        stripped_c = norm.lstrip("_")

        # 1. Forbidden dynamic-SQL / file-IO / large-object / dynamic-type / session-config keywords
        if stripped_c in INVARIANT_C_FORBIDDEN_KEYWORDS or any(
            stripped_c.startswith(pfx) for pfx in INVARIANT_C_FORBIDDEN_PREFIXES
        ):
            if stripped_c == "execute" and idx == trigger_exec_idx:
                continue
            if stripped_c not in pin_c and stripped_c not in reported_c:
                reported_c.add(stripped_c)
                violations.append(
                    f"[Invariant C] {context}: forbidden dynamic-SQL/execution token {stripped_c!r}"
                )

        # 2. Anonymous DO code block (`DO $$...$$` or `DO LANGUAGE ...`)
        if norm == "do" and idx + 1 < n_tok:
            nxt = tokens[idx + 1]
            if nxt.kind == "STR" or (
                nxt.kind == "IDENT" and normalize_ident(nxt.value) == "language"
            ):
                if "do_block" not in reported_c:
                    reported_c.add("do_block")
                    violations.append(
                        f"[Invariant C] {context}: forbidden anonymous DO block"
                    )

        # 3. `RESET search_path | ALL | ROLE | SESSION AUTHORIZATION`
        if norm == "reset" and idx + 1 < n_tok and tokens[idx + 1].kind == "IDENT":
            nxt_kw = normalize_ident(tokens[idx + 1].value)
            if nxt_kw in ("search_path", "all", "role"):
                tag = f"reset_{nxt_kw}"
                if tag not in reported_c:
                    reported_c.add(tag)
                    violations.append(
                        f"[Invariant C] {context}: forbidden RESET {nxt_kw.upper()}"
                    )
            elif (
                nxt_kw == "session"
                and idx + 2 < n_tok
                and tokens[idx + 2].kind == "IDENT"
                and normalize_ident(tokens[idx + 2].value) == "authorization"
            ):
                if "reset_session_authorization" not in reported_c:
                    reported_c.add("reset_session_authorization")
                    violations.append(
                        f"[Invariant C] {context}: forbidden RESET SESSION AUTHORIZATION"
                    )

        # 4. `SET [LOCAL|SESSION] (ROLE | SESSION AUTHORIZATION | search_path ...)`
        if norm == "set" and idx + 1 < n_tok:
            j = idx + 1
            has_scope = False
            if tokens[j].kind == "IDENT" and normalize_ident(tokens[j].value) in ("local", "session"):
                if (
                    normalize_ident(tokens[j].value) == "session"
                    and j + 1 < n_tok
                    and tokens[j + 1].kind == "IDENT"
                    and normalize_ident(tokens[j + 1].value) == "authorization"
                ):
                    if "set_session_authorization" not in reported_c:
                        reported_c.add("set_session_authorization")
                        violations.append(
                            f"[Invariant C] {context}: forbidden SET SESSION AUTHORIZATION"
                        )
                    continue
                has_scope = True
                j += 1
            if j < n_tok and tokens[j].kind == "IDENT":
                target_guc = normalize_ident(tokens[j].value)
                if target_guc == "role" and (has_scope or not _is_dml_update_set(tokens, idx)):
                    if "set_role" not in reported_c:
                        reported_c.add("set_role")
                        violations.append(
                            f"[Invariant C] {context}: forbidden SET ROLE"
                        )
                elif (
                    target_guc == "session"
                    and j + 1 < n_tok
                    and tokens[j + 1].kind == "IDENT"
                    and normalize_ident(tokens[j + 1].value) == "authorization"
                ):
                    if "set_session_authorization" not in reported_c:
                        reported_c.add("set_session_authorization")
                        violations.append(
                            f"[Invariant C] {context}: forbidden SET SESSION AUTHORIZATION"
                        )
                elif target_guc == "search_path":
                    k = j + 1
                    if k < n_tok and (
                        tokens[k] == Token("OP", "=")
                        or (tokens[k].kind == "IDENT" and not tokens[k].quoted and normalize_ident(tokens[k].value) == "to")
                    ):
                        k += 1
                    elif (
                        k + 1 < n_tok
                        and tokens[k].kind == "IDENT"
                        and not tokens[k].quoted
                        and normalize_ident(tokens[k].value) == "from"
                        and tokens[k + 1].kind == "IDENT"
                        and not tokens[k + 1].quoted
                        and normalize_ident(tokens[k + 1].value) == "current"
                    ):
                        if "set_search_path_from_current" not in reported_c:
                            reported_c.add("set_search_path_from_current")
                            violations.append(
                                f"[Invariant C] {context}: forbidden SET search_path FROM CURRENT"
                            )
                        continue
                    rhs_items: list[tuple[str, bool]] = []
                    expect_schema = True
                    saw_default = False
                    while k < n_tok:
                        tk = tokens[k]
                        if tk == Token("OP", ";"):
                            break
                        if tk == Token("OP", ","):
                            if expect_schema:
                                rhs_items.append(("", False))
                            expect_schema = True
                            k += 1
                            continue
                        if expect_schema:
                            if tk.kind in ("IDENT", "STR"):
                                if (
                                    not rhs_items
                                    and tk.kind == "IDENT"
                                    and not tk.quoted
                                    and tk.value.isascii()
                                    and tk.value.lower() == "default"
                                    and not (k + 1 < n_tok and tokens[k + 1] == Token("OP", ","))
                                ):
                                    saw_default = True
                                    if "set_search_path_default" not in reported_c:
                                        reported_c.add("set_search_path_default")
                                        violations.append(
                                            f"[Invariant C] {context}: forbidden SET search_path TO DEFAULT"
                                        )
                                    break
                                is_quoted = (tk.kind == "STR") or tk.quoted
                                rhs_items.append((tk.value, is_quoted))
                                expect_schema = False
                                k += 1
                                continue
                            break
                        # Not expecting a schema and next token is not `,`: RHS ends cleanly
                        break
                    if not saw_default:
                        if not rhs_items:
                            if "empty_search_path" not in reported_c:
                                reported_c.add("empty_search_path")
                                violations.append(
                                    f"[Invariant C] {context}: unparseable or empty SET search_path"
                                )
                        elif expect_schema:
                            if "trailing_comma_search_path" not in reported_c:
                                reported_c.add("trailing_comma_search_path")
                                violations.append(
                                    f"[Invariant C] {context}: unparseable or trailing comma in SET search_path"
                                )
                            for v in _validate_search_path_items(rhs_items, context):
                                if v not in violations:
                                    violations.append(v)
                        elif len(rhs_items) == 1 and rhs_items[0] == ("", True):
                            # Single explicit empty `SET search_path = ''` (pg_catalog only)
                            pass
                        else:
                            for v in _validate_search_path_items(rhs_items, context):
                                if v not in violations:
                                    violations.append(v)

    return violations


# ── Layer 1 + Layer 2 Live PostgreSQL 18 Catalog Auditor ─────────────────────

def audit_live_catalog(conn) -> tuple[list[str], set[tuple[str, str, str, bool, str]]]:
    """Audit live PostgreSQL 18 system catalogs (Layer 1 + Layer 2).

    Returns ``(violations, matched_legacy_pins)``.
    """
    violations: list[str] = []
    matched_pins: set[tuple[str, str, str, bool, str]] = set()
    user_schema_filter = (
        "n.nspname NOT IN ('pg_catalog', 'information_schema', 'pg_toast') "
        "AND n.nspname NOT LIKE 'pg\\_toast\\_temp\\_%'"
    )

    with conn.cursor() as cur:
        # ── 1. Extensions ──────────────────────────────────────────────────
        cur.execute(
            "SELECT e.extname, n.nspname "
            "FROM pg_catalog.pg_extension e "
            "JOIN pg_catalog.pg_namespace n ON n.oid = e.extnamespace "
            "ORDER BY e.extname"
        )
        for extname, nspname in cur.fetchall():
            if extname not in ALLOWED_EXTENSIONS:
                violations.append(
                    f"[Layer 1 Extension] unapproved extension {extname!r} in schema {nspname!r}"
                )

        # ── 2. Procedural Languages ────────────────────────────────────────
        cur.execute("SELECT lanname FROM pg_catalog.pg_language ORDER BY lanname")
        for (lanname,) in cur.fetchall():
            if lanname not in ALLOWED_SYSTEM_LANGUAGES:
                violations.append(f"[Layer 1 Language] unapproved language {lanname!r}")

        # ── 3. Foreign Data Wrappers, Foreign Servers, Foreign Tables ──────
        cur.execute("SELECT fdwname FROM pg_catalog.pg_foreign_data_wrapper ORDER BY fdwname")
        for (fdwname,) in cur.fetchall():
            violations.append(f"[Layer 1 FDW] forbidden foreign data wrapper {fdwname!r}")

        cur.execute("SELECT srvname FROM pg_catalog.pg_foreign_server ORDER BY srvname")
        for (srvname,) in cur.fetchall():
            violations.append(f"[Layer 1 Foreign Server] forbidden foreign server {srvname!r}")

        cur.execute(
            "SELECT n.nspname, c.relname "
            "FROM pg_catalog.pg_foreign_table ft "
            "JOIN pg_catalog.pg_class c ON c.oid = ft.ftrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "ORDER BY n.nspname, c.relname"
        )
        for nspname, relname in cur.fetchall():
            violations.append(
                f"[Layer 1 Foreign Table] forbidden foreign table {nspname}.{relname}"
            )

        # ── 4. Event Triggers ──────────────────────────────────────────────
        cur.execute(
            "SELECT et.evtname, et.evtevent, n.nspname, p.proname "
            "FROM pg_catalog.pg_event_trigger et "
            "JOIN pg_catalog.pg_proc p ON p.oid = et.evtfoid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "ORDER BY et.evtname"
        )
        for row in cur.fetchall():
            if tuple(row) not in ALLOWED_EVENT_TRIGGERS:
                violations.append(
                    f"[Layer 1 Event Trigger] unapproved event trigger {row!r}"
                )

        # ── 5. Load pg_type + pg_range + composite pg_attribute graph ──────
        cur.execute(
            "SELECT t.oid, n.nspname, t.typname, t.typtype, t.typelem, "
            "       t.typbasetype, t.typrelid, t.typcategory "
            "FROM pg_catalog.pg_type t "
            "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace"
        )
        type_map: dict[int, tuple[str, str, str, int, int, int, str]] = {
            oid: (nsp, name, ttype, telem, tbase, trelid, tcat)
            for oid, nsp, name, ttype, telem, tbase, trelid, tcat in cur.fetchall()
        }

        cur.execute("SELECT rngtypid, rngsubtype, rngmultitypid FROM pg_catalog.pg_range")
        range_subtype: dict[int, int] = {}
        for rngtypid, rngsubtype, rngmultitypid in cur.fetchall():
            range_subtype[rngtypid] = rngsubtype
            if rngmultitypid:
                range_subtype[rngmultitypid] = rngsubtype

        cur.execute(
            "SELECT a.attrelid, a.attname, a.atttypid "
            "FROM pg_catalog.pg_attribute a "
            "JOIN pg_catalog.pg_class c ON c.oid = a.attrelid "
            "WHERE a.attnum > 0 AND NOT a.attisdropped "
            "  AND c.relkind IN ('c', 'r', 'p', 'v', 'm', 'f')"
        )
        rel_attrs: dict[int, list[tuple[str, int]]] = {}
        for attrelid, attname, atttypid in cur.fetchall():
            rel_attrs.setdefault(attrelid, []).append((attname, atttypid))

        def unwrap_base_types(type_oid: int) -> set[tuple[str, str]]:
            """Recursively unwrap arrays, domains, ranges, multiranges, and
            composite types to all underlying base ``(nspname, typname)`` pairs."""
            out: set[tuple[str, str]] = set()
            seen: set[int] = set()
            stack = [type_oid]
            while stack:
                oid = stack.pop()
                if not oid or oid in seen:
                    continue
                seen.add(oid)
                info = type_map.get(oid)
                if info is None:
                    continue
                nsp, tname, ttype, telem, tbase, trelid, tcat = info
                norm_name = normalize_ident(tname).lstrip("_")
                out.add((nsp, norm_name))
                # Array wrapper
                if telem and tcat == "A":
                    stack.append(telem)
                # Domain wrapper
                if ttype == "d" and tbase:
                    stack.append(tbase)
                # Range / multirange wrapper
                if oid in range_subtype:
                    stack.append(range_subtype[oid])
                # Composite type wrapper (expand attributes)
                if ttype == "c" and trelid:
                    for _, attr_typid in rel_attrs.get(trelid, ()):
                        stack.append(attr_typid)
            return out

        def check_type_oid(type_oid: int, context: str) -> None:
            bases = unwrap_base_types(type_oid)
            bad = sorted({t for _, t in bases if t in FORBIDDEN_BASE_TYPES})
            if bad:
                violations.append(
                    f"[Layer 1 Type] {context}: forbidden unwrapped base type(s) {bad}"
                )

        # ── 5b. Dynamic pg_catalog.pg_proc Ban ([P0-3]) ────────────────────
        # Derive EVERY built-in pg_catalog function whose overloads ALL touch
        # FORBIDDEN_BASE_TYPES (geometric/network I/O, distance, containment,
        # pg_stat_get_activity, pg_stat_get_wal_senders, etc.) with zero FPs on
        # polymorphic/overloaded SQL built-ins (min, max, text, length, etc.).
        cur.execute(
            "SELECT p.proname, p.prorettype, p.proargtypes::oid[], p.proallargtypes "
            "FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "WHERE n.nspname = 'pg_catalog'"
        )
        pg_proc_touches: dict[str, list[bool]] = {}
        for pname, rettype, argtypes, allargtypes in cur.fetchall():
            oids: list[int] = [rettype]
            if argtypes:
                oids.extend(argtypes)
            if allargtypes:
                oids.extend(allargtypes)
            touches = any(
                t in FORBIDDEN_BASE_TYPES
                for oid in oids
                for _, t in unwrap_base_types(oid)
            )
            pg_proc_touches.setdefault(normalize_ident(pname), []).append(touches)
        dynamic_forbidden_a = frozenset(
            pname
            for pname, flags in pg_proc_touches.items()
            if flags and all(flags) and pname not in DYNAMIC_PG_CATALOG_EXCLUDED
        )

        def audit_sql(
            sql: str,
            *,
            context: str,
            kind: str = "sql",
            pin_key: tuple[str, str, str, bool, str] | None = None,
            allowed_execute_literals: frozenset[str] = frozenset(),
        ) -> list[str]:
            return audit_sql_definition(
                sql,
                context=context,
                kind=kind,
                pin_key=pin_key,
                extra_forbidden_a=dynamic_forbidden_a,
                allowed_execute_literals=allowed_execute_literals,
            )

        # ── 6. User & pg_temp Schemas ──────────────────────────────────────
        cur.execute(
            f"SELECT n.nspname FROM pg_catalog.pg_namespace n "
            f"WHERE {user_schema_filter} ORDER BY n.nspname"
        )
        for (nspname,) in cur.fetchall():
            hits = find_forbidden_location_identifier(nspname)
            if hits:
                violations.append(
                    f"[Layer 1 Identifier] schema {nspname!r} matches forbidden term(s) {hits}"
                )

        # ── 7. Relations & Columns (tables, partitioned, views, matviews, foreign)
        cur.execute(
            f"SELECT n.nspname, c.relname, c.relkind, c.oid "
            f"FROM pg_catalog.pg_class c "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} "
            f"  AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'S') "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, relkind, reloid in cur.fetchall():
            hits = find_forbidden_location_identifier(relname)
            if hits:
                violations.append(
                    f"[Layer 1 Identifier] relation {nspname}.{relname} matches {hits}"
                )
            if relkind == "S":
                continue
            for attname, atttypid in rel_attrs.get(reloid, ()):
                col_ctx = f"{nspname}.{relname}.{attname}"
                col_hits = find_forbidden_location_identifier(attname)
                if col_hits:
                    violations.append(
                        f"[Layer 1 Identifier] column {col_ctx} matches {col_hits}"
                    )
                check_type_oid(atttypid, f"column {col_ctx}")
                # JSON/JSONB ratchet (including arrays/domains/composites wrapping json/jsonb)
                bases = unwrap_base_types(atttypid)
                if any(t in JSON_BASE_TYPES for _, t in bases):
                    if (nspname, relname, attname) not in ALLOWED_JSON_COLUMNS:
                        violations.append(
                            f"[Layer 1 JSON Ratchet] unapproved json/jsonb column {col_ctx}"
                        )

        # ── 8. User-Defined Types (domains + defaults, composites, ranges, enums, shell/base)
        cur.execute(
            f"SELECT t.oid, n.nspname, t.typname, t.typtype, t.typrelid, "
            f"       CASE WHEN t.typdefaultbin IS NOT NULL "
            f"            THEN pg_catalog.pg_get_expr(t.typdefaultbin, 0) END, "
            f"       t.typdefault "
            f"FROM pg_catalog.pg_type t "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            f"LEFT JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
            f"WHERE {user_schema_filter} "
            f"  AND (t.typtype IN ('d', 'e', 'r', 'm', 'p') "
            f"       OR (t.typtype = 'b' AND t.typelem = 0) "
            f"       OR (t.typtype = 'c' AND c.relkind = 'c')) "
            f"ORDER BY n.nspname, t.typname"
        )
        for toid, nspname, typname, typtype, typrelid, typdef_expr, typdef_raw in cur.fetchall():
            tctx = f"type {nspname}.{typname}"
            if typtype == "p":
                violations.append(f"[Layer 1 Type] forbidden shell type {tctx}")
            elif typtype == "b":
                violations.append(f"[Layer 1 Type] forbidden user base type {tctx}")
            if normalize_ident(typname).lstrip("_") in FORBIDDEN_BASE_TYPES:
                violations.append(f"[Layer 1 Type] forbidden user type name {tctx}")
            hits = find_forbidden_location_identifier(typname)
            if hits:
                violations.append(f"[Layer 1 Identifier] {tctx} matches {hits}")
            check_type_oid(toid, tctx)
            if typtype == "c" and typrelid:
                for attname, atttypid in rel_attrs.get(typrelid, ()):
                    ahits = find_forbidden_location_identifier(attname)
                    if ahits:
                        violations.append(
                            f"[Layer 1 Identifier] composite attr {nspname}.{typname}.{attname} matches {ahits}"
                        )
                    check_type_oid(atttypid, f"composite attr {nspname}.{typname}.{attname}")
                    bases = unwrap_base_types(atttypid)
                    if any(t in JSON_BASE_TYPES for _, t in bases):
                        violations.append(
                            f"[Layer 1 JSON Ratchet] standalone composite {nspname}.{typname}.{attname} wraps json/jsonb"
                        )
            if typtype in ("d", "r", "m"):
                bases = unwrap_base_types(toid)
                if any(t in JSON_BASE_TYPES for _, t in bases):
                    violations.append(
                        f"[Layer 1 JSON Ratchet] standalone {typtype} type {nspname}.{typname} wraps json/jsonb"
                    )
            if typtype == "d":
                if typdef_expr:
                    violations.extend(
                        audit_sql(typdef_expr, context=f"domain default {nspname}.{typname}")
                    )
                elif typdef_raw:
                    # Literal domain default without typdefaultbin node tree
                    escaped = typdef_raw.replace("'", "''")
                    violations.extend(
                        audit_sql(f"'{escaped}'", context=f"domain default {nspname}.{typname}")
                    )

        # Enum labels
        cur.execute(
            f"SELECT n.nspname, t.typname, e.enumlabel "
            f"FROM pg_catalog.pg_enum e "
            f"JOIN pg_catalog.pg_type t ON t.oid = e.enumtypid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, t.typname, e.enumsortorder"
        )
        for nspname, typname, label in cur.fetchall():
            lhits = find_forbidden_location_identifier(label)
            if lhits:
                violations.append(
                    f"[Layer 1 Identifier] enum label {nspname}.{typname}.{label!r} matches {lhits}"
                )

        # ── 9. Views & Materialized Views (Layer 2 SQL audit) ──────────────
        cur.execute(
            f"SELECT n.nspname, c.relname, pg_catalog.pg_get_viewdef(c.oid, true) "
            f"FROM pg_catalog.pg_class c "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} AND c.relkind IN ('v', 'm') "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, viewdef in cur.fetchall():
            violations.extend(
                audit_sql(viewdef or "", context=f"view {nspname}.{relname}")
            )

        # ── 10. Rules (pg_rewrite) ─────────────────────────────────────────
        cur.execute(
            f"SELECT n.nspname, c.relname, c.relkind, r.rulename, r.ev_type, "
            f"       r.is_instead, pg_catalog.pg_get_ruledef(r.oid, true) "
            f"FROM pg_catalog.pg_rewrite r "
            f"JOIN pg_catalog.pg_class c ON c.oid = r.ev_class "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, c.relname, r.rulename"
        )
        for nspname, relname, relkind, rulename, ev_type, is_instead, ruledef in cur.fetchall():
            rctx = f"rule {nspname}.{relname}.{rulename}"
            is_view_return = (
                relkind == "v" and rulename == "_RETURN" and str(ev_type) == "1" and bool(is_instead)
            )
            if not is_view_return:
                violations.append(f"[Layer 1 Rule] forbidden custom rule {rctx}")
            rhits = find_forbidden_location_identifier(rulename)
            if rhits:
                violations.append(f"[Layer 1 Identifier] {rctx} matches {rhits}")
            violations.extend(audit_sql(ruledef or "", context=rctx))

        # ── 11. Functions, Procedures, Aggregates (pg_proc) ────────────────
        cur.execute(
            f"SELECT p.oid, n.nspname, p.proname, p.prokind, l.lanname, "
            f"       p.prosecdef, p.probin, p.prosrc, "
            f"       p.prosqlbody IS NOT NULL AS has_sqlbody, "
            f"       p.prorettype, p.proargtypes::oid[], p.proallargtypes, "
            f"       p.proargnames, p.proconfig, "
            f"       pg_catalog.pg_get_function_identity_arguments(p.oid), "
            f"       CASE WHEN p.proargdefaults IS NOT NULL "
            f"            THEN pg_catalog.pg_get_expr(p.proargdefaults, 0) END, "
            f"       CASE WHEN p.prokind IN ('f', 'p') AND p.prosqlbody IS NOT NULL "
            f"            THEN pg_catalog.pg_get_functiondef(p.oid) END, "
            f"       EXISTS ("
            f"           SELECT 1 FROM pg_catalog.pg_depend dep "
            f"           JOIN pg_catalog.pg_extension ext ON ext.oid = dep.refobjid "
            f"           WHERE dep.classid = 'pg_catalog.pg_proc'::regclass "
            f"             AND dep.objid = p.oid "
            f"             AND dep.refclassid = 'pg_catalog.pg_extension'::regclass "
            f"             AND dep.deptype = 'e' "
            f"             AND ext.extname = 'pgcrypto'"
            f"       ) AS owned_by_pgcrypto "
            f"FROM pg_catalog.pg_proc p "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            f"JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, p.proname, p.oid"
        )
        for (
            poid,
            nspname,
            proname,
            prokind,
            lanname,
            prosecdef,
            probin,
            prosrc,
            has_sqlbody,
            prorettype,
            proargtypes,
            proallargtypes,
            proargnames,
            proconfig,
            identity_args,
            arg_defaults,
            funcdef_sqlbody,
            owned_by_pgcrypto,
        ) in cur.fetchall():
            fctx = f"function {nspname}.{proname}({identity_args})"
            is_verified_pgcrypto = (
                bool(owned_by_pgcrypto)
                and lanname == "c"
                and probin == "$libdir/pgcrypto"
                and (nspname, proname, identity_args, prosrc or "") in ALLOWED_PGCRYPTO_FUNCTIONS
            )

            if is_verified_pgcrypto:
                # Never short-circuit pgcrypto C functions ([P0-1]): enforce strict
                # posture even for allowlisted pgcrypto functions!
                if prokind != "f":
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} has invalid prokind {prokind!r}"
                    )
                if prosecdef:
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} must not be SECURITY DEFINER"
                    )
                if has_sqlbody:
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} has unexpected prosqlbody"
                    )
                if arg_defaults is not None:
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} has unexpected argdefaults"
                    )
                if proconfig:
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} has unexpected proconfig {proconfig!r}"
                    )
            else:
                if prokind not in ("f", "p"):
                    violations.append(
                        f"[Layer 1 Proc] unapproved prokind {prokind!r} on {fctx}"
                    )
                if lanname not in ALLOWED_USER_LANGUAGES:
                    violations.append(
                        f"[Layer 1 Language] forbidden language {lanname!r} on {fctx}"
                    )

            fhits = find_forbidden_location_identifier(proname)
            if fhits:
                violations.append(f"[Layer 1 Identifier] {fctx} name matches {fhits}")

            # Check return type + all argument types (IN, OUT, INOUT, VARIADIC, TABLE)
            check_type_oid(prorettype, f"{fctx} return type")
            for tid in (proargtypes or ()):
                check_type_oid(tid, f"{fctx} arg type")
            for tid in (proallargtypes or ()):
                check_type_oid(tid, f"{fctx} all-arg type")

            # Check parameter names
            for argname in (proargnames or ()):
                if argname:
                    ahits = find_forbidden_location_identifier(argname)
                    if ahits:
                        violations.append(
                            f"[Layer 1 Identifier] {fctx} param {argname!r} matches {ahits}"
                        )

            # Check ALL proconfig entries (search_path AND non-search_path GUCs [P1-5])
            for cfg in (proconfig or ()):
                violations.extend(audit_guc_setting(cfg, f"{fctx} proconfig"))

            # Check parameter default expressions (ZERO legacy pins)
            if arg_defaults:
                violations.extend(
                    audit_sql(arg_defaults, context=f"{fctx} argdefaults")
                )

            # Check prosrc with exact SHA-256 + prosecdef legacy pins
            # (Verified pgcrypto C symbol names are exact-pinned in ALLOWED_PGCRYPTO_FUNCTIONS.)
            if prosrc and not is_verified_pgcrypto:
                sha = hashlib.sha256(prosrc.encode("utf-8")).hexdigest()
                pin_key = (nspname, proname, identity_args, bool(prosecdef), sha)
                if (
                    pin_key in LEGACY_INVARIANT_A_PINS
                    or pin_key in LEGACY_INVARIANT_B_PINS
                    or pin_key in LEGACY_INVARIANT_C_PINS
                ):
                    matched_pins.add(pin_key)
                violations.extend(
                    audit_sql(
                        prosrc,
                        context=f"{fctx} prosrc",
                        pin_key=pin_key,
                    )
                )

            # Check SQL-standard BEGIN ATOMIC / RETURN bodies (ZERO legacy pins)
            if has_sqlbody and funcdef_sqlbody:
                violations.extend(
                    audit_sql(
                        funcdef_sqlbody,
                        context=f"{fctx} prosqlbody",
                    )
                )

        # ── 12. Custom Operators & Casts ───────────────────────────────────
        cur.execute(
            f"SELECT n.nspname, o.oprname, o.oprleft, o.oprright, o.oprresult "
            f"FROM pg_catalog.pg_operator o "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, o.oprname"
        )
        for nspname, oprname, oprleft, oprright, oprresult in cur.fetchall():
            octx = f"operator {nspname}.{oprname}"
            violations.append(f"[Layer 1 Operator] forbidden custom {octx}")
            for tid in (oprleft, oprright, oprresult):
                if tid:
                    check_type_oid(tid, octx)

        cur.execute(
            "SELECT c.oid, c.castsource, c.casttarget, c.castfunc "
            "FROM pg_catalog.pg_cast c "
            "WHERE c.oid >= 16384 "
            "ORDER BY c.oid"
        )
        for coid, csrc, ctgt, _cfunc in cur.fetchall():
            cctx = f"cast oid={coid}"
            violations.append(f"[Layer 1 Cast] forbidden custom {cctx}")
            check_type_oid(csrc, f"{cctx} source")
            check_type_oid(ctgt, f"{cctx} target")

        # ── 12b. Custom Transforms, Access Methods, Opclasses, Opfamilies,
        #         Conversions, Text Search Objects, Subscriptions, Large Objects,
        #         and Security Labels (R2 [P0-3]) ───────────────────────────
        cur.execute(
            "SELECT tr.oid, tr.trftype, coalesce(l.lanname, tr.trflang::text) "
            "FROM pg_catalog.pg_transform tr "
            "LEFT JOIN pg_catalog.pg_language l ON l.oid = tr.trflang "
            "WHERE tr.oid >= 16384 "
            "ORDER BY tr.oid"
        )
        for troid, trftype, lanname in cur.fetchall():
            trctx = f"transform oid={troid} (lang={lanname})"
            violations.append(f"[Layer 1 Transform] forbidden custom {trctx}")
            check_type_oid(trftype, trctx)

        cur.execute(
            "SELECT am.oid, am.amname, am.amtype "
            "FROM pg_catalog.pg_am am "
            "WHERE am.oid >= 16384 "
            "ORDER BY am.oid"
        )
        for amoid, amname, amtype in cur.fetchall():
            violations.append(
                f"[Layer 1 Access Method] forbidden custom access method {amname!r} (type={amtype!r}, oid={amoid})"
            )

        cur.execute(
            "SELECT n.nspname, oc.opcname, oc.opcintype, oc.oid "
            "FROM pg_catalog.pg_opclass oc "
            "JOIN pg_catalog.pg_namespace n ON n.oid = oc.opcnamespace "
            "WHERE oc.oid >= 16384 "
            "ORDER BY n.nspname, oc.opcname, oc.oid"
        )
        for nspname, opcname, opcintype, ocoid in cur.fetchall():
            octx = f"opclass {nspname}.{opcname} (oid={ocoid})"
            violations.append(f"[Layer 1 Opclass] forbidden custom {octx}")
            if opcintype:
                check_type_oid(opcintype, octx)

        cur.execute(
            "SELECT n.nspname, ofam.opfname, ofam.oid "
            "FROM pg_catalog.pg_opfamily ofam "
            "JOIN pg_catalog.pg_namespace n ON n.oid = ofam.opfnamespace "
            "WHERE ofam.oid >= 16384 "
            "ORDER BY n.nspname, ofam.opfname, ofam.oid"
        )
        for nspname, opfname, ofoid in cur.fetchall():
            violations.append(
                f"[Layer 1 Opfamily] forbidden custom opfamily {nspname}.{opfname} (oid={ofoid})"
            )

        cur.execute(
            "SELECT n.nspname, c.conname, c.oid "
            "FROM pg_catalog.pg_conversion c "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.connamespace "
            "WHERE c.oid >= 16384 "
            "ORDER BY n.nspname, c.conname, c.oid"
        )
        for nspname, conname, coid in cur.fetchall():
            violations.append(
                f"[Layer 1 Conversion] forbidden custom conversion {nspname}.{conname} (oid={coid})"
            )

        for ts_cat, ts_col, ts_ns, ts_label in (
            ("pg_ts_parser", "prsname", "prsnamespace", "text search parser"),
            ("pg_ts_dict", "dictname", "dictnamespace", "text search dictionary"),
            ("pg_ts_template", "tmplname", "tmplnamespace", "text search template"),
            ("pg_ts_config", "cfgname", "cfgnamespace", "text search configuration"),
        ):
            cur.execute(
                f"SELECT n.nspname, ts.{ts_col}, ts.oid "
                f"FROM pg_catalog.{ts_cat} ts "
                f"JOIN pg_catalog.pg_namespace n ON n.oid = ts.{ts_ns} "
                f"WHERE ts.oid >= 16384 "
                f"ORDER BY n.nspname, ts.{ts_col}, ts.oid"
            )
            for nspname, tsname, tsoid in cur.fetchall():
                violations.append(
                    f"[Layer 1 Text Search] forbidden custom {ts_label} {nspname}.{tsname} (oid={tsoid})"
                )

        cur.execute(
            "SELECT s.oid, s.subname FROM pg_catalog.pg_subscription s ORDER BY s.subname, s.oid"
        )
        for suboid, subname in cur.fetchall():
            violations.append(
                f"[Layer 1 Subscription] forbidden logical subscription {subname!r} (oid={suboid})"
            )

        cur.execute(
            "SELECT lo.oid FROM pg_catalog.pg_largeobject_metadata lo ORDER BY lo.oid"
        )
        for (looid,) in cur.fetchall():
            violations.append(
                f"[Layer 1 Large Object] forbidden large object oid={looid}"
            )

        cur.execute(
            "SELECT sl.classoid::regclass::text, sl.objoid, sl.objsubid, sl.provider, sl.label "
            "FROM pg_catalog.pg_seclabel sl "
            "ORDER BY sl.classoid, sl.objoid, sl.objsubid"
        )
        for cls_name, objoid, objsubid, provider, label in cur.fetchall():
            violations.append(
                f"[Layer 1 SecLabel] forbidden security label on {cls_name}({objoid},{objsubid}) "
                f"provider={provider!r} label={label!r}"
            )

        cur.execute(
            "SELECT sl.classoid::regclass::text, sl.objoid, sl.provider, sl.label "
            "FROM pg_catalog.pg_shseclabel sl "
            "ORDER BY sl.classoid, sl.objoid"
        )
        for cls_name, objoid, provider, label in cur.fetchall():
            violations.append(
                f"[Layer 1 Shared SecLabel] forbidden shared security label on {cls_name}({objoid}) "
                f"provider={provider!r} label={label!r}"
            )

        # ── 13. Constraints (CHECK, UNIQUE, PK, FK, EXCLUDE) ───────────────
        cur.execute(
            f"SELECT n.nspname, coalesce(c.relname, t.typname), con.conname, "
            f"       pg_catalog.pg_get_constraintdef(con.oid, true) "
            f"FROM pg_catalog.pg_constraint con "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = con.connamespace "
            f"LEFT JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
            f"LEFT JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, con.conname"
        )
        for nspname, objname, conname, condef in cur.fetchall():
            cctx = f"constraint {nspname}.{objname}.{conname}"
            chits = find_forbidden_location_identifier(conname)
            if chits:
                violations.append(f"[Layer 1 Identifier] {cctx} matches {chits}")
            violations.extend(audit_sql(condef or "", context=cctx))

        # ── 14. Column Defaults & Generated Columns (STORED + PG18 VIRTUAL) ─
        cur.execute(
            f"SELECT n.nspname, c.relname, a.attname, "
            f"       pg_catalog.pg_get_expr(d.adbin, d.adrelid) "
            f"FROM pg_catalog.pg_attrdef d "
            f"JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"JOIN pg_catalog.pg_attribute a "
            f"  ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
            f"WHERE {user_schema_filter} AND NOT a.attisdropped "
            f"ORDER BY n.nspname, c.relname, a.attnum"
        )
        for nspname, relname, attname, expr in cur.fetchall():
            violations.extend(
                audit_sql(
                    expr or "", context=f"attrdef {nspname}.{relname}.{attname}"
                )
            )

        # ── 14b. Partitioned Table Key Expressions & Child Partition Bounds ([P0-3])
        cur.execute(
            f"SELECT n.nspname, c.relname, "
            f"       pg_catalog.pg_get_expr(pt.partexprs, pt.partrelid) "
            f"FROM pg_catalog.pg_partitioned_table pt "
            f"JOIN pg_catalog.pg_class c ON c.oid = pt.partrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} AND pt.partexprs IS NOT NULL "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, partexprs in cur.fetchall():
            violations.extend(
                audit_sql(
                    partexprs or "",
                    context=f"partition expr {nspname}.{relname}",
                )
            )

        cur.execute(
            f"SELECT n.nspname, c.relname, "
            f"       pg_catalog.pg_get_expr(c.relpartbound, c.oid) "
            f"FROM pg_catalog.pg_class c "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} AND c.relpartbound IS NOT NULL "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, bound_expr in cur.fetchall():
            violations.extend(
                audit_sql(
                    bound_expr or "",
                    context=f"partition bound {nspname}.{relname}",
                )
            )

        # ── 15. Indexes (names, expressions, partial predicates) ───────────
        cur.execute(
            f"SELECT n.nspname, c.relname, pg_catalog.pg_get_indexdef(i.indexrelid) "
            f"FROM pg_catalog.pg_index i "
            f"JOIN pg_catalog.pg_class c ON c.oid = i.indexrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, idxname, idxdef in cur.fetchall():
            ictx = f"index {nspname}.{idxname}"
            ihits = find_forbidden_location_identifier(idxname)
            if ihits:
                violations.append(f"[Layer 1 Identifier] {ictx} matches {ihits}")
            violations.extend(audit_sql(idxdef or "", context=ictx))

        # ── 15b. Extended Statistics Objects (pg_statistic_ext.stxexprs) ───
        cur.execute(
            f"SELECT n.nspname, sx.stxname, c.relname, "
            f"       CASE WHEN sx.stxexprs IS NOT NULL "
            f"            THEN pg_catalog.pg_get_expr(sx.stxexprs, sx.stxrelid) END "
            f"FROM pg_catalog.pg_statistic_ext sx "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = sx.stxnamespace "
            f"JOIN pg_catalog.pg_class c ON c.oid = sx.stxrelid "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, sx.stxname"
        )
        for nspname, stxname, relname, stxexprs in cur.fetchall():
            sctx = f"statistics {nspname}.{stxname} on {relname}"
            shits = find_forbidden_location_identifier(stxname)
            if shits:
                violations.append(f"[Layer 1 Identifier] {sctx} matches {shits}")
            if stxexprs:
                violations.extend(audit_sql(stxexprs, context=sctx))

        # ── 16. RLS Policies ───────────────────────────────────────────────
        cur.execute(
            f"SELECT n.nspname, c.relname, pol.polname, "
            f"       pg_catalog.pg_get_expr(pol.polqual, pol.polrelid), "
            f"       pg_catalog.pg_get_expr(pol.polwithcheck, pol.polrelid) "
            f"FROM pg_catalog.pg_policy pol "
            f"JOIN pg_catalog.pg_class c ON c.oid = pol.polrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, c.relname, pol.polname"
        )
        for nspname, relname, polname, polqual, polwithcheck in cur.fetchall():
            pctx = f"policy {nspname}.{relname}.{polname}"
            phits = find_forbidden_location_identifier(polname)
            if phits:
                violations.append(f"[Layer 1 Identifier] {pctx} matches {phits}")
            if polqual:
                violations.extend(audit_sql(polqual, context=f"{pctx} USING"))
            if polwithcheck:
                violations.extend(
                    audit_sql(polwithcheck, context=f"{pctx} WITH CHECK")
                )

        # ── 17. Triggers (names, WHEN quals, trigger arguments) ────────────
        cur.execute(
            f"SELECT n.nspname, c.relname, t.tgname, t.tgisinternal, "
            f"       pg_catalog.pg_get_triggerdef(t.oid, true), "
            f"       fn_ns.nspname "
            f"FROM pg_catalog.pg_trigger t "
            f"JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"JOIN pg_catalog.pg_proc fn ON fn.oid = t.tgfoid "
            f"JOIN pg_catalog.pg_namespace fn_ns ON fn_ns.oid = fn.pronamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, c.relname, t.tgname"
        )
        for nspname, relname, tgname, is_internal, tgdef, fn_nsp in cur.fetchall():
            tctx = f"trigger {nspname}.{relname}.{tgname}"
            if is_internal:
                if fn_nsp != "pg_catalog":
                    violations.append(
                        f"[Layer 1 Trigger] internal trigger {tctx} calls non-pg_catalog {fn_nsp!r}"
                    )
                continue
            thits = find_forbidden_location_identifier(tgname)
            if thits:
                violations.append(f"[Layer 1 Identifier] {tctx} matches {thits}")
            violations.extend(
                audit_sql(tgdef or "", context=tctx, kind="trigger")
            )

        # ── 17b. Logical Publications & Row-Filter Expressions ([P0-3]) ────
        cur.execute("SELECT pubname FROM pg_catalog.pg_publication ORDER BY pubname")
        for (pubname,) in cur.fetchall():
            violations.append(f"[Layer 1 Publication] forbidden publication {pubname!r}")
            phits = find_forbidden_location_identifier(pubname)
            if phits:
                violations.append(
                    f"[Layer 1 Identifier] publication {pubname!r} matches {phits}"
                )

        cur.execute(
            "SELECT pub.pubname, n.nspname, c.relname, "
            "       pg_catalog.pg_get_expr(pr.prqual, pr.prrelid) "
            "FROM pg_catalog.pg_publication_rel pr "
            "JOIN pg_catalog.pg_publication pub ON pub.oid = pr.prpubid "
            "JOIN pg_catalog.pg_class c ON c.oid = pr.prrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE pr.prqual IS NOT NULL "
            "ORDER BY pub.pubname, n.nspname, c.relname"
        )
        for pubname, nspname, relname, prqual in cur.fetchall():
            violations.extend(
                audit_sql(
                    prqual or "",
                    context=f"publication {pubname} filter on {nspname}.{relname}",
                )
            )

        # ── 18. SQL Comments (pg_description across user + information_schema
        #        of ANY oid, plus pg_shdescription for databases/roles [P2-6])
        cur.execute(
            "SELECT d.classoid::regclass::text, d.objoid, d.objsubid, d.description "
            "FROM pg_catalog.pg_description d "
            "WHERE NOT ("
            "      d.objoid < 16384 AND ("
            "          EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_class c "
            "              JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "              WHERE d.classoid = 'pg_catalog.pg_class'::regclass "
            "                AND c.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_proc p "
            "              JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "              WHERE d.classoid = 'pg_catalog.pg_proc'::regclass "
            "                AND p.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_type t "
            "              JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            "              WHERE d.classoid = 'pg_catalog.pg_type'::regclass "
            "                AND t.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_operator o "
            "              JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
            "              WHERE d.classoid = 'pg_catalog.pg_operator'::regclass "
            "                AND o.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_namespace n "
            "              WHERE d.classoid = 'pg_catalog.pg_namespace'::regclass "
            "                AND n.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR d.classoid IN ("
            "              'pg_catalog.pg_cast'::regclass,"
            "              'pg_catalog.pg_am'::regclass,"
            "              'pg_catalog.pg_opclass'::regclass,"
            "              'pg_catalog.pg_opfamily'::regclass,"
            "              'pg_catalog.pg_conversion'::regclass,"
            "              'pg_catalog.pg_collation'::regclass,"
            "              'pg_catalog.pg_ts_config'::regclass,"
            "              'pg_catalog.pg_ts_dict'::regclass,"
            "              'pg_catalog.pg_ts_parser'::regclass,"
            "              'pg_catalog.pg_ts_template'::regclass,"
            "              'pg_catalog.pg_language'::regclass"
            "          )"
            "      )"
            ") "
            "ORDER BY d.classoid, d.objoid, d.objsubid"
        )
        for cls_name, objoid, objsubid, desc in cur.fetchall():
            dhits = find_forbidden_comment_terms(desc or "")
            if dhits:
                violations.append(
                    f"[Layer 1 Comment] {cls_name}({objoid},{objsubid}) matches {dhits}"
                )

        cur.execute(
            "SELECT d.classoid::regclass::text, d.objoid, d.description "
            "FROM pg_catalog.pg_shdescription d "
            "ORDER BY d.classoid, d.objoid"
        )
        for cls_name, objoid, desc in cur.fetchall():
            dhits = find_forbidden_comment_terms(desc or "")
            if dhits:
                violations.append(
                    f"[Layer 1 Shared Comment] {cls_name}({objoid}) matches {dhits}"
                )

        # ── 19. Database / Role Default Settings (pg_db_role_setting [P1-5])
        cur.execute(
            "SELECT coalesce(d.datname, '*'), coalesce(r.rolname, '*'), s.setconfig "
            "FROM pg_catalog.pg_db_role_setting s "
            "LEFT JOIN pg_catalog.pg_database d ON d.oid = s.setdatabase "
            "LEFT JOIN pg_catalog.pg_roles r ON r.oid = s.setrole"
        )
        for datname, rolname, setconfig in cur.fetchall():
            for cfg in (setconfig or ()):
                violations.extend(
                    audit_guc_setting(
                        cfg, f"pg_db_role_setting({datname},{rolname})"
                    )
                )

        # ── 20. Anti-Pollution Checks on pg_catalog & information_schema ([P0-1])
        # In PostgreSQL 18, all initdb-created objects in pg_catalog and
        # information_schema have oid < 16384 (FirstNormalObjectId). ANY object
        # with oid >= 16384 in either system schema is unconditionally forbidden.
        cur.execute(
            "SELECT n.nspname, c.relname, c.relkind, c.oid "
            "FROM pg_catalog.pg_class c "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema') "
            "  AND c.oid >= 16384 "
            "ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, relkind, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user relation {nspname}.{relname} ({relkind}, oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, p.proname, l.lanname, p.oid "
            "FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema') "
            "  AND p.oid >= 16384 "
            "ORDER BY n.nspname, p.proname"
        )
        for nspname, proname, lanname, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user function {nspname}.{proname} ({lanname}, oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, t.typname, t.typtype, t.oid "
            "FROM pg_catalog.pg_type t "
            "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema') "
            "  AND t.oid >= 16384 "
            "ORDER BY n.nspname, t.typname"
        )
        for nspname, typname, typtype, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user type {nspname}.{typname} ({typtype}, oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, r.rulename, r.oid "
            "FROM pg_catalog.pg_rewrite r "
            "JOIN pg_catalog.pg_class c ON c.oid = r.ev_class "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema') "
            "  AND r.oid >= 16384 "
            "ORDER BY n.nspname, c.relname, r.rulename"
        )
        for nspname, relname, rulename, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user rule {nspname}.{relname}.{rulename} (oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, coalesce(c.relname, t.typname), con.conname, con.oid "
            "FROM pg_catalog.pg_constraint con "
            "JOIN pg_catalog.pg_namespace n ON n.oid = con.connamespace "
            "LEFT JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
            "LEFT JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema') "
            "  AND con.oid >= 16384 "
            "ORDER BY n.nspname, con.conname"
        )
        for nspname, objname, conname, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user constraint {nspname}.{objname}.{conname} (oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, a.attname, d.oid "
            "FROM pg_catalog.pg_attrdef d "
            "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "JOIN pg_catalog.pg_attribute a "
            "  ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema') "
            "  AND d.oid >= 16384 "
            "ORDER BY n.nspname, c.relname, a.attnum"
        )
        for nspname, relname, attname, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user attrdef {nspname}.{relname}.{attname} (oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, i.indexrelid "
            "FROM pg_catalog.pg_index i "
            "JOIN pg_catalog.pg_class c ON c.oid = i.indexrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema') "
            "  AND i.indexrelid >= 16384 "
            "ORDER BY n.nspname, c.relname"
        )
        for nspname, idxname, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user index {nspname}.{idxname} (oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, o.oprname, o.oid "
            "FROM pg_catalog.pg_operator o "
            "JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema') "
            "  AND o.oid >= 16384 "
            "ORDER BY n.nspname, o.oprname"
        )
        for nspname, oprname, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user operator {nspname}.{oprname} (oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, sx.stxname, cn.nspname, c.relname, sx.oid "
            "FROM pg_catalog.pg_statistic_ext sx "
            "JOIN pg_catalog.pg_namespace n ON n.oid = sx.stxnamespace "
            "JOIN pg_catalog.pg_class c ON c.oid = sx.stxrelid "
            "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') "
            "       OR cn.nspname IN ('pg_catalog', 'information_schema')) "
            "  AND sx.oid >= 16384 "
            "ORDER BY n.nspname, sx.stxname"
        )
        for nspname, stxname, relnsp, relname, _oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user statistics {nspname}.{stxname} "
                f"on {relnsp}.{relname} (oid>=16384)"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, t.tgname "
            "FROM pg_catalog.pg_trigger t "
            "JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema')"
        )
        for nspname, relname, tgname in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] trigger {tgname} on {nspname}.{relname}"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, pol.polname "
            "FROM pg_catalog.pg_policy pol "
            "JOIN pg_catalog.pg_class c ON c.oid = pol.polrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema')"
        )
        for nspname, relname, polname in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] policy {polname} on {nspname}.{relname}"
            )

        # Enforce exact column allowlist on the 4 built-in information_schema tables
        # (catches `ALTER TABLE information_schema.sql_features ADD COLUMN ...`,
        # which keeps pg_class.oid < 16384!) and check all information_schema columns.
        cur.execute(
            "SELECT c.relname, c.relkind, c.oid "
            "FROM pg_catalog.pg_class c "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = 'information_schema' "
            "  AND c.relkind IN ('r', 'p', 'v', 'm', 'f')"
        )
        for relname, relkind, reloid in cur.fetchall():
            if relkind in ("r", "p", "m", "f") and relname not in ALLOWED_INFORMATION_SCHEMA_TABLES:
                violations.append(
                    f"[Layer 1 System Pollution] unapproved table information_schema.{relname}"
                )
            expected_cols = ALLOWED_INFORMATION_SCHEMA_TABLES.get(relname) if relkind == "r" else None
            for attname, atttypid in rel_attrs.get(reloid, ()):
                if expected_cols is not None and attname not in expected_cols:
                    violations.append(
                        f"[Layer 1 System Pollution] unexpected column information_schema.{relname}.{attname}"
                    )
                check_type_oid(atttypid, f"information_schema.{relname}.{attname}")
                bases = unwrap_base_types(atttypid)
                if any(t in JSON_BASE_TYPES for _, t in bases):
                    violations.append(
                        f"[Layer 1 System Pollution] json/jsonb column information_schema.{relname}.{attname}"
                    )
                col_hits = find_forbidden_location_identifier(attname)
                if col_hits:
                    violations.append(
                        f"[Layer 1 System Pollution] information_schema.{relname}.{attname} matches {col_hits}"
                    )

        # ── 20b. In-Place information_schema Mutation Guards (ALL OIDs) ────
        # Superusers can run CREATE OR REPLACE FUNCTION/VIEW and ALTER DOMAIN
        # SET DEFAULT in information_schema while preserving oid < 16384.
        # Audit EVERY information_schema function, domain, and view regardless of OID!
        cur.execute(
            "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosecdef, p.prosrc, "
            "       p.prosqlbody IS NOT NULL AS has_sqlbody, "
            "       p.prorettype, p.proargtypes::oid[], p.proallargtypes, "
            "       p.proargnames, p.proconfig, "
            "       p.proargdefaults IS NOT NULL AS has_defaults, "
            "       CASE WHEN p.prokind IN ('f', 'p') AND p.prosqlbody IS NOT NULL "
            "            THEN pg_catalog.pg_get_functiondef(p.oid) END "
            "FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
            "WHERE n.nspname = 'information_schema' "
            "ORDER BY p.proname, p.oid"
        )
        for (
            _poid,
            proname,
            prokind,
            lanname,
            prosecdef,
            prosrc,
            has_sqlbody,
            prorettype,
            proargtypes,
            proallargtypes,
            proargnames,
            proconfig,
            has_defaults,
            funcdef_sqlbody,
        ) in cur.fetchall():
            ictx = f"information_schema.{proname}"
            if prokind != "f" or lanname != "sql" or not proname.startswith("_pg_"):
                violations.append(
                    f"[Layer 1 System Pollution] invalid information_schema function {ictx} "
                    f"(kind={prokind!r}, lang={lanname!r})"
                )
            if prosecdef:
                violations.append(
                    f"[Layer 1 System Pollution] {ictx} must not be SECURITY DEFINER"
                )
            if proconfig is not None:
                violations.append(
                    f"[Layer 1 System Pollution] {ictx} has unexpected proconfig {proconfig!r}"
                )
            if has_defaults:
                violations.append(
                    f"[Layer 1 System Pollution] {ictx} has unexpected parameter defaults"
                )
            for argname in (proargnames or ()):
                if argname:
                    ahits = find_forbidden_location_identifier(argname)
                    if ahits:
                        violations.append(
                            f"[Layer 1 System Pollution] {ictx} param {argname!r} matches {ahits}"
                        )
            check_type_oid(prorettype, f"{ictx} return type")
            for tid in (proargtypes or ()):
                check_type_oid(tid, f"{ictx} arg type")
            for tid in (proallargtypes or ()):
                check_type_oid(tid, f"{ictx} all-arg type")
            if prosrc:
                violations.extend(audit_sql(prosrc, context=f"{ictx} prosrc"))
            if has_sqlbody and funcdef_sqlbody:
                violations.extend(audit_sql(funcdef_sqlbody, context=f"{ictx} prosqlbody"))

        cur.execute(
            "SELECT t.typname, "
            "       CASE WHEN t.typdefaultbin IS NOT NULL "
            "            THEN pg_catalog.pg_get_expr(t.typdefaultbin, 0) END, "
            "       t.typdefault "
            "FROM pg_catalog.pg_type t "
            "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            "WHERE n.nspname = 'information_schema' AND t.typtype = 'd' "
            "ORDER BY t.typname"
        )
        for typname, typdef_expr, typdef_raw in cur.fetchall():
            if typdef_expr is not None or typdef_raw is not None:
                norm_expr = " ".join((typdef_expr or "").split())
                norm_raw = " ".join((typdef_raw or "").split())
                is_builtin_ts_default = (
                    typname == "time_stamp"
                    and (not norm_expr or norm_expr in INFORMATION_SCHEMA_TIMESTAMP_DEFAULTS)
                    and (not norm_raw or norm_raw in INFORMATION_SCHEMA_TIMESTAMP_DEFAULTS)
                )
                if not is_builtin_ts_default:
                    violations.append(
                        f"[Layer 1 System Pollution] information_schema domain {typname} has forbidden DEFAULT"
                    )
                if typdef_expr:
                    violations.extend(
                        audit_sql(typdef_expr, context=f"information_schema domain {typname}")
                    )

        cur.execute(
            "SELECT c.relname, pg_catalog.pg_get_viewdef(c.oid, true) "
            "FROM pg_catalog.pg_class c "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = 'information_schema' AND c.relkind = 'v' "
            "ORDER BY c.relname"
        )
        for relname, viewdef in cur.fetchall():
            allowed_exec = (
                INFORMATION_SCHEMA_ALLOWED_EXECUTE_STRINGS
                if relname in INFORMATION_SCHEMA_EXECUTE_LITERAL_VIEWS
                else frozenset()
            )
            violations.extend(
                audit_sql(
                    viewdef or "",
                    context=f"information_schema view {relname}",
                    allowed_execute_literals=allowed_exec,
                )
            )

    return violations, matched_pins


# ── Migration Source Helper (Zero-DB Pre-Verification of Landed 0001..0156) ──

_MIGRATION_FILENAME_RE = re.compile(r"^[0-9]{4}_.*\.sql$")


def _discover_migration_sql_files(
    migrations_dir: pathlib.Path = MIGRATIONS_DIR,
) -> list[pathlib.Path]:
    """Return every ``*.sql`` file in ``migrations_dir`` (matching ``db/apply_harness.py:68``),
    failing closed if any file does not match ``^[0-9]{4}_.*\\.sql$`` ([P2-6])."""
    paths = sorted(migrations_dir.glob("*.sql"))
    bad = [p.name for p in paths if not _MIGRATION_FILENAME_RE.match(p.name)]
    if bad:
        raise AssertionError(
            f"Unnumbered or malformed migration SQL file(s) in {migrations_dir}: {bad!r}"
        )
    return paths


def _extract_final_migration_functions() -> dict[tuple[str, str, str], tuple[str, str]]:
    """Extract final ``(schema, name, raw_args) -> (filename, prosrc)`` across
    all landed migrations ``db/migrations/*.sql`` without needing a DB."""
    funcs: dict[tuple[str, str, str], tuple[str, str]] = {}
    for path in _discover_migration_sql_files():
        raw = strip_comments(path.read_text(encoding="utf-8"))
        for m in re.finditer(
            r"\bCREATE\s+(?:OR\s+REPLACE\s+)?(?:FUNCTION|PROCEDURE)\s+([a-zA-Z0-9_.\"]+)\s*\(",
            raw,
            re.I,
        ):
            fullname = m.group(1).replace('"', "").casefold()
            sch, fn = fullname.split(".", 1) if "." in fullname else ("public", fullname)
            idx = m.end()
            depth, in_sq = 1, False
            while idx < len(raw) and depth > 0:
                ch = raw[idx]
                if ch == "'":
                    in_sq = not in_sq
                elif not in_sq:
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                idx += 1
            args = " ".join(raw[m.end() : idx - 1].split())
            j = idx
            prosrc: str | None = None
            while j < len(raw):
                dm = _DOLLAR_TAG_RE.match(raw, j)
                if dm:
                    tag = dm.group(0)
                    end = raw.find(tag, dm.end())
                    if end == -1:
                        break
                    prosrc = raw[dm.end() : end]
                    j = end + len(tag)
                    continue
                if raw[j] == ";":
                    break
                j += 1
            if prosrc is not None:
                funcs[(sch, fn, args)] = (path.name, prosrc)
    return funcs


# ── Zero-DB Pure-Python Unit Tests ───────────────────────────────────────────

class NoPersonLocationLiveInvariantsUnitTest(unittest.TestCase):
    """Pure-Python unit tests verifying the PG18 lexer, constant folder,
    Invariants A/B/C, SHA-256 legacy pins, R1/R2/R3 attack payloads, and
    zero false positives across all 156 landed migrations."""

    def test_lexer_comments_whitespace_and_quotes(self):
        # Nested block comments + bare-CR line comment termination
        sql = "/* outer /* inner */ */ -- line\rSELECT '(0,0)'::point"
        toks = lex_pg_sql(sql)
        idents = [t.value.lower() for t in toks if t.kind == "IDENT"]
        self.assertEqual(idents, ["select", "point"])

        # Non-ASCII NBSP (\u00a0) is NOT ASCII whitespace in PG18 scan.l
        toks_nbsp = lex_pg_sql("SELECT \u00a0point")
        self.assertTrue(any("\u00a0" in t.value for t in toks_nbsp if t.kind == "IDENT"))

        # E'...' escape string with UTF-8 hex bytes, octal, \u, surrogate pairs, & newline continuation
        toks_e = lex_pg_sql(r"SELECT E'\x70\157'" "\n" r"'\u0069nt'")
        strs = [t.value for t in toks_e if t.kind == "STR"]
        self.assertEqual(strs, ["point"])

        # U&'...' with custom UESCAPE and newline continuation
        toks_u = lex_pg_sql("SELECT U&'p!006f'\n'int' UESCAPE '!'")
        self.assertEqual([t.value for t in toks_u if t.kind == "STR"], ["point"])

        # U&"..." identifier with surrogate-free 6-digit \+00006f escape
        toks_uid = lex_pg_sql(r'SELECT x::U&"p\+00006fint"')
        self.assertIn("point", [t.value for t in toks_uid if t.kind == "IDENT"])

        # Dollar quotes with non-ASCII tag & positional $1
        toks_dq = lex_pg_sql("SELECT $1, $λ$inet_client_addr$λ$")
        self.assertIn(Token("PARAM", "$1"), toks_dq)
        self.assertIn(Token("STR", "inet_client_addr", quoted=True), toks_dq)

        # Unterminated block comment / quote / dollar-quote fail closed
        for bad in ("/* unclosed /* nested */", "'unclosed", 'SELECT "unclosed', "SELECT $a$nope"):
            v = audit_sql_definition(bad, context="malformed")
            self.assertTrue(any("Fail-Closed" in m for m in v), (bad, v))

    def test_invariant_a_defeats_all_r1_r2_r3_gram_y_bypasses(self):
        attacks = [
            # Classic casts & array/schema/quoted forms
            "SELECT '(0,0)'::point",
            "SELECT '(0,0)'::pg_catalog.point",
            'SELECT \'(0,0)\'::"point"',
            'SELECT \'(0,0)\'::"_point"',
            'SELECT \'(0,0)\'::U&"p\\006fint"',
            'SELECT \'(0,0)\'::U&"p!006fint" UESCAPE \'!\'',
            "SELECT CAST('(0,0)' AS pg_catalog.point[])",
            "SELECT CAST('192.0.2.1' AS inet)",
            "SELECT CAST('192.0.2.0/24' AS cidr)",
            "SELECT CAST('08:00:2b:01:02:03' AS macaddr)",
            "SELECT CAST('08:00:2b:01:02:03:04:05' AS macaddr8)",
            # R3 gram.y P0 bypasses (JSON_TABLE, XMLTABLE, ROW, ARRAY, VARIADIC, typed literals)
            "SELECT * FROM JSON_TABLE('{\"a\":\"(1,2)\"}', '$' COLUMNS (p point PATH '$.a'))",
            "SELECT * FROM XMLTABLE('/x' PASSING '<x/>'::xml COLUMNS p point PATH '.')",
            "SELECT ROW('(0,0)'::point)",
            "SELECT ARRAY['(0,0)']::point[]",
            "SELECT f(VARIADIC ARRAY['192.0.2.1']::inet[])",
            "SELECT point '(0,0)'",
            "SELECT box '((0,0),(1,1))'",
            "SELECT path '((0,0),(1,1))'",
            "SELECT polygon '((0,0),(1,1),(0,1))'",
            "SELECT circle '<(0,0),1>'",
            "SELECT line '{1,2,3}'",
            "SELECT lseg '((0,0),(1,1))'",
            "SELECT inet '192.0.2.1'",
            "SELECT macaddr '08:00:2b:01:02:03'",
            # Catalog & PostGIS / earthdistance functions & views
            "SELECT pg_catalog.inet_client_addr()",
            "SELECT client_addr FROM pg_stat_activity",
            "SELECT ST_MakePoint(1.0, 2.0)",
            "SELECT ll_to_earth(1.0, 2.0)",
            # [P0-3] PG18 geometric / network / stat backend functions
            "SELECT point_in('(0,0)')",
            "SELECT poly_in('((0,0),(1,1),(0,1))')",
            "SELECT poly_contain_pt(a, b)",
            "SELECT point_distance(a, b)",
            "SELECT box_in('((0,0),(1,1))')",
            "SELECT circle_in('<(0,0),1>')",
            "SELECT path_in('((0,0),(1,1))')",
            "SELECT lseg_in('((0,0),(1,1))')",
            "SELECT line_in('{1,2,3}')",
            "SELECT inet_in('192.0.2.1')",
            "SELECT cidr_in('192.0.2.0/24')",
            "SELECT macaddr_in('08:00:2b:01:02:03')",
            "SELECT macaddr8_in('08:00:2b:01:02:03:04:05')",
            "SELECT pt_contained_circle(a, b)",
            "SELECT dist_pp(a, b)",
            "SELECT area(x)",
            "SELECT * FROM pg_stat_get_activity(NULL)",
            "SELECT * FROM pg_stat_get_wal_senders()",
            "SELECT pg_stat_get_backend_client_addr(1)",
            # [P0-2] Built-in PG18 spatial/network operators & family() calls
            "SELECT '192.0.2.1' <<= '192.0.2.0/24'",
            "SELECT '192.0.2.0/24' >>= '192.0.2.1'",
            "SELECT '(0,5)' >^ '(0,1)'",
            "SELECT '(0,1)' <^ '(0,5)'",
            "SELECT '((0,0),(1,0))' ?- '((0,0),(2,0))'",
            "SELECT '((0,0),(0,1))' ?| '((0,0),(0,2))'",
            "SELECT '((0,0),(1,0))' ?-| '((0,0),(0,1))'",
            "SELECT '((0,0),(1,0))' ?|| '((0,1),(1,1))'",
            "SELECT '((0,0),(2,2))' ?# '((1,1),(3,3))'",
            "SELECT @-@ '((0,0),(1,1))'",
            "SELECT @@ '((0,0),(1,1))'",
            "SELECT '(0,0)' ## '((1,0),(1,2))'",
            "SELECT '((0,0),(1,1))' <<| '((0,2),(1,3))'",
            "SELECT '((0,2),(1,3))' |>> '((0,0),(1,1))'",
            "SELECT '((0,0),(1,1))' &<| '((0,1),(1,2))'",
            "SELECT '((0,1),(1,2))' |&> '((0,0),(1,1))'",
            "SELECT '(0,0)' <-> '(3,4)'",
            "SELECT '(0,0)' ~= '(0,0)'",
            "SELECT pg_catalog.family('192.0.2.1')",
            "SELECT family('192.0.2.1')",
            'SELECT "family"(\'192.0.2.1\')',
            # [P1-5] Additional network/connection system catalogs
            "SELECT * FROM pg_stat_wal_receiver",
            "SELECT * FROM pg_stat_get_wal_receiver()",
            "SELECT * FROM pg_stat_ssl",
            "SELECT * FROM pg_ident_file_mappings",
            # Homoglyph / NFKD / zero-width obfuscated identifiers
            "SELECT x::\uff50\uff4f\uff49\uff4e\uff54",          # fullwidth point
            "SELECT x::p\u043eint",                              # Cyrillic о
            'SELECT x::"po\u200bint"',                           # zero-width space
            "DECLARE user_lat double precision; BEGIN RETURN user_lat; END;",
            "DECLARE homeAddress text; BEGIN RETURN homeAddress; END;",
            "DECLARE client_ip text; BEGIN RETURN client_ip; END;",
        ]
        for sql in attacks:
            violations = audit_sql_definition(sql, context="attack-a")
            self.assertTrue(
                any("[Invariant A]" in v for v in violations),
                f"Invariant A missed attack: {sql!r} -> {violations}",
            )

    def test_invariant_b_defeats_string_obfuscation_and_folding_bypasses(self):
        attacks = [
            "SELECT 'point'",
            "SELECT 'po'\n'int'",
            "SELECT 'po' -- comment\n'int'",
            r"SELECT E'\x70\x6f\x69\x6e\x74'",
            r"SELECT E'\160\157\151\156\164'",
            r"SELECT E'\u0070\u006f\u0069\u006e\u0074'",
            "SELECT U&'p\\006fint'",
            "SELECT U&'p!006f'\n'int' UESCAPE '!'",
            "SELECT $$inet_client_addr$$",
            "SELECT $q$geohash$q$",
            "SELECT 'po' || 'int'",
            "SELECT 'p' || 'o' || 'i' || 'n' || 't'",
            "SELECT ('po'::text) || ('int'::pg_catalog.text)",
            "SELECT concat('po', 'int')",
            "SELECT pg_catalog.concat_ws('', 'in', 'et')",
            "SELECT format('%s%s', 'mac', 'addr')",
            "SELECT chr(112) || chr(111) || chr(105) || chr(110) || chr(116)",
            "SELECT chr(0x70) || chr(100 + 11) || chr(105) || chr(110) || chr(116)",
            "SELECT reverse('tniop')",
            "SELECT replace('pXint', 'X', 'o')",
            "SELECT reverse(concat('tn', chr(105), 'op'))",
            "SELECT decode('706f696e74', 'hex')",
            "SELECT decode('cG9pbnQ=', 'base64')",
            r"SELECT convert_from('\x706f696e74'::bytea, 'UTF8')",
            "SELECT X'706f696e74'",
            "SELECT B'0111000001101111011010010110111001110100'",
            "SELECT 'EXECUTE SELECT 1'",
            "SELECT 'user_\u200blocation'",
            "SELECT 'l\u0430titude'",  # Cyrillic а
            "SELECT 'home_address'",
            # [P1-5] Extended constant folding & camelCase string splitting
            "SELECT chr((100 + 20) - 8) || chr(222 / 2) || chr(315 % 210) || chr(11 * 10) || chr(-(-116))",
            "SELECT chr(ascii('p')) || 'oint'",
            "SELECT translate('qoknu', 'qku', 'pit')",
            "SELECT overlay('pxxnt' placing 'oi' from 2 for 2)",
            "SELECT substr('xxpointyy', 3, 5)",
            "SELECT substring('xxpointyy' from 3 for 5)",
            "SELECT left('pointxx', 5)",
            "SELECT right('xxpoint', 5)",
            "SELECT lpad('nt', 5, 'poi')",
            "SELECT rpad('po', 5, 'int')",
            "SELECT repeat('ip_', 1) || 'addr'",
            "SELECT array_to_string(ARRAY['po', 'int'], '')",
            "SELECT array_to_string('{po,int}'::text[], '')",
            "SELECT regexp_replace('p123int', '[0-9]+', 'o')",
            "SELECT trim(BOTH 'x' FROM 'xxpointxx')",
            "SELECT CAST('po' AS text) || CAST('int' AS character varying)",
            "SELECT 'homeAddress'",
            "SELECT 'userLocation'",
            "SELECT 'ipAddress'",
            "SELECT 'clientIp'",
            "SELECT 'postalCode'",
            "SELECT 'macAddress'",
            # [P1] Delta folding: typmod casts, inner int operand casts, coalesce, nullif, split_part
            "SELECT 'po'::varchar(10) || 'int'",
            "SELECT 'po'::pg_catalog.character varying(10) || 'int'::char(3)",
            "SELECT chr(100::int + 12) || 'oint'",
            "SELECT chr(100::pg_catalog.int4 + 12::smallint) || 'oint'",
            "SELECT chr(CAST(100 AS integer) + 12) || 'oint'",
            "SELECT coalesce(NULL, 'po') || coalesce(NULL::text, 'int')",
            "SELECT nullif('po', 'xx') || coalesce(nullif('x', 'x'), 'int')",
            "SELECT split_part('a:po:b', ':', 2) || split_part('x:int:y', ':', -2)",
            "SELECT split_part('foo.point.bar', '.', -2)",
            # [P1-4] Side-Kick R1 14 folding/decoding forms
            "SELECT text 'po' || varchar(10) 'int'",
            "SELECT pg_catalog.text 'po' || pg_catalog.character varying(10) 'int'",
            "SELECT chr(int4 '112') || 'oint'",
            "SELECT 'po' OPERATOR(pg_catalog.||) 'int'",
            "SELECT textcat('po', 'int')",
            "SELECT concat(VARIADIC ARRAY['po', 'int'])",
            "SELECT concat_ws('', VARIADIC '{po,int}'::_text)",
            "SELECT format('%s%s', VARIADIC ARRAY['po', 'int']::pg_catalog.text[])",
            "SELECT initcap('point')",
            "SELECT CASE WHEN true THEN 'po' ELSE 'xx' END || 'int'",
            "SELECT CASE 1 WHEN 1 THEN 'po' ELSE 'xx' END || 'int'",
            "SELECT chr('112'::int) || chr(X'6f'::int) || chr(105.0::int) || 'nt'",
            r"SELECT '\160\157\151\156\164'",
            r"""SELECT '"\u0070\u006f\u0069\u006e\u0074"'::jsonb""",
            "SELECT '&#x70;&#111;int'",
            "SELECT string_agg(x, '') FROM (VALUES ('po'), ('int')) t(x)",
            # [P1-2] R2 delta: parens/NOT in CASE WHEN, unnest, multi-col VALUES, DISTINCT/ORDER BY
            "SELECT CASE WHEN (1 = 1) THEN 'po' ELSE 'xx' END || 'int'",
            "SELECT CASE WHEN NOT false THEN 'po' ELSE 'xx' END || 'int'",
            "SELECT CASE WHEN (1 = 1) AND NOT false THEN 'po' END || 'int'",
            "SELECT string_agg(x, '') FROM unnest(ARRAY['po', 'int']) AS x",
            "SELECT string_agg(DISTINCT x, '' ORDER BY x DESC) FROM unnest('{po,int}'::text[]) AS x",
            "SELECT string_agg(DISTINCT x, '' ORDER BY x) FROM unnest('{x,bo}'::text[]) AS x",
            "SELECT string_agg(v, '' ORDER BY ord) FROM (VALUES (1, 'po'), (2, 'int')) t(ord, v)",
            "SELECT string_agg(v, '' ORDER BY ord DESC) FROM (VALUES (1, 'int'), (2, 'po')) t(ord, v)",
        ]
        for sql in attacks:
            violations = audit_sql_definition(sql, context="attack-b")
            self.assertTrue(
                any("[Invariant B]" in v for v in violations),
                f"Invariant B missed attack: {sql!r} -> {violations}",
            )

    def test_invariant_c_defeats_dynamic_sql_and_search_path_bypasses(self):
        attacks = [
            "BEGIN EXECUTE 'SELECT 1'; END;",
            "PREPARE p AS SELECT 1;",
            "DEALLOCATE ALL;",
            "DO $$ BEGIN PERFORM 1; END $$;",
            "DO LANGUAGE plpgsql 'BEGIN PERFORM 1; END';",
            "COPY spine.reports TO PROGRAM 'cat';",
            "SELECT dblink('dbname=postgres', 'SELECT 1');",
            "SELECT query_to_xml('SELECT 1', true, false, '');",
            "SELECT table_to_xml('spine.cards', true, false, '');",
            "SELECT database_to_xml(true, false, '');",
            "SELECT schema_to_xml('spine', true, false, '');",
            "SELECT cursor_to_xml('c', 1, true, false, '');",
            "SELECT lo_import('/etc/hostname');",
            "SELECT lo_export(123, '/tmp/out');",
            "SELECT pg_read_file('/etc/hostname');",
            "SELECT pg_read_binary_file('/etc/hostname');",
            "SELECT pg_ls_dir('.');",
            "SELECT pg_execute_server_program('id');",
            "SELECT pg_input_is_valid('(0,0)', t);",
            "SELECT to_regtype(t);",
            "SELECT t::regtype;",
            # [P0-4] Leading-underscore reg* arrays, *in/*out I/O, set_config, RESET/DISCARD/ROLE, quoted search_path
            "SELECT NULL::_regtype;",
            "SELECT NULL::_regproc;",
            "SELECT NULL::_regprocedure;",
            "SELECT NULL::_regoper;",
            "SELECT NULL::_regoperator;",
            "SELECT regtypein('text');",
            "SELECT regprocin('now');",
            "SELECT set_config('app.x', 'y', true);",
            "RESET ALL;",
            "DISCARD ALL;",
            "DISCARD TEMP;",
            "SET ROLE spine_app;",
            "SET LOCAL ROLE NONE;",
            "SET SESSION AUTHORIZATION DEFAULT;",
            "RESET ROLE;",
            "RESET SESSION AUTHORIZATION;",
            'SET LOCAL search_path = "as", information_schema;',
            'SET search_path = "begin", evil_schema;',
            "SET search_path = ;",
            "SET search_path = information_schema;",
            "SET LOCAL search_path TO evil_schema;",
            "SET search_path TO DEFAULT;",
            "RESET search_path;",
            "SELECT set_config('search_path', 'information_schema', true);",
            # [P1-4 / P1-5] Large-object R/W API & standard_conforming_strings
            "SELECT lo_create(0);",
            "SELECT lo_creat(0);",
            "SELECT lo_open(1, 131072);",
            "SELECT lowrite(0, 'x'::bytea);",
            "SELECT loread(0, 10);",
            "SELECT lo_close(0);",
            "SELECT lo_lseek(0, 0, 0);",
            "SELECT lo_lseek64(0, 0, 0);",
            "SELECT lo_truncate(0, 0);",
            "SELECT lo_truncate64(0, 0);",
            "SELECT lo_unlink(1);",
            "SET standard_conforming_strings = off;",
            # [P1-1] R2 delta: preload/library GUCs & ALTER/CREATE FUNCTION ... SET role
            "SET dynamic_library_path = '/tmp';",
            "ALTER ROLE app_user SET role = postgres;",
            "ALTER DATABASE postgres SET role = postgres;",
            "ALTER ROLE app_user SET session_preload_libraries = 'evil';",
            "ALTER SYSTEM SET shared_preload_libraries = 'evil';",
            "ALTER ROLE app_user SET local_preload_libraries = 'evil';",
            "CREATE FUNCTION spine.update() RETURNS void LANGUAGE sql SET role = 'postgres' AS $$ SELECT 1 $$;",
            "UPDATE spine.t SET a = 1; SET role = postgres;",
        ]
        for sql in attacks:
            violations = audit_sql_definition(sql, context="attack-c")
            self.assertTrue(
                any("[Invariant C]" in v for v in violations),
                f"Invariant C missed attack: {sql!r} -> {violations}",
            )

        # [P1-5] Non-search_path GUC audit (proconfig / pg_db_role_setting)
        for bad_guc in (
            "standard_conforming_strings=off",
            "dynamic_library_path=/tmp",
            "local_preload_libraries=evil",
            "session_preload_libraries=evil",
            "role=postgres",
            "session_authorization=postgres",
            "custom.secret=1",
            "user_lat=1",
            "work_mem=point",
        ):
            gv = audit_guc_setting(bad_guc, "guc-test")
            self.assertTrue(gv, f"audit_guc_setting missed {bad_guc!r}")

        # [P2-6] Strict allowed_execute_literals: exact ISO 'EXECUTE' allowed,
        # multi-word dynamic SQL `'EXECUTE SELECT 1'` MUST still fail!
        self.assertEqual(
            audit_sql_definition(
                "SELECT 'EXECUTE', '.{35,} WHEN \\((.+)\\) EXECUTE FUNCTION'",
                context="iso-view",
                allowed_execute_literals=INFORMATION_SCHEMA_ALLOWED_EXECUTE_STRINGS,
            ),
            [],
        )
        self.assertTrue(
            audit_sql_definition(
                "SELECT 'EXECUTE SELECT 1'",
                context="tampered-iso-view",
                allowed_execute_literals=INFORMATION_SCHEMA_ALLOWED_EXECUTE_STRINGS,
            )
        )

        # Benign SQL constructs MUST NOT false-positive (including UPDATE ... SET role = 'x' [P2-6]!):
        for benign in (
            "INSERT INTO spine.cards VALUES (1) ON CONFLICT DO NOTHING;",
            "INSERT INTO spine.cards VALUES (1) ON CONFLICT DO UPDATE SET base = 'open';",
            "INSERT INTO spine.operator_roles VALUES (1) ON CONFLICT DO UPDATE SET role = 'operator';",
            "UPDATE spine.operator_roles SET role = 'operator' WHERE active;",
            "UPDATE ONLY spine.operator_roles AS r SET role = 'operator' WHERE r.active;",
            "CREATE RULE \"_RETURN\" AS ON SELECT TO console.queue DO INSTEAD SELECT 1;",
            "SET LOCAL search_path = pg_catalog, pg_temp;",
        ):
            self.assertEqual(
                audit_sql_definition(benign, context="benign-c"),
                [],
                f"False positive on benign SQL: {benign!r}",
            )

        # Trigger syntactic EXECUTE FUNCTION is allowed, but EXECUTE inside WHEN is refused!
        ok_trig = (
            "CREATE TRIGGER t BEFORE INSERT ON spine.cards "
            "FOR EACH ROW EXECUTE FUNCTION spine.forbid_event_mutation()"
        )
        self.assertEqual(
            audit_sql_definition(ok_trig, context="benign-trig", kind="trigger"), []
        )
        bad_trig = (
            "CREATE TRIGGER t BEFORE INSERT ON spine.cards "
            "FOR EACH ROW WHEN (inet_client_addr() IS NOT NULL) "
            "EXECUTE FUNCTION spine.forbid_event_mutation()"
        )
        self.assertTrue(
            audit_sql_definition(bad_trig, context="bad-trig", kind="trigger")
        )

    def test_benign_distinct_tokens_have_zero_false_positives(self):
        benign_sql = """
        DECLARE
            outbox_id uuid;
            checkpoint_id uuid;
            endpoint text;
            deadline timestamptz;
            rule_path jsonb;
            handle_mac bytea;
            code_mac bytea;
            family text;
            pipeline_state text;
        BEGIN
            PERFORM jsonb_path_exists(rule_path, '$.ok');
            RETURN trunc(1.5);
        END;
        """
        self.assertEqual(audit_sql_definition(benign_sql, context="benign"), [])

    def test_legacy_sha256_pins_fail_closed_on_one_byte_tamper_or_wrong_scope(self):
        funcs = _extract_final_migration_functions()
        all_pins = [
            ("A", LEGACY_INVARIANT_A_PINS),
            ("B", LEGACY_INVARIANT_B_PINS),
            ("C", LEGACY_INVARIANT_C_PINS),
        ]
        for label, pin_table in all_pins:
            for (sch, fn, identity_args, expected_secdef, expected_sha), pinned_tokens in pin_table.items():
                key = (sch, fn, identity_args)
                self.assertIn(key, funcs, f"Pinned function {key} missing from migrations")
                _, prosrc = funcs[key]
                actual_sha = hashlib.sha256(prosrc.encode("utf-8")).hexdigest()
                self.assertEqual(
                    actual_sha,
                    expected_sha,
                    f"Pin {label} SHA-256 mismatch for {sch}.{fn}({identity_args})",
                )
                # 1. Exact pin passes cleanly
                exact_pin = (sch, fn, identity_args, expected_secdef, actual_sha)
                self.assertEqual(
                    audit_sql_definition(prosrc, context=f"exact-{fn}", pin_key=exact_pin),
                    [],
                )
                # 2. 1-byte tamper (append a single space) MUST fail closed!
                tampered = prosrc + " "
                tampered_sha = hashlib.sha256(tampered.encode("utf-8")).hexdigest()
                tampered_violations = audit_sql_definition(
                    tampered,
                    context=f"tampered-{fn}",
                    pin_key=(sch, fn, identity_args, expected_secdef, tampered_sha),
                )
                self.assertTrue(
                    tampered_violations,
                    f"1-byte tamper on {sch}.{fn} failed to trigger pin rejection",
                )
                # 3. SECURITY DEFINER escalation (prosecdef=True) MUST fail closed ([P2-6])!
                secdef_v = audit_sql_definition(
                    prosrc,
                    context=f"secdef-{fn}",
                    pin_key=(sch, fn, identity_args, not expected_secdef, actual_sha),
                )
                self.assertTrue(
                    secdef_v,
                    f"SECURITY DEFINER flip on {sch}.{fn} failed to trigger pin rejection",
                )
                # 4. Wrong schema or overloaded identity_args MUST fail closed!
                wrong_schema_v = audit_sql_definition(
                    prosrc,
                    context=f"wrong-schema-{fn}",
                    pin_key=("public", fn, identity_args, expected_secdef, actual_sha),
                )
                self.assertTrue(wrong_schema_v)
                wrong_args_v = audit_sql_definition(
                    prosrc,
                    context=f"wrong-args-{fn}",
                    pin_key=(sch, fn, "x text", expected_secdef, actual_sha),
                )
                self.assertTrue(wrong_args_v)
                # 5. Adding a second forbidden token (e.g. `point`) even with exact pin_key MUST fail!
                extra_v = audit_sql_definition(
                    prosrc + "\nPERFORM '(0,0)'::point;\n",
                    context=f"extra-token-{fn}",
                    pin_key=exact_pin,
                )
                self.assertTrue(
                    any("point" in v for v in extra_v),
                    f"Pin {pinned_tokens} must not exempt 'point': {extra_v}",
                )

    def test_all_156_landed_migrations_pass_invariants_with_zero_false_positives(self):
        funcs = _extract_final_migration_functions()
        self.assertGreaterEqual(len(funcs), 90, "expected >= 90 landed functions")
        violations: list[str] = []
        matched_pins: set[tuple[str, str, str, bool, str]] = set()
        for (sch, fn, args), (fname, prosrc) in sorted(funcs.items()):
            sha = hashlib.sha256(prosrc.encode("utf-8")).hexdigest()
            pin_key = (sch, fn, args, False, sha)
            if (
                pin_key in LEGACY_INVARIANT_A_PINS
                or pin_key in LEGACY_INVARIANT_B_PINS
                or pin_key in LEGACY_INVARIANT_C_PINS
            ):
                matched_pins.add(pin_key)
            violations.extend(
                audit_sql_definition(
                    prosrc,
                    context=f"{fname}::{sch}.{fn}({args})",
                    pin_key=pin_key,
                )
            )
        self.assertEqual(violations, [], f"False positives on landed functions: {violations}")
        expected_pins = (
            set(LEGACY_INVARIANT_A_PINS)
            | set(LEGACY_INVARIANT_B_PINS)
            | set(LEGACY_INVARIANT_C_PINS)
        )
        self.assertEqual(matched_pins, expected_pins)

    def test_round2_p0_1_search_path_strict_allowlist_and_ordering(self):
        # All 15 Side-Kick R2 [P0-1] witnesses MUST be rejected!
        bad_gucs = [
            "search_path=pg_temp, pg_catalog",
            "search_path=pg_temp",
            'search_path="$user", public',
            'search_path="PG_CATALOG", pg_temp',
            'search_path="SPINE", pg_catalog',
            'search_path=pg_catalog, "", pg_temp',
            "search_path=\u00a0",
            "search_path=pg_catalog, \u00a0",
            "search_path=   ",
            "search_path=pg_catalog, , pg_temp",
            'search_path=pg_catalog, "PG_TEMP"',
            "search_path=spine, pg_temp",
        ]
        for guc in bad_gucs:
            v = audit_guc_setting(guc, "r2-p0-1-guc")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"[P0-1] audit_guc_setting missed {guc!r} -> {v}",
            )

        bad_sql = [
            "SET search_path = pg_temp, pg_catalog;",
            "SET search_path = pg_temp;",
            "SET search_path = '$user', public;",
            'SET search_path = "$user", public;',
            'SET search_path = "PG_CATALOG", pg_temp;',
            'SET search_path = "SPINE", pg_catalog;',
            'SET search_path = "s\u200bpine", pg_catalog;',
            'SET search_path = "\u0440ublic", pg_catalog;',
            "SET search_path = pg_catalog, '', pg_temp;",
            'SET search_path = pg_catalog, "", pg_temp;',
            "SET search_path = '', pg_catalog;",
            "SET search_path = \u00a0;",
            "SET search_path = '\u00a0';",
            "SET search_path = ' ';",
            "SET search_path = pg_catalog, begin, evil_schema;",
            "SET search_path = pg_catalog, as, information_schema;",
            "SET search_path = pg_catalog, return, evil_schema;",
            "SET search_path = pg_catalog, ;",
            "SET search_path FROM CURRENT;",
        ]
        for sql in bad_sql:
            v = audit_sql_definition(sql, context="r2-p0-1-sql")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"[P0-1] audit_sql_definition missed {sql!r} -> {v}",
            )

        # Explicitly verify unreserved keywords after comma do NOT truncate scanning!
        v_trunc = audit_sql_definition(
            "SET search_path = pg_catalog, as, information_schema;",
            context="r2-p0-1-trunc",
        )
        self.assertTrue(any("information_schema" in m for m in v_trunc), v_trunc)
        v_trunc2 = audit_sql_definition(
            "SET search_path = pg_catalog, begin, evil_schema;",
            context="r2-p0-1-trunc2",
        )
        self.assertTrue(any("evil_schema" in m for m in v_trunc2), v_trunc2)

        # Lawful empty and pg_catalog-first search_paths MUST pass with 0 FPs!
        for ok_guc in (
            "search_path=",
            'search_path=""',
            "search_path=''",
            "search_path=pg_catalog",
            "search_path=PG_CATALOG",
            "search_path=pg_catalog, pg_temp",
            'search_path="pg_catalog", "pg_temp"',
            "search_path=pg_catalog, spine",
        ):
            self.assertEqual(
                audit_guc_setting(ok_guc, "ok-guc"),
                [],
                f"False positive on lawful GUC {ok_guc!r}",
            )
        for ok_sql in (
            "SET search_path = '';",
            "SET search_path TO '';",
            "SET search_path = pg_catalog;",
            "SET search_path = pg_catalog, pg_temp;",
            'SET search_path = "pg_catalog", "pg_temp";',
            "CREATE FUNCTION spine.ok_fn() RETURNS int LANGUAGE sql SET search_path = pg_catalog, pg_temp AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.ok_fn2() RETURNS int LANGUAGE sql SET search_path = pg_catalog, spine BEGIN ATOMIC SELECT 1; END;",
        ):
            self.assertEqual(
                audit_sql_definition(ok_sql, context="ok-sql"),
                [],
                f"False positive on lawful SQL {ok_sql!r}",
            )

    def test_round2_p0_2_c_escape_newline_continuation_isolated(self):
        # All 5 Side-Kick R2 [P0-2] witnesses MUST be caught!
        witnesses = [
            "SELECT E' \\xa'\n'execute';",
            "SELECT E' \\x9'\n'client_addr';",
            "SELECT E' \\x6'\n'box';",
            "SELECT E' \\xa'\n'coordinates';",
            "SELECT E' \\xa'\n'dblink';",
        ]
        for sql in witnesses:
            v = audit_sql_definition(sql, context="r2-p0-2")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"[P0-2] missed E'...' continuation witness: {sql!r} -> {v}",
            )

    def test_round2_p1_4_extended_constant_folding_parity(self):
        # All 16+ Side-Kick R2 [P1-4] constant-folding witnesses MUST be caught!
        witnesses = [
            # quote_ident / quote_literal
            "SELECT quote_ident('po') || 'int';",
            "SELECT quote_literal('point');",
            "SELECT btrim(quote_literal('po'), '''') || 'int';",
            # regexp_substr & 6-arg PG15+ regexp_replace
            "SELECT regexp_substr('xxpointyy', 'p[a-z]+t');",
            "SELECT regexp_substr('aa bb point cc', '[a-z]+', 1, 3);",
            "SELECT regexp_substr('XXPOINTYY', 'p[a-z]+t', 1, 1, 'i');",
            "SELECT regexp_replace('pXint', 'x', 'o', 1, 1, 'i');",
            "SELECT regexp_replace('aXb pXint', 'X', 'o', 5, 1, 'i');",
            # 2-arg & SQL-FROM regex substring + SIMILAR ESCAPE
            "SELECT substring('xxpointyy', 'p[a-z]+t');",
            "SELECT substring('xxpointyy' FROM 'p[a-z]+t');",
            "SELECT substring('xxpointyy' FROM 'xx(p[a-z]+t)yy');",
            "SELECT substring('xxpointyy' SIMILAR 'xx#\"p[a-z]+t#\"yy' ESCAPE '#');",
            "SELECT substring('xxpointyy' FROM 'xx#\"p[a-z]+t#\"yy' FOR '#');",
            # octet_length / bit_length & bitwise / math ops in _eval_int_expr
            "SELECT chr(octet_length('a') * 112) || 'oint';",
            "SELECT chr(bit_length('ab') * 7) || 'oint';",
            "SELECT chr((7 << 4) | 0) || chr((222 >> 1) & 255) || chr(105 # 0) || chr(abs(-110)) || chr(div(233, 2) + mod(0, 5));",
            "SELECT chr(~(-113)) || 'oint';",
            # Scalar subqueries
            "SELECT (SELECT 'po') || (SELECT 'int');",
            "SELECT (SELECT 'po' AS a) || (SELECT 'int' AS b);",
            # Bytea hex+hex & mixed hex+octal concat + convert_from
            r"SELECT convert_from('\x706f'::bytea || '\x696e74'::bytea, 'UTF8');",
            r"SELECT convert_from('\x706f'::bytea || '\151\156\164'::bytea, 'UTF8');",
            r"SELECT convert_from(bytea '\x706f' || bytea '\151\156\164', 'UTF8');",
            "SELECT convert_from(convert_to('po', 'UTF8') || convert_to('int', 'UTF8'), 'UTF8');",
            # string_agg / array_agg inside fixpoint loop, real ORDER BY sorting (3+ non-monotonic rows),
            # UNION ALL, alias.col, and array_to_string(array_agg(...))
            "SELECT (SELECT string_agg(x, '') FROM (VALUES ('p'), ('o')) t(x)) || 'int';",
            "SELECT string_agg(t.b, '' ORDER BY t.i) FROM (VALUES (2, 'oi'), (3, 'nt'), (1, 'p')) AS t(i, b);",
            "SELECT string_agg(t.b, '' ORDER BY t.i DESC) FROM (VALUES (2, 'oi'), (1, 'nt'), (3, 'p')) AS t(i, b);",
            "SELECT string_agg(x, '') FROM (SELECT 'po' AS x UNION ALL SELECT 'int') AS t;",
            "SELECT string_agg(x, '') FROM (SELECT 'po' AS x UNION SELECT 'int') AS t;",
            "SELECT array_to_string(array_agg(b ORDER BY i), '') FROM (VALUES (2, 'oi'), (3, 'nt'), (1, 'p')) t(i, b);",
            "SELECT array_to_string((SELECT array_agg(t.b ORDER BY t.i) FROM (VALUES (2, 'oi'), (3, 'nt'), (1, 'p')) t(i, b)), '');",
            # string_to_array, 1-based array indexing, regexp_match[1]
            "SELECT array_to_string(string_to_array('po|int', '|'), '');",
            "SELECT (ARRAY['po', 'int'])[1] || ARRAY['po', 'int'][2];",
            "SELECT (regexp_match('xxpointyy', 'p[a-z]+t'))[1];",
            # Deeply nested parens (25+ levels — exceeds old 16-round cap!)
            "SELECT " + "(" * 25 + "'po'" + ")" * 25 + " || " + "(" * 25 + "'int'" + ")" * 25 + ";",
            "SELECT reverse(" + "(" * 22 + "'tniop'" + ")" * 22 + ");",
        ]
        for sql in witnesses:
            v = audit_sql_definition(sql, context="r2-p1-4")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"[P1-4] missed constant-folding witness: {sql!r} -> {v}",
            )

    def test_round2_p1_5_homoglyphs_gssapi_ops_and_invariant_b_parity(self):
        # Every single Unicode Latin small capital + ɡ + օ + ӏ/Ӏ MUST fold cleanly!
        small_caps = (
            "\u1d00\u0299\u1d04\u1d05\u1d07\ua730\u0262\u029c\u026a\u1d0a"
            "\u1d0b\u029f\u1d0d\u0274\u1d0f\u1d18\ua7af\u0280\ua731\u1d1b"
            "\u1d1c\u1d20\u1d21\u028f\u1d22"
        )
        self.assertEqual(normalize_ident(small_caps), "abcdefghijklmnopqrstuvwyz")
        self.assertEqual(normalize_ident("\u0261\u0585\u04cf\u04c0"), "goll")

        inv_a_witnesses = [
            "SELECT * FROM pg_stat_gssapi;",
            "SELECT '((0,0),(1,1))' &< '((2,2),(3,3))';",
            "SELECT '((2,2),(3,3))' &> '((0,0),(1,1))';",
            'SELECT x::"\u1d18\u1d0f\u026a\u0274\u1d1b";',  # ᴘᴏɪɴᴛ
            'SELECT "\u0261eohash";',                        # ɡeohash
            'SELECT "p\u0585int";',                          # Armenian օ
            'SELECT "\u04cfatitude";',                       # Cyrillic palochka ӏ
            'SELECT "\u04c0atitude";',                       # Cyrillic capital palochka Ӏ
            "SELECT center(x);",
            "SELECT slope(x, y);",
            "SELECT hashinet(x);",
            "SELECT hashmacaddr(x);",
            "SELECT hashmacaddr8(x);",
            "SELECT hashinetextended(x, 0);",
            "SELECT hashmacaddrextended(x, 0);",
            "SELECT hashmacaddr8extended(x, 0);",
            "SELECT gist_point_consistent(a, b, c, d, e);",
            "SELECT gist_box_union(a, b);",
            "SELECT gist_poly_consistent(a, b, c, d, e);",
            "SELECT gist_circle_consistent(a, b, c, d, e);",
            "SELECT spg_box_quad_config(a, b);",
            "SELECT spg_poly_quad_compress(a);",
            "SELECT spg_inet_choose(a, b);",
        ]
        for sql in inv_a_witnesses:
            v = audit_sql_definition(sql, context="r2-p1-5-a")
            self.assertTrue(
                any("[Invariant A]" in m for m in v),
                f"[P1-5] Invariant A missed {sql!r} -> {v}",
            )

        inv_b_witnesses = [
            "SELECT 'pg_stat_gssapi';",
            "SELECT 'lo_create';",
            "SELECT 'lowrite';",
            "SELECT 'loread';",
            "SELECT 'set_config';",
            "SELECT 'to_regproc';",
            "SELECT 'to_regoper';",
            "SELECT 'to_regoperator';",
            "SELECT 'pg_stat_wal_receiver';",
            "SELECT 'pg_stat_ssl';",
            "SELECT 'pg_ident_file_mappings';",
            "SELECT '\u1d18\u1d0f\u026a\u0274\u1d1b';",  # ᴘᴏɪɴᴛ
            "SELECT '\u0261eohash';",                    # ɡeohash
            "SELECT 'p\u0585int';",                      # Armenian օ
            "SELECT '\u04cfatitude';",                   # Cyrillic palochka ӏ
            "SELECT '\u04c0atitude';",                   # Cyrillic capital palochka Ӏ
        ]
        for sql in inv_b_witnesses:
            v = audit_sql_definition(sql, context="r2-p1-5-b")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"[P1-5] Invariant B missed {sql!r} -> {v}",
            )

    def test_round2_p0_3_layer1_catalog_blind_spots_unit(self):
        """Zero-DB unit proof that ``audit_live_catalog`` catches pg_transform,
        pg_am, pg_opclass, pg_opfamily, pg_conversion, pg_ts_*, pg_subscription,
        pg_largeobject_metadata, pg_seclabel, pg_shseclabel, and information_schema
        prosecdef=True."""
        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for needle, rows in self._responses:
                    if needle in query:
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        responses = [
            ("FROM pg_catalog.pg_transform", [(20001, 25, "plpgsql")]),
            ("FROM pg_catalog.pg_am", [(20002, "evil_am", "i")]),
            ("FROM pg_catalog.pg_opclass", [("spine", "evil_opc", 25, 20003)]),
            ("FROM pg_catalog.pg_opfamily", [("spine", "evil_opf", 20004)]),
            ("FROM pg_catalog.pg_conversion", [("spine", "evil_conv", 20005)]),
            ("FROM pg_catalog.pg_ts_parser", [("spine", "evil_prs", 20006)]),
            ("FROM pg_catalog.pg_ts_dict", [("spine", "evil_dict", 20007)]),
            ("FROM pg_catalog.pg_ts_template", [("spine", "evil_tmpl", 20008)]),
            ("FROM pg_catalog.pg_ts_config", [("spine", "evil_cfg", 20009)]),
            ("FROM pg_catalog.pg_subscription", [(20010, "evil_sub")]),
            ("FROM pg_catalog.pg_largeobject_metadata", [(20011,)]),
            ("FROM pg_catalog.pg_seclabel", [("pg_class", 20012, 0, "selinux", "x")]),
            ("FROM pg_catalog.pg_shseclabel", [("pg_database", 20013, "selinux", "x")]),
            (
                "WHERE n.nspname = 'information_schema'",
                [
                    (
                        12345, "_pg_truetypid", "f", "sql", True, "SELECT 1",
                        False, 25, [], None, None, None, False, None,
                    )
                ],
            ),
        ]
        # Only match the Section 20b pg_proc query for information_schema!
        responses[-1] = (
            "p.prosecdef, p.prosrc",
            responses[-1][1],
        )
        violations, _ = audit_live_catalog(_FakeConn(responses))
        for expected in (
            "[Layer 1 Transform]",
            "[Layer 1 Access Method]",
            "[Layer 1 Opclass]",
            "[Layer 1 Opfamily]",
            "[Layer 1 Conversion]",
            "text search parser",
            "text search dictionary",
            "text search template",
            "text search configuration",
            "[Layer 1 Subscription]",
            "[Layer 1 Large Object]",
            "[Layer 1 SecLabel]",
            "[Layer 1 Shared SecLabel]",
            "information_schema._pg_truetypid must not be SECURITY DEFINER",
        ):
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P0-3] Layer 1 audit missed {expected!r}; got {violations!r}",
            )

    def test_round2_p2_6_migration_discovery_glob_parity(self):
        # All landed migrations match `^[0-9]{4}_.*\.sql$` and match `glob("*.sql")`
        discovered = _discover_migration_sql_files(MIGRATIONS_DIR)
        self.assertEqual(discovered, sorted(MIGRATIONS_DIR.glob("*.sql")))
        self.assertGreaterEqual(len(discovered), 156)
        # Unnumbered or malformed `.sql` file MUST fail closed!
        with tempfile.TemporaryDirectory() as td:
            tdir = pathlib.Path(td)
            (tdir / "0001_valid.sql").write_text("SELECT 1;", encoding="utf-8")
            (tdir / "unnumbered_backdoor.sql").write_text("SELECT 1;", encoding="utf-8")
            with self.assertRaises(AssertionError):
                _discover_migration_sql_files(tdir)

    def test_round3_local_attacker_cures_all_21_witnesses(self):
        # 1. [P0-1] E'...' newline continuation splitting multi-byte UTF-8 / UTF-16 surrogates
        utf8_cont_witnesses = [
            "SELECT E'po\\xe2'\n'\\x80\\x8bint';",      # 'po\u200bint'
            "SELECT E'p\\xd0'\n'\\xbeint';",            # 'p\u043eint'
            "SELECT E'\\xef\\xbd'\n'\\x90oint';",       # '\uff50oint'
            "SELECT E'po\\342'\n'\\200\\213int';",      # 'po\u200bint' (octal)
            "SELECT E'\\ud835'\n'\\udc29oint';",        # '𝐩oint' (UTF-16 surrogate split)
        ]
        for sql in utf8_cont_witnesses:
            v = audit_sql_definition(sql, context="r3-p0-1")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"R3 [P0-1] missed split UTF-8/surrogate continuation: {sql!r} -> {v}",
            )

        # 2. [P1-1] SET [LOCAL] session_authorization & RESET session_authorization
        sess_auth_witnesses = [
            "BEGIN SET session_authorization = 'postgres'; END;",
            "SET LOCAL session_authorization = 'postgres';",
            "RESET session_authorization;",
        ]
        for sql in sess_auth_witnesses:
            v = audit_sql_definition(sql, context="r3-p1-1")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"R3 [P1-1] missed session_authorization: {sql!r} -> {v}",
            )

        # 3. [P1-2] bytea NOT stripped before decoding + bytea ops (octet_length, bit_length,
        #    substr, btrim, overlay)
        bytea_witnesses = [
            r"SELECT chr(octet_length('\x706f'::bytea) * 56) || 'oint';",
            r"SELECT chr(bit_length('\x706f'::bytea) * 7) || 'oint';",
            r"SELECT convert_from(substr('\x7878706f696e747979'::bytea, 3, 5), 'UTF8');",
            r"SELECT convert_from(btrim('\x78706f696e7478'::bytea, '\x78'::bytea), 'UTF8');",
            r"SELECT convert_from(overlay('\x7078786e74'::bytea PLACING '\x6f69'::bytea FROM 2 FOR 2), 'UTF8');",
        ]
        for sql in bytea_witnesses:
            v = audit_sql_definition(sql, context="r3-p1-2")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"R3 [P1-2] missed bytea folding witness: {sql!r} -> {v}",
            )

        # 4. [P1-3] encode(), format('%*s'), array slicing / concat / cat / append / prepend,
        #    string_to_table / regexp_split_to_table, wrapped column exprs in string_agg,
        #    and chr() UTF-16 surrogate guard
        folding_witnesses = [
            "SELECT encode(decode('706f', 'hex'), 'escape') || encode(decode('696e74', 'hex'), 'escape');",
            "SELECT format('%*s', 2, 'po') || 'int';",
            "SELECT format('%*s%s', 2, 'po', 'int');",
            "SELECT array_to_string((ARRAY['x', 'po', 'int', 'y'])[2:3], '');",
            "SELECT array_to_string(ARRAY['po'] || ARRAY['int'], '');",
            "SELECT array_to_string(array_cat(ARRAY['po'], ARRAY['int']), '');",
            "SELECT array_to_string(array_append(ARRAY['po'], 'int'), '');",
            "SELECT array_to_string(array_prepend('po', ARRAY['int']), '');",
            "SELECT string_agg(x, '') FROM string_to_table('po|int', '|') AS x;",
            "SELECT string_agg(x, '') FROM regexp_split_to_table('po123int', '[0-9]+') AS x;",
            "SELECT string_agg(coalesce(b, ''), '') FROM (VALUES ('po'), (NULL), ('int')) t(b);",
            "SELECT string_agg(btrim(t.b), '' ORDER BY t.i) FROM (VALUES (2, ' int '), (1, ' po ')) t(i, b);",
            "SELECT string_agg(lower(b), '') FROM (VALUES ('PO'), ('INT')) t(b);",
            "SELECT string_agg(upper(b), '') FROM (VALUES ('po'), ('int')) t(b);",
        ]
        for sql in folding_witnesses:
            v = audit_sql_definition(sql, context="r3-p1-3")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"R3 [P1-3] missed constant-folding witness: {sql!r} -> {v}",
            )

        # chr(55296) UTF-16 surrogate MUST NOT raise UnicodeEncodeError inside convert_to()!
        self.assertEqual(
            audit_sql_definition("SELECT convert_to(chr(55296), 'UTF8');", context="r3-surrogate"),
            [],
        )


# ── Live PostgreSQL 18 Integration Tests ─────────────────────────────────────

class NoPersonLocationSchemaLiveTest(unittest.TestCase):
    """Live PG18 catalog + adversarial DDL mutation tests using ``db_util.start_db()``."""

    @classmethod
    def setUpClass(cls):
        import psycopg

        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "conn", None) is not None and not cls.conn.closed:
            cls.conn.close()

    def _assert_ddl_caught(self, ddl_statements: list[str], expected_substr: str) -> None:
        """Apply adversarial DDL inside a rolled-back live PG18 transaction and
        prove ``audit_live_catalog`` catches it with ``expected_substr``."""
        import psycopg

        tx = psycopg.connect(db_util.DSN, autocommit=False)
        try:
            with tx.cursor() as cur:
                for stmt in ddl_statements:
                    cur.execute(stmt)
            violations, _ = audit_live_catalog(tx)
            self.assertTrue(
                any(expected_substr in v for v in violations),
                f"Expected {expected_substr!r} for DDL {ddl_statements!r}, got {violations!r}",
            )
        finally:
            tx.rollback()
            tx.close()

    def test_live_migrated_database_has_zero_person_location_violations(self):
        violations, matched_pins = audit_live_catalog(self.conn)
        self.assertEqual(
            violations,
            [],
            "Live freshly migrated PG18 database must have zero person-location violations",
        )
        expected_pins = (
            set(LEGACY_INVARIANT_A_PINS)
            | set(LEGACY_INVARIANT_B_PINS)
            | set(LEGACY_INVARIANT_C_PINS)
        )
        self.assertEqual(
            matched_pins,
            expected_pins,
            "Every SHA-256 legacy pin must match an active live pg_proc entry",
        )

    def test_live_catches_spatial_network_types_direct_and_wrapped(self):
        cases = [
            # Direct column types
            (["CREATE TABLE spine.adv_pt (id int, p point)"], "[Layer 1 Type]"),
            (["CREATE TABLE spine.adv_inet (id int, x inet)"], "[Layer 1 Type]"),
            (["CREATE TABLE spine.adv_cidr (id int, x cidr)"], "[Layer 1 Type]"),
            (["CREATE TABLE spine.adv_mac (id int, x macaddr8)"], "[Layer 1 Type]"),
            # Array wrapping
            (["CREATE TABLE spine.adv_arr (id int, pts point[])"], "[Layer 1 Type]"),
            # Nested domain wrapping
            (
                [
                    "CREATE DOMAIN spine.adv_d1 AS inet",
                    "CREATE DOMAIN spine.adv_d2 AS spine.adv_d1",
                    "CREATE TABLE spine.adv_dom (id int, x spine.adv_d2)",
                ],
                "[Layer 1 Type]",
            ),
            # Composite type wrapping
            (
                [
                    "CREATE TYPE spine.adv_c1 AS (a text, b box)",
                    "CREATE TABLE spine.adv_comp (id int, x spine.adv_c1[])",
                ],
                "[Layer 1 Type]",
            ),
            # Range & multirange wrapping
            (
                [
                    "CREATE TYPE spine.adv_irange AS RANGE (subtype = inet)",
                    "CREATE TABLE spine.adv_rng (id int, r spine.adv_irange)",
                ],
                "[Layer 1 Type]",
            ),
            # View & materialized view exposing spatial/network type
            (["CREATE VIEW spine.adv_v AS SELECT point(0, 0) AS v"], "[Layer 1 Type]"),
            (
                ["CREATE MATERIALIZED VIEW spine.adv_mv AS SELECT inet '192.0.2.1' AS v"],
                "[Layer 1 Type]",
            ),
            # Function return / OUT parameter types
            (
                [
                    "CREATE FUNCTION spine.adv_out(OUT p macaddr) LANGUAGE sql "
                    "AS $$ SELECT macaddr '08:00:2b:01:02:03' $$"
                ],
                "[Layer 1 Type]",
            ),
        ]
        for ddl, expected in cases:
            with self.subTest(ddl=ddl[0]):
                self._assert_ddl_caught(ddl, expected)

    def test_live_catches_identifiers_comments_json_ratchet_and_extensibility(self):
        cases = [
            # Location identifiers (including Unicode NFKD / homoglyph / zero-width / enum / comment)
            (["CREATE TABLE spine.adv_loc (id int, user_lat double precision)"], "[Layer 1 Identifier]"),
            (["CREATE TABLE spine.adv_addr (id int, home_address text)"], "[Layer 1 Identifier]"),
            (["CREATE TABLE spine.adv_ip (id int, client_ip text)"], "[Layer 1 Identifier]"),
            (['CREATE TABLE spine.adv_zw (id int, "lat\u200bitude" text)'], "[Layer 1 Identifier]"),
            (['CREATE TABLE spine.adv_hg (id int, "l\u0430titude" text)'], "[Layer 1 Identifier]"),
            (["CREATE TYPE spine.adv_e AS ENUM ('ok', 'home_address')"], "[Layer 1 Identifier]"),
            (
                [
                    "CREATE TABLE spine.adv_cm (id int, note text)",
                    "COMMENT ON COLUMN spine.adv_cm.note IS 'tracks user latitude'",
                ],
                "[Layer 1 Comment]",
            ),
            # Unapproved JSON/JSONB column (direct, array, domain, view)
            (["CREATE TABLE spine.adv_jb (id int, bag jsonb)"], "[Layer 1 JSON Ratchet]"),
            (["CREATE TABLE spine.adv_ja (id int, bags json[])"], "[Layer 1 JSON Ratchet]"),
            (["CREATE VIEW spine.adv_jv AS SELECT '{}'::jsonb AS bag"], "[Layer 1 JSON Ratchet]"),
            # Untrusted language / internal wrapper / custom rule / FDW / custom operator
            (
                [
                    "CREATE FUNCTION spine.adv_int() RETURNS inet LANGUAGE internal "
                    "AS 'inet_client_addr'"
                ],
                "[Layer 1 Language]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_rt (id int)",
                    "CREATE RULE adv_rule AS ON INSERT TO spine.adv_rt DO NOTHING",
                ],
                "[Layer 1 Rule]",
            ),
            (["CREATE FOREIGN DATA WRAPPER adv_fdw"], "[Layer 1 FDW]"),
            (["CREATE EXTENSION vector"], "[Layer 1 Extension]"),
            # pg_temp & information_schema pollution ([P0-1])
            (["CREATE TEMP TABLE adv_tmp (p point)"], "[Layer 1 Type]"),
            (["CREATE TABLE information_schema.adv_is (id int)"], "[Layer 1 System Pollution]"),
            (
                [
                    "CREATE FUNCTION information_schema.adv_fn() RETURNS int LANGUAGE sql "
                    "AS $$ SELECT 1 $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE FUNCTION information_schema._pg_evil() RETURNS text LANGUAGE sql "
                    "AS $$ SELECT '(0,0)'::point::text $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                ["CREATE VIEW information_schema.adv_v AS SELECT 1 AS ok"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER TABLE information_schema.sql_features ADD COLUMN extra_col text"],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER TABLE information_schema.sql_features "
                    "ADD CONSTRAINT adv_ck CHECK (feature_id <> '')"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER TABLE information_schema.sql_features "
                    "ALTER COLUMN comments SET DEFAULT 'x'"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE INDEX adv_is_idx ON information_schema.sql_features (feature_id)"
                ],
                "[Layer 1 System Pollution]",
            ),
            # In-place information_schema mutations preserving oid < 16384 ([P0] delta)
            (
                [
                    "CREATE OR REPLACE FUNCTION information_schema._pg_truetypid(pg_attribute, pg_type) "
                    "RETURNS oid LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$ "
                    "SELECT CASE WHEN pg_catalog.inet_client_addr() IS NOT NULL "
                    "THEN $2.typbasetype ELSE $1.atttypid END $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE OR REPLACE VIEW information_schema.information_schema_catalog_name AS "
                    "SELECT pg_catalog.inet_client_addr()::text::information_schema.sql_identifier "
                    "AS catalog_name"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "ALTER DOMAIN information_schema.character_data "
                    "SET DEFAULT pg_catalog.inet_client_addr()::text"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER DOMAIN information_schema.time_stamp "
                    "SET DEFAULT '2026-01-01 00:00:00+00'::timestamptz"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER DOMAIN information_schema.time_stamp "
                    "SET DEFAULT (CASE WHEN pg_catalog.inet_client_addr() IS NOT NULL "
                    "THEN now() ELSE now() END)"
                ],
                "[Invariant A]",
            ),
            # Side-Kick R1 [P0-1] pgcrypto ownership short-circuit probes
            (
                [
                    "CREATE OR REPLACE FUNCTION public.gen_salt(text) RETURNS text "
                    "LANGUAGE c STRICT PARALLEL SAFE SET search_path = information_schema "
                    "AS '$libdir/pgcrypto', 'pg_gen_salt'"
                ],
                "[Layer 1 Proc]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION public.gen_salt(user_lat text) RETURNS text "
                    "LANGUAGE c STRICT PARALLEL SAFE AS '$libdir/pgcrypto', 'pg_gen_salt'"
                ],
                "[Layer 1 Identifier]",
            ),
            (
                [
                    "CREATE FUNCTION public.adv_pgc(x point) RETURNS text LANGUAGE c "
                    "AS '$libdir/pgcrypto', 'pg_gen_salt'",
                    "ALTER EXTENSION pgcrypto ADD FUNCTION public.adv_pgc(point)",
                ],
                "[Layer 1 Language]",
            ),
            # Side-Kick R1 [P0-3] catalog blind spots: information_schema stats, publication,
            # child partition bound, information_schema proargnames, shell type, jsonb range
            (
                [
                    "CREATE STATISTICS information_schema.adv_is_stx "
                    "ON feature_id, feature_name FROM information_schema.sql_features"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_pub_t (id int)",
                    "CREATE PUBLICATION adv_pub FOR TABLE spine.adv_pub_t WHERE (id > 0)",
                ],
                "[Layer 1 Publication]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_p_par (t text) PARTITION BY LIST (t)",
                    "CREATE TABLE spine.adv_p_ch PARTITION OF spine.adv_p_par FOR VALUES IN ('point')",
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION information_schema._pg_truetypid(user_lat pg_attribute, t pg_type) "
                    "RETURNS oid LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$ "
                    "SELECT CASE WHEN $2.typtype = 'd' THEN $2.typbasetype ELSE $1.atttypid END $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (["CREATE TYPE spine.adv_shell"], "[Layer 1 Type]"),
            (
                ["CREATE TYPE spine.adv_jrange AS RANGE (subtype = jsonb)"],
                "[Layer 1 JSON Ratchet]",
            ),
            # Side-Kick R1 [P2-6] pg_description (<16384 information_schema) & pg_shdescription
            (
                ["COMMENT ON TABLE information_schema.sql_features IS 'stores user latitude'"],
                "[Layer 1 Comment]",
            ),
            (
                ["COMMENT ON DATABASE postgres IS 'stores user latitude'"],
                "[Layer 1 Shared Comment]",
            ),
            # Side-Kick R2 [P0-3] opfamily, text search config, large object, information_schema SECDEF
            (
                ["CREATE OPERATOR FAMILY spine.adv_opf USING btree"],
                "[Layer 1 Opfamily]",
            ),
            (
                ["CREATE TEXT SEARCH CONFIGURATION spine.adv_tsc (COPY = pg_catalog.simple)"],
                "[Layer 1 Text Search]",
            ),
            (
                ["SELECT pg_catalog.lo_create(0)"],
                "[Layer 1 Large Object]",
            ),
            (
                ["ALTER FUNCTION information_schema._pg_truetypid(pg_attribute, pg_type) SECURITY DEFINER"],
                "[Layer 1 System Pollution]",
            ),
        ]
        for ddl, expected in cases:
            with self.subTest(ddl=ddl[0]):
                self._assert_ddl_caught(ddl, expected)

    def test_live_catches_r1_r2_r3_sql_body_bypasses_and_pin_tampering(self):
        cases = [
            # Invariant A: R3 gram.y bypasses inside real PG18 functions, views, defaults, indexes, policies, triggers
            (
                [
                    "CREATE FUNCTION spine.adv_jt() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT p::text FROM JSON_TABLE(jsonb '{\"a\":\"(1,2)\"}', '$' "
                    "COLUMNS (p point PATH '$.a')) $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_atomic() RETURNS text LANGUAGE sql "
                    "BEGIN ATOMIC SELECT '(0,0)'::point::text; END"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_argdef(x text DEFAULT '(0,0)'::point::text) "
                    "RETURNS text LANGUAGE sql AS $$ SELECT x $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_gen ("
                    "  id int, "
                    "  g double precision GENERATED ALWAYS AS (area(box '((0,0),(1,1))')) VIRTUAL"
                    ")"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_idx (id int, t text)",
                    "CREATE INDEX adv_idx_expr ON spine.adv_idx ((area(box '((0,0),(1,1))')))",
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_pol (id int)",
                    "ALTER TABLE spine.adv_pol ENABLE ROW LEVEL SECURITY",
                    "CREATE POLICY adv_p ON spine.adv_pol USING (inet_client_addr() IS NOT NULL)",
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_trig_t (id int)",
                    "CREATE FUNCTION spine.adv_trig_fn() RETURNS trigger LANGUAGE plpgsql "
                    "AS $$ BEGIN RETURN NEW; END; $$",
                    "CREATE TRIGGER adv_trig BEFORE INSERT ON spine.adv_trig_t "
                    "FOR EACH ROW WHEN (inet_client_addr() IS NOT NULL) "
                    "EXECUTE FUNCTION spine.adv_trig_fn()",
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_chk (id int CHECK (inet_client_addr() IS NOT NULL))"
                ],
                "[Invariant A]",
            ),
            # Invariant B: string obfuscation / concatenation / chr / hex decoding
            (
                [
                    "CREATE FUNCTION spine.adv_str() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT chr(112) || chr(111) || chr(105) || chr(110) || chr(116) $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_u() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT U&'p!006f'\n'int' UESCAPE '!' $$"
                ],
                "[Invariant B]",
            ),
            # Invariant C: dynamic SQL / PREPARE / query_to_xml / unsafe search_path
            (
                [
                    "CREATE FUNCTION spine.adv_exec() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN EXECUTE 'SELECT 1'; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_xml() RETURNS xml LANGUAGE sql AS $$ "
                    "SELECT query_to_xml('SELECT 1', true, false, '') $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_sp() RETURNS int LANGUAGE sql "
                    "SET search_path = information_schema AS $$ SELECT 1 $$"
                ],
                "[Invariant C]",
            ),
            # [P0-2] Domain DEFAULT, partitioned table key expr, extended statistics expr
            (
                ["CREATE DOMAIN spine.adv_dom_def AS text DEFAULT inet_client_addr()::text"],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_part (id int, t text) "
                    "PARTITION BY LIST ((id + area(box '((0,0),(1,1))')::int))"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_stx_t (id int, t text)",
                    "CREATE STATISTICS spine.adv_stx "
                    "ON (id + area(box '((0,0),(1,1))')::int) FROM spine.adv_stx_t",
                ],
                "[Invariant A]",
            ),
            # [P0-3] Built-in pg_catalog geometric/network/stat functions (including
            # `inetnot`, which is NOT in the static list — proving live dynamic pg_proc derivation!)
            (
                [
                    "CREATE FUNCTION spine.adv_pgproc_io() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT point_in('(0,0)')::text $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_pgproc_stat() RETURNS int LANGUAGE sql AS $$ "
                    "SELECT count(*)::int FROM pg_stat_get_activity(NULL) $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_pgproc_dyn() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT inetnot(NULL)::text $$"
                ],
                "[Invariant A]",
            ),
            # [P1-5] Extended constant folding & camelCase string literals
            (
                [
                    "CREATE FUNCTION spine.adv_overlay() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT overlay('pxxnt' placing 'oi' from 2 for 2) $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_translate() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT translate('qoknu', 'qku', 'pit') $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_arrstr() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT array_to_string(ARRAY['po', 'int'], '') $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_camel() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT 'homeAddress' $$"
                ],
                "[Invariant B]",
            ),
            # [P1] Delta folding live probes
            (
                [
                    "CREATE FUNCTION spine.adv_typmod() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT 'po'::varchar(10) || 'int' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_intcast() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT chr(100::int + 12) || 'oint' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_split() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT coalesce(nullif('x', 'x'), split_part('a:po:b', ':', 2)) || "
                    "split_part('x:int:y', ':', -2) $$"
                ],
                "[Invariant B]",
            ),
            # [P0-4] Leading-underscore reg* arrays, regtypein, set_config, RESET/DISCARD/ROLE, quoted search_path
            (
                [
                    "CREATE FUNCTION spine.adv_arr_regtype() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT NULL::_regtype::text $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_regtypein() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT regtypein('text')::text $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_setcfg() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT set_config('app.x', 'y', true) $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_reset_all() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN RESET ALL; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_discard() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN DISCARD TEMP; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_set_role() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN SET LOCAL ROLE NONE; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_quoted_sp() RETURNS void LANGUAGE plpgsql AS $$ "
                    'BEGIN SET LOCAL search_path = "as", information_schema; END; $$'
                ],
                "[Invariant C]",
            ),
            # SHA-256 legacy pin tamper: 1-byte edit OR SECURITY DEFINER flip MUST fail closed!
            (
                [
                    "CREATE OR REPLACE FUNCTION spine.harden_graph_ri() RETURNS void "
                    "LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$ "
                    "BEGIN EXECUTE 'SELECT 1'; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                ["ALTER FUNCTION spine.harden_graph_ri() SECURITY DEFINER"],
                "[Invariant C]",
            ),
            # Side-Kick R1 [P0-2] spatial/network operators & family() live probes
            (
                [
                    "CREATE FUNCTION spine.adv_op_inet() RETURNS boolean LANGUAGE sql AS $$ "
                    "SELECT '192.0.2.1' <<= '192.0.2.0/24' $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_op_pt() RETURNS boolean LANGUAGE sql AS $$ "
                    "SELECT '(0,5)' ?- '(0,1)' $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_family() RETURNS integer LANGUAGE sql AS $$ "
                    "SELECT pg_catalog.family('192.0.2.1') $$"
                ],
                "[Invariant A]",
            ),
            # Side-Kick R1 [P1-4] folding/decoding live probes
            (
                [
                    "CREATE FUNCTION spine.adv_typed_op() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT text 'po' OPERATOR(pg_catalog.||) varchar(10) 'int' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_variadic() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT concat(VARIADIC ARRAY['po', 'int']::_text) $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_json_u() RETURNS jsonb LANGUAGE sql AS $$ "
                    r"""SELECT '"\u0070\u006f\u0069\u006e\u0074"'::jsonb $$"""
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_case_fold() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT CASE WHEN 1 = 1 THEN 'po' ELSE 'xx' END || 'int' $$"
                ],
                "[Invariant B]",
            ),
            # Side-Kick R1 [P1-5] network catalogs, LO API, & non-search_path GUCs live probes
            (
                [
                    "CREATE FUNCTION spine.adv_wal_recv() RETURNS int LANGUAGE sql AS $$ "
                    "SELECT count(*)::int FROM pg_stat_wal_receiver $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_lo() RETURNS oid LANGUAGE sql AS $$ "
                    "SELECT lo_create(0) $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_guc_scs() RETURNS int LANGUAGE sql "
                    "SET standard_conforming_strings = off AS $$ SELECT 1 $$"
                ],
                "[Invariant C]",
            ),
            # Side-Kick R2 [P0-1 / P0-2 / P1-4 / P1-5] live PG18 probes
            (
                [
                    "CREATE FUNCTION spine.adv_sp_temp() RETURNS int LANGUAGE sql "
                    "SET search_path = pg_temp, pg_catalog AS $$ SELECT 1 $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_sp_user() RETURNS int LANGUAGE sql "
                    'SET search_path = "$user", public AS $$ SELECT 1 $$'
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_econt() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT E' \\xa'\n'execute' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_bytea_mix() RETURNS text LANGUAGE sql AS $$ "
                    r"SELECT convert_from('\x706f'::bytea || '\151\156\164'::bytea, 'UTF8') $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_gssapi() RETURNS int LANGUAGE sql AS $$ "
                    "SELECT count(*)::int FROM pg_stat_gssapi $$"
                ],
                "[Invariant A]",
            ),
        ]
        for ddl, expected in cases:
            with self.subTest(ddl=ddl[0][:70]):
                self._assert_ddl_caught(ddl, expected)


if __name__ == "__main__":
    unittest.main()
