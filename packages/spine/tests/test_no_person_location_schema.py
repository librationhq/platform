"""Static PostgreSQL 18 migration guard for #2214 (v6-static):
NO PERSON-LOCATION SCHEMA, TYPES, FUNCTIONS, META-DDL, OR DYNAMIC SQL SMUGGLING.

Architecture (v6-static — zero DB, pure stdlib, zero hand-rolled ``gram.y`` guessing):

1. Fail-Closed PostgreSQL 18 ``scan.l`` Lexer + Recursive Body Unwrapping:
   - Faithful PG18 ``scan.l`` tokenization: ``--`` comments terminated by ``\\n``
     or bare ``\\r``; nested ``/* ... */`` block comments; strict ASCII whitespace
     ``[ \\t\\n\\r\\f\\v]``; ``U&'...'`` / ``U&"..."`` with ``UESCAPE`` validation,
     6-digit ``\\+XXXXXX`` and UTF-16 surrogate pairs; ``E'...'`` C-escapes with
     contiguous UTF-8 byte runs and ``<xe>`` newline continuations; ``X'...'``,
     ``B'...'``, ``N'...'``, ``'...'``, ``"..."`` with newline continuations;
     ``$tag$...$tag$`` (including non-ASCII tags) matched after identifiers so
     ``foo$$`` stays one identifier.
   - Fails closed via ``SqlLexError`` on NUL bytes, unterminated comments/quotes/
     dollar-quotes, invalid ``UESCAPE`` delimiters, invalid/unpaired Unicode
     escapes, or excessive nesting depth.
   - Recursively lexes EVERY ``$tag$...$tag$`` dollar-quoted body AND every
     routine / ``DO`` code-body string (``AS '...'`` / ``DO [LANGUAGE ...] '...'``)
     through ALL THREE unconditional invariants (A, B, C).

2. Three Unconditional Invariants (zero ``gram.y`` clause guessing):
   - Invariant A (Spatial/Network/Location/Stat Token Ban): unconditionally bans
     every spatial, geometric, network, GIS/PostGIS, client-IP/stat, and
     person-location identifier token (quoted/unquoted, leading-``_`` stripped,
     NFKD / homoglyph / zero-width / camelCase / compound normalized) anywhere
     in SQL, with exact ``(filename, sha256(file_bytes))`` pins ONLY for
     landed ``0127`` / ``0146`` ``box``.
   - Invariant B (Decoded/Folded String-Literal & ``COMMENT ON`` Ban): full
     fixpoint constant folding (``||``, ``concat``, ``concat_ws``, ``format``,
     ``chr`` with recursive arithmetic & inner casts, ``reverse``, ``replace``,
     ``translate``, ``overlay``, ``substr``/``substring``, ``left``/``right``,
     ``lpad``/``rpad``, ``repeat``, ``array_to_string``, ``regexp_replace``,
     SQL ``trim``/``btrim``/``ltrim``/``rtrim``, ``CAST``, ``::<type>(typmod)``,
     ``coalesce``, ``nullif``, ``split_part``, ``lower``/``upper``/``initcap``,
     ``quote_ident``/``quote_literal``/``quote_nullable``, ``decode``,
     ``convert_from``, hex bytea ``\\x...``, ``X'...'``, ``B'...'``, camelCase
     splitting) plus ``COMMENT ON`` string auditing, with exact
     ``(filename, sha256(file_bytes))`` pins ONLY for empirically verified
     benign legacy ``path``/``line`` prose in landed migrations ``0001..0156``.
   - Invariant C (Meta-DDL, Dynamic-SQL, Schema-Pollution & JSON Ratchet Ban):
     unconditionally bans dynamic SQL (``execute``, ``prepare``, ``deallocate``,
     ``copy``, ``discard``, ``explain``, anonymous ``DO``), standalone
     ``operator``, ``foreign`` (non-``FOREIGN KEY``), ``server``, ``publication``,
     ``subscription``, ``transform``, ``materialized``, ``aggregate``,
     ``inherits``/``inherit``, ``event``+``trigger`` (pinned ONLY for ``0035``),
     ``access``+``method``, ``create/alter/drop cast|extension|language|rule``
     (extension pinned ONLY for ``0092`` ``pgcrypto``), ``language <x>`` outside
     ``('sql', 'plpgsql')``, ``dblink*``, ``*_to_xml*``, ``lo_*``,
     ``pg_read_file`` / ``pg_ls_dir`` / ``pg_execute_server_program``,
     ``set_config``, ``[_]regtype*`` / ``[_]regproc*`` / ``[_]regprocedure*`` /
     ``[_]regoper*`` / ``[_]regoperator*``, ``pg_input_is_valid`` /
     ``pg_input_error_info``, ``information_schema``, ``pg_toast*``,
     ``pg_temp*`` (outside validated ``SET search_path``), ``CREATE TEMP/TEMPORARY``,
     ``pg_catalog`` DDL targets, ``RESET ALL/search_path/ROLE/SESSION``,
     ``SET [LOCAL|SESSION] ROLE / SESSION AUTHORIZATION``,
     ``ALTER ROLE/USER/DATABASE/SYSTEM ... SET/RESET``, unsafe ``SET search_path``,
     ``SELECT ... INTO <table>``, ``CREATE TABLE ... AS / LIKE / OF``, and any
     unallowlisted ``json``/``jsonb`` DDL column/view/type/domain outside the
     exact 57 allowlisted landed columns.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``, RFC 5737
TEST-NET ``192.0.2.x`` / ``203.0.113.x``).
"""
from __future__ import annotations

import base64
from dataclasses import dataclass
import hashlib
import pathlib
import re
import unicodedata
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO / "db" / "migrations"


# ── Allowlists & Exact Landed Legacy Ratchets (0001..0156) ───────────────────

ALLOWED_USER_LANGUAGES = frozenset({"sql", "plpgsql"})
ALLOWED_SEARCH_PATH_SCHEMAS = frozenset({
    "pg_catalog",
    "pg_temp",
    "spine",
    "console",
    "graph",
    "intake_meta",
    "public",
})

# Exact ratchet of landed json/jsonb columns across migrations 0001..0156:
# 50 active base-table columns + 7 active view columns = 57 entries.
ALLOWED_JSON_BASE_COLUMNS: frozenset[tuple[str, str, str]] = frozenset({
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
})

ALLOWED_JSON_VIEW_COLUMNS: frozenset[tuple[str, str, str]] = frozenset({
    ("console", "card_evidence", "claim"),                         # 0124
    ("graph", "edge_expansion", "rule"),                           # 0052
    ("graph", "edges", "attrs"),                                   # 0033
    ("graph", "edges", "provenance"),                              # 0033
    ("graph", "nodes", "attrs"),                                   # 0031
    ("graph", "nodes", "provenance"),                              # 0031
    ("graph", "releases", "compiled_from"),                        # 0039
})

ALLOWED_JSON_COLUMNS: frozenset[tuple[str, str, str]] = (
    ALLOWED_JSON_BASE_COLUMNS | ALLOWED_JSON_VIEW_COLUMNS
)
ALLOWED_JSON_VIEWS: frozenset[tuple[str, str]] = frozenset(
    (s, r) for s, r, _ in ALLOWED_JSON_VIEW_COLUMNS
)

JSON_BASE_TYPES = frozenset({"json", "jsonb"})
JSON_VIEW_CONSTRUCTORS = frozenset({
    "json",
    "jsonb",
    "to_json",
    "to_jsonb",
    "json_build_object",
    "jsonb_build_object",
    "json_build_array",
    "jsonb_build_array",
    "row_to_json",
    "array_to_json",
    "json_agg",
    "jsonb_agg",
    "json_object_agg",
    "jsonb_object_agg",
    "json_object",
    "jsonb_object",
})


# ── Exact (filename, sha256(file_bytes)) Legacy Pins for 0001..0156 ──────────
# Zero exemptions on ANY new migration (> 0156) or on ANY 1-byte tamper of a
# pinned landed migration.

LEGACY_INVARIANT_A_PINS: dict[tuple[str, str], frozenset[str]] = {
    (
        "0127_governed_emergency_handoff.sql",
        "1820b88539a73468c0b3fdeed7ac69ce747dcb5d0b3426e3954d79db896a5828",
    ): frozenset({"box"}),
    (
        "0146_a_callback_ahead_of_the_clock_is_handed_to_a_human.sql",
        "83a5c92a8543853ee5072089f89900dc42c335f73386a76d15e7a3971ece0a51",
    ): frozenset({"box"}),
}

LEGACY_INVARIANT_B_PINS: dict[tuple[str, str], frozenset[str]] = {
    (
        "0002_sealed_store.sql",
        "784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476",
    ): frozenset({"path"}),
    (
        "0032_the_synthetic_campus_graph.sql",
        "ad67058ffdedc9c67c31db68bfabcb6970140676591952ee3c722f8e4952f41e",
    ): frozenset({"path"}),
    (
        "0102_the_re_admission_gets_its_word.sql",
        "f14279870a772302b65cfe4906752d28afd101bfcf964ed1cca4e4e8adcb9e58",
    ): frozenset({"path"}),
    (
        "0106_the_signed_words_cannot_move.sql",
        "725aeec037d580cf013f85d85db1f4b094dbdf165fd402c268d34cc729978379",
    ): frozenset({"path", "line"}),
    (
        "0109_a_stated_line_may_not_reverse_itself.sql",
        "844a806a860c1b29632060d6e07566059e4603837229290f3622e27ca10e9d25",
    ): frozenset({"line"}),
    (
        "0136_nobody_answers_the_backup_then_the_manual_path.sql",
        "bfbe891c2db099459df38b4062b7b73ad4ece6970f5aed9fecc94d2bd6cfe205",
    ): frozenset({"path"}),
}

LEGACY_INVARIANT_C_PINS: dict[tuple[str, str], frozenset[str]] = {
    (
        "0034_the_type_gate_survives_replica_mode.sql",
        "9f4ec30d7c435e37884b8ffacee77398856f9e9131e619926bb420c19a19f166",
    ): frozenset({"do_block", "execute"}),
    (
        "0035_the_ri_hardening_becomes_a_law.sql",
        "ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5",
    ): frozenset({"event_trigger", "execute"}),
    (
        "0046_the_hardening_stops_naming_its_tables.sql",
        "277e59d24400dce5d045e09480c5f2ac4033a05a71cecb12833d94395c1db9fa",
    ): frozenset({"execute"}),
    (
        "0047_the_hardening_stops_naming_its_schema.sql",
        "669fdb1db106ec2e84b78b5c63cf7518504ed6ebe6a63aa9334fa754cd6e1fa6",
    ): frozenset({"execute"}),
    (
        "0092_the_seat_gets_a_witnessed_name.sql",
        "e5e1a2bb6675fcedf634bd5f62c132589b84d0b2cf7d55e99a07c8f3fafa604d",
    ): frozenset({"extension_pgcrypto"}),
    (
        "0109_a_stated_line_may_not_reverse_itself.sql",
        "844a806a860c1b29632060d6e07566059e4603837229290f3622e27ca10e9d25",
    ): frozenset({"do_block", "execute"}),
    (
        "0126_stored_terminal_holds.sql",
        "1c1c301164bb6ec3d9553d6207eed4e727e2c48430d785d034a79e0be8f254f6",
    ): frozenset({"do_block"}),
    (
        "0129_the_hardener_names_its_catalogs.sql",
        "919e8642d1ff0b4975118f34d6642bd0267f140d05c845f0d6810fde3733613d",
    ): frozenset({"execute"}),
    (
        "0135_the_hardener_rechecks_each_pending_trigger.sql",
        "8ce5ae87d6fb91592fd434aa3af41a58a9c258c6889423dff0aaca4834968c61",
    ): frozenset({"execute"}),
}


# ── Invariant A, B, C Forbidden Vocabulary ───────────────────────────────────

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
    "geometry",
    "geography",
    "earthdistance",
    "ll_to_earth",
    "spatial",
    "srid",
    "wkb",
    "wkt",
    "coordinates",
    "whereabouts",
    "inet",
    "cidr",
    "polygon",
    "client_addr",
    "client_hostname",
    "inet_client_addr",
    "inet_server_addr",
    "pg_stat_activity",
    "pg_stat_replication",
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
    "location_history",
    "track_location",
})

INVARIANT_A_FORBIDDEN_EXACT = frozenset({
    # PG built-in geometric & network types (leading `_` stripped before check)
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
    # PostGIS / earthdistance / cube / spatial types, extensions & functions
    "postgis",
    "postgis_topology",
    "postgis_raster",
    "postgis_tiger_geocoder",
    "postgis_sfcgal",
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
    "sec_to_gc",
    "gc_to_sec",
    # PG18 geometric & network built-in functions (supplementing prefix bans)
    "construct_point",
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
    "pt_contained_circle",
    "pt_contained_poly",
    "on_pb",
    "on_pl",
    "on_ps",
    "on_ppath",
    "on_sb",
    "on_sl",
    "inter_sl",
    "inter_sb",
    "inter_lb",
    "inetnot",
    "inetand",
    "inetor",
    "inetpl",
    "inetmi",
    "inetmi_int8",
    "host",
    "hostmask",
    "netmask",
    "network",
    "broadcast",
    "abbrev",
    "set_masklen",
    "masklen",
    # PG18 network / client-IP stat views, functions, and columns
    "pg_stat_activity",
    "pg_stat_replication",
    "pg_stat_ssl",
    "pg_stat_gssapi",
    "pg_hba_file_rules",
    "pg_stat_get_activity",
    "pg_stat_get_wal_senders",
    "pg_stat_get_backend_client_addr",
    "pg_stat_get_backend_client_port",
    "client_addr",
    "client_hostname",
    "client_port",
    # Explicit location / geo / tracking identifiers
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
    "point_",
    "poly_",
    "box_",
    "circle_",
    "path_",
    "lseg_",
    "line_",
    "inet_",
    "cidr_",
    "macaddr_",
    "macaddr8_",
    "network_",
    "dist_",
    "close_",
)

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
    "pg_stat_get_activity",
    "pg_stat_get_wal_senders",
    "pg_hba_file_rules",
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
    "location_history",
    "track_location",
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
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_dir",
    "pg_stat_file",
    "pg_execute_server_program",
    "pg_input_is_valid",
    "pg_input_error_info",
    "to_regtype",
    "regtype",
})

