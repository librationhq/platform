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
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_DOWN, ROUND_FLOOR, ROUND_HALF_UP
import hashlib
import html
import json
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
ALLOWED_JSON_BASE_TABLES: frozenset[tuple[str, str]] = frozenset(
    (s, r) for s, r, _ in ALLOWED_JSON_BASE_COLUMNS
)
ALLOWED_JSON_BASE_TABLE_NAMES: frozenset[str] = frozenset(
    r for _, r, _ in ALLOWED_JSON_BASE_COLUMNS
)
ALLOWED_JSON_COL_NAMES: frozenset[str] = frozenset(
    c for _, _, c in ALLOWED_JSON_COLUMNS
)
ALLOWED_JSON_VIEWS: frozenset[tuple[str, str]] = frozenset(
    (s, r) for s, r, _ in ALLOWED_JSON_VIEW_COLUMNS
)
ALLOWED_JSON_VIEW_NAMES: frozenset[str] = frozenset(
    r for _, r, _ in ALLOWED_JSON_VIEW_COLUMNS
)
ALLOWED_JSON_ROWTYPE_NAMES: frozenset[str] = (
    ALLOWED_JSON_BASE_TABLE_NAMES | ALLOWED_JSON_VIEW_NAMES
)

JSON_BASE_TYPES = frozenset({"json", "jsonb"})

# Exact set of landed functions in 0001..0156 (all in pinned 0127) whose return
# type is json/jsonb or an allowlisted JSON table rowtype.
LANDED_JSON_RETURNING_FUNCS: frozenset[str] = frozenset({
    "eh_predecessor_stage",   # 0127: RETURNS jsonb
    "eh_predecessor",         # 0127: RETURNS jsonb
    "eh_current_epoch",       # 0127: RETURNS jsonb
    "eh_projection",          # 0127: RETURNS jsonb
    "eh_progress_payload",    # 0127: RETURNS jsonb
    "eh_capture",             # 0127: RETURNS jsonb
    "eh_observation",         # 0127: RETURNS jsonb
    "eh_receipt",             # 0127: RETURNS spine.emergency_handoff_permits
    "eh_validate_entry",      # 0127: RETURNS jsonb
    "eh_contact_payload",     # 0127: RETURNS jsonb
})

# Exact set of landed non-allowlisted views in 0001..0156; their implicit
# composite rowtypes must never be used as column/field/base types in unpinned DDL.
LANDED_NON_JSON_VIEW_NAMES: frozenset[str] = frozenset({
    "card_assignment",        # console.card_assignment
    "intake_backlog",         # console.intake_backlog
    "queue",                  # console.queue
    "card_triage_signals",    # spine.card_triage_signals
})

# Exact (filename, sha256(file_bytes)) pins for the 23 landed migrations in
# 0001..0156 that define the 50 allowlisted base-table JSONB columns, the 5
# allowlisted JSONB views, or the 2 legacy triage/queue views referencing
# event_staging.payload / jsonb_array_length. ZERO exemptions exist for any
# new migration (> 0156) or any 1-byte tamper of these files.
LEGACY_JSON_DDL_PINS: frozenset[tuple[str, str]] = frozenset({
    ("0002_sealed_store.sql", "784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476"),
    ("0004_intake_and_cures.sql", "ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04"),
    ("0005_releases.sql", "af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80"),
    ("0006_approvals_and_projections.sql", "cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd"),
    ("0007_retention_and_residue.sql", "3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92"),
    ("0018_one_triage_order.sql", "d16831f5081dca95e06a3d74d3a431ab23799b6b3f225d16bdfa2c11c5b46f93"),
    ("0022_no_phantom_cards.sql", "425d4d8d26edf7a7209ef4ee35cff339746a7ab6fcad493a433926b27cbf7fd3"),
    ("0026_declined_is_not_understood.sql", "41eba45160991b339a972dfca3d86f29b85590d88108a6ee89fef8eea892204e"),
    ("0028_the_evidence_and_its_read_time_shield.sql", "df08842370adbd4c0129e4039f779100852fbf0c8c2f7cadfb5188f61972efcb"),
    ("0029_the_shield_learns_about_shredding.sql", "b2e6eb476566245a15ec32cf73c93aa8107208f6007108f6e35a6081116fa8ff"),
    ("0030_the_shred_follows_the_ancestry.sql", "aeb5a3929c82d97b85b0581b45bf450914425d1a731dabe480084b9e163b1368"),
    ("0031_the_graph_release.sql", "3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732"),
    ("0033_the_quarantine_follows_the_edges.sql", "c7027e4890a918aa7e6d5a9d33bf7b375706915bfc5a43850408fdc882447b4f"),
    ("0038_the_queue_owes_the_implicated_chain_its_silence.sql", "3f09b1490d7938ebcd8345a3609072a4573ca69541b8a2b449cd55da3d5433b8"),
    ("0039_in_force_means_most_recently_ratified.sql", "fd38781319641d6e068133dc7fc53ced636928abaea91806a6ab63315914d840"),
    ("0052_the_expansion_law_reaches_its_reader.sql", "ef6568191b3c9ab98fe137ad3629595521bbabdcb423a4400d429d427d45e2e3"),
    ("0066_the_breaker_holds_state.sql", "47d8b6669489c9bca22de3e2e9ca8d94acb1141fd566e0b1d1bef8601550363b"),
    ("0067_the_kill_switch_and_the_cap_are_stored.sql", "35e702c03caf47ab03729411749ed3eda07453f2f21204330c69a9c3c56a9da3"),
    ("0103_the_words_a_person_reads_have_a_release.sql", "8a12db0ea898d8059aa13bab4df34a3153b18ddad151460e59d2424b80d14dbe"),
    ("0113_card_deadline_floors_the_queue.sql", "0f11d61c44fd566fe20220e9d57711f176d61ac80f1667cbe008fbaa9efaa718"),
    ("0124_a_shreddable_home_for_ai_prose.sql", "05a476134d44a3fd93e7edf448f43ff492308dcf6f1b330dfb22c68120bf11eb"),
    ("0127_governed_emergency_handoff.sql", "1820b88539a73468c0b3fdeed7ac69ce747dcb5d0b3426e3954d79db896a5828"),
    ("0133_native_refusal_reaches_triage.sql", "2c073d89dec9578b4665e60911e0f852f6c3df789998deb9ffaba1fee587ff8b"),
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
    "center",
    "slope",
    "hashinet",
    "hashmacaddr",
    "hashmacaddr8",
    "hashinetextended",
    "hashmacaddrextended",
    "hashmacaddr8extended",
    # PG18 GiST / SP-GiST geometric & network support functions
    "gist_point_consistent",
    "gist_point_distance",
    "gist_point_compress",
    "gist_point_fetch",
    "gist_point_sortsupport",
    "gist_box_consistent",
    "gist_box_union",
    "gist_box_compress",
    "gist_box_decompress",
    "gist_box_penalty",
    "gist_box_picksplit",
    "gist_box_same",
    "gist_box_distance",
    "gist_box_fetch",
    "gist_poly_consistent",
    "gist_poly_compress",
    "gist_poly_distance",
    "gist_circle_consistent",
    "gist_circle_compress",
    "gist_circle_distance",
    "spg_box_quad_config",
    "spg_box_quad_choose",
    "spg_box_quad_picksplit",
    "spg_box_quad_inner_consistent",
    "spg_box_quad_leaf_consistent",
    "spg_poly_quad_compress",
    "spg_inet_config",
    "spg_inet_choose",
    "spg_inet_picksplit",
    "spg_inet_inner_consistent",
    "spg_inet_leaf_consistent",
    "spg_quad_config",
    "spg_quad_choose",
    "spg_quad_picksplit",
    "spg_quad_inner_consistent",
    "spg_quad_leaf_consistent",
    "spg_kd_config",
    "spg_kd_choose",
    "spg_kd_picksplit",
    "spg_kd_inner_consistent",
    # PG18 network / client-IP stat views, functions, and columns
    "pg_stat_activity",
    "pg_stat_replication",
    "pg_stat_wal_receiver",
    "pg_stat_get_wal_receiver",
    "pg_stat_ssl",
    "pg_stat_gssapi",
    "pg_hba_file_rules",
    "pg_ident_file_mappings",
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

INVARIANT_A_FORBIDDEN_OPS = frozenset({
    # PG18 built-in spatial/geometric and network-only operators (0 hits in 0001..0156)
    "<<=", ">>=",
    "<^", ">^",
    "&<", "&>",
    "?-", "?|", "?-|", "?||", "?#",
    "@-@", "@@", "##",
    "<<|", "|>>", "&<|", "|&>",
    "<->", "~=",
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
    "gist_point_",
    "gist_box_",
    "gist_poly_",
    "gist_circle_",
    "spg_box_quad_",
    "spg_poly_quad_",
    "spg_inet_",
    "spg_quad_",
    "spg_kd_",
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
    "pg_stat_wal_receiver",
    "pg_stat_get_wal_receiver",
    "pg_stat_ssl",
    "pg_stat_gssapi",
    "pg_stat_get_activity",
    "pg_stat_get_wal_senders",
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
    "lo_create",
    "lo_creat",
    "lo_open",
    "lo_close",
    "lo_unlink",
    "lo_import",
    "lo_export",
    "lowrite",
    "loread",
    "set_config",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_dir",
    "pg_stat_file",
    "pg_execute_server_program",
    "pg_input_is_valid",
    "pg_input_error_info",
    "to_regtype",
    "to_regtypemod",
    "regtype",
    "regtypein",
    "regtypeout",
    "regtyperecv",
    "regtypesend",
    "to_regproc",
    "regproc",
    "regprocin",
    "regprocout",
    "regprocrecv",
    "regprocsend",
    "to_regprocedure",
    "regprocedure",
    "regprocedurein",
    "regprocedureout",
    "regprocedurerecv",
    "regproceduresend",
    "to_regoper",
    "regoper",
    "regoperin",
    "regoperout",
    "regoperrecv",
    "regopersend",
    "to_regoperator",
    "regoperator",
    "regoperatorin",
    "regoperatorout",
    "regoperatorrecv",
    "regoperatorsend",
})

INVARIANT_B_FORBIDDEN_PREFIXES = (
    "st_",
    "postgis_",
    "geography_",
    "geometry_",
    "earth_",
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
    # Out-of-band / filesystem / server execution / config mutation / LO R/W API
    "set_config",
    "session_authorization",
    "standard_conforming_strings",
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
    "\u04bb": "h", "\u0501": "d", "\u0500": "D",
    "\u051b": "q", "\u051d": "w", "\u051c": "W",
    "\u04cf": "l", "\u04c0": "I",
    # Greek lookalikes (including lunate sigma ϲ/Ϲ, yot ϳ/Ϳ, kappa/rho symbols)
    "\u0391": "A", "\u03b1": "a",
    "\u0392": "B", "\u03b2": "b",
    "\u0395": "E", "\u03b5": "e",
    "\u0396": "Z",
    "\u0397": "H",
    "\u0399": "I", "\u03b9": "i",
    "\u039a": "K", "\u03ba": "k", "\u03f0": "k",
    "\u039c": "M",
    "\u039d": "N", "\u03bd": "v",
    "\u039f": "O", "\u03bf": "o",
    "\u03a1": "P", "\u03c1": "p", "\u03f1": "p",
    "\u03a4": "T", "\u03c4": "t",
    "\u03a5": "Y", "\u03c5": "u", "\u03d2": "Y",
    "\u03a7": "X", "\u03c7": "x",
    "\u03f2": "c", "\u03f9": "C",
    "\u03f3": "j", "\u037f": "J",
    # Latin small capitals (ᴀ..ᴢ) + script g + dotless i/j + barred/slashed Latin + Armenian oh
    "\u1d00": "a", "\u0251": "a",
    "\u0299": "b",
    "\u1d04": "c",
    "\u1d05": "d", "\u0111": "d", "\u0110": "D",
    "\u1d07": "e",
    "\ua730": "f",
    "\u0262": "g",
    "\u029c": "h", "\u0127": "h", "\u0126": "H",
    "\u026a": "i",
    "\u1d0a": "j", "\u0237": "j",
    "\u1d0b": "k",
    "\u029f": "l", "\u0142": "l", "\u0141": "L",
    "\u1d0d": "m",
    "\u0274": "n",
    "\u1d0f": "o", "\u00f8": "o", "\u00d8": "O",
    "\u1d18": "p",
    "\ua7af": "q",
    "\u0280": "r",
    "\ua731": "s",
    "\u1d1b": "t", "\u0167": "t", "\u0166": "T",
    "\u1d1c": "u",
    "\u1d20": "v",
    "\u1d21": "w",
    "\u02e3": "x",
    "\u028f": "y",
    "\u1d22": "z",
    "\u0261": "g",
    "\u0131": "i",
    "\u0570": "h",
    "\u0578": "n",
    "\u057d": "u",
    "\u0581": "g",
    "\u0585": "o",
    "\u0555": "O",
    # Common dashes / hyphens
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-",
    "\u2212": "-",
})
_PALOCHKA_ALT = str.maketrans({"\u04cf": "i", "\u04c0": "l"})

_CAMEL_1 = re.compile(r"([a-z0-9])([A-Z])")
_CAMEL_2 = re.compile(r"([A-Z]+)([A-Z][a-z])")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")
_ASCII_DIGITS_RE = re.compile(r"[0-9]+")


def normalize_text(text: str) -> str:
    """Fold homoglyphs before & after NFKD (so pre-NFKD confusables like Greek
    lunate sigma U+03F2/U+03F9 map to 'c'/'C' before NFKD decomposes them),
    strip invisible/combining chars (Cf/Mn/Cc), and casefold."""
    decomposed = unicodedata.normalize("NFKD", text.translate(_HOMOGLYPHS))
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
        or ch in ("\n", "\r", "\t")
    )
    return cleaned.translate(_HOMOGLYPHS).casefold()


def normalize_ident(name: str) -> str:
    """Normalize a single SQL identifier (homoglyphs before & after NFKD, strip Cf/Mn/Cc, casefold)."""
    decomposed = unicodedata.normalize("NFKD", name.translate(_HOMOGLYPHS))
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
    )
    return cleaned.translate(_HOMOGLYPHS).casefold()


def _ident_words_and_compounds(name: str) -> tuple[list[str], set[str]]:
    """Split an identifier into normalized words (preserving camelCase boundaries)
    plus digit-stripped variants and adjacent bigram/trigram/collapsed compounds."""
    decomposed = unicodedata.normalize("NFKD", name.translate(_HOMOGLYPHS))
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
    variants = [name]
    if "\u04cf" in name or "\u04c0" in name:
        variants.append(name.translate(_PALOCHKA_ALT))
    hits: set[str] = set()
    for variant in variants:
        words, compounds = _ident_words_and_compounds(variant)
        for w in words:
            if w in FORBIDDEN_LOCATION_IDENT_WORDS:
                hits.add(w)
        for c in compounds:
            if c in FORBIDDEN_LOCATION_IDENT_COMPOUNDS:
                hits.add(c)
            elif c in FORBIDDEN_LOCATION_IDENT_WORDS and len(c) >= 6:
                hits.add(c)
        norm = normalize_ident(variant).strip().lstrip("_")
        if norm in FORBIDDEN_LOCATION_IDENT_WORDS or norm in FORBIDDEN_LOCATION_IDENT_COMPOUNDS:
            hits.add(norm)
    return sorted(hits)


def _extract_string_candidates(text: str) -> set[str]:
    """Extract normalized word, subword, stripped-underscore, and camelCase
    bigram candidates from a string literal or SQL COMMENT ON text."""
    variants = [text]
    if "\u04cf" in text or "\u04c0" in text:
        variants.append(text.translate(_PALOCHKA_ALT))
    candidates: set[str] = set()
    for variant in variants:
        decomposed = unicodedata.normalize("NFKD", variant.translate(_HOMOGLYPHS))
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

        candidates |= set(word_tokens) | set(sub_tokens) | set(camel_subs)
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
    "::", "||", ":=", "=>", "<>", "!=", "<=", ">=", "->", "#>", "#-", "@>", "<@",
    "<<", ">>", "&<", "&>", "~*", "!~", "~~",
    "<^", ">^", "?-", "?|", "?#", "@@", "##", "~=",
})
_THREE_CHAR_OPS = frozenset({
    "->>", "#>>", "!~*", "~~*", "!~~",
    "<<=", ">>=", "?-|", "?||", "@-@", "<<|", "|>>", "&<|", "|&>", "<->",
})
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


def _decode_c_escape_parts_to_bytes(parts: list[str]) -> bytes:
    """Decode one or more PostgreSQL ``<xe>`` C-style escape string segments
    (``E'...'`` including newline continuations) into a single contiguous byte
    buffer matching PG18 ``scan.l`` (so multi-byte UTF-8 sequences split across
    ``E'p\\xe2'\\n'\\x80\\x8boint'`` decode cleanly as one UTF-8 stream)."""
    byte_buf = bytearray()
    pending_hi: int | None = None

    for raw in parts:
        i, n = 0, len(raw)
        while i < n:
            ch = raw[i]
            if ch != "\\":
                pending_hi = None
                byte_buf.extend(ch.encode("utf-8"))
                i += 1
                continue
            if i + 1 >= n:
                pending_hi = None
                byte_buf.append(ord("\\"))
                break
            nxt = raw[i + 1]
            if nxt == "b":
                pending_hi = None; byte_buf.append(0x08); i += 2
            elif nxt == "f":
                pending_hi = None; byte_buf.append(0x0C); i += 2
            elif nxt == "n":
                pending_hi = None; byte_buf.append(0x0A); i += 2
            elif nxt == "r":
                pending_hi = None; byte_buf.append(0x0D); i += 2
            elif nxt == "t":
                pending_hi = None; byte_buf.append(0x09); i += 2
            elif nxt == "x":
                pending_hi = None
                j = i + 2
                while j < n and j < i + 4 and raw[j] in _HEX_CHARS:
                    j += 1
                if j > i + 2:
                    byte_buf.append(int(raw[i + 2 : j], 16))
                    i = j
                else:
                    byte_buf.append(ord("x"))
                    i += 2
            elif nxt in _OCT_CHARS:
                pending_hi = None
                j = i + 1
                while j < n and j < i + 4 and raw[j] in _OCT_CHARS:
                    j += 1
                byte_buf.append(int(raw[i + 1 : j], 8) & 0xFF)
                i = j
            elif nxt == "u" and i + 6 <= n and all(c in _HEX_CHARS for c in raw[i + 2 : i + 6]):
                cp = int(raw[i + 2 : i + 6], 16)
                i += 6
                if pending_hi is not None and 0xDC00 <= cp <= 0xDFFF:
                    combined = 0x10000 + ((pending_hi - 0xD800) << 10) + (cp - 0xDC00)
                    byte_buf.extend(chr(combined).encode("utf-8"))
                    pending_hi = None
                elif 0xD800 <= cp <= 0xDBFF:
                    pending_hi = cp
                else:
                    pending_hi = None
                    if 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                        byte_buf.extend(chr(cp).encode("utf-8"))
            elif nxt == "U" and i + 10 <= n and all(c in _HEX_CHARS for c in raw[i + 2 : i + 10]):
                pending_hi = None
                cp = int(raw[i + 2 : i + 10], 16)
                i += 10
                if 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                    byte_buf.extend(chr(cp).encode("utf-8"))
            else:
                pending_hi = None
                byte_buf.extend(nxt.encode("utf-8"))
                i += 2
    return bytes(byte_buf)


def _decode_c_escape_string(raw: str) -> str:
    """Decode PostgreSQL ``<xe>`` C-style escape string body (``E'...'``)
    preserving contiguous hex/octal UTF-8 byte runs."""
    raw_bytes = _decode_c_escape_parts_to_bytes([raw])
    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return raw_bytes.decode("latin-1")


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
            raw_bytes = _decode_c_escape_parts_to_bytes(parts)
            try:
                decoded_e = raw_bytes.decode("utf-8")
            except UnicodeDecodeError:
                decoded_e = raw_bytes.decode("latin-1")
            tokens.append(Token("STR", decoded_e, quoted=True))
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

_SAFE_STR_CAST_TYPES = frozenset({
    "text", "varchar", "char", "bpchar", "name", "cstring", "bytea",
    "character", "varying",
})
_SAFE_INT_CAST_TYPES = frozenset({
    "int", "int2", "int4", "int8", "integer", "bigint", "smallint", "numeric",
    "decimal", "float4", "float8", "real", "double", "precision",
})
_SAFE_CAST_TYPES = _SAFE_STR_CAST_TYPES | _SAFE_INT_CAST_TYPES

_SQL_NULL = object()


def _match_typed_literal_prefix(
    toks: list[Token], start: int, allowed_types: frozenset[str]
) -> int | None:
    """If ``toks[start:]`` begins with ``[pg_catalog.] <allowed_type> [varying] [(typmod...)] <STR>``,
    return the index of the ``STR`` token; otherwise return ``None``."""
    n = len(toks)
    j = start
    if (
        j + 2 < n
        and toks[j].kind == "IDENT"
        and normalize_ident(toks[j].value) == "pg_catalog"
        and toks[j + 1] == Token("OP", ".")
    ):
        j += 2
    if j >= n or toks[j].kind != "IDENT" or normalize_ident(toks[j].value) not in allowed_types:
        return None
    j += 1
    if j < n and toks[j].kind == "IDENT" and normalize_ident(toks[j].value) in allowed_types:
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
    if j < n and toks[j].kind == "STR":
        return j
    return None


def _match_safe_cast_with_type_at(toks: list[Token], start: int) -> tuple[int, bool] | None:
    """If ``toks[start:]`` begins with ``:: [pg_catalog.] <safe_type> [(typmod...)]``,
    return ``(end_idx, is_bytea)``; otherwise return ``None``."""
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
    if j >= n or toks[j].kind != "IDENT":
        return None
    base_type = normalize_ident(toks[j].value)
    if base_type not in _SAFE_CAST_TYPES:
        return None
    is_bytea = base_type == "bytea"
    j += 1
    if j < n and toks[j].kind == "IDENT" and normalize_ident(toks[j].value) in _SAFE_CAST_TYPES:
        is_bytea = False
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
    return j, is_bytea


def _match_safe_cast_at(toks: list[Token], start: int) -> int | None:
    """If ``toks[start:]`` begins with ``:: [pg_catalog.] <safe_type> [(typmod...)]``,
    return the index immediately after the cast; otherwise return ``None``."""
    matched = _match_safe_cast_with_type_at(toks, start)
    return matched[0] if matched is not None else None


def _match_collate_clause_at(toks: list[Token], start: int) -> int | None:
    """If ``toks[start:]`` begins with unquoted ``COLLATE [schema .] <ident>``,
    return the index immediately after the collation name; else ``None``."""
    n = len(toks)
    if (
        start + 1 >= n
        or toks[start].kind != "IDENT"
        or toks[start].quoted
        or normalize_ident(toks[start].value) != "collate"
    ):
        return None
    if toks[start + 1].kind != "IDENT":
        return None
    j = start + 2
    if j + 1 < n and toks[j] == Token("OP", ".") and toks[j + 1].kind == "IDENT":
        j += 2
    return j


def _match_bit_cast_at(toks: list[Token], start: int) -> int | None:
    """If ``toks[start:]`` begins with ``:: [pg_catalog.] (bit [varying] | varbit) [(N)]``,
    return the index immediately after the cast; else ``None``."""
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
    if j >= n or toks[j].kind != "IDENT":
        return None
    bt = normalize_ident(toks[j].value)
    if bt not in ("bit", "varbit"):
        return None
    j += 1
    if bt == "bit" and j < n and toks[j].kind == "IDENT" and normalize_ident(toks[j].value) == "varying":
        j += 1
    if j < n and toks[j] == Token("OP", "("):
        k = j + 1
        if k + 1 < n and toks[k].kind == "NUM" and toks[k + 1] == Token("OP", ")"):
            j = k + 2
    return j


def _str_to_bytea_bytes(s: str) -> bytes | None:
    """Convert a folded bytea string value (hex ``\\x...`` or raw text) to bytes."""
    if s.startswith(("\\x", "\\X")):
        raw_hex = re.sub(r"\s+", "", s[2:])
        if len(raw_hex) % 2 == 0 and all(c in _HEX_CHARS for c in raw_hex):
            return bytes.fromhex(raw_hex)
        return None
    return s.encode("utf-8")


def _bytes_to_str(buf: bytes | bytearray) -> str:
    try:
        return bytes(buf).decode("utf-8")
    except UnicodeDecodeError:
        return bytes(buf).decode("latin-1")


def _decode_pg_bytea_literal(val: str) -> str:
    """Decode a PostgreSQL ``bytea`` text input literal (hex ``\\x...`` or
    escape format ``\\ddd`` / ``\\\\``) into decoded text so ``bytea || bytea``
    concatenation preserves decoded bytes."""
    if val.startswith(("\\x", "\\X")):
        decoded = _decode_pg_bytea_hex_or_escape(val, "hex")
        if decoded is not None:
            return decoded
    # Escape format: `\\` -> literal backslash, `\ddd` -> byte, other chars -> UTF-8 bytes
    byte_buf = bytearray()
    out: list[str] = []

    def _flush() -> None:
        if byte_buf:
            try:
                out.append(byte_buf.decode("utf-8"))
            except UnicodeDecodeError:
                out.append(byte_buf.decode("latin-1"))
            byte_buf.clear()

    i, n = 0, len(val)
    while i < n:
        ch = val[i]
        if ch == "\\" and i + 1 < n:
            if val[i + 1] == "\\":
                byte_buf.append(ord("\\"))
                i += 2
                continue
            if i + 4 <= n and all(c in _OCT_CHARS for c in val[i + 1 : i + 4]):
                byte_buf.append(int(val[i + 1 : i + 4], 8) & 0xFF)
                i += 4
                continue
        _flush()
        out.append(ch)
        i += 1
    _flush()
    return "".join(out)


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
            dec = Decimal(clean)
            if dec == dec.to_integral_value():
                return int(dec)
            return None
        return int(clean, 10)
    except (ValueError, InvalidOperation):
        return None


def _eval_decimal_expr(toks: list[Token]) -> Decimal | None:
    """Evaluate a constant decimal/numeric expression for ``floor``/``ceil``/``round``/``trunc``."""
    cleaned = _strip_benign_casts(toks)
    if not cleaned:
        return None
    pos = 0
    n = len(cleaned)

    def _skip_casts() -> None:
        nonlocal pos
        while pos < n:
            nxt_p = _match_safe_cast_at(cleaned, pos)
            if nxt_p is None:
                break
            pos = nxt_p

    def _parse_add() -> Decimal | None:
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

    def _parse_mul() -> Decimal | None:
        nonlocal pos
        val = _parse_unary()
        if val is None:
            return None
        while pos < n and cleaned[pos].kind == "OP" and cleaned[pos].value in ("*", "/"):
            op = cleaned[pos].value
            pos += 1
            rhs = _parse_unary()
            if rhs is None:
                return None
            if op == "*":
                val = val * rhs
            elif rhs == 0:
                return None
            else:
                val = val / rhs
        return val

    def _parse_unary() -> Decimal | None:
        nonlocal pos
        if pos < n and cleaned[pos].kind == "OP" and cleaned[pos].value in ("+", "-"):
            op = cleaned[pos].value
            pos += 1
            val = _parse_unary()
            if val is None:
                return None
            return -val if op == "-" else val
        return _parse_pow()

    def _parse_pow() -> Decimal | None:
        nonlocal pos
        val = _parse_atom()
        if val is None:
            return None
        while pos < n and cleaned[pos] == Token("OP", "^"):
            pos += 1
            rhs = _parse_unary()
            if rhs is None or abs(val) > 1_000_000 or rhs < 0 or rhs > 64:
                return None
            try:
                if rhs == rhs.to_integral_value():
                    val = val ** int(rhs)
                else:
                    val = Decimal(str(float(val) ** float(rhs)))
            except (ValueError, OverflowError, InvalidOperation):
                return None
        return val

    def _parse_atom() -> Decimal | None:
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
            _skip_casts()
            return val
        if tk.kind == "NUM":
            raw = tk.value.replace("_", "")
            try:
                val = Decimal(int(raw, 0)) if raw.lower().startswith(("0x", "0o", "0b")) else Decimal(raw)
            except (ValueError, InvalidOperation):
                return None
            pos += 1
            _skip_casts()
            return val
        if tk.kind == "STR":
            try:
                val = Decimal(tk.value.strip().replace("_", ""))
            except InvalidOperation:
                return None
            pos += 1
            _skip_casts()
            return val
        if tk.kind == "IDENT":
            str_idx = _match_typed_literal_prefix(cleaned, pos, _SAFE_INT_CAST_TYPES)
            if str_idx is not None:
                try:
                    val = Decimal(cleaned[str_idx].value.strip().replace("_", ""))
                except InvalidOperation:
                    return None
                pos = str_idx + 1
                _skip_casts()
                return val
            if normalize_ident(tk.value) == "cast" and pos + 1 < n and cleaned[pos + 1] == Token("OP", "("):
                cl = _find_matching_paren(cleaned, pos + 1)
                if cl is not None:
                    d = 0
                    as_idx = -1
                    for j in range(pos + 2, cl):
                        if cleaned[j] == Token("OP", "("):
                            d += 1
                        elif cleaned[j] == Token("OP", ")"):
                            d = max(0, d - 1)
                        elif d == 0 and cleaned[j].kind == "IDENT" and normalize_ident(cleaned[j].value) == "as":
                            as_idx = j
                            break
                    if as_idx != -1:
                        rhs_ids = [
                            normalize_ident(t.value)
                            for t in cleaned[as_idx + 1 : cl]
                            if t.kind == "IDENT" and normalize_ident(t.value) != "pg_catalog"
                        ]
                        if rhs_ids and all(t in _SAFE_CAST_TYPES for t in rhs_ids):
                            val = _eval_decimal_expr(cleaned[pos + 2 : as_idx])
                            if val is not None:
                                pos = cl + 1
                                _skip_casts()
                                return val
            fn_start = pos
            fn_d = normalize_ident(tk.value)
            if (
                fn_d == "pg_catalog"
                and pos + 2 < n
                and cleaned[pos + 1] == Token("OP", ".")
                and cleaned[pos + 2].kind == "IDENT"
            ):
                fn_d = normalize_ident(cleaned[pos + 2].value)
                pos += 2
            if fn_d in ("power", "pow") and pos + 1 < n and cleaned[pos + 1] == Token("OP", "("):
                cl = _find_matching_paren(cleaned, pos + 1)
                if cl is not None:
                    fargs = _split_call_args(cleaned[pos + 2 : cl])
                    if len(fargs) == 2:
                        b0 = _eval_decimal_expr(fargs[0])
                        e0 = _eval_decimal_expr(fargs[1])
                        if b0 is not None and e0 is not None and abs(b0) <= 1_000_000 and 0 <= e0 <= 64:
                            try:
                                val = (
                                    b0 ** int(e0)
                                    if e0 == e0.to_integral_value()
                                    else Decimal(str(float(b0) ** float(e0)))
                                )
                                pos = cl + 1
                                _skip_casts()
                                return val
                            except (ValueError, OverflowError, InvalidOperation):
                                pass
            pos = fn_start
        return None

    res = _parse_add()
    if res is None or pos != n:
        return None
    return res


def _eval_int_expr(toks: list[Token]) -> int | None:
    """Recursive-descent evaluator for constant integer expressions supporting
    ``+``, ``-``, ``*``, ``/``, ``%``, bitwise ``|``, ``&``, ``#`` (XOR),
    ``<<``, ``>>``, unary ``+``/``-``/``~``, parentheses, inner casts,
    ``STR``/``HEXSTR``/``BITSTR`` integer casts, typed int literals
    (``int4 '112'``), ``abs``/``div``/``mod``, and
    ``ascii``/``length``/``octet_length``/``bit_length``."""
    cleaned = _strip_benign_casts(toks)
    if not cleaned:
        return None
    pos = 0
    n = len(cleaned)

    def _pg_trunc_div(a: int, b: int) -> int:
        q = abs(a) // abs(b)
        return -q if (a < 0) ^ (b < 0) else q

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
                val = _pg_trunc_div(val, rhs)
            else:
                val = val - _pg_trunc_div(val, rhs) * rhs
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
        return _parse_pow()

    def _parse_pow() -> int | None:
        nonlocal pos
        val = _parse_atom()
        if val is None:
            return None
        while pos < n and cleaned[pos] == Token("OP", "^"):
            pos += 1
            rhs = _parse_unary()
            if rhs is None or abs(val) > 1_000_000 or rhs < 0 or rhs > 64:
                return None
            val = val ** rhs
            _skip_trailing_casts()
        return val

    def _skip_trailing_casts() -> None:
        nonlocal pos
        while pos < n:
            nxt_pos = _match_safe_cast_at(cleaned, pos)
            if nxt_pos is None:
                break
            pos = nxt_pos

    def _parse_atom() -> int | None:
        nonlocal pos
        if pos >= n:
            return None
        tk = cleaned[pos]
        if tk == Token("OP", "("):
            pos += 1
            val = _parse_bitwise()
            if val is None or pos >= n or cleaned[pos] != Token("OP", ")"):
                return None
            pos += 1
            _skip_trailing_casts()
            return val
        if tk.kind == "NUM":
            pos += 1
            val = _parse_pg_int(tk.value)
            _skip_trailing_casts()
            return val
        if tk.kind == "STR":
            raw_s = tk.value.strip()
            if raw_s and (raw_s[0] in "+-" or raw_s[0].isdigit()):
                try:
                    val = int(raw_s, 10)
                except ValueError:
                    val = _parse_pg_int(raw_s)
                if val is not None:
                    pos += 1
                    _skip_trailing_casts()
                    return val
            return None
        if tk.kind == "HEXSTR":
            hx = re.sub(r"\s+", "", tk.value)
            if hx and all(c in _HEX_CHARS for c in hx):
                pos += 1
                _skip_trailing_casts()
                return int(hx, 16)
            return None
        if tk.kind == "BITSTR":
            bs = re.sub(r"\s+", "", tk.value)
            if bs and set(bs) <= {"0", "1"}:
                pos += 1
                _skip_trailing_casts()
                return int(bs, 2)
            return None
        if tk.kind == "IDENT":
            # Typed integer literal: `[pg_catalog.]int4 '112'`
            str_idx = _match_typed_literal_prefix(cleaned, pos, _SAFE_INT_CAST_TYPES)
            if str_idx is not None:
                raw_s = cleaned[str_idx].value.strip()
                val: int | None
                try:
                    val = int(raw_s, 10)
                except ValueError:
                    val = _parse_pg_int(raw_s)
                if val is not None:
                    pos = str_idx + 1
                    _skip_trailing_casts()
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
                            _skip_trailing_casts()
                            return val
            if (
                fn == "pg_catalog"
                and pos + 2 < n
                and cleaned[pos + 1] == Token("OP", ".")
                and cleaned[pos + 2].kind == "IDENT"
            ):
                fn = normalize_ident(cleaned[pos + 2].value)
                pos += 2
            if fn in (
                "abs", "div", "mod", "greatest", "least",
                "floor", "ceil", "ceiling", "round", "trunc",
                "power", "pow",
            ) and pos + 1 < n and cleaned[pos + 1] == Token("OP", "("):
                depth = 1
                j = pos + 2
                while j < n and depth > 0:
                    if cleaned[j] == Token("OP", "("):
                        depth += 1
                    elif cleaned[j] == Token("OP", ")"):
                        depth -= 1
                    j += 1
                if depth == 0:
                    fargs = _split_call_args(cleaned[pos + 2 : j - 1])
                    if fn == "abs" and len(fargs) == 1:
                        a0 = _eval_int_expr(fargs[0])
                        if a0 is not None:
                            pos = j
                            _skip_trailing_casts()
                            return abs(a0)
                    elif fn in ("power", "pow") and len(fargs) == 2:
                        a0 = _eval_int_expr(fargs[0])
                        a1 = _eval_int_expr(fargs[1])
                        if a0 is not None and a1 is not None and abs(a0) <= 1_000_000 and 0 <= a1 <= 64:
                            pos = j
                            _skip_trailing_casts()
                            return a0 ** a1
                        d0 = _eval_decimal_expr(fargs[0])
                        d1 = _eval_decimal_expr(fargs[1])
                        if d0 is not None and d1 is not None and abs(d0) <= 1_000_000 and 0 <= d1 <= 64:
                            try:
                                pv = Decimal(str(float(d0) ** float(d1)))
                                if pv == pv.to_integral_value():
                                    pos = j
                                    _skip_trailing_casts()
                                    return int(pv)
                            except (ValueError, OverflowError, InvalidOperation):
                                pass
                    elif fn in ("div", "mod") and len(fargs) == 2:
                        a0 = _eval_int_expr(fargs[0])
                        a1 = _eval_int_expr(fargs[1])
                        if a0 is not None and a1 is not None and a1 != 0:
                            pos = j
                            _skip_trailing_casts()
                            q = _pg_trunc_div(a0, a1)
                            return q if fn == "div" else (a0 - q * a1)
                    elif fn in ("greatest", "least") and fargs:
                        vals_i: list[int] = []
                        ok_gl = True
                        for fa in fargs:
                            if _is_sql_null(fa):
                                continue
                            iv = _eval_int_expr(fa)
                            if iv is None:
                                ok_gl = False
                                break
                            vals_i.append(iv)
                        if ok_gl and vals_i:
                            pos = j
                            _skip_trailing_casts()
                            return max(vals_i) if fn == "greatest" else min(vals_i)
                    elif fn in ("floor", "ceil", "ceiling") and len(fargs) == 1:
                        d0 = _eval_decimal_expr(fargs[0])
                        if d0 is not None:
                            pos = j
                            _skip_trailing_casts()
                            rnd = ROUND_FLOOR if fn == "floor" else ROUND_CEILING
                            return int(d0.to_integral_value(rounding=rnd))
                    elif fn in ("round", "trunc") and 1 <= len(fargs) <= 2:
                        d0 = _eval_decimal_expr(fargs[0])
                        scale = _eval_int_expr(fargs[1]) if len(fargs) == 2 else 0
                        if d0 is not None and scale is not None and scale == 0:
                            pos = j
                            _skip_trailing_casts()
                            rnd = ROUND_HALF_UP if fn == "round" else ROUND_DOWN
                            return int(d0.to_integral_value(rounding=rnd))
            if fn in (
                "ascii", "length", "char_length", "character_length",
                "octet_length", "bit_length",
                "strpos", "position", "get_byte", "get_bit",
            ) and pos + 1 < n and cleaned[pos + 1] == Token("OP", "("):
                depth = 1
                j = pos + 2
                while j < n and depth > 0:
                    if cleaned[j] == Token("OP", "("):
                        depth += 1
                    elif cleaned[j] == Token("OP", ")"):
                        depth -= 1
                    j += 1
                if depth == 0:
                    inner_s = cleaned[pos + 2 : j - 1]
                    if fn == "position":
                        in_idx = -1
                        pd = 0
                        for pi, pt in enumerate(inner_s):
                            if pt == Token("OP", "("):
                                pd += 1
                            elif pt == Token("OP", ")"):
                                pd = max(0, pd - 1)
                            elif pd == 0 and pt.kind == "IDENT" and not pt.quoted and normalize_ident(pt.value) == "in":
                                in_idx = pi
                                break
                        if in_idx != -1:
                            sub_s = _single_str(inner_s[:in_idx])
                            base_s = _single_str(inner_s[in_idx + 1 :])
                            if sub_s is not None and base_s is not None:
                                pos = j
                                _skip_trailing_casts()
                                found = base_s.find(sub_s)
                                return (found + 1) if found != -1 else 0
                    elif fn == "strpos":
                        fargs = _split_call_args(inner_s)
                        if len(fargs) == 2:
                            base_s = _single_str(fargs[0])
                            sub_s = _single_str(fargs[1])
                            if base_s is not None and sub_s is not None:
                                pos = j
                                _skip_trailing_casts()
                                found = base_s.find(sub_s)
                                return (found + 1) if found != -1 else 0
                    elif fn in ("get_byte", "get_bit"):
                        fargs = _split_call_args(inner_s)
                        if len(fargs) == 2:
                            s0 = _single_str(fargs[0])
                            idx_b = _eval_int_expr(fargs[1])
                            if s0 is not None and idx_b is not None and idx_b >= 0:
                                raw_b = _str_to_bytea_bytes(s0)
                                if raw_b is not None:
                                    if fn == "get_byte" and idx_b < len(raw_b):
                                        pos = j
                                        _skip_trailing_casts()
                                        return raw_b[idx_b]
                                    if fn == "get_bit" and (idx_b // 8) < len(raw_b):
                                        pos = j
                                        _skip_trailing_casts()
                                        return (raw_b[idx_b // 8] >> (idx_b % 8)) & 1
                    else:
                        arg = _single_str(inner_s)
                        if arg is not None:
                            pos = j
                            _skip_trailing_casts()
                            if fn == "ascii":
                                return ord(arg[0]) if arg else 0
                            if fn == "octet_length":
                                return len(arg.encode("utf-8"))
                            if fn == "bit_length":
                                return len(arg.encode("utf-8")) * 8
                            return len(arg)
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
        # Strip trailing `COLLATE [schema.]<ident>`
        for c_off in (4, 2):
            if len(out) > c_off:
                c_idx = len(out) - c_off
                if _match_collate_clause_at(out, c_idx) == len(out):
                    out = out[:c_idx]
                    changed = True
                    break
        if changed:
            continue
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


def _eval_pg_similar_substring(base: str, pat: str, esc: str) -> str | object | None:
    """Evaluate SQL/PG18 ``SUBSTRING(base SIMILAR pat ESCAPE esc)`` (or
    ``SUBSTRING(base FROM pat FOR esc)``)."""
    if len(esc) != 1 or len(base) > 4096 or len(pat) > 256:
        return None
    segments: list[str] = []
    buf: list[str] = []
    in_class = False
    i, n = 0, len(pat)
    while i < n:
        ch = pat[i]
        if not in_class and ch == esc and i + 1 < n:
            nxt_c = pat[i + 1]
            if nxt_c == '"':
                segments.append("".join(buf))
                buf = []
                i += 2
                continue
            buf.append(re.escape(nxt_c))
            i += 2
            continue
        if ch == "[":
            in_class = True
            buf.append(ch)
        elif ch == "]":
            in_class = False
            buf.append(ch)
        elif not in_class and ch == "%":
            buf.append(".*")
        elif not in_class and ch == "_":
            buf.append(".")
        else:
            buf.append(ch)
        i += 1
    segments.append("".join(buf))
    if len(segments) == 3:
        regex = f"\\A(?:{segments[0]})({segments[1]})(?:{segments[2]})\\Z"
    elif len(segments) == 2:
        regex = f"\\A(?:{segments[0]})({segments[1]})\\Z"
    elif len(segments) == 1:
        regex = f"\\A({segments[0]})\\Z"
    else:
        return None
    try:
        m = re.match(regex, base, flags=re.DOTALL)
    except re.error:
        return None
    if m is None:
        return _SQL_NULL
    return m.group(1)


def _eval_sql_substring_keywords(inner: list[Token]) -> str | object | None:
    depth = 0
    from_idx = for_idx = similar_idx = escape_idx = -1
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
            elif kw == "similar" and similar_idx == -1:
                similar_idx = idx
            elif kw == "escape" and similar_idx != -1 and escape_idx == -1:
                escape_idx = idx
    # SQL/PG18 `SUBSTRING(s SIMILAR pat [ESCAPE esc])`
    if similar_idx != -1:
        base = _single_str(inner[:similar_idx])
        pat_toks = inner[similar_idx + 1 : escape_idx] if escape_idx != -1 else inner[similar_idx + 1 :]
        pat = _single_str(pat_toks)
        esc = _single_str(inner[escape_idx + 1 :]) if escape_idx != -1 else "\\"
        if base is not None and pat is not None and esc is not None:
            return _eval_pg_similar_substring(base, pat, esc)
        return None
    if from_idx == -1:
        return None
    base = _single_str(inner[:from_idx])
    if base is None:
        return None
    start_toks = inner[from_idx + 1 : for_idx] if for_idx != -1 else inner[from_idx + 1 :]
    # SQL/PG18 `SUBSTRING(s FROM pat FOR esc)` (3-arg SIMILAR form with 1-char escape string)
    if for_idx != -1:
        pat_cand = _single_str(start_toks)
        esc_cand = _single_str(inner[for_idx + 1 :])
        if pat_cand is not None and esc_cand is not None and len(esc_cand) == 1:
            return _eval_pg_similar_substring(base, pat_cand, esc_cand)
    # SQL regex form: `SUBSTRING(s FROM pattern)` (no FOR)
    if for_idx == -1:
        pat = _single_str(start_toks)
        if pat is not None and len(base) <= 4096 and len(pat) <= 256:
            try:
                m = re.search(pat, base)
            except re.error:
                return None
            if m is None:
                return _SQL_NULL
            return m.group(1) if m.lastindex and m.lastindex >= 1 else m.group(0)
    start = _eval_int_expr(start_toks)
    if start is None:
        return None
    if for_idx != -1:
        count = _eval_int_expr(inner[for_idx + 1 :])
        if count is None or count < 0:
            return None
        s0 = start - 1
        return base[max(0, s0) : max(0, s0 + count)]
    return base[max(0, start - 1) :]


def _expand_variadic_args(raw_args: list[list[Token]]) -> list[list[Token]] | None:
    """Expand trailing ``VARIADIC <array_expr>`` in ``concat``/``concat_ws``/``format``."""
    if not raw_args:
        return raw_args
    last = raw_args[-1]
    if last and last[0].kind == "IDENT" and not last[0].quoted and normalize_ident(last[0].value) == "variadic":
        elems = _eval_pg_array_elements(last[1:])
        if elems is None:
            return None
        expanded = list(raw_args[:-1])
        for el in elems:
            if el is None:
                expanded.append([Token("IDENT", "null", quoted=False)])
            else:
                expanded.append([Token("STR", el, quoted=True)])
        return expanded
    return raw_args


def _eval_const_scalar(toks: list[Token]) -> tuple[str, object] | None:
    """Evaluate a constant scalar (str, int, bool, or null) for CASE comparisons."""
    if _is_sql_null(toks):
        return ("null", None)
    s = _single_str(toks)
    if s is not None:
        return ("str", s)
    iv = _eval_int_expr(toks)
    if iv is not None:
        return ("int", iv)
    cleaned = _strip_benign_casts(toks)
    if len(cleaned) == 1 and cleaned[0].kind == "IDENT" and not cleaned[0].quoted:
        w = normalize_ident(cleaned[0].value)
        if w == "true":
            return ("bool", True)
        if w == "false":
            return ("bool", False)
    return None


def _coerce_comparable_pair(
    lhs: tuple[str, object], rhs: tuple[str, object]
) -> tuple[object, object] | None:
    """Coerce two non-null constant scalars to a comparable Python pair (handling
    numeric-string rows from ``VALUES`` compared against ``NUM`` literals)."""
    if lhs[0] == "null" or rhs[0] == "null":
        return None
    if lhs[0] == rhs[0]:
        return lhs[1], rhs[1]
    if lhs[0] == "int" and rhs[0] == "str" and isinstance(rhs[1], str):
        iv = _parse_pg_int(rhs[1].strip())
        if iv is not None:
            return lhs[1], iv
    if lhs[0] == "str" and rhs[0] == "int" and isinstance(lhs[1], str):
        iv = _parse_pg_int(lhs[1].strip())
        if iv is not None:
            return iv, rhs[1]
    return None


def _eval_sql_like(text: str, pat: str, esc: str = "\\", *, case_insensitive: bool = False) -> bool | None:
    if len(esc) != 1 or len(text) > 4096 or len(pat) > 256:
        return None
    buf: list[str] = ["\\A"]
    i, n = 0, len(pat)
    while i < n:
        ch = pat[i]
        if ch == esc and i + 1 < n:
            buf.append(re.escape(pat[i + 1]))
            i += 2
            continue
        if ch == "%":
            buf.append(".*")
        elif ch == "_":
            buf.append(".")
        else:
            buf.append(re.escape(ch))
        i += 1
    buf.append("\\Z")
    flags = re.DOTALL | (re.IGNORECASE if case_insensitive else 0)
    return re.match("".join(buf), text, flags=flags) is not None


def _eval_sql_similar_to(text: str, pat: str, esc: str = "\\") -> bool | None:
    """Evaluate SQL/PG18 ``text SIMILAR TO pat [ESCAPE esc]`` safely."""
    if len(esc) != 1 or len(text) > 4096 or len(pat) > 256:
        return None
    buf: list[str] = ["\\A(?:"]
    in_class = False
    i, n = 0, len(pat)
    while i < n:
        ch = pat[i]
        if not in_class and ch == esc and i + 1 < n:
            buf.append(re.escape(pat[i + 1]))
            i += 2
            continue
        if ch == "[":
            in_class = True
            buf.append(ch)
        elif ch == "]":
            in_class = False
            buf.append(ch)
        elif not in_class and ch == "%":
            buf.append(".*")
        elif not in_class and ch == "_":
            buf.append(".")
        else:
            buf.append(ch)
        i += 1
    buf.append(")\\Z")
    try:
        return re.match("".join(buf), text, flags=re.DOTALL) is not None
    except re.error:
        return None


def _eval_scalar_cmp_op(op: str, lhs: tuple[str, object], rhs: tuple[str, object]) -> bool | None:
    if lhs[0] == "null" or rhs[0] == "null":
        return None
    if op in ("~", "~*", "!~", "!~*"):
        if lhs[0] != "str" or rhs[0] != "str":
            return None
        s0, pat = str(lhs[1]), str(rhs[1])
        if len(s0) > 4096 or len(pat) > 256:
            return None
        flags = re.IGNORECASE if "*" in op else 0
        try:
            matched = re.search(pat, s0, flags=flags) is not None
        except re.error:
            return None
        return (not matched) if op.startswith("!") else matched
    if op in ("~~", "~~*", "!~~", "like", "ilike"):
        if lhs[0] != "str" or rhs[0] != "str":
            return None
        matched = _eval_sql_like(str(lhs[1]), str(rhs[1]), case_insensitive=("*" in op or op == "ilike"))
        if matched is None:
            return None
        return (not matched) if op.startswith("!") else matched
    pair = _coerce_comparable_pair(lhs, rhs)
    if pair is None:
        return None
    lv, rv = pair
    if op == "=":
        return lv == rv
    if op in ("<>", "!="):
        return lv != rv
    if op == "<":
        return lv < rv  # type: ignore[operator]
    if op == "<=":
        return lv <= rv  # type: ignore[operator]
    if op == ">":
        return lv > rv  # type: ignore[operator]
    if op == ">=":
        return lv >= rv  # type: ignore[operator]
    return None


def _eval_quantified_array_cmp(
    op: str, lhs_toks: list[Token], rhs_toks: list[Token]
) -> bool | None:
    """If ``rhs_toks`` is ``(ANY | SOME | ALL) (<array_expr>)``, evaluate ``lhs <op> ANY/ALL (arr)``."""
    if (
        len(rhs_toks) >= 3
        and rhs_toks[0].kind == "IDENT"
        and not rhs_toks[0].quoted
        and normalize_ident(rhs_toks[0].value) in ("any", "some", "all")
        and rhs_toks[1] == Token("OP", "(")
        and _find_matching_paren(rhs_toks, 1) == len(rhs_toks) - 1
    ):
        quant = normalize_ident(rhs_toks[0].value)
        elems = _eval_pg_array_elements(rhs_toks[2:-1])
        if elems is None:
            return None
        lhs = _eval_const_scalar(lhs_toks)
        if lhs is None:
            return None
        if not elems:
            return True if quant == "all" else False
        saw_null = False
        for el in elems:
            el_sc: tuple[str, object] = ("null", None) if el is None else ("str", el)
            c = _eval_scalar_cmp_op(op, lhs, el_sc)
            if c is None:
                saw_null = True
                continue
            if quant in ("any", "some") and c is True:
                return True
            if quant == "all" and c is False:
                return False
        if saw_null:
            return None
        return True if quant == "all" else False
    return None


def _eval_const_bool(toks: list[Token]) -> bool | None:
    """Evaluate a constant boolean condition supporting ``OR``, ``AND``, ``NOT``,
    ``IS [NOT] NULL``, ``IS [NOT] TRUE|FALSE``, ``IS [NOT] DISTINCT FROM``,
    ``[NOT] BETWEEN ... AND ...``, ``[NOT] IN (...)``, ``[NOT] LIKE|ILIKE``,
    ``[NOT] SIMILAR TO``, regex ``~``/``~*``/``!~``/``!~*``, ``ANY``/``SOME``/``ALL``,
    and binary comparisons."""
    cleaned = _strip_benign_casts(toks)
    while (
        len(cleaned) >= 3
        and cleaned[0] == Token("OP", "(")
        and _find_matching_paren(cleaned, 0) == len(cleaned) - 1
    ):
        cleaned = _strip_benign_casts(cleaned[1:-1])
    if not cleaned:
        return None

    # 1. Lowest precedence: top-level `OR`
    depth = 0
    for idx, tk in enumerate(cleaned):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted and normalize_ident(tk.value) == "or":
            lhs = _eval_const_bool(cleaned[:idx])
            rhs = _eval_const_bool(cleaned[idx + 1 :])
            if lhs is True or rhs is True:
                return True
            if lhs is False and rhs is False:
                return False
            return None

    # 2. Next precedence: top-level `AND` (ignoring the `AND` that belongs to `BETWEEN ... AND ...`)
    depth = 0
    between_pending = False
    for idx, tk in enumerate(cleaned):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
            kw = normalize_ident(tk.value)
            if kw == "between":
                between_pending = True
            elif kw == "and":
                if between_pending:
                    between_pending = False
                    continue
                lhs = _eval_const_bool(cleaned[:idx])
                rhs = _eval_const_bool(cleaned[idx + 1 :])
                if lhs is False or rhs is False:
                    return False
                if lhs is True and rhs is True:
                    return True
                return None

    # 3. Prefix `NOT`
    if (
        len(cleaned) >= 2
        and cleaned[0].kind == "IDENT"
        and not cleaned[0].quoted
        and normalize_ident(cleaned[0].value) == "not"
    ):
        sub = _eval_const_bool(cleaned[1:])
        return (not sub) if sub is not None else None

    # 4. Postfix `IS [NOT] (NULL | TRUE | FALSE)` at depth 0
    depth = 0
    is_idx = -1
    for idx, tk in enumerate(cleaned):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted and normalize_ident(tk.value) == "is":
            is_idx = idx
    if is_idx != -1 and is_idx + 1 < len(cleaned):
        neg = False
        r_idx = is_idx + 1
        if cleaned[r_idx].kind == "IDENT" and not cleaned[r_idx].quoted and normalize_ident(cleaned[r_idx].value) == "not":
            neg = True
            r_idx += 1
        # `IS [NOT] DISTINCT FROM`
        if (
            r_idx + 2 < len(cleaned)
            and cleaned[r_idx].kind == "IDENT"
            and not cleaned[r_idx].quoted
            and normalize_ident(cleaned[r_idx].value) == "distinct"
            and _is_kw(cleaned[r_idx + 1], "from")
        ):
            lv = _eval_const_scalar(cleaned[:is_idx])
            rv = _eval_const_scalar(cleaned[r_idx + 2 :])
            if lv is not None and rv is not None:
                if lv[0] == "null" and rv[0] == "null":
                    is_dist = False
                elif lv[0] == "null" or rv[0] == "null":
                    is_dist = True
                else:
                    pair = _coerce_comparable_pair(lv, rv)
                    if pair is None:
                        return None
                    is_dist = pair[0] != pair[1]
                return (not is_dist) if neg else is_dist
        if r_idx == len(cleaned) - 1 and cleaned[r_idx].kind == "IDENT" and not cleaned[r_idx].quoted:
            pred = normalize_ident(cleaned[r_idx].value)
            lhs_toks = cleaned[:is_idx]
            if pred == "null":
                lhs_val = _eval_const_scalar(lhs_toks)
                if lhs_val is not None:
                    res = lhs_val[0] == "null"
                    return (not res) if neg else res
                lhs_b = _eval_const_bool(lhs_toks)
                if lhs_b is not None:
                    return True if neg else False
            elif pred in ("true", "false"):
                target_b = pred == "true"
                lhs_b = _eval_const_bool(lhs_toks)
                if lhs_b is None:
                    lhs_val = _eval_const_scalar(lhs_toks)
                    if lhs_val is not None and lhs_val[0] == "null":
                        return True if neg else False
                else:
                    res = lhs_b is target_b
                    return (not res) if neg else res

    # 5. Bare boolean literal
    if len(cleaned) == 1 and cleaned[0].kind == "IDENT" and not cleaned[0].quoted:
        w = normalize_ident(cleaned[0].value)
        if w == "true":
            return True
        if w == "false":
            return False

    # 5b. `[NOT] BETWEEN [SYMMETRIC|ASYMMETRIC] <lo> AND <hi>` at depth 0
    depth = 0
    for idx, tk in enumerate(cleaned):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted and normalize_ident(tk.value) == "between":
            neg = (
                idx >= 1
                and cleaned[idx - 1].kind == "IDENT"
                and not cleaned[idx - 1].quoted
                and normalize_ident(cleaned[idx - 1].value) == "not"
            )
            lhs_toks = cleaned[: idx - 1] if neg else cleaned[:idx]
            r_start = idx + 1
            symmetric = False
            if r_start < len(cleaned) and cleaned[r_start].kind == "IDENT" and not cleaned[r_start].quoted:
                mod = normalize_ident(cleaned[r_start].value)
                if mod == "symmetric":
                    symmetric = True
                    r_start += 1
                elif mod == "asymmetric":
                    r_start += 1
            ad = 0
            and_idx = -1
            for ak in range(r_start, len(cleaned)):
                if cleaned[ak] == Token("OP", "("):
                    ad += 1
                elif cleaned[ak] == Token("OP", ")"):
                    ad = max(0, ad - 1)
                elif ad == 0 and cleaned[ak].kind == "IDENT" and not cleaned[ak].quoted and normalize_ident(cleaned[ak].value) == "and":
                    and_idx = ak
                    break
            if and_idx != -1:
                lv = _eval_const_scalar(lhs_toks)
                lov = _eval_const_scalar(cleaned[r_start:and_idx])
                hiv = _eval_const_scalar(cleaned[and_idx + 1 :])
                if lv is not None and lov is not None and hiv is not None:
                    p1 = _coerce_comparable_pair(lv, lov)
                    p2 = _coerce_comparable_pair(lv, hiv)
                    if p1 is not None and p2 is not None:
                        v_val, lo_val = p1
                        _, hi_val = p2
                        if symmetric and lo_val > hi_val:  # type: ignore[operator]
                            lo_val, hi_val = hi_val, lo_val
                        res = lo_val <= v_val <= hi_val  # type: ignore[operator]
                        return (not res) if neg else res
            return None

    # 5c. `<lhs> [NOT] IN (<v1>, <v2>, ...)` at depth 0
    depth = 0
    for idx, tk in enumerate(cleaned):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif (
            depth == 0
            and tk.kind == "IDENT"
            and not tk.quoted
            and normalize_ident(tk.value) == "in"
            and idx + 1 < len(cleaned)
            and cleaned[idx + 1] == Token("OP", "(")
            and _find_matching_paren(cleaned, idx + 1) == len(cleaned) - 1
        ):
            neg = (
                idx >= 1
                and cleaned[idx - 1].kind == "IDENT"
                and not cleaned[idx - 1].quoted
                and normalize_ident(cleaned[idx - 1].value) == "not"
            )
            lhs_toks = cleaned[: idx - 1] if neg else cleaned[:idx]
            lv = _eval_const_scalar(lhs_toks)
            if lv is None or lv[0] == "null":
                return None
            items = _split_call_args(cleaned[idx + 2 : -1])
            found = False
            saw_null = False
            for item in items:
                iv = _eval_const_scalar(item)
                if iv is None:
                    return None
                if iv[0] == "null":
                    saw_null = True
                    continue
                pair = _coerce_comparable_pair(lv, iv)
                if pair is None:
                    return None
                if pair[0] == pair[1]:
                    found = True
            if found:
                return False if neg else True
            if saw_null:
                return None
            return True if neg else False

    # 5d. `<lhs> [NOT] (LIKE | ILIKE) <pat> [ESCAPE <esc>]` at depth 0
    depth = 0
    for idx, tk in enumerate(cleaned):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif (
            depth == 0
            and tk.kind == "IDENT"
            and not tk.quoted
            and normalize_ident(tk.value) in ("like", "ilike")
        ):
            is_ilike = normalize_ident(tk.value) == "ilike"
            neg = (
                idx >= 1
                and cleaned[idx - 1].kind == "IDENT"
                and not cleaned[idx - 1].quoted
                and normalize_ident(cleaned[idx - 1].value) == "not"
            )
            lhs_toks = cleaned[: idx - 1] if neg else cleaned[:idx]
            rhs_toks = cleaned[idx + 1 :]
            q_like = _eval_quantified_array_cmp("ilike" if is_ilike else "like", lhs_toks, rhs_toks)
            if q_like is not None:
                return (not q_like) if neg else q_like
            esc_idx = -1
            ed = 0
            for ek, et in enumerate(rhs_toks):
                if et == Token("OP", "("):
                    ed += 1
                elif et == Token("OP", ")"):
                    ed = max(0, ed - 1)
                elif ed == 0 and et.kind == "IDENT" and not et.quoted and normalize_ident(et.value) == "escape":
                    esc_idx = ek
                    break
            pat_toks = rhs_toks[:esc_idx] if esc_idx != -1 else rhs_toks
            esc_s = _single_str(rhs_toks[esc_idx + 1 :]) if esc_idx != -1 else "\\"
            s0 = _single_str(lhs_toks)
            pat_s = _single_str(pat_toks)
            if s0 is not None and pat_s is not None and esc_s is not None:
                matched = _eval_sql_like(s0, pat_s, esc_s, case_insensitive=is_ilike)
                if matched is not None:
                    return (not matched) if neg else matched
            return None

    # 5e. `<lhs> [NOT] SIMILAR TO <pat> [ESCAPE <esc>]` at depth 0
    depth = 0
    for idx, tk in enumerate(cleaned):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif (
            depth == 0
            and idx + 1 < len(cleaned)
            and _is_kw(tk, "similar")
            and _is_kw(cleaned[idx + 1], "to")
        ):
            neg = (
                idx >= 1
                and cleaned[idx - 1].kind == "IDENT"
                and not cleaned[idx - 1].quoted
                and normalize_ident(cleaned[idx - 1].value) == "not"
            )
            lhs_toks = cleaned[: idx - 1] if neg else cleaned[:idx]
            rhs_toks = cleaned[idx + 2 :]
            esc_idx = -1
            ed = 0
            for ek, et in enumerate(rhs_toks):
                if et == Token("OP", "("):
                    ed += 1
                elif et == Token("OP", ")"):
                    ed = max(0, ed - 1)
                elif ed == 0 and et.kind == "IDENT" and not et.quoted and normalize_ident(et.value) == "escape":
                    esc_idx = ek
                    break
            pat_toks = rhs_toks[:esc_idx] if esc_idx != -1 else rhs_toks
            esc_s = _single_str(rhs_toks[esc_idx + 1 :]) if esc_idx != -1 else "\\"
            s0 = _single_str(lhs_toks)
            pat_s = _single_str(pat_toks)
            if s0 is not None and pat_s is not None and esc_s is not None:
                matched = _eval_sql_similar_to(s0, pat_s, esc_s)
                if matched is not None:
                    return (not matched) if neg else matched
            return None

    # 6. Binary & quantified comparisons at depth 0: =, <>, !=, <, <=, >, >=, ~, ~*, !~, !~*, ~~, ~~*, !~~
    depth = 0
    for idx, tk in enumerate(cleaned):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tk.kind == "OP" and tk.value in (
            "=", "<>", "!=", "<", "<=", ">", ">=",
            "~", "~*", "!~", "!~*", "~~", "~~*", "!~~",
        ):
            lhs_toks = cleaned[:idx]
            rhs_toks = cleaned[idx + 1 :]
            q_res = _eval_quantified_array_cmp(tk.value, lhs_toks, rhs_toks)
            if q_res is not None:
                return q_res
            lhs = _eval_const_scalar(lhs_toks)
            rhs = _eval_const_scalar(rhs_toks)
            if lhs is None or rhs is None:
                return None
            return _eval_scalar_cmp_op(tk.value, lhs, rhs)
    return None


def _eval_sql_case(inner: list[Token]) -> str | object | None:
    """Fold constant ``CASE [expr] WHEN ... THEN ... [ELSE ...] END`` (inner omits CASE/END)."""
    # Split top-level WHEN / THEN / ELSE clauses (accounting for nested CASE..END and parens)
    depth = 0
    case_depth = 0
    marks: list[tuple[str, int]] = []
    for idx, tk in enumerate(inner):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
            kw = normalize_ident(tk.value)
            if kw == "case":
                case_depth += 1
            elif kw == "end":
                case_depth = max(0, case_depth - 1)
            elif case_depth == 0 and kw in ("when", "then", "else"):
                marks.append((kw, idx))
    if not marks or marks[0][0] != "when":
        return None
    head_toks = inner[: marks[0][1]]
    head_val = _eval_const_scalar(head_toks) if head_toks else None
    if head_toks and head_val is None:
        return None

    else_toks: list[Token] | None = None
    pairs: list[tuple[list[Token], list[Token]]] = []
    m_idx = 0
    while m_idx < len(marks):
        kind, pos = marks[m_idx]
        if kind == "when":
            if m_idx + 1 >= len(marks) or marks[m_idx + 1][0] != "then":
                return None
            then_pos = marks[m_idx + 1][1]
            end_pos = marks[m_idx + 2][1] if m_idx + 2 < len(marks) else len(inner)
            pairs.append((inner[pos + 1 : then_pos], inner[then_pos + 1 : end_pos]))
            m_idx += 2
        elif kind == "else":
            else_toks = inner[pos + 1 :]
            break
        else:
            return None

    for w_toks, t_toks in pairs:
        if head_val is None:
            cond = _eval_const_bool(w_toks)
            if cond is None:
                return None
            matched = cond
        else:
            wv = _eval_const_scalar(w_toks)
            if wv is None:
                return None
            matched = (head_val[0] != "null" and wv[0] != "null" and head_val == wv)
        if matched:
            if _is_sql_null(t_toks):
                return _SQL_NULL
            return _single_str(t_toks)

    if else_toks is not None:
        if _is_sql_null(else_toks):
            return _SQL_NULL
        return _single_str(else_toks)
    return _SQL_NULL


def _find_matching_bracket(tokens: list[Token], open_idx: int) -> int | None:
    depth = 0
    for i in range(open_idx, len(tokens)):
        if tokens[i] == Token("OP", "["):
            depth += 1
        elif tokens[i] == Token("OP", "]"):
            depth -= 1
            if depth == 0:
                return i
    return None


def _parse_pg_array_literal(lit: str) -> list[str | None] | None:
    """Faithfully parse a PostgreSQL array text literal (e.g. ``'{"p,o",int}'``,
    ``'{"a\\"b",NULL,"NULL"}'``, ``'[1:2]={po,int}'``) without breaking on
    commas inside quoted elements."""
    s = lit.strip()
    # Skip optional PG dimension prefix `[lo:hi][...]=`
    pos = 0
    n = len(s)
    if pos < n and s[pos] == "[":
        while pos < n and s[pos] == "[":
            end_b = s.find("]", pos + 1)
            if end_b == -1:
                return None
            pos = end_b + 1
        if pos >= n or s[pos] != "=":
            return None
        pos += 1
        while pos < n and s[pos].isspace():
            pos += 1
    if pos >= n or s[pos] != "{" or not s.endswith("}"):
        return None

    def _parse_brace(idx: int) -> tuple[list[str | None], int] | None:
        if idx >= n or s[idx] != "{":
            return None
        idx += 1
        while idx < n and s[idx].isspace():
            idx += 1
        out: list[str | None] = []
        if idx < n and s[idx] == "}":
            return out, idx + 1
        while idx < n:
            while idx < n and s[idx].isspace():
                idx += 1
            if idx >= n:
                return None
            if s[idx] == "{":
                nested = _parse_brace(idx)
                if nested is None:
                    return None
                sub_elems, idx = nested
                out.extend(sub_elems)
            elif s[idx] == '"':
                idx += 1
                buf: list[str] = []
                closed = False
                while idx < n:
                    ch = s[idx]
                    if ch == "\\" and idx + 1 < n:
                        buf.append(s[idx + 1])
                        idx += 2
                        continue
                    if ch == '"':
                        idx += 1
                        closed = True
                        break
                    buf.append(ch)
                    idx += 1
                if not closed:
                    return None
                out.append("".join(buf))
            else:
                buf = []
                had_escape = False
                while idx < n and s[idx] not in (",", "}"):
                    ch = s[idx]
                    if ch == "\\" and idx + 1 < n:
                        had_escape = True
                        buf.append(s[idx + 1])
                        idx += 2
                        continue
                    buf.append(ch)
                    idx += 1
                raw_el = "".join(buf).rstrip()
                if not had_escape and raw_el.upper() == "NULL":
                    out.append(None)
                else:
                    out.append(raw_el)
            while idx < n and s[idx].isspace():
                idx += 1
            if idx < n and s[idx] == ",":
                idx += 1
                continue
            if idx < n and s[idx] == "}":
                return out, idx + 1
            return None
        return None

    parsed = _parse_brace(pos)
    if parsed is None:
        return None
    elems, end_pos = parsed
    if end_pos != n:
        return None
    return elems


def _eval_pg_parse_ident(s: str, strict: bool = True) -> list[str] | None:
    """Evaluate PG18 ``parse_ident(qualified_identifier text [, strict_mode boolean]) -> text[]``."""
    out: list[str] = []
    i, n = 0, len(s)
    while True:
        while i < n and s[i] in _PG_ASCII_WS:
            i += 1
        if i >= n:
            return None
        if s[i] == '"':
            i += 1
            buf: list[str] = []
            closed = False
            while i < n:
                if s[i] == '"':
                    if i + 1 < n and s[i + 1] == '"':
                        buf.append('"')
                        i += 2
                        continue
                    i += 1
                    closed = True
                    break
                buf.append(s[i])
                i += 1
            if not closed or not buf:
                return None
            out.append("".join(buf))
        else:
            start = i
            while i < n and s[i] not in _PG_ASCII_WS and s[i] not in (".", '"'):
                i += 1
            seg = s[start:i]
            if not seg:
                return None
            # PG18 ASCII-only downcasing for unquoted identifiers
            out.append("".join(ch.lower() if "A" <= ch <= "Z" else ch for ch in seg))
        while i < n and s[i] in _PG_ASCII_WS:
            i += 1
        if i < n and s[i] == ".":
            i += 1
            continue
        break
    if strict and i < n:
        return None
    return out if out else None


def _eval_array_subscript_or_slice(
    elems: list[str | None], sub_toks: list[Token]
) -> tuple[str, object] | None:
    """Evaluate PG18 1-based array subscript ``[i]`` or slice ``[lo:hi]``."""
    colon_idx = -1
    depth = 0
    for idx, tk in enumerate(sub_toks):
        if tk in (Token("OP", "("), Token("OP", "[")):
            depth += 1
        elif tk in (Token("OP", ")"), Token("OP", "]")):
            depth = max(0, depth - 1)
        elif depth == 0 and tk == Token("OP", ":"):
            colon_idx = idx
            break
    if colon_idx != -1:
        lo_toks = sub_toks[:colon_idx]
        hi_toks = sub_toks[colon_idx + 1 :]
        lo = _eval_int_expr(lo_toks) if lo_toks else 1
        hi = _eval_int_expr(hi_toks) if hi_toks else len(elems)
        if lo is None or hi is None:
            return None
        s0 = max(0, lo - 1)
        e0 = min(len(elems), hi)
        return ("arr", elems[s0:e0] if s0 < e0 else [])
    arr_idx = _eval_int_expr(sub_toks)
    if arr_idx is None:
        return None
    if 1 <= arr_idx <= len(elems) and elems[arr_idx - 1] is not None:
        return ("str", elems[arr_idx - 1])
    return ("null", None)


def _eval_pg_array_elements(
    toks: list[Token],
    ctes: dict[str, tuple[list[str], list[list[str | None]]]] | None = None,
) -> list[str | None] | None:
    cleaned = _strip_benign_casts(toks)
    # Strip balanced outer parens `(ARRAY[...])`, `(regexp_match(...))`, `(string_to_array(...))`
    while (
        len(cleaned) >= 3
        and cleaned[0] == Token("OP", "(")
        and _find_matching_paren(cleaned, 0) == len(cleaned) - 1
    ):
        cleaned = _strip_benign_casts(cleaned[1:-1])
    # Strip trailing `:: [pg_catalog.] <safe_type> [(typmod)] []`
    if len(cleaned) >= 5 and cleaned[-2] == Token("OP", "[") and cleaned[-1] == Token("OP", "]"):
        for cast_idx in range(len(cleaned) - 4, -1, -1):
            if cleaned[cast_idx] == Token("OP", "::"):
                end_cast = _match_safe_cast_at(cleaned[:-2], cast_idx)
                if end_cast == len(cleaned) - 2:
                    cleaned = cleaned[:cast_idx]
                break
    # Strip trailing PG array alias `:: [pg_catalog.] _<safe_type>` (e.g. `::_text`, `::pg_catalog._varchar`)
    if len(cleaned) >= 3 and cleaned[-1].kind == "IDENT":
        t_norm = normalize_ident(cleaned[-1].value)
        if t_norm.startswith("_") and t_norm.lstrip("_") in _SAFE_CAST_TYPES:
            if cleaned[-2] == Token("OP", "::"):
                cleaned = cleaned[:-2]
            elif (
                len(cleaned) >= 5
                and cleaned[-2] == Token("OP", ".")
                and cleaned[-3].kind == "IDENT"
                and normalize_ident(cleaned[-3].value) == "pg_catalog"
                and cleaned[-4] == Token("OP", "::")
            ):
                cleaned = cleaned[:-4]
    while (
        len(cleaned) >= 3
        and cleaned[0] == Token("OP", "(")
        and _find_matching_paren(cleaned, 0) == len(cleaned) - 1
    ):
        cleaned = _strip_benign_casts(cleaned[1:-1])

    # Trailing array slice `<array_expr>[lo:hi]`
    if len(cleaned) >= 4 and cleaned[-1] == Token("OP", "]"):
        b_depth = 0
        open_br = -1
        for k in range(len(cleaned) - 1, -1, -1):
            if cleaned[k] == Token("OP", "]"):
                b_depth += 1
            elif cleaned[k] == Token("OP", "["):
                b_depth -= 1
                if b_depth == 0:
                    open_br = k
                    break
        if open_br > 0 and not (
            open_br == 1 and cleaned[0].kind == "IDENT" and normalize_ident(cleaned[0].value) == "array"
        ):
            sub_toks = cleaned[open_br + 1 : -1]
            if any(t == Token("OP", ":") for t in sub_toks):
                base_elems = _eval_pg_array_elements(cleaned[:open_br], ctes=ctes)
                if base_elems is not None:
                    res_sl = _eval_array_subscript_or_slice(base_elems, sub_toks)
                    if res_sl is not None and res_sl[0] == "arr" and isinstance(res_sl[1], list):
                        return res_sl[1]

    # Top-level array concatenation: `ARRAY[...] || ARRAY[...]`, `ARRAY[...] || 'x'`, `'x' || ARRAY[...]`
    cat_parts: list[list[Token]] = []
    cur_part: list[Token] = []
    c_depth = 0
    for tk in cleaned:
        if tk in (Token("OP", "("), Token("OP", "[")):
            c_depth += 1
            cur_part.append(tk)
        elif tk in (Token("OP", ")"), Token("OP", "]")):
            c_depth = max(0, c_depth - 1)
            cur_part.append(tk)
        elif c_depth == 0 and tk == Token("OP", "||"):
            cat_parts.append(cur_part)
            cur_part = []
        else:
            cur_part.append(tk)
    if cat_parts:
        cat_parts.append(cur_part)
        combined: list[str | None] = []
        saw_array = False
        for seg in cat_parts:
            if not seg:
                return None
            sub_elems = _eval_pg_array_elements(seg, ctes=ctes)
            if sub_elems is not None:
                saw_array = True
                combined.extend(sub_elems)
            elif _is_sql_null(seg):
                combined.append(None)
            else:
                s_el = _single_str(seg)
                if s_el is not None:
                    combined.append(s_el)
                else:
                    iv_el = _eval_int_expr(seg)
                    if iv_el is None:
                        return None
                    combined.append(str(iv_el))
        if saw_array:
            return combined
        return None

    # Scalar array subquery: `ARRAY(SELECT ...)` / `ARRAY(VALUES ...)` / `ARRAY(WITH ... SELECT ...)`
    if (
        len(cleaned) >= 4
        and cleaned[0].kind == "IDENT"
        and normalize_ident(cleaned[0].value) == "array"
        and cleaned[1] == Token("OP", "(")
        and _find_matching_paren(cleaned, 1) == len(cleaned) - 1
    ):
        sub_q = cleaned[2:-1]
        sub_tbl = _eval_const_query_table(sub_q, outer_ctes=ctes)
        if sub_tbl is not None:
            _, q_rows = sub_tbl
            return [r[0] if r else None for r in q_rows]
        return None

    # Array-returning built-ins: `string_to_array`, `regexp_match`, `regexp_split_to_array`,
    # `array_cat`, `array_append`, `array_prepend`, `array_remove`, `array_replace`,
    # `trim_array`, `parse_ident`
    fn_start = 0
    if (
        len(cleaned) >= 4
        and cleaned[0].kind == "IDENT"
        and normalize_ident(cleaned[0].value) == "pg_catalog"
        and cleaned[1] == Token("OP", ".")
    ):
        fn_start = 2
    if (
        fn_start + 2 < len(cleaned)
        and cleaned[fn_start].kind == "IDENT"
        and cleaned[fn_start + 1] == Token("OP", "(")
        and _find_matching_paren(cleaned, fn_start + 1) == len(cleaned) - 1
    ):
        arr_fn = normalize_ident(cleaned[fn_start].value)
        fargs = _split_call_args(cleaned[fn_start + 2 : -1])

        def _eval_elem_arg(atoks: list[Token]) -> tuple[bool, str | None]:
            if _is_sql_null(atoks):
                return True, None
            sv = _single_str(atoks)
            if sv is not None:
                return True, sv
            iv = _eval_int_expr(atoks)
            if iv is not None:
                return True, str(iv)
            return False, None

        if arr_fn == "array_cat" and len(fargs) == 2:
            e0 = _eval_pg_array_elements(fargs[0], ctes=ctes)
            e1 = _eval_pg_array_elements(fargs[1], ctes=ctes)
            if e0 is not None and e1 is not None:
                return e0 + e1
            return None
        if arr_fn == "array_append" and len(fargs) == 2:
            e0 = _eval_pg_array_elements(fargs[0], ctes=ctes)
            ok1, v1 = _eval_elem_arg(fargs[1])
            if e0 is not None and ok1:
                return e0 + [v1]
            return None
        if arr_fn == "array_prepend" and len(fargs) == 2:
            e1 = _eval_pg_array_elements(fargs[1], ctes=ctes)
            ok0, v0 = _eval_elem_arg(fargs[0])
            if e1 is not None and ok0:
                return [v0] + e1
            return None
        if arr_fn == "array_remove" and len(fargs) == 2:
            e0 = _eval_pg_array_elements(fargs[0], ctes=ctes)
            ok1, v1 = _eval_elem_arg(fargs[1])
            if e0 is not None and ok1:
                return [x for x in e0 if x != v1]
            return None
        if arr_fn == "array_replace" and len(fargs) == 3:
            e0 = _eval_pg_array_elements(fargs[0], ctes=ctes)
            ok1, old_v = _eval_elem_arg(fargs[1])
            ok2, new_v = _eval_elem_arg(fargs[2])
            if e0 is not None and ok1 and ok2:
                return [new_v if x == old_v else x for x in e0]
            return None
        if arr_fn == "trim_array" and len(fargs) == 2:
            e0 = _eval_pg_array_elements(fargs[0], ctes=ctes)
            cnt = _eval_int_expr(fargs[1])
            if e0 is not None and cnt is not None and 0 <= cnt <= len(e0):
                return e0[: len(e0) - cnt] if cnt > 0 else list(e0)
            return None
        if arr_fn == "parse_ident" and 1 <= len(fargs) <= 2:
            s0 = _single_str(fargs[0])
            if s0 is None:
                return None
            strict = True
            if len(fargs) == 2:
                b1 = _eval_const_bool(fargs[1])
                if b1 is None:
                    return None
                strict = b1
            parsed_id = _eval_pg_parse_ident(s0, strict=strict)
            return list(parsed_id) if parsed_id is not None else None
        if arr_fn == "string_to_array" and 2 <= len(fargs) <= 3:
            s0 = _single_str(fargs[0])
            if s0 is None:
                return None
            null_s = _single_str(fargs[2]) if len(fargs) == 3 else None
            if _is_sql_null(fargs[1]):
                parts: list[str | None] = list(s0)
            else:
                delim = _single_str(fargs[1])
                if delim is None:
                    return None
                if delim == "":
                    parts = [s0] if s0 else []
                elif s0 == "":
                    parts = []
                else:
                    parts = list(s0.split(delim))
            if null_s is not None:
                parts = [None if p == null_s else p for p in parts]
            return parts
        if arr_fn == "regexp_match" and 2 <= len(fargs) <= 3:
            s0 = _single_str(fargs[0])
            pat = _single_str(fargs[1])
            flags_s = _single_str(fargs[2]) if len(fargs) == 3 else ""
            if s0 is None or pat is None or flags_s is None or len(s0) > 4096 or len(pat) > 256:
                return None
            re_flags = re.IGNORECASE if "i" in flags_s else 0
            try:
                m = re.search(pat, s0, flags=re_flags)
            except re.error:
                return None
            if m is None:
                return None
            if m.lastindex and m.lastindex >= 1:
                return [m.group(k) for k in range(1, m.lastindex + 1)]
            return [m.group(0)]
        if arr_fn == "regexp_split_to_array" and 2 <= len(fargs) <= 3:
            s0 = _single_str(fargs[0])
            pat = _single_str(fargs[1])
            flags_s = _single_str(fargs[2]) if len(fargs) == 3 else ""
            if s0 is None or pat is None or flags_s is None or len(s0) > 4096 or len(pat) > 256:
                return None
            re_flags = re.IGNORECASE if "i" in flags_s else 0
            try:
                return list(re.split(pat, s0, flags=re_flags))
            except re.error:
                return None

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
    if lit is not None:
        return _parse_pg_array_literal(lit)
    return None


def _parse_json_doc_str(raw: str) -> tuple[bool, object]:
    try:
        return True, json.loads(raw)
    except (ValueError, TypeError):
        return False, None


def _json_extract_step(obj: object, key: str | int) -> tuple[bool, object]:
    if isinstance(obj, dict) and isinstance(key, str):
        return (True, obj[key]) if key in obj else (True, None)
    if isinstance(obj, list) and isinstance(key, int):
        idx = key if key >= 0 else len(obj) + key
        return (True, obj[idx]) if 0 <= idx < len(obj) else (True, None)
    return True, None


def _json_val_to_text(val: object) -> str | None:
    if val is None:
        return None
    if isinstance(val, str):
        return val
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    return json.dumps(val, separators=(",", ":"))


def _match_json_cast_at(toks: list[Token], start: int) -> int | None:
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
    if j < n and toks[j].kind == "IDENT" and normalize_ident(toks[j].value) in ("json", "jsonb"):
        return j + 1
    return None


def _match_json_atom_at(toks: list[Token], start: int) -> tuple[str, int, bool] | None:
    """If ``toks[start:]`` begins with a constant JSON/JSONB literal atom
    (``'...'::json[b]``, ``json[b] '...'``, ``CAST('...' AS json[b])``,
    parenthesized versions, or a bare ``STR``), return ``(raw_json_str, next_idx, explicit_json)``."""
    n = len(toks)
    if start >= n:
        return None
    if toks[start] == Token("OP", "("):
        cl = _find_matching_paren(toks, start)
        if cl is not None:
            inner_res = _match_json_atom_at(toks[start + 1 : cl], 0)
            if inner_res is not None and inner_res[1] == (cl - start - 1):
                nxt = cl + 1
                jc = _match_json_cast_at(toks, nxt)
                if jc is not None:
                    return inner_res[0], jc, True
                return inner_res[0], nxt, inner_res[2]
        return None
    if toks[start].kind == "STR":
        jc = _match_json_cast_at(toks, start + 1)
        if jc is not None:
            return toks[start].value, jc, True
        return toks[start].value, start + 1, False
    if toks[start].kind == "IDENT":
        str_idx = _match_typed_literal_prefix(toks, start, frozenset({"json", "jsonb"}))
        if str_idx is not None:
            return toks[str_idx].value, str_idx + 1, True
        if normalize_ident(toks[start].value) == "cast" and start + 1 < n and toks[start + 1] == Token("OP", "("):
            cl = _find_matching_paren(toks, start + 1)
            if cl is not None:
                d = 0
                as_idx = -1
                for j in range(start + 2, cl):
                    if toks[j] == Token("OP", "("):
                        d += 1
                    elif toks[j] == Token("OP", ")"):
                        d = max(0, d - 1)
                    elif d == 0 and toks[j].kind == "IDENT" and normalize_ident(toks[j].value) == "as":
                        as_idx = j
                        break
                if as_idx != -1:
                    rhs_ids = [
                        normalize_ident(t.value)
                        for t in toks[as_idx + 1 : cl]
                        if t.kind == "IDENT" and normalize_ident(t.value) != "pg_catalog"
                    ]
                    if rhs_ids in (["json"], ["jsonb"]):
                        s_lhs = _single_str(toks[start + 2 : as_idx])
                        if s_lhs is not None:
                            return s_lhs, cl + 1, True
    return None


def _single_json_str(toks: list[Token]) -> str | None:
    cleaned = _strip_benign_casts(toks)
    m = _match_json_atom_at(cleaned, 0)
    if m is not None and m[1] == len(cleaned):
        return m[0]
    return None


def _eval_json_op_at(work: list[Token], i: int) -> tuple[list[Token], str | None, int] | None:
    """Fold ``<json_atom> (->|->>|#>|#>>||| |-|#-) <rhs>`` starting at ``work[i]``."""
    n = len(work)
    atom = _match_json_atom_at(work, i)
    if atom is None:
        return None
    raw_json, op_idx, explicit_json = atom
    if op_idx >= n or work[op_idx].kind != "OP":
        return None
    op = work[op_idx].value
    if op == "||":
        if not explicit_json:
            return None
        rhs_atom = _match_json_atom_at(work, op_idx + 1)
        if rhs_atom is None:
            return None
        ok1, d1 = _parse_json_doc_str(raw_json)
        ok2, d2 = _parse_json_doc_str(rhs_atom[0])
        if ok1 and ok2:
            if isinstance(d1, dict) and isinstance(d2, dict):
                merged = json.dumps({**d1, **d2}, separators=(",", ":"))
                return [Token("STR", merged, quoted=True), Token("OP", "::"), Token("IDENT", "jsonb", quoted=False)], merged, rhs_atom[1]
            if isinstance(d1, list) and isinstance(d2, list):
                merged = json.dumps(d1 + d2, separators=(",", ":"))
                return [Token("STR", merged, quoted=True), Token("OP", "::"), Token("IDENT", "jsonb", quoted=False)], merged, rhs_atom[1]
        return None
    if op not in ("->", "->>", "#>", "#>>", "-", "#-"):
        return None
    ok_d, doc = _parse_json_doc_str(raw_json)
    if not ok_d:
        return None
    if op in ("-", "#-") and not explicit_json and not isinstance(doc, (dict, list)):
        return None
    rhs_pos = op_idx + 1
    if rhs_pos >= n:
        return None

    def _parse_json_path_rhs(rpos: int) -> tuple[list[str | None], int] | None:
        pe: list[str | None] | None = None
        ep = rpos
        if work[rpos].kind == "STR":
            pe = _parse_pg_array_literal(work[rpos].value)
            ep = rpos + 1
            if ep + 2 < n and work[ep] == Token("OP", "::"):
                if ep + 3 < n and work[ep + 2] == Token("OP", "[") and work[ep + 3] == Token("OP", "]"):
                    ep += 4
                elif work[ep + 1].kind == "IDENT" and normalize_ident(work[ep + 1].value).startswith("_"):
                    ep += 2
        elif (
            work[rpos].kind == "IDENT"
            and normalize_ident(work[rpos].value) == "array"
            and rpos + 1 < n
            and work[rpos + 1] == Token("OP", "[")
        ):
            cl_br = _find_matching_bracket(work, rpos + 1)
            if cl_br is not None:
                pe = _eval_pg_array_elements(work[rpos : cl_br + 1])
                ep = cl_br + 1
        elif work[rpos] == Token("OP", "("):
            cl = _find_matching_paren(work, rpos)
            if cl is not None:
                pe = _eval_pg_array_elements(work[rpos + 1 : cl])
                ep = cl + 1
        if pe is None:
            return None
        return pe, ep

    if op == "-":
        # `jsonb - text[]` (ARRAY[...] / '{...}'::text[]) OR `jsonb - text` OR `jsonb - int`
        arr_rhs = _parse_json_path_rhs(rhs_pos)
        if arr_rhs is not None and (
            work[rhs_pos].kind == "IDENT"
            or (
                work[rhs_pos].kind == "STR"
                and rhs_pos + 1 < n
                and work[rhs_pos + 1] == Token("OP", "::")
            )
            or work[rhs_pos] == Token("OP", "(")
        ):
            del_keys, end_pos = arr_rhs
            drop_set = {k for k in del_keys if k is not None}
            if isinstance(doc, dict):
                cur: object = {k: v for k, v in doc.items() if k not in drop_set}
            elif isinstance(doc, list):
                cur = [x for x in doc if not (isinstance(x, str) and x in drop_set)]
            else:
                return None
            dumped = json.dumps(cur, separators=(",", ":"))
            return [Token("STR", dumped, quoted=True), Token("OP", "::"), Token("IDENT", "jsonb", quoted=False)], dumped, end_pos
        key_d: str | int | None = None
        end_pos = rhs_pos
        if work[rhs_pos].kind == "STR":
            key_d = work[rhs_pos].value
            end_pos = rhs_pos + 1
        elif work[rhs_pos].kind == "NUM":
            key_d = _parse_pg_int(work[rhs_pos].value)
            end_pos = rhs_pos + 1
        elif work[rhs_pos] == Token("OP", "-") and rhs_pos + 1 < n and work[rhs_pos + 1].kind == "NUM":
            iv = _parse_pg_int(work[rhs_pos + 1].value)
            if iv is not None:
                key_d = -iv
                end_pos = rhs_pos + 2
        elif work[rhs_pos] == Token("OP", "("):
            cl = _find_matching_paren(work, rhs_pos)
            if cl is not None:
                inner_k = work[rhs_pos + 1 : cl]
                sk = _single_str(inner_k)
                if sk is not None:
                    key_d = sk
                    end_pos = cl + 1
                else:
                    ik = _eval_int_expr(inner_k)
                    if ik is not None:
                        key_d = ik
                        end_pos = cl + 1
        if key_d is None:
            return None
        sc = _match_safe_cast_at(work, end_pos)
        if sc is not None:
            end_pos = sc
        if isinstance(doc, dict) and isinstance(key_d, str):
            doc.pop(key_d, None)
            cur = doc
        elif isinstance(doc, list) and isinstance(key_d, str):
            cur = [x for x in doc if x != key_d]
        elif isinstance(doc, list) and isinstance(key_d, int):
            idx_d = key_d if key_d >= 0 else len(doc) + key_d
            if 0 <= idx_d < len(doc):
                del doc[idx_d]
            cur = doc
        else:
            cur = doc
        dumped = json.dumps(cur, separators=(",", ":"))
        return [Token("STR", dumped, quoted=True), Token("OP", "::"), Token("IDENT", "jsonb", quoted=False)], dumped, end_pos

    if op == "#-":
        arr_rhs = _parse_json_path_rhs(rhs_pos)
        if arr_rhs is None:
            return None
        path_elems, end_pos = arr_rhs
        if path_elems and all(seg is not None for seg in path_elems):
            parent: object = doc
            ok_walk = True
            for seg in path_elems[:-1]:
                assert seg is not None
                if isinstance(parent, dict) and seg in parent:
                    parent = parent[seg]
                elif isinstance(parent, list):
                    si = _parse_pg_int(seg.strip())
                    if si is None:
                        ok_walk = False
                        break
                    si = si if si >= 0 else len(parent) + si
                    if 0 <= si < len(parent):
                        parent = parent[si]
                    else:
                        ok_walk = False
                        break
                else:
                    ok_walk = False
                    break
            if ok_walk:
                last = path_elems[-1]
                assert last is not None
                if isinstance(parent, dict):
                    parent.pop(last, None)
                elif isinstance(parent, list):
                    si = _parse_pg_int(last.strip())
                    if si is not None:
                        si = si if si >= 0 else len(parent) + si
                        if 0 <= si < len(parent):
                            del parent[si]
        dumped = json.dumps(doc, separators=(",", ":"))
        return [Token("STR", dumped, quoted=True), Token("OP", "::"), Token("IDENT", "jsonb", quoted=False)], dumped, end_pos

    if op in ("->", "->>"):
        key: str | int | None = None
        end_pos = rhs_pos
        if work[rhs_pos].kind == "STR":
            key = work[rhs_pos].value
            end_pos = rhs_pos + 1
        elif work[rhs_pos].kind == "NUM":
            key = _parse_pg_int(work[rhs_pos].value)
            end_pos = rhs_pos + 1
        elif work[rhs_pos] == Token("OP", "-") and rhs_pos + 1 < n and work[rhs_pos + 1].kind == "NUM":
            iv = _parse_pg_int(work[rhs_pos + 1].value)
            if iv is not None:
                key = -iv
                end_pos = rhs_pos + 2
        elif work[rhs_pos] == Token("OP", "("):
            cl = _find_matching_paren(work, rhs_pos)
            if cl is not None:
                inner_k = work[rhs_pos + 1 : cl]
                sk = _single_str(inner_k)
                if sk is not None:
                    key = sk
                    end_pos = cl + 1
                else:
                    ik = _eval_int_expr(inner_k)
                    if ik is not None:
                        key = ik
                        end_pos = cl + 1
        if key is None:
            return None
        # Skip optional trailing benign cast on key
        sc = _match_safe_cast_at(work, end_pos)
        if sc is not None:
            end_pos = sc
        _, cur = _json_extract_step(doc, key)
    else:
        # `#>` / `#>>` path array RHS
        arr_rhs = _parse_json_path_rhs(rhs_pos)
        if arr_rhs is None:
            return None
        path_elems, end_pos = arr_rhs
        cur = doc
        for seg in path_elems:
            if seg is None:
                cur = None
                break
            if isinstance(cur, dict):
                _, cur = _json_extract_step(cur, seg)
            elif isinstance(cur, list):
                seg_i = _parse_pg_int(seg.strip())
                if seg_i is None:
                    cur = None
                    break
                _, cur = _json_extract_step(cur, seg_i)
            else:
                cur = None
                break

    if op in ("->>", "#>>"):
        txt = _json_val_to_text(cur)
        if txt is None:
            return [Token("IDENT", "null", quoted=False)], None, end_pos
        return [Token("STR", txt, quoted=True)], txt, end_pos
    if cur is None:
        return [Token("IDENT", "null", quoted=False)], None, end_pos
    dumped = json.dumps(cur, separators=(",", ":"))
    return [Token("STR", dumped, quoted=True), Token("OP", "::"), Token("IDENT", "jsonb", quoted=False)], dumped, end_pos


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
        exp_args = _expand_variadic_args(raw_args)
        if exp_args is None:
            return None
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
        sep = _single_str(raw_args[0])
        if sep is None:
            return None
        exp_rest = _expand_variadic_args(raw_args[1:])
        if exp_rest is None:
            return None
        parts = []
        for a in exp_rest:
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
        exp_rest = _expand_variadic_args(raw_args[1:]) if len(raw_args) > 1 else []
        if exp_rest is None:
            return None
        fargs: list[str] = []
        for a in exp_rest:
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
        if s0 is None:
            return None
        # 2-arg regex `substring(s, pattern)`
        if fn_name == "substring" and len(raw_args) == 2:
            pat = _single_str(raw_args[1])
            if pat is not None and len(s0) <= 4096 and len(pat) <= 256:
                try:
                    m = re.search(pat, s0)
                except re.error:
                    return None
                if m is None:
                    return _SQL_NULL
                return m.group(1) if m.lastindex and m.lastindex >= 1 else m.group(0)
        start = _eval_int_expr(raw_args[1])
        if start is None:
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
    if fn_name == "regexp_replace" and 3 <= len(raw_args) <= 6:
        s0, pat, rep = (_single_str(raw_args[k]) for k in range(3))
        if s0 is None or pat is None or rep is None or len(s0) > 4096 or len(pat) > 256:
            return None
        # 3-arg or 4-arg `(s, pat, rep[, flags_str])`
        if len(raw_args) == 3 or (len(raw_args) == 4 and _single_str(raw_args[3]) is not None):
            flags_s = _single_str(raw_args[3]) if len(raw_args) == 4 else ""
            if flags_s is None:
                return None
            re_flags = re.IGNORECASE if "i" in flags_s else 0
            count = 0 if "g" in flags_s else 1
            try:
                return re.sub(pat, rep, s0, count=count, flags=re_flags)
            except re.error:
                return None
        # PG15+ 4/5/6-arg `(s, pat, rep, start[, N[, flags]])`
        start_pos = _eval_int_expr(raw_args[3])
        if start_pos is None or start_pos < 1:
            return None
        occ = _eval_int_expr(raw_args[4]) if len(raw_args) >= 5 else 0
        if occ is None or occ < 0:
            return None
        flags_s = _single_str(raw_args[5]) if len(raw_args) == 6 else ""
        if flags_s is None:
            return None
        re_flags = re.IGNORECASE if "i" in flags_s else 0
        prefix = s0[: start_pos - 1]
        tail = s0[start_pos - 1 :]
        try:
            if occ == 0:
                return prefix + re.sub(pat, rep, tail, count=0, flags=re_flags)
            matches = list(re.finditer(pat, tail, flags=re_flags))
            if occ > len(matches):
                return s0
            m = matches[occ - 1]
            return prefix + tail[: m.start()] + m.expand(rep) + tail[m.end() :]
        except re.error:
            return None
    if fn_name == "regexp_substr" and 2 <= len(raw_args) <= 6:
        s0 = _single_str(raw_args[0])
        pat = _single_str(raw_args[1])
        if s0 is None or pat is None or len(s0) > 4096 or len(pat) > 256:
            return None
        start_pos = _eval_int_expr(raw_args[2]) if len(raw_args) >= 3 else 1
        occ = _eval_int_expr(raw_args[3]) if len(raw_args) >= 4 else 1
        flags_s = _single_str(raw_args[4]) if len(raw_args) >= 5 else ""
        subexpr = _eval_int_expr(raw_args[5]) if len(raw_args) == 6 else 0
        if (
            start_pos is None or start_pos < 1
            or occ is None or occ < 1
            or flags_s is None
            or subexpr is None or subexpr < 0
        ):
            return None
        re_flags = re.IGNORECASE if "i" in flags_s else 0
        try:
            matches = list(re.finditer(pat, s0[start_pos - 1 :], flags=re_flags))
            if occ > len(matches):
                return _SQL_NULL
            m = matches[occ - 1]
            return m.group(subexpr) if subexpr <= (m.lastindex or 0) else _SQL_NULL
        except (re.error, IndexError):
            return None
    if fn_name == "lower" and len(raw_args) == 1:
        s = _single_str(raw_args[0])
        return s.casefold() if s is not None else None
    if fn_name == "casefold" and len(raw_args) == 1:
        s = _single_str(raw_args[0])
        return s.casefold() if s is not None else None
    if fn_name == "normalize" and 1 <= len(raw_args) <= 2:
        s = _single_str(raw_args[0])
        if s is None:
            return None
        form = "NFC"
        if len(raw_args) == 2:
            f_toks = _strip_benign_casts(raw_args[1])
            f_str = _single_str(f_toks)
            if f_str is not None:
                form = f_str.upper()
            elif len(f_toks) == 1 and f_toks[0].kind == "IDENT":
                form = f_toks[0].value.upper()
            else:
                return None
        if form not in ("NFC", "NFD", "NFKC", "NFKD"):
            return None
        return unicodedata.normalize(form, s)
    if fn_name in ("greatest", "least") and raw_args:
        str_vals: list[str] = []
        for a in raw_args:
            if _is_sql_null(a):
                continue
            s = _single_str(a)
            if s is None:
                return None
            str_vals.append(s)
        if not str_vals:
            return _SQL_NULL
        return max(str_vals) if fn_name == "greatest" else min(str_vals)
    if fn_name == "to_hex" and len(raw_args) == 1:
        iv = _eval_int_expr(raw_args[0])
        if iv is None:
            return None
        if iv >= 0:
            return format(iv, "x")
        if iv >= -(1 << 31):
            return format(iv & 0xFFFFFFFF, "x")
        return format(iv & 0xFFFFFFFFFFFFFFFF, "x")
    if fn_name == "convert_to" and len(raw_args) == 2:
        s0, s1 = _single_str(raw_args[0]), _single_str(raw_args[1])
        if s0 is not None and s1 is not None:
            return s0
        return None
    if fn_name == "encode" and len(raw_args) == 2:
        s0, fmt = _single_str(raw_args[0]), _single_str(raw_args[1])
        if s0 is None or fmt is None:
            return None
        if s0.startswith(("\\x", "\\X")):
            raw_hex = re.sub(r"\s+", "", s0[2:])
            if len(raw_hex) % 2 == 0 and all(c in _HEX_CHARS for c in raw_hex):
                raw_b = bytes.fromhex(raw_hex)
            else:
                return None
        else:
            raw_b = s0.encode("utf-8")
        fmt_l = fmt.casefold()
        if fmt_l == "hex":
            return raw_b.hex()
        if fmt_l == "base64":
            return base64.b64encode(raw_b).decode("ascii")
        if fmt_l == "escape":
            return s0
        return None
    if fn_name == "set_byte" and len(raw_args) == 3:
        s0 = _single_str(raw_args[0])
        idx_b = _eval_int_expr(raw_args[1])
        val_b = _eval_int_expr(raw_args[2])
        if s0 is None or idx_b is None or val_b is None:
            return None
        raw_b = _str_to_bytea_bytes(s0)
        if raw_b is None:
            return None
        buf = bytearray(raw_b)
        if 0 <= idx_b < len(buf):
            buf[idx_b] = val_b & 0xFF
            return _bytes_to_str(buf)
        return None
    if fn_name == "set_bit" and len(raw_args) == 3:
        idx_bit = _eval_int_expr(raw_args[1])
        new_bit = _eval_int_expr(raw_args[2])
        if idx_bit is None or new_bit is None or idx_bit < 0 or new_bit not in (0, 1):
            return None
        s0 = _single_str(raw_args[0])
        if s0 is not None:
            raw_b = _str_to_bytea_bytes(s0)
            if raw_b is None:
                return None
            buf = bytearray(raw_b)
            byte_no = idx_bit // 8
            bit_no = idx_bit % 8
            if 0 <= byte_no < len(buf):
                if new_bit == 0:
                    buf[byte_no] &= ~(1 << bit_no)
                else:
                    buf[byte_no] |= (1 << bit_no)
                return _bytes_to_str(buf)
            return None
        # Also support PG bit-string `set_bit(B'...' / X'...', n, newvalue)` (MSB-first)
        a0_clean = _strip_benign_casts(raw_args[0])
        if len(a0_clean) == 1 and a0_clean[0].kind in ("HEXSTR", "BITSTR"):
            if a0_clean[0].kind == "HEXSTR":
                hx = re.sub(r"\s+", "", a0_clean[0].value)
                if not hx or not all(c in _HEX_CHARS for c in hx):
                    return None
                bits = "".join(f"{int(c, 16):04b}" for c in hx)
            else:
                bits = re.sub(r"\s+", "", a0_clean[0].value)
                if not bits or not (set(bits) <= {"0", "1"}):
                    return None
            if 0 <= idx_bit < len(bits):
                bit_list = list(bits)
                bit_list[idx_bit] = "1" if new_bit == 1 else "0"
                new_bits = "".join(bit_list)
                if len(new_bits) >= 8 and len(new_bits) % 8 == 0:
                    out_b = bytes(int(new_bits[k : k + 8], 2) for k in range(0, len(new_bits), 8))
                    return _bytes_to_str(out_b)
        return None
    if fn_name == "byteacat" and len(raw_args) == 2:
        s0, s1 = _single_str(raw_args[0]), _single_str(raw_args[1])
        if s0 is not None and s1 is not None:
            b0 = _str_to_bytea_bytes(s0)
            b1 = _str_to_bytea_bytes(s1)
            if b0 is not None and b1 is not None:
                return _bytes_to_str(b0 + b1)
        return None
    if fn_name in ("jsonb_extract_path_text", "json_extract_path_text", "jsonb_extract_path", "json_extract_path") and len(raw_args) >= 1:
        js0 = _single_json_str(raw_args[0])
        if js0 is None:
            return None
        ok_j, doc = _parse_json_doc_str(js0)
        if not ok_j:
            return None
        exp_path = _expand_variadic_args(raw_args[1:]) if len(raw_args) > 1 else []
        if exp_path is None:
            return None
        cur = doc
        for pa in exp_path:
            if _is_sql_null(pa):
                return _SQL_NULL
            seg = _single_str(pa)
            if seg is None:
                iv = _eval_int_expr(pa)
                if iv is None:
                    return None
                seg = str(iv)
            if isinstance(cur, dict):
                _, cur = _json_extract_step(cur, seg)
            elif isinstance(cur, list):
                seg_i = _parse_pg_int(seg.strip())
                if seg_i is None:
                    return _SQL_NULL
                _, cur = _json_extract_step(cur, seg_i)
            else:
                return _SQL_NULL
        if cur is None:
            return _SQL_NULL
        if fn_name.endswith("_text"):
            txt = _json_val_to_text(cur)
            return _SQL_NULL if txt is None else txt
        return json.dumps(cur, separators=(",", ":"))
    if fn_name in ("jsonb_build_object", "json_build_object") and len(raw_args) % 2 == 0:
        obj: dict[str, object] = {}
        for k_idx in range(0, len(raw_args), 2):
            kv = _single_str(raw_args[k_idx])
            if kv is None:
                return None
            va = raw_args[k_idx + 1]
            if _is_sql_null(va):
                obj[kv] = None
            else:
                sv = _single_str(va)
                if sv is not None:
                    obj[kv] = sv
                else:
                    iv = _eval_int_expr(va)
                    if iv is not None:
                        obj[kv] = iv
                    else:
                        bv = _eval_const_bool(va)
                        if bv is None:
                            return None
                        obj[kv] = bv
        return json.dumps(obj, separators=(",", ":"))
    if fn_name in ("jsonb_build_array", "json_build_array"):
        arr_j: list[object] = []
        for va in raw_args:
            if _is_sql_null(va):
                arr_j.append(None)
            else:
                sv = _single_str(va)
                if sv is not None:
                    arr_j.append(sv)
                else:
                    iv = _eval_int_expr(va)
                    if iv is not None:
                        arr_j.append(iv)
                    else:
                        bv = _eval_const_bool(va)
                        if bv is None:
                            return None
                        arr_j.append(bv)
        return json.dumps(arr_j, separators=(",", ":"))
    if fn_name in ("to_jsonb", "to_json") and len(raw_args) == 1:
        va = raw_args[0]
        if _is_sql_null(va):
            return _SQL_NULL
        sv = _single_str(va)
        if sv is not None:
            return json.dumps(sv, separators=(",", ":"))
        iv = _eval_int_expr(va)
        if iv is not None:
            return json.dumps(iv, separators=(",", ":"))
        bv = _eval_const_bool(va)
        if bv is not None:
            return json.dumps(bv, separators=(",", ":"))
        return None
    if fn_name in ("jsonb_set", "jsonb_set_lax", "jsonb_insert") and 3 <= len(raw_args) <= 5:
        js0 = _single_json_str(raw_args[0])
        if js0 is None:
            return None
        ok_j, doc = _parse_json_doc_str(js0)
        if not ok_j:
            return None
        path_elems = _eval_pg_array_elements(raw_args[1])
        if path_elems is None or any(p is None for p in path_elems):
            return None
        is_null_new = _is_sql_null(raw_args[2])
        if is_null_new:
            if fn_name != "jsonb_set_lax":
                return _SQL_NULL
            new_val: object = None
        else:
            js_new = _single_json_str(raw_args[2])
            if js_new is None:
                return None
            ok_nv, new_val = _parse_json_doc_str(js_new)
            if not ok_nv:
                return None
        flag_bool = True if fn_name in ("jsonb_set", "jsonb_set_lax") else False
        if len(raw_args) >= 4:
            fb = _eval_const_bool(raw_args[3])
            if fb is None:
                return None
            flag_bool = fb
        treatment = "use_json_null"
        if fn_name == "jsonb_set_lax" and len(raw_args) == 5:
            tr = _single_str(raw_args[4])
            if tr is None:
                return None
            treatment = tr.strip().casefold()
        if not path_elems:
            return json.dumps(doc, separators=(",", ":"))
        if is_null_new and fn_name == "jsonb_set_lax":
            if treatment == "return_target":
                return json.dumps(doc, separators=(",", ":"))
            if treatment == "raise_exception":
                return None
        parent: object = doc
        ok_walk = True
        for seg in path_elems[:-1]:
            assert seg is not None
            if isinstance(parent, dict) and seg in parent:
                parent = parent[seg]
            elif isinstance(parent, list):
                si = _parse_pg_int(seg.strip())
                if si is None:
                    ok_walk = False
                    break
                si = si if si >= 0 else len(parent) + si
                if 0 <= si < len(parent):
                    parent = parent[si]
                else:
                    ok_walk = False
                    break
            else:
                ok_walk = False
                break
        if ok_walk:
            last = path_elems[-1]
            assert last is not None
            if is_null_new and fn_name == "jsonb_set_lax" and treatment == "delete_key":
                if isinstance(parent, dict):
                    parent.pop(last, None)
                elif isinstance(parent, list):
                    si = _parse_pg_int(last.strip())
                    if si is not None:
                        si = si if si >= 0 else len(parent) + si
                        if 0 <= si < len(parent):
                            del parent[si]
            elif fn_name == "jsonb_insert":
                if isinstance(parent, dict):
                    if last not in parent:
                        parent[last] = new_val
                elif isinstance(parent, list):
                    si = _parse_pg_int(last.strip())
                    if si is not None:
                        if si >= 0:
                            ins_p = min(len(parent), si + (1 if flag_bool else 0))
                        else:
                            ins_p = max(0, len(parent) + si + (1 if flag_bool else 0))
                        parent.insert(ins_p, new_val)
            else:
                if isinstance(parent, dict):
                    if last in parent or flag_bool:
                        parent[last] = new_val
                elif isinstance(parent, list):
                    si = _parse_pg_int(last.strip())
                    if si is not None:
                        idx_r = si if si >= 0 else len(parent) + si
                        if 0 <= idx_r < len(parent):
                            parent[idx_r] = new_val
                        elif flag_bool:
                            if si >= len(parent):
                                parent.append(new_val)
                            elif idx_r < 0:
                                parent.insert(0, new_val)
        return json.dumps(doc, separators=(",", ":"))
    if fn_name in ("jsonb_object", "json_object") and 1 <= len(raw_args) <= 2:
        if len(raw_args) == 1:
            elems = _eval_pg_array_elements(raw_args[0])
            if elems is None or len(elems) % 2 != 0:
                return None
            obj_o: dict[str, object] = {}
            for k_i in range(0, len(elems), 2):
                k_s = elems[k_i]
                if k_s is None:
                    return None
                obj_o[k_s] = elems[k_i + 1]
            return json.dumps(obj_o, separators=(",", ":"))
        keys_a = _eval_pg_array_elements(raw_args[0])
        vals_a = _eval_pg_array_elements(raw_args[1])
        if keys_a is None or vals_a is None or len(keys_a) != len(vals_a):
            return None
        obj_o2: dict[str, object] = {}
        for k_s, v_s in zip(keys_a, vals_a):
            if k_s is None:
                return None
            obj_o2[k_s] = v_s
        return json.dumps(obj_o2, separators=(",", ":"))
    if fn_name in ("jsonb_strip_nulls", "json_strip_nulls") and 1 <= len(raw_args) <= 2:
        js0 = _single_json_str(raw_args[0])
        if js0 is None:
            return None
        ok_j, doc = _parse_json_doc_str(js0)
        if not ok_j:
            return None
        strip_arr = False
        if len(raw_args) == 2:
            sb = _eval_const_bool(raw_args[1])
            if sb is None:
                return None
            strip_arr = sb

        def _strip_nulls(node: object) -> object:
            if isinstance(node, dict):
                return {k: _strip_nulls(v) for k, v in node.items() if v is not None}
            if isinstance(node, list):
                return [_strip_nulls(x) for x in node if (not strip_arr or x is not None)]
            return node

        return json.dumps(_strip_nulls(doc), separators=(",", ":"))
    if fn_name == "jsonb_concat" and len(raw_args) == 2:
        js0 = _single_json_str(raw_args[0])
        js1 = _single_json_str(raw_args[1])
        if js0 is None or js1 is None:
            return None
        ok0, d0 = _parse_json_doc_str(js0)
        ok1, d1 = _parse_json_doc_str(js1)
        if ok0 and ok1:
            if isinstance(d0, dict) and isinstance(d1, dict):
                return json.dumps({**d0, **d1}, separators=(",", ":"))
            if isinstance(d0, list) and isinstance(d1, list):
                return json.dumps(d0 + d1, separators=(",", ":"))
        return None
    if fn_name == "jsonb_delete" and len(raw_args) == 2:
        js0 = _single_json_str(raw_args[0])
        if js0 is None:
            return None
        ok0, doc = _parse_json_doc_str(js0)
        if not ok0:
            return None
        arr_k = _eval_pg_array_elements(raw_args[1])
        if arr_k is not None:
            drop_s = {k for k in arr_k if k is not None}
            if isinstance(doc, dict):
                doc = {k: v for k, v in doc.items() if k not in drop_s}
            elif isinstance(doc, list):
                doc = [x for x in doc if not (isinstance(x, str) and x in drop_s)]
            return json.dumps(doc, separators=(",", ":"))
        sk = _single_str(raw_args[1])
        if sk is not None:
            if isinstance(doc, dict):
                doc.pop(sk, None)
            elif isinstance(doc, list):
                doc = [x for x in doc if x != sk]
            return json.dumps(doc, separators=(",", ":"))
        ik = _eval_int_expr(raw_args[1])
        if ik is not None and isinstance(doc, list):
            idx_d = ik if ik >= 0 else len(doc) + ik
            if 0 <= idx_d < len(doc):
                del doc[idx_d]
            return json.dumps(doc, separators=(",", ":"))
        return None
    if fn_name == "jsonb_delete_path" and len(raw_args) == 2:
        js0 = _single_json_str(raw_args[0])
        if js0 is None:
            return None
        ok0, doc = _parse_json_doc_str(js0)
        if not ok0:
            return None
        path_elems = _eval_pg_array_elements(raw_args[1])
        if path_elems is None:
            return None
        if path_elems and all(seg is not None for seg in path_elems):
            parent_d: object = doc
            ok_w = True
            for seg in path_elems[:-1]:
                assert seg is not None
                if isinstance(parent_d, dict) and seg in parent_d:
                    parent_d = parent_d[seg]
                elif isinstance(parent_d, list):
                    si = _parse_pg_int(seg.strip())
                    if si is None:
                        ok_w = False
                        break
                    si = si if si >= 0 else len(parent_d) + si
                    if 0 <= si < len(parent_d):
                        parent_d = parent_d[si]
                    else:
                        ok_w = False
                        break
                else:
                    ok_w = False
                    break
            if ok_w:
                last_d = path_elems[-1]
                assert last_d is not None
                if isinstance(parent_d, dict):
                    parent_d.pop(last_d, None)
                elif isinstance(parent_d, list):
                    si = _parse_pg_int(last_d.strip())
                    if si is not None:
                        si = si if si >= 0 else len(parent_d) + si
                        if 0 <= si < len(parent_d):
                            del parent_d[si]
        return json.dumps(doc, separators=(",", ":"))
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
    if fn_name == "textcat" and len(raw_args) == 2:
        s0, s1 = _single_str(raw_args[0]), _single_str(raw_args[1])
        if s0 is not None and s1 is not None:
            return s0 + s1
        return None
    if fn_name == "convert_from" and len(raw_args) == 2:
        s0, s1 = _single_str(raw_args[0]), _single_str(raw_args[1])
        if s0 is not None and s1 is not None:
            if s0.startswith(("\\x", "\\X")):
                decoded = _decode_pg_bytea_hex_or_escape(s0, "hex")
                if decoded is not None:
                    return decoded
            if re.search(r"\\[0-7]{3}", s0):
                return _decode_c_escape_string(s0)
            return s0
        return None
    return None


_FOLDABLE_FUNCS = frozenset({
    "chr", "concat", "concat_ws", "textcat", "byteacat", "format", "reverse", "replace",
    "translate", "overlay", "substr", "substring", "left", "right",
    "lpad", "rpad", "repeat", "array_to_string", "regexp_replace", "regexp_substr",
    "coalesce", "nullif", "split_part",
    "lower", "upper", "initcap", "casefold", "normalize", "greatest", "least",
    "quote_ident", "quote_literal", "quote_nullable",
    "btrim", "ltrim", "rtrim", "trim", "decode", "encode", "convert_from",
    "convert_to", "set_byte", "set_bit", "to_hex",
    "jsonb_extract_path_text", "json_extract_path_text",
    "jsonb_extract_path", "json_extract_path",
    "jsonb_build_object", "json_build_object",
    "jsonb_build_array", "json_build_array",
    "jsonb_set", "jsonb_set_lax", "jsonb_insert",
    "jsonb_object", "json_object",
    "jsonb_strip_nulls", "json_strip_nulls",
    "jsonb_concat", "jsonb_delete", "jsonb_delete_path",
    "to_jsonb", "to_json",
})

_SQL_PAREN_KEYWORDS = frozenset({
    "select", "return", "where", "and", "or", "not", "in", "values",
    "case", "when", "then", "else", "as", "is", "from", "having",
    "set", "using", "check", "default", "perform", "raise", "if",
    "elsif", "elseif", "while", "until", "on", "by", "between",
    "like", "ilike", "similar", "distinct", "all", "any", "some",
    "exists", "into", "do",
})


_JSON_UNICODE_ESC_RE = re.compile(
    r"\\u([0-9a-fA-F]{4})(?:\\u([0-9a-fA-F]{4}))?"
)
_BYTEA_OCTAL_RE = re.compile(r"\\[0-7]{3}")
_XML_NUM_ENTITY_RE = re.compile(r"&#(?:x[0-9a-fA-F]+|[0-9]+);")


def _decode_json_unicode_escapes(val: str) -> str:
    """Decode JSON ``\\uXXXX`` escapes (including UTF-16 surrogate pairs) inside a string."""
    def _sub(m: re.Match[str]) -> str:
        hi = int(m.group(1), 16)
        lo_s = m.group(2)
        if 0xD800 <= hi <= 0xDBFF and lo_s is not None:
            lo = int(lo_s, 16)
            if 0xDC00 <= lo <= 0xDFFF:
                return chr(0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00))
        rest = ""
        if lo_s is not None:
            lo = int(lo_s, 16)
            rest = chr(lo) if (0 < lo <= 0xFFFF and not (0xD800 <= lo <= 0xDFFF)) else m.group(0)[6:]
        head = chr(hi) if (0 < hi <= 0xFFFF and not (0xD800 <= hi <= 0xDFFF)) else ""
        return head + rest

    return _JSON_UNICODE_ESC_RE.sub(_sub, val)


_ARRAY_RETURNING_FUNCS = frozenset({
    "array_cat", "array_append", "array_prepend", "array_remove", "array_replace",
    "trim_array", "parse_ident", "string_to_array", "regexp_match", "regexp_split_to_array",
})


def _fold_scalar_tokens_pass(expr_toks: list[Token]) -> list[Token]:
    """Fold constant scalar expressions (``COLLATE``, casts, ``CASE``, JSON ops,
    array subscripts/slices, ``HEXSTR``/``BITSTR`` concat, ``||``, string funcs)
    inside ``expr_toks`` to a fixpoint token list."""
    work = list(expr_toks)
    for _ in range(16):
        changed = False
        nxt: list[Token] = []
        i, n = 0, len(work)
        while i < n:
            if nxt:
                col_end = _match_collate_clause_at(work, i)
                if col_end is not None:
                    i = col_end
                    changed = True
                    continue
            if (
                work[i].kind == "IDENT"
                and normalize_ident(work[i].value) == "operator"
                and i + 1 < n
                and work[i + 1] == Token("OP", "(")
            ):
                cl_op = _find_matching_paren(work, i + 1)
                if cl_op is not None:
                    op_inner = work[i + 2 : cl_op]
                    if (
                        (len(op_inner) == 1 and op_inner[0] == Token("OP", "||"))
                        or (
                            len(op_inner) == 3
                            and op_inner[0].kind == "IDENT"
                            and op_inner[1] == Token("OP", ".")
                            and op_inner[2] == Token("OP", "||")
                        )
                    ):
                        nxt.append(Token("OP", "||"))
                        i = cl_op + 1
                        changed = True
                        continue
            j_res = _eval_json_op_at(work, i)
            if j_res is not None:
                j_toks, _, j_end = j_res
                nxt.extend(j_toks)
                i = j_end
                changed = True
                continue
            if work[i].kind == "IDENT":
                str_idx = _match_typed_literal_prefix(work, i, _SAFE_STR_CAST_TYPES)
                if str_idx is not None:
                    t_ids = [
                        normalize_ident(t.value)
                        for t in work[i:str_idx]
                        if t.kind == "IDENT" and normalize_ident(t.value) != "pg_catalog"
                    ]
                    if t_ids == ["bytea"]:
                        nxt.append(Token("STR", _decode_pg_bytea_literal(work[str_idx].value), quoted=True))
                    else:
                        nxt.append(work[str_idx])
                    i = str_idx + 1
                    changed = True
                    continue
            if work[i].kind == "STR" and i + 1 < n and work[i + 1] == Token("OP", "::"):
                cm = _match_safe_cast_with_type_at(work, i + 1)
                if cm is not None:
                    end_c, is_b = cm
                    if is_b:
                        nxt.append(Token("STR", _decode_pg_bytea_literal(work[i].value), quoted=True))
                    else:
                        nxt.append(work[i])
                    i = end_c
                    changed = True
                    continue
            if work[i].kind in ("HEXSTR", "BITSTR") and i + 1 < n and work[i + 1] == Token("OP", "::"):
                bc = _match_bit_cast_at(work, i + 1)
                if bc is not None:
                    nxt.append(work[i])
                    i = bc
                    changed = True
                    continue
            if (
                work[i].kind == "IDENT"
                and normalize_ident(work[i].value) == "cast"
                and i + 1 < n
                and work[i + 1] == Token("OP", "(")
            ):
                cl = _find_matching_paren(work, i + 1)
                if cl is not None:
                    d = 0
                    as_idx = -1
                    for j in range(i + 2, cl):
                        if work[j] == Token("OP", "("):
                            d += 1
                        elif work[j] == Token("OP", ")"):
                            d = max(0, d - 1)
                        elif d == 0 and work[j].kind == "IDENT" and normalize_ident(work[j].value) == "as":
                            as_idx = j
                            break
                    if as_idx != -1:
                        rhs_ids = [
                            normalize_ident(t.value)
                            for t in work[as_idx + 1 : cl]
                            if t.kind == "IDENT" and normalize_ident(t.value) != "pg_catalog"
                        ]
                        if rhs_ids and all(t in _SAFE_CAST_TYPES for t in rhs_ids):
                            if rhs_ids == ["bytea"]:
                                sl = _single_str(work[i + 2 : as_idx])
                                if sl is not None:
                                    nxt.append(Token("STR", _decode_pg_bytea_literal(sl), quoted=True))
                                    i = cl + 1
                                    changed = True
                                    continue
                            else:
                                nxt.extend(work[i + 2 : as_idx])
                                i = cl + 1
                                changed = True
                                continue
            if work[i] == Token("OP", "(") and (
                not nxt or nxt[-1].kind != "IDENT" or normalize_ident(nxt[-1].value) in _SQL_PAREN_KEYWORDS
            ):
                ko = 0
                while i + ko < n and work[i + ko] == Token("OP", "("):
                    ko += 1
                if (
                    ko >= 1
                    and i + ko < n
                    and work[i + ko].kind in ("STR", "HEXSTR", "BITSTR")
                    and i + 2 * ko < n
                    and all(work[i + ko + 1 + m] == Token("OP", ")") for m in range(ko))
                ):
                    nxt.append(work[i + ko])
                    i += 2 * ko + 1
                    changed = True
                    continue
                close_p = _find_matching_paren(work, i)
                if close_p is not None and close_p + 1 < n and work[close_p + 1] == Token("OP", "["):
                    cl_idx = _find_matching_bracket(work, close_p + 1)
                    if cl_idx is not None:
                        elems = _eval_pg_array_elements(work[i + 1 : close_p])
                        if elems is not None:
                            sub_r = _eval_array_subscript_or_slice(elems, work[close_p + 2 : cl_idx])
                            if sub_r is not None:
                                if sub_r[0] == "str" and isinstance(sub_r[1], str):
                                    nxt.append(Token("STR", sub_r[1], quoted=True))
                                elif sub_r[0] == "null":
                                    nxt.append(Token("IDENT", "null", quoted=False))
                                elif sub_r[0] == "arr" and isinstance(sub_r[1], list):
                                    nxt.extend(_array_elems_to_tokens(sub_r[1]))
                                i = cl_idx + 1
                                changed = True
                                continue
            if work[i].kind == "IDENT" and not work[i].quoted and normalize_ident(work[i].value) == "case":
                cdepth = 1
                j = i + 1
                while j < n and cdepth > 0:
                    if work[j].kind == "IDENT" and not work[j].quoted:
                        w = normalize_ident(work[j].value)
                        if w == "case":
                            cdepth += 1
                        elif w == "end":
                            cdepth -= 1
                    j += 1
                if cdepth == 0:
                    cr = _eval_sql_case(work[i + 1 : j - 1])
                    if cr is _SQL_NULL:
                        nxt.append(Token("IDENT", "null", quoted=False))
                        i = j
                        changed = True
                        continue
                    if isinstance(cr, str):
                        nxt.append(Token("STR", cr, quoted=True))
                        i = j
                        changed = True
                        continue
            if (
                work[i].kind == "STR"
                and i + 2 < n
                and work[i + 1] == Token("OP", "||")
                and work[i + 2].kind == "STR"
                and not (nxt and nxt[-1].kind == "OP" and nxt[-1].value in ("->", "->>", "#>", "#>>", "-", "#-"))
            ):
                joined = work[i].value + work[i + 2].value
                j = i + 3
                while j + 1 < n and work[j] == Token("OP", "||") and work[j + 1].kind == "STR":
                    joined += work[j + 1].value
                    j += 2
                nxt.append(Token("STR", joined, quoted=True))
                i = j
                changed = True
                continue
            if (
                work[i].kind in ("HEXSTR", "BITSTR")
                and i + 2 < n
                and work[i + 1] == Token("OP", "||")
                and work[i + 2].kind in ("HEXSTR", "BITSTR")
            ):
                all_hex = work[i].kind == "HEXSTR" and work[i + 2].kind == "HEXSTR"
                j = i + 3
                parts_hb = [work[i], work[i + 2]]
                while j + 1 < n and work[j] == Token("OP", "||") and work[j + 1].kind in ("HEXSTR", "BITSTR"):
                    if work[j + 1].kind != "HEXSTR":
                        all_hex = False
                    parts_hb.append(work[j + 1])
                    j += 2
                if all_hex:
                    comb_hx = "".join(re.sub(r"\s+", "", p.value) for p in parts_hb)
                    nxt.append(Token("HEXSTR", comb_hx, quoted=True))
                else:
                    comb_bits: list[str] = []
                    ok_b = True
                    for p in parts_hb:
                        if p.kind == "HEXSTR":
                            hx = re.sub(r"\s+", "", p.value)
                            if not all(c in _HEX_CHARS for c in hx):
                                ok_b = False
                                break
                            comb_bits.append("".join(f"{int(c, 16):04b}" for c in hx))
                        else:
                            comb_bits.append(re.sub(r"\s+", "", p.value))
                    if ok_b:
                        nxt.append(Token("BITSTR", "".join(comb_bits), quoted=True))
                    else:
                        nxt.append(work[i])
                        i += 1
                        continue
                i = j
                changed = True
                continue
            fn_name: str | None = None
            lparen = -1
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
                    lparen = i + 3
            elif work[i].kind == "IDENT" and i + 1 < n and work[i + 1] == Token("OP", "("):
                cand = normalize_ident(work[i].value)
                if cand in _FOLDABLE_FUNCS:
                    fn_name = cand
                    lparen = i + 1
            if fn_name is not None:
                cl = _find_matching_paren(work, lparen)
                if cl is not None:
                    folded = _eval_string_func(fn_name, work[lparen + 1 : cl])
                    if folded is _SQL_NULL:
                        nxt.append(Token("IDENT", "null", quoted=False))
                        i = cl + 1
                        changed = True
                        continue
                    if isinstance(folded, str):
                        nxt.append(Token("STR", folded, quoted=True))
                        i = cl + 1
                        changed = True
                        continue
            nxt.append(work[i])
            i += 1
        work = nxt
        if not changed:
            break
    return work


def _eval_const_scalar_str_expr(expr_toks: list[Token]) -> tuple[bool, str | None]:
    """Fold a constant scalar expression (no subqueries/aggregates) to ``(True, str_or_None)``
    or ``(False, None)`` if not foldable. Used for per-row expressions inside
    ``string_agg``/``array_agg``/``ARRAY(SELECT ...)``/``SELECT ... FROM (VALUES ...)``."""
    work = _fold_scalar_tokens_pass(expr_toks)
    if _is_sql_null(work):
        return True, None
    s = _single_str(work)
    if s is not None:
        return True, s
    if len(work) == 1 and work[0].kind == "HEXSTR":
        dec = _decode_pg_bytea_hex_or_escape(work[0].value, "hex")
        if dec is not None:
            return True, dec
    if len(work) == 1 and work[0].kind == "BITSTR":
        bits = re.sub(r"\s+", "", work[0].value)
        if len(bits) >= 8 and len(bits) % 8 == 0 and set(bits) <= {"0", "1"}:
            return True, _bytes_to_str(bytes(int(bits[k : k + 8], 2) for k in range(0, len(bits), 8)))
    iv = _eval_int_expr(work)
    if iv is not None:
        return True, str(iv)
    return False, None


def _subst_row_tokens(
    expr_toks: list[Token],
    col_names: list[str],
    row: list[str | None],
) -> list[Token]:
    """Substitute column references (``col`` or ``alias.col``) from ``row`` into ``expr_toks``."""
    col_map = {c: idx for idx, c in enumerate(col_names)}
    subst: list[Token] = []
    i, n = 0, len(expr_toks)
    while i < n:
        tk = expr_toks[i]
        # Qualified `alias.col` (not `pg_catalog.fn(...)`)
        if (
            tk.kind == "IDENT"
            and i + 2 < n
            and expr_toks[i + 1] == Token("OP", ".")
            and expr_toks[i + 2].kind == "IDENT"
            and not (i + 3 < n and expr_toks[i + 3] == Token("OP", "("))
        ):
            cn = normalize_ident(expr_toks[i + 2].value)
            if cn in col_map:
                ci = col_map[cn]
                val = row[ci] if ci < len(row) else None
                if val is None:
                    subst.append(Token("IDENT", "null", quoted=False))
                else:
                    subst.append(Token("STR", val, quoted=True))
                i += 3
                continue
        # Unqualified `col` (not a function call `fn(...)` and not after `::` or `.`)
        if (
            tk.kind == "IDENT"
            and not (i + 1 < n and expr_toks[i + 1] == Token("OP", "("))
            and not (i > 0 and expr_toks[i - 1] in (Token("OP", "::"), Token("OP", ".")))
        ):
            cn = normalize_ident(tk.value)
            if cn in col_map and (tk.quoted or cn not in _SQL_PAREN_KEYWORDS):
                ci = col_map[cn]
                val = row[ci] if ci < len(row) else None
                if val is None:
                    subst.append(Token("IDENT", "null", quoted=False))
                else:
                    subst.append(Token("STR", val, quoted=True))
                i += 1
                continue
        subst.append(tk)
        i += 1
    return subst


def _eval_row_expr(
    expr_toks: list[Token],
    col_names: list[str],
    row: list[str | None],
) -> tuple[bool, str | None]:
    """Substitute column references (``col`` or ``alias.col``) from ``row`` into
    ``expr_toks`` and evaluate the resulting constant expression."""
    subst = _subst_row_tokens(expr_toks, col_names, row)
    return _eval_const_scalar_str_expr(subst)


def _eval_row_bool(
    cond_toks: list[Token],
    col_names: list[str],
    row: list[str | None],
) -> bool | None:
    """Substitute column references from ``row`` into ``cond_toks``, fold scalar
    sub-expressions, and evaluate as a constant boolean condition."""
    subst = _subst_row_tokens(cond_toks, col_names, row)
    folded = _fold_scalar_tokens_pass(subst)
    return _eval_const_bool(folded)


def _filter_const_rows(
    col_names: list[str],
    rows: list[list[str | None]],
    where_toks: list[Token],
) -> list[list[str | None]] | None:
    """Filter constant ``rows`` by ``where_toks``; returns ``None`` if any row
    condition cannot be statically evaluated."""
    kept: list[list[str | None]] = []
    for r in rows:
        b = _eval_row_bool(where_toks, col_names, r)
        if b is None:
            return None
        if b:
            kept.append(r)
    return kept


def _split_select_from_clauses(
    tail: list[Token],
) -> tuple[list[Token], list[Token] | None, list[Token] | None, int | None]:
    """Split tokens following ``FROM`` into ``(from_slice, where_toks, order_toks, limit_val)``."""
    n = len(tail)
    depth = 0
    where_idx = -1
    order_idx = -1
    limit_idx = -1
    stop_idx = n
    i = 0
    while i < n:
        tk = tail[i]
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
            if i > 0 and _is_kw(tail[i - 1], "as"):
                i += 1
                continue
            kw = normalize_ident(tk.value)
            if kw == "where" and where_idx == -1 and order_idx == -1 and limit_idx == -1:
                where_idx = i
            elif kw == "order" and i + 1 < n and _is_kw(tail[i + 1], "by") and order_idx == -1 and limit_idx == -1:
                order_idx = i
            elif kw == "limit" and limit_idx == -1:
                limit_idx = i
            elif kw in ("group", "having", "window", "union", "intersect", "except", "offset", "fetch", "for"):
                stop_idx = i
                break
        i += 1

    boundaries = [x for x in (where_idx, order_idx, limit_idx, stop_idx) if x != -1]
    from_end = min(boundaries) if boundaries else n
    from_slice = tail[:from_end]

    where_toks: list[Token] | None = None
    if where_idx != -1:
        w_ends = [x for x in (order_idx, limit_idx, stop_idx) if x != -1 and x > where_idx]
        w_end = min(w_ends) if w_ends else n
        where_toks = tail[where_idx + 1 : w_end]

    order_toks: list[Token] | None = None
    if order_idx != -1:
        o_ends = [x for x in (limit_idx, stop_idx) if x != -1 and x > order_idx]
        o_end = min(o_ends) if o_ends else n
        order_toks = tail[order_idx + 2 : o_end]

    limit_val: int | None = None
    if limit_idx != -1:
        l_end = stop_idx if stop_idx > limit_idx else n
        limit_val = _eval_int_expr(tail[limit_idx + 1 : l_end])

    return from_slice, where_toks, order_toks, limit_val


def _extract_const_ctes(
    toks: list[Token],
    outer_ctes: dict[str, tuple[list[str], list[list[str | None]]]] | None = None,
) -> tuple[dict[str, tuple[list[str], list[list[str | None]]]], int]:
    """If ``toks`` starts with ``WITH [RECURSIVE] ...``, parse constant CTEs into
    ``(cte_map, main_query_start_idx)``; otherwise return ``(dict(outer_ctes), 0)``."""
    ctes: dict[str, tuple[list[str], list[list[str | None]]]] = dict(outer_ctes) if outer_ctes else {}
    n = len(toks)
    if not toks or not _is_kw(toks[0], "with"):
        return ctes, 0
    i = 1
    if i < n and _is_kw(toks[i], "recursive"):
        i += 1
    while i < n:
        if toks[i].kind != "IDENT":
            return ctes, 0
        cte_name = normalize_ident(toks[i].value)
        i += 1
        cte_cols: list[str] = []
        if i < n and toks[i] == Token("OP", "("):
            cl_c = _find_matching_paren(toks, i)
            if cl_c is None:
                return ctes, 0
            cte_cols = [
                normalize_ident(t.value)
                for t in toks[i + 1 : cl_c]
                if t.kind == "IDENT"
            ]
            i = cl_c + 1
        if i >= n or not _is_kw(toks[i], "as"):
            return ctes, 0
        i += 1
        if i < n and _is_kw(toks[i], "not"):
            i += 1
        if i < n and _is_kw(toks[i], "materialized"):
            i += 1
        if i >= n or toks[i] != Token("OP", "("):
            return ctes, 0
        cl_b = _find_matching_paren(toks, i)
        if cl_b is None:
            return ctes, 0
        body_tbl = _eval_const_query_table(toks[i + 1 : cl_b], outer_ctes=ctes)
        if body_tbl is not None:
            b_cols, b_rows = body_tbl
            ctes[cte_name] = (cte_cols if cte_cols else b_cols, b_rows)
        i = cl_b + 1
        if i < n and toks[i] == Token("OP", ","):
            i += 1
            continue
        break
    return ctes, i


def _eval_const_query_table(
    query_toks: list[Token],
    outer_ctes: dict[str, tuple[list[str], list[list[str | None]]]] | None = None,
    *,
    _depth: int = 0,
) -> tuple[list[str], list[list[str | None]]] | None:
    """Evaluate a constant query (``[WITH ...] VALUES ...``, ``SELECT ... UNION [ALL] ...``,
    or ``SELECT [DISTINCT] <exprs> FROM <const_source> [WHERE ...] [ORDER BY ...] [LIMIT ...]``) to ``(cols, rows)``."""
    if not query_toks or _depth > 8:
        return None
    ctes, start = _extract_const_ctes(query_toks, outer_ctes=outer_ctes)
    core = query_toks[start:]
    if not core:
        return None
    # Try direct `(VALUES ...)` / `(SELECT ... UNION ...)` via `_parse_const_table_source`
    direct = _parse_const_table_source(
        [Token("OP", "(")] + core + [Token("OP", ")")],
        ctes=ctes,
        _allow_subquery=False,
        _depth=_depth + 1,
    )
    if direct is not None:
        return direct
    # Try `SELECT [DISTINCT] <exprs> FROM <const_source> [ORDER BY ...]`
    if not _is_kw(core[0], "select"):
        return None
    sel_i = 1
    is_distinct = False
    if sel_i < len(core) and _is_kw(core[sel_i], "distinct"):
        is_distinct = True
        sel_i += 1
    elif sel_i < len(core) and _is_kw(core[sel_i], "all"):
        sel_i += 1
    depth = 0
    from_idx = -1
    for m in range(sel_i, len(core)):
        tk = core[m]
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _is_kw(tk, "from") and not (m > sel_i and _is_kw(core[m - 1], "as")):
            from_idx = m
            break
    if from_idx == -1:
        return None
    from_slice, where_toks, order_toks, limit_val = _split_select_from_clauses(core[from_idx + 1 :])
    src = _parse_const_table_source(from_slice, ctes=ctes)
    if src is None:
        return None
    src_cols, src_rows = src
    if where_toks is not None:
        filtered = _filter_const_rows(src_cols, src_rows, where_toks)
        if filtered is None:
            return None
        src_rows = filtered
    order_specs = _parse_order_by_specs(order_toks) if order_toks is not None else []
    ordered_rows = _sort_const_rows(src_cols, src_rows, order_specs)
    if limit_val is not None:
        ordered_rows = ordered_rows[: max(0, limit_val)]
    items = _split_top_level_commas(core[sel_i:from_idx])
    if not items:
        return None
    out_cols: list[str] = []
    expr_list: list[list[Token]] = []
    for c_idx, item in enumerate(items):
        expr = item
        col_a: str | None = None
        if len(expr) >= 3 and _is_kw(expr[-2], "as") and expr[-1].kind == "IDENT":
            col_a = normalize_ident(expr[-1].value)
            expr = expr[:-2]
        elif (
            len(expr) >= 2
            and expr[-1].kind == "IDENT"
            and (expr[-2].kind in ("IDENT", "STR", "NUM") or expr[-2] == Token("OP", ")"))
        ):
            col_a = normalize_ident(expr[-1].value)
            expr = expr[:-1]
        out_cols.append(col_a if col_a is not None else f"column{c_idx + 1}")
        expr_list.append(expr)
    out_rows: list[list[str | None]] = []
    for r in ordered_rows:
        out_r: list[str | None] = []
        for ex in expr_list:
            ok, val = _eval_row_expr(ex, src_cols, r)
            if not ok:
                return None
            out_r.append(val)
        out_rows.append(out_r)
    if is_distinct:
        out_rows = [list(r) for r in dict.fromkeys(tuple(r) for r in out_rows)]
    return out_cols, out_rows


def _parse_const_table_source(
    src_toks: list[Token],
    ctes: dict[str, tuple[list[str], list[list[str | None]]]] | None = None,
    *,
    _allow_subquery: bool = True,
    _depth: int = 0,
) -> tuple[list[str], list[list[str | None]]] | None:
    """Parse a constant ``FROM`` source into ``(col_names, rows)``.

    Supports:
    - ``(VALUES (...), (...)) [AS] [alias [(c1, c2, ...)]]``
    - ``unnest(<array_expr>) [WITH ORDINALITY] [AS] [alias [(c1 [, ord])]]``
    - ``string_to_table(...)`` / ``regexp_split_to_table(...)``
    - ``(SELECT ... UNION [ALL] SELECT ... ...) [AS] [alias [(c1, c2, ...)]]``
    - CTE reference ``<cte_name> [[AS] alias [(c1, c2, ...)]]``
    """
    n = len(src_toks)
    if n == 0 or _depth > 8:
        return None

    # Support multi-source constant FROM lists: comma-joins, `CROSS JOIN`, and `[INNER] JOIN ... ON <cond>`
    top_commas = _split_top_level_commas(src_toks)
    if len(top_commas) > 1:
        acc_cols: list[str] = []
        acc_rows: list[list[str | None]] = [[]]
        for part in top_commas:
            sub = _parse_const_table_source(part, ctes=ctes)
            if sub is None:
                return None
            sc, sr = sub
            if len(acc_rows) * len(sr) > 256:
                return None
            acc_cols.extend(sc)
            acc_rows = [r1 + r2 for r1 in acc_rows for r2 in sr]
        return acc_cols, acc_rows

    # Check for top-level `CROSS JOIN` or `[INNER] JOIN ... ON <cond>`
    j_depth = 0
    join_idx = -1
    join_start = -1
    is_cross = False
    for k in range(n):
        tk = src_toks[k]
        if tk == Token("OP", "("):
            j_depth += 1
        elif tk == Token("OP", ")"):
            j_depth = max(0, j_depth - 1)
        elif j_depth == 0 and _is_kw(tk, "join"):
            join_idx = k
            join_start = k
            if k >= 1 and _is_kw(src_toks[k - 1], "cross"):
                join_start = k - 1
                is_cross = True
            elif k >= 1 and _is_kw(src_toks[k - 1], "inner"):
                join_start = k - 1
            break
    if join_idx != -1 and join_start > 0:
        lhs_src = _parse_const_table_source(src_toks[:join_start], ctes=ctes)
        rhs_tail = src_toks[join_idx + 1 :]
        on_idx = -1
        if not is_cross:
            od = 0
            for ok_i, ot in enumerate(rhs_tail):
                if ot == Token("OP", "("):
                    od += 1
                elif ot == Token("OP", ")"):
                    od = max(0, od - 1)
                elif od == 0 and _is_kw(ot, "on"):
                    on_idx = ok_i
                    break
        rhs_slice = rhs_tail[:on_idx] if on_idx != -1 else rhs_tail
        on_toks = rhs_tail[on_idx + 1 :] if on_idx != -1 else None
        rhs_src = _parse_const_table_source(rhs_slice, ctes=ctes)
        if lhs_src is not None and rhs_src is not None:
            lc, lr = lhs_src
            rc, rr = rhs_src
            if len(lr) * len(rr) <= 256:
                comb_cols = lc + rc
                comb_rows = [r1 + r2 for r1 in lr for r2 in rr]
                if on_toks is not None:
                    filt = _filter_const_rows(comb_cols, comb_rows, on_toks)
                    if filt is None:
                        return None
                    comb_rows = filt
                return comb_cols, comb_rows

    j = 0
    if _is_kw(src_toks[j], "lateral"):
        j += 1
    if j >= n:
        return None

    def _read_alias_cols(scan: int) -> tuple[str | None, list[str]]:
        tbl_alias: str | None = None
        cols: list[str] = []
        has_as = False
        if scan < n and _is_kw(src_toks[scan], "as"):
            has_as = True
            scan += 1
        if scan < n and src_toks[scan].kind == "IDENT":
            cand = normalize_ident(src_toks[scan].value)
            if has_as or src_toks[scan].quoted or cand not in _SQL_FROM_CLAUSE_STOPS:
                tbl_alias = cand
                scan += 1
        if scan < n and src_toks[scan] == Token("OP", "("):
            cl_c = _find_matching_paren(src_toks, scan)
            if cl_c is not None:
                cols = [
                    normalize_ident(t.value)
                    for t in src_toks[scan + 1 : cl_c]
                    if t.kind == "IDENT"
                ]
        return tbl_alias, cols

    # Case 1: `[pg_catalog.](unnest | string_to_table | regexp_split_to_table |
    #          jsonb_array_elements_text | json_array_elements_text | jsonb_array_elements | json_array_elements |
    #          jsonb_each_text | json_each_text | jsonb_each | json_each | generate_series)(...)
    #          [WITH ORDINALITY] [AS] [alias [(c1, ...)]]`
    u_idx = j
    if (
        u_idx + 2 < n
        and src_toks[u_idx].kind == "IDENT"
        and normalize_ident(src_toks[u_idx].value) == "pg_catalog"
        and src_toks[u_idx + 1] == Token("OP", ".")
    ):
        u_idx += 2
    if (
        u_idx + 1 < n
        and src_toks[u_idx].kind == "IDENT"
        and src_toks[u_idx + 1] == Token("OP", "(")
    ):
        srf_name = normalize_ident(src_toks[u_idx].value)
        if srf_name in (
            "unnest", "string_to_table", "regexp_split_to_table",
            "jsonb_array_elements_text", "json_array_elements_text",
            "jsonb_array_elements", "json_array_elements",
            "jsonb_each_text", "json_each_text", "jsonb_each", "json_each",
            "generate_series",
        ):
            cl = _find_matching_paren(src_toks, u_idx + 1)
            if cl is None:
                return None
            inner_srf = src_toks[u_idx + 2 : cl]
            scan = cl + 1
            with_ord = False
            if (
                scan + 1 < n
                and _is_kw(src_toks[scan], "with")
                and _is_kw(src_toks[scan + 1], "ordinality")
            ):
                with_ord = True
                scan += 2
            tbl_alias, col_aliases = _read_alias_cols(scan)

            if srf_name == "unnest":
                u_args = _split_call_args(inner_srf)
                if not u_args:
                    return None
                if len(u_args) == 1:
                    elems = _eval_pg_array_elements(u_args[0], ctes=ctes)
                    if elems is None:
                        return None
                    if with_ord:
                        rows = [[el, str(k)] for k, el in enumerate(elems, 1)]
                        cols = (
                            col_aliases[:2]
                            if len(col_aliases) >= 2
                            else ([col_aliases[0], "ordinality"] if len(col_aliases) == 1 else [tbl_alias or "unnest", "ordinality"])
                        )
                    else:
                        rows = [[el] for el in elems]
                        cols = col_aliases if col_aliases else [tbl_alias or "unnest"]
                    return cols, rows
                # Multi-argument PG18 `unnest(arr1, arr2, ...)`: positional zip padded with NULLs
                col_arrays: list[list[str | None]] = []
                for ua in u_args:
                    arr_v = _eval_pg_array_elements(ua, ctes=ctes)
                    if arr_v is None:
                        return None
                    col_arrays.append(arr_v)
                max_len = max((len(a) for a in col_arrays), default=0)
                rows = []
                for r_i in range(max_len):
                    r_vals = [a[r_i] if r_i < len(a) else None for a in col_arrays]
                    if with_ord:
                        r_vals.append(str(r_i + 1))
                    rows.append(r_vals)
                base_n = len(col_arrays)
                default_u_cols = [f"unnest{c_i}" if c_i > 0 else "unnest" for c_i in range(base_n)]
                if with_ord:
                    default_u_cols.append("ordinality")
                if col_aliases:
                    cols = list(col_aliases[: len(default_u_cols)])
                    if len(cols) < len(default_u_cols):
                        cols.extend(default_u_cols[len(cols) :])
                else:
                    cols = default_u_cols
                return cols, rows

            if srf_name in ("jsonb_each_text", "json_each_text", "jsonb_each", "json_each"):
                folded_j = _fold_scalar_tokens_pass(inner_srf)
                js0 = _single_json_str(folded_j)
                if js0 is None:
                    return None
                ok_j, doc = _parse_json_doc_str(js0)
                if not ok_j or not isinstance(doc, dict):
                    return None
                as_text = srf_name.endswith("_text")
                rows = []
                for ord_i, (k_j, v_j) in enumerate(doc.items(), 1):
                    v_str = _json_val_to_text(v_j) if as_text else json.dumps(v_j, separators=(",", ":"))
                    row_j: list[str | None] = [k_j, v_str]
                    if with_ord:
                        row_j.append(str(ord_i))
                    rows.append(row_j)
                default_e_cols = ["key", "value", "ordinality"] if with_ord else ["key", "value"]
                if col_aliases:
                    cols = list(col_aliases[: len(default_e_cols)])
                    if len(cols) < len(default_e_cols):
                        cols.extend(default_e_cols[len(cols) :])
                else:
                    cols = default_e_cols
                return cols, rows

            elems = None
            default_single_col = tbl_alias or srf_name
            if srf_name == "string_to_table":
                elems = _eval_pg_array_elements(
                    [Token("IDENT", "string_to_array", quoted=False)] + src_toks[u_idx + 1 : cl + 1],
                    ctes=ctes,
                )
            elif srf_name == "regexp_split_to_table":
                elems = _eval_pg_array_elements(
                    [Token("IDENT", "regexp_split_to_array", quoted=False)] + src_toks[u_idx + 1 : cl + 1],
                    ctes=ctes,
                )
            elif srf_name in (
                "jsonb_array_elements_text", "json_array_elements_text",
                "jsonb_array_elements", "json_array_elements",
            ):
                folded_j = _fold_scalar_tokens_pass(inner_srf)
                js0 = _single_json_str(folded_j)
                if js0 is not None:
                    ok_j, doc = _parse_json_doc_str(js0)
                    if ok_j and isinstance(doc, list):
                        if srf_name.endswith("_text"):
                            elems = [_json_val_to_text(el) for el in doc]
                        else:
                            elems = [json.dumps(el, separators=(",", ":")) for el in doc]
                        default_single_col = tbl_alias or "value"
            elif srf_name == "generate_series":
                gs_args = _split_call_args(inner_srf)
                if 2 <= len(gs_args) <= 3:
                    g_start = _eval_int_expr(gs_args[0])
                    g_stop = _eval_int_expr(gs_args[1])
                    g_step = _eval_int_expr(gs_args[2]) if len(gs_args) == 3 else 1
                    if g_start is not None and g_stop is not None and g_step is not None and g_step != 0:
                        if (g_step > 0 and g_start > g_stop) or (g_step < 0 and g_start < g_stop):
                            elems = []
                        else:
                            count = ((g_stop - g_start) // g_step) + 1
                            if 0 <= count <= 10000:
                                elems = [str(g_start + k * g_step) for k in range(count)]

            if elems is None:
                return None
            if with_ord:
                rows = [[el, str(k)] for k, el in enumerate(elems, 1)]
                if len(col_aliases) >= 2:
                    cols = col_aliases[:2]
                elif len(col_aliases) == 1:
                    cols = [col_aliases[0], "ordinality"]
                else:
                    cols = [default_single_col, "ordinality"]
            else:
                rows = [[el] for el in elems]
                cols = col_aliases if col_aliases else [default_single_col]
            return cols, rows

    # Case 2: Parenthesized `(VALUES ...)`, `(SELECT ... UNION [ALL] SELECT ...)`, or `(SELECT ... FROM ...)`
    if src_toks[j] == Token("OP", "("):
        cl = _find_matching_paren(src_toks, j)
        if cl is None:
            return None
        inner = src_toks[j + 1 : cl]
        if not inner:
            return None
        _, col_aliases = _read_alias_cols(cl + 1)

        # 2a. `(VALUES (...), (...))`
        if _is_kw(inner[0], "values"):
            rows = []
            k = 1
            m_in = len(inner)
            while k < m_in:
                if inner[k] == Token("OP", "("):
                    cl_r = _find_matching_paren(inner, k)
                    if cl_r is None:
                        break
                    row_vals: list[str | None] = []
                    for part in _split_call_args(inner[k + 1 : cl_r]):
                        if _is_sql_null(part):
                            row_vals.append(None)
                        else:
                            s = _single_str(part)
                            if s is not None:
                                row_vals.append(s)
                            else:
                                iv = _eval_int_expr(part)
                                if iv is None:
                                    return None
                                row_vals.append(str(iv))
                    rows.append(row_vals)
                    k = cl_r + 1
                elif inner[k].kind == "STR":
                    rows.append([inner[k].value])
                    k += 1
                else:
                    break
                if k < m_in and inner[k] == Token("OP", ","):
                    k += 1
                    continue
                break
            if not rows:
                return None
            max_cols = max(len(r) for r in rows)
            cols = col_aliases if col_aliases else [f"column{c + 1}" for c in range(max_cols)]
            return cols, rows

        # 2b. `(SELECT ... [UNION [ALL] SELECT ...])`
        branches: list[list[Token]] = []
        cur_b: list[Token] = []
        has_distinct_union = False
        b_depth = 0
        k = 0
        m_in = len(inner)
        while k < m_in:
            tk = inner[k]
            if tk == Token("OP", "("):
                b_depth += 1
                cur_b.append(tk)
                k += 1
            elif tk == Token("OP", ")"):
                b_depth = max(0, b_depth - 1)
                cur_b.append(tk)
                k += 1
            elif b_depth == 0 and _is_kw(tk, "union") and not (k > 0 and _is_kw(inner[k - 1], "as")):
                if cur_b:
                    branches.append(cur_b)
                    cur_b = []
                k += 1
                if k < m_in and _is_kw(inner[k], "all"):
                    k += 1
                elif k < m_in and _is_kw(inner[k], "distinct"):
                    has_distinct_union = True
                    k += 1
                else:
                    has_distinct_union = True
            else:
                cur_b.append(tk)
                k += 1
        if cur_b:
            branches.append(cur_b)
        if not branches:
            return None

        rows = []
        default_cols: list[str] = []
        for b_idx, br in enumerate(branches):
            while (
                len(br) >= 3
                and br[0] == Token("OP", "(")
                and _find_matching_paren(br, 0) == len(br) - 1
            ):
                br = br[1:-1]
            if not br or not _is_kw(br[0], "select"):
                if _allow_subquery:
                    sub_q_res = _eval_const_query_table(inner, outer_ctes=ctes, _depth=_depth + 1)
                    if sub_q_res is not None:
                        sc, sr = sub_q_res
                        return (col_aliases if col_aliases else sc), sr
                return None
            sel_i = 1
            if sel_i < len(br) and (_is_kw(br[sel_i], "all") or _is_kw(br[sel_i], "distinct")):
                sel_i += 1
            # If this branch has a FROM clause, delegate the parenthesized subquery to `_eval_const_query_table`
            proj_end = len(br)
            sd = 0
            for si in range(sel_i, len(br)):
                if br[si] == Token("OP", "("):
                    sd += 1
                elif br[si] == Token("OP", ")"):
                    sd = max(0, sd - 1)
                elif (
                    sd == 0
                    and br[si].kind == "IDENT"
                    and not br[si].quoted
                    and normalize_ident(br[si].value) in (
                        "from", "where", "group", "having", "order", "limit",
                    )
                    and not (si > sel_i and _is_kw(br[si - 1], "as"))
                ):
                    proj_end = si
                    if _is_kw(br[si], "from"):
                        if _allow_subquery and len(branches) == 1:
                            sub_q_res = _eval_const_query_table(inner, outer_ctes=ctes, _depth=_depth + 1)
                            if sub_q_res is not None:
                                sc, sr = sub_q_res
                                return (col_aliases if col_aliases else sc), sr
                        return None
                    break
            items = _split_top_level_commas(br[sel_i:proj_end])
            if not items:
                return None
            row_vals = []
            for c_idx, item in enumerate(items):
                expr = item
                col_a: str | None = None
                if len(expr) >= 3 and _is_kw(expr[-2], "as") and expr[-1].kind == "IDENT":
                    col_a = normalize_ident(expr[-1].value)
                    expr = expr[:-2]
                elif (
                    len(expr) >= 2
                    and expr[-1].kind == "IDENT"
                    and (expr[-2].kind in ("IDENT", "STR", "NUM") or expr[-2] == Token("OP", ")"))
                ):
                    col_a = normalize_ident(expr[-1].value)
                    expr = expr[:-1]
                if b_idx == 0:
                    default_cols.append(col_a if col_a is not None else f"column{c_idx + 1}")
                if _is_sql_null(expr):
                    row_vals.append(None)
                else:
                    s = _single_str(expr)
                    if s is not None:
                        row_vals.append(s)
                    else:
                        iv = _eval_int_expr(expr)
                        if iv is None:
                            return None
                        row_vals.append(str(iv))
            rows.append(row_vals)
        if not rows:
            return None
        if has_distinct_union:
            rows = [list(r) for r in dict.fromkeys(tuple(r) for r in rows)]
        cols = col_aliases if col_aliases else default_cols
        return cols, rows

    # Case 3: CTE reference `<cte_name> [[AS] alias [(c1, c2, ...)]]`
    if ctes and src_toks[j].kind == "IDENT":
        cte_ref = normalize_ident(src_toks[j].value)
        if cte_ref in ctes:
            cte_cols, cte_rows = ctes[cte_ref]
            _, col_aliases = _read_alias_cols(j + 1)
            return (col_aliases if col_aliases else list(cte_cols)), [list(r) for r in cte_rows]

    return None


def _extract_col_ref(toks: list[Token]) -> str | None:
    """Extract a normalized column name from ``col`` or ``alias.col``."""
    cleaned = _strip_benign_casts(toks)
    while (
        len(cleaned) >= 3
        and cleaned[0] == Token("OP", "(")
        and _find_matching_paren(cleaned, 0) == len(cleaned) - 1
    ):
        cleaned = _strip_benign_casts(cleaned[1:-1])
    if len(cleaned) == 1 and cleaned[0].kind == "IDENT":
        return normalize_ident(cleaned[0].value)
    if (
        len(cleaned) == 3
        and cleaned[0].kind == "IDENT"
        and cleaned[1] == Token("OP", ".")
        and cleaned[2].kind == "IDENT"
    ):
        return normalize_ident(cleaned[2].value)
    return None


def _parse_order_by_specs(order_tail: list[Token]) -> list[tuple[str | int | None, bool, bool]]:
    """Parse comma-separated ``ORDER BY`` items into ``[(col_or_ordinal, is_desc, is_negated), ...]``."""
    specs: list[tuple[str | int | None, bool, bool]] = []
    for item in _split_call_args(order_tail):
        toks = list(item)
        if not toks:
            continue
        is_desc = False
        is_negated = False
        # Strip trailing NULLS FIRST / NULLS LAST
        if len(toks) >= 2 and _is_kw(toks[-2], "nulls") and (_is_kw(toks[-1], "first") or _is_kw(toks[-1], "last")):
            toks = toks[:-2]
        if toks and _is_kw(toks[-1], "desc"):
            is_desc = True
            toks = toks[:-1]
        elif toks and _is_kw(toks[-1], "asc"):
            toks = toks[:-1]
        toks = _strip_benign_casts(toks)
        # Strip balanced outer parens and optional leading unary `-` / `+` (`ORDER BY -i`, `ORDER BY -(t.i)`)
        while (
            len(toks) >= 3
            and toks[0] == Token("OP", "(")
            and _find_matching_paren(toks, 0) == len(toks) - 1
        ):
            toks = toks[1:-1]
        if toks and toks[0] == Token("OP", "-"):
            is_negated = True
            toks = toks[1:]
        elif toks and toks[0] == Token("OP", "+"):
            toks = toks[1:]
        col = _extract_col_ref(toks)
        if col is not None:
            specs.append((col, is_desc, is_negated))
        else:
            iv = _eval_int_expr(toks)
            specs.append((iv, is_desc, is_negated))
    return specs


def _sort_const_rows(
    col_names: list[str],
    rows: list[list[str | None]],
    order_specs: list[tuple[str | int | None, bool, bool]],
) -> list[list[str | None]]:
    """Sort constant ``rows`` by ``order_specs`` (supporting numeric, lexicographical,
    and negated ``ORDER BY -i`` sorting)."""
    ordered = list(rows)
    for ord_key, ord_desc, ord_neg in reversed(order_specs):
        if isinstance(ord_key, int) and 1 <= ord_key <= len(col_names):
            ord_idx = ord_key - 1
        elif isinstance(ord_key, str) and ord_key in col_names:
            ord_idx = col_names.index(ord_key)
        else:
            ord_idx = 0

        def _sort_key(
            r: list[str | None], _oi: int = ord_idx, _neg: bool = ord_neg
        ) -> tuple[int, Decimal, str]:
            v = r[_oi] if _oi < len(r) else None
            if v is None:
                return (2, Decimal(0), "")
            try:
                d = Decimal(v)
                return (0, -d if _neg else d, "")
            except InvalidOperation:
                return (1, Decimal(0), v)

        ordered.sort(key=_sort_key, reverse=ord_desc)
    return ordered


def _eval_agg_rows(
    col_names: list[str],
    rows: list[list[str | None]],
    *,
    col_name: str | None,
    const_val: str | None,
    expr_toks: list[Token] | None,
    is_distinct: bool,
    order_specs: list[tuple[str | int | None, bool, bool]],
) -> list[str | None] | None:
    """Evaluate ordered/distinct column or expression extraction over constant ``rows``."""
    ordered = _sort_const_rows(col_names, rows, order_specs)
    if const_val is not None:
        vals: list[str | None] = [const_val for _ in ordered]
    elif col_name is not None:
        col_idx = col_names.index(col_name) if col_name in col_names else 0
        vals = [r[col_idx] if col_idx < len(r) else None for r in ordered]
    elif expr_toks is not None:
        vals = []
        for r in ordered:
            ok, v = _eval_row_expr(expr_toks, col_names, r)
            if not ok:
                return None
            vals.append(v)
    else:
        return None
    if is_distinct:
        vals = list(dict.fromkeys(vals))
    return vals


def _eval_agg_call_against_source(
    fn_name: str,
    inner: list[Token],
    col_names: list[str],
    rows: list[list[str | None]],
) -> tuple[str, object] | None:
    """Evaluate ``string_agg(...)`` -> ``('str', s)`` or ``array_agg(...)`` ->
    ``('arr', elems)`` against constant ``(col_names, rows)``."""
    # Split off top-level `ORDER BY ...` inside aggregate argument list
    order_specs: list[tuple[str | int | None, bool, bool]] = []
    core = inner
    depth = 0
    for m in range(len(inner) - 1):
        if inner[m] == Token("OP", "("):
            depth += 1
        elif inner[m] == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _is_kw(inner[m], "order") and _is_kw(inner[m + 1], "by"):
            order_specs = _parse_order_by_specs(inner[m + 2 :])
            core = inner[:m]
            break

    args = _split_call_args(core)
    if fn_name == "string_agg":
        if len(args) != 2:
            return None
        sep = _single_str(args[1])
        if sep is None:
            return None
        arg0 = list(args[0])
        is_distinct = False
        if arg0 and (_is_kw(arg0[0], "distinct") or _is_kw(arg0[0], "all")):
            is_distinct = _is_kw(arg0[0], "distinct")
            arg0 = arg0[1:]
        s0 = _single_str(arg0)
        col_name = None if s0 is not None else _extract_col_ref(arg0)
        vals = _eval_agg_rows(
            col_names,
            rows,
            col_name=col_name,
            const_val=s0,
            expr_toks=arg0 if (s0 is None and col_name is None) else None,
            is_distinct=is_distinct,
            order_specs=order_specs,
        )
        if vals is None:
            return None
        non_null = [v for v in vals if v is not None]
        if not non_null:
            return None
        return ("str", sep.join(non_null))

    if fn_name == "array_agg":
        if len(args) != 1:
            return None
        arg0 = list(args[0])
        is_distinct = False
        if arg0 and (_is_kw(arg0[0], "distinct") or _is_kw(arg0[0], "all")):
            is_distinct = _is_kw(arg0[0], "distinct")
            arg0 = arg0[1:]
        s0 = _single_str(arg0)
        col_name = None if s0 is not None else _extract_col_ref(arg0)
        vals = _eval_agg_rows(
            col_names,
            rows,
            col_name=col_name,
            const_val=s0,
            expr_toks=arg0 if (s0 is None and col_name is None) else None,
            is_distinct=is_distinct,
            order_specs=order_specs,
        )
        if vals is None:
            return None
        return ("arr", vals)

    return None


def _array_elems_to_tokens(elems: list[str | None]) -> list[Token]:
    toks: list[Token] = [Token("IDENT", "ARRAY", quoted=False), Token("OP", "[")]
    for idx, el in enumerate(elems):
        if idx > 0:
            toks.append(Token("OP", ","))
        if el is None:
            toks.append(Token("IDENT", "null", quoted=False))
        else:
            toks.append(Token("STR", el, quoted=True))
    toks.append(Token("OP", "]"))
    return toks


def _fold_agg_calls_in_slice(
    proj_toks: list[Token],
    col_names: list[str],
    rows: list[list[str | None]],
) -> tuple[list[Token], list[str], bool]:
    """Replace ``[pg_catalog.]string_agg(...)`` and ``[pg_catalog.]array_agg(...)``
    in ``proj_toks`` (outside nested ``(SELECT ...)`` subqueries) using ``(col_names, rows)``."""
    out: list[Token] = []
    emitted_strs: list[str] = []
    changed = False
    i, n = 0, len(proj_toks)
    while i < n:
        # Leave nested `(SELECT ...)` subqueries untouched for their own FROM scope
        if (
            proj_toks[i] == Token("OP", "(")
            and i + 1 < n
            and _is_kw(proj_toks[i + 1], "select")
        ):
            cl = _find_matching_paren(proj_toks, i)
            if cl is not None:
                out.extend(proj_toks[i : cl + 1])
                i = cl + 1
                continue
        fn_name: str | None = None
        lparen = -1
        if (
            proj_toks[i].kind == "IDENT"
            and i + 3 < n
            and normalize_ident(proj_toks[i].value) == "pg_catalog"
            and proj_toks[i + 1] == Token("OP", ".")
            and proj_toks[i + 2].kind == "IDENT"
            and proj_toks[i + 3] == Token("OP", "(")
        ):
            cand = normalize_ident(proj_toks[i + 2].value)
            if cand in ("string_agg", "array_agg"):
                fn_name = cand
                lparen = i + 3
        elif (
            proj_toks[i].kind == "IDENT"
            and i + 1 < n
            and proj_toks[i + 1] == Token("OP", "(")
        ):
            cand = normalize_ident(proj_toks[i].value)
            if cand in ("string_agg", "array_agg"):
                fn_name = cand
                lparen = i + 1
        if fn_name is not None:
            cl = _find_matching_paren(proj_toks, lparen)
            if cl is not None:
                agg_rows = rows
                end_agg = cl + 1
                # Optional SQL `FILTER (WHERE <cond>)` right after aggregate call
                if (
                    end_agg + 1 < n
                    and _is_kw(proj_toks[end_agg], "filter")
                    and proj_toks[end_agg + 1] == Token("OP", "(")
                ):
                    cl_f = _find_matching_paren(proj_toks, end_agg + 1)
                    if cl_f is not None:
                        f_inner = proj_toks[end_agg + 2 : cl_f]
                        if f_inner and _is_kw(f_inner[0], "where"):
                            filtered_agg = _filter_const_rows(col_names, rows, f_inner[1:])
                            if filtered_agg is None:
                                agg_rows = []
                                end_agg = -1
                            else:
                                agg_rows = filtered_agg
                                end_agg = cl_f + 1
                        else:
                            end_agg = -1
                if end_agg != -1:
                    res = _eval_agg_call_against_source(
                        fn_name, proj_toks[lparen + 1 : cl], col_names, agg_rows
                    )
                    if res is not None:
                        kind, val = res
                        if kind == "str" and isinstance(val, str):
                            out.append(Token("STR", val, quoted=True))
                            emitted_strs.append(val)
                            i = end_agg
                            changed = True
                            continue
                        if kind == "arr" and isinstance(val, list):
                            out.extend(_array_elems_to_tokens(val))
                            i = end_agg
                            changed = True
                            continue
        out.append(proj_toks[i])
        i += 1
    return out, emitted_strs, changed


def _eval_non_agg_projections_over_rows(
    proj_toks: list[Token],
    col_names: list[str],
    rows: list[list[str | None]],
) -> list[str]:
    """Evaluate non-aggregate projection expressions (e.g. ``SELECT a || b FROM
    (VALUES ('po', 'int')) AS t(a, b)``) against every constant row and return
    all folded string values."""
    emitted: list[str] = []
    for item in _split_top_level_commas(proj_toks):
        if not item:
            continue
        expr = item
        if len(expr) >= 3 and _is_kw(expr[-2], "as") and expr[-1].kind == "IDENT":
            expr = expr[:-2]
        elif (
            len(expr) >= 2
            and expr[-1].kind == "IDENT"
            and (expr[-2].kind in ("IDENT", "STR", "NUM") or expr[-2] == Token("OP", ")"))
        ):
            expr = expr[:-1]
        for r in rows:
            ok, val = _eval_row_expr(expr, col_names, r)
            if ok and val is not None:
                emitted.append(val)
    return emitted


def _fold_select_with_const_from(
    select_toks: list[Token],
    outer_ctes: dict[str, tuple[list[str], list[list[str | None]]]] | None = None,
) -> tuple[list[Token] | None, list[str]]:
    """If ``select_toks`` is ``[WITH ...] SELECT <proj> FROM <const_source> [WHERE ...] [ORDER BY ...] [LIMIT ...]``,
    fold any ``string_agg``/``array_agg`` calls OR non-aggregate row projections in ``<proj>``."""
    ctes, start_idx = _extract_const_ctes(select_toks, outer_ctes=outer_ctes)
    core = select_toks[start_idx:]
    if not core or not _is_kw(core[0], "select"):
        return None, []
    sel_start = 1
    if sel_start < len(core) and (
        _is_kw(core[sel_start], "all") or _is_kw(core[sel_start], "distinct")
    ):
        sel_start += 1
    depth = 0
    from_idx = -1
    for m in range(sel_start, len(core)):
        tk = core[m]
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _is_kw(tk, "from") and not (m > sel_start and _is_kw(core[m - 1], "as")):
            from_idx = m
            break
    if from_idx == -1:
        return None, []
    from_slice, where_toks, order_toks, limit_val = _split_select_from_clauses(core[from_idx + 1 :])
    src = _parse_const_table_source(from_slice, ctes=ctes)
    if src is None:
        return None, []
    col_names, rows = src
    if where_toks is not None:
        filtered = _filter_const_rows(col_names, rows, where_toks)
        if filtered is None:
            return None, []
        rows = filtered
    if order_toks is not None:
        rows = _sort_const_rows(col_names, rows, _parse_order_by_specs(order_toks))
    if limit_val is not None:
        rows = rows[: max(0, limit_val)]
    proj_slice = core[sel_start:from_idx]
    new_proj, emitted, changed = _fold_agg_calls_in_slice(
        proj_slice, col_names, rows
    )
    if changed:
        return new_proj, emitted
    row_vals = _eval_non_agg_projections_over_rows(proj_slice, col_names, rows)
    if row_vals:
        if len(row_vals) == 1:
            return [Token("STR", row_vals[0], quoted=True)], row_vals
        return None, row_vals
    return None, []


def extract_all_strings(tokens: list[Token]) -> list[str]:
    """Return every raw string literal AND every constant-folded string value
    (including hex/bit/bytea-hex/octal/JSON-\\u/XML-entity decoded strings) from ``tokens``."""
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
        if _BYTEA_OCTAL_RE.search(val):
            decoded_oct = _decode_c_escape_string(val)
            if decoded_oct and decoded_oct not in seen:
                seen.add(decoded_oct)
                collected.append(decoded_oct)
        if "\\u" in val:
            decoded_json = _decode_json_unicode_escapes(val)
            if decoded_json and decoded_json not in seen:
                seen.add(decoded_json)
                collected.append(decoded_json)
        if _XML_NUM_ENTITY_RE.search(val):
            decoded_xml = html.unescape(val)
            if decoded_xml and decoded_xml not in seen:
                seen.add(decoded_xml)
                collected.append(decoded_xml)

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
    max_passes = min(512, max(64, len(tokens)))
    for _ in range(max_passes):
        changed = False
        nxt: list[Token] = []
        i, n = 0, len(work)
        while i < n:
            # 0a. Rewrite `OPERATOR ( [schema .] || )` -> `||` so concat chains fold cleanly
            if (
                work[i].kind == "IDENT"
                and normalize_ident(work[i].value) == "operator"
                and i + 1 < n
                and work[i + 1] == Token("OP", "(")
            ):
                cl_op = _find_matching_paren(work, i + 1)
                if cl_op is not None:
                    op_inner = work[i + 2 : cl_op]
                    if (
                        (len(op_inner) == 1 and op_inner[0] == Token("OP", "||"))
                        or (
                            len(op_inner) == 3
                            and op_inner[0].kind == "IDENT"
                            and op_inner[1] == Token("OP", ".")
                            and op_inner[2] == Token("OP", "||")
                        )
                    ):
                        nxt.append(Token("OP", "||"))
                        i = cl_op + 1
                        changed = True
                        continue

            # 0a-bis. Strip `COLLATE [schema .] <ident>` modifiers inside expressions
            if nxt:
                col_end = _match_collate_clause_at(work, i)
                if col_end is not None:
                    i = col_end
                    changed = True
                    continue

            # 0a-ter. Fold JSON/JSONB extraction & concat operators (`->`, `->>`, `#>`, `#>>`, `||`)
            json_res = _eval_json_op_at(work, i)
            if json_res is not None:
                j_toks, j_str, j_end = json_res
                if j_str is not None:
                    _add(j_str)
                nxt.extend(j_toks)
                i = j_end
                changed = True
                continue

            # 0b. Strip leading typed-string literal prefix: `[pg_catalog.]text 'po'` / `bytea '\x706f'`
            if work[i].kind == "IDENT":
                str_idx = _match_typed_literal_prefix(work, i, _SAFE_STR_CAST_TYPES)
                if str_idx is not None:
                    type_idents = [
                        normalize_ident(t.value)
                        for t in work[i:str_idx]
                        if t.kind == "IDENT" and normalize_ident(t.value) != "pg_catalog"
                    ]
                    if type_idents == ["bytea"]:
                        dec_b = _decode_pg_bytea_literal(work[str_idx].value)
                        _add(dec_b)
                        nxt.append(Token("STR", dec_b, quoted=True))
                    else:
                        nxt.append(work[str_idx])
                    i = str_idx + 1
                    changed = True
                    continue

            # 0c. Fold bare `ARRAY[...][<idx|lo:hi>]`, `ARRAY(SELECT ...)`, and `<arr_fn>(...)[<idx|lo:hi>]`
            if (
                work[i].kind == "IDENT"
                and normalize_ident(work[i].value) == "array"
                and i + 1 < n
                and work[i + 1] == Token("OP", "(")
            ):
                cl_aq = _find_matching_paren(work, i + 1)
                if cl_aq is not None:
                    q_elems = _eval_pg_array_elements(work[i : cl_aq + 1])
                    if q_elems is not None:
                        nxt.extend(_array_elems_to_tokens(q_elems))
                        i = cl_aq + 1
                        changed = True
                        continue
            if (
                work[i].kind == "IDENT"
                and normalize_ident(work[i].value) == "array"
                and i + 1 < n
                and work[i + 1] == Token("OP", "[")
            ):
                cl_arr = _find_matching_bracket(work, i + 1)
                if cl_arr is not None and cl_arr + 1 < n and work[cl_arr + 1] == Token("OP", "["):
                    cl_idx = _find_matching_bracket(work, cl_arr + 1)
                    if cl_idx is not None:
                        elems = _eval_pg_array_elements(work[i : cl_arr + 1])
                        if elems is not None:
                            sub_r = _eval_array_subscript_or_slice(elems, work[cl_arr + 2 : cl_idx])
                            if sub_r is not None:
                                if sub_r[0] == "str" and isinstance(sub_r[1], str):
                                    _add(sub_r[1])
                                    nxt.append(Token("STR", sub_r[1], quoted=True))
                                elif sub_r[0] == "null":
                                    nxt.append(Token("IDENT", "null", quoted=False))
                                elif sub_r[0] == "arr" and isinstance(sub_r[1], list):
                                    nxt.extend(_array_elems_to_tokens(sub_r[1]))
                                i = cl_idx + 1
                                changed = True
                                continue
            # Bare `[pg_catalog.]<array_fn>(...)[<idx|lo:hi>]` without outer parens
            arr_lp = -1
            if (
                work[i].kind == "IDENT"
                and i + 3 < n
                and normalize_ident(work[i].value) == "pg_catalog"
                and work[i + 1] == Token("OP", ".")
                and work[i + 2].kind == "IDENT"
                and normalize_ident(work[i + 2].value) in _ARRAY_RETURNING_FUNCS
                and work[i + 3] == Token("OP", "(")
            ):
                arr_lp = i + 3
            elif (
                work[i].kind == "IDENT"
                and i + 1 < n
                and normalize_ident(work[i].value) in _ARRAY_RETURNING_FUNCS
                and work[i + 1] == Token("OP", "(")
            ):
                arr_lp = i + 1
            if arr_lp != -1:
                cl_af = _find_matching_paren(work, arr_lp)
                if cl_af is not None and cl_af + 1 < n and work[cl_af + 1] == Token("OP", "["):
                    cl_idx = _find_matching_bracket(work, cl_af + 1)
                    if cl_idx is not None:
                        elems = _eval_pg_array_elements(work[i : cl_af + 1])
                        if elems is not None:
                            sub_r = _eval_array_subscript_or_slice(elems, work[cl_af + 2 : cl_idx])
                            if sub_r is not None:
                                if sub_r[0] == "str" and isinstance(sub_r[1], str):
                                    _add(sub_r[1])
                                    nxt.append(Token("STR", sub_r[1], quoted=True))
                                elif sub_r[0] == "null":
                                    nxt.append(Token("IDENT", "null", quoted=False))
                                elif sub_r[0] == "arr" and isinstance(sub_r[1], list):
                                    nxt.extend(_array_elems_to_tokens(sub_r[1]))
                                i = cl_idx + 1
                                changed = True
                                continue

            # 1. Strip benign casts immediately after STR (decoding `::bytea` hex/octal segments!)
            if work[i].kind == "STR" and i + 1 < n and work[i + 1] == Token("OP", "::"):
                cast_match = _match_safe_cast_with_type_at(work, i + 1)
                if cast_match is not None:
                    end_cast, is_bytea = cast_match
                    if is_bytea:
                        dec_b = _decode_pg_bytea_literal(work[i].value)
                        _add(dec_b)
                        nxt.append(Token("STR", dec_b, quoted=True))
                    else:
                        nxt.append(work[i])
                    i = end_cast
                    changed = True
                    continue

            # 1a. Strip benign bit/varbit casts after HEXSTR / BITSTR
            if work[i].kind in ("HEXSTR", "BITSTR") and i + 1 < n and work[i + 1] == Token("OP", "::"):
                bc = _match_bit_cast_at(work, i + 1)
                if bc is not None:
                    nxt.append(work[i])
                    i = bc
                    changed = True
                    continue

            # 1b. Unwrap benign CAST(<expr> AS <safe_type>) (decoding AS bytea once folded to STR)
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
                        if rhs_idents == ["bytea"]:
                            s_lhs = _single_str(lhs_toks)
                            if s_lhs is not None:
                                dec_b = _decode_pg_bytea_literal(s_lhs)
                                _add(dec_b)
                                nxt.append(Token("STR", dec_b, quoted=True))
                                i = j
                                changed = True
                                continue
                        else:
                            nxt.extend(lhs_toks)
                            i = j
                            changed = True
                            continue

            # 2. Collapse arbitrarily nested single-string parens `((((('foo')))))`,
            #    array subscripts `(<array_expr>)[<idx>]`, scalar `(SELECT ...)`,
            #    `(SELECT string_agg/array_agg ... FROM <const_source>)`, and `(VALUES ...)`
            if work[i] == Token("OP", "("):
                # 2a. Collapse k >= 1 nested parens around a single STR in ONE pass
                if (
                    not nxt
                    or nxt[-1].kind != "IDENT"
                    or normalize_ident(nxt[-1].value) in _SQL_PAREN_KEYWORDS
                ):
                    k_open = 0
                    while i + k_open < n and work[i + k_open] == Token("OP", "("):
                        k_open += 1
                    if (
                        k_open >= 1
                        and i + k_open < n
                        and work[i + k_open].kind in ("STR", "HEXSTR", "BITSTR")
                        and i + 2 * k_open < n
                        and all(
                            work[i + k_open + 1 + m] == Token("OP", ")")
                            for m in range(k_open)
                        )
                    ):
                        nxt.append(work[i + k_open])
                        i += 2 * k_open + 1
                        changed = True
                        continue

                close_p = _find_matching_paren(work, i)
                # 2b. Parenthesized array subscript or slice `(<array_expr>)[<idx|lo:hi>]`
                if (
                    close_p is not None
                    and close_p + 1 < n
                    and work[close_p + 1] == Token("OP", "[")
                ):
                    cl_idx = _find_matching_bracket(work, close_p + 1)
                    if cl_idx is not None:
                        elems = _eval_pg_array_elements(work[i + 1 : close_p])
                        if elems is not None:
                            sub_r = _eval_array_subscript_or_slice(elems, work[close_p + 2 : cl_idx])
                            if sub_r is not None:
                                if sub_r[0] == "str" and isinstance(sub_r[1], str):
                                    _add(sub_r[1])
                                    nxt.append(Token("STR", sub_r[1], quoted=True))
                                elif sub_r[0] == "null":
                                    nxt.append(Token("IDENT", "null", quoted=False))
                                elif sub_r[0] == "arr" and isinstance(sub_r[1], list):
                                    nxt.extend(_array_elems_to_tokens(sub_r[1]))
                                i = cl_idx + 1
                                changed = True
                                continue

                if close_p is not None and close_p > i + 2:
                    sub_inner = work[i + 1 : close_p]
                    # Do NOT collapse `(SELECT <STR>)` or `(VALUES (<STR>))` when it sits
                    # in a `FROM`/`JOIN` table-source position (e.g. `FROM (VALUES ('po')) AS t(a)`)
                    in_from_source = False
                    if nxt:
                        d_back = 0
                        for b_idx in range(len(nxt) - 1, -1, -1):
                            bt = nxt[b_idx]
                            if bt == Token("OP", ")"):
                                d_back += 1
                            elif bt == Token("OP", "("):
                                if d_back == 0:
                                    break
                                d_back -= 1
                            elif d_back == 0 and bt.kind == "IDENT" and not bt.quoted:
                                if b_idx > 0 and _is_kw(nxt[b_idx - 1], "as"):
                                    continue
                                bkw = normalize_ident(bt.value)
                                if bkw in ("from", "join", "lateral"):
                                    in_from_source = True
                                    break
                                if bkw in ("select", "where", "having", "on", "set", "values", "when", "then", "else"):
                                    break
                    # `(SELECT <STR> [LIMIT <int>])`
                    if (
                        not in_from_source
                        and sub_inner[0].kind == "IDENT"
                        and not sub_inner[0].quoted
                        and normalize_ident(sub_inner[0].value) == "select"
                        and len(sub_inner) >= 2
                        and sub_inner[1].kind == "STR"
                    ):
                        rest = sub_inner[2:]
                        if not rest:
                            nxt.append(sub_inner[1])
                            i = close_p + 1
                            changed = True
                            continue
                        if (
                            len(rest) >= 2
                            and rest[0].kind == "IDENT"
                            and not rest[0].quoted
                            and normalize_ident(rest[0].value) == "limit"
                        ):
                            lim = _eval_int_expr(rest[1:])
                            if lim is not None:
                                nxt.append(
                                    sub_inner[1] if lim >= 1 else Token("IDENT", "null", quoted=False)
                                )
                                i = close_p + 1
                                changed = True
                                continue
                    # `([WITH ...] SELECT ... string_agg/array_agg ... FROM <const_source>)`
                    if (
                        not in_from_source
                        and sub_inner[0].kind == "IDENT"
                        and not sub_inner[0].quoted
                        and normalize_ident(sub_inner[0].value) in ("select", "with")
                    ):
                        folded_proj, emitted_agg = _fold_select_with_const_from(sub_inner)
                        for ev in emitted_agg:
                            _add(ev)
                        if folded_proj is not None:
                            if len(folded_proj) == 1 and folded_proj[0].kind == "STR":
                                nxt.append(folded_proj[0])
                            elif (
                                len(folded_proj) >= 3
                                and folded_proj[0].kind == "IDENT"
                                and normalize_ident(folded_proj[0].value) == "array"
                                and folded_proj[1] == Token("OP", "[")
                                and folded_proj[-1] == Token("OP", "]")
                            ):
                                nxt.extend(folded_proj)
                            else:
                                nxt.append(Token("OP", "("))
                                nxt.append(Token("IDENT", "select", quoted=False))
                                nxt.extend(folded_proj)
                                nxt.append(Token("OP", ")"))
                            i = close_p + 1
                            changed = True
                            continue
                    # `(VALUES (<STR>) [LIMIT <int>])`
                    if (
                        not in_from_source
                        and sub_inner[0].kind == "IDENT"
                        and not sub_inner[0].quoted
                        and normalize_ident(sub_inner[0].value) == "values"
                        and len(sub_inner) >= 4
                        and sub_inner[1] == Token("OP", "(")
                        and sub_inner[2].kind == "STR"
                        and sub_inner[3] == Token("OP", ")")
                    ):
                        rest = sub_inner[4:]
                        if not rest:
                            nxt.append(sub_inner[2])
                            i = close_p + 1
                            changed = True
                            continue
                        if (
                            len(rest) >= 2
                            and rest[0].kind == "IDENT"
                            and not rest[0].quoted
                            and normalize_ident(rest[0].value) == "limit"
                        ):
                            lim = _eval_int_expr(rest[1:])
                            if lim is not None:
                                nxt.append(
                                    sub_inner[2] if lim >= 1 else Token("IDENT", "null", quoted=False)
                                )
                                i = close_p + 1
                                changed = True
                                continue

            # 2b. Fold constant `CASE [expr] WHEN ... THEN ... [ELSE ...] END`
            if work[i].kind == "IDENT" and not work[i].quoted and normalize_ident(work[i].value) == "case":
                cdepth = 1
                j = i + 1
                while j < n and cdepth > 0:
                    if work[j].kind == "IDENT" and not work[j].quoted:
                        w = normalize_ident(work[j].value)
                        if w == "case":
                            cdepth += 1
                        elif w == "end":
                            cdepth -= 1
                    j += 1
                if cdepth == 0:
                    case_res = _eval_sql_case(work[i + 1 : j - 1])
                    if case_res is _SQL_NULL:
                        nxt.append(Token("IDENT", "null", quoted=False))
                        i = j
                        changed = True
                        continue
                    if isinstance(case_res, str):
                        _add(case_res)
                        nxt.append(Token("STR", case_res, quoted=True))
                        i = j
                        changed = True
                        continue

            # 3. Fold STR || STR chains (respecting left-associative JSON ops `->`/`->>`/`#>`/`#>>`)
            if (
                work[i].kind == "STR"
                and i + 2 < n
                and work[i + 1] == Token("OP", "||")
                and work[i + 2].kind == "STR"
                and not (nxt and nxt[-1].kind == "OP" and nxt[-1].value in ("->", "->>", "#>", "#>>", "-", "#-"))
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

            # 3b. Fold HEXSTR/BITSTR || HEXSTR/BITSTR chains (`X'706f' || X'696e74'`, `B'...' || B'...'`)
            if (
                work[i].kind in ("HEXSTR", "BITSTR")
                and i + 2 < n
                and work[i + 1] == Token("OP", "||")
                and work[i + 2].kind in ("HEXSTR", "BITSTR")
            ):
                all_hex = work[i].kind == "HEXSTR" and work[i + 2].kind == "HEXSTR"
                parts_hb = [work[i], work[i + 2]]
                j = i + 3
                while j + 1 < n and work[j] == Token("OP", "||") and work[j + 1].kind in ("HEXSTR", "BITSTR"):
                    if work[j + 1].kind != "HEXSTR":
                        all_hex = False
                    parts_hb.append(work[j + 1])
                    j += 2
                if all_hex:
                    comb_hx = "".join(re.sub(r"\s+", "", p.value) for p in parts_hb)
                    dec_hx = _decode_pg_bytea_hex_or_escape(comb_hx, "hex")
                    if dec_hx:
                        _add(dec_hx)
                    nxt.append(Token("HEXSTR", comb_hx, quoted=True))
                    i = j
                    changed = True
                    continue
                comb_bits_l: list[str] = []
                ok_b = True
                for p in parts_hb:
                    if p.kind == "HEXSTR":
                        hx = re.sub(r"\s+", "", p.value)
                        if not all(c in _HEX_CHARS for c in hx):
                            ok_b = False
                            break
                        comb_bits_l.append("".join(f"{int(c, 16):04b}" for c in hx))
                    else:
                        comb_bits_l.append(re.sub(r"\s+", "", p.value))
                if ok_b:
                    comb_bits = "".join(comb_bits_l)
                    if len(comb_bits) >= 16 and len(comb_bits) % 8 == 0 and set(comb_bits) <= {"0", "1"}:
                        dec_bits = bytes(int(comb_bits[k : k + 8], 2) for k in range(0, len(comb_bits), 8)).decode("utf-8", errors="ignore")
                        if dec_bits:
                            _add(dec_bits)
                    nxt.append(Token("BITSTR", comb_bits, quoted=True))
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

        # 5. Fold top-level `[WITH ...] SELECT ... FROM <const_source> [WHERE ...] [ORDER BY ...] [LIMIT ...]`
        #    (both aggregates with optional `FILTER (WHERE ...)` AND non-aggregate row projections
        #    like `SELECT a || b FROM (VALUES ('po', 'int')) AS t(a, b)`)
        if not changed and work:
            top_ctes, q_start = _extract_const_ctes(work)
            q_slice = work[q_start:]
            d0 = 0
            top_from = -1
            for m, tk in enumerate(q_slice):
                if tk == Token("OP", "("):
                    d0 += 1
                elif tk == Token("OP", ")"):
                    d0 = max(0, d0 - 1)
                elif d0 == 0 and _is_kw(tk, "from") and not (m > 0 and _is_kw(q_slice[m - 1], "as")):
                    top_from = m
                    break
            if top_from != -1:
                from_slice, where_toks, order_toks, limit_val = _split_select_from_clauses(q_slice[top_from + 1 :])
                src = _parse_const_table_source(from_slice, ctes=top_ctes)
                if src is not None:
                    col_names, rows = src
                    ok_rows = True
                    if where_toks is not None:
                        filtered = _filter_const_rows(col_names, rows, where_toks)
                        if filtered is None:
                            ok_rows = False
                        else:
                            rows = filtered
                    if ok_rows:
                        if order_toks is not None:
                            rows = _sort_const_rows(col_names, rows, _parse_order_by_specs(order_toks))
                        if limit_val is not None:
                            rows = rows[: max(0, limit_val)]
                        sel_head = q_slice[:top_from]
                        new_head, emitted_agg, agg_changed = _fold_agg_calls_in_slice(
                            sel_head, col_names, rows
                        )
                        if agg_changed:
                            for ev in emitted_agg:
                                _add(ev)
                            work = work[:q_start] + new_head + q_slice[top_from:]
                            changed = True
                        else:
                            proj_start = 1 if (sel_head and _is_kw(sel_head[0], "select")) else 0
                            if proj_start < len(sel_head) and (
                                _is_kw(sel_head[proj_start], "all") or _is_kw(sel_head[proj_start], "distinct")
                            ):
                                proj_start += 1
                            for ev in _eval_non_agg_projections_over_rows(sel_head[proj_start:], col_names, rows):
                                _add(ev)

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


def _parse_relation_expr(
    tokens: list[Token], idx: int
) -> tuple[str, str, int, bool] | None:
    """Parse PG18 ``relation_expr``:
    ``[ONLY] qualified_name [*]`` or ``ONLY '(' qualified_name ')' [*]``.
    Returns ``(schema, rel_name, after_idx, is_qualified)``."""
    n = len(tokens)
    j = idx
    had_only = False
    if j < n and _is_kw(tokens[j], "only"):
        had_only = True
        j += 1
    if had_only and j < n and tokens[j] == Token("OP", "("):
        close_p = _find_matching_paren(tokens, j)
        if close_p is None:
            return None
        inner_l, inner_r = j + 1, close_p
        while (
            inner_r - inner_l >= 2
            and tokens[inner_l] == Token("OP", "(")
            and _find_matching_paren(tokens, inner_l) == inner_r - 1
        ):
            inner_l += 1
            inner_r -= 1
        inner_parsed = _parse_qualified_name(tokens, inner_l)
        if inner_parsed is None or inner_parsed[2] != inner_r:
            return None
        schema, rel_name, _ = inner_parsed
        is_qual = (inner_r - inner_l) == 3
        after_rel = close_p + 1
    else:
        parsed = _parse_qualified_name(tokens, j)
        if parsed is None:
            return None
        schema, rel_name, after_rel = parsed
        is_qual = (after_rel - j) == 3
    if after_rel < n and tokens[after_rel] == Token("OP", "*"):
        after_rel += 1
    return schema, rel_name, after_rel, is_qual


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
        if tok.kind == "IDENT" and normalize_ident(tok.value).strip().lstrip("_") in JSON_BASE_TYPES:
            return True
    return False


def _contains_json_or_rowtype_token(
    tokens: list[Token],
    extra_rowtypes: frozenset[str] | set[str] = frozenset(),
) -> bool:
    """Return True if any type token names ``json``/``jsonb`` OR the implicit
    composite rowtype of any allowlisted JSON table/view or forbidden view
    composite rowtype (e.g. ``spine.events``, ``spine.v_ev_rowtype``)."""
    for tok in tokens:
        if tok.kind != "IDENT":
            continue
        base = normalize_ident(tok.value).lstrip("_")
        if base in JSON_BASE_TYPES or base in ALLOWED_JSON_ROWTYPE_NAMES or base in extra_rowtypes:
            return True
    return False


def _contains_tainted_json_func_ref(
    tokens: list[Token],
    tainted_funcs: frozenset[str] | set[str],
) -> bool:
    """Return True if ``tokens`` references any landed or migration-defined
    JSON/JSONB/rowtype-returning function."""
    for tok in tokens:
        if tok.kind != "IDENT":
            continue
        base = normalize_ident(tok.value).lstrip("_")
        if base in tainted_funcs:
            return True
    return False


def _view_has_rowtype_cast_or_values(vbody: list[Token], bound: set[str]) -> bool:
    """Return True if ``vbody`` contains a cast to an allowlisted JSON relation
    rowtype (``:: [schema.]<rel>``, ``CAST(... AS [schema.]<rel>)``, or typed
    composite literal ``<rel> '...'``) or a ``VALUES`` clause referencing ``bound``."""
    n = len(vbody)
    for k, tk in enumerate(vbody):
        # `:: [schema.]<rel>`
        if tk == Token("OP", "::") and k + 1 < n:
            j = k + 1
            if (
                j + 2 < n
                and vbody[j].kind == "IDENT"
                and vbody[j + 1] == Token("OP", ".")
                and vbody[j + 2].kind == "IDENT"
            ):
                j += 2
            if j < n and vbody[j].kind == "IDENT":
                if normalize_ident(vbody[j].value).lstrip("_") in bound:
                    return True
        # `CAST(... AS [schema.]<rel>)`
        if _is_kw(tk, "cast") and k + 1 < n and vbody[k + 1] == Token("OP", "("):
            cl = _find_matching_paren(vbody, k + 1)
            if cl is not None:
                d = 0
                for m in range(k + 2, cl):
                    if vbody[m] == Token("OP", "("):
                        d += 1
                    elif vbody[m] == Token("OP", ")"):
                        d = max(0, d - 1)
                    elif d == 0 and _is_kw(vbody[m], "as"):
                        for rt in vbody[m + 1 : cl]:
                            if rt.kind == "IDENT" and normalize_ident(rt.value).lstrip("_") in bound:
                                return True
                        break
        # Typed composite literal `[schema.]<rel> '...'`
        if (
            tk.kind == "IDENT"
            and normalize_ident(tk.value).lstrip("_") in bound
            and k + 1 < n
            and vbody[k + 1].kind == "STR"
        ):
            return True
        # Any `VALUES` expression inside a view that references any JSON rowtype
        if _is_kw(tk, "values"):
            return True
    return False


def _is_json_view_token(norm_stripped: str) -> bool:
    """Return True if an identifier in a VIEW definition invokes or names any
    PostgreSQL JSON/JSONB type, cast, constructor, or function."""
    return (
        norm_stripped in JSON_BASE_TYPES
        or norm_stripped.startswith(("json", "to_json", "row_to_json", "array_to_json"))
        or "_json" in norm_stripped
    )


def _is_allowlisted_json_table(schema: str, tbl: str, qualified: bool) -> bool:
    if qualified:
        return (schema, tbl) in ALLOWED_JSON_BASE_TABLES
    return tbl in ALLOWED_JSON_BASE_TABLE_NAMES


def _is_allowlisted_json_relation(schema: str, rel: str, qualified: bool) -> bool:
    """Return True if ``(schema, rel)`` names any allowlisted JSON base table OR view."""
    if qualified:
        return (schema, rel) in ALLOWED_JSON_BASE_TABLES or (schema, rel) in ALLOWED_JSON_VIEWS
    return rel in ALLOWED_JSON_ROWTYPE_NAMES


_SQL_FROM_CLAUSE_STOPS = frozenset({
    "where", "on", "using", "join", "inner", "left", "right", "full", "cross",
    "natural", "lateral", "group", "order", "having", "limit", "offset",
    "fetch", "union", "intersect", "except", "window", "for", "with",
    "is", "and", "or", "not", "in", "between", "like", "ilike", "similar",
    "then", "else", "end", "when", "from",
})


def _view_has_whole_row_json_projection(vbody: list[Token]) -> bool:
    """Return True if a VIEW query projects a whole-row composite value carrying
    an allowlisted JSON table/view (e.g. ``SELECT e AS ev FROM spine.events e``,
    ``SELECT ROW(e) ...``, ``SELECT t FROM (TABLE spine.events) t``, CTE), uses
    a ``FROM``/``JOIN``/``VALUES``/CTE column-alias list on a tainted source to
    rename allowlisted JSONB columns (e.g. ``FROM spine.events AS ev(x1..x8)``),
    or casts/constructs an allowlisted JSON rowtype via ``VALUES``."""
    n = len(vbody)
    bound: set[str] = set(ALLOWED_JSON_ROWTYPE_NAMES)
    tainted_cols: set[str] = set()

    if _view_has_rowtype_cast_or_values(vbody, bound):
        return True

    def _slice_references_tainted_row(toks_slice: list[Token]) -> bool:
        """Return True iff ``toks_slice`` (an SRF argument list or ``ROWS FROM (...)``
        body) passes a whole-row reference from ``bound``, a ``tainted_cols``
        identifier, or a ``.*`` / allowlisted JSON column reference."""
        m = len(toks_slice)
        for p, et in enumerate(toks_slice):
            if et.kind != "IDENT":
                continue
            nm = normalize_ident(et.value)
            if nm in tainted_cols and not (p + 1 < m and toks_slice[p + 1] == Token("OP", "(")):
                return True
            if nm not in bound:
                continue
            if p + 1 < m and toks_slice[p + 1] == Token("OP", "("):
                continue
            if p + 1 < m and toks_slice[p + 1] == Token("OP", "."):
                if p + 2 < m and toks_slice[p + 2] == Token("OP", "*"):
                    return True
                if p + 2 < m and toks_slice[p + 2].kind == "IDENT":
                    col_after = normalize_ident(toks_slice[p + 2].value)
                    if col_after in ALLOWED_JSON_COL_NAMES or col_after in tainted_cols:
                        return True
                continue
            if p > 0 and toks_slice[p - 1] == Token("OP", ".") and nm not in ALLOWED_JSON_ROWTYPE_NAMES:
                continue
            return True
        return False

    def _is_in_from_clause(pos_idx: int) -> bool:
        """Return True iff ``vbody[pos_idx]`` sits at a ``FROM``/``JOIN`` table-item
        position (and NOT inside a ``SELECT``/``WHERE``/``ORDER BY``/``GROUP BY`` list).
        Handles comma-separated SRFs after ``JOIN ... ON <cond>`` and grouped
        parenthesized ``FROM ((...))`` table expressions."""
        tk_p = vbody[pos_idx]
        if _is_kw(tk_p, "from") or _is_kw(tk_p, "join"):
            return not (pos_idx > 0 and _is_kw(vbody[pos_idx - 1], "as"))
        d_back = 0
        saw_comma = tk_p == Token("OP", ",")
        for b_i in range(pos_idx - 1, -1, -1):
            bt = vbody[b_i]
            if bt == Token("OP", ")"):
                d_back += 1
            elif bt == Token("OP", "("):
                if d_back == 0:
                    if b_i > 0 and vbody[b_i - 1].kind == "IDENT" and not (
                        not vbody[b_i - 1].quoted
                        and normalize_ident(vbody[b_i - 1].value) in (
                            "from", "join", "lateral", "where", "on", "select", "and", "or", "not",
                        )
                    ):
                        return False
                    continue
                d_back -= 1
            elif d_back == 0 and bt == Token("OP", ","):
                saw_comma = True
            elif d_back == 0 and bt.kind == "IDENT" and not bt.quoted:
                if b_i > 0 and _is_kw(vbody[b_i - 1], "as"):
                    continue
                bkw = normalize_ident(bt.value)
                if bkw in ("from", "join"):
                    return True
                if bkw == "on":
                    if saw_comma:
                        continue
                    return False
                if bkw in ("select", "where", "group", "having", "order", "limit", "window", "values"):
                    return False
        return False

    def _bind_srf_aliases(scan: int, default_name: str | None) -> None:
        """Bind `[WITH ORDINALITY] [[AS] alias [(col_aliases)]]` after a tainted
        `FROM` SRF or `ROWS FROM (...)`."""
        a_idx = scan
        if (
            a_idx + 1 < n
            and _is_kw(vbody[a_idx], "with")
            and _is_kw(vbody[a_idx + 1], "ordinality")
        ):
            a_idx += 2
        has_as = False
        if a_idx < n and _is_kw(vbody[a_idx], "as"):
            has_as = True
            a_idx += 1
        # `AS (col_def_list)` with no table alias
        if has_as and a_idx < n and vbody[a_idx] == Token("OP", "("):
            cl_ca = _find_matching_paren(vbody, a_idx)
            if cl_ca is not None:
                for ct in vbody[a_idx + 1 : cl_ca]:
                    if ct.kind == "IDENT":
                        tainted_cols.add(normalize_ident(ct.value))
            if default_name:
                bound.add(default_name)
            return
        if a_idx < n and vbody[a_idx].kind == "IDENT":
            alias = normalize_ident(vbody[a_idx].value)
            if has_as or vbody[a_idx].quoted or alias not in _SQL_FROM_CLAUSE_STOPS:
                bound.add(alias)
                a_idx += 1
                if a_idx < n and vbody[a_idx] == Token("OP", "("):
                    cl_ca = _find_matching_paren(vbody, a_idx)
                    if cl_ca is not None:
                        for ct in vbody[a_idx + 1 : cl_ca]:
                            if ct.kind == "IDENT":
                                tainted_cols.add(normalize_ident(ct.value))
                else:
                    # Single-column SRF `FROM unnest(ARRAY[e]) AS x` binds `x` as both table & column name
                    tainted_cols.add(alias)
                return
        # Unaliased SRF: PG18 binds the function's unqualified name as both table & column alias
        if default_name:
            bound.add(default_name)
            tainted_cols.add(default_name)

    # Pass 1: Collect aliases, CTE names, SRF outputs, and column-alias lists on tainted sources
    for _ in range(4):
        prev_size = len(bound) + len(tainted_cols)
        for idx, tk in enumerate(vbody):
            # CTE: `WITH [RECURSIVE] <cte> [(cols)] AS [[NOT] MATERIALIZED] (...)`
            if _is_kw(tk, "as") and idx >= 1:
                lp_c = idx + 1
                if lp_c < n and _is_kw(vbody[lp_c], "not"):
                    lp_c += 1
                if lp_c < n and _is_kw(vbody[lp_c], "materialized"):
                    lp_c += 1
                if lp_c < n and vbody[lp_c] == Token("OP", "("):
                    close_c = _find_matching_paren(vbody, lp_c)
                    if close_c is not None:
                        cte_idents = {
                            normalize_ident(t.value)
                            for t in vbody[lp_c + 1 : close_c]
                            if t.kind == "IDENT"
                        }
                        if cte_idents & (bound | tainted_cols):
                            # Look left for optional CTE column-alias list `(col1, col2, ...)` and CTE name
                            cname_idx = idx - 1
                            if vbody[cname_idx] == Token("OP", ")"):
                                d = 1
                                col_end = cname_idx
                                cname_idx -= 1
                                while cname_idx >= 0 and d > 0:
                                    if vbody[cname_idx] == Token("OP", ")"):
                                        d += 1
                                    elif vbody[cname_idx] == Token("OP", "("):
                                        d -= 1
                                    cname_idx -= 1
                                col_start = cname_idx + 2
                                for ct in vbody[col_start:col_end]:
                                    if ct.kind == "IDENT":
                                        tainted_cols.add(normalize_ident(ct.value))
                            if cname_idx >= 0 and vbody[cname_idx].kind == "IDENT":
                                bound.add(normalize_ident(vbody[cname_idx].value))

            if not (
                _is_kw(tk, "from")
                or _is_kw(tk, "join")
                or tk == Token("OP", ",")
                or tk == Token("OP", "(")
            ):
                continue
            j = idx + 1
            if j < n and _is_kw(vbody[j], "lateral"):
                j += 1
            # `ROWS FROM ( fn1(...), fn2(...) ) [WITH ORDINALITY] [[AS] alias [(col_aliases)]]`
            if (
                j + 2 < n
                and _is_kw(vbody[j], "rows")
                and _is_kw(vbody[j + 1], "from")
                and vbody[j + 2] == Token("OP", "(")
            ):
                cl_rf = _find_matching_paren(vbody, j + 2)
                if cl_rf is not None:
                    rf_slice = vbody[j + 3 : cl_rf]
                    if _slice_references_tainted_row(rf_slice):
                        _bind_srf_aliases(cl_rf + 1, None)
                        # Also taint unaliased function names inside ROWS FROM(...)
                        for rk, rtk in enumerate(rf_slice):
                            if rtk.kind == "IDENT" and rk + 1 < len(rf_slice) and rf_slice[rk + 1] == Token("OP", "("):
                                tainted_cols.add(normalize_ident(rtk.value))
                continue
            if j < n and vbody[j] == Token("OP", "("):
                close_p = _find_matching_paren(vbody, j)
                if close_p is not None:
                    sub_idents = {
                        normalize_ident(t.value)
                        for t in vbody[j + 1 : close_p]
                        if t.kind == "IDENT"
                    }
                    if sub_idents & (bound | tainted_cols):
                        a_idx = close_p + 1
                        has_as = False
                        if a_idx < n and _is_kw(vbody[a_idx], "as"):
                            has_as = True
                            a_idx += 1
                        if a_idx < n and vbody[a_idx].kind == "IDENT":
                            alias = normalize_ident(vbody[a_idx].value)
                            if has_as or vbody[a_idx].quoted or alias not in _SQL_FROM_CLAUSE_STOPS:
                                bound.add(alias)
                                a_idx += 1
                                if a_idx < n and vbody[a_idx] == Token("OP", "("):
                                    cl_ca = _find_matching_paren(vbody, a_idx)
                                    if cl_ca is not None:
                                        for ct in vbody[a_idx + 1 : cl_ca]:
                                            if ct.kind == "IDENT":
                                                tainted_cols.add(normalize_ident(ct.value))
            else:
                # Check for FROM set-returning function call: `[schema.]fn(...) [WITH ORDINALITY] [[AS] alias [(cols)]]`
                fn_parsed = _parse_qualified_name(vbody, j)
                if (
                    fn_parsed is not None
                    and fn_parsed[2] < n
                    and vbody[fn_parsed[2]] == Token("OP", "(")
                    and _is_in_from_clause(idx)
                ):
                    _, fn_name, lp_fn = fn_parsed
                    cl_fn = _find_matching_paren(vbody, lp_fn)
                    if cl_fn is not None and _slice_references_tainted_row(vbody[lp_fn + 1 : cl_fn]):
                        _bind_srf_aliases(cl_fn + 1, fn_name)
                    continue
                rel_parsed = _parse_relation_expr(vbody, j)
                if rel_parsed is not None:
                    _, rel_name, after_rel, _ = rel_parsed
                    if rel_name in bound:
                        a_idx = after_rel
                        # Skip optional PG18 `TABLESAMPLE <method>(...) [REPEATABLE (...)]`
                        if a_idx + 2 < n and _is_kw(vbody[a_idx], "tablesample"):
                            ts_p = _parse_qualified_name(vbody, a_idx + 1)
                            if ts_p is not None and ts_p[2] < n and vbody[ts_p[2]] == Token("OP", "("):
                                cl_ts = _find_matching_paren(vbody, ts_p[2])
                                if cl_ts is not None:
                                    a_idx = cl_ts + 1
                                    if (
                                        a_idx + 1 < n
                                        and _is_kw(vbody[a_idx], "repeatable")
                                        and vbody[a_idx + 1] == Token("OP", "(")
                                    ):
                                        cl_rep = _find_matching_paren(vbody, a_idx + 1)
                                        if cl_rep is not None:
                                            a_idx = cl_rep + 1
                        has_as = False
                        if a_idx < n and _is_kw(vbody[a_idx], "as"):
                            has_as = True
                            a_idx += 1
                        if a_idx < n and vbody[a_idx].kind == "IDENT":
                            alias = normalize_ident(vbody[a_idx].value)
                            if has_as or vbody[a_idx].quoted or alias not in _SQL_FROM_CLAUSE_STOPS:
                                bound.add(alias)
                                a_idx += 1
                                if a_idx < n and vbody[a_idx] == Token("OP", "("):
                                    # Column-alias list on an allowlisted JSON relation / tainted source
                                    # renames allowlisted JSONB columns to arbitrary names (Path 1).
                                    return True
        if len(bound) + len(tainted_cols) == prev_size:
            break

    # Pass 2: Inspect EVERY SELECT projection list for bare whole-row or tainted column-alias references
    for idx, tk in enumerate(vbody):
        if not _is_kw(tk, "select"):
            continue
        start = idx + 1
        if start < n and _is_kw(vbody[start], "all"):
            start += 1
        elif start < n and _is_kw(vbody[start], "distinct"):
            start += 1
            if start < n and _is_kw(vbody[start], "on") and start + 1 < n and vbody[start + 1] == Token("OP", "("):
                close_d = _find_matching_paren(vbody, start + 1)
                if close_d is not None:
                    start = close_d + 1
        # Scan until matching FROM / UNION / INTERSECT / EXCEPT / ')' at depth 0
        # (never stopping on a column alias like `SELECT 1 AS from, e AS bag ...`)
        depth = 0
        end = n
        for m in range(start, n):
            t = vbody[m]
            if t == Token("OP", "("):
                depth += 1
            elif t == Token("OP", ")"):
                if depth == 0:
                    end = m
                    break
                depth -= 1
            elif (
                depth == 0
                and t.kind == "IDENT"
                and not t.quoted
                and normalize_ident(t.value) in (
                    "from", "where", "group", "having", "union", "intersect", "except", "order", "limit",
                )
                and not (m > start and _is_kw(vbody[m - 1], "as"))
            ):
                end = m
                break
        for item in _split_top_level_commas(vbody[start:end]):
            if not item:
                continue
            # Strip trailing `[AS] <output_alias>`
            expr = item
            if len(expr) >= 3 and _is_kw(expr[-2], "as") and expr[-1].kind == "IDENT":
                expr = expr[:-2]
            elif (
                len(expr) >= 2
                and expr[-1].kind == "IDENT"
                and (expr[-2].kind in ("IDENT", "STR", "NUM") or expr[-2] == Token("OP", ")"))
            ):
                expr = expr[:-1]
            p = 0
            while p < len(expr):
                et = expr[p]
                # Skip nested `(SELECT ...)` / `(WITH ...)` subqueries here: Pass 2
                # audits each inner `SELECT` projection list on its own iteration.
                if (
                    et == Token("OP", "(")
                    and p + 1 < len(expr)
                    and (_is_kw(expr[p + 1], "select") or _is_kw(expr[p + 1], "with"))
                ):
                    sub_close = _find_matching_paren(expr, p)
                    if sub_close is not None:
                        p = sub_close + 1
                        continue
                if et.kind != "IDENT":
                    p += 1
                    continue
                nm = normalize_ident(et.value)
                # Tainted column alias (bare `r` / `x8` OR qualified `t.r` / `c.r`)
                if nm in tainted_cols and not (p + 1 < len(expr) and expr[p + 1] == Token("OP", "(")):
                    return True
                if nm not in bound:
                    p += 1
                    continue
                # Qualified column access `alias.col` is NOT whole-row
                if p + 1 < len(expr) and expr[p + 1] == Token("OP", "."):
                    p += 1
                    continue
                # Function call `name(...)` is NOT whole-row
                if p + 1 < len(expr) and expr[p + 1] == Token("OP", "("):
                    p += 1
                    continue
                # Column name after `.` (e.g. `other.r`) is NOT whole-row unless it's `schema.<json_rel>`
                if p > 0 and expr[p - 1] == Token("OP", ".") and nm not in ALLOWED_JSON_ROWTYPE_NAMES:
                    p += 1
                    continue
                return True
    return False


_ROUTINE_SEARCH_PATH_TERMINATORS = frozenset({
    "as", "begin", "return", "returns", "language", "set", "security",
    "immutable", "stable", "volatile", "strict", "parallel", "cost",
    "rows", "support", "leakproof", "not", "external", "window", "called",
})


def _is_routine_ddl_stmt(stmt: list[Token]) -> bool:
    """Return True iff ``stmt`` is a ``CREATE/ALTER FUNCTION|PROCEDURE|ROUTINE`` header."""
    if not stmt or not (_is_kw(stmt[0], "create") or _is_kw(stmt[0], "alter")):
        return False
    for k in range(1, min(len(stmt), 6)):
        if _is_kw(stmt[k], "function") or _is_kw(stmt[k], "procedure") or _is_kw(stmt[k], "routine"):
            return True
    return False


def _is_update_set_clause(stmt: list[Token], set_idx: int) -> bool:
    """Return True iff ``stmt[set_idx]`` is the ``SET`` keyword of an
    ``UPDATE [ONLY] [schema.]tbl [*] [[AS] alias] SET <col> = ...`` or
    ``ON CONFLICT ... DO UPDATE SET <col> = ...`` clause (never a standalone
    ``SET [LOCAL|SESSION] <guc>`` or routine ``SET`` on a function named ``update``)."""
    # (a) Must be `SET <col> = ...`
    if set_idx + 2 >= len(stmt) or stmt[set_idx + 2] != Token("OP", "="):
        return False
    # Locate nearest preceding unquoted `UPDATE` within the target-table header window
    u_idx = -1
    for k in range(set_idx - 1, max(-1, set_idx - 9), -1):
        if _is_kw(stmt[k], "update"):
            u_idx = k
            break
    if u_idx == -1:
        return False
    # (b) `UPDATE` must sit at a genuine DML starter (never `.`, `returns`, `function`, `procedure`)
    if u_idx > 0:
        prev = stmt[u_idx - 1]
        if prev in (Token("OP", "("), Token("OP", ")")):
            pass
        elif (
            prev.kind == "IDENT"
            and not prev.quoted
            and normalize_ident(prev.value) in ("do", "begin", "then", "else", "loop", "atomic")
        ):
            pass
        else:
            return False
    # (c) Tokens between `UPDATE` and `SET` must be empty (`DO UPDATE SET`) OR strictly
    #     `[ONLY] [schema .] tbl [*] [[AS] alias]` (only IDENT, `.`, `*`, and no routine/SQL clause keywords)
    for bt in stmt[u_idx + 1 : set_idx]:
        if bt.kind == "IDENT":
            if not bt.quoted and normalize_ident(bt.value) in (
                "returns", "return", "language", "set", "function", "procedure",
                "from", "where", "select", "create", "alter", "drop",
            ):
                return False
        elif bt not in (Token("OP", "."), Token("OP", "*")):
            return False
    return True


def _strict_allowlist_token(tok: Token) -> str:
    """Resolve an identifier or string literal for strict allowlist matching
    (``SET search_path``, ``LANGUAGE``) WITHOUT using ``normalize_ident()``.

    - Unquoted ``IDENT``: if pure ASCII, fold with ASCII ``.lower()`` (PG18
      ``scan.l`` ASCII-only folding); if non-ASCII, return verbatim so homoglyphs
      and ZWSP/format chars NEVER fold to an allowlisted ASCII name.
    - Quoted ``IDENT`` (``"..."``) and ``STR`` (``'...'``): return verbatim
      case-sensitively so ``"PG_CATALOG"``, ``'PG_CATALOG'``, ``"SPINE"``,
      ``"s\\u200bpine"``, and ``"\\u0440ublic"`` NEVER fold to allowlisted names.
    """
    raw = tok.value
    if tok.kind == "IDENT" and not tok.quoted and raw.isascii():
        return raw.lower()
    return raw


def _audit_search_path_schemas(schemas: list[str], context: str) -> list[str]:
    """Validate an explicit list of ``SET search_path`` schema names strictly
    (exact ASCII case-sensitive match against ``ALLOWED_SEARCH_PATH_SCHEMAS``,
    no ``normalize_ident()``, no whitespace stripping, no ``$user``)."""
    violations: list[str] = []
    seen_schemas: list[str] = []
    for raw in schemas:
        # Reject empty string, non-ASCII (homoglyphs/ZWSP/format chars), whitespace, or `$user`
        if not raw or any(ch.isspace() for ch in raw):
            violations.append(
                f"[Invariant C] {context}: search_path contains empty or whitespace schema {raw!r}"
            )
            continue
        if not raw.isascii():
            violations.append(
                f"[Invariant C] {context}: search_path contains non-ASCII schema {raw!r}"
            )
            continue
        if raw == "$user":
            violations.append(
                f"[Invariant C] {context}: search_path references forbidden '$user'"
            )
            continue
        seen_schemas.append(raw)
        if raw == "information_schema":
            violations.append(
                f"[Invariant C] {context}: search_path targets forbidden 'information_schema'"
            )
        elif raw not in ALLOWED_SEARCH_PATH_SCHEMAS:
            violations.append(
                f"[Invariant C] {context}: search_path references unapproved schema {raw!r}"
            )
    if "pg_temp" in seen_schemas:
        if "pg_catalog" not in seen_schemas or seen_schemas.index("pg_temp") < seen_schemas.index("pg_catalog"):
            violations.append(
                f"[Invariant C] {context}: search_path puts 'pg_temp' before 'pg_catalog'"
            )
    return violations


def _find_validated_search_path_pg_temp_indices(stmt: list[Token]) -> set[int]:
    """Return token indices of exact ``pg_temp`` that appear strictly inside the
    RHS of a ``SET [LOCAL|SESSION] search_path (=|TO) ...`` clause."""
    allowed: set[int] = set()
    n = len(stmt)
    is_routine_ddl = _is_routine_ddl_stmt(stmt)
    for idx, tok in enumerate(stmt):
        if not _is_kw(tok, "set") or idx + 1 >= n:
            continue
        j = idx + 1
        if stmt[j].kind == "IDENT" and normalize_ident(stmt[j].value) in ("local", "session"):
            j += 1
        if j >= n or _ident_norm(stmt[j]) != "search_path":
            continue
        k = j + 1
        if k < n and _is_kw(stmt[k], "from"):
            continue
        if k < n and (stmt[k] == Token("OP", "=") or _is_kw(stmt[k], "to")):
            k += 1
        expect_schema = True
        saw_any = False
        while k < n:
            tk = stmt[k]
            if tk == Token("OP", ","):
                expect_schema = True
                k += 1
                continue
            if tk.kind in ("IDENT", "STR"):
                val = _strict_allowlist_token(tk)
                if tk.kind == "IDENT" and not tk.quoted:
                    if val == "default" and expect_schema and not saw_any:
                        break
                    if val in _ROUTINE_SEARCH_PATH_TERMINATORS and not expect_schema and is_routine_ddl:
                        break
                if val == "pg_temp":
                    allowed.add(k)
                saw_any = True
                expect_schema = False
                k += 1
                continue
            if tk.kind == "NUM":
                saw_any = True
                expect_schema = False
                k += 1
                continue
            if tk.kind == "OP" and tk.value in ("+", "-") and k + 1 < n and stmt[k + 1].kind == "NUM":
                saw_any = True
                expect_schema = False
                k += 2
                continue
            if expect_schema:
                saw_any = True
                expect_schema = False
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


_STRICT_TABLE_CONSTRAINT_STARTS = frozenset({
    "constraint", "primary", "unique", "check", "foreign",
})

_DDL_SUBSTATEMENT_STARTERS = frozenset({
    "create", "alter", "drop", "truncate", "comment", "security", "grant", "revoke",
    "cluster", "vacuum", "reindex", "lock",
})

_POLYMORPHIC_GENERIC_TYPES = frozenset({
    "anyelement",
    "anyarray",
    "anynonarray",
    "anycompatible",
    "anycompatiblearray",
    "anycompatiblenonarray",
    "any",
    "record",
})


def _contains_polymorphic_or_generic_type(tokens: list[Token]) -> bool:
    for tk in tokens:
        if tk.kind == "IDENT":
            if normalize_ident(tk.value).lstrip("_") in _POLYMORPHIC_GENERIC_TYPES:
                return True
    return False


def _is_table_constraint_item(tokens: list[Token]) -> bool:
    """Return True iff ``tokens`` starts with an UNQUOTED table-constraint
    keyword (distinguishing ``EXCLUDE USING``/``EXCLUDE (...)`` from a column
    named ``exclude`` and never treating quoted ``"check"`` as a constraint)."""
    if not tokens or tokens[0].kind != "IDENT" or tokens[0].quoted:
        return False
    w = normalize_ident(tokens[0].value)
    if w in _STRICT_TABLE_CONSTRAINT_STARTS:
        return True
    if w == "exclude" and len(tokens) >= 2:
        return _is_kw(tokens[1], "using") or tokens[1] == Token("OP", "(")
    return False


_CREATE_SCHEMA_CREATE_MODS = frozenset({
    "or", "replace", "global", "local", "temp", "temporary",
    "unlogged", "unique", "recursive", "constraint", "materialized",
})
_CREATE_SCHEMA_OBJECT_KINDS = frozenset({
    "table", "view", "index", "sequence", "trigger",
})
_GRANT_PRIV_KEYWORDS = frozenset({
    "select", "insert", "update", "delete", "truncate", "references",
    "trigger", "usage", "create", "connect", "temporary", "temp",
    "execute", "maintain", "set", "alter",
})


def _is_schema_element_start(tokens: list[Token], idx: int) -> bool:
    """Return True iff ``tokens[idx]`` starts a genuine PG18 ``schema_stmt``
    element inside ``CREATE SCHEMA`` (``CREATE [mods] TABLE|VIEW|INDEX|SEQUENCE|TRIGGER``
    or ``GRANT <privileges> ON ...``) — NEVER a column alias such as ``AS grant``,
    bare ``1 grant``, or ``AS create``."""
    n = len(tokens)
    tk = tokens[idx]
    if tk.kind != "IDENT" or tk.quoted:
        return False
    # Never treat `... AS create` or `... AS grant` as a nested schema element
    if idx > 0 and _is_kw(tokens[idx - 1], "as"):
        return False
    kw = normalize_ident(tk.value)
    if kw == "create":
        j = idx + 1
        while (
            j < n
            and tokens[j].kind == "IDENT"
            and not tokens[j].quoted
            and normalize_ident(tokens[j].value) in _CREATE_SCHEMA_CREATE_MODS
        ):
            j += 1
        return (
            j < n
            and tokens[j].kind == "IDENT"
            and not tokens[j].quoted
            and normalize_ident(tokens[j].value) in _CREATE_SCHEMA_OBJECT_KINDS
        )
    if kw == "grant":
        j = idx + 1
        if j >= n or tokens[j].kind != "IDENT" or tokens[j].quoted:
            return False
        first_p = normalize_ident(tokens[j].value)
        if first_p == "all":
            j += 1
            if j < n and _is_kw(tokens[j], "privileges"):
                j += 1
            return j < n and _is_kw(tokens[j], "on")
        # Comma-separated privilege list: `<priv> [(cols)] (, <priv> [(cols)])* ON`
        saw_priv = False
        while j < n:
            if tokens[j].kind != "IDENT" or tokens[j].quoted:
                return False
            pk = normalize_ident(tokens[j].value)
            if pk not in _GRANT_PRIV_KEYWORDS:
                return False
            if pk == "alter":
                if j + 1 >= n or not _is_kw(tokens[j + 1], "system"):
                    return False
                j += 2
            else:
                j += 1
            saw_priv = True
            if j < n and tokens[j] == Token("OP", "("):
                cl = _find_matching_paren(tokens, j)
                if cl is None:
                    return False
                j = cl + 1
            if j < n and tokens[j] == Token("OP", ","):
                j += 1
                continue
            break
        return saw_priv and j < n and _is_kw(tokens[j], "on")
    return False


def _slice_until_next_ddl(
    tokens: list[Token], start: int, *, in_create_schema: bool = False
) -> list[Token]:
    """Slice ``tokens[start:]`` up to the next top-level nested ``schema_stmt``
    element ONLY when auditing inside ``CREATE SCHEMA ...``. Outside
    ``CREATE SCHEMA``, returns ``tokens[start:]`` untouched so NO PG18 column
    alias (``AS grant``, bare ``grant``, ``AS create``) can ever truncate DDL."""
    if not in_create_schema:
        return tokens[start:]
    depth = 0
    for idx in range(start, len(tokens)):
        tk = tokens[idx]
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _is_schema_element_start(tokens, idx):
            return tokens[start:idx]
    return tokens[start:]


_COL_CONSTRAINT_STARTERS = frozenset({
    "not", "null", "default", "check", "constraint",
    "primary", "unique", "references", "collate",
})


def _split_column_type_and_constraints(
    toks: list[Token],
) -> tuple[list[Token], list[Token]]:
    """Split a column definition tail (after the column name) into
    ``(type_tokens, constraint_tokens)``.

    Never breaks before at least one type token is collected, never treats a
    schema-qualified identifier (adjacent to ``.``) as a constraint keyword, and
    only treats unreserved ``GENERATED`` as a constraint when followed by
    ``ALWAYS AS`` or ``BY DEFAULT AS``."""
    n = len(toks)
    cdepth = 0
    for idx, ct in enumerate(toks):
        if ct == Token("OP", "("):
            cdepth += 1
        elif ct == Token("OP", ")"):
            cdepth = max(0, cdepth - 1)
        elif cdepth == 0 and idx > 0 and ct.kind == "IDENT" and not ct.quoted:
            if toks[idx - 1] == Token("OP", "."):
                continue
            if idx + 1 < n and toks[idx + 1] == Token("OP", "."):
                continue
            kw = normalize_ident(ct.value)
            if kw in _COL_CONSTRAINT_STARTERS:
                return toks[:idx], toks[idx:]
            if kw == "generated":
                is_gen_always = (
                    idx + 2 < n
                    and _is_kw(toks[idx + 1], "always")
                    and _is_kw(toks[idx + 2], "as")
                )
                is_gen_by_default = (
                    idx + 3 < n
                    and _is_kw(toks[idx + 1], "by")
                    and _is_kw(toks[idx + 2], "default")
                    and _is_kw(toks[idx + 3], "as")
                )
                if is_gen_always or is_gen_by_default:
                    return toks[:idx], toks[idx:]
    return list(toks), []


def _audit_select_into_invariant(
    stmt: list[Token],
    *,
    context: str,
    scope_kind: str,
    pin_c: frozenset[str],
    reported_c: set[str],
    violations: list[str],
) -> None:
    """Forbid ``SELECT ... INTO <table>`` in top-level SQL and ``LANGUAGE sql``
    bodies, defeating ``SELECT 1 AS insert INTO t`` / ``SELECT (1) insert INTO t``."""
    if scope_kind not in ("top", "sql_body"):
        return
    for k, tok in enumerate(stmt):
        if not _is_kw(tok, "into"):
            continue
        # Only allow `INTO` immediately after a genuine DML starter `INSERT` or `MERGE`
        is_genuine_dml = False
        if k >= 1 and stmt[k - 1].kind == "IDENT" and not stmt[k - 1].quoted:
            prev_kw = normalize_ident(stmt[k - 1].value)
            if prev_kw in ("insert", "merge"):
                if k == 1:
                    is_genuine_dml = True
                elif (
                    k >= 4
                    and _is_kw(stmt[0], "create")
                    and _is_kw(stmt[k - 3], "begin")
                    and _is_kw(stmt[k - 2], "atomic")
                ):
                    is_genuine_dml = True
                elif stmt[k - 2] == Token("OP", "(") and k >= 3 and _is_kw(stmt[k - 3], "as"):
                    is_genuine_dml = True
                elif stmt[k - 2] == Token("OP", ")") and _is_kw(stmt[0], "with"):
                    # Ensure no top-level SELECT preceded this INSERT/MERGE
                    depth = 0
                    saw_top_select = False
                    for m in range(1, k - 1):
                        if stmt[m] == Token("OP", "("):
                            depth += 1
                        elif stmt[m] == Token("OP", ")"):
                            depth = max(0, depth - 1)
                        elif depth == 0 and _is_kw(stmt[m], "select"):
                            saw_top_select = True
                            break
                    if not saw_top_select:
                        is_genuine_dml = True
        if not is_genuine_dml:
            if "select_into" not in pin_c and "select_into" not in reported_c:
                reported_c.add("select_into")
                violations.append(
                    f"[Invariant C] {context}: forbidden SELECT ... INTO table creation"
                )
            break


_ROUTINE_RETURNS_TERMINATORS = frozenset({
    "language", "as", "begin", "return", "immutable", "stable", "volatile",
    "security", "set", "strict", "called", "parallel", "cost", "rows",
    "window", "leakproof", "not", "external", "support", "transform",
})


def _extract_param_type_tokens(param_toks: list[Token]) -> list[Token]:
    """Given the tokens of a single routine parameter after ``OUT``/``INOUT``,
    return its type tokens (stripping optional parameter name and trailing
    ``DEFAULT`` / ``=`` expression)."""
    # Strip trailing DEFAULT / = expression at paren depth 0
    end = len(param_toks)
    depth = 0
    for idx, tk in enumerate(param_toks):
        if tk == Token("OP", "("):
            depth += 1
        elif tk == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and (tk == Token("OP", "=") or _is_kw(tk, "default")):
            end = idx
            break
    core = param_toks[:end]
    if len(core) <= 1:
        return core
    # If core[1] is `.`, `[`, `(`, or SQL `ARRAY`, then core[0] is part of the type itself
    # (e.g. `OUT spine.events`, `OUT jsonb[]`, `OUT jsonb ARRAY`, `OUT varchar(10)`).
    if core[1] in (Token("OP", "."), Token("OP", "["), Token("OP", "(")) or _is_kw(core[1], "array"):
        return core
    # If core[0] is a multi-word built-in SQL type prefix or json/jsonb itself, keep all of core
    if core[0].kind == "IDENT":
        c0_norm = normalize_ident(core[0].value)
        if c0_norm.lstrip("_") in JSON_BASE_TYPES:
            return core
        if not core[0].quoted and c0_norm in (
            "double", "character", "bit", "time", "timestamp", "setof",
        ):
            return core
    # Otherwise core[0] is the parameter name and core[1:] is the type
    if core[0].kind == "IDENT" and core[1].kind == "IDENT":
        return core[1:]
    return core


def _audit_statement_ddl_invariants(
    stmt: list[Token],
    *,
    context: str,
    allow_legacy_json_ddl: bool,
    pin_c: frozenset[str],
    reported_c: set[str],
    violations: list[str],
    defined_views: set[str],
    defined_json_funcs: set[str],
    in_create_schema: bool = False,
) -> None:
    """Check DDL Invariant C rules on ``stmt`` (invoked on EVERY DDL sub-slice
    starting at ``CREATE``/``ALTER``/``DROP``/``TRUNCATE``/``COMMENT``/``SECURITY``):
    meta-DDL, ``pg_catalog`` DDL targets, ``TEMP``/``TEMPORARY``, CTAS/LIKE/OF/
    PARTITION OF, ``ALTER ROLE/DB/SYSTEM``, and the JSON/JSONB ratchet."""
    if not stmt:
        return
    n = len(stmt)
    head = _ident_norm(stmt[0])
    extra_rowtypes: frozenset[str] | set[str] = (
        frozenset() if allow_legacy_json_ddl else (LANDED_NON_JSON_VIEW_NAMES | defined_views)
    )
    tainted_json_funcs: frozenset[str] | set[str] = (
        LANDED_JSON_RETURNING_FUNCS | defined_json_funcs
    )

    def _emit_c(tag: str, msg: str) -> None:
        if tag not in pin_c and tag not in reported_c:
            reported_c.add(tag)
            violations.append(f"[Invariant C] {context}: {msg}")

    # 1. `CREATE/ALTER/DROP` meta-DDL targets: CAST, EXTENSION, LANGUAGE, RULE
    if head in ("create", "alter", "drop"):
        i = 1
        if head == "create" and i + 1 < n and _is_kw(stmt[i], "or") and _is_kw(stmt[i + 1], "replace"):
            i += 2
        # Consume ALL optional TRUSTED / PROCEDURAL modifiers (handles `CREATE TRUSTED PROCEDURAL LANGUAGE`)
        while i < n and stmt[i].kind == "IDENT" and normalize_ident(stmt[i].value) in ("trusted", "procedural"):
            i += 1
        if i < n and stmt[i].kind == "IDENT":
            w = normalize_ident(stmt[i].value)
            if w == "cast":
                _emit_c("cast_ddl", f"forbidden {head.upper()} CAST")
            elif w == "language":
                _emit_c("language_ddl", f"forbidden {head.upper()} LANGUAGE")
            elif w == "rule":
                _emit_c("rule_ddl", f"forbidden {head.upper()} RULE")
            elif w == "extension":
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
                    _emit_c("extension_ddl", f"forbidden {head.upper()} EXTENSION {ext_name or ''}".rstrip())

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

    # 3. `pg_catalog` DDL targets (CREATE/ALTER/DROP/TRUNCATE/COMMENT ON/SECURITY/GRANT/REVOKE/CLUSTER/VACUUM/REINDEX/LOCK)
    if head in ("create", "alter", "drop", "truncate", "comment", "security", "grant", "revoke", "cluster", "vacuum", "reindex", "lock"):
        # For GRANT/REVOKE, do NOT slice at `CREATE`/`GRANT` privilege keywords
        # (e.g. `GRANT CREATE ON SCHEMA pg_catalog`, `REVOKE GRANT OPTION FOR ...`)!
        ddl_slice = stmt[1:] if head in ("grant", "revoke") else _slice_until_next_ddl(stmt, 1, in_create_schema=in_create_schema)
        m_len = len(ddl_slice)
        # 3a. SCHEMA DDL targeting `pg_catalog` (scan entire statement at depth 0 — no 6-token cap!)
        is_schema_ddl = (
            (m_len >= 1 and _is_kw(ddl_slice[0], "schema"))
            or (head in ("comment", "security") and any(_is_kw(t, "schema") for t in ddl_slice[:5]))
        )
        if is_schema_ddl:
            s_depth = 0
            for k in range(m_len):
                tk = ddl_slice[k]
                if tk == Token("OP", "("):
                    s_depth += 1
                    continue
                if tk == Token("OP", ")"):
                    s_depth = max(0, s_depth - 1)
                    continue
                if s_depth != 0:
                    continue
                if not tk.quoted and _ident_norm(tk) in ("is", "authorization"):
                    break
                if _ident_norm(tk) == "pg_catalog":
                    _emit_c("pg_catalog_ddl", "forbidden SCHEMA DDL targeting pg_catalog")
                    break

        # 3a-bis. `GRANT` / `REVOKE` / `ALTER DEFAULT PRIVILEGES` targeting `pg_catalog`
        #         (`ON SCHEMA pg_catalog`, `IN SCHEMA pg_catalog`, or `ON ... pg_catalog.<obj>`)
        is_priv_ddl = head in ("grant", "revoke") or (
            head == "alter"
            and m_len >= 2
            and _is_kw(ddl_slice[0], "default")
            and _is_kw(ddl_slice[1], "privileges")
        )
        if is_priv_ddl:
            g_depth = 0
            saw_on = False
            for k in range(m_len):
                tk = ddl_slice[k]
                if tk == Token("OP", "("):
                    g_depth += 1
                    continue
                if tk == Token("OP", ")"):
                    g_depth = max(0, g_depth - 1)
                    continue
                if g_depth != 0:
                    continue
                if _is_kw(tk, "on"):
                    saw_on = True
                # `(ON | IN) SCHEMA <s1>, <s2>, ...`
                if (
                    _is_kw(tk, "schema")
                    and k >= 1
                    and (_is_kw(ddl_slice[k - 1], "on") or _is_kw(ddl_slice[k - 1], "in"))
                ):
                    sd = 0
                    for sk in range(k + 1, m_len):
                        stk = ddl_slice[sk]
                        if stk == Token("OP", "("):
                            sd += 1
                            continue
                        if stk == Token("OP", ")"):
                            sd = max(0, sd - 1)
                            continue
                        if sd != 0:
                            continue
                        if not stk.quoted and _ident_norm(stk) in ("to", "from", "grant", "revoke", "with"):
                            break
                        if _ident_norm(stk) == "pg_catalog":
                            _emit_c("pg_catalog_ddl", "forbidden privilege DDL targeting SCHEMA pg_catalog")
                            break
                # `ON [TABLE|FUNCTION|...] ..., pg_catalog.<obj>` before TO/FROM
                if saw_on and not tk.quoted and _ident_norm(tk) in ("to", "from"):
                    break
                if saw_on and not tk.quoted and _ident_norm(tk) == "only":
                    only_priv = _parse_relation_expr(ddl_slice, k)
                    if only_priv is not None and only_priv[3] and only_priv[0] == "pg_catalog":
                        _emit_c("pg_catalog_ddl", "forbidden privilege DDL targeting pg_catalog object")
                        break
                if (
                    saw_on
                    and k + 1 < m_len
                    and _ident_norm(tk) == "pg_catalog"
                    and ddl_slice[k + 1] == Token("OP", ".")
                ):
                    _emit_c("pg_catalog_ddl", "forbidden privilege DDL targeting pg_catalog object")
                    break

        # 3b. Qualified `pg_catalog.<obj>` DDL target at paren depth 0
        #     - Track balanced paren depth (never break on `(` in multi-target DROP/TRUNCATE/etc.)
        #     - Unwrap `ONLY (pg_catalog.<rel>)` via `_parse_relation_expr`
        #     - Require `not tk.quoted` for clause stops; never stop on `as`/`set` in DROP/TRUNCATE
        if not is_priv_ddl:
            stop_kws = (
                frozenset({"where", "using"})
                if head in ("drop", "truncate", "lock", "vacuum", "reindex", "cluster")
                else frozenset({"as", "set", "where", "using", "values", "returns", "language", "is"})
            )
            p_depth = 0
            for k in range(m_len - 1):
                tk = ddl_slice[k]
                if tk == Token("OP", "("):
                    p_depth += 1
                    continue
                if tk == Token("OP", ")"):
                    p_depth = max(0, p_depth - 1)
                    continue
                if p_depth != 0:
                    continue
                kw = _ident_norm(tk)
                if not tk.quoted and kw in stop_kws:
                    break
                if not tk.quoted and kw == "only":
                    only_rel = _parse_relation_expr(ddl_slice, k)
                    if only_rel is not None and only_rel[3] and only_rel[0] == "pg_catalog":
                        _emit_c("pg_catalog_ddl", "forbidden DDL targeting pg_catalog")
                        break
                if kw == "pg_catalog" and ddl_slice[k + 1] == Token("OP", "."):
                    _emit_c("pg_catalog_ddl", "forbidden DDL targeting pg_catalog")
                    break

        # 3c. `... ON [ONLY] pg_catalog.<obj>` at paren depth 0
        o_depth = 0
        for k in range(m_len - 2):
            tk = ddl_slice[k]
            if tk == Token("OP", "("):
                o_depth += 1
                continue
            if tk == Token("OP", ")"):
                o_depth = max(0, o_depth - 1)
                continue
            if o_depth != 0:
                continue
            if _is_kw(tk, "on"):
                on_rel = _parse_relation_expr(ddl_slice, k + 1)
                if on_rel is not None and on_rel[3] and on_rel[0] == "pg_catalog":
                    _emit_c("pg_catalog_ddl", "forbidden DDL ON pg_catalog")
                    break

    # 4. `CREATE/ALTER FUNCTION|PROCEDURE|ROUTINE` JSON/JSONB/rowtype return & OUT/INOUT ratchet
    if head in ("create", "alter"):
        ri = 1
        if head == "create" and ri + 1 < n and _is_kw(stmt[ri], "or") and _is_kw(stmt[ri + 1], "replace"):
            ri += 2
        if ri < n and (
            _is_kw(stmt[ri], "function")
            or _is_kw(stmt[ri], "procedure")
            or _is_kw(stmt[ri], "routine")
        ):
            r_kind = normalize_ident(stmt[ri].value)
            rj = ri + 1
            if head == "alter" and rj + 1 < n and _is_kw(stmt[rj], "if") and _is_kw(stmt[rj + 1], "exists"):
                rj += 2
            r_parsed = _parse_qualified_name(stmt, rj)
            if r_parsed is not None:
                r_schema, r_name, after_rname = r_parsed
                r_tail = _slice_until_next_ddl(stmt, after_rname, in_create_schema=in_create_schema)
                r_idx = 0
                param_toks: list[Token] = []
                if r_idx < len(r_tail) and r_tail[r_idx] == Token("OP", "("):
                    cl_p = _find_matching_paren(r_tail, r_idx)
                    if cl_p is not None:
                        param_toks = r_tail[r_idx + 1 : cl_p]
                        r_idx = cl_p + 1
                # Check OUT / INOUT parameters for json/jsonb/rowtype/view-rowtype OR polymorphic/generic types
                has_out_json = False
                has_poly_generic = False
                for p_item in _split_top_level_commas(param_toks):
                    if not p_item:
                        continue
                    mode_idx = -1
                    for mi in range(min(2, len(p_item))):
                        if _is_kw(p_item[mi], "out") or _is_kw(p_item[mi], "inout"):
                            mode_idx = mi
                            break
                    if mode_idx != -1:
                        ptype_toks = _extract_param_type_tokens(p_item[mode_idx + 1 :])
                        if _contains_json_or_rowtype_token(ptype_toks, extra_rowtypes):
                            has_out_json = True
                        if _contains_polymorphic_or_generic_type(ptype_toks):
                            has_poly_generic = True
                # Check RETURNS / RETURNS SETOF / RETURNS TABLE(...) on CREATE FUNCTION
                has_ret_json = False
                if head == "create" and r_idx < len(r_tail) and _is_kw(r_tail[r_idx], "returns"):
                    ret_toks: list[Token] = []
                    r_depth = 0
                    for rk in range(r_idx + 1, len(r_tail)):
                        rtk = r_tail[rk]
                        if rtk == Token("OP", "("):
                            r_depth += 1
                        elif rtk == Token("OP", ")"):
                            r_depth = max(0, r_depth - 1)
                        elif r_depth == 0 and rtk.kind == "IDENT" and not rtk.quoted:
                            if normalize_ident(rtk.value) in _ROUTINE_RETURNS_TERMINATORS:
                                break
                        ret_toks.append(rtk)
                    if (
                        len(ret_toks) >= 3
                        and _is_kw(ret_toks[0], "table")
                        and ret_toks[1] == Token("OP", "(")
                    ):
                        cl_t = _find_matching_paren(ret_toks, 1)
                        if cl_t is not None:
                            for col_item in _split_top_level_commas(ret_toks[2:cl_t]):
                                if len(col_item) >= 2:
                                    if _contains_json_or_rowtype_token(col_item[1:], extra_rowtypes):
                                        has_ret_json = True
                                    if _contains_polymorphic_or_generic_type(col_item[1:]):
                                        has_poly_generic = True
                    else:
                        if _contains_json_or_rowtype_token(ret_toks, extra_rowtypes):
                            has_ret_json = True
                        if _contains_polymorphic_or_generic_type(ret_toks):
                            has_poly_generic = True

                if has_out_json or has_ret_json:
                    defined_json_funcs.add(r_name)
                    if not allow_legacy_json_ddl:
                        _emit_c(
                            f"json_routine:{r_schema}.{r_name}",
                            f"forbidden json/jsonb/rowtype return or OUT/INOUT signature on {head.upper()} {r_kind.upper()} {r_schema}.{r_name}",
                        )
                elif has_poly_generic:
                    # Polymorphic/generic UDFs (anyelement/anycompatible/record/...) can pass
                    # composite rows or JSON via prefix OR PG18 postfix `e.fn` notation!
                    defined_json_funcs.add(r_name)
                # Forbid RENAME / SET SCHEMA on landed or migration-defined JSON-returning routines
                if head == "alter" and not allow_legacy_json_ddl and r_name in tainted_json_funcs:
                    after_sig = r_tail[r_idx:]
                    for ak in range(len(after_sig)):
                        if _is_kw(after_sig[ak], "rename"):
                            _emit_c(
                                f"json_routine_rename:{r_schema}.{r_name}",
                                f"forbidden RENAME on JSON-returning routine {r_schema}.{r_name}",
                            )
                            break
                        if _is_kw(after_sig[ak], "set") and ak + 1 < len(after_sig) and _is_kw(after_sig[ak + 1], "schema"):
                            _emit_c(
                                f"json_routine_set_schema:{r_schema}.{r_name}",
                                f"forbidden SET SCHEMA on JSON-returning routine {r_schema}.{r_name}",
                            )
                            break

    # 5. `CREATE [OR REPLACE|TEMP|UNLOGGED|RECURSIVE|MATERIALIZED] TABLE / VIEW / TYPE / DOMAIN`
    if head == "create":
        i = 1
        while i < n and _ident_norm(stmt[i]) in (
            "or", "replace", "global", "local", "temp", "temporary",
            "unlogged", "recursive", "materialized",
        ):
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
                tail = _slice_until_next_ddl(stmt, after_name, in_create_schema=in_create_schema)
                # `CREATE TABLE t OF type_name`
                if tail and _is_kw(tail[0], "of"):
                    _emit_c("create_table_of", f"forbidden typed table CREATE TABLE {schema}.{tbl} OF ...")
                # `CREATE TABLE t PARTITION OF <parent>`
                if len(tail) >= 3 and _is_kw(tail[0], "partition") and _is_kw(tail[1], "of"):
                    p_qual = (
                        len(tail) >= 5
                        and tail[2].kind == "IDENT"
                        and tail[3] == Token("OP", ".")
                        and tail[4].kind == "IDENT"
                    )
                    parent = _parse_qualified_name(tail, 2)
                    if parent is not None and _is_allowlisted_json_table(parent[0], parent[1], p_qual):
                        _emit_c(
                            f"json_partition:{schema}.{tbl}",
                            f"forbidden PARTITION OF allowlisted JSON table {parent[0]}.{parent[1]}",
                        )
                # `CREATE TABLE t ... AS <query>` (top-level AS at paren depth 0)
                depth = 0
                for tk in tail:
                    if tk == Token("OP", "("):
                        depth += 1
                    elif tk == Token("OP", ")"):
                        depth = max(0, depth - 1)
                    elif depth == 0 and _is_kw(tk, "as"):
                        _emit_c("create_table_as", f"forbidden CREATE TABLE {schema}.{tbl} AS ...")
                        break
                # Inspect column definitions inside outer `(...)`
                if tail and tail[0] == Token("OP", "("):
                    close_idx = _find_matching_paren(tail, 0)
                    if close_idx is not None:
                        for item in _split_top_level_commas(tail[1:close_idx]):
                            if not item or item[0].kind != "IDENT":
                                continue
                            first_w = normalize_ident(item[0].value)
                            if first_w == "like" and not item[0].quoted:
                                _emit_c("create_table_like", f"forbidden CREATE TABLE {schema}.{tbl} (LIKE ...)")
                                continue
                            if _is_table_constraint_item(item):
                                continue
                            col_name = first_w
                            type_toks, rest_toks = _split_column_type_and_constraints(item[1:])
                            if _contains_json_or_rowtype_token(type_toks, extra_rowtypes):
                                is_allowed_legacy = (
                                    allow_legacy_json_ddl
                                    and _contains_json_type_token(type_toks)
                                    and (schema, tbl, col_name) in ALLOWED_JSON_BASE_COLUMNS
                                )
                                if not is_allowed_legacy:
                                    _emit_c(
                                        f"json_col:{schema}.{tbl}.{col_name}",
                                        f"unallowlisted json/jsonb/rowtype column {schema}.{tbl}.{col_name}",
                                    )
                            if not allow_legacy_json_ddl and rest_toks:
                                if _contains_tainted_json_func_ref(rest_toks, tainted_json_funcs):
                                    _emit_c(
                                        f"json_col_expr:{schema}.{tbl}.{col_name}",
                                        f"forbidden JSON-returning function in column DEFAULT/GENERATED expression {schema}.{tbl}.{col_name}",
                                    )

        # 6. `CREATE [OR REPLACE] [RECURSIVE|MATERIALIZED] VIEW <schema>.<view> ...` JSON ratchet
        elif i < n and _is_kw(stmt[i], "view"):
            v_qual = (
                i + 3 < n
                and stmt[i + 1].kind == "IDENT"
                and stmt[i + 2] == Token("OP", ".")
                and stmt[i + 3].kind == "IDENT"
            )
            parsed = _parse_qualified_name(stmt, i + 1)
            if parsed is not None:
                schema, view, after_name = parsed
                defined_views.add(view)
                vbody = _slice_until_next_ddl(stmt, after_name, in_create_schema=in_create_schema)
                if not allow_legacy_json_ddl:
                    if (schema, view) in ALLOWED_JSON_VIEWS or (not v_qual and view in ALLOWED_JSON_VIEW_NAMES):
                        _emit_c(
                            f"json_view_replace:{schema}.{view}",
                            f"forbidden CREATE/REPLACE of allowlisted JSON view {schema}.{view} in unpinned migration",
                        )
                    else:
                        # Ban ANY json*/jsonb*/_json* function/cast/type token OR landed/migration
                        # JSON-returning function call in view body
                        for tk in vbody:
                            if tk.kind != "IDENT":
                                continue
                            norm_v = normalize_ident(tk.value).lstrip("_")
                            if _is_json_view_token(norm_v) or norm_v in tainted_json_funcs:
                                _emit_c(
                                    f"json_view:{schema}.{view}",
                                    f"unallowlisted json/jsonb expression or JSON-returning function in view {schema}.{view}",
                                )
                                break
                        # Ban projecting an allowlisted JSON column, `*`, `TABLE`, `ROW(...)`,
                        # column-alias list, `VALUES (...::<rel>)`, or whole-row composite from
                        # ANY allowlisted JSON table OR view!
                        body_idents = {
                            normalize_ident(tk.value) for tk in vbody if tk.kind == "IDENT"
                        }
                        if body_idents & ALLOWED_JSON_ROWTYPE_NAMES:
                            has_json_col_ref = bool(body_idents & ALLOWED_JSON_COL_NAMES)
                            has_star = any(
                                vbody[k] == Token("OP", "*")
                                and not (
                                    k >= 2
                                    and _ident_norm(vbody[k - 2]) == "count"
                                    and vbody[k - 1] == Token("OP", "(")
                                )
                                for k in range(len(vbody))
                            )
                            has_table_stmt = any(
                                _is_kw(tk, "table") for tk in vbody
                            )
                            has_row_ctor = any(
                                _is_kw(vbody[k], "row")
                                and k + 1 < len(vbody)
                                and vbody[k + 1] == Token("OP", "(")
                                for k in range(len(vbody))
                            )
                            has_whole_row = _view_has_whole_row_json_projection(vbody)
                            if (
                                has_json_col_ref
                                or has_star
                                or has_table_stmt
                                or has_row_ctor
                                or has_whole_row
                            ):
                                _emit_c(
                                    f"json_view_proj:{schema}.{view}",
                                    f"view {schema}.{view} projects JSON/JSONB column or composite row from allowlisted relation",
                                )

        # 7. `CREATE TYPE` / `CREATE DOMAIN` wrapping json/jsonb or JSON/view composite rowtype
        elif i < n and _ident_norm(stmt[i]) in ("type", "domain"):
            obj_kind = _ident_norm(stmt[i])
            td_parsed = _parse_qualified_name(stmt, i + 1)
            td_tail = _slice_until_next_ddl(stmt, td_parsed[2] if td_parsed is not None else i + 1, in_create_schema=in_create_schema)
            td_bad = False
            if (
                obj_kind == "type"
                and len(td_tail) >= 3
                and _is_kw(td_tail[0], "as")
                and td_tail[1] == Token("OP", "(")
            ):
                cl_td = _find_matching_paren(td_tail, 1)
                if cl_td is not None:
                    for fld in _split_top_level_commas(td_tail[2:cl_td]):
                        if len(fld) >= 2 and _contains_json_or_rowtype_token(fld[1:], extra_rowtypes):
                            td_bad = True
                            break
            else:
                td_bad = _contains_json_or_rowtype_token(td_tail, extra_rowtypes) or (
                    obj_kind == "domain"
                    and not allow_legacy_json_ddl
                    and _contains_tainted_json_func_ref(td_tail, tainted_json_funcs)
                )
            if td_bad:
                _emit_c(
                    f"json_{obj_kind}",
                    f"forbidden json/jsonb/rowtype inside CREATE {obj_kind.upper()}",
                )

    # 8. `ALTER TYPE` / `ALTER DOMAIN` wrapping json/jsonb or JSON/view composite rowtype
    if head == "alter" and n >= 3 and _ident_norm(stmt[1]) in ("type", "domain"):
        obj_kind = _ident_norm(stmt[1])
        at_parsed = _parse_qualified_name(stmt, 2)
        at_tail = _slice_until_next_ddl(stmt, at_parsed[2] if at_parsed is not None else 2, in_create_schema=in_create_schema)
        if _contains_json_or_rowtype_token(at_tail, extra_rowtypes) or (
            obj_kind == "domain"
            and not allow_legacy_json_ddl
            and _contains_tainted_json_func_ref(at_tail, tainted_json_funcs)
        ):
            _emit_c(
                f"json_alter_{obj_kind}",
                f"forbidden json/jsonb/rowtype inside ALTER {obj_kind.upper()}",
            )

    # 9. `ALTER TABLE | [MATERIALIZED] VIEW <schema>.<rel> [*] ...`: ADD/ALTER/RENAME/SET SCHEMA/ATTACH PARTITION
    if head == "alter" and n >= 3 and (
        _is_kw(stmt[1], "table")
        or _is_kw(stmt[1], "view")
        or (n >= 4 and _is_kw(stmt[1], "materialized") and _is_kw(stmt[2], "view"))
    ):
        is_alter_view = _is_kw(stmt[1], "view") or (_is_kw(stmt[1], "materialized") and _is_kw(stmt[2], "view"))
        j = 3 if _is_kw(stmt[1], "materialized") else 2
        if j + 1 < n and _is_kw(stmt[j], "if") and _is_kw(stmt[j + 1], "exists"):
            j += 2
        if is_alter_view:
            t_qual = (
                j + 2 < n
                and stmt[j].kind == "IDENT"
                and stmt[j + 1] == Token("OP", ".")
                and stmt[j + 2].kind == "IDENT"
            )
            q_parsed = _parse_qualified_name(stmt, j)
            rel_parsed = (q_parsed[0], q_parsed[1], q_parsed[2], t_qual) if q_parsed is not None else None
        else:
            rel_parsed = _parse_relation_expr(stmt, j)
        if rel_parsed is not None:
            schema, tbl, after_name, t_qual = rel_parsed
            actions_toks = _slice_until_next_ddl(stmt, after_name, in_create_schema=in_create_schema)
            touches_json_rel = _is_allowlisted_json_relation(schema, tbl, t_qual)
            touches_view_rel = (
                is_alter_view
                or tbl in defined_views
                or tbl in LANDED_NON_JSON_VIEW_NAMES
                or touches_json_rel
            )
            for action in _split_top_level_commas(actions_toks):
                if not action or action[0].kind != "IDENT":
                    continue
                act = normalize_ident(action[0].value)
                # Track renamed views so `ALTER VIEW v1 RENAME TO v2; CREATE TABLE t (bag v2)` is caught!
                if act == "rename" and touches_view_rel and len(action) >= 3 and _is_kw(action[1], "to") and action[2].kind == "IDENT":
                    defined_views.add(normalize_ident(action[2].value))
                # Forbid RENAME / SET SCHEMA / ATTACH PARTITION on allowlisted JSON tables & views
                if touches_json_rel and not allow_legacy_json_ddl:
                    if act == "rename":
                        _emit_c(
                            f"json_rename:{schema}.{tbl}",
                            f"forbidden RENAME on allowlisted JSON relation {schema}.{tbl}",
                        )
                    elif act == "set" and len(action) >= 2 and _is_kw(action[1], "schema"):
                        _emit_c(
                            f"json_set_schema:{schema}.{tbl}",
                            f"forbidden SET SCHEMA on allowlisted JSON relation {schema}.{tbl}",
                        )
                    elif act == "attach" and len(action) >= 2 and _is_kw(action[1], "partition"):
                        _emit_c(
                            f"json_attach_partition:{schema}.{tbl}",
                            f"forbidden ATTACH PARTITION on allowlisted JSON relation {schema}.{tbl}",
                        )

                if act == "add" and len(action) >= 3:
                    k = 1
                    if k < len(action) and _is_kw(action[k], "column"):
                        k += 1
                    elif _is_table_constraint_item(action[k:]):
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
                        type_toks, rest_toks = _split_column_type_and_constraints(action[k + 1 :])
                        if _contains_json_or_rowtype_token(type_toks, extra_rowtypes):
                            is_allowed_legacy = (
                                allow_legacy_json_ddl
                                and _contains_json_type_token(type_toks)
                                and (schema, tbl, col_name) in ALLOWED_JSON_BASE_COLUMNS
                            )
                            if not is_allowed_legacy:
                                _emit_c(
                                    f"json_col:{schema}.{tbl}.{col_name}",
                                    f"unallowlisted ALTER TABLE ADD json/jsonb/rowtype column {schema}.{tbl}.{col_name}",
                                )
                        if not allow_legacy_json_ddl and rest_toks:
                            if _contains_tainted_json_func_ref(rest_toks, tainted_json_funcs):
                                _emit_c(
                                    f"json_col_expr:{schema}.{tbl}.{col_name}",
                                    f"forbidden JSON-returning function in ALTER TABLE ADD DEFAULT/GENERATED expression {schema}.{tbl}.{col_name}",
                                )
                elif act == "alter" and len(action) >= 4:
                    k = 1
                    if k < len(action) and _is_kw(action[k], "column"):
                        k += 1
                    if k < len(action) and action[k].kind == "IDENT":
                        col_name = normalize_ident(action[k].value)
                        for m in range(k + 1, len(action) - 1):
                            if _is_kw(action[m], "type"):
                                type_toks = []
                                tail_t = action[m + 1 :]
                                for idx_t, ct in enumerate(tail_t):
                                    if (
                                        idx_t > 0
                                        and tail_t[idx_t - 1] != Token("OP", ".")
                                        and not (idx_t + 1 < len(tail_t) and tail_t[idx_t + 1] == Token("OP", "."))
                                        and (_is_kw(ct, "using") or _is_kw(ct, "collate"))
                                    ):
                                        break
                                    type_toks.append(ct)
                                if _contains_json_or_rowtype_token(type_toks, extra_rowtypes):
                                    is_allowed_legacy = (
                                        allow_legacy_json_ddl
                                        and _contains_json_type_token(type_toks)
                                        and (schema, tbl, col_name) in ALLOWED_JSON_BASE_COLUMNS
                                    )
                                    if not is_allowed_legacy:
                                        _emit_c(
                                            f"json_col:{schema}.{tbl}.{col_name}",
                                            f"unallowlisted ALTER TABLE TYPE json/jsonb/rowtype column {schema}.{tbl}.{col_name}",
                                        )
                                break
                            if (
                                not allow_legacy_json_ddl
                                and _is_kw(action[m], "set")
                                and m + 1 < len(action)
                                and (_is_kw(action[m + 1], "default") or _is_kw(action[m + 1], "expression"))
                            ):
                                expr_tail = action[m + 2 :]
                                if (
                                    _contains_tainted_json_func_ref(expr_tail, tainted_json_funcs)
                                    or (
                                        _is_kw(action[m + 1], "expression")
                                        and _contains_json_or_rowtype_token(expr_tail, extra_rowtypes)
                                    )
                                ):
                                    set_kind = normalize_ident(action[m + 1].value).upper()
                                    _emit_c(
                                        f"json_col_expr:{schema}.{tbl}.{col_name}",
                                        f"forbidden JSON-returning function/type in ALTER TABLE SET {set_kind} {schema}.{tbl}.{col_name}",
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
    allow_legacy_json_ddl: bool,
    pin_a: frozenset[str],
    pin_b: frozenset[str],
    pin_c: frozenset[str],
    reported_a: set[str],
    reported_b: set[str],
    reported_c: set[str],
    violations: list[str],
    defined_views: set[str],
    defined_json_funcs: set[str],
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

        # ── Invariant A: Unconditional Spatial/Network/Location/Stat Token & Operator Ban
        n_stmt_a = len(stmt)
        for a_idx, tok in enumerate(stmt):
            if tok.kind == "OP" and tok.value in INVARIANT_A_FORBIDDEN_OPS:
                op_tag = f"op:{tok.value}"
                if op_tag not in pin_a and op_tag not in reported_a:
                    reported_a.add(op_tag)
                    violations.append(
                        f"[Invariant A] {context}: forbidden spatial/network operator {tok.value!r}"
                    )
                continue
            if tok.kind != "IDENT":
                continue
            cand_raws = [tok.value]
            if "\u04cf" in tok.value or "\u04c0" in tok.value:
                cand_raws.append(tok.value.translate(_PALOCHKA_ALT))
            hit: str | None = None
            for raw_val in cand_raws:
                norm = normalize_ident(raw_val)
                stripped = norm.strip().lstrip("_")
                if stripped in INVARIANT_A_FORBIDDEN_EXACT:
                    hit = stripped
                    break
                if stripped == "family" and a_idx + 1 < n_stmt_a and stmt[a_idx + 1] == Token("OP", "("):
                    hit = "family()"
                    break
                if any(stripped.startswith(pfx) for pfx in INVARIANT_A_FORBIDDEN_PREFIXES):
                    hit = stripped
                    break
            if hit is None:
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
        _audit_select_into_invariant(
            stmt,
            context=context,
            scope_kind=scope_kind,
            pin_c=pin_c,
            reported_c=reported_c,
            violations=violations,
        )
        # Run DDL invariants on EVERY sub-statement slice starting at CREATE/ALTER/
        # DROP/TRUNCATE/COMMENT/SECURITY (covers PL/pgSQL BEGIN/IF/<<lbl>>,
        # BEGIN ATOMIC, and multi-DDL CREATE SCHEMA s CREATE TABLE ... CREATE VIEW ...)
        ddl_depth = 0
        seen_create_schema = False
        for ddl_idx, ddl_tok in enumerate(stmt):
            if ddl_tok == Token("OP", "("):
                ddl_depth += 1
            elif ddl_tok == Token("OP", ")"):
                ddl_depth = max(0, ddl_depth - 1)
            elif (
                ddl_depth == 0
                and _is_kw(ddl_tok, "create")
                and ddl_idx + 1 < len(stmt)
                and _is_kw(stmt[ddl_idx + 1], "schema")
            ):
                seen_create_schema = True
            if (
                ddl_tok.kind == "IDENT"
                and not ddl_tok.quoted
                and normalize_ident(ddl_tok.value) in _DDL_SUBSTATEMENT_STARTERS
            ):
                _audit_statement_ddl_invariants(
                    stmt[ddl_idx:],
                    context=context,
                    allow_legacy_json_ddl=allow_legacy_json_ddl,
                    pin_c=pin_c,
                    reported_c=reported_c,
                    violations=violations,
                    defined_views=defined_views,
                    defined_json_funcs=defined_json_funcs,
                    in_create_schema=seen_create_schema,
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

            # C.6 `LANGUAGE <x>` outside `('sql', 'plpgsql')` (strict ASCII allowlist — never normalize_ident!)
            if norm == "language" and idx + 1 < n_tok:
                nxt_tok = stmt[idx + 1]
                if nxt_tok.kind in ("IDENT", "STR"):
                    lang = _strict_allowlist_token(nxt_tok)
                    if lang not in ALLOWED_USER_LANGUAGES:
                        tag = f"language_{lang}"
                        if tag not in pin_c and tag not in reported_c:
                            reported_c.add(tag)
                            violations.append(
                                f"[Invariant C] {context}: forbidden procedural language {lang!r}"
                            )

            # C.6b `SET SCHEMA (pg_catalog | information_schema | pg_toast* | pg_temp*)`
            if norm == "set" and idx + 2 < n_tok and _is_kw(stmt[idx + 1], "schema") and stmt[idx + 2].kind == "IDENT":
                tgt_schema = normalize_ident(stmt[idx + 2].value).strip()
                if (
                    tgt_schema in ("pg_catalog", "information_schema", "pg_temp")
                    or tgt_schema.startswith(("pg_toast", "pg_temp_"))
                ):
                    tag = f"set_schema_{tgt_schema}"
                    if tag not in pin_c and tag not in reported_c:
                        reported_c.add(tag)
                        violations.append(
                            f"[Invariant C] {context}: forbidden SET SCHEMA {tgt_schema!r}"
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
                has_scope_mod = False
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
                    has_scope_mod = True
                    j += 1
                if j < n_tok and stmt[j].kind == "IDENT":
                    target_guc = normalize_ident(stmt[j].value)
                    if target_guc == "role":
                        if has_scope_mod or not _is_update_set_clause(stmt, idx):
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
                        expect_schema = True
                        is_routine_ddl = _is_routine_ddl_stmt(stmt)
                        while k < n_tok:
                            tk = stmt[k]
                            if tk == Token("OP", ","):
                                if explicit_empty and not rhs_schemas:
                                    rhs_schemas.append("")
                                expect_schema = True
                                k += 1
                                continue
                            if tk.kind in ("IDENT", "STR"):
                                val = _strict_allowlist_token(tk)
                                if tk.kind == "IDENT" and not tk.quoted:
                                    if val == "default" and expect_schema and not rhs_schemas and not explicit_empty:
                                        saw_default = True
                                        if "set_search_path_default" not in pin_c and "set_search_path_default" not in reported_c:
                                            reported_c.add("set_search_path_default")
                                            violations.append(
                                                f"[Invariant C] {context}: forbidden SET search_path TO DEFAULT"
                                            )
                                        break
                                    if val in _ROUTINE_SEARCH_PATH_TERMINATORS and not expect_schema and is_routine_ddl:
                                        break
                                if tk.kind == "STR" and tk.value == "" and expect_schema and not rhs_schemas and not explicit_empty:
                                    explicit_empty = True
                                    expect_schema = False
                                    k += 1
                                    continue
                                rhs_schemas.append(val)
                                expect_schema = False
                                k += 1
                                continue
                            # Signed/unsigned numeric literal (`1`, `+1`, `-1`) or unexpected token
                            # in search_path list: record as unapproved and keep scanning after commas!
                            if tk.kind == "NUM":
                                rhs_schemas.append(tk.value)
                                expect_schema = False
                                k += 1
                                continue
                            if tk.kind == "OP" and tk.value in ("+", "-") and k + 1 < n_tok and stmt[k + 1].kind == "NUM":
                                rhs_schemas.append(tk.value + stmt[k + 1].value)
                                expect_schema = False
                                k += 2
                                continue
                            if expect_schema:
                                rhs_schemas.append(tk.value)
                                expect_schema = False
                                k += 1
                                continue
                            break
                        if expect_schema and (rhs_schemas or explicit_empty):
                            rhs_schemas.append("")
                        if not rhs_schemas and not explicit_empty and not saw_default:
                            if "empty_search_path" not in pin_c and "empty_search_path" not in reported_c:
                                reported_c.add("empty_search_path")
                                violations.append(
                                    f"[Invariant C] {context}: unparseable or empty SET search_path"
                                )
                        for v in _audit_search_path_schemas(rhs_schemas, context):
                            if v not in violations:
                                violations.append(v)

        # ── Recursively lex & audit EVERY `$tag$` body and routine/`DO` code string
        for body_idx, child_scope in sorted(recursive_bodies.items()):
            _audit_sql_recursive(
                stmt[body_idx].value,
                context=f"{context}::stmt[{stmt_idx}].body[{body_idx}]",
                scope_kind=child_scope,
                allow_legacy_json_ddl=allow_legacy_json_ddl,
                pin_a=pin_a,
                pin_b=pin_b,
                pin_c=pin_c,
                reported_a=reported_a,
                reported_b=reported_b,
                reported_c=reported_c,
                violations=violations,
                defined_views=defined_views,
                defined_json_funcs=defined_json_funcs,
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
    allow_legacy_json_ddl = pin_key in LEGACY_JSON_DDL_PINS

    violations: list[str] = []
    _audit_sql_recursive(
        sql,
        context=filename,
        scope_kind="top",
        allow_legacy_json_ddl=allow_legacy_json_ddl,
        pin_a=pin_a,
        pin_b=pin_b,
        pin_c=pin_c,
        reported_a=set(),
        reported_b=set(),
        reported_c=set(),
        violations=violations,
        defined_views=set(),
        defined_json_funcs=set(),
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
        files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        self.assertGreaterEqual(len(files), 156, "expected >= 156 landed migrations")
        bad_names = [p.name for p in files if not re.match(r"^[0-9]{4}_.*\.sql$", p.name)]
        self.assertEqual(
            bad_names,
            [],
            f"Migration filenames must match ^[0-9]{{4}}_.*\\.sql$: {bad_names}",
        )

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
            | set(LEGACY_JSON_DDL_PINS)
        )
        missing_pins = expected_pins - seen_keys
        self.assertEqual(missing_pins, set(), f"Stale/unmatched SHA-256 pins: {missing_pins}")

    def test_every_sha256_pin_rejects_one_byte_tamper_and_wrong_filename_and_extra_tokens(self):
        all_pin_keys = sorted(
            set(LEGACY_INVARIANT_A_PINS)
            | set(LEGACY_INVARIANT_B_PINS)
            | set(LEGACY_INVARIANT_C_PINS)
            | set(LEGACY_JSON_DDL_PINS)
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

    def test_local_attacker_r1_all_8_findings_p0_p1_p2_caught(self):
        # ── [P0-1] E'...' per-segment decoding before continuation join (8 PoCs) ──
        p0_1_pocs = [
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS E'BEGIN\\xa'\n'execute ''SELECT 1''; END;';", "[Invariant C]"),
            ("CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS E'SELECT \\xa'\n'box ''((0,0),(1,1))''::text';", "[Invariant A]"),
            ("CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS E'SELECT \\xa'\n'cidr ''192.0.2.0/24''::text';", "[Invariant A]"),
            ("CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS E'SELECT \\xa'\n'coordinates FROM t';", "[Invariant A]"),
            ("CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS E'SELECT \\xa'\n'dblink(''x'',''y'')';", "[Invariant C]"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS E'BEGIN\\xa'\n'copy spine.reports TO PROGRAM ''cat''; END;';", "[Invariant C]"),
            ("SELECT E' \\xa'\n'execute';", "[Invariant B]"),
            ("SELECT E' \\x9'\n'client_addr';", "[Invariant B]"),
        ]
        for sql, expected in p0_1_pocs:
            v = audit_migration_sql(sql, filename="0157_p0_1.sql")
            self.assertTrue(any(expected in m for m in v), f"[P0-1] missed ({expected}): {sql!r} -> {v}")

        # ── [P0-2] Sub-statement DDL auditing (19 PoCs: BEGIN / IF / <<lbl>> / PROCEDURE / BEGIN ATOMIC / CREATE SCHEMA) ──
        p0_2_pocs = [
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE TABLE spine.adv (id int, bag jsonb); END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN ALTER TABLE spine.cards ADD COLUMN bag jsonb; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE EXTENSION vector; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE CAST (text AS int) WITH INOUT; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE RULE adv_r AS ON INSERT TO spine.cards DO NOTHING; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE LANGUAGE plpython3u; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE TEMP TABLE adv_t (id int); END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE TABLE spine.adv AS SELECT 1; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE VIEW spine.adv_v AS SELECT '{}'::jsonb AS b; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE DOMAIN spine.adv_d AS jsonb; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE TYPE spine.adv_c AS (a jsonb); END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN ALTER ROLE spine_app SET search_path = evil; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN ALTER DATABASE postgres SET search_path = evil; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN ALTER SYSTEM SET search_path = evil; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE FUNCTION pg_catalog.adv_fn() RETURNS int LANGUAGE sql AS $b$ SELECT 1 $b$; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN IF true THEN CREATE TABLE spine.adv (id int, bag jsonb); END IF; END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ <<lbl>> BEGIN CREATE EXTENSION vector; END; $$;",
            "CREATE PROCEDURE spine.p() LANGUAGE plpgsql AS $$ BEGIN CREATE TABLE spine.adv (id int, bag jsonb); END; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC CREATE TABLE spine.adv (id int, bag jsonb); END;",
            "CREATE SCHEMA adv_s CREATE TABLE adv_t (id int, bag jsonb) CREATE VIEW adv_v AS SELECT '{}'::jsonb AS b;",
        ]
        for sql in p0_2_pocs:
            v = audit_migration_sql(sql, filename="0157_p0_2.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[P0-2] missed: {sql!r} -> {v}")

        # ── [P0-3] Untrusted procedural LANGUAGE bypass (4 PoCs) ──
        p0_3_pocs = [
            "CREATE TRUSTED PROCEDURAL LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS trusted LANGUAGE c AS '$libdir/x', 'y';",
            "CREATE FUNCTION spine.f() RETURNS trusted LANGUAGE internal AS 'textin';",
            "CREATE FUNCTION spine.f() RETURNS trusted LANGUAGE plpython3u AS $$ return 'x' $$;",
        ]
        for sql in p0_3_pocs:
            v = audit_migration_sql(sql, filename="0157_p0_3.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[P0-3] missed: {sql!r} -> {v}")

        # ── [P1-1] Top-level JSON/JSONB ratchet holes ──
        p1_1_pocs = [
            # Descendant `*` marker in ALTER TABLE
            "ALTER TABLE spine.cards * ADD COLUMN bag jsonb;",
            # Quoted constraint keywords & unquoted `exclude` column name
            'CREATE TABLE spine.adv (id int, "check" jsonb);',
            'CREATE TABLE spine.adv (id int, "primary" jsonb);',
            "CREATE TABLE spine.adv (id int, exclude jsonb);",
            'ALTER TABLE spine.cards ADD "check" jsonb;',
            "ALTER TABLE spine.cards ADD exclude jsonb;",
            # CREATE RECURSIVE VIEW + json_array/json_scalar/json_query/jsonb_in/jsonb_set
            "CREATE RECURSIVE VIEW spine.adv_rv (b) AS SELECT '{}'::jsonb;",
            "CREATE VIEW spine.adv_v1 AS SELECT json_array(1, 2) AS b;",
            "CREATE VIEW spine.adv_v2 AS SELECT json_scalar(1) AS b;",
            "CREATE VIEW spine.adv_v3 AS SELECT json_query('{\"a\":1}'::text, '$.a') AS b;",
            "CREATE VIEW spine.adv_v4 AS SELECT jsonb_in('{}') AS b;",
            "CREATE VIEW spine.adv_v5 AS SELECT jsonb_set('{}', '{a}', '1') AS b;",
            # View projecting allowlisted JSON column or `*` or `AS TABLE` from allowlisted JSON table
            "CREATE VIEW spine.adv_vp1 AS SELECT payload FROM spine.events;",
            "CREATE VIEW spine.adv_vp2 AS SELECT * FROM spine.events;",
            "CREATE VIEW spine.adv_vp3 AS TABLE spine.events;",
            # Replacing allowlisted JSON view or re-declaring allowlisted JSON column in > 0156
            "CREATE OR REPLACE VIEW console.card_evidence AS SELECT '{}'::jsonb AS extra;",
            "CREATE TABLE spine.events (id int, payload jsonb);",
            "ALTER TABLE spine.events ADD COLUMN payload jsonb;",
            # RENAME / SET SCHEMA / PARTITION OF / ATTACH PARTITION on allowlisted JSON tables
            "ALTER TABLE spine.events RENAME COLUMN payload TO renamed_payload;",
            "ALTER TABLE spine.events RENAME TO events_renamed;",
            "ALTER TABLE spine.events SET SCHEMA console;",
            "CREATE TABLE spine.events_p1 PARTITION OF spine.events FOR VALUES IN (1);",
            "ALTER TABLE spine.events ATTACH PARTITION spine.events_p1 FOR VALUES IN (1);",
            # Implicit table composite rowtype column (`ev spine.events` / `_events`)
            "CREATE TABLE spine.adv_rt (id int, ev spine.events);",
            "CREATE TABLE spine.adv_rt2 (id int, ev spine._events);",
            "ALTER TABLE spine.cards ADD COLUMN ev spine.events;",
            "CREATE DOMAIN spine.adv_rt_d AS spine.events;",
            "CREATE TYPE spine.adv_rt_c AS (ev spine.events);",
        ]
        for sql in p1_1_pocs:
            v = audit_migration_sql(sql, filename="0157_p1_1.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[P1-1] missed: {sql!r} -> {v}")

        # ── [P1-2] SET SCHEMA pg_catalog / information_schema / pg_toast* / pg_temp* ──
        p1_2_pocs = [
            "ALTER TABLE spine.cards SET SCHEMA pg_catalog;",
            "ALTER FUNCTION spine.current_tenant() SET SCHEMA pg_catalog;",
            "ALTER VIEW console.queue SET SCHEMA pg_catalog;",
            "ALTER DOMAIN spine.d SET SCHEMA pg_catalog;",
            "ALTER TYPE spine.t SET SCHEMA pg_catalog;",
            "ALTER TABLE spine.cards SET SCHEMA information_schema;",
            "ALTER TABLE spine.cards SET SCHEMA pg_toast;",
            "ALTER TABLE spine.cards SET SCHEMA pg_temp;",
            "ALTER TABLE spine.cards SET SCHEMA pg_temp_3;",
        ]
        for sql in p1_2_pocs:
            v = audit_migration_sql(sql, filename="0157_p1_2.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[P1-2] missed: {sql!r} -> {v}")

        # ── [P1-3] SELECT ... AS insert/merge INTO <table> ──
        p1_3_pocs = [
            "SELECT 1 AS insert INTO spine.adv_tbl;",
            "SELECT 1 insert INTO spine.adv_tbl;",
            "SELECT 1 AS merge INTO spine.adv_tbl;",
            "SELECT (1) insert INTO spine.adv_tbl;",
            "WITH c AS (SELECT 1) SELECT (1) insert INTO spine.adv_tbl FROM c;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1 AS insert INTO spine.adv_tbl; END;",
        ]
        for sql in p1_3_pocs:
            v = audit_migration_sql(sql, filename="0157_p1_3.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[P1-3] missed: {sql!r} -> {v}")

        # ── [P1-4] SET search_path Unicode whitespace & $user ──
        p1_4_pocs = [
            'SET search_path = "\u00a0";',
            'SET search_path = "\u3000";',
            'SET search_path = "   ";',
            'SET search_path = "";',
            'SET search_path = pg_catalog, "\u00a0";',
            'SET search_path = "$user", public;',
            "SET search_path = '$user', public;",
            "SET LOCAL search_path = ' ';",
            "SET LOCAL search_path = '\u00a0';",
        ]
        for sql in p1_4_pocs:
            v = audit_migration_sql(sql, filename="0157_p1_4.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[P1-4] missed: {sql!r} -> {v}")

        # Benign `SET search_path = '';` and `SET search_path = pg_catalog, pg_temp;` remain allowed!
        self.assertEqual(audit_migration_sql("SET search_path = '';", filename="0157_ok.sql"), [])
        self.assertEqual(audit_migration_sql("SET LOCAL search_path = pg_catalog, pg_temp;", filename="0157_ok.sql"), [])

        # ── [P2-1] Constant Folder Upgrades ──
        p2_1_pocs = [
            "SELECT text 'po' || pg_catalog.text 'int';",
            "SELECT varchar 'po' || character varying 'int';",
            "SELECT chr(int4 '112') || 'oint';",
            "SELECT chr('112'::int) || 'oint';",
            "SELECT chr(X'70'::int) || 'oint';",
            "SELECT chr(B'01110000'::int) || 'oint';",
            "SELECT chr(octet_length('12345678901234') * 8) || 'oint';",
            "SELECT chr(bit_length('12345678901234')) || 'oint';",
            "SELECT concat(VARIADIC ARRAY['po', 'int']);",
            "SELECT concat_ws('', VARIADIC ARRAY['in', 'et']);",
            "SELECT format('%s%s', VARIADIC ARRAY['mac', 'addr']);",
            "SELECT regexp_replace('a1b p2nt', '[0-9]+', 'oi', 1, 2, 'i');",
            "SELECT regexp_replace('123 po123nt', '[0-9]+', 'i', 4, 1);",
            "SELECT substring('xxpointyy', 'p[a-z]+t');",
            "SELECT substring('xx(point)yy' FROM '\\(([a-z]+)\\)');",
            "SELECT regexp_substr('xx point yy', '[a-z]+', 1, 2);",
            "SELECT CASE WHEN 1 = 1 THEN 'po' ELSE 'xx' END || CASE 2 WHEN 2 THEN 'int' ELSE 'yy' END;",
            "SELECT (SELECT 'po') || (SELECT 'int');",
        ]
        for sql in p2_1_pocs:
            v = audit_migration_sql(sql, filename="0157_p2_1.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[P2-1] missed: {sql!r} -> {v}")

    def test_local_attacker_r2_all_4_findings_p1_p2_caught(self):
        # ── [P1-1] Allowlisted JSON Views & Whole-Row Projections (14 PoCs) ──
        r2_p1_1_pocs = [
            "CREATE VIEW spine.adv_v1 AS SELECT rule FROM graph.edge_expansion;",
            "CREATE VIEW spine.adv_v2 AS SELECT attrs FROM graph.nodes;",
            "CREATE VIEW spine.adv_v3 AS SELECT provenance FROM graph.edges;",
            "CREATE VIEW spine.adv_v4 AS SELECT compiled_from FROM graph.releases;",
            "CREATE VIEW spine.adv_v5 AS SELECT claim FROM console.card_evidence;",
            "CREATE VIEW spine.adv_v6 AS SELECT * FROM graph.nodes;",
            "CREATE VIEW spine.adv_v7 AS TABLE graph.nodes;",
            "SET search_path = graph, pg_catalog; CREATE OR REPLACE VIEW nodes AS SELECT 1 AS id;",
            "ALTER VIEW graph.nodes RENAME COLUMN attrs TO attrs_x;",
            "ALTER VIEW graph.nodes RENAME TO nodes_renamed;",
            "ALTER VIEW graph.nodes SET SCHEMA spine;",
            "ALTER TABLE graph.nodes RENAME COLUMN attrs TO attrs_x;",
            "CREATE VIEW spine.adv_wr1 AS SELECT e AS ev FROM spine.events e;",
            "CREATE VIEW spine.adv_wr2 AS SELECT ROW(e) AS ev FROM spine.events e;",
            "CREATE VIEW spine.adv_wr3 AS SELECT t FROM (TABLE spine.events) t;",
            "CREATE VIEW spine.adv_wr4 AS SELECT n AS node_row FROM graph.nodes n;",
            "CREATE VIEW spine.adv_wr5 AS SELECT e FROM spine.cards c, spine.events e;",
            "CREATE VIEW spine.adv_wr6 AS SELECT n FROM spine.cards c, graph.nodes n;",
        ]
        for sql in r2_p1_1_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p1_1.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R2 P1-1] missed: {sql!r} -> {v}")

        # Benign non-JSON view referencing non-JSON columns of an allowlisted JSON table MUST still pass!
        self.assertEqual(
            audit_migration_sql(
                "CREATE VIEW spine.v_ok_reports AS SELECT r.report_id, r.tenant_id FROM spine.reports r;",
                filename="0157_ok_view.sql",
            ),
            [],
        )

        # ── [P1-2] `_audit_select_into_invariant` `atomic` unreserved keyword (2 PoCs) ──
        r2_p1_2_pocs = [
            "SELECT atomic insert INTO spine.adv_tbl;",
            "SELECT atomic merge INTO spine.adv_tbl;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT atomic insert INTO spine.adv_tbl; END;",
        ]
        for sql in r2_p1_2_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p1_2.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R2 P1-2] missed: {sql!r} -> {v}")

        # Genuine `CREATE FUNCTION ... BEGIN ATOMIC INSERT INTO ...` remains allowed!
        self.assertEqual(
            audit_migration_sql(
                "CREATE FUNCTION spine.f_ok() RETURNS void LANGUAGE sql BEGIN ATOMIC INSERT INTO spine.tenants (tenant_id) VALUES (gen_random_uuid()); END;",
                filename="0157_ok_atomic.sql",
            ),
            [],
        )

        # ── [P1-3] `SET search_path` unreserved keyword truncation (4 PoCs) ──
        r2_p1_3_pocs = [
            "SET search_path = pg_catalog, begin, evil_schema;",
            "SET search_path = pg_catalog, return, evil_schema;",
            "SET search_path = pg_catalog, language, evil_schema;",
            "SET search_path = '', begin, evil_schema;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, begin AS $$ SELECT 1 $$;",
        ]
        for sql in r2_p1_3_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p1_3.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R2 P1-3] missed: {sql!r} -> {v}")

        # ── [P2-1] Remaining Invariant B Constant-Folding Edge Cases (9 PoCs) ──
        r2_p2_1_pocs = [
            "SELECT varchar(10) 'po' || character varying(10) 'int';",
            "SELECT bpchar(2) 'po' || pg_catalog.varchar(3) 'int';",
            "SELECT chr(112.0::int) || 'oint';",
            "SELECT chr(CAST(112.00 AS integer)) || 'oint';",
            "SELECT array_to_string('{po,int}'::pg_catalog.text[], '');",
            "SELECT concat(VARIADIC '{po,int}'::pg_catalog.varchar[]);",
            "SELECT CASE WHEN 1 = 1 AND NULL IS NULL THEN 'po' END || CASE WHEN false OR (1 < 2 IS TRUE) THEN 'int' END;",
            "SELECT CASE WHEN 'a' IS NOT NULL AND false IS NOT TRUE THEN 'point' END;",
            "SELECT (VALUES ('po')) || (SELECT 'int' LIMIT 1);",
        ]
        for sql in r2_p2_1_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p2_1.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R2 P2-1] missed: {sql!r} -> {v}")

    def test_proactive_sidekick_r1_operators_family_lo_folding_and_set_role(self):
        # 1. All 18 built-in PG18 spatial/network-only operators + family() + network stat catalogs
        inv_a_pocs = [
            "SELECT '192.0.2.1' <<= '192.0.2.0/24';",
            "SELECT '192.0.2.0/24' >>= '192.0.2.1';",
            "SELECT '(0,1)' <^ '(0,5)';",
            "SELECT '(0,5)' >^ '(0,1)';",
            "SELECT '((0,0),(1,0))' ?- '((0,1),(1,1))';",
            "SELECT '((0,0),(0,1))' ?| '((1,0),(1,1))';",
            "SELECT '((0,0),(1,0))' ?-| '((0,0),(0,1))';",
            "SELECT '((0,0),(1,0))' ?|| '((0,1),(1,1))';",
            "SELECT '((0,0),(1,1))' ?# '((0,1),(1,0))';",
            "SELECT @-@ '((0,0),(1,1))';",
            "SELECT @@ '((0,0),(1,1))';",
            "SELECT '(0,0)' ## '((1,0),(1,1))';",
            "SELECT '((0,0),(1,1))' <<| '((0,2),(1,3))';",
            "SELECT '((0,2),(1,3))' |>> '((0,0),(1,1))';",
            "SELECT '((0,0),(1,1))' &<| '((0,1),(1,2))';",
            "SELECT '((0,1),(1,2))' |&> '((0,0),(1,1))';",
            "SELECT '(0,0)' <-> '(1,1)';",
            "SELECT '(0,0)' ~= '(0,0)';",
            "SELECT family(x);",
            "SELECT pg_catalog.family(x);",
            "SELECT * FROM pg_stat_wal_receiver;",
            "SELECT * FROM pg_stat_get_wal_receiver();",
            "SELECT * FROM pg_stat_ssl;",
            "SELECT * FROM pg_ident_file_mappings;",
        ]
        for sql in inv_a_pocs:
            v = audit_migration_sql(sql, filename="0157_sk_a.sql")
            self.assertTrue(any("[Invariant A]" in m for m in v), f"[Side-Kick A] missed: {sql!r} -> {v}")

        # Benign column `family` remains allowed!
        self.assertEqual(
            audit_migration_sql("SELECT family FROM spine.taxonomy_leaves WHERE family = 'facilities';", filename="0157_ok_fam.sql"),
            [],
        )

        # 2. Large-object R/W API & standard_conforming_strings
        inv_c_pocs = [
            "SELECT lo_create(0);",
            "SELECT lo_creat(0);",
            "SELECT lo_open(1, 0);",
            "SELECT lowrite(1, 'x'::bytea);",
            "SELECT loread(1, 10);",
            "SELECT lo_close(1);",
            "SELECT lo_lseek(1, 0, 0);",
            "SELECT lo_lseek64(1, 0, 0);",
            "SELECT lo_truncate(1, 0);",
            "SELECT lo_truncate64(1, 0);",
            "SELECT lo_unlink(1);",
            "SET standard_conforming_strings = off;",
            "SET LOCAL standard_conforming_strings TO false;",
            "SET SESSION standard_conforming_strings = 0;",
            "ALTER ROLE spine_app SET standard_conforming_strings = off;",
            "ALTER DATABASE postgres SET standard_conforming_strings = off;",
            "ALTER SYSTEM SET standard_conforming_strings = off;",
            "SET ROLE spine_app;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET role = 'spine_app' AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.update() RETURNS int LANGUAGE sql SET role = 'postgres' AS $$ SELECT 1 $$;",
            "ALTER FUNCTION spine.update() SET role = 'postgres';",
            "CREATE PROCEDURE spine.update() LANGUAGE plpgsql SET role = 'postgres' AS $$ BEGIN END; $$;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET app.update = '1' SET role = 'postgres' AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS update LANGUAGE sql SET role = 'postgres' AS $$ SELECT 1 $$;",
        ]
        for sql in inv_c_pocs:
            v = audit_migration_sql(sql, filename="0157_sk_c.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[Side-Kick C] missed: {sql!r} -> {v}")

        # Benign UPDATE ... SET role = '...' and ON CONFLICT DO UPDATE SET role = '...' MUST NOT false-positive!
        for benign_upd in (
            "UPDATE spine.operator_roles SET role = 'approver' WHERE handle = 'ops';",
            "INSERT INTO spine.operator_roles (handle, role) VALUES ('ops', 'approver') ON CONFLICT DO UPDATE SET role = 'approver';",
        ):
            self.assertEqual(
                audit_migration_sql(benign_upd, filename="0157_ok_upd.sql"),
                [],
                f"False positive on benign UPDATE SET role: {benign_upd!r}",
            )

        # 3. Side-Kick R1 string-folding & decoding forms (Invariant B)
        inv_b_pocs = [
            "SELECT 'po' OPERATOR(pg_catalog.||) 'int';",
            "SELECT textcat('po', 'int');",
            "SELECT pg_catalog.textcat('in', 'et');",
            "SELECT initcap('point');",
            "SELECT array_to_string('{po,int}'::_text, '');",
            "SELECT array_to_string('{po,int}'::pg_catalog._text, '');",
            "SELECT array_to_string('{po,int}'::pg_catalog.text[], '');",
            r"SELECT convert_from('\160\157\151\156\164'::bytea, 'UTF8');",
            r"SELECT '\160\157\151\156\164'::bytea;",
            r"""SELECT '"\u0070\u006f\u0069\u006e\u0074"'::jsonb;""",
            "SELECT '<a>&#x70;&#x6f;&#x69;&#x6e;&#x74;</a>'::xml;",
            "SELECT '<a>&#112;&#111;&#105;&#110;&#116;</a>'::xml;",
            "SELECT string_agg(x, '') FROM (VALUES ('po'), ('int')) AS t(x);",
            "SELECT string_agg(b, '') FROM (VALUES ('ok', 'in'), ('ok', 'et')) AS t(a, b);",
            "SELECT string_agg(x, '' ORDER BY i) FROM (VALUES (2, 'int'), (1, 'po')) AS t(i, x);",
            "SELECT string_agg(x, '' ORDER BY i DESC) FROM (VALUES (1, 'int'), (2, 'po')) AS t(i, x);",
            "SELECT string_agg(DISTINCT b, '') FROM (VALUES ('ok', 'in'), ('ok', 'et')) AS t(a, b);",
            "SELECT string_agg(x, '') FROM unnest(ARRAY['po', 'int']) AS x;",
        ]
        for sql in inv_b_pocs:
            v = audit_migration_sql(sql, filename="0157_sk_b.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[Side-Kick B] missed: {sql!r} -> {v}")

    def test_sidekick_round1_all_6_findings_and_38_witnesses(self):
        # ── [P0-1] Complete JSON/JSONB Ratchet Defeat (5 pure-SQL paths + variants) ──
        p0_1_pocs = [
            # Path 1: FROM / JOIN column-alias lists renaming allowlisted JSONB columns
            "CREATE VIEW spine.v_stealth_json AS SELECT x8 AS stealth_bag FROM spine.events AS ev(x1, x2, x3, x4, x5, x6, x7, x8);",
            "CREATE VIEW spine.v_stealth_join AS SELECT a.c8 AS stealth_bag FROM spine.cards c JOIN spine.events AS a(c1, c2, c3, c4, c5, c6, c7, c8) ON true;",
            "CREATE VIEW spine.v_stealth_noas AS SELECT ev.x8 AS stealth_bag FROM spine.events ev(x1, x2, x3, x4, x5, x6, x7, x8);",
            # Path 2: VALUES / CTE column-alias list + base-table rowtype chaining
            "CREATE VIEW spine.v_ev_rowtype AS SELECT r FROM (VALUES (NULL::spine.events)) AS t(r);",
            "CREATE VIEW spine.v_ev_rowtype AS SELECT r FROM (VALUES (NULL::spine.events)) AS t(r); CREATE TABLE spine.t_ev_store (id int PRIMARY KEY, bag spine.v_ev_rowtype);",
            "CREATE VIEW spine.v_cte_ev AS WITH c(r) AS (VALUES (NULL::spine.events)) SELECT r FROM c;",
            "CREATE VIEW spine.v_vals_col1 AS SELECT column1 FROM (VALUES (NULL::spine.events)) AS t;",
            # Path 3: CREATE/ALTER FUNCTION|PROCEDURE RETURNS / SETOF / TABLE / OUT / INOUT
            "CREATE FUNCTION spine.f_json() RETURNS jsonb LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "CREATE FUNCTION spine.f_ev() RETURNS SETOF spine.events LANGUAGE sql AS $$ SELECT * FROM spine.events $$;",
            "CREATE FUNCTION spine.f_tbl() RETURNS TABLE (id int, bag jsonb) LANGUAGE sql AS $$ SELECT 1, '{}'::jsonb $$;",
            "CREATE FUNCTION spine.f_out(OUT bag jsonb) LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "CREATE PROCEDURE spine.p_inout(INOUT bag jsonb) LANGUAGE plpgsql AS $$ BEGIN END; $$;",
            "ALTER FUNCTION spine.eh_predecessor(uuid, uuid) RENAME TO harmless_fn;",
            "ALTER FUNCTION spine.eh_predecessor(uuid, uuid) SET SCHEMA public;",
            # Path 4: Landed 0127 JSON/rowtype-returning functions in unpinned VIEW / TABLE
            "CREATE VIEW spine.v_eh_bag AS SELECT spine.eh_predecessor(gen_random_uuid(), gen_random_uuid()) AS bag;",
            "CREATE VIEW spine.v_eh_bag AS SELECT spine.eh_predecessor(gen_random_uuid(), gen_random_uuid()) AS bag; CREATE TABLE spine.t_eh_bag (id int PRIMARY KEY, bag spine.v_eh_bag);",
            "CREATE VIEW spine.v_eh_stage AS SELECT spine.eh_predecessor_stage(gen_random_uuid(), gen_random_uuid()) AS bag;",
            "CREATE VIEW spine.v_eh_epoch AS SELECT spine.eh_current_epoch(gen_random_uuid(), gen_random_uuid(), true) AS bag;",
            "CREATE VIEW spine.v_eh_proj AS SELECT spine.eh_projection(NULL) AS bag;",
            "CREATE VIEW spine.v_eh_prog AS SELECT spine.eh_progress_payload(NULL, 'a', 'b', NULL, NULL, NULL, NULL, NULL) AS bag;",
            "CREATE VIEW spine.v_eh_cap AS SELECT spine.eh_capture(NULL, NULL, NULL, NULL, NULL) AS bag;",
            "CREATE VIEW spine.v_eh_obs AS SELECT spine.eh_observation(gen_random_uuid(), gen_random_uuid(), 1, 'ok', now()) AS bag;",
            "CREATE VIEW spine.v_eh_rcpt AS SELECT spine.eh_receipt(gen_random_uuid(), gen_random_uuid(), 1) AS bag;",
            "CREATE VIEW spine.v_eh_val AS SELECT spine.eh_validate_entry(gen_random_uuid(), gen_random_uuid(), 1) AS bag;",
            "CREATE VIEW spine.v_eh_cnt AS SELECT spine.eh_contact_payload(gen_random_uuid(), gen_random_uuid()) AS bag;",
            "CREATE TABLE spine.t_eh_gen (id int PRIMARY KEY, b text GENERATED ALWAYS AS (spine.eh_predecessor(gen_random_uuid(), gen_random_uuid())::text) STORED);",
            "ALTER TABLE spine.cards ADD COLUMN b text DEFAULT (spine.eh_contact_payload(gen_random_uuid(), gen_random_uuid())::text);",
            # Path 5: Chaining any migration-defined or landed view rowtype into TABLE / TYPE / DOMAIN
            "CREATE VIEW spine.v_plain AS SELECT card_id FROM spine.cards; CREATE TABLE spine.t_plain_bag (id int PRIMARY KEY, bag spine.v_plain);",
            "CREATE TABLE spine.t_landed_view (id int PRIMARY KEY, bag console.queue);",
            "CREATE VIEW spine.v_plain2 AS SELECT card_id FROM spine.cards; CREATE TYPE spine.ty_v AS (bag spine.v_plain2);",
            "CREATE VIEW spine.v_plain3 AS SELECT card_id FROM spine.cards; CREATE DOMAIN spine.dm_v AS spine.v_plain3;",
            "CREATE VIEW spine.v_plain4 AS SELECT card_id FROM spine.cards; ALTER TABLE spine.cards ADD COLUMN bag spine.v_plain4;",
        ]
        for sql in p0_1_pocs:
            v = audit_migration_sql(sql, filename="0157_r1_p0_1.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R1 P0-1] missed: {sql!r} -> {v}")

        # Verify BOTH statements in chained Path 2 & Path 4 emit distinct violations
        chained_ev = audit_migration_sql(
            "CREATE VIEW spine.v_ev_rowtype AS SELECT r FROM (VALUES (NULL::spine.events)) AS t(r); "
            "CREATE TABLE spine.t_ev_store (id int PRIMARY KEY, bag spine.v_ev_rowtype);",
            filename="0157_r1_p0_1_chain.sql",
        )
        self.assertGreaterEqual(len(chained_ev), 2, f"Expected both view and table violations: {chained_ev}")

        # Benign non-JSON view / column named after a view remain allowed (zero FP)
        for benign in (
            "CREATE VIEW spine.v_ok AS SELECT e.event_id FROM spine.events e;",
            "CREATE TABLE spine.t_ok (id int PRIMARY KEY, queue text);",
            "CREATE TYPE spine.ty_ok AS (queue text);",
            "CREATE FUNCTION spine.f_ok(OUT events text) LANGUAGE sql AS $$ SELECT 'ok' $$;",
        ):
            self.assertEqual(
                audit_migration_sql(benign, filename="0157_r1_p0_1_ok.sql"),
                [],
                f"Unexpected FP on benign DDL: {benign!r}",
            )

        # ── [P0-2] SET search_path & LANGUAGE strict allowlist (6 witnesses + variants) ──
        p0_2_pocs = [
            'SET search_path = "PG_CATALOG", pg_temp;',
            "SET search_path = 'PG_CATALOG', 'pg_temp';",
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SECURITY DEFINER SET search_path = "PG_CATALOG", pg_temp AS $$ SELECT 1 $$;',
            'CREATE SCHEMA "SPINE"; SET search_path = "SPINE", pg_catalog;',
            'CREATE SCHEMA "s\u200bpine"; SET search_path = "s\u200bpine", pg_catalog;',
            'CREATE SCHEMA "\u0440ublic"; SET search_path = "\u0440ublic", pg_catalog;',
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE "SQL" AS $$ SELECT 1 $$;',
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE 'SQL' AS $$ SELECT 1 $$;",
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE "s\u200bql" AS $$ SELECT 1 $$;',
            "SET search_path = '', pg_catalog;",
        ]
        for sql in p0_2_pocs:
            v = audit_migration_sql(sql, filename="0157_r1_p0_2.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R1 P0-2] missed: {sql!r} -> {v}")

        # Benign ASCII unquoted/exact lowercase search_path & LANGUAGE remain allowed
        for benign_sp in (
            "SET search_path = pg_catalog, pg_temp;",
            "SET search_path = PG_CATALOG, spine;",
            "SET search_path = '';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE SQL SET search_path = pg_catalog, spine AS $$ SELECT 1 $$;",
        ):
            self.assertEqual(
                audit_migration_sql(benign_sp, filename="0157_r1_p0_2_ok.sql"),
                [],
                f"Unexpected FP on benign search_path/LANGUAGE: {benign_sp!r}",
            )

        # ── [P0-3] pg_catalog DDL target guard early-break & 6-token cap (4 witnesses + variants) ──
        p0_3_pocs = [
            "DROP FUNCTION spine.f(int), pg_catalog.textcat(text, text);",
            'DROP TABLE "as", pg_catalog.pg_class;',
            'DROP VIEW "set", pg_catalog.pg_views;',
            "DROP SCHEMA IF EXISTS s1, s2, s3, pg_catalog;",
            'TRUNCATE TABLE "as", pg_catalog.pg_class;',
            "COMMENT ON SCHEMA pg_catalog IS 'tamper';",
        ]
        for sql in p0_3_pocs:
            v = audit_migration_sql(sql, filename="0157_r1_p0_3.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R1 P0-3] missed: {sql!r} -> {v}")

        # ── [P1-4] Invariant B constant folding: bytea concat, string_agg, array/regex, bitwise chr, 18+ parens (15+ witnesses) ──
        p1_4_pocs = [
            # Bytea hex & mixed hex+octal `||` concat + convert_from
            r"SELECT convert_from('\x706f'::bytea || '\x696e74'::bytea, 'UTF8');",
            r"SELECT convert_from('\x706f'::bytea || '\151\156\164'::bytea, 'UTF8');",
            r"SELECT convert_from(bytea '\x706f' || CAST('\x696e74' AS bytea), 'UTF8');",
            # string_agg / array_agg inside fixpoint loop + UNION/UNION ALL + qualified alias.col + real 3+ ORDER BY
            "SELECT (SELECT string_agg(x, '') FROM (VALUES ('p'), ('o')) AS t(x)) || 'int';",
            "SELECT string_agg(x, '') FROM (SELECT 'p' AS x UNION ALL SELECT 'o' UNION ALL SELECT 'int') AS u;",
            "SELECT string_agg(x, '') FROM (SELECT 'po' AS x UNION SELECT 'po' UNION SELECT 'int') AS u;",
            "SELECT string_agg(t.b, '' ORDER BY t.i) FROM (VALUES (3, 'nt'), (1, 'p'), (2, 'oi')) AS t(i, b);",
            "SELECT string_agg(x, '' ORDER BY x ASC) FROM unnest(ARRAY['x', 'b', 'o']) AS t(x);",
            "SELECT array_to_string(array_agg(t.b ORDER BY t.i), '') FROM (VALUES (3, 'nt'), (1, 'p'), (2, 'oi')) AS t(i, b);",
            "SELECT (SELECT array_to_string(array_agg(x ORDER BY i), '') FROM (VALUES (3, 'nt'), (1, 'p'), (2, 'oi')) AS t(i, x));",
            # Array & regex builders
            "SELECT array_to_string(string_to_array('p-o-i-n-t', '-'), '');",
            "SELECT (ARRAY['po', 'int'])[1] || (ARRAY['po', 'int'])[2];",
            "SELECT substring('xxpointyy' SIMILAR 'xx#\"p[a-z]+t#\"yy' ESCAPE '#');",
            "SELECT (regexp_match('xxpointyy', 'p[a-z]+t'))[1];",
            # Bitwise & math chr() expressions
            "SELECT chr(96 | 16) || 'oint';",
            "SELECT chr(127 & 112) || 'oint';",
            "SELECT chr(120 # 8) || 'oint';",
            "SELECT chr(7 << 4) || 'oint';",
            "SELECT chr(224 >> 1) || 'oint';",
            "SELECT chr(~(-113)) || 'oint';",
            "SELECT chr(abs(-112)) || 'oint';",
            "SELECT chr(div(224, 2)) || 'oint';",
            "SELECT chr(mod(368, 256)) || 'oint';",
            # 20+ nested parens and 20+ nested concat calls (defeating old 16-pass cap)
            "SELECT " + ("(" * 20) + "'po'" + (")" * 20) + " || 'int';",
            "SELECT " + ("concat(" * 20) + "'po', ''" + (")" * 20) + " || 'int';",
        ]
        for sql in p1_4_pocs:
            v = audit_migration_sql(sql, filename="0157_r1_p1_4.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R1 P1-4] missed: {sql!r} -> {v}")

        # ── [P1-5] Homoglyphs, missing PG18 builtins/operators, & Invariant B parity (6+ witnesses) ──
        p1_5_a_pocs = [
            # Latin small capitals, Latin script g, Armenian oh, Cyrillic palochka
            'CREATE TABLE spine.t (id int, "\u029f\u1d00\u1d1b\u026a\u1d1b\u1d1c\u1d05\u1d07" text);',
            'CREATE TABLE spine.t (id int, "\u1d18\u1d0f\u026a\u0274\u1d1b" text);',
            'CREATE TABLE spine.t (id int, "\u0261ps" text);',
            'CREATE TABLE spine.t (id int, "p\u0585int" text);',
            'CREATE TABLE spine.t (id int, "\u04cfatitude" text);',
            'CREATE TABLE spine.t (id int, "\u04c0atitude" text);',
            'CREATE TABLE spine.t (id int, "\u04c0net" text);',
            'CREATE TABLE spine.t (id int, "po\u04cfnt" text);',
            # Missing PG18 geometric/network builtins & operators
            "SELECT center(x);",
            "SELECT slope(a, b);",
            "SELECT hashinet(x);",
            "SELECT hashmacaddr(x);",
            "SELECT hashmacaddr8(x);",
            "SELECT hashinetextended(x, 0);",
            "SELECT hashmacaddrextended(x, 0);",
            "SELECT hashmacaddr8extended(x, 0);",
            "SELECT gist_point_consistent(a, b, 1, 0, c);",
            "SELECT gist_box_union(a, b);",
            "SELECT gist_poly_consistent(a, b, 1, 0, c);",
            "SELECT gist_circle_consistent(a, b, 1, 0, c);",
            "SELECT spg_box_quad_config(a, b);",
            "SELECT spg_poly_quad_compress(a);",
            "SELECT spg_inet_config(a, b);",
            "SELECT a &< b;",
            "SELECT a &> b;",
        ]
        for sql in p1_5_a_pocs:
            v = audit_migration_sql(sql, filename="0157_r1_p1_5a.sql")
            self.assertTrue(any("[Invariant A]" in m for m in v), f"[R1 P1-5 A] missed: {sql!r} -> {v}")

        p1_5_b_pocs = [
            "SELECT 'pg_stat_wal_receiver';",
            "SELECT 'pg_stat_ssl';",
            "SELECT 'pg_stat_gssapi';",
            "SELECT 'pg_ident_file_mappings';",
            "SELECT 'set_config';",
            "SELECT 'lo_create';",
            "SELECT 'lowrite';",
            "SELECT 'loread';",
            "SELECT 'to_regproc';",
            "SELECT 'to_regoper';",
            "SELECT 'to_regoperator';",
            "SELECT '\u1d18\u1d0f\u026a\u0274\u1d1b';",
            "SELECT 'p\u0585int';",
            "SELECT '\u0261ps';",
            "SELECT '\u04cfatitude';",
        ]
        for sql in p1_5_b_pocs:
            v = audit_migration_sql(sql, filename="0157_r1_p1_5b.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R1 P1-5 B] missed: {sql!r} -> {v}")

    def test_local_attacker_r3_all_4_defects_and_28_repros(self):
        # ── [P0-1] JSON/JSONB Ratchet Gaps (5 paths: A, B, C, D, E) ──
        r3_p0_1_pocs = [
            # Path A: ALTER ROUTINE + ALTER [MATERIALIZED] VIEW / ALTER TABLE RENAME TO
            "ALTER ROUTINE spine.eh_predecessor(uuid, uuid) RENAME TO harmless_fn;",
            "ALTER ROUTINE spine.eh_predecessor(uuid, uuid) SET SCHEMA public;",
            "CREATE VIEW spine.v_b1 AS SELECT card_id FROM spine.cards; ALTER VIEW spine.v_b1 RENAME TO v_b2; CREATE TABLE spine.t_b (id int PRIMARY KEY, bag spine.v_b2);",
            "CREATE VIEW spine.v_b1 AS SELECT card_id FROM spine.cards; ALTER TABLE spine.v_b1 RENAME TO v_b2; CREATE TABLE spine.t_b (id int PRIMARY KEY, bag spine.v_b2);",
            "ALTER VIEW console.queue RENAME TO q2; CREATE TABLE spine.t_q2 (id int PRIMARY KEY, bag console.q2);",
            # Path B: Unnamed OUT / INOUT `<type> ARRAY`
            "CREATE FUNCTION spine.f_out_arr(OUT jsonb ARRAY) LANGUAGE sql AS $$ SELECT ARRAY['{}'::jsonb] $$;",
            "CREATE PROCEDURE spine.p_inout_arr(INOUT jsonb ARRAY) LANGUAGE plpgsql AS $$ BEGIN END; $$;",
            "CREATE FUNCTION spine.f_out_ev_arr(OUT events ARRAY) LANGUAGE sql AS $$ SELECT NULL::spine.events[] $$;",
            "CREATE FUNCTION spine.f_out_json_arr(OUT json ARRAY[3]) LANGUAGE sql AS $$ SELECT NULL::json[] $$;",
            # Path C: Unreserved PG18 keyword `set` as table alias
            "CREATE VIEW spine.v_set_alias AS SELECT x8 AS bag FROM spine.events AS set(x1, x2, x3, x4, x5, x6, x7, x8);",
            "CREATE VIEW spine.v_set_whole AS SELECT set AS bag FROM spine.events AS set;",
            "CREATE VIEW spine.v_set_noas AS SELECT x8 AS bag FROM spine.events set(x1, x2, x3, x4, x5, x6, x7, x8);",
            # Path D: Parenthesized `joined_table` in FROM
            "CREATE VIEW spine.v_pjoin_alias AS SELECT x8 AS bag FROM (spine.events AS ev(x1, x2, x3, x4, x5, x6, x7, x8) CROSS JOIN spine.cards c);",
            "CREATE VIEW spine.v_pjoin_whole AS SELECT ev AS bag FROM (spine.events AS ev CROSS JOIN spine.cards c);",
            "CREATE VIEW spine.v_pjoin_nested AS SELECT ev AS bag FROM ((spine.events AS ev JOIN spine.cards c ON true));",
            # Path E: ALTER TABLE SET EXPRESSION AS (PG17/18) + CREATE/ALTER DOMAIN DEFAULT & CHECK
            "ALTER TABLE spine.cards ALTER COLUMN summary SET EXPRESSION AS (spine.eh_predecessor(gen_random_uuid(), gen_random_uuid())::text);",
            "ALTER TABLE spine.cards ALTER COLUMN summary SET EXPRESSION AS (('{}'::jsonb)::text);",
            "CREATE DOMAIN spine.d_eh AS text DEFAULT (spine.eh_predecessor(gen_random_uuid(), gen_random_uuid())::text);",
            "CREATE DOMAIN spine.d_eh_chk AS text CHECK (spine.eh_predecessor(gen_random_uuid(), gen_random_uuid()) IS NOT NULL);",
            "ALTER DOMAIN spine.d_existing SET DEFAULT (spine.eh_contact_payload(gen_random_uuid(), gen_random_uuid())::text);",
            "ALTER DOMAIN spine.d_existing ADD CHECK (spine.eh_predecessor(gen_random_uuid(), gen_random_uuid()) IS NOT NULL);",
        ]
        for sql in r3_p0_1_pocs:
            v = audit_migration_sql(sql, filename="0157_r3_p0_1.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R3 P0-1] missed: {sql!r} -> {v}")

        # ── [P0-2] SET search_path Numeric-Token Truncation ──
        r3_p0_2_pocs = [
            "SET search_path = pg_catalog, 1, evil_schema;",
            "SET LOCAL search_path TO pg_catalog, +1, evil_schema;",
            "SET search_path = pg_catalog, -1, evil_schema;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, 1, evil_schema AS $$ SELECT 1 $$;",
            "ALTER ROUTINE spine.f() SET search_path = pg_catalog, 1, evil_schema;",
            "SET search_path = pg_catalog, 1;",
        ]
        for sql in r3_p0_2_pocs:
            v = audit_migration_sql(sql, filename="0157_r3_p0_2.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R3 P0-2] missed: {sql!r} -> {v}")
        # Verify BOTH `1` AND `evil_schema` are caught (not truncated at `1`)!
        v_multi = audit_migration_sql("SET search_path = pg_catalog, 1, evil_schema;", filename="0157_r3_p0_2m.sql")
        self.assertTrue(any("'1'" in m for m in v_multi), f"Expected numeric '1' flagged: {v_multi}")
        self.assertTrue(any("'evil_schema'" in m for m in v_multi), f"Expected 'evil_schema' flagged after '1': {v_multi}")

        # ── [P0-3] GRANT / REVOKE / ALTER DEFAULT PRIVILEGES targeting pg_catalog ──
        r3_p0_3_pocs = [
            "GRANT ALL ON SCHEMA pg_catalog TO PUBLIC;",
            "GRANT CREATE ON SCHEMA pg_catalog TO PUBLIC;",
            "REVOKE USAGE ON SCHEMA pg_catalog FROM PUBLIC;",
            "GRANT ALL ON TABLE pg_catalog.pg_class TO PUBLIC;",
            "REVOKE EXECUTE ON FUNCTION pg_catalog.textcat(text, text) FROM PUBLIC;",
            "REVOKE EXECUTE ON FUNCTION spine.f(int), pg_catalog.textcat(text, text) FROM PUBLIC;",
            "GRANT ALL ON ALL TABLES IN SCHEMA pg_catalog TO PUBLIC;",
            "ALTER DEFAULT PRIVILEGES IN SCHEMA pg_catalog GRANT ALL ON TABLES TO PUBLIC;",
            "ALTER DEFAULT PRIVILEGES FOR ROLE spine_app IN SCHEMA spine, pg_catalog REVOKE ALL ON TABLES FROM PUBLIC;",
        ]
        for sql in r3_p0_3_pocs:
            v = audit_migration_sql(sql, filename="0157_r3_p0_3.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R3 P0-3] missed: {sql!r} -> {v}")

        # Benign GRANT/REVOKE with pg_catalog parameter type inside parens remains allowed!
        self.assertEqual(
            audit_migration_sql(
                "GRANT EXECUTE ON FUNCTION spine.f(pg_catalog.int4) TO spine_app;",
                filename="0157_r3_p0_3_ok.sql",
            ),
            [],
        )

        # ── [P1-4] Invariant B Constant-Folding Additions (PG18 builtins, array concat/subquery, CTEs, row exprs, -i) ──
        r3_p1_4_pocs = [
            # PG18 string / bytea builtins & math/comparison chr()
            "SELECT casefold('PO') || 'int';",
            "SELECT normalize('po', NFC) || normalize('int', NFKC);",
            "SELECT greatest('aa', 'po') || least('int', 'zz');",
            "SELECT chr(greatest(100, 112)) || 'oint';",
            "SELECT chr(least(112, 200)) || 'oint';",
            "SELECT chr(floor(112.9)) || 'oint';",
            "SELECT chr(ceil(111.1)) || 'oint';",
            "SELECT chr(ceiling(111.1)) || 'oint';",
            "SELECT chr(round(111.6)) || 'oint';",
            "SELECT chr(trunc(112.9)) || 'oint';",
            "SELECT convert_from(decode(encode('po'::bytea, 'hex') || '696e74', 'hex'), 'UTF8');",
            "SELECT convert_from(convert_to('po', 'UTF8') || convert_to('int', 'UTF8'), 'UTF8');",
            "SELECT convert_from(set_byte('xoint'::bytea, 0, 112), 'UTF8');",
            "SELECT convert_from(decode(to_hex(112) || to_hex(111) || to_hex(105) || to_hex(110) || to_hex(116), 'hex'), 'UTF8');",
            # Array concat / builders & ARRAY(SELECT ...) scalar array subquery
            "SELECT array_to_string(ARRAY['po'] || ARRAY['int'], '');",
            "SELECT array_to_string(array_cat(ARRAY['po'], ARRAY['int']), '');",
            "SELECT array_to_string(array_append(ARRAY['po'], 'int'), '');",
            "SELECT array_to_string(array_prepend('po', ARRAY['int']), '');",
            "SELECT array_to_string(ARRAY(SELECT 'po' UNION ALL SELECT 'int'), '');",
            "SELECT array_to_string(ARRAY(SELECT x FROM (VALUES (2, 'int'), (1, 'po')) AS t(i, x) ORDER BY i), '');",
            "SELECT (ARRAY(SELECT 'po' UNION ALL SELECT 'int'))[1] || (ARRAY(SELECT 'po' UNION ALL SELECT 'int'))[2];",
            # Aggregate CTEs, string_to_table / regexp_split_to_table, row expressions, & negated ORDER BY -i
            "WITH t(x) AS (VALUES ('po'), ('int')) SELECT string_agg(x, '') FROM t;",
            "SELECT (WITH t(x) AS (SELECT 'p' UNION ALL SELECT 'o') SELECT string_agg(x, '') FROM t) || 'int';",
            "SELECT string_agg(x, '') FROM string_to_table('p-o-i-n-t', '-') AS x;",
            "SELECT string_agg(x, '') FROM regexp_split_to_table('p1o2i3n4t', '[0-9]') AS x;",
            "SELECT string_agg(x || '', '') FROM (VALUES ('po'), ('int')) AS t(x);",
            "SELECT string_agg(lower(x), '') FROM (VALUES ('PO'), ('INT')) AS t(x);",
            "SELECT string_agg(coalesce(x, ''), '') FROM (VALUES ('po'), (NULL), ('int')) AS t(x);",
            "SELECT string_agg(chr(n), '') FROM (VALUES (112), (111), (105), (110), (116)) AS t(n);",
            "SELECT string_agg(b, '' ORDER BY -i) FROM (VALUES (1, 'nt'), (3, 'p'), (2, 'oi')) AS t(i, b);",
        ]
        for sql in r3_p1_4_pocs:
            v = audit_migration_sql(sql, filename="0157_r3_p1_4.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R3 P1-4] missed: {sql!r} -> {v}")

    def test_sidekick_round2_all_5_findings_and_witnesses(self):
        # ── [P0-1] `_slice_until_next_ddl()` view truncation at `AS grant` / `grant` / `AS create` ──
        r2_p0_1_pocs = [
            "CREATE VIEW spine.v_grant_json (id, bag) AS SELECT 1 AS grant, '{}'::jsonb;",
            "CREATE VIEW spine.v_bare_grant_json (id, bag) AS SELECT 1 grant, '{}'::jsonb;",
            "CREATE VIEW spine.v_create_json (id, bag) AS SELECT 1 AS create, '{}'::jsonb;",
            "CREATE VIEW spine.v_grant_col (id, bag) AS SELECT 1 AS grant, payload FROM spine.events;",
            "CREATE VIEW spine.v_grant_star AS SELECT 1 AS grant, * FROM spine.events;",
            "CREATE VIEW spine.v_grant_fn (id, bag) AS SELECT 1 AS grant, spine.eh_predecessor(gen_random_uuid(), gen_random_uuid());",
            # Even inside `CREATE SCHEMA ... CREATE VIEW ...`, aliases MUST NOT truncate the view!
            "CREATE SCHEMA s CREATE VIEW s.v_grant_json (id, bag) AS SELECT 1 AS grant, '{}'::jsonb;",
            "CREATE SCHEMA s CREATE VIEW s.v_bare_grant_json (id, bag) AS SELECT 1 grant, '{}'::jsonb;",
            "CREATE SCHEMA s CREATE VIEW s.v_create_json (id, bag) AS SELECT 1 AS create, '{}'::jsonb;",
            "CREATE SCHEMA s CREATE VIEW s.v_grant_col (id, bag) AS SELECT 1 AS grant, payload FROM spine.events GRANT SELECT ON s.v_grant_col TO spine_app;",
        ]
        for sql in r2_p0_1_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p0_1.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R2 P0-1] missed: {sql!r} -> {v}")

        # Benign CREATE SCHEMA with sibling CREATE TABLE + CREATE VIEW + GRANT must remain allowed!
        self.assertEqual(
            audit_migration_sql(
                "CREATE SCHEMA s CREATE TABLE s.t (id int PRIMARY KEY) CREATE VIEW s.v AS SELECT id FROM s.t GRANT SELECT ON s.v TO spine_app;",
                filename="0157_r2_p0_1_ok.sql",
            ),
            [],
        )

        # ── [P0-2] `FROM ONLY (spine.events)` & `relation_expr` JSON ratchet ──
        r2_p0_2_pocs = [
            "CREATE VIEW spine.v_only_colalias AS SELECT x8 AS bag FROM ONLY (spine.events) AS ev(x1, x2, x3, x4, x5, x6, x7, x8);",
            "CREATE VIEW spine.v_only_wholerow AS SELECT ev AS bag FROM ONLY (spine.events) AS ev;",
            "CREATE VIEW spine.v_only_join AS SELECT c8 AS bag FROM spine.cards c JOIN ONLY (spine.events) AS ev(c1, c2, c3, c4, c5, c6, c7, c8) ON true;",
            "CREATE VIEW spine.v_only_nested AS SELECT x8 AS bag FROM ONLY ((spine.events)) AS ev(x1, x2, x3, x4, x5, x6, x7, x8);",
            "CREATE VIEW spine.v_star_rel AS SELECT x8 AS bag FROM spine.events * AS ev(x1, x2, x3, x4, x5, x6, x7, x8);",
            "CREATE VIEW spine.v_tablesample AS SELECT x8 AS bag FROM spine.events TABLESAMPLE SYSTEM (100) AS ev(x1, x2, x3, x4, x5, x6, x7, x8);",
            "CREATE VIEW spine.v_tablesample_whole AS SELECT ev AS bag FROM spine.events TABLESAMPLE BERNOULLI (100) REPEATABLE (1) AS ev;",
            "ALTER TABLE ONLY (spine.cards) ADD COLUMN bag jsonb;",
            "CREATE INDEX idx_evil ON ONLY (pg_catalog.pg_class) (relname);",
        ]
        for sql in r2_p0_2_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p0_2.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R2 P0-2] missed: {sql!r} -> {v}")

        # ── [P0-3] Unreserved schema/type name `generated` in CREATE TABLE / ALTER TABLE ──
        r2_p0_3_pocs = [
            "CREATE SCHEMA generated; CREATE VIEW generated.v_bag AS SELECT card_id FROM spine.cards; CREATE TABLE spine.t_gen (id int PRIMARY KEY, bag generated.v_bag);",
            "CREATE SCHEMA generated; CREATE VIEW generated.v_only_ev AS SELECT card_id FROM spine.cards; ALTER TABLE spine.cards ADD COLUMN stealth_bag generated.v_only_ev;",
            "CREATE VIEW spine.generated AS SELECT card_id FROM spine.cards; CREATE TABLE spine.t_gen2 (id int PRIMARY KEY, bag spine.generated);",
            "CREATE VIEW public.generated AS SELECT card_id FROM spine.cards; CREATE TABLE spine.t_gen3 (id int PRIMARY KEY, bag generated);",
            "CREATE SCHEMA generated; CREATE VIEW generated.v_bag AS SELECT card_id FROM spine.cards; ALTER TABLE spine.cards ALTER COLUMN summary TYPE generated.v_bag;",
            "CREATE TABLE spine.t_gen_expr (id int PRIMARY KEY, s text GENERATED ALWAYS AS (spine.eh_predecessor(gen_random_uuid(), gen_random_uuid())::text) STORED);",
        ]
        for sql in r2_p0_3_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p0_3.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R2 P0-3] missed: {sql!r} -> {v}")

        # Benign GENERATED ALWAYS AS IDENTITY column remains allowed!
        self.assertEqual(
            audit_migration_sql(
                "CREATE TABLE spine.t_gen_ok (id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, label text NOT NULL);",
                filename="0157_r2_p0_3_ok.sql",
            ),
            [],
        )

        # ── [P1-4] Lexer `<xe>` multi-byte UTF-8 continuation split & constant folding witnesses ──
        r2_p1_4_pocs = [
            # Byte-level `<xe>` multi-byte UTF-8 continuation splits (ZWSP U+200B & Cyrillic а U+0430)
            "SELECT E'p\\xe2'\n'\\x80\\x8boint';",
            "SELECT E'l\\xd0'\n'\\xb0titude';",
            # `COLLATE <ident>` stripping across concat, functions, and expressions
            'SELECT \'po\' COLLATE "C" || \'int\';',
            'SELECT \'po\' COLLATE pg_catalog."C" || \'int\';',
            'SELECT concat(\'po\' COLLATE "C", \'int\');',
            'SELECT reverse(\'tniop\' COLLATE "C");',
            # `string_agg` with `WHERE` & `FILTER (WHERE ...)` decoy-row filtering
            "SELECT string_agg(s, '') FROM (VALUES (1, 'po'), (2, 'DECOY'), (3, 'int')) AS t(id, s) WHERE id <> 2;",
            "SELECT string_agg(s, '') FILTER (WHERE id <> 2) FROM (VALUES (1, 'po'), (2, 'DECOY'), (3, 'int')) AS t(id, s);",
            "SELECT string_agg(s, '' ORDER BY id) FILTER (WHERE s <> 'DECOY') FROM (VALUES (3, 'int'), (2, 'DECOY'), (1, 'po')) AS t(id, s);",
            "SELECT string_agg(s, '') FROM (SELECT s FROM (VALUES (1, 'po'), (2, 'DECOY'), (3, 'int')) AS t(id, s) WHERE id IN (1, 3) ORDER BY id) u;",
            # Non-aggregate `SELECT a || b FROM (VALUES ...)` (+ scalar subquery, CTE, CROSS JOIN, comma join)
            "SELECT a || b FROM (VALUES ('po', 'int')) AS t(a, b);",
            "SELECT concat(a, b) FROM (VALUES ('po', 'int')) AS t(a, b);",
            "SELECT (SELECT a || b FROM (VALUES ('po', 'int')) AS t(a, b));",
            "WITH t(a, b) AS (VALUES ('po', 'int')) SELECT a || b FROM t;",
            "SELECT a || b FROM (VALUES ('po')) AS t1(a) CROSS JOIN (VALUES ('int')) AS t2(b);",
            "SELECT a || b FROM (VALUES ('po')) AS t1(a), (VALUES ('int')) AS t2(b);",
            # Array ops (`array_remove`, `array_replace`, `trim_array`), slicing, & quoted-comma PG array literals
            "SELECT array_to_string(array_remove(ARRAY['X', 'po', 'int'], 'X'), '');",
            "SELECT array_to_string(array_replace(ARRAY['X', 'int'], 'X', 'po'), '');",
            "SELECT array_to_string(trim_array(ARRAY['po', 'int', 'X'], 1), '');",
            "SELECT array_to_string((ARRAY['X', 'po', 'int'])[2:3], '');",
            "SELECT array_to_string(ARRAY['X', 'po', 'int'][2:3], '');",
            'SELECT replace(array_to_string(\'{"p,o",int}\'::text[], \'\'), \',\', \'\');',
            'SELECT replace((\'{"p,o",int}\'::text[])[1], \',\', \'\') || (\'{"p,o",int}\'::text[])[2];',
            # `parse_ident()`, `byteacat()`, `set_bit()`, `jsonb ->>`, `jsonb_extract_path_text()`, hex/bit concat
            "SELECT array_to_string(parse_ident('po.int'), '');",
            "SELECT parse_ident('po.int')[1] || parse_ident('po.int')[2];",
            'SELECT array_to_string(parse_ident(\'"po"."int"\'), \'\');',
            "SELECT array_to_string(parse_ident('po.int extra', false), '');",
            r"SELECT convert_from(byteacat('\x706f'::bytea, '\x696e74'::bytea), 'UTF8');",
            "SELECT convert_from(set_bit('qoint'::bytea, 0, 0), 'UTF8');",
            'SELECT (\'{"a":"po","b":"int"}\'::jsonb ->> \'a\') || (\'{"a":"po","b":"int"}\'::jsonb ->> \'b\');',
            'SELECT \'{"a":"po"}\'::jsonb ->> \'a\' || \'{"b":"int"}\'::jsonb ->> \'b\';',
            'SELECT (\'{"a":{"b":"point"}}\'::jsonb -> \'a\' ->> \'b\');',
            'SELECT (\'{"a":{"b":"point"}}\'::jsonb #>> ARRAY[\'a\', \'b\']);',
            'SELECT jsonb_extract_path_text(\'{"a":"po","b":"int"}\'::jsonb, \'a\') || jsonb_extract_path_text(\'{"a":"po","b":"int"}\'::jsonb, \'b\');',
            'SELECT jsonb_extract_path_text(\'{"a":{"b":"point"}}\'::jsonb, \'a\', \'b\');',
            "SELECT X'706f' || X'696e74';",
            "SELECT B'0111000001101111' || B'011010010110111001110100';",
            "SELECT X'706f' || B'011010010110111001110100';",
            # `chr()` with `^`, `power()`, `strpos()`, `position(... IN ...)`, `get_byte()`
            "SELECT chr((2 ^ 6 + 48)::int) || 'oint';",
            "SELECT chr(power(2, 6)::int + 48) || 'oint';",
            "SELECT chr(strpos('1234567890p', 'p') + 101) || 'oint';",
            "SELECT chr(position('p' IN '1234567890p') + 101) || 'oint';",
            "SELECT chr(get_byte('p'::bytea, 0)) || 'oint';",
            r"SELECT chr(get_byte('\x70'::bytea, 0)) || 'oint';",
            # `CASE WHEN` with `IN`, `NOT IN`, `BETWEEN`, `NOT BETWEEN`, `LIKE`, `ILIKE`
            "SELECT CASE WHEN 1 IN (1, 2, 3) THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 9 NOT IN (1, 2, 3) THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 5 BETWEEN 1 AND 10 THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 1 = 1 AND 5 BETWEEN 1 AND 10 THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 5 NOT BETWEEN 10 AND 20 THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'abc' LIKE 'a%c' THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'ABC' ILIKE 'a%c' THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'abc' NOT LIKE 'z%' THEN 'po' ELSE 'xx' END || 'int';",
        ]
        for sql in r2_p1_4_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p1_4.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R2 P1-4] missed: {sql!r} -> {v}")

        # Dynamic SQL `EXECUTE` in any unpinned new migration fails closed under Invariant C!
        v_exec = audit_migration_sql(
            "CREATE FUNCTION spine.f_dyn() RETURNS void LANGUAGE plpgsql AS $$ BEGIN EXECUTE format('SELECT %s', 1); END; $$;",
            filename="0157_r2_exec.sql",
        )
        self.assertTrue(any("[Invariant C]" in m and "execute" in m for m in v_exec), f"EXECUTE not blocked: {v_exec}")

        # ── [P1-5] Greek lunate sigma `ϲ`/`Ϲ` (U+03F2/U+03F9) & Invariant B `reg*recv`/`to_regtypemod` parity ──
        r2_p1_5_a_pocs = [
            'CREATE TABLE spine.t (id int, "\u03f2oordinates" text);',
            'CREATE TABLE spine.t (id int, "\u03f2idr" text);',
            'CREATE TABLE spine.t (id int, "lo\u03f2ation" text);',
            'CREATE TABLE spine.t (id int, "\u03f9idr" text);',
            'CREATE TABLE spine.t (id int, "\u03f9oordinates" text);',
        ]
        for sql in r2_p1_5_a_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p1_5a.sql")
            self.assertTrue(any("[Invariant A]" in m for m in v), f"[R2 P1-5 A] missed: {sql!r} -> {v}")

        r2_p1_5_b_pocs = [
            "SELECT '\u03f2oordinates';",
            "SELECT '\u03f2idr';",
            "SELECT 'person_lo\u03f2ation';",
            "SELECT 'geolo\u03f2ation';",
            "COMMENT ON TABLE spine.t IS 'person_lo\u03f2ation';",
            "COMMENT ON TABLE spine.t IS '\u03f2oordinates';",
            "SELECT '\u03f9oordinates';",
            "SELECT 'to_regtypemod';",
            "SELECT 'regtyperecv';",
            "SELECT 'regtypesend';",
            "SELECT 'regprocrecv';",
            "SELECT 'regprocsend';",
            "SELECT 'regprocedurerecv';",
            "SELECT 'regproceduresend';",
            "SELECT 'regoperrecv';",
            "SELECT 'regopersend';",
            "SELECT 'regoperatorrecv';",
            "SELECT 'regoperatorsend';",
        ]
        for sql in r2_p1_5_b_pocs:
            v = audit_migration_sql(sql, filename="0157_r2_p1_5b.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R2 P1-5 B] missed: {sql!r} -> {v}")

    def test_local_attacker_r4_all_5_findings_and_repros(self):
        # ── [P0-1] `SELECT 1 AS from|where|order|limit|group|having|union|intersect|except` truncation ──
        r4_p0_1_c_pocs = [
            "CREATE VIEW spine.v_ev1 AS SELECT 1 AS from, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev2 AS SELECT 1 AS where, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev3 AS SELECT 1 AS order, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev4 AS SELECT 1 AS limit, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev5 AS SELECT 1 AS union, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev6 AS SELECT 1 AS group, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev7 AS SELECT 1 AS having, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev8 AS SELECT 1 AS intersect, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev9 AS SELECT 1 AS except, e AS bag FROM spine.events e;",
            "CREATE VIEW spine.v_ev_view AS SELECT 1 AS from, r AS bag FROM console.card_evidence r;",
            "CREATE VIEW spine.v_ev_view2 AS SELECT 1 AS from, r AS bag FROM graph.nodes r;",
            "CREATE VIEW spine.v_pjoin2 AS SELECT 1 AS from, x8 FROM (spine.cards c CROSS JOIN spine.events) AS j(c1,c2,c3,c4,c5,c6,c7,c8,c9,c10,x1,x2,x3,x4,x5,x6,x7,x8);",
            "CREATE SCHEMA s CREATE VIEW s.v_ev AS SELECT 1 AS from, e AS bag FROM spine.events e;",
        ]
        for sql in r4_p0_1_c_pocs:
            v = audit_migration_sql(sql, filename="0157_r4_p0_1c.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R4 P0-1 C] missed: {sql!r} -> {v}")

        r4_p0_1_b_pocs = [
            "SELECT 1 AS from, a || b FROM (VALUES ('po', 'int')) AS t(a, b);",
            "SELECT 1 AS from, string_agg(v, '') FROM (VALUES ('po'), ('int')) AS t(v);",
            "SELECT (SELECT 1 AS from, string_agg(v, '') FROM (VALUES ('po'), ('int')) AS t(v));",
            "SELECT string_agg(v, '') FROM (SELECT 1 AS where, 'po' AS v UNION ALL SELECT 2, 'int') AS t;",
            "SELECT string_agg(v, '') FROM (SELECT 1 AS union, 'po' AS v UNION ALL SELECT 2, 'int') AS t;",
            "SELECT 1 AS from, (SELECT 'po') || 'int';",
            "SELECT array_to_string(ARRAY(SELECT a || b AS from FROM (VALUES ('po', 'int')) AS t(a, b)), '');",
        ]
        for sql in r4_p0_1_b_pocs:
            v = audit_migration_sql(sql, filename="0157_r4_p0_1b.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R4 P0-1 B] missed: {sql!r} -> {v}")

        # ── [P0-2] PG18 `FROM` SRF (`LATERAL` / implicit-`LATERAL` `unnest(ARRAY[e])`, `ROWS FROM (...)`) ──
        r4_p0_2_pocs = [
            "CREATE VIEW spine.v_ev_unnest AS SELECT f.x AS stealth_row FROM spine.events e, LATERAL unnest(ARRAY[e]) AS f(x);",
            "CREATE VIEW spine.v_ev_impl AS SELECT x AS stealth_row FROM spine.events e, unnest(ARRAY[e]) AS x;",
            "CREATE VIEW spine.v_ev_unaliased AS SELECT unnest AS stealth_row FROM spine.events e, unnest(ARRAY[e]);",
            "CREATE VIEW spine.v_ev_qual_srf AS SELECT x AS stealth_row FROM spine.events e, pg_catalog.unnest(ARRAY[e]) AS x;",
            "CREATE VIEW spine.v_ev_ord_srf AS SELECT f.x AS stealth_row FROM spine.events e, unnest(ARRAY[e]) WITH ORDINALITY AS f(x, ord);",
            "CREATE VIEW spine.v_ev_cjoin_u AS SELECT x AS stealth_row FROM spine.events e CROSS JOIN LATERAL unnest(ARRAY[e]) AS x;",
            "CREATE VIEW spine.v_ev_join_u AS SELECT x AS stealth_row FROM spine.events e JOIN unnest(ARRAY[e]) AS x ON true;",
            "CREATE VIEW spine.v_ev_rows AS SELECT x AS stealth_row FROM spine.events e, ROWS FROM (unnest(ARRAY[e])) AS f(x);",
            "CREATE VIEW spine.v_ev_rows_unaliased AS SELECT unnest AS stealth_row FROM spine.events e, ROWS FROM (unnest(ARRAY[e]));",
            "CREATE SCHEMA s CREATE VIEW s.v_ev AS SELECT x AS bag FROM spine.events e, unnest(ARRAY[e]) AS x;",
        ]
        for sql in r4_p0_2_pocs:
            v = audit_migration_sql(sql, filename="0157_r4_p0_2.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R4 P0-2] missed: {sql!r} -> {v}")

        # ── [P0-3] PG18 postfix field-style function call (`e.pass_row`) on polymorphic/generic UDF ──
        r4_p0_3_pocs = [
            "CREATE FUNCTION public.pass_row(x anyelement) RETURNS anyelement LANGUAGE sql IMMUTABLE AS $$ SELECT x $$; CREATE VIEW spine.v_ev_postfix AS SELECT e.pass_row AS bag FROM spine.events e;",
            "CREATE FUNCTION public.pass_compat(x anycompatible) RETURNS anycompatible LANGUAGE sql IMMUTABLE AS $$ SELECT x $$; CREATE VIEW spine.v_ev_compat AS SELECT e.pass_compat AS bag FROM spine.events e;",
            "CREATE FUNCTION public.pass_rec(x anyelement) RETURNS record LANGUAGE sql IMMUTABLE AS $$ SELECT x $$; CREATE VIEW spine.v_ev_rec AS SELECT e.pass_rec AS bag FROM spine.events e;",
            "CREATE FUNCTION public.pass_set(x anyelement) RETURNS SETOF anyelement LANGUAGE sql IMMUTABLE AS $$ SELECT x $$; CREATE VIEW spine.v_ev_set AS SELECT public.pass_set(e) AS bag FROM spine.events e;",
            "CREATE FUNCTION public.pass_out(IN a anyelement, OUT b anyelement) LANGUAGE sql IMMUTABLE AS $$ SELECT a $$; CREATE VIEW spine.v_ev_out AS SELECT e.pass_out AS bag FROM spine.events e;",
        ]
        for sql in r4_p0_3_pocs:
            v = audit_migration_sql(sql, filename="0157_r4_p0_3.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R4 P0-3] missed: {sql!r} -> {v}")

        # ── [P0-4] `pg_catalog` DDL guard via `ONLY (pg_catalog.<rel>)` ──
        r4_p0_4_pocs = [
            "ALTER TABLE ONLY (pg_catalog.pg_class) ADD COLUMN stealth int;",
            "ALTER TABLE ONLY ((pg_catalog.pg_class)) ADD COLUMN stealth int;",
            'ALTER TABLE ONLY ("pg_catalog".pg_class) ADD COLUMN stealth int;',
            "TRUNCATE TABLE ONLY (pg_catalog.pg_class);",
            "TRUNCATE ONLY (pg_catalog.pg_class);",
            "LOCK TABLE ONLY (pg_catalog.pg_class) IN ACCESS EXCLUSIVE MODE;",
            "REINDEX TABLE pg_catalog.pg_class;",
            "CLUSTER pg_catalog.pg_class USING pg_class_oid_index;",
            "VACUUM (FULL) pg_catalog.pg_class;",
            "COMMENT ON TABLE ONLY (pg_catalog.pg_class) IS 'x';",
        ]
        for sql in r4_p0_4_pocs:
            v = audit_migration_sql(sql, filename="0157_r4_p0_4.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R4 P0-4] missed: {sql!r} -> {v}")

        # ── [P1-1] Invariant B constant-folding gaps, JSON/SRF/unnest/generate_series, & Armenian confusables ──
        r4_p1_1_b_pocs = [
            # `_eval_const_bool`: IS [NOT] DISTINCT FROM, ~ / ~* / !~ / !~*, SIMILAR TO, ANY/SOME/ALL
            "SELECT CASE WHEN 1 IS DISTINCT FROM 2 THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN NULL IS NOT DISTINCT FROM NULL THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'abc' ~ '^a.c$' THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'ABC' ~* '^a.c$' THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'xyz' !~ '^a' THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'XYZ' !~* '^a' THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'abc' SIMILAR TO '(a|b)%c' THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'xyz' NOT SIMILAR TO 'a%' THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 1 = ANY(ARRAY[1, 2]) THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 1 = SOME(ARRAY[2, 1]) THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 1 <> ALL(ARRAY[2, 3]) THEN 'po' ELSE 'xx' END || 'int';",
            "SELECT CASE WHEN 'abc' LIKE ANY(ARRAY['z%', 'a%']) THEN 'po' ELSE 'xx' END || 'int';",
            # Constant JSON SRFs (`jsonb_array_elements_text`, `json_array_elements_text`, `jsonb_each_text`, `json_each_text`)
            'SELECT string_agg(v, \'\') FROM jsonb_array_elements_text(\'["po","int"]\'::jsonb) AS v;',
            'SELECT string_agg(value, \'\') FROM pg_catalog.json_array_elements_text(\'["po","int"]\'::json);',
            'SELECT string_agg(value, \'\' ORDER BY key) FROM jsonb_each_text(\'{"b":"int","a":"po"}\'::jsonb);',
            'SELECT string_agg(value, \'\' ORDER BY key) FROM pg_catalog.json_each_text(\'{"2":"int","1":"po"}\'::json);',
            # JSONB mutators (`jsonb_set`, `jsonb_set_lax`, `jsonb_insert`, `to_jsonb`, `-`, `#-`)
            'SELECT jsonb_set(\'{"a":"xx"}\'::jsonb, \'{a}\', \'"po"\'::jsonb) ->> \'a\' || \'int\';',
            'SELECT pg_catalog.jsonb_set(\'{"a":"xx"}\'::jsonb, ARRAY[\'a\'], to_jsonb(\'po\'::text)) ->> \'a\' || \'int\';',
            'SELECT jsonb_set_lax(\'{"a":"po","b":"X"}\'::jsonb, \'{b}\', NULL, true, \'delete_key\') ->> \'a\' || \'int\';',
            'SELECT jsonb_insert(\'{"a":"po"}\'::jsonb, \'{b}\', \'"int"\'::jsonb) ->> \'a\' || jsonb_insert(\'{"a":"po"}\'::jsonb, \'{b}\', \'"int"\'::jsonb) ->> \'b\';',
            'SELECT string_agg(v, \'\') FROM jsonb_array_elements_text(\'["X","po","int"]\'::jsonb - 0) AS v;',
            'SELECT string_agg(value, \'\' ORDER BY key) FROM jsonb_each_text(\'{"a":"po","z":"X","b":"int"}\'::jsonb - \'z\');',
            'SELECT string_agg(value, \'\' ORDER BY key) FROM jsonb_each_text(\'{"a":"po","z":"X","y":"Y","b":"int"}\'::jsonb - ARRAY[\'z\', \'y\']);',
            'SELECT string_agg(v, \'\') FROM jsonb_array_elements_text((\'{"arr":["X","po","int"]}\'::jsonb #- \'{arr,0}\'::text[]) -> \'arr\') AS v;',
            # `generate_series` & multi-arg `unnest`
            "SELECT string_agg(substr('point', g, 1), '' ORDER BY g) FROM generate_series(1, 5) AS g;",
            "SELECT string_agg(substr('point', g, 1), '' ORDER BY g) FROM pg_catalog.generate_series(1, 5, 1) AS g;",
            "SELECT a || b FROM unnest(ARRAY['po'], ARRAY['int']) AS t(a, b);",
            "SELECT string_agg(coalesce(a, '') || coalesce(b, ''), '') FROM pg_catalog.unnest(ARRAY['p', 'i'], ARRAY['o', 'n', 't']) AS t(a, b);",
            # Armenian confusables `հ` (\u0570->h), `ո` (\u0578->n), `ց` (\u0581->g)
            "SELECT 'ge\u0585\u0570as\u0570';",
            "SELECT 'poi\u0578t';",
            "SELECT '\u0581ps';",
        ]
        for sql in r4_p1_1_b_pocs:
            v = audit_migration_sql(sql, filename="0157_r4_p1_1b.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R4 P1-1 B] missed: {sql!r} -> {v}")

        r4_p1_1_a_pocs = [
            'CREATE TABLE spine.t (id int, "geo\u0570ash" text);',
            'CREATE TABLE spine.t (id int, "poi\u0578t" text);',
            'CREATE TABLE spine.t (id int, "\u0581ps" text);',
        ]
        for sql in r4_p1_1_a_pocs:
            v = audit_migration_sql(sql, filename="0157_r4_p1_1a.sql")
            self.assertTrue(any("[Invariant A]" in m for m in v), f"[R4 P1-1 A] missed: {sql!r} -> {v}")

    def test_local_attacker_r5_srf_after_on_grouped_from_and_jsonb_func_aliases(self):
        # ── [P0-1] Comma-separated SRFs after `JOIN ... ON <cond>` & double-parenthesized SRFs in `FROM` ──
        r5_p0_1_pocs = [
            "CREATE VIEW spine.v_on_srf1 AS SELECT x AS bag FROM spine.cards c JOIN spine.events e ON c.id IS NOT NULL, unnest(ARRAY[e]) AS x;",
            "CREATE VIEW spine.v_on_srf2 AS SELECT f.x AS bag FROM spine.cards c JOIN spine.events e ON true, LATERAL unnest(ARRAY[e]) AS f(x);",
            "CREATE VIEW spine.v_on_srf3 AS SELECT x AS bag FROM spine.cards c JOIN spine.events e ON true, pg_catalog.unnest(ARRAY[e]) AS x;",
            "CREATE VIEW spine.v_on_srf4 AS SELECT x AS bag FROM spine.cards c FULL OUTER JOIN spine.events e ON c.id = e.id, unnest(ARRAY[e]) AS x;",
            "CREATE VIEW spine.v_grp_srf1 AS SELECT x AS bag FROM spine.events e, ((unnest(ARRAY[e]) AS x CROSS JOIN spine.cards c));",
            "CREATE VIEW spine.v_grp_srf2 AS SELECT x AS bag FROM spine.events e CROSS JOIN ((unnest(ARRAY[e]) AS x CROSS JOIN spine.cards c));",
            "CREATE VIEW spine.v_grp_srf3 AS SELECT x AS bag FROM spine.cards c JOIN spine.events e ON true, ((unnest(ARRAY[e]) AS x CROSS JOIN spine.cards c2));",
            "CREATE VIEW spine.v_cte_on_srf AS WITH q AS (SELECT x AS bag FROM spine.cards c JOIN spine.events e ON true, unnest(ARRAY[e]) AS x) SELECT q.bag FROM q;",
        ]
        for sql in r5_p0_1_pocs:
            v = audit_migration_sql(sql, filename="0157_r5_p0_1.sql")
            self.assertTrue(any("[Invariant C]" in m for m in v), f"[R5 P0-1] missed: {sql!r} -> {v}")

        # ── [P1-1] Functional JSONB builder/mutator aliases (`jsonb_object`, `jsonb_strip_nulls`, `jsonb_concat`, `jsonb_delete`, `jsonb_delete_path`) ──
        r5_p1_1_pocs = [
            "SELECT jsonb_object(ARRAY['a', 'po']) ->> 'a' || 'int';",
            "SELECT pg_catalog.jsonb_object(ARRAY['a'], ARRAY['po']) ->> 'a' || 'int';",
            "SELECT json_object(ARRAY['a', 'po', 'b', 'int']) ->> 'a' || json_object(ARRAY['a', 'po', 'b', 'int']) ->> 'b';",
            'SELECT string_agg(value, \'\' ORDER BY key) FROM jsonb_each_text(jsonb_strip_nulls(\'{"a":"po","x":null,"b":"int"}\'::jsonb));',
            'SELECT string_agg(value, \'\' ORDER BY key) FROM json_each_text(pg_catalog.json_strip_nulls(\'{"a":"po","x":null,"b":"int"}\'::json));',
            'SELECT string_agg(v, \'\') FROM jsonb_array_elements_text(jsonb_strip_nulls(\'["po",null,"int"]\'::jsonb, true)) AS v;',
            'SELECT pg_catalog.jsonb_concat(\'{"a":"po"}\'::jsonb, \'{"b":"int"}\'::jsonb) ->> \'a\' || jsonb_concat(\'{"a":"po"}\'::jsonb, \'{"b":"int"}\'::jsonb) ->> \'b\';',
            'SELECT string_agg(value, \'\' ORDER BY key) FROM jsonb_each_text(jsonb_delete(\'{"a":"po","z":"X","b":"int"}\'::jsonb, \'z\'));',
            'SELECT string_agg(v, \'\') FROM jsonb_array_elements_text(pg_catalog.jsonb_delete(\'["X","po","int"]\'::jsonb, 0)) AS v;',
            'SELECT string_agg(value, \'\' ORDER BY key) FROM jsonb_each_text(jsonb_delete(\'{"a":"po","z":"X","y":"Y","b":"int"}\'::jsonb, ARRAY[\'z\', \'y\']));',
            'SELECT string_agg(v, \'\') FROM jsonb_array_elements_text(pg_catalog.jsonb_delete_path(\'{"arr":["X","po","int"]}\'::jsonb, \'{arr,0}\'::text[]) -> \'arr\') AS v;',
        ]
        for sql in r5_p1_1_pocs:
            v = audit_migration_sql(sql, filename="0157_r5_p1_1.sql")
            self.assertTrue(any("[Invariant B]" in m for m in v), f"[R5 P1-1] missed: {sql!r} -> {v}")


if __name__ == "__main__":
    unittest.main()