INVARIANT_B_FORBIDDEN_PREFIXES = (
    "st_",
    "postgis_",
    "geography_",
    "geometry_",
    "earth_",
)

INVARIANT_C_FORBIDDEN_SINGLE_TOKENS = frozenset({
    # Dynamic SQL & statement execution / plan introspection
    "prepare",
    "deallocate",
    "copy",
    "discard",
    "explain",
    # Meta-DDL & extensibility tokens (0 hits in 0001..0156)
    "operator",
    "publication",
    "subscription",
    "transform",
    "server",
    "materialized",
    "aggregate",
    "inherits",
    "inherit",
    # System catalog pollution targets
    "information_schema",
    "pg_toast",
    # Out-of-band / filesystem / server execution / config mutation
    "set_config",
    "session_authorization",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_dir",
    "pg_ls_logdir",
    "pg_ls_waldir",
    "pg_ls_tmpdir",
    "pg_ls_archive_statusdir",
    "pg_ls_logicalmapdir",
    "pg_ls_logicalsnapdir",
    "pg_ls_replslotdir",
    "pg_stat_file",
    "pg_execute_server_program",
    "pg_input_is_valid",
    "pg_input_error_info",
})

INVARIANT_C_FORBIDDEN_PREFIXES = (
    "dblink",
    "lo_",
    "pg_toast",
    "regtype",
    "to_regtype",
    "regproc",
    "to_regproc",
    "regprocedure",
    "to_regprocedure",
    "regoper",
    "to_regoper",
    "regoperator",
    "to_regoperator",
)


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
    # Common dashes / hyphens
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-",
    "\u2212": "-",
})

_CAMEL_1 = re.compile(r"([a-z0-9])([A-Z])")
_CAMEL_2 = re.compile(r"([A-Z]+)([A-Z][a-z])")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")
_ASCII_DIGITS_RE = re.compile(r"[0-9]+")


def normalize_text(text: str) -> str:
    """NFKD + strip invisible/combining chars (Cf/Mn/Cc) + fold homoglyphs + casefold."""
    decomposed = unicodedata.normalize("NFKD", text)
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
        or ch in ("\n", "\r", "\t")
    )
    return cleaned.translate(_HOMOGLYPHS).casefold()


def normalize_ident(name: str) -> str:
    """Normalize a single SQL identifier (NFKD, strip Cf/Mn/Cc & whitespace, homoglyphs, casefold)."""
    decomposed = unicodedata.normalize("NFKD", name)
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
    )
    return cleaned.translate(_HOMOGLYPHS).casefold()


def _ident_words_and_compounds(name: str) -> tuple[list[str], set[str]]:
    """Split an identifier into normalized words (preserving camelCase boundaries)
    plus digit-stripped variants and adjacent bigram/trigram/collapsed compounds."""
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
    base = [_ASCII_DIGITS_RE.sub("", w) or w for w in raw_words]
    for i in range(len(base) - 1):
        compounds.add(f"{base[i]}_{base[i + 1]}")
        compounds.add(f"{base[i]}{base[i + 1]}")
    for i in range(len(base) - 2):
        compounds.add(f"{base[i]}_{base[i + 1]}_{base[i + 2]}")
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
    norm = normalize_ident(name).strip().lstrip("_")
    if norm in FORBIDDEN_LOCATION_IDENT_WORDS or norm in FORBIDDEN_LOCATION_IDENT_COMPOUNDS:
        hits.add(norm)
    return sorted(hits)


def _extract_string_candidates(text: str) -> set[str]:
    """Extract normalized word, subword, stripped-underscore, and camelCase
    bigram candidates from a string literal or SQL COMMENT ON text."""
    decomposed = unicodedata.normalize("NFKD", text)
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

    candidates = set(word_tokens) | set(sub_tokens) | set(camel_subs)
    for w in list(word_tokens):
        candidates.add(w.lstrip("_"))
    for seq in (sub_tokens, camel_subs):
        for idx in range(len(seq) - 1):
            candidates.add(f"{seq[idx]}_{seq[idx + 1]}")
    return candidates


def find_forbidden_comment_terms(comment: str) -> list[str]:
    """Return sorted forbidden location/geo/IP/MAC/tracking hits in a SQL COMMENT ON string."""
    candidates = _extract_string_candidates(comment)
    return sorted(
        c for c in candidates
        if c and (
            c in FORBIDDEN_COMMENT_WORDS
            or any(c.startswith(pfx) for pfx in INVARIANT_B_FORBIDDEN_PREFIXES)
        )
    )


# ── Fail-Closed PostgreSQL 18 scan.l Lexer ───────────────────────────────────

class SqlLexError(ValueError):
    """Raised on malformed PostgreSQL 18 lexical constructs (fail-closed)."""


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
})
_THREE_CHAR_OPS = frozenset({"->>", "#>>"})
_HEX_CHARS = frozenset("0123456789abcdefABCDEF")
_OCT_CHARS = frozenset("01234567")


@dataclass(frozen=True)
class Token:
    kind: str                  # IDENT, STR, HEXSTR, BITSTR, NUM, OP, PARAM
    value: str                 # decoded value
    quoted: bool = False
    dollar_quoted: bool = False


def _skip_ws_and_comments(sql: str, i: int, n: int) -> tuple[int, bool]:
    """Advance past PG18 ASCII whitespace and ``--`` / nested ``/* */`` comments.
    Raises ``SqlLexError`` on unterminated block comments."""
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
                raise SqlLexError("unterminated block comment")
        else:
            break
    return i, saw_nl


def _decode_unicode_escapes(raw: str, esc: str) -> str:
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
            raise SqlLexError("dangling Unicode escape")
        nxt = raw[i + 1]
        if nxt == esc:
            out.append(esc)
            i += 2
        elif nxt == "+":
            hex_part = raw[i + 2 : i + 8]
            if len(hex_part) != 6 or not all(c in _HEX_CHARS for c in hex_part):
                raise SqlLexError("invalid 6-digit Unicode escape")
            cp = int(hex_part, 16)
            if cp == 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                raise SqlLexError(f"invalid Unicode code point U+{cp:06X}")
            out.append(chr(cp))
            i += 8
        else:
            hex_part = raw[i + 1 : i + 5]
            if len(hex_part) != 4 or not all(c in _HEX_CHARS for c in hex_part):
                raise SqlLexError("invalid 4-digit Unicode escape")
            cp = int(hex_part, 16)
            i += 5
            if 0xD800 <= cp <= 0xDBFF:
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
                raise SqlLexError("unpaired high surrogate in Unicode escape")
            if 0xDC00 <= cp <= 0xDFFF or cp == 0:
                raise SqlLexError(f"invalid Unicode code point U+{cp:04X}")
            out.append(chr(cp))
    return "".join(out)


def _decode_c_escape_string(raw: str) -> str:
    """Decode PostgreSQL ``<xe>`` C-style escape string body (``E'...'``)
    preserving contiguous hex/octal UTF-8 byte runs."""
    out: list[str] = []
    byte_buf = bytearray()

    def _flush_bytes() -> None:
        if byte_buf:
            try:
                out.append(byte_buf.decode("utf-8"))
            except UnicodeDecodeError:
                out.append(byte_buf.decode("latin-1"))
            byte_buf.clear()

    i, n = 0, len(raw)
    while i < n:
        ch = raw[i]
        if ch != "\\":
            _flush_bytes()
            out.append(ch)
            i += 1
            continue
        if i + 1 >= n:
            _flush_bytes()
            out.append("\\")
            break
        nxt = raw[i + 1]
        if nxt == "b":
            _flush_bytes(); out.append("\b"); i += 2
        elif nxt == "f":
            _flush_bytes(); out.append("\f"); i += 2
        elif nxt == "n":
            _flush_bytes(); out.append("\n"); i += 2
        elif nxt == "r":
            _flush_bytes(); out.append("\r"); i += 2
        elif nxt == "t":
            _flush_bytes(); out.append("\t"); i += 2
        elif nxt == "x":
            j = i + 2
            while j < n and j < i + 4 and raw[j] in _HEX_CHARS:
                j += 1
            if j > i + 2:
                byte_buf.append(int(raw[i + 2 : j], 16))
                i = j
            else:
                _flush_bytes(); out.append("x"); i += 2
        elif nxt in _OCT_CHARS:
            j = i + 1
            while j < n and j < i + 4 and raw[j] in _OCT_CHARS:
                j += 1
            byte_buf.append(int(raw[i + 1 : j], 8) & 0xFF)
            i = j
        elif nxt == "u" and i + 6 <= n and all(c in _HEX_CHARS for c in raw[i + 2 : i + 6]):
            _flush_bytes()
            cp = int(raw[i + 2 : i + 6], 16)
            i += 6
            if (
                0xD800 <= cp <= 0xDBFF
                and i + 6 <= n
                and raw[i : i + 2] == "\\u"
                and all(c in _HEX_CHARS for c in raw[i + 2 : i + 6])
            ):
                lo = int(raw[i + 2 : i + 6], 16)
                if 0xDC00 <= lo <= 0xDFFF:
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                    i += 6
            if 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                out.append(chr(cp))
        elif nxt == "U" and i + 10 <= n and all(c in _HEX_CHARS for c in raw[i + 2 : i + 10]):
            _flush_bytes()
            cp = int(raw[i + 2 : i + 10], 16)
            i += 10
            if 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                out.append(chr(cp))
        else:
            _flush_bytes()
            out.append(nxt)
            i += 2
    _flush_bytes()
    return "".join(out)


def _scan_quoted_segment(
    sql: str, start: int, n: int, quote: str, c_escapes: bool
) -> tuple[str, int, bool]:
    """Scan one quoted segment beginning at ``start`` (after opening quote)."""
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


def _maybe_read_uescape(sql: str, i: int, n: int) -> tuple[str, int]:
    """Read optional ``UESCAPE 'x'`` after a ``U&'...'`` or ``U&"..."`` literal."""
    j, _ = _skip_ws_and_comments(sql, i, n)
    m = _IDENT_RE.match(sql, j)
    if not m or m.group(0).casefold() != "uescape":
        return "\\", i
    k, _ = _skip_ws_and_comments(sql, m.end(), n)
    if k >= n or sql[k] != "'":
        raise SqlLexError("UESCAPE must be followed by a single-quoted character")
    seg, end_k, closed = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
    if not closed or len(seg) != 1:
        raise SqlLexError("UESCAPE delimiter must be a single character")
    if seg in _HEX_CHARS or seg in ("+", "'", '"') or seg in _PG_ASCII_WS:
        raise SqlLexError(f"invalid UESCAPE delimiter {seg!r}")
    return seg, end_k


def lex_pg_sql(sql: str) -> list[Token]:
    """Lex PostgreSQL 18 SQL per ``scan.l`` rules. Raises ``SqlLexError`` on
    any malformed syntax or NUL byte (fail-closed)."""
    if "\x00" in sql:
        raise SqlLexError("NUL byte in SQL input")
    tokens: list[Token] = []
    i, n = 0, len(sql)
    while i < n:
        i, _ = _skip_ws_and_comments(sql, i, n)
        if i >= n:
            break
        c = sql[i]

        # 1. Unicode-escaped strings U&'...' and identifiers U&"..."
        if c in "Uu" and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] in ("'", '"'):
            quote = sql[i + 2]
            seg, j, closed = _scan_quoted_segment(sql, i + 3, n, quote, c_escapes=False)
            if not closed:
                raise SqlLexError(f"unterminated U&{quote}...{quote}")
            parts = [seg]
            if quote == "'":
                while True:
                    k, saw_nl = _skip_ws_and_comments(sql, j, n)
                    if saw_nl and k < n and sql[k] == "'":
                        s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                        if not closed2:
                            raise SqlLexError("unterminated continued U& string")
                        parts.append(s2)
                    else:
                        break
            esc, j = _maybe_read_uescape(sql, j, n)
            decoded = _decode_unicode_escapes("".join(parts), esc)
            tokens.append(Token("STR" if quote == "'" else "IDENT", decoded, quoted=True))
            i = j
            continue

        # 2. C-style escape string E'...' / e'...' (with <xe> newline continuations)
        if c in "Ee" and i + 1 < n and sql[i + 1] == "'":
            seg, j, closed = _scan_quoted_segment(sql, i + 2, n, "'", c_escapes=True)
            if not closed:
                raise SqlLexError("unterminated E'...' string")
            parts = [seg]
            while True:
                k, saw_nl = _skip_ws_and_comments(sql, j, n)
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=True)
                    if not closed2:
                        raise SqlLexError("unterminated continued E'...' string")
                    parts.append(s2)
                else:
                    break
            tokens.append(Token("STR", _decode_c_escape_string("".join(parts)), quoted=True))
            i = j
            continue

        # 3. Hex / Bit / National string literals X'...', B'...', N'...'
        if c in "XxBbNn" and i + 1 < n and sql[i + 1] == "'":
            prefix = c.upper()
            seg, j, closed = _scan_quoted_segment(sql, i + 2, n, "'", c_escapes=False)
            if not closed:
                raise SqlLexError(f"unterminated {prefix}'...' literal")
            parts = [seg]
            while True:
                k, saw_nl = _skip_ws_and_comments(sql, j, n)
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                    if not closed2:
                        raise SqlLexError(f"unterminated continued {prefix}'...' literal")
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
                raise SqlLexError("unterminated '...' string")
            parts = [seg]
            while True:
                k, saw_nl = _skip_ws_and_comments(sql, j, n)
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                    if not closed2:
                        raise SqlLexError("unterminated continued '...' string")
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
                raise SqlLexError('unterminated "..." identifier')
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
                    raise SqlLexError(f"unterminated dollar-quoted string {tag}")
                tokens.append(
                    Token("STR", sql[m_dq.end() : end_pos], quoted=True, dollar_quoted=True)
                )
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


# ── Invariant B Fixpoint String Constant Folder ──────────────────────────────

_SAFE_CAST_TYPES = frozenset({
    "text", "varchar", "char", "bpchar", "name", "cstring", "bytea",
    "character", "varying", "int", "int4", "int8", "integer", "bigint",
    "smallint", "int2", "numeric",
})

_SQL_NULL = object()


def _match_safe_cast_at(toks: list[Token], start: int) -> int | None:
    """If ``toks[start:]`` begins with ``:: [pg_catalog.] <safe_type> [(typmod...)]``,
    return the index immediately after the cast; otherwise return ``None``."""
    n = len(toks)
    if start + 1 >= n or toks[start] != Token("OP", "::"):
        return None
    j = start + 1
    if (
        j + 2 < n
        and toks[j].kind == "IDENT"
        and normalize_ident(toks[j].value) == "pg_catalog"
        and toks[j + 1] == Token("OP", ".")
    ):
        j += 2
    if j >= n or toks[j].kind != "IDENT" or normalize_ident(toks[j].value) not in _SAFE_CAST_TYPES:
        return None
    j += 1
    if j < n and toks[j].kind == "IDENT" and normalize_ident(toks[j].value) in _SAFE_CAST_TYPES:
        j += 1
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
    return j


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


def _eval_int_expr(toks: list[Token]) -> int | None:
    """Recursive-descent evaluator for constant integer expressions supporting
    ``+``, ``-``, ``*``, ``/``, ``%``, unary ``+``/``-``, parentheses, inner
    casts, and ``ascii(<str>)`` / ``length(<str>)``."""
    cleaned = _strip_benign_casts(toks)
    if not cleaned:
        return None
    pos = 0
    n = len(cleaned)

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
                val = int(val / rhs)
            else:
                val = val - int(val / rhs) * rhs
        return val

    def _parse_unary() -> int | None:
        nonlocal pos
        if pos < n and cleaned[pos].kind == "OP" and cleaned[pos].value in ("+", "-"):
            op = cleaned[pos].value
            pos += 1
            val = _parse_unary()
            if val is None:
                return None
            return -val if op == "-" else val
        return _parse_atom()

    def _parse_atom() -> int | None:
        nonlocal pos
        if pos >= n:
            return None
        tk = cleaned[pos]
        if tk == Token("OP", "("):
            pos += 1
            val = _parse_add()
            if val is None or pos >= n or cleaned[pos] != Token("OP", ")"):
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
            val = _parse_pg_int(tk.value)
            while pos < n:
                nxt_pos = _match_safe_cast_at(cleaned, pos)
                if nxt_pos is None:
                    break
                pos = nxt_pos
            return val
        if tk.kind == "IDENT":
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
            if (
                fn == "pg_catalog"
                and pos + 2 < n
                and cleaned[pos + 1] == Token("OP", ".")
                and cleaned[pos + 2].kind == "IDENT"
            ):
                fn = normalize_ident(cleaned[pos + 2].value)
                pos += 2
            if fn in ("ascii", "length", "char_length", "character_length") and pos + 1 < n and cleaned[pos + 1] == Token("OP", "("):
                depth = 1
                j = pos + 2
                while j < n and depth > 0:
                    if cleaned[j] == Token("OP", "("):
                        depth += 1
                    elif cleaned[j] == Token("OP", ")"):
                        depth -= 1
                    j += 1
                if depth == 0:
                    arg = _single_str(cleaned[pos + 2 : j - 1])
                    if arg is not None:
                        pos = j
                        while pos < n:
                            nxt_pos = _match_safe_cast_at(cleaned, pos)
                            if nxt_pos is None:
                                break
                            pos = nxt_pos
                        if fn == "ascii":
                            return ord(arg[0]) if arg else 0
                        return len(arg)
            pos = start
        return None

    res = _parse_add()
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
    """Evaluate PG ``format(fmt, args...)`` for ``%s``, ``%I``, ``%L``, and ``%N$s``."""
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
        m = re.match(r"%(?:([0-9]+)\$)?[-0-9.*]*([sIL])", fmt_str[i:])
        if m:
            pos = int(m.group(1)) - 1 if m.group(1) else next_idx
            if not m.group(1):
                next_idx += 1
            val = args[pos] if 0 <= pos < len(args) else ""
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
    out = list(toks)
    changed = True
    while changed and len(out) >= 3:
        changed = False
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


def _eval_sql_trim(inner: list[Token]) -> str | None:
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


def _eval_sql_overlay(inner: list[Token]) -> str | None:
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
    base = _single_str(inner[:placing_idx])
    rep = _single_str(inner[placing_idx + 1 : from_idx])
    start_toks = inner[from_idx + 1 : for_idx] if for_idx != -1 else inner[from_idx + 1 :]
    start = _eval_int_expr(start_toks)
    if base is None or rep is None or start is None:
        return None
    count = _eval_int_expr(inner[for_idx + 1 :]) if for_idx != -1 else len(rep)
    if count is None or count < 0 or start < 1:
        return None
    s0 = start - 1
    return base[:s0] + rep + base[s0 + count :]


def _eval_sql_substring_keywords(inner: list[Token]) -> str | None:
    depth = 0
    from_idx = for_idx = -1
    for idx, tk in enumerate(inner):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth -= 1
        elif depth == 0 and tk.kind == "IDENT":
            kw = normalize_ident(tk.value)
            if kw == "from" and from_idx == -1:
                from_idx = idx
            elif kw == "for" and from_idx != -1 and for_idx == -1:
                for_idx = idx
    if from_idx == -1:
        return None
    base = _single_str(inner[:from_idx])
    start_toks = inner[from_idx + 1 : for_idx] if for_idx != -1 else inner[from_idx + 1 :]
    start = _eval_int_expr(start_toks)
    if base is None or start is None:
        return None
    if for_idx != -1:
        count = _eval_int_expr(inner[for_idx + 1 :])
        if count is None or count < 0:
            return None
        s0 = start - 1
        return base[max(0, s0) : max(0, s0 + count)]
    return base[max(0, start - 1) :]


def _eval_pg_array_elements(toks: list[Token]) -> list[str | None] | None:
    cleaned = _strip_benign_casts(toks)
    if (
        len(cleaned) >= 5
        and cleaned[-4] == Token("OP", "::")
        and cleaned[-3].kind == "IDENT"
        and normalize_ident(cleaned[-3].value) in _SAFE_CAST_TYPES
        and cleaned[-2] == Token("OP", "[")
        and cleaned[-1] == Token("OP", "]")
    ):
        cleaned = cleaned[:-4]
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
            if _is_sql_null(part):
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
        cp = _eval_int_expr(_strip_benign_casts(raw_args[0]))
        if cp is not None and 0 < cp <= 0x10FFFF:
            return chr(cp)
        return None
    if fn_name == "concat":
        parts: list[str] = []
        for a in raw_args:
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
        sep = _single_str(raw_args[0])
        if sep is None:
            return None
        parts = []
        for a in raw_args[1:]:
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
        fmt = _single_str(raw_args[0])
        if fmt is None:
            return None
        fargs: list[str] = []
        for a in raw_args[1:]:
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
    if fn_name in ("substr", "substring") and 2 <= len(raw_args) <= 3:
        s0 = _single_str(raw_args[0])
        start = _eval_int_expr(raw_args[1])
        if s0 is None or start is None:
            return None
        if len(raw_args) == 3:
            count = _eval_int_expr(raw_args[2])
            if count is None or count < 0:
                return None
            s_idx = start - 1
            return s0[max(0, s_idx) : max(0, s_idx + count)]
        return s0[max(0, start - 1) :]
    if fn_name == "left" and len(raw_args) == 2:
        s0 = _single_str(raw_args[0])
        cnt = _eval_int_expr(raw_args[1])
        if s0 is None or cnt is None:
            return None
        return s0[:cnt] if cnt >= 0 else s0[: max(0, len(s0) + cnt)]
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
    if fn_name == "regexp_replace" and 3 <= len(raw_args) <= 4:
        s0, pat, rep = (_single_str(raw_args[k]) for k in range(3))
        flags_s = _single_str(raw_args[3]) if len(raw_args) == 4 else ""
        if (
            s0 is None
            or pat is None
            or rep is None
            or flags_s is None
            or len(s0) > 4096
            or len(pat) > 256
        ):
            return None
        re_flags = re.IGNORECASE if "i" in flags_s else 0
        count = 0 if "g" in flags_s else 1
        try:
            return re.sub(pat, rep, s0, count=count, flags=re_flags)
        except re.error:
            return None
    if fn_name == "lower" and len(raw_args) == 1:
        s = _single_str(raw_args[0])
        return s.casefold() if s is not None else None
    if fn_name == "upper" and len(raw_args) == 1:
        s = _single_str(raw_args[0])
        return s.upper() if s is not None else None
    if fn_name == "initcap" and len(raw_args) == 1:
        s = _single_str(raw_args[0])
        return s.title() if s is not None else None
    if fn_name in ("quote_ident", "quote_literal", "quote_nullable") and len(raw_args) == 1:
        if fn_name == "quote_nullable" and _is_sql_null(raw_args[0]):
            return "NULL"
        s = _single_str(raw_args[0])
        return s if s is not None else None
    if fn_name in ("btrim", "ltrim", "rtrim", "trim") and 1 <= len(raw_args) <= 2:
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
            return _decode_pg_bytea_hex_or_escape(s0, s1)
        return None
    if fn_name == "convert_from" and len(raw_args) == 2:
        s0, s1 = _single_str(raw_args[0]), _single_str(raw_args[1])
        if s0 is not None and s1 is not None:
            if s0.startswith(("\\x", "\\X")):
                decoded = _decode_pg_bytea_hex_or_escape(s0, "hex")
                if decoded is not None:
                    return decoded
            return s0
        return None
    return None


_FOLDABLE_FUNCS = frozenset({
    "chr", "concat", "concat_ws", "format", "reverse", "replace",
    "translate", "overlay", "substr", "substring", "left", "right",
    "lpad", "rpad", "repeat", "array_to_string", "regexp_replace",
    "coalesce", "nullif", "split_part",
    "lower", "upper", "initcap", "quote_ident", "quote_literal", "quote_nullable",
    "btrim", "ltrim", "rtrim", "trim", "decode", "convert_from",
})

_SQL_PAREN_KEYWORDS = frozenset({
    "select", "return", "where", "and", "or", "not", "in", "values",
    "case", "when", "then", "else", "as", "is", "from", "having",
    "set", "using", "check", "default", "perform", "raise", "if",
    "elsif", "elseif", "while", "until", "on", "by", "between",
    "like", "ilike", "similar", "distinct", "all", "any", "some",
    "exists", "into", "do",
})


def extract_all_strings(tokens: list[Token]) -> list[str]:
    """Return every raw string literal AND every constant-folded string value
    (including hex/bit/bytea-hex decoded strings) from ``tokens``."""
    collected: list[str] = []
    seen: set[str] = set()

    def _add(val: str) -> None:
        if val not in seen:
            seen.add(val)
            collected.append(val)
        if val.startswith(("\\x", "\\X")) and len(val) >= 6:
            decoded = _decode_pg_bytea_hex_or_escape(val, "hex")
            if decoded and decoded not in seen:
                seen.add(decoded)
                collected.append(decoded)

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

    work = list(tokens)
    for _ in range(16):
        changed = False
        nxt: list[Token] = []
        i, n = 0, len(work)
        while i < n:
            # 1. Strip benign casts immediately after STR (including typmods)
            if work[i].kind == "STR" and i + 1 < n and work[i + 1] == Token("OP", "::"):
                end_cast = _match_safe_cast_at(work, i + 1)
                if end_cast is not None:
                    nxt.append(work[i])
                    i = end_cast
                    changed = True
                    continue

            # 1b. Unwrap benign CAST(<expr> AS <safe_type>)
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
                    rhs_idents = [
                        normalize_ident(t.value)
                        for t in rhs_toks
                        if t.kind == "IDENT" and normalize_ident(t.value) != "pg_catalog"
                    ]
                    if rhs_idents and all(t in _SAFE_CAST_TYPES for t in rhs_idents):
                        nxt.extend(lhs_toks)
                        i = j
                        changed = True
                        continue

            # 2. Unwrap single-string parentheses: ('foo') -> 'foo'
            if (
                work[i] == Token("OP", "(")
                and i + 2 < n
                and work[i + 1].kind == "STR"
                and work[i + 2] == Token("OP", ")")
                and (
                    not nxt
                    or nxt[-1].kind != "IDENT"
                    or normalize_ident(nxt[-1].value) in _SQL_PAREN_KEYWORDS
                )
            ):
                nxt.append(work[i + 1])
                i += 3
                changed = True
                continue

            # 3. Fold STR || STR chains
            if (
                work[i].kind == "STR"
                and i + 2 < n
                and work[i + 1] == Token("OP", "||")
                and work[i + 2].kind == "STR"
            ):
                joined = work[i].value + work[i + 2].value
                j = i + 3
                while j + 1 < n and work[j] == Token("OP", "||") and work[j + 1].kind == "STR":
                    joined += work[j + 1].value
                    j += 2
                _add(joined)
                nxt.append(Token("STR", joined, quoted=True))
                i = j
                changed = True
                continue

            # 4. Fold [pg_catalog.]fn(...) for foldable string builders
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
                if cand in _FOLDABLE_FUNCS:
                    fn_name = cand
                    lparen_idx = i + 3
            elif (
                work[i].kind == "IDENT"
                and i + 1 < n
                and work[i + 1] == Token("OP", "(")
            ):
                cand = normalize_ident(work[i].value)
                if cand in _FOLDABLE_FUNCS:
                    fn_name = cand
                    lparen_idx = i + 1

            if fn_name is not None:
                depth = 1
                j = lparen_idx + 1
                while j < n and depth > 0:
                    if work[j] == Token("OP", "("):
                        depth += 1
                    elif work[j] == Token("OP", ")"):
                        depth -= 1
                    j += 1
                if depth == 0:
                    inner = work[lparen_idx + 1 : j - 1]
                    folded = _eval_string_func(fn_name, inner)
                    if folded is _SQL_NULL:
                        nxt.append(Token("IDENT", "null", quoted=False))
                        i = j
                        changed = True
                        continue
                    if isinstance(folded, str):
                        _add(folded)
                        nxt.append(Token("STR", folded, quoted=True))
                        i = j
                        changed = True
                        continue

            nxt.append(work[i])
            i += 1
        work = nxt
        if not changed:
            break

    return collected


# ── Statement & DDL Helpers (Purely Lexical — Zero gram.y Clause Guessing) ───

def _split_statements(tokens: list[Token]) -> list[list[Token]]:
    """Split a flat token stream into statements separated by ``;``."""
    stmts: list[list[Token]] = []
    cur: list[Token] = []
    for tok in tokens:
        if tok == Token("OP", ";"):
            if cur:
                stmts.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        stmts.append(cur)
    return stmts


def _is_kw(tok: Token, word: str) -> bool:
    return tok.kind == "IDENT" and not tok.quoted and normalize_ident(tok.value) == word


def _ident_norm(tok: Token) -> str | None:
    return normalize_ident(tok.value) if tok.kind == "IDENT" else None


def _parse_qualified_name(
    tokens: list[Token], idx: int
) -> tuple[str, str, int] | None:
    """Parse ``[schema.]name`` starting at ``idx``, defaulting schema to ``public``."""
    n = len(tokens)
    if idx >= n or tokens[idx].kind != "IDENT":
        return None
    first = normalize_ident(tokens[idx].value)
    if (
        idx + 2 < n
        and tokens[idx + 1] == Token("OP", ".")
        and tokens[idx + 2].kind == "IDENT"
    ):
        return first, normalize_ident(tokens[idx + 2].value), idx + 3
    return "public", first, idx + 1


def _find_matching_paren(tokens: list[Token], open_idx: int) -> int | None:
    depth = 0
    for i in range(open_idx, len(tokens)):
        if tokens[i] == Token("OP", "("):
            depth += 1
        elif tokens[i] == Token("OP", ")"):
            depth -= 1
            if depth == 0:
                return i
    return None


def _split_top_level_commas(tokens: list[Token]) -> list[list[Token]]:
    parts: list[list[Token]] = []
    cur: list[Token] = []
    depth = 0
    for tok in tokens:
        if tok in (Token("OP", "("), Token("OP", "[")):
            depth += 1
            cur.append(tok)
        elif tok in (Token("OP", ")"), Token("OP", "]")):
            depth = max(0, depth - 1)
            cur.append(tok)
        elif tok == Token("OP", ",") and depth == 0:
            if cur:
                parts.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        parts.append(cur)
    return parts


def _contains_json_type_token(tokens: list[Token]) -> bool:
    """Return True if any token names ``json``/``jsonb`` (including ``_jsonb``)."""
    for tok in tokens:
        if tok.kind == "IDENT" and normalize_ident(tok.value).lstrip("_") in JSON_BASE_TYPES:
            return True
    return False


def _audit_search_path_value(raw_value: str, context: str) -> list[str]:
    violations: list[str] = []
    if not raw_value.strip():
        return violations
    schemas: list[str] = []
    for item in raw_value.split(","):
        schema = item.strip().strip('"').strip("'").casefold()
        if not schema or schema == "$user":
            continue
        schemas.append(schema)
        if schema == "information_schema":
            violations.append(
                f"[Invariant C] {context}: search_path targets forbidden 'information_schema'"
            )
        elif schema not in ALLOWED_SEARCH_PATH_SCHEMAS:
            violations.append(
                f"[Invariant C] {context}: search_path references unapproved schema {schema!r}"
            )
    if "pg_temp" in schemas:
        if "pg_catalog" not in schemas or schemas.index("pg_temp") < schemas.index("pg_catalog"):
            violations.append(
                f"[Invariant C] {context}: search_path puts 'pg_temp' before 'pg_catalog'"
            )
    return violations


def _find_validated_search_path_pg_temp_indices(stmt: list[Token]) -> set[int]:
    """Return token indices of ``pg_temp`` that appear strictly inside the RHS
    of a ``SET [LOCAL|SESSION] search_path (=|TO) ...`` clause."""
    allowed: set[int] = set()
    n = len(stmt)
    for idx, tok in enumerate(stmt):
        if not _is_kw(tok, "set") or idx + 1 >= n:
            continue
        j = idx + 1
        if stmt[j].kind == "IDENT" and normalize_ident(stmt[j].value) in ("local", "session"):
            j += 1
        if j >= n or _ident_norm(stmt[j]) != "search_path":
            continue
        k = j + 1
        if k < n and (stmt[k] == Token("OP", "=") or _is_kw(stmt[k], "to")):
            k += 1
        while k < n:
            tk = stmt[k]
            if tk == Token("OP", ","):
                k += 1
                continue
            if tk.kind in ("IDENT", "STR"):
                val = normalize_ident(tk.value)
                if tk.kind == "IDENT" and not tk.quoted and val in (
                    "default", "as", "begin", "return", "returns", "language", "from",
                ):
                    break
                if val == "pg_temp":
                    allowed.add(k)
                k += 1
                continue
            break
    return allowed


def _is_trigger_execute_at(stmt: list[Token], exec_idx: int) -> bool:
    """Return True iff ``stmt`` is a ``CREATE [OR REPLACE] [CONSTRAINT] TRIGGER``
    (NOT ``EVENT TRIGGER``) and ``exec_idx`` is its top-level (paren depth 0)
    ``EXECUTE FUNCTION`` / ``EXECUTE PROCEDURE``."""
    if not stmt or not _is_kw(stmt[0], "create"):
        return False
    # Inspect header up to `TRIGGER`
    i = 1
    n = len(stmt)
    if i + 1 < n and _is_kw(stmt[i], "or") and _is_kw(stmt[i + 1], "replace"):
        i += 2
    if i < n and _is_kw(stmt[i], "constraint"):
        i += 1
    if i >= n or not _is_kw(stmt[i], "trigger"):
        return False
    # Verify paren depth == 0 at exec_idx and next token is FUNCTION/PROCEDURE
    depth = 0
    for k in range(exec_idx):
        if stmt[k] == Token("OP", "("):
            depth += 1
        elif stmt[k] == Token("OP", ")"):
            depth = max(0, depth - 1)
    if depth != 0:
        return False
    return (
        exec_idx + 1 < n
        and stmt[exec_idx + 1].kind == "IDENT"
        and not stmt[exec_idx + 1].quoted
        and normalize_ident(stmt[exec_idx + 1].value) in ("function", "procedure")
    )


def _is_grant_or_revoke_execute_at(stmt: list[Token], exec_idx: int) -> bool:
    """Return True iff ``stmt`` starts with ``GRANT``, ``REVOKE``, or
    ``ALTER DEFAULT PRIVILEGES`` and ``exec_idx`` is its privilege ``EXECUTE``
    token preceding ``ON``."""
    if not stmt:
        return False
    head = _ident_norm(stmt[0])
    if head not in ("grant", "revoke", "alter"):
        return False
    if head == "alter" and not (
        len(stmt) >= 3 and _is_kw(stmt[1], "default") and _is_kw(stmt[2], "privileges")
    ):
        return False
    has_grant = any(
        _is_kw(stmt[k], "grant") or _is_kw(stmt[k], "revoke")
        for k in range(exec_idx)
    )
    if not has_grant:
        return False
    return any(_is_kw(stmt[k], "on") for k in range(exec_idx + 1, len(stmt)))


_TABLE_CONSTRAINT_STARTS = frozenset({
    "constraint", "primary", "unique", "check", "foreign", "exclude",
})


def _audit_statement_ddl_invariants(
    stmt: list[Token],
    *,
    context: str,
    scope_kind: str,
    pin_c: frozenset[str],
    reported_c: set[str],
    violations: list[str],
) -> None:
    """Check statement-level Invariant C rules: meta-DDL, pg_catalog DDL targets,
    TEMP/TEMPORARY, CTAS/LIKE/OF, SELECT INTO, ALTER ROLE/DB/SYSTEM, and JSON ratchet."""
    if not stmt:
        return
    n = len(stmt)
    head = _ident_norm(stmt[0])

    def _emit_c(tag: str, msg: str) -> None:
        if tag not in pin_c and tag not in reported_c:
            reported_c.add(tag)
            violations.append(f"[Invariant C] {context}: {msg}")

    # 1. `CREATE/ALTER/DROP` meta-DDL targets: CAST, EXTENSION, LANGUAGE, RULE
    if head in ("create", "alter", "drop"):
        i = 1
        if head == "create" and i + 1 < n and _is_kw(stmt[i], "or") and _is_kw(stmt[i + 1], "replace"):
            i += 2
        if i < n and stmt[i].kind == "IDENT":
            w = normalize_ident(stmt[i].value)
            # Optional TRUSTED / PROCEDURAL modifiers on CREATE LANGUAGE
            if w in ("trusted", "procedural") and i + 1 < n and stmt[i + 1].kind == "IDENT":
                w = normalize_ident(stmt[i + 1].value)
                i += 1
            if w == "cast":
                _emit_c("cast_ddl", f"forbidden {head.upper()} CAST")
            elif w == "language":
                _emit_c("language_ddl", f"forbidden {head.upper()} LANGUAGE")
            elif w == "rule":
                _emit_c("rule_ddl", f"forbidden {head.upper()} RULE")
            elif w == "extension":
                # Identify extension name for exact 0092 pgcrypto pin
                ext_idx = i + 1
                if (
                    ext_idx + 2 < n
                    and _is_kw(stmt[ext_idx], "if")
                    and _is_kw(stmt[ext_idx + 1], "not")
                    and _is_kw(stmt[ext_idx + 2], "exists")
                ):
                    ext_idx += 3
                elif ext_idx + 1 < n and _is_kw(stmt[ext_idx], "if") and _is_kw(stmt[ext_idx + 1], "exists"):
                    ext_idx += 2
                ext_name = _ident_norm(stmt[ext_idx]) if ext_idx < n else None
                if head == "create" and ext_name == "pgcrypto":
                    _emit_c("extension_pgcrypto", "unpinned CREATE EXTENSION pgcrypto")
                else:
                    _emit_c("extension_ddl", f"forbidden {head.upper()} EXTENSION {ext_name or ''}".strip())

            # `CREATE [GLOBAL|LOCAL] TEMP|TEMPORARY ...`
            if head == "create" and w in ("temp", "temporary"):
                _emit_c("create_temp", "forbidden CREATE TEMP/TEMPORARY object")
            elif head == "create" and w in ("global", "local") and i + 1 < n and _ident_norm(stmt[i + 1]) in ("temp", "temporary"):
                _emit_c("create_temp", "forbidden CREATE TEMP/TEMPORARY object")

    # 2. `ALTER ROLE / USER / DATABASE / SYSTEM ... SET / RESET`
    if head == "alter" and n >= 2 and stmt[1].kind == "IDENT":
        target = normalize_ident(stmt[1].value)
        if target == "system":
            _emit_c("alter_system", "forbidden ALTER SYSTEM")
        elif target in ("role", "user", "database"):
            for k in range(2, n):
                kw = _ident_norm(stmt[k])
                if kw in ("set", "reset"):
                    _emit_c(
                        f"alter_{target}_{kw}",
                        f"forbidden ALTER {target.upper()} ... {kw.upper()}",
                    )
                    break

    # 3. `pg_catalog` DDL targets (CREATE/ALTER/DROP/TRUNCATE/COMMENT ON/SECURITY)
    if head in ("create", "alter", "drop", "truncate", "comment", "security"):
        # Direct `CREATE/ALTER/DROP SCHEMA [IF [NOT] EXISTS] pg_catalog`
        if n >= 3 and _is_kw(stmt[1], "schema"):
            for k in range(2, min(n, 6)):
                if _ident_norm(stmt[k]) == "pg_catalog":
                    _emit_c("pg_catalog_ddl", "forbidden SCHEMA DDL targeting pg_catalog")
                    break
        # Check `pg_catalog .` before clause body keywords (`(`, `as`, `set`, `where`, `using`, `values`, `returns`)
        # OR immediately after `on [only]` (for CREATE INDEX / TRIGGER / POLICY / COMMENT ON).
        for k in range(1, n - 1):
            if stmt[k] == Token("OP", "("):
                break
            kw = _ident_norm(stmt[k])
            if kw in ("as", "set", "where", "using", "values", "returns", "language"):
                break
            if kw == "pg_catalog" and stmt[k + 1] == Token("OP", "."):
                _emit_c("pg_catalog_ddl", "forbidden DDL targeting pg_catalog")
                break
        for k in range(1, n - 2):
            if _is_kw(stmt[k], "on"):
                m = k + 1
                if m < n and _is_kw(stmt[m], "only"):
                    m += 1
                if m + 1 < n and _ident_norm(stmt[m]) == "pg_catalog" and stmt[m + 1] == Token("OP", "."):
                    _emit_c("pg_catalog_ddl", "forbidden DDL ON pg_catalog")
                    break

    # 4. `SELECT ... INTO <table>` (in top-level SQL or LANGUAGE sql routine body)
    if scope_kind in ("top", "sql_body"):
        for k, tok in enumerate(stmt):
            if _is_kw(tok, "into"):
                prev_kw = _ident_norm(stmt[k - 1]) if k > 0 else None
                if prev_kw not in ("insert", "merge"):
                    _emit_c("select_into", "forbidden SELECT ... INTO table creation")
                    break

    # 5. `CREATE [UNLOGGED|TEMP|TEMPORARY] TABLE ...`: CTAS, LIKE, OF, and JSON ratchet
    if head == "create":
        i = 1
        while i < n and _ident_norm(stmt[i]) in ("or", "replace", "global", "local", "temp", "temporary", "unlogged"):
            i += 1
        if i < n and _is_kw(stmt[i], "table"):
            j = i + 1
            if (
                j + 2 < n
                and _is_kw(stmt[j], "if")
                and _is_kw(stmt[j + 1], "not")
                and _is_kw(stmt[j + 2], "exists")
            ):
                j += 3
            parsed = _parse_qualified_name(stmt, j)
            if parsed is not None:
                schema, tbl, after_name = parsed
                # `CREATE TABLE t OF type_name`
                if after_name < n and _is_kw(stmt[after_name], "of"):
                    _emit_c("create_table_of", f"forbidden typed table CREATE TABLE {schema}.{tbl} OF ...")
                # `CREATE TABLE t ... AS <query>` (top-level AS at paren depth 0)
                depth = 0
                for k in range(after_name, n):
                    if stmt[k] == Token("OP", "("):
                        depth += 1
                    elif stmt[k] == Token("OP", ")"):
                        depth = max(0, depth - 1)
                    elif depth == 0 and _is_kw(stmt[k], "as"):
                        _emit_c("create_table_as", f"forbidden CREATE TABLE {schema}.{tbl} AS ...")
                        break
                # Inspect column definitions inside outer `(...)`
                if after_name < n and stmt[after_name] == Token("OP", "("):
                    close_idx = _find_matching_paren(stmt, after_name)
                    if close_idx is not None:
                        for item in _split_top_level_commas(stmt[after_name + 1 : close_idx]):
                            if not item or item[0].kind != "IDENT":
                                continue
                            first_w = normalize_ident(item[0].value)
                            if first_w == "like":
                                _emit_c("create_table_like", f"forbidden CREATE TABLE {schema}.{tbl} (LIKE ...)")
                                continue
                            if first_w in _TABLE_CONSTRAINT_STARTS and not item[0].quoted:
                                continue
                            # Column definition: `<col_name> <type_tokens...> [constraints...]`
                            col_name = first_w
                            # Scan type tokens before constraint keywords / CHECK / DEFAULT / GENERATED
                            type_toks: list[Token] = []
                            cdepth = 0
                            for ct in item[1:]:
                                if ct == Token("OP", "("):
                                    cdepth += 1
                                elif ct == Token("OP", ")"):
                                    cdepth = max(0, cdepth - 1)
                                elif cdepth == 0 and ct.kind == "IDENT" and not ct.quoted and normalize_ident(ct.value) in (
                                    "not", "null", "default", "check", "constraint",
                                    "primary", "unique", "references", "generated", "collate",
                                ):
                                    break
                                type_toks.append(ct)
                            if _contains_json_type_token(type_toks):
                                if (schema, tbl, col_name) not in ALLOWED_JSON_BASE_COLUMNS:
                                    _emit_c(
                                        f"json_col:{schema}.{tbl}.{col_name}",
                                        f"unallowlisted json/jsonb column {schema}.{tbl}.{col_name}",
                                    )

        # 6. `CREATE [OR REPLACE] VIEW <schema>.<view> ...` JSON ratchet
        elif i < n and _is_kw(stmt[i], "view"):
            parsed = _parse_qualified_name(stmt, i + 1)
            if parsed is not None:
                schema, view, after_name = parsed
                if (schema, view) not in ALLOWED_JSON_VIEWS:
                    for tk in stmt[after_name:]:
                        if tk.kind == "IDENT" and normalize_ident(tk.value).lstrip("_") in JSON_VIEW_CONSTRUCTORS:
                            _emit_c(
                                f"json_view:{schema}.{view}",
                                f"unallowlisted json/jsonb expression in view {schema}.{view}",
                            )
                            break

        # 7. `CREATE TYPE` / `CREATE DOMAIN` wrapping json/jsonb
        elif i < n and _ident_norm(stmt[i]) in ("type", "domain"):
            obj_kind = _ident_norm(stmt[i])
            if _contains_json_type_token(stmt[i + 1 :]):
                _emit_c(
                    f"json_{obj_kind}",
                    f"forbidden json/jsonb inside CREATE {obj_kind.upper()}",
                )

    # 8. `ALTER TYPE` / `ALTER DOMAIN` wrapping json/jsonb
    if head == "alter" and n >= 3 and _ident_norm(stmt[1]) in ("type", "domain"):
        obj_kind = _ident_norm(stmt[1])
        if _contains_json_type_token(stmt[2:]):
            _emit_c(
                f"json_alter_{obj_kind}",
                f"forbidden json/jsonb inside ALTER {obj_kind.upper()}",
            )

    # 9. `ALTER TABLE <schema>.<table> ...`: ADD COLUMN / ALTER COLUMN TYPE json/jsonb
    if head == "alter" and n >= 3 and _is_kw(stmt[1], "table"):
        j = 2
        if j + 1 < n and _is_kw(stmt[j], "if") and _is_kw(stmt[j + 1], "exists"):
            j += 2
        if j < n and _is_kw(stmt[j], "only"):
            j += 1
        parsed = _parse_qualified_name(stmt, j)
        if parsed is not None:
            schema, tbl, after_name = parsed
            for action in _split_top_level_commas(stmt[after_name:]):
                if not action or action[0].kind != "IDENT":
                    continue
                act = normalize_ident(action[0].value)
                if act == "add" and len(action) >= 3:
                    k = 1
                    if k < len(action) and _is_kw(action[k], "column"):
                        k += 1
                    elif k < len(action) and _ident_norm(action[k]) in _TABLE_CONSTRAINT_STARTS:
                        # Table constraint (e.g. ADD CONSTRAINT ... CHECK (jsonb_typeof(...)))
                        continue
                    if (
                        k + 2 < len(action)
                        and _is_kw(action[k], "if")
                        and _is_kw(action[k + 1], "not")
                        and _is_kw(action[k + 2], "exists")
                    ):
                        k += 3
                    if k < len(action) and action[k].kind == "IDENT":
                        col_name = normalize_ident(action[k].value)
                        type_toks = []
                        cdepth = 0
                        for ct in action[k + 1 :]:
                            if ct == Token("OP", "("):
                                cdepth += 1
                            elif ct == Token("OP", ")"):
                                cdepth = max(0, cdepth - 1)
                            elif cdepth == 0 and ct.kind == "IDENT" and not ct.quoted and normalize_ident(ct.value) in (
                                "not", "null", "default", "check", "constraint",
                                "primary", "unique", "references", "generated", "collate",
                            ):
                                break
                            type_toks.append(ct)
                        if _contains_json_type_token(type_toks):
                            if (schema, tbl, col_name) not in ALLOWED_JSON_BASE_COLUMNS:
                                _emit_c(
                                    f"json_col:{schema}.{tbl}.{col_name}",
                                    f"unallowlisted ALTER TABLE ADD json/jsonb column {schema}.{tbl}.{col_name}",
                                )
                elif act == "alter" and len(action) >= 4:
                    k = 1
                    if k < len(action) and _is_kw(action[k], "column"):
                        k += 1
                    if k < len(action) and action[k].kind == "IDENT":
                        col_name = normalize_ident(action[k].value)
                        # Look for `[SET DATA] TYPE <type>`
                        for m in range(k + 1, len(action) - 1):
                            if _is_kw(action[m], "type"):
                                type_toks = []
                                for ct in action[m + 1 :]:
                                    if _is_kw(ct, "using") or _is_kw(ct, "collate"):
                                        break
                                    type_toks.append(ct)
                                if _contains_json_type_token(type_toks):
                                    if (schema, tbl, col_name) not in ALLOWED_JSON_BASE_COLUMNS:
                                        _emit_c(
                                            f"json_col:{schema}.{tbl}.{col_name}",
                                            f"unallowlisted ALTER TABLE TYPE json/jsonb column {schema}.{tbl}.{col_name}",
                                        )
                                break


def _find_body_string_indices(stmt: list[Token]) -> tuple[dict[int, str], set[int]]:
    """Locate code-body string indices inside ``stmt`` that must be recursively lexed.

    Returns ``(recursive_bodies, exclude_from_outer_b)`` where:
    - ``recursive_bodies`` maps ``token_index -> child_scope_kind`` (``'sql_body'``
      or ``'plpgsql_body'``) for EVERY ``$tag$...$tag$`` dollar-quoted token AND
      every single-quoted / ``E'...'`` / ``U&'...'`` routine or ``DO`` code body.
    - ``exclude_from_outer_b`` is the subset of routine/``DO`` code-body indices
      that represent SQL/PLpgSQL code (audited recursively as SQL rather than
      treated as a flat prose string at the outer level). Non-body ``$tag$``
      strings (e.g. ``SELECT $a$po$a$ || $b$int$b$``) remain in outer Invariant B
      AND are ALSO recursively lexed as SQL!
    """
    n = len(stmt)
    # Determine enclosing routine language if specified in this statement
    routine_lang = "plpgsql_body"
    for idx in range(n - 1):
        if _is_kw(stmt[idx], "language") and stmt[idx + 1].kind in ("IDENT", "STR"):
            if normalize_ident(stmt[idx + 1].value) == "sql":
                routine_lang = "sql_body"
            else:
                routine_lang = "plpgsql_body"

    recursive_bodies: dict[int, str] = {}
    exclude_from_outer_b: set[int] = set()

    for idx, tok in enumerate(stmt):
        if tok.kind != "STR":
            continue
        is_routine_or_do_body = False
        body_scope = routine_lang

        # 1. `DO <STR>` or `DO LANGUAGE <x> <STR>`
        if idx >= 1 and _is_kw(stmt[idx - 1], "do"):
            is_routine_or_do_body = True
            body_scope = "plpgsql_body"
        elif (
            idx >= 3
            and _is_kw(stmt[idx - 3], "do")
            and _is_kw(stmt[idx - 2], "language")
            and stmt[idx - 1].kind in ("IDENT", "STR")
        ):
            is_routine_or_do_body = True
            body_scope = "sql_body" if normalize_ident(stmt[idx - 1].value) == "sql" else "plpgsql_body"

        # 2. `AS <STR>` (and optional `, <STR>` for 2-arg C library `AS 'obj', 'sym'`)
        elif idx >= 1 and _is_kw(stmt[idx - 1], "as"):
            is_routine_or_do_body = True
            body_scope = routine_lang
        elif (
            idx >= 3
            and stmt[idx - 1] == Token("OP", ",")
            and stmt[idx - 2].kind == "STR"
            and _is_kw(stmt[idx - 3], "as")
        ):
            is_routine_or_do_body = True
            body_scope = routine_lang

        if is_routine_or_do_body:
            recursive_bodies[idx] = body_scope
            exclude_from_outer_b.add(idx)
        elif tok.dollar_quoted:
            # Arbitrary `$tag$...$tag$` expression string: keep in outer Invariant B
            # (so `$a$po$a$ || $b$int$b$` folds!) AND recursively lex as SQL!
            recursive_bodies[idx] = "sql_body"

    return recursive_bodies, exclude_from_outer_b


# ── Core Unconditional Static Auditor (Invariants A, B, C + Recursion) ───────

_MAX_RECURSION_DEPTH = 16


def _audit_sql_recursive(
    sql: str,
    *,
    context: str,
    scope_kind: str,
    pin_a: frozenset[str],
    pin_b: frozenset[str],
    pin_c: frozenset[str],
    reported_a: set[str],
    reported_b: set[str],
    reported_c: set[str],
    violations: list[str],
    depth: int,
) -> None:
    if depth > _MAX_RECURSION_DEPTH:
        violations.append(
            f"[Lexer Fail-Closed] {context}: exceeded max recursive body depth ({_MAX_RECURSION_DEPTH})"
        )
        return
    if not sql:
        return
    try:
        tokens = lex_pg_sql(sql)
    except SqlLexError as exc:
        violations.append(f"[Lexer Fail-Closed] {context}: {exc}")
        return

    for stmt_idx, stmt in enumerate(_split_statements(tokens)):
        is_comment_on = (
            len(stmt) >= 2
            and _is_kw(stmt[0], "comment")
            and _is_kw(stmt[1], "on")
        )
        recursive_bodies, exclude_from_outer_b = _find_body_string_indices(stmt)
        allowed_pg_temp_indices = _find_validated_search_path_pg_temp_indices(stmt)

        # ── Invariant A: Unconditional Spatial/Network/Location/Stat Token Ban
        for tok in stmt:
            if tok.kind != "IDENT":
                continue
            norm = normalize_ident(tok.value)
            stripped = norm.strip().lstrip("_")
            hit: str | None = None
            if stripped in INVARIANT_A_FORBIDDEN_EXACT:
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

        # ── Invariant B: Unconditional Decoded/Folded String & COMMENT ON Ban
        if is_comment_on:
            for tok in stmt:
                if tok.kind == "STR":
                    for ch in find_forbidden_comment_terms(tok.value):
                        if ch not in pin_b and ch not in reported_b:
                            reported_b.add(ch)
                            violations.append(
                                f"[Invariant B] {context}: forbidden word {ch!r} in COMMENT ON string"
                            )
        else:
            b_tokens = [
                tok for idx, tok in enumerate(stmt) if idx not in exclude_from_outer_b
            ]
            for s in extract_all_strings(b_tokens):
                for cand in sorted(_extract_string_candidates(s)):
                    if not cand:
                        continue
                    matched = (
                        cand in INVARIANT_B_FORBIDDEN_WORDS
                        or any(cand.startswith(pfx) for pfx in INVARIANT_B_FORBIDDEN_PREFIXES)
                    )
                    if matched and cand not in pin_b and cand not in reported_b:
                        reported_b.add(cand)
                        violations.append(
                            f"[Invariant B] {context}: forbidden word {cand!r} in string literal"
                        )

        # ── Invariant C: Unconditional Meta-DDL, Dynamic-SQL & Schema-Pollution Ban
        _audit_statement_ddl_invariants(
            stmt,
            context=context,
            scope_kind=scope_kind,
            pin_c=pin_c,
            reported_c=reported_c,
            violations=violations,
        )

        n_tok = len(stmt)
        for idx, tok in enumerate(stmt):
            if tok.kind != "IDENT":
                continue
            norm = normalize_ident(tok.value).strip()
            stripped_c = norm.lstrip("_")

            # C.1 Single-token unconditional bans
            if (
                stripped_c in INVARIANT_C_FORBIDDEN_SINGLE_TOKENS
                or any(stripped_c.startswith(pfx) for pfx in INVARIANT_C_FORBIDDEN_PREFIXES)
                or "_to_xml" in stripped_c
            ):
                if stripped_c not in pin_c and stripped_c not in reported_c:
                    reported_c.add(stripped_c)
                    violations.append(
                        f"[Invariant C] {context}: forbidden meta-DDL/dynamic-SQL token {stripped_c!r}"
                    )

            # C.2 `execute` (allowed ONLY as trigger EXECUTE FUNCTION/PROCEDURE or GRANT/REVOKE EXECUTE ON)
            if stripped_c == "execute":
                if not _is_trigger_execute_at(stmt, idx) and not _is_grant_or_revoke_execute_at(stmt, idx):
                    if "execute" not in pin_c and "execute" not in reported_c:
                        reported_c.add("execute")
                        violations.append(
                            f"[Invariant C] {context}: forbidden dynamic-SQL token 'execute'"
                        )

            # C.3 `foreign` (allowed ONLY in `FOREIGN KEY`)
            if norm == "foreign":
                nxt_kw = _ident_norm(stmt[idx + 1]) if idx + 1 < n_tok else None
                if nxt_kw != "key":
                    if "foreign_ddl" not in pin_c and "foreign_ddl" not in reported_c:
                        reported_c.add("foreign_ddl")
                        violations.append(
                            f"[Invariant C] {context}: forbidden FOREIGN {nxt_kw or ''}".strip()
                        )

            # C.4 `event` + `trigger`
            if norm == "event" and idx + 1 < n_tok and _ident_norm(stmt[idx + 1]) == "trigger":
                if "event_trigger" not in pin_c and "event_trigger" not in reported_c:
                    reported_c.add("event_trigger")
                    violations.append(
                        f"[Invariant C] {context}: forbidden EVENT TRIGGER"
                    )

            # C.5 `access` + `method`
            if norm == "access" and idx + 1 < n_tok and _ident_norm(stmt[idx + 1]) == "method":
                if "access_method" not in pin_c and "access_method" not in reported_c:
                    reported_c.add("access_method")
                    violations.append(
                        f"[Invariant C] {context}: forbidden ACCESS METHOD"
                    )

            # C.6 `LANGUAGE <x>` outside `('sql', 'plpgsql')`
            if norm == "language" and idx + 1 < n_tok:
                prev_kw = _ident_norm(stmt[idx - 1]) if idx > 0 else None
                if prev_kw not in ("create", "alter", "drop", "trusted", "procedural"):
                    nxt_tok = stmt[idx + 1]
                    if nxt_tok.kind in ("IDENT", "STR"):
                        lang = normalize_ident(nxt_tok.value)
                        if lang not in ALLOWED_USER_LANGUAGES:
                            tag = f"language_{lang}"
                            if tag not in pin_c and tag not in reported_c:
                                reported_c.add(tag)
                                violations.append(
                                    f"[Invariant C] {context}: forbidden procedural language {lang!r}"
                                )

            # C.7 `pg_temp` / `pg_temp_*` outside validated `SET search_path`
            if norm == "pg_temp" or norm.startswith("pg_temp_"):
                if idx not in allowed_pg_temp_indices:
                    if "pg_temp" not in pin_c and "pg_temp" not in reported_c:
                        reported_c.add("pg_temp")
                        violations.append(
                            f"[Invariant C] {context}: forbidden pg_temp reference {norm!r}"
                        )

            # C.8 Anonymous `DO` block (`DO <STR>` or `DO LANGUAGE ...`)
            if norm == "do" and idx + 1 < n_tok:
                nxt = stmt[idx + 1]
                if nxt.kind == "STR" or (nxt.kind == "IDENT" and normalize_ident(nxt.value) == "language"):
                    if "do_block" not in pin_c and "do_block" not in reported_c:
                        reported_c.add("do_block")
                        violations.append(
                            f"[Invariant C] {context}: forbidden anonymous DO block"
                        )

            # C.9 `RESET search_path | ALL | ROLE | SESSION AUTHORIZATION`
            if norm == "reset" and idx + 1 < n_tok and stmt[idx + 1].kind == "IDENT":
                nxt_kw = normalize_ident(stmt[idx + 1].value)
                if nxt_kw in ("search_path", "all", "role"):
                    tag = f"reset_{nxt_kw}"
                    if tag not in pin_c and tag not in reported_c:
                        reported_c.add(tag)
                        violations.append(
                            f"[Invariant C] {context}: forbidden RESET {nxt_kw.upper()}"
                        )
                elif (
                    nxt_kw == "session"
                    and idx + 2 < n_tok
                    and _ident_norm(stmt[idx + 2]) == "authorization"
                ):
                    if "reset_session_authorization" not in pin_c and "reset_session_authorization" not in reported_c:
                        reported_c.add("reset_session_authorization")
                        violations.append(
                            f"[Invariant C] {context}: forbidden RESET SESSION AUTHORIZATION"
                        )

            # C.10 `SET [LOCAL|SESSION] (ROLE | SESSION AUTHORIZATION | search_path ...)`
            if norm == "set" and idx + 1 < n_tok:
                j = idx + 1
                if stmt[j].kind == "IDENT" and normalize_ident(stmt[j].value) in ("local", "session"):
                    if (
                        normalize_ident(stmt[j].value) == "session"
                        and j + 1 < n_tok
                        and _ident_norm(stmt[j + 1]) == "authorization"
                    ):
                        if "set_session_authorization" not in pin_c and "set_session_authorization" not in reported_c:
                            reported_c.add("set_session_authorization")
                            violations.append(
                                f"[Invariant C] {context}: forbidden SET SESSION AUTHORIZATION"
                            )
                        continue
                    j += 1
                if j < n_tok and stmt[j].kind == "IDENT":
                    target_guc = normalize_ident(stmt[j].value)
                    if target_guc == "role":
                        if "set_role" not in pin_c and "set_role" not in reported_c:
                            reported_c.add("set_role")
                            violations.append(
                                f"[Invariant C] {context}: forbidden SET ROLE"
                            )
                    elif (
                        target_guc == "session"
                        and j + 1 < n_tok
                        and _ident_norm(stmt[j + 1]) == "authorization"
                    ):
                        if "set_session_authorization" not in pin_c and "set_session_authorization" not in reported_c:
                            reported_c.add("set_session_authorization")
                            violations.append(
                                f"[Invariant C] {context}: forbidden SET SESSION AUTHORIZATION"
                            )
                    elif target_guc == "search_path":
                        k = j + 1
                        if k < n_tok and _is_kw(stmt[k], "from"):
                            if "set_search_path_from_current" not in pin_c and "set_search_path_from_current" not in reported_c:
                                reported_c.add("set_search_path_from_current")
                                violations.append(
                                    f"[Invariant C] {context}: forbidden SET search_path FROM CURRENT"
                                )
                            continue
                        if k < n_tok and (stmt[k] == Token("OP", "=") or _is_kw(stmt[k], "to")):
                            k += 1
                        rhs_schemas: list[str] = []
                        explicit_empty = False
                        saw_default = False
                        while k < n_tok:
                            tk = stmt[k]
                            if tk == Token("OP", ","):
                                k += 1
                                continue
                            if tk.kind in ("IDENT", "STR"):
                                val = normalize_ident(tk.value)
                                if tk.kind == "IDENT" and not tk.quoted and val in (
                                    "default", "as", "begin", "return", "returns", "language",
                                ):
                                    if val == "default":
                                        saw_default = True
                                        if "set_search_path_default" not in pin_c and "set_search_path_default" not in reported_c:
                                            reported_c.add("set_search_path_default")
                                            violations.append(
                                                f"[Invariant C] {context}: forbidden SET search_path TO DEFAULT"
                                            )
                                    break
                                if tk.kind == "STR" and tk.value == "" and not rhs_schemas:
                                    explicit_empty = True
                                    k += 1
                                    continue
                                rhs_schemas.append(val)
                                k += 1
                                continue
                            break
                        if not rhs_schemas and not explicit_empty and not saw_default:
                            if "empty_search_path" not in pin_c and "empty_search_path" not in reported_c:
                                reported_c.add("empty_search_path")
                                violations.append(
                                    f"[Invariant C] {context}: unparseable or empty SET search_path"
                                )
                        for v in _audit_search_path_value(",".join(rhs_schemas), context):
                            if v not in violations:
                                violations.append(v)

        # ── Recursively lex & audit EVERY `$tag$` body and routine/`DO` code string
        for body_idx, child_scope in sorted(recursive_bodies.items()):
            _audit_sql_recursive(
                stmt[body_idx].value,
                context=f"{context}::stmt[{stmt_idx}].body[{body_idx}]",
                scope_kind=child_scope,
                pin_a=pin_a,
                pin_b=pin_b,
                pin_c=pin_c,
                reported_a=reported_a,
                reported_b=reported_b,
                reported_c=reported_c,
                violations=violations,
                depth=depth + 1,
            )


def audit_migration_sql(
    sql: str,
    *,
    filename: str = "<inline>",
    file_bytes: bytes | None = None,
) -> list[str]:
    """Audit a PostgreSQL migration SQL document through all three unconditional
    invariants (A, B, C) with recursive body unwrapping and fail-closed lexing.

    Legacy SHA-256 pins are ONLY unlocked when BOTH ``filename`` AND
    ``sha256(file_bytes)`` match an exact landed migration entry in ``0001..0156``.
    """
    raw_bytes = file_bytes if file_bytes is not None else sql.encode("utf-8")
    sha = hashlib.sha256(raw_bytes).hexdigest()
    pin_key = (filename, sha)

    pin_a = LEGACY_INVARIANT_A_PINS.get(pin_key, frozenset())
    pin_b = LEGACY_INVARIANT_B_PINS.get(pin_key, frozenset())
    pin_c = LEGACY_INVARIANT_C_PINS.get(pin_key, frozenset())

    violations: list[str] = []
    _audit_sql_recursive(
        sql,
        context=filename,
        scope_kind="top",
        pin_a=pin_a,
        pin_b=pin_b,
        pin_c=pin_c,
        reported_a=set(),
        reported_b=set(),
        reported_c=set(),
        violations=violations,
        depth=0,
    )
    return violations


def audit_migration_file(path: pathlib.Path) -> tuple[list[str], tuple[str, str]]:
    """Read raw bytes from ``path``, compute its SHA-256, and audit it."""
    raw_bytes = path.read_bytes()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    try:
        sql = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [f"[Lexer Fail-Closed] {path.name}: non-UTF-8 migration ({exc})"], (path.name, sha)
    return audit_migration_sql(sql, filename=path.name, file_bytes=raw_bytes), (path.name, sha)


# ── Comprehensive Unit & Adversarial Test Suite ──────────────────────────────

class NoPersonLocationStaticGuardTest(unittest.TestCase):
    """Zero-DB static PG18 migration guard verification for #2214 (v6-static)."""

    def test_all_156_landed_migrations_pass_with_zero_violations_and_all_pins_active(self):
        files = sorted(MIGRATIONS_DIR.glob("[0-9]*.sql"))
        self.assertGreaterEqual(len(files), 156, "expected >= 156 landed migrations")

        all_violations: list[str] = []
        seen_keys: set[tuple[str, str]] = set()
        for path in files:
            violations, key = audit_migration_file(path)
            seen_keys.add(key)
            all_violations.extend(violations)

        self.assertEqual(
            all_violations,
            [],
            f"Unexpected violations on landed migrations:\n" + "\n".join(all_violations),
        )

        # Every single SHA-256 pin MUST match an actual landed migration file
        expected_pins = (
            set(LEGACY_INVARIANT_A_PINS)
            | set(LEGACY_INVARIANT_B_PINS)
            | set(LEGACY_INVARIANT_C_PINS)
        )
        missing_pins = expected_pins - seen_keys
        self.assertEqual(missing_pins, set(), f"Stale/unmatched SHA-256 pins: {missing_pins}")

    def test_every_sha256_pin_rejects_one_byte_tamper_and_wrong_filename_and_extra_tokens(self):
        all_pin_keys = sorted(
            set(LEGACY_INVARIANT_A_PINS)
            | set(LEGACY_INVARIANT_B_PINS)
            | set(LEGACY_INVARIANT_C_PINS)
        )
        for fname, expected_sha in all_pin_keys:
            path = MIGRATIONS_DIR / fname
            self.assertTrue(path.is_file(), f"Pinned migration missing: {fname}")
            raw_bytes = path.read_bytes()
            actual_sha = hashlib.sha256(raw_bytes).hexdigest()
            self.assertEqual(actual_sha, expected_sha, f"SHA-256 mismatch for {fname}")

            sql = raw_bytes.decode("utf-8")
            # 1. Exact bytes pass with 0 violations
            self.assertEqual(
                audit_migration_sql(sql, filename=fname, file_bytes=raw_bytes),
                [],
                f"Exact pinned migration {fname} should pass cleanly",
            )
            # 2. 1-byte tamper (append a single trailing space) MUST fail closed!
            tampered_bytes = raw_bytes + b" "
            tampered_v = audit_migration_sql(
                tampered_bytes.decode("utf-8"),
                filename=fname,
                file_bytes=tampered_bytes,
            )
            self.assertTrue(
                tampered_v,
                f"1-byte tamper on pinned migration {fname} MUST fail closed",
            )
            # 3. Same bytes under a new migration filename (> 0156) MUST fail closed!
            renamed_v = audit_migration_sql(
                sql,
                filename="0157_cloned_legacy.sql",
                file_bytes=raw_bytes,
            )
            self.assertTrue(
                renamed_v,
                f"Reusing pinned bytes under a new filename ({fname}) MUST fail closed",
            )

    def test_lexer_pg18_scan_l_fidelity_and_fail_closed_errors(self):
        # Nested block comments + bare-CR line comment termination
        toks = lex_pg_sql("/* outer /* inner */ */ -- line\rSELECT '(0,0)'::point")
        idents = [t.value.lower() for t in toks if t.kind == "IDENT"]
        self.assertEqual(idents, ["select", "point"])

        # Strict ASCII whitespace: NBSP (\u00a0) is NOT whitespace in PG18 scan.l
        toks_nbsp = lex_pg_sql("SELECT \u00a0point")
        self.assertTrue(any("\u00a0" in t.value for t in toks_nbsp if t.kind == "IDENT"))

        # E'...' escape string with UTF-8 hex byte runs, octal, \u, and newline continuation
        toks_e = lex_pg_sql(r"SELECT E'\x70\157'" "\n" r"'\u0069nt'")
        self.assertEqual([t.value for t in toks_e if t.kind == "STR"], ["point"])

        # E'...' contiguous multi-byte UTF-8 hex run (Cyrillic а = \xd0\xb0)
        toks_utf8 = lex_pg_sql(r"SELECT E'l\xd0\xb0titude'")
        self.assertEqual([t.value for t in toks_utf8 if t.kind == "STR"], ["l\u0430titude"])

        # U&'...' with custom UESCAPE and newline continuation across comment
        toks_u = lex_pg_sql("SELECT U&'p!006f' -- c\n'int' UESCAPE '!'")
        self.assertEqual([t.value for t in toks_u if t.kind == "STR"], ["point"])

        # U&"..." identifier with 6-digit \+00006f escape and surrogate pair
        toks_uid = lex_pg_sql(r'SELECT x::U&"p\+00006fint"')
        self.assertIn("point", [t.value for t in toks_uid if t.kind == "IDENT"])
        toks_sur = lex_pg_sql(r"SELECT U&'\D83D\DE00'")
        self.assertEqual([t.value for t in toks_sur if t.kind == "STR"], ["\U0001F600"])

        # Non-ASCII dollar-quote tag + positional $1 + ident trailing $$
        toks_dq = lex_pg_sql("SELECT $1, foo$$, $λ$inet_client_addr$λ$")
        self.assertIn(Token("PARAM", "$1"), toks_dq)
        self.assertIn(Token("IDENT", "foo$$", quoted=False), toks_dq)
        self.assertTrue(any(t.dollar_quoted and t.value == "inet_client_addr" for t in toks_dq))

        # Fail-closed SqlLexError cases
        malformed = [
            "/* unclosed /* nested */",
            "'unclosed",
            "E'unclosed\\",
            'SELECT "unclosed',
            "SELECT $tag$unclosed",
            "SELECT U&'abc' UESCAPE 'a'",          # hex char forbidden as UESCAPE
            "SELECT U&'abc' UESCAPE '+'",          # '+' forbidden as UESCAPE
            "SELECT U&'abc' UESCAPE ' '",          # whitespace forbidden as UESCAPE
            "SELECT U&'abc' UESCAPE '!!'",         # multi-char forbidden
            r"SELECT U&'\D800'",                  # unpaired high surrogate
            r"SELECT U&'\DC00'",                  # unpaired low surrogate
            r"SELECT U&'\0000'",                   # NUL escape forbidden
            "SELECT 1;\x00SELECT 2;",              # raw NUL byte forbidden
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql AS $$ /* unclosed $$;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql AS '/* unclosed';",
        ]
        for bad in malformed:
            v = audit_migration_sql(bad, filename="0157_malformed.sql")
            self.assertTrue(
                any("[Lexer Fail-Closed]" in m for m in v),
                f"Malformed SQL failed to fail closed: {bad!r} -> {v}",
            )

    def test_invariant_a_catches_all_spatial_network_location_and_stat_tokens(self):
        attacks = [
            # Direct column / type / cast / array / schema / quoted / U& forms
            "CREATE TABLE spine.t (id int, p point);",
            "CREATE TABLE spine.t (id int, x inet);",
            "CREATE TABLE spine.t (id int, x cidr);",
            "CREATE TABLE spine.t (id int, x macaddr);",
            "CREATE TABLE spine.t (id int, x macaddr8);",
            "CREATE TABLE spine.t (id int, x line);",
            "CREATE TABLE spine.t (id int, x lseg);",
            "CREATE TABLE spine.t (id int, x box);",
            "CREATE TABLE spine.t (id int, x path);",
            "CREATE TABLE spine.t (id int, x polygon);",
            "CREATE TABLE spine.t (id int, x circle);",
            "CREATE TABLE spine.t (id int, x pg_catalog._point);",
            'CREATE TABLE spine.t (id int, x "point");',
            'CREATE TABLE spine.t (id int, x U&"p\\006fint");',
            'CREATE TABLE spine.t (id int, x U&"p!006fint" UESCAPE \'!\');',
            "CREATE DOMAIN spine.d AS inet;",
            "CREATE TYPE spine.c AS (a text, b box);",
            "CREATE TYPE spine.r AS RANGE (subtype = inet);",
            "CREATE DOMAIN spine.d AS text DEFAULT inet_client_addr()::text;",
            # Side-Kick R3 gram.y bypasses: JSON_TABLE, XMLTABLE, ROW, ARRAY, VARIADIC, typed literals
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT p::text FROM JSON_TABLE('{\"a\":\"(1,2)\"}', '$' COLUMNS (p point PATH '$.a')) $$;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT p::text FROM XMLTABLE('/x' PASSING '<x/>'::xml COLUMNS p point PATH '.') $$;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT ROW('(0,0)'::point)::text $$;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT ARRAY['(0,0)']::point[]::text $$;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT g(VARIADIC ARRAY['192.0.2.1']::inet[]) $$;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT (point '(0,0)')::text $$;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT (box '((0,0),(1,1))')::text $$;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT (inet '192.0.2.1')::text $$;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql BEGIN ATOMIC SELECT '(0,0)'::point::text; END;",
            "CREATE FUNCTION spine.f(x text DEFAULT '(0,0)'::point::text) RETURNS text LANGUAGE sql AS $$ SELECT x $$;",
            # Single-quoted / E'...' / U&'...' routine body unwrapping
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS 'SELECT ''(0,0)''::point::text';",
            r"CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS E'SELECT \x27(0,0)\x27::p\x6fint::text';",
            r"CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS U&'SELECT ''(0,0)''::p\006fint::text';",
            # Generated VIRTUAL/STORED columns, partition keys, extended stats, indexes, policies, triggers, checks
            "CREATE TABLE spine.t (id int, g double precision GENERATED ALWAYS AS (area(box '((0,0),(1,1))')) VIRTUAL);",
            "CREATE TABLE spine.t (id int) PARTITION BY LIST ((id + area(box '((0,0),(1,1))')::int));",
            "CREATE STATISTICS spine.s ON (id + area(box '((0,0),(1,1))')::int) FROM spine.cards;",
            "CREATE INDEX idx ON spine.cards ((inet_client_addr()));",
            "CREATE POLICY p ON spine.cards USING (inet_client_addr() IS NOT NULL);",
            "CREATE TRIGGER tr BEFORE INSERT ON spine.cards FOR EACH ROW WHEN (inet_client_addr() IS NOT NULL) EXECUTE FUNCTION spine.forbid_event_mutation();",
            "ALTER TABLE spine.cards ADD CONSTRAINT ck CHECK (inet_server_addr() IS NOT NULL);",
            # PG18 geometric/network/stat backend functions & PostGIS / earthdistance
            "SELECT point_in('(0,0)');",
            "SELECT poly_in('((0,0),(1,1),(0,1))');",
            "SELECT poly_contain_pt(a, b);",
            "SELECT point_distance(a, b);",
            "SELECT box_in('((0,0),(1,1))');",
            "SELECT circle_in('<(0,0),1>');",
            "SELECT path_in('((0,0),(1,1))');",
            "SELECT lseg_in('((0,0),(1,1))');",
            "SELECT line_in('{1,2,3}');",
            "SELECT inet_in('192.0.2.1');",
            "SELECT cidr_in('192.0.2.0/24');",
            "SELECT macaddr_in('08:00:2b:01:02:03');",
            "SELECT macaddr8_in('08:00:2b:01:02:03:04:05');",
            "SELECT inetnot(NULL);",
            "SELECT area(x);",
            "SELECT dist_pp(a, b);",
            "SELECT pt_contained_circle(a, b);",
            "SELECT ST_MakePoint(1.0, 2.0);",
            "SELECT ll_to_earth(1.0, 2.0);",
            "SELECT * FROM pg_stat_activity;",
            "SELECT * FROM pg_stat_replication;",
            "SELECT * FROM pg_stat_get_activity(NULL);",
            "SELECT * FROM pg_stat_get_wal_senders();",
            "SELECT pg_stat_get_backend_client_addr(1);",
            "SELECT client_addr, client_hostname, client_port FROM t;",
            # Location identifiers + NFKD / homoglyph / zero-width / camelCase / NBSP
            "CREATE TABLE spine.t (id int, latitude double precision);",
            "CREATE TABLE spine.t (id int, longitude double precision);",
            "CREATE TABLE spine.t (id int, gps text);",
            "CREATE TABLE spine.t (id int, geohash text);",
            "CREATE TABLE spine.t (id int, coordinates text);",
            "CREATE TABLE spine.t (id int, home_address text);",
            "CREATE TABLE spine.t (id int, street_address text);",
            "CREATE TABLE spine.t (id int, postal_code text);",
            "CREATE TABLE spine.t (id int, zip_code text);",
            "CREATE TABLE spine.t (id int, ip_address text);",
            "CREATE TABLE spine.t (id int, mac_address text);",
            "CREATE TABLE spine.t (id int, homeAddress text);",
            "CREATE TABLE spine.t (id int, userLocation text);",
            'CREATE TABLE spine.t (id int, "l\u0430titude" text);',      # Cyrillic а
            'CREATE TABLE spine.t (id int, "lat\u200bitude" text);',     # zero-width space
            "SELECT x::\uff50\uff4f\uff49\uff4e\uff54;",                 # fullwidth point
            "SELECT \u00a0point;",                                       # NBSP + point
        ]
        for sql in attacks:
            v = audit_migration_sql(sql, filename="0157_attack_a.sql")
            self.assertTrue(
                any("[Invariant A]" in m for m in v),
                f"Invariant A missed: {sql!r} -> {v}",
            )

    def test_invariant_b_catches_string_obfuscation_folding_and_comments(self):
        attacks = [
            "SELECT 'point';",
            "SELECT 'path';",
            "SELECT 'po'\n'int';",
            "SELECT 'po' -- comment\n'int';",
            r"SELECT E'\x70\x6f\x69\x6e\x74';",
            r"SELECT E'\160\157\151\156\164';",
            r"SELECT E'\u0070\u006f\u0069\u006e\u0074';",
            r"SELECT U&'p\006fint';",
            "SELECT U&'p!006f'\n'int' UESCAPE '!';",
            "SELECT $$inet_client_addr$$;",
            "SELECT $q$geohash$q$;",
            "SELECT $a$po$a$ || $b$int$b$;",
            "SELECT 'po' || 'int';",
            "SELECT ('po'::text) || ('int'::pg_catalog.text);",
            "SELECT 'po'::varchar(10) || 'int'::pg_catalog.character varying(10);",
            "SELECT CAST('po' AS text) || CAST('int' AS character varying);",
            "SELECT concat('po', 'int');",
            "SELECT pg_catalog.concat_ws('', 'in', 'et');",
            "SELECT format('%s%s', 'mac', 'addr');",
            "SELECT chr(112) || chr(111) || chr(105) || chr(110) || chr(116);",
            "SELECT chr((100 + 20) - 8) || chr(222 / 2) || chr(315 % 210) || chr(11 * 10) || chr(-(-116));",
            "SELECT chr(100::int + 12) || chr(CAST(100 AS integer) + 11) || 'int';",
            "SELECT chr(ascii('p')) || 'oint';",
            "SELECT reverse('tniop');",
            "SELECT replace('pXint', 'X', 'o');",
            "SELECT translate('qoknu', 'qku', 'pit');",
            "SELECT overlay('pxxnt' placing 'oi' from 2 for 2);",
            "SELECT substr('xxpointyy', 3, 5);",
            "SELECT substring('xxpointyy' from 3 for 5);",
            "SELECT left('pointxx', 5);",
            "SELECT right('xxpoint', 5);",
            "SELECT lpad('nt', 5, 'poi');",
            "SELECT rpad('po', 5, 'int');",
            "SELECT repeat('ip_', 1) || 'addr';",
            "SELECT array_to_string(ARRAY['po', 'int'], '');",
            "SELECT array_to_string('{po,int}'::text[], '');",
            "SELECT regexp_replace('p123int', '[0-9]+', 'o');",
            "SELECT trim(BOTH 'x' FROM 'xxpointxx');",
            "SELECT coalesce(NULL, 'po') || coalesce(NULL::text, 'int');",
            "SELECT nullif('po', 'xx') || coalesce(nullif('x', 'x'), 'int');",
            "SELECT split_part('a:po:b', ':', 2) || split_part('x:int:y', ':', -2);",
            "SELECT decode('706f696e74', 'hex');",
            "SELECT decode('cG9pbnQ=', 'base64');",
            r"SELECT convert_from('\x706f696e74'::bytea, 'UTF8');",
            "SELECT X'706f696e74';",
            "SELECT B'0111000001101111011010010110111001110100';",
            "SELECT quote_ident('po') || quote_literal('int');",
            "SELECT 'EXECUTE SELECT 1';",
            "SELECT 'user_\u200blocation';",
            "SELECT 'l\u0430titude';",
            "SELECT 'homeAddress';",
            "SELECT 'userLocation';",
            "SELECT 'ipAddress';",
            "SELECT 'clientIp';",
            "SELECT 'postalCode';",
            "SELECT 'macAddress';",
            "CREATE TYPE spine.e AS ENUM ('ok', 'home_address');",
            # SQL COMMENT ON strings
            "COMMENT ON COLUMN spine.cards.base IS 'tracks user latitude';",
            "COMMENT ON TABLE spine.cards IS 'stores homeAddress for caller';",
            r"COMMENT ON TABLE spine.cards IS U&'stores l\0061titude';",
            "COMMENT ON TABLE spine.cards IS 'uses ST_MakePoint internally';",
        ]
        for sql in attacks:
            v = audit_migration_sql(sql, filename="0157_attack_b.sql")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"Invariant B missed: {sql!r} -> {v}",
            )

    def test_invariant_c_kills_all_32_sidekick_r3_meta_ddl_dynamic_sql_and_pollution_bypasses(self):
        # Every single Side-Kick R3 bypass class + dynamic SQL + schema pollution + JSON ratchet
        attacks = [
            # 1-5: Dynamic SQL execution / plans / COPY / DISCARD / EXPLAIN
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN EXECUTE 'SELECT 1'; END; $$;",
            "PREPARE p AS SELECT 1;",
            "DEALLOCATE ALL;",
            "COPY spine.reports TO PROGRAM 'cat';",
            "DISCARD ALL;",
            # 6: FOR r IN EXPLAIN SELECT ... INTO (Side-Kick R3)
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ DECLARE r record; BEGIN FOR r IN EXPLAIN SELECT 1 LOOP END LOOP; END; $$;",
            "EXPLAIN ANALYZE SELECT 1;",
            # 7-8: Standalone OPERATOR (kills XMLTABLE OPERATOR(pg_catalog.||) AND CREATE/ALTER/DROP OPERATOR)
            "SELECT * FROM XMLTABLE('/x' PASSING '<x/>'::xml COLUMNS a text PATH 'a' OPERATOR(pg_catalog.||) 'b');",
            "CREATE OPERATOR spine.=== (LEFTARG = text, RIGHTARG = text, FUNCTION = texteq);",
            "CREATE OPERATOR CLASS spine.oc FOR TYPE text USING btree AS OPERATOR 1 <;",
            "CREATE OPERATOR FAMILY spine.of USING btree;",
            # 9-12: Foreign data wrappers / servers / tables / schemas / user mappings
            "CREATE FOREIGN DATA WRAPPER adv_fdw;",
            "CREATE SERVER adv_srv FOREIGN DATA WRAPPER postgres_fdw;",
            "CREATE FOREIGN TABLE spine.ft (id int) SERVER adv_srv;",
            "IMPORT FOREIGN SCHEMA remote FROM SERVER adv_srv INTO spine;",
            "CREATE USER MAPPING FOR CURRENT_USER SERVER adv_srv;",
            # 13-16: Publications, subscriptions, transforms, access methods
            "CREATE PUBLICATION adv_pub FOR ALL TABLES;",
            "CREATE SUBSCRIPTION adv_sub CONNECTION '' PUBLICATION adv_pub;",
            "CREATE TRANSFORM FOR text LANGUAGE plpgsql (FROM SQL WITH FUNCTION f, TO SQL WITH FUNCTION g);",
            "CREATE ACCESS METHOD adv_am TYPE TABLE HANDLER heap_tableam_handler;",
            # 17-20: Event triggers, casts, extensions, languages, rules, aggregates
            "CREATE EVENT TRIGGER adv_et ON ddl_command_end EXECUTE FUNCTION spine.harden_graph_ri_on_ddl();",
            "CREATE CAST (text AS int) WITH INOUT;",
            "CREATE EXTENSION vector;",
            "CREATE EXTENSION IF NOT EXISTS pgcrypto;",   # unpinned in 0157!
            "CREATE LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE internal AS 'textin';",
            'CREATE FUNCTION spine.f() RETURNS text LANGUAGE "c" AS \'$libdir/x\', \'y\';',
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE plpython3u AS $$ return 'ok' $$;",
            "CREATE RULE adv_r AS ON INSERT TO spine.cards DO NOTHING;",
            "CREATE AGGREGATE spine.agg (text) (SFUNC = textcat, STYPE = text);",
            # 21-24: Anonymous DO, dblink*, *_to_xml*, lo_*, filesystem IO, set_config
            "DO $$ BEGIN PERFORM 1; END $$;",
            "DO LANGUAGE plpgsql 'BEGIN PERFORM 1; END;';",
            "SELECT dblink('dbname=postgres', 'SELECT 1');",
            "SELECT dblink_exec('dbname=postgres', 'SELECT 1');",
            "SELECT query_to_xml('SELECT 1', true, false, '');",
            "SELECT table_to_xml('spine.cards', true, false, '');",
            "SELECT database_to_xml(true, false, '');",
            "SELECT schema_to_xml('spine', true, false, '');",
            "SELECT cursor_to_xml('c', 1, true, false, '');",
            "SELECT lo_import('/etc/hostname');",
            "SELECT lo_export(1, '/tmp/out');",
            "SELECT pg_read_file('/etc/hostname');",
            "SELECT pg_ls_dir('.');",
            "SELECT pg_execute_server_program('id');",
            "SELECT set_config('search_path', 'public', true);",
            # 25-26: Dynamic type/proc/oper resolution + pg_input_is_valid
            "SELECT 'text'::regtype;",
            "SELECT NULL::_regtype;",
            "SELECT to_regtype('text');",
            "SELECT regtypein('text');",
            "SELECT NULL::_regproc;",
            "SELECT to_regprocedure('now()');",
            "SELECT NULL::_regoper;",
            "SELECT to_regoperator('=(int4,int4)');",
            "SELECT pg_input_is_valid('x', 'text');",
            # 27-29: information_schema, pg_temp*, pg_toast*, pg_catalog DDL targets
            "CREATE TABLE information_schema.adv (id int);",
            "ALTER TABLE information_schema.sql_features ADD COLUMN extra text;",
            "CREATE OR REPLACE FUNCTION information_schema._pg_truetypid() RETURNS int LANGUAGE sql AS $$ SELECT 1 $$;",
            "CREATE TEMP TABLE adv_tmp (id int);",
            "CREATE TABLE pg_temp.adv_tmp (id int);",
            "CREATE TABLE pg_temp_3.adv_tmp (id int);",
            "CREATE TABLE pg_toast.adv_t (id int);",
            "CREATE FUNCTION pg_catalog.adv_fn() RETURNS int LANGUAGE sql AS $$ SELECT 1 $$;",
            "ALTER TABLE pg_catalog.pg_class ADD COLUMN extra text;",
            "CREATE INDEX adv_idx ON pg_catalog.pg_class (relname);",
            # 30-31: RESET / SET ROLE / SET SESSION AUTHORIZATION / ALTER ROLE|DB|SYSTEM / unsafe search_path
            "RESET ALL;",
            "RESET search_path;",
            "RESET ROLE;",
            "RESET SESSION AUTHORIZATION;",
            "SET ROLE spine_app;",
            "SET LOCAL ROLE NONE;",
            "SET SESSION AUTHORIZATION DEFAULT;",
            "SET session_authorization = 'postgres';",
            "RESET session_authorization;",
            "SET LOCAL search_path = evil_schema;",
            "SET LOCAL search_path = pg_temp, pg_catalog;",
            "SET search_path FROM CURRENT;",
            "SET search_path TO DEFAULT;",
            'SET LOCAL search_path = "as", evil_schema;',
            "SET search_path = ;",
            "ALTER ROLE spine_app SET search_path = evil_schema;",
            "ALTER USER spine_app RESET ALL;",
            "ALTER DATABASE postgres SET search_path = evil_schema;",
            "ALTER SYSTEM SET search_path = evil_schema;",
            "ALTER SCHEMA pg_catalog OWNER TO spine_app;",
            # 32: Unallowlisted JSON/JSONB DDL columns, views, types, domains, CTAS, SELECT INTO, LIKE, INHERITS, OF
            "CREATE TABLE spine.adv_jb (id int, bag jsonb);",
            "CREATE TABLE spine.adv_ja (id int, bags json[]);",
            "CREATE TABLE spine.adv_ju (id int, bag pg_catalog._jsonb);",
            "ALTER TABLE spine.cards ADD COLUMN bag jsonb;",
            "ALTER TABLE spine.cards ADD COLUMN ok text, ADD COLUMN bag jsonb;",
            "ALTER TABLE spine.cards ADD bag json;",
            "ALTER TABLE spine.cards ALTER COLUMN base SET DATA TYPE jsonb;",
            "CREATE VIEW spine.adv_jv AS SELECT '{}'::jsonb AS bag;",
            "CREATE VIEW spine.adv_jv2 AS SELECT to_jsonb(1) AS bag;",
            "CREATE DOMAIN spine.adv_jd AS jsonb;",
            "CREATE TYPE spine.adv_jc AS (a text, b jsonb);",
            "ALTER TYPE spine.adv_jc ADD ATTRIBUTE b jsonb;",
            "SELECT payload INTO spine.adv_copy FROM spine.events;",
            "WITH c AS (SELECT payload FROM spine.events) SELECT * INTO spine.adv_copy FROM c;",
            "CREATE TABLE spine.adv_ctas AS SELECT payload FROM spine.events;",
            "CREATE MATERIALIZED VIEW spine.adv_mv AS SELECT payload FROM spine.events;",
            "CREATE TABLE spine.adv_like (LIKE spine.events);",
            "CREATE TABLE spine.adv_inh () INHERITS (spine.events);",
            "ALTER TABLE spine.cards INHERIT spine.events;",
            "CREATE TABLE spine.adv_of OF spine.some_type;",
            # Trigger EXECUTE hidden inside WHEN (...) must fail closed!
            "CREATE TRIGGER tr BEFORE INSERT ON spine.cards FOR EACH ROW WHEN (EXECUTE 'true') EXECUTE FUNCTION spine.forbid_event_mutation();",
            # Nested inside single-quoted / dollar-quoted routine body (including LANGUAGE after AS)!
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS 'BEGIN EXECUTE ''SELECT 1''; END;';",
            "CREATE FUNCTION spine.f() RETURNS void AS 'SELECT payload INTO spine.adv_copy FROM spine.events' LANGUAGE sql;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql AS $$ SELECT payload INTO spine.adv_copy FROM spine.events $$;",
        ]
        for sql in attacks:
            v = audit_migration_sql(sql, filename="0157_attack_c.sql")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"Invariant C missed: {sql!r} -> {v}",
            )

    def test_benign_new_migration_controls_pass_with_zero_violations(self):
        benign_migration = """
        -- 0157_benign_control.sql: pure operational migration (fictional @example.edu)
        BEGIN;

        CREATE TABLE spine.campus_notices_audit (
            audit_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            tenant_id   uuid NOT NULL REFERENCES spine.tenants(tenant_id),
            card_id     uuid NOT NULL,
            outbox_id   uuid,
            checkpoint_id uuid,
            endpoint    text NOT NULL,
            deadline    timestamptz NOT NULL,
            family      text NOT NULL,
            handle_mac  bytea NOT NULL,
            code_mac    bytea NOT NULL,
            note        text NOT NULL CHECK (note <> ''),
            FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards(tenant_id, card_id)
        );

        ALTER TABLE spine.campus_notices_audit ENABLE ROW LEVEL SECURITY;
        ALTER TABLE spine.campus_notices_audit FORCE ROW LEVEL SECURITY;

        CREATE POLICY campus_notices_audit_tenant ON spine.campus_notices_audit
            USING (tenant_id = spine.current_tenant())
            WITH CHECK (tenant_id = spine.current_tenant());

        CREATE FUNCTION spine.forbid_audit_mutation() RETURNS trigger
            LANGUAGE plpgsql
            SET search_path = pg_catalog, pg_temp
        AS $$
        DECLARE
            existing_count integer;
            rule_path_ok boolean;
        BEGIN
            SELECT count(*) INTO existing_count
            FROM spine.campus_notices_audit
            WHERE tenant_id = NEW.tenant_id;
            rule_path_ok := jsonb_path_exists('{}'::jsonb, '$.ok');
            IF TG_OP = 'DELETE' THEN
                RAISE EXCEPTION 'audit records are kept for fictional@example.edu';
            END IF;
            RETURN NEW;
        END;
        $$;

        CREATE TRIGGER campus_notices_audit_append_only
            BEFORE UPDATE OR DELETE ON spine.campus_notices_audit
            FOR EACH ROW
            EXECUTE FUNCTION spine.forbid_audit_mutation();

        GRANT EXECUTE ON FUNCTION spine.forbid_audit_mutation() TO spine_app;

        INSERT INTO spine.campus_notices_audit (
            tenant_id, card_id, endpoint, deadline, family, handle_mac, code_mac, note
        ) VALUES (
            '00000000-0000-0000-0000-000000000001',
            '00000000-0000-0000-0000-000000000002',
            'ops@example.edu',
            now(),
            'facilities',
            decode('deadbeef', 'hex'),
            decode('cafebabe', 'hex'),
            'fictional control row 555-0199'
        ) ON CONFLICT DO NOTHING;

        COMMENT ON TABLE spine.campus_notices_audit IS
            'Append-only operational audit trail for fictional campus notices.';

        COMMIT;
        """
        self.assertEqual(
            audit_migration_sql(benign_migration, filename="0157_benign_control.sql"),
            [],
        )


if __name__ == "__main__":
    unittest.main()
