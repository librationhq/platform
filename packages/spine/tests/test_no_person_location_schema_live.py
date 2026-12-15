# LIVE PG18 CLOSED-POSITIVE PERSON-LOCATION SCHEMA AUDIT (3_Engineering.md §7).
#
# Promise (§7): "Libration is not an emergency-number replacement, a dispatch
# or evidence system, a public feed, mass notification or surveillance: it
# senses conditions, never identity ... a test that the schema holds no place
# for a person's location."
#
# ARCHITECTURE — CLOSED-POSITIVE CATALOG INVARIANTS (NOT AN OPEN DENYLIST):
# Instead of chasing arbitrary PostgreSQL indirection syntax in static SQL
# text, this module queries PostgreSQL 18's own system catalogs directly
# against the live migrated database and enforces two closed-positive laws:
#
#   1. ZERO UNALLOWLISTED INDIRECTION PRIMITIVES & SYSTEM-SCHEMA TAMPERING:
#      - Zero post-initdb (`oid >= 16384`) user objects in `pg_catalog` or
#        `information_schema` across relations, types, procs, operators, rules,
#        opclasses/opfamilies, conversions, collations, and text-search objects.
#      - Zero non-pg_catalog or post-initdb custom operators (`pg_operator`),
#        custom casts (`pg_cast`), non-view-SELECT rules (`pg_rewrite`), custom
#        aggregates/windows or non-SQL/PLpgSQL procs (`pg_proc`/`pg_aggregate`,
#        excluding allowlisted extension-owned functions), custom opclasses/
#        opfamilies, languages, transforms, conversions, collations, text-search
#        objects, access methods, custom base/shell types, foreign data
#        wrappers/servers/tables, logical replication publications/subscriptions,
#        unallowlisted event triggers (`pg_event_trigger`), or unallowlisted
#        extensions (`pg_extension`, pinned by `(extname, nspname)`).
#
#   2. CLOSED SCHEMA, FAIL-CLOSED TYPE GRAPH, JSONB ALLOWLIST, & DDL AUDIT:
#      - Non-system schemas are closed to the exact five schemas created by
#        migrations 0001..0155 plus `public`.
#      - The `pg_type` graph loads ALL non-toast/non-temp types (including
#        `pg_catalog` and `information_schema`) and ALL relation composite
#        attributes (`relkind IN ('r','p','v','m','f','c')` across all schemas)
#        so table/view row-types (`spine.intake_overflow`, `pg_stat_activity`),
#        arrays, domains, ranges/multiranges, and composites unwrap transitively
#        and fail CLOSED on any unresolved type OID.
#      - Every table, partitioned table, partition key/bound, view, matview,
#        sequence, composite type, domain (name, base type, DEFAULT, CHECK),
#        enum label, column, default/generated expr, constraint, index,
#        extended statistics object, RLS policy, trigger, and function (header,
#        proconfig, and body) is lexed by one single-pass PostgreSQL SQL
#        tokenizer supporting `--`, nested `/* */`, `$tag$...$tag$`, `'...'`,
#        `E'...'` (hex/unicode/octal/quote escapes), `U&'...'`/`U&"..."`
#        (including `UESCAPE`), and `"..."`.
#      - Every `json`/`jsonb`-bearing column across non-system relations must
#        appear in `ALLOWED_JSON_COLUMNS` derived from migrations 0001..0155.
#
# DISCLOSED LIMITS (stated plainly so this test is never over-claimed):
#   - This guards the live PostgreSQL catalog (schema, types, DDL expressions,
#     functions, policies, triggers, and indirection primitives). It does not
#     inspect runtime row values inserted into already-allowlisted `jsonb`
#     columns; runtime payload bounds belong to the application/payload layer.
#   - Legitimate campus-facility vocabulary (`campus`, `zone`, `scope_zone`,
#     `building`) and cryptographic MAC columns (`handle_mac`, `code_mac`)
#     describe facilities or HMAC digests, never a person's location.
from __future__ import annotations

from dataclasses import dataclass
import pathlib
import re
import sys
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402


# ── Closed-positive catalog allowlists (derived from db/migrations/0001..0155) ─

ALLOWED_SCHEMAS: frozenset[str] = frozenset({
    "console",      # 0015_console_read_path.sql
    "graph",        # 0031_the_graph_release.sql
    "intake_meta",  # 0004_intake_and_cures.sql
    "public",       # PostgreSQL default schema (hosts pgcrypto functions)
    "spine",        # 0001_tenants_and_rls.sql
})

ALLOWED_EXTENSIONS: frozenset[tuple[str, str]] = frozenset({
    ("pgcrypto", "public"),     # 0092_the_seat_gets_a_witnessed_name.sql
    ("plpgsql", "pg_catalog"),  # PostgreSQL built-in procedural language
})

ALLOWED_EVENT_TRIGGERS: frozenset[tuple[str, str, str]] = frozenset({
    # 0035_the_ri_hardening_becomes_a_law.sql
    ("graph_ri_stays_always", "ddl_command_end", "spine.harden_graph_ri_on_ddl"),
})

#: Exact closed-positive set of PostgreSQL 18 `information_schema` base tables
#: (`relkind IN ('r','p','f')`) and their authentic initdb columns. Any added,
#: altered, or dropped column fails closed unconditionally (even when `oid < 16384`).
ALLOWED_INFO_SCHEMA_TABLES: dict[str, frozenset[str]] = {
    "sql_features": frozenset({
        "feature_id", "feature_name", "sub_feature_id", "sub_feature_name",
        "is_supported", "is_verified_by", "comments",
    }),
    "sql_implementation_info": frozenset({
        "implementation_info_id", "implementation_info_name",
        "integer_value", "character_value", "comments",
    }),
    "sql_parts": frozenset({
        "feature_id", "feature_name", "is_supported", "is_verified_by", "comments",
    }),
    "sql_sizing": frozenset({
        "sizing_id", "sizing_name", "supported_value", "comments",
    }),
}

#: Exact SQL-standard `AS LOCATOR` initdb column tokens on the two authentic
#: `information_schema` views that carry them (`parameters` and `routines`).
#: Any other forbidden term (including `latitude`, `geo`, `client_ip`, or any
#: string literal such as `'as_locator'`) in those views still fails closed.
ALLOWED_INFO_SCHEMA_VIEW_LOCATOR_TERMS: dict[tuple[str, str], frozenset[str]] = {
    ("information_schema", "parameters"): frozenset({"as_locator"}),
    ("information_schema", "routines"): frozenset({"as_locator", "result_cast_as_locator"}),
}

#: Exact finite `(proname, identity_args)` allowlist of authentic `pgcrypto`
#: C-language functions in `public` backed by `$libdir/pgcrypto` (PG18 1.3/1.4).
ALLOWED_PGCRYPTO_C_PROCS: frozenset[tuple[str, str]] = frozenset({
    ("armor", "bytea"),
    ("armor", "bytea, text[], text[]"),
    ("crypt", "text, text"),
    ("dearmor", "text"),
    ("decrypt", "bytea, bytea, text"),
    ("decrypt_iv", "bytea, bytea, bytea, text"),
    ("digest", "bytea, text"),
    ("digest", "text, text"),
    ("encrypt", "bytea, bytea, text"),
    ("encrypt_iv", "bytea, bytea, bytea, text"),
    ("fips_mode", ""),
    ("gen_random_bytes", "integer"),
    ("gen_random_uuid", ""),
    ("gen_salt", "text"),
    ("gen_salt", "text, integer"),
    ("hmac", "bytea, bytea, text"),
    ("hmac", "text, text, text"),
    ("pgp_armor_headers", "text, OUT key text, OUT value text"),
    ("pgp_key_id", "bytea"),
    ("pgp_pub_decrypt", "bytea, bytea"),
    ("pgp_pub_decrypt", "bytea, bytea, text"),
    ("pgp_pub_decrypt", "bytea, bytea, text, text"),
    ("pgp_pub_decrypt_bytea", "bytea, bytea"),
    ("pgp_pub_decrypt_bytea", "bytea, bytea, text"),
    ("pgp_pub_decrypt_bytea", "bytea, bytea, text, text"),
    ("pgp_pub_encrypt", "text, bytea"),
    ("pgp_pub_encrypt", "text, bytea, text"),
    ("pgp_pub_encrypt_bytea", "bytea, bytea"),
    ("pgp_pub_encrypt_bytea", "bytea, bytea, text"),
    ("pgp_sym_decrypt", "bytea, text"),
    ("pgp_sym_decrypt", "bytea, text, text"),
    ("pgp_sym_decrypt_bytea", "bytea, text"),
    ("pgp_sym_decrypt_bytea", "bytea, text, text"),
    ("pgp_sym_encrypt", "text, text"),
    ("pgp_sym_encrypt", "text, text, text"),
    ("pgp_sym_encrypt_bytea", "bytea, text"),
    ("pgp_sym_encrypt_bytea", "bytea, text, text"),
})

#: Exact two authentic PG18 functions whose `prorettype` is `record` because
#: they declare typed `OUT` parameters (all `IN`/`OUT` argument types are still
#: transitively unwrapped and audited).
ALLOWED_RECORD_RETURNING_FUNCS: frozenset[tuple[str, str, str]] = frozenset({
    ("public", "pgp_armor_headers", "text, OUT key text, OUT value text"),
    ("information_schema", "_pg_expandarray", "anyarray, OUT x anyelement, OUT n integer"),
})

#: Closed-positive allowlist of permitted GUC names in `pg_proc.proconfig` and
#: `pg_db_role_setting.setconfig` (derived from db/migrations/0001..0156).
#: Any custom GUC (such as `app.*`) or unlisted GUC fails closed.
ALLOWED_CATALOG_GUCS: frozenset[str] = frozenset({
    "search_path",
})

#: Allowed schema tokens inside `SET search_path` GUC values.
ALLOWED_SEARCH_PATH_SCHEMAS: frozenset[str] = ALLOWED_SCHEMAS | frozenset({
    "pg_catalog", "pg_temp", "$user",
})

#: GUC keys that alter SQL string/escaping, system-catalog modification, or
#: library-loading semantics and must never appear in `pg_proc.proconfig`,
#: `pg_db_role_setting.setconfig`, or SQL bodies.
FORBIDDEN_LEXER_GUCS: frozenset[str] = frozenset({
    "standard_conforming_strings",
    "backslash_quote",
    "escape_string_warning",
    "allow_system_table_mods",
    "local_preload_libraries",
    "session_preload_libraries",
    "shared_preload_libraries",
    "dynamic_library_path",
})

#: Substrings forbidden inside `shared_preload_libraries` session config.
_FORBIDDEN_PRELOAD_LIB_RE = re.compile(
    r"(?:postgis|earthdistance|cube|h3|geo|spatial|ip4r|pg_sphere|mobilitydb|location)",
    re.IGNORECASE,
)

#: Closed-positive ASCII identifier policy for all user-schema catalog objects.
_ASCII_USER_IDENT_RE = re.compile(r"^[a-z0-9_]+$")

#: Exact closed-positive set of `(schema, relation, column)` triples carrying
#: `json` or `jsonb` (directly or wrapped) across migrations 0001..0155.
ALLOWED_JSON_COLUMNS: frozenset[tuple[str, str, str]] = frozenset({
    # Views (7)
    ("console", "card_evidence", "claim"),                           # 0124
    ("graph", "edge_expansion", "rule"),                             # 0052
    ("graph", "edges", "attrs"),                                     # 0033
    ("graph", "edges", "provenance"),                                # 0033
    ("graph", "nodes", "attrs"),                                     # 0031
    ("graph", "nodes", "provenance"),                                # 0031
    ("graph", "releases", "compiled_from"),                          # 0039
    # Sequestered short-clock intake metadata table (1)
    ("intake_meta", "report_meta", "device_meta"),                   # 0004
    # Core spine tables (49)
    ("spine", "ai_prose", "prose"),                                  # 0124
    ("spine", "ai_runs", "input_refs"),                              # 0004
    ("spine", "ai_runs", "output"),                                  # 0004
    ("spine", "ai_runs", "source_refs"),                             # 0004
    ("spine", "appeals", "concerns"),                                # 0004
    ("spine", "approval_tokens", "policy"),                          # 0006
    ("spine", "approvals", "artifact"),                              # 0006
    ("spine", "assertion_ratifications", "assertion_refs"),          # 0007
    ("spine", "coherence_tasks", "conflicting_notice_refs"),         # 0007
    ("spine", "emergency_handoff_artifacts", "artifact_snapshot"),   # 0127
    ("spine", "emergency_handoff_artifacts", "ratification_proof"),  # 0127
    ("spine", "emergency_handoff_artifacts", "request_snapshot"),    # 0127
    ("spine", "emergency_handoff_attempts", "lookup_observations"),  # 0127
    ("spine", "emergency_handoff_attempts", "receipt_snapshot"),     # 0127
    ("spine", "emergency_handoff_attempts", "request_snapshot"),     # 0127
    ("spine", "emergency_handoff_attempts", "transition_snapshot"),  # 0127
    ("spine", "emergency_handoff_outbox", "pinned_epoch"),           # 0127
    ("spine", "emergency_handoff_outbox", "transition_snapshot"),    # 0127
    ("spine", "emergency_handoff_permits", "authorization_epoch"),   # 0127
    ("spine", "emergency_handoff_permits", "transition_snapshot"),   # 0127
    ("spine", "emergency_handoff_revocations", "request_snapshot"),  # 0127
    ("spine", "emergency_handoff_settings", "settings"),             # 0127
    ("spine", "emergency_handoffs", "claim_request"),                # 0127
    ("spine", "emergency_handoffs", "claim_requests"),               # 0127
    ("spine", "emergency_handoffs", "predecessor"),                  # 0127
    ("spine", "emergency_handoffs", "transition_snapshot"),          # 0127
    ("spine", "event_staging", "payload"),                           # 0002
    ("spine", "events", "payload"),                                  # 0002
    ("spine", "graph_edges", "attrs"),                               # 0031
    ("spine", "graph_edges", "provenance"),                          # 0031
    ("spine", "graph_nodes", "attrs"),                               # 0031
    ("spine", "graph_nodes", "provenance"),                          # 0031
    ("spine", "graph_releases", "compiled_from"),                    # 0031
    ("spine", "impact_deltas", "delta"),                             # 0007
    ("spine", "impact_snapshots", "inclusion_traces"),               # 0006
    ("spine", "impact_snapshots", "threshold_versions"),             # 0006
    ("spine", "intake_overflow", "payload"),                         # 0004
    ("spine", "legal_holds", "scope"),                               # 0007
    ("spine", "legal_holds", "two_person_review"),                   # 0007
    ("spine", "notices", "template_slots"),                          # 0103
    ("spine", "ontology_types", "meta"),                             # 0005
    ("spine", "outbox", "claimed_epoch"),                            # 0002
    ("spine", "outbox", "payload_ref"),                              # 0002
    ("spine", "pipeline_claims", "claim"),                           # 0004
    ("spine", "provider_health", "outcomes"),                        # 0066
    ("spine", "reports", "provenance"),                              # 0004
    ("spine", "routing_records", "rule_path"),                       # 0004
    ("spine", "send_policy", "value"),                               # 0067
    ("spine", "staging_quarantine", "staging_row"),                  # 0002
})

FORBIDDEN_COLUMN_TYPES: frozenset[str] = frozenset({
    "point", "line", "lseg", "box", "path", "polygon", "circle",
    "geometry", "geography", "box2d", "box3d", "topogeometry", "raster",
    "earth", "cube", "h3index",
    "inet", "cidr", "macaddr", "macaddr8",
})

_JSON_LEAF_TYPES: frozenset[str] = frozenset({"json", "jsonb"})
_UNRESOLVED_NS = "<unresolved>"

FORBIDDEN_SINGLE_SEGMENTS: frozenset[str] = frozenset({
    "lat", "lats", "latitude", "latitudes",
    "lon", "lons", "lng", "lngs", "longitude", "longitudes",
    "latlon", "latlng", "lonlat", "lnglat",
    "coord", "coords", "coordinate", "coordinates",
    "geocoord", "geocoords", "geopoint", "geopoints",
    "geohash", "geohashes", "geofence", "geofences", "geofencing", "geofenced",
    "geolocation", "geolocate", "geolocated", "geoloc", "geolocator",
    "geojson", "geoip", "geoiplookup", "geotag", "geotagged", "geotagging",
    "geo", "spatial", "postgis", "srid", "wkt", "wkb", "ewkt", "ewkb",
    "mgrs", "ecef", "nmea", "utm", "pluscode", "what3words", "quadkey",
    "bbox", "boundingbox", "altitude", "azimuth", "heading", "bearing",
    "waypoint", "waypoints", "trajectory", "trajectories",
    "breadcrumb", "breadcrumbs",
    "gps", "gnss", "glonass", "galileo", "beidou", "rtk",
    "hdop", "vdop", "pdop",
    "wifi", "wlan", "bssid", "ssid", "ble", "bluetooth",
    "ibeacon", "eddystone", "beacon", "beacons", "uwb", "rfid", "nfc",
    "cellid", "celltower", "celltowers", "imei", "imsi", "iccid", "meid",
    "rssi", "rsrp", "rsrq", "earfcn",
    "triangulate", "triangulation", "trilateration",
    "ipaddr", "ipaddress", "ipv4", "ipv6", "macaddr", "macaddress", "macaddr8",
    "inet", "cidr", "polygon", "circle", "lseg",
    "geometry", "geography", "box2d", "box3d", "topogeometry", "h3index",
    "maxmind", "exif", "whereabouts", "checkin", "checkins", "telemetry",
    "location", "locations", "locator", "locators",
})

FORBIDDEN_COMPOUND_RE = re.compile(
    r"(?:"
    r"(?:^|_)(?:wi_fi|geo_hash|geo_fence|geo_fencing|geo_loc|geo_location|"
    r"geo_point|geo_coord|geo_coords|geo_ip|geo_json|geo_tag|check_in|check_ins|"
    r"plus_code|bounding_box|cell_id|cell_tower|cell_towers|cell_site|cell_sector|"
    r"tower_id|mac_addr|mac_address|ip_addr|ip_address|lat_lon|lat_lng|lon_lat|lng_lat|"
    r"h_?3_index|h_?3_cell|h_?3_token|s_?2_cell|s_?2_index|s_?2_token|"
    r"ipv_?[46]|what_?3_?words|box_?[23]_?d|"
    r"street_address|home_address|postal_code|zip_code)(?:_|$)"
    r"|(?:^|_)(?:client|remote|source|src|user|person|member|reporter|sender|"
    r"caller|visitor|device|origin|peer|request)_ip(?:_|$)"
    r"|(?:^|_)ip_(?:geo|country|city|region|coords?)(?:_|$)"
    r"|(?:^|_)(?:device|hardware|hw|wifi|ble|bt|client|user|person|station|ap)_mac(?:_|$)"
    r"|(?:^|_)(?:person|user|member|reporter|device|live|gps|geo|movement|presence)"
    r"_track(?:er|ing|ed|s)?(?:_|$)"
    r"|(?:^|_)track(?:er|ing)_(?:person|user|member|reporter|device|gps|geo|"
    r"position|point|ping|history|log|events?)(?:_|$)"
    r"|(?:^|_)(?:person|user|member|reporter|device|gps|geo|current|last|live|known)"
    r"_(?:pos|position|positions|presence|proximity|movement|movements|trail|"
    r"ping|pings|distance|radius|speed|velocity)(?:_|$)"
    r"|(?:^|_)(?:st_makepoint|st_point|st_setsrid|st_geomfromtext|st_geomfromewkt|"
    r"st_geomfromgeojson|st_geogfromtext|st_dwithin|st_distance|st_within|"
    r"st_contains|st_intersects|ll_to_earth|earth_distance|earth_box|"
    r"inet_client_addr|inet_client_port|inet_server_addr|inet_server_port|"
    r"client_addr|client_hostname|client_port|"
    r"pg_stat_activity|pg_stat_get_activity|pg_stat_replication|"
    r"pg_stat_get_wal_senders|pg_stat_get_backend_client_port|"
    r"pg_stat_get_backend_client_addr|"
    r"pg_stat_wal_receiver|pg_stat_get_wal_receiver|sender_host|sender_port|"
    r"standard_conforming_strings|backslash_quote|escape_string_warning|"
    r"allow_system_table_mods|"
    r"local_preload_libraries|session_preload_libraries|shared_preload_libraries|dynamic_library_path)(?:_|$)"
    r")",
    re.IGNORECASE,
)

_DOLLAR_TAG_RE = re.compile(r"\$(?:[A-Za-z_\x80-\U0010ffff][A-Za-z0-9_\x80-\U0010ffff]*)?\$")
_HEX12_RE = re.compile(r"[0-9A-Fa-f]{1,2}")
_HEX2_RE = re.compile(r"[0-9A-Fa-f]{2}")
_HEX_UNBOUNDED_RE = re.compile(r"[0-9A-Fa-f]+")
_LEADING_ZEROS_RE = re.compile(r"^0+")
_HEX4_RE = re.compile(r"[0-9A-Fa-f]{4}")
_HEX6_RE = re.compile(r"[0-9A-Fa-f]{6}")
_HEX8_RE = re.compile(r"[0-9A-Fa-f]{8}")
_OCT13_RE = re.compile(r"[0-7]{1,3}")
_TRAILING_DIGITS_RE = re.compile(r"[0-9]+$")
_EDGE_WS_RE = re.compile(r"^\s+|\s+$")
_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")


# ── Unified single-pass PostgreSQL SQL tokenizer & term/type helpers ─────────

def _safe_chr(codepoint: int) -> str:
    if 0 <= codepoint <= 0x10FFFF and not (0xD800 <= codepoint <= 0xDFFF):
        return chr(codepoint)
    return ""


class _UnicodeDecoderBuf:
    """Accumulate decoded text while combining adjacent UTF-16 surrogate pairs
    (`0xD800..0xDBFF` + `0xDC00..0xDFFF`) across ALL escape flavors (`\\uXXXX`,
    `\\UXXXXXXXX`, `\\+XXXXXX`, `\\u{...}`) and across newline continuations."""

    def __init__(self) -> None:
        self._out: list[str] = []
        self._hi: int | None = None

    def append_text(self, text: str) -> None:
        self._hi = None
        if text:
            self._out.append(text)

    def append_codepoint(self, cp: int) -> None:
        if self._hi is not None:
            if 0xDC00 <= cp <= 0xDFFF:
                self._out.append(chr(0x10000 + ((self._hi - 0xD800) << 10) + (cp - 0xDC00)))
                self._hi = None
                return
            self._hi = None
        if 0xD800 <= cp <= 0xDBFF:
            self._hi = cp
            return
        self._out.append(_safe_chr(cp))

    def finish(self) -> str:
        self._hi = None
        return "".join(self._out)


def _decode_e_string_parts(parts: list[str]) -> str:
    """Decode PostgreSQL C-style `E'...'` escape sequences across newline-
    continued fragments, accumulating contiguous `\\xXX` and octal `\\OOO` byte
    runs into UTF-8 and combining UTF-16 surrogate pairs across `\\u` and `\\U`
    escapes (including across newline continuations)."""
    buf = _UnicodeDecoderBuf()
    pending_bytes = bytearray()
    simple = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}

    def _flush_bytes() -> None:
        if pending_bytes:
            buf.append_text(pending_bytes.decode("utf-8", errors="replace"))
            pending_bytes.clear()

    for raw in parts:
        i, n = 0, len(raw)
        while i < n:
            ch = raw[i]
            if ch == "'" and i + 1 < n and raw[i + 1] == "'":
                _flush_bytes()
                buf.append_text("'")
                i += 2
            elif ch == "\\" and i + 1 < n:
                nxt = raw[i + 1]
                if nxt in simple:
                    _flush_bytes()
                    buf.append_text(simple[nxt])
                    i += 2
                elif nxt == "x":
                    m = _HEX12_RE.match(raw, i + 2)
                    if m:
                        buf._hi = None
                        pending_bytes.append(int(m.group(0), 16) & 0xFF)
                        i = m.end()
                    else:
                        _flush_bytes()
                        buf.append_text("x")
                        i += 2
                elif nxt == "u" and _HEX4_RE.fullmatch(raw[i + 2:i + 6]):
                    _flush_bytes()
                    buf.append_codepoint(int(raw[i + 2:i + 6], 16))
                    i += 6
                elif nxt == "U" and _HEX8_RE.fullmatch(raw[i + 2:i + 10]):
                    _flush_bytes()
                    buf.append_codepoint(int(raw[i + 2:i + 10], 16))
                    i += 10
                elif nxt in "01234567":
                    m = _OCT13_RE.match(raw, i + 1)
                    assert m is not None
                    buf._hi = None
                    pending_bytes.append(int(m.group(0), 8) & 0xFF)
                    i = m.end()
                else:
                    _flush_bytes()
                    buf.append_text(nxt)
                    i += 2
            else:
                _flush_bytes()
                buf.append_text(ch)
                i += 1
    _flush_bytes()
    return buf.finish()


def _decode_e_string(raw: str) -> str:
    """Decode PostgreSQL C-style `E'...'` escape sequences."""
    return _decode_e_string_parts([raw])


def _decode_json_unicode_escapes(raw: str) -> str:
    """Decode JSON and PG18 JSONPath escapes inside a SQL string literal:
    `\\uXXXX` and `\\u{X...}` (with arbitrary leading zeros and unified UTF-16
    surrogate pair combining across both forms), `\\xHH`, `\\b/\\f/\\n/\\r/\\t/\\v`,
    and PG18 `jsonpath_scan.l` fallback `\\<c>` -> `<c>`."""
    if "\\" not in raw:
        return raw
    buf = _UnicodeDecoderBuf()
    simple = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "v": "\v"}
    i, n = 0, len(raw)
    while i < n:
        if raw[i] == "\\" and i + 1 < n:
            nxt = raw[i + 1]
            if nxt == "u":
                if i + 2 < n and raw[i + 2] == "{":
                    m = _HEX_UNBOUNDED_RE.match(raw, i + 3)
                    if m and m.end() < n and raw[m.end()] == "}":
                        sig = _LEADING_ZEROS_RE.sub("", m.group(0)) or "0"
                        if len(sig) <= 6:
                            cp = int(sig, 16)
                            if cp <= 0x10FFFF:
                                buf.append_codepoint(cp)
                        i = m.end() + 1
                        continue
                if i + 6 <= n and _HEX4_RE.fullmatch(raw[i + 2:i + 6]):
                    buf.append_codepoint(int(raw[i + 2:i + 6], 16))
                    i += 6
                    continue
            if nxt == "x" and i + 4 <= n and _HEX2_RE.fullmatch(raw[i + 2:i + 4]):
                buf.append_text(_safe_chr(int(raw[i + 2:i + 4], 16)))
                i += 4
                continue
            if nxt in simple:
                buf.append_text(simple[nxt])
                i += 2
                continue
            buf.append_text(nxt)
            i += 2
            continue
        buf.append_text(raw[i])
        i += 1
    return buf.finish()


def _decode_u_escape(raw: str, esc: str = "\\") -> str:
    """Decode PostgreSQL `U&'...'` / `U&"..."` Unicode escapes (with optional
    UESCAPE), combining UTF-16 surrogate pairs across both `\\XXXX` and
    `\\+XXXXXX` escape forms."""
    buf = _UnicodeDecoderBuf()
    i, n = 0, len(raw)
    while i < n:
        if raw[i] == esc and i + 1 < n:
            if raw[i + 1] == esc:
                buf.append_text(esc)
                i += 2
            elif raw[i + 1] == "+" and _HEX6_RE.fullmatch(raw[i + 2:i + 8]):
                buf.append_codepoint(int(raw[i + 2:i + 8], 16))
                i += 8
            elif _HEX4_RE.fullmatch(raw[i + 1:i + 5]):
                buf.append_codepoint(int(raw[i + 1:i + 5], 16))
                i += 5
            else:
                buf.append_text(raw[i])
                i += 1
        else:
            buf.append_text(raw[i])
            i += 1
    return buf.finish()


def _find_line_end(sql: str, pos: int) -> int:
    """Return earliest index of `\\n` or `\\r` at or after `pos`, or `-1`."""
    nl = sql.find("\n", pos)
    cr = sql.find("\r", pos)
    if nl == -1:
        return cr
    if cr == -1:
        return nl
    return nl if nl < cr else cr


_PG_SQL_WS = (" ", "\t", "\n", "\r", "\f", "\v")


def _skip_ws_and_comments(sql: str, pos: int) -> tuple[int, bool]:
    """Advance past PG ASCII SQL whitespace, `--` comments, and nested `/* */`
    comments. Returns `(new_pos, saw_newline)`."""
    i, n = pos, len(sql)
    saw_nl = False
    while i < n:
        ch = sql[i]
        if ch in _PG_SQL_WS:
            if ch in ("\n", "\r"):
                saw_nl = True
            i += 1
        elif sql[i:i + 2] == "--":
            j = _find_line_end(sql, i + 2)
            if j == -1:
                return n, saw_nl
            saw_nl = True
            i = j + 1
        elif sql[i:i + 2] == "/*":
            depth, j = 1, i + 2
            while j < n and depth > 0:
                if sql[j:j + 2] == "/*":
                    depth += 1
                    j += 2
                elif sql[j:j + 2] == "*/":
                    depth -= 1
                    j += 2
                else:
                    if sql[j] in ("\n", "\r"):
                        saw_nl = True
                    j += 1
            i = j
        else:
            break
    return i, saw_nl


_INVALID_UESCAPE_TOKEN = "<invalid-uescape>"


def _read_sql_sconst(sql: str, pos: int) -> tuple[str | None, int]:
    """Parse any PostgreSQL `Sconst` literal (`'...'` with newline continuation,
    `E'...'` with continuation, `$tag$...$tag$`, or `U&'...'`) at `pos`.
    Returns `(decoded_value, end_pos)` or `(None, pos)` if none starts here."""
    n = len(sql)
    if pos >= n:
        return None, pos
    ch = sql[pos]
    if ch == "$":
        dm = _DOLLAR_TAG_RE.match(sql, pos)
        if dm:
            tag = dm.group(0)
            start = dm.end()
            end = sql.find(tag, start)
            if end == -1:
                return None, pos
            return sql[start:end], end + len(tag)
        return None, pos
    if ch in ("E", "e") and pos + 1 < n and sql[pos + 1] == "'":
        j = pos + 2
        raw_parts: list[str] = []
        while True:
            start = j
            closed = False
            while j < n:
                if sql[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        j += 2
                        continue
                    raw_parts.append(sql[start:j])
                    j += 1
                    closed = True
                    break
                j += 1
            if not closed:
                return None, pos
            nxt, saw_nl = _skip_ws_and_comments(sql, j)
            if saw_nl and nxt < n and sql[nxt] == "'":
                j = nxt + 1
                continue
            break
        return _decode_e_string_parts(raw_parts), j
    if sql[pos:pos + 2] in ("U&", "u&") and pos + 2 < n and sql[pos + 2] == "'":
        j = pos + 3
        chars: list[str] = []
        while True:
            closed = False
            while j < n:
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        chars.append("'")
                        j += 2
                        continue
                    j += 1
                    closed = True
                    break
                chars.append(sql[j])
                j += 1
            if not closed:
                return None, pos
            nxt, saw_nl = _skip_ws_and_comments(sql, j)
            if saw_nl and nxt < n and sql[nxt] == "'":
                j = nxt + 1
                continue
            break
        return _decode_u_escape("".join(chars), "\\"), j
    if ch == "'":
        j = pos + 1
        chars = []
        while True:
            closed = False
            while j < n:
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        chars.append("'")
                        j += 2
                        continue
                    j += 1
                    closed = True
                    break
                chars.append(sql[j])
                j += 1
            if not closed:
                return None, pos
            nxt, saw_nl = _skip_ws_and_comments(sql, j)
            if saw_nl and nxt < n and sql[nxt] == "'":
                j = nxt + 1
                continue
            break
        return "".join(chars), j
    return None, pos


def _match_uescape(sql: str, pos: int) -> tuple[str | None, int, bool]:
    """If `UESCAPE <Sconst>` follows optional whitespace/comments at `pos`,
    return `(escape_char, end_pos, is_invalid)`. Fails CLOSED (`is_invalid=True`)
    when `UESCAPE` is followed by an unparseable or non-1-character literal."""
    k, _ = _skip_ws_and_comments(sql, pos)
    if sql[k:k + 7].upper() != "UESCAPE":
        return None, pos, False
    after = k + 7
    if after < len(sql) and (sql[after].isalnum() or sql[after] == "_" or ord(sql[after]) >= 0x80):
        return None, pos, False
    spos, _ = _skip_ws_and_comments(sql, after)
    val, end_pos = _read_sql_sconst(sql, spos)
    if val is None or len(val) != 1:
        return None, end_pos, True
    return val, end_pos, False


def tokenize_pg_sql(sql: str) -> list[tuple[str, str]]:
    """Single-pass PostgreSQL SQL lexer returning `(kind, value)` tokens where
    `kind` is `'ident'`, `'quoted_ident'`, or `'string'`. Properly strips `--`
    and nested `/* */` comments, treats `$tag$...$tag$` as string literals, and
    decodes `'...'`, `E'...'`, `U&'...'`/`U&"..."`, and `"..."`."""
    tokens: list[tuple[str, str]] = []
    i, n = 0, len(sql)
    pending_nl = False

    def _emit_string(val: str) -> None:
        if pending_nl and tokens and tokens[-1][0] == "string":
            tokens[-1] = ("string", tokens[-1][1] + val)
        else:
            tokens.append(("string", val))

    while i < n:
        ch = sql[i]
        if ch in _PG_SQL_WS:
            if ch in ("\n", "\r"):
                pending_nl = True
            i += 1
            continue
        if sql[i:i + 2] == "--":
            j = _find_line_end(sql, i + 2)
            if j == -1:
                break
            pending_nl = True
            i = j + 1
            continue
        if sql[i:i + 2] == "/*":
            depth, j = 1, i + 2
            while j < n and depth > 0:
                if sql[j:j + 2] == "/*":
                    depth += 1
                    j += 2
                elif sql[j:j + 2] == "*/":
                    depth -= 1
                    j += 2
                else:
                    if sql[j] in ("\n", "\r"):
                        pending_nl = True
                    j += 1
            i = j
            continue
        if ch == "$":
            dm = _DOLLAR_TAG_RE.match(sql, i)
            if dm:
                tag = dm.group(0)
                start = dm.end()
                end = sql.find(tag, start)
                body = sql[start:] if end == -1 else sql[start:end]
                i = n if end == -1 else end + len(tag)
                _emit_string(body)
                pending_nl = False
                continue
        prev_ident = i > 0 and (sql[i - 1].isalnum() or sql[i - 1] == "_" or ord(sql[i - 1]) >= 0x80)
        if not prev_ident and sql[i:i + 2] in ("U&", "u&") and i + 2 < n and sql[i + 2] in ("'", '"'):
            q = sql[i + 2]
            j = i + 3
            chars: list[str] = []
            while True:
                while j < n:
                    if sql[j] == q:
                        if j + 1 < n and sql[j + 1] == q:
                            chars.append(q)
                            j += 2
                            continue
                        j += 1
                        break
                    chars.append(sql[j])
                    j += 1
                if q == "'":
                    nxt, saw_nl = _skip_ws_and_comments(sql, j)
                    if saw_nl and nxt < n and sql[nxt] == "'":
                        j = nxt + 1
                        continue
                break
            esc_found, j, invalid_uesc = _match_uescape(sql, j)
            if invalid_uesc:
                tokens.append(("invalid_uescape", _INVALID_UESCAPE_TOKEN))
            esc = esc_found if esc_found is not None else "\\"
            decoded = _decode_u_escape("".join(chars), esc)
            if q == "'":
                _emit_string(decoded)
            else:
                tokens.append(("quoted_ident", decoded))
            pending_nl = False
            i = j
            continue
        if not prev_ident and ch in ("E", "e") and i + 1 < n and sql[i + 1] == "'":
            j = i + 2
            raw_parts: list[str] = []
            while True:
                start = j
                while j < n:
                    if sql[j] == "\\" and j + 1 < n:
                        j += 2
                        continue
                    if sql[j] == "'":
                        if j + 1 < n and sql[j + 1] == "'":
                            j += 2
                            continue
                        raw_parts.append(sql[start:j])
                        j += 1
                        break
                    j += 1
                else:
                    raw_parts.append(sql[start:])
                    break
                nxt, saw_nl = _skip_ws_and_comments(sql, j)
                if saw_nl and nxt < n and sql[nxt] == "'":
                    j = nxt + 1
                    continue
                break
            _emit_string(_decode_e_string_parts(raw_parts))
            pending_nl = False
            i = j
            continue
        if ch == "'":
            j = i + 1
            chars = []
            while j < n:
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        chars.append("'")
                        j += 2
                        continue
                    j += 1
                    break
                chars.append(sql[j])
                j += 1
            _emit_string("".join(chars))
            pending_nl = False
            i = j
            continue
        if ch == '"':
            j = i + 1
            chars = []
            while j < n:
                if sql[j] == '"':
                    if j + 1 < n and sql[j + 1] == '"':
                        chars.append('"')
                        j += 2
                        continue
                    j += 1
                    break
                chars.append(sql[j])
                j += 1
            tokens.append(("quoted_ident", "".join(chars)))
            pending_nl = False
            i = j
            continue
        if ch.isalpha() or ch == "_" or ord(ch) >= 0x80:
            j = i + 1
            while j < n and (sql[j].isalnum() or sql[j] in ("_", "$") or ord(sql[j]) >= 0x80):
                j += 1
            tokens.append(("ident", sql[i:j]))
            pending_nl = False
            i = j
            continue
        pending_nl = False
        i += 1
    return tokens


_MAX_DYNAMIC_SQL_DEPTH = 8
_DYNAMIC_SQL_DEPTH_EXCEEDED = "<dynamic-sql-depth-exceeded>"
_DEFAULT_IGNORABLE_NON_CF: frozenset[int] = frozenset({
    0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5,
    0x180B, 0x180C, 0x180D, 0x180F, 0x3164, 0xFFA0,
})
_DROPPED_UNICODE_CATS: frozenset[str] = frozenset({"Cf", "Mn", "Mc", "Me", "Zl", "Zp"})
_ASCII_PRESERVED_WS: frozenset[str] = frozenset({" ", "\t", "\n", "\r"})

#: Common Cyrillic and Greek single-letter visual homoglyphs mapped to ASCII
#: Latin (preserving case so camelCase splitting remains intact).
_CONFUSABLE_MAP: dict[str, str] = {
    # Cyrillic
    "\u0430": "a", "\u0410": "A",
    "\u0432": "b", "\u0412": "B",
    "\u0441": "c", "\u0421": "C",
    "\u0435": "e", "\u0415": "E",
    "\u0451": "e", "\u0401": "E",
    "\u043d": "h", "\u041d": "H",
    "\u0456": "i", "\u0406": "I",
    "\u0458": "j", "\u0408": "J",
    "\u043a": "k", "\u041a": "K",
    "\u04cf": "l", "\u04c0": "L",
    "\u043c": "m", "\u041c": "M",
    "\u043e": "o", "\u041e": "O",
    "\u0440": "p", "\u0420": "P",
    "\u0455": "s", "\u0405": "S",
    "\u0442": "t", "\u0422": "T",
    "\u0443": "y", "\u0423": "Y",
    "\u0445": "x", "\u0425": "X",
    # Greek
    "\u03b1": "a", "\u0391": "A",
    "\u03b2": "b", "\u0392": "B",
    "\u03c2": "c", "\u03f2": "c", "\u03f9": "C",
    "\u03b5": "e", "\u0395": "E",
    "\u03b7": "h", "\u0397": "H",
    "\u03b9": "i", "\u0399": "I",
    "\u03ba": "k", "\u039a": "K",
    "\u03bc": "m", "\u039c": "M",
    "\u03bd": "n", "\u039d": "N",
    "\u03bf": "o", "\u039f": "O",
    "\u03c1": "p", "\u03a1": "P",
    "\u03c4": "t", "\u03a4": "T",
    "\u03c5": "u", "\u03a5": "U",
    "\u03c7": "x", "\u03a7": "X",
    "\u03b6": "z", "\u0396": "Z",
}


def _drop_ignorable_and_controls(text: str) -> str:
    """Remove Unicode format (`Cf`), combining marks (`Mn`/`Mc`/`Me`), line/para
    separators (`Zl`/`Zp`), non-whitespace control characters (`Cc`), and
    default-ignorable code points while preserving ASCII space/tab/CR/LF."""
    out: list[str] = []
    for ch in text:
        if ch in _ASCII_PRESERVED_WS:
            out.append(ch)
            continue
        cat = unicodedata.category(ch)
        if cat in _DROPPED_UNICODE_CATS or cat == "Cc":
            continue
        cp = ord(ch)
        if cp in _DEFAULT_IGNORABLE_NON_CF or (0xFE00 <= cp <= 0xFE0F) or (0xE0100 <= cp <= 0xE01EF):
            continue
        out.append(_CONFUSABLE_MAP.get(ch, ch))
    return "".join(out)


_ASCII_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_CAMEL1_RE = re.compile(r"([a-z0-9])([A-Z])")
_CAMEL2_RE = re.compile(r"([A-Z]+)([A-Z][a-z])")
_LD_RE = re.compile(r"([a-z])([0-9])")
_DL_RE = re.compile(r"([0-9])([a-z])")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def _normalize_identifier_text(text: str) -> str:
    """Decompose accents/fullwidth/math forms via NFKD, drop Unicode format,
    combining, control, separator, and default-ignorable characters both before
    and after normalization, and map Cyrillic/Greek confusables to ASCII."""
    if text.isascii() and not _ASCII_CTRL_RE.search(text):
        return text
    cleaned = _drop_ignorable_and_controls(text)
    decomposed = unicodedata.normalize("NFKD", cleaned)
    return _drop_ignorable_and_controls(decomposed)


def split_identifier_segments(name: str) -> list[str]:
    """Normalize Unicode format/fullwidth/combining/control/homoglyph forms,
    split camelCase, apply Unicode casefold (folding sharp-s ß/ẞ -> ss BEFORE
    ASCII segmentation), and split letter<->digit boundaries into segments."""
    norm = _normalize_identifier_text(name)
    spaced = _CAMEL1_RE.sub(r"\1_\2", norm)
    spaced = _CAMEL2_RE.sub(r"\1_\2", spaced)
    folded = spaced.casefold()
    folded = _LD_RE.sub(r"\1_\2", folded)
    folded = _DL_RE.sub(r"\1_\2", folded)
    return [tok for tok in _NON_ALNUM_RE.split(folded) if tok]


_SQL_AMBIGUOUS_SPATIAL_TYPES: frozenset[str] = frozenset({
    "point", "box", "line", "path",
    "_point", "_box", "_line", "_path",
})
_SQL_DECL_CONTEXT_KW: frozenset[str] = frozenset({
    "create", "alter", "declare", "returns", "table", "type", "domain", "function", "procedure",
    "jsonb_to_record", "json_to_record", "jsonb_to_recordset", "json_to_recordset",
    "xmltable", "json_table",
})
_SQL_SOFT_DECL_CONTEXT_KW: frozenset[str] = frozenset({
    "select", "from", "returning",
})
_SQL_RETURNING_CONTEXT_KW: frozenset[str] = frozenset({
    "json", "json_value", "json_query", "json_serialize", "json_object",
    "json_array", "json_objectagg", "json_arrayagg", "json_table", "json_exists",
})
# Strictly PostgreSQL 18 RESERVED_KEYWORD and TYPE_FUNC_NAME_KEYWORD tokens
# (forbidden by PG18 gram.y as unquoted ColId aliases in FROM func() alias(col type, ...)).
# Unreserved / col_name keywords (`filter`, `within`, `between`, `over`, `values`, ...)
# are handled contextually so they cannot disable record type-list detection when used as aliases.
_SQL_NON_ALIAS_KW: frozenset[str] = frozenset({
    "and", "or", "not", "when", "then", "else", "case", "in", "on", "as",
    "where", "having", "using", "like", "ilike", "similar",
    "is", "select", "from", "join", "union", "intersect", "except",
    "into", "returning", "distinct", "group", "order", "for", "with",
    "all", "any", "some", "check", "default", "cast", "lateral", "only",
    "table", "to", "cross", "full", "inner", "left", "natural", "outer", "right",
})
_SQL_AFTER_DECL_KW: frozenset[str] = frozenset({
    "default", "not", "null", "primary", "unique", "check", "references",
    "generated", "collate", "constraint", "storage", "compression",
    "deferrable", "initially", "options", "enforced", "no",
    "cascade", "restrict",
})
_SQL_AFTER_STRUCT_DECL_KW: frozenset[str] = _SQL_AFTER_DECL_KW | frozenset({
    "path", "format", "exists", "with", "without", "keep", "omit",
    "error", "empty", "for", "using", "identity", "nulls",
})
_SQL_NON_DECL_PREV_KW: frozenset[str] = frozenset({
    "as", "from", "join", "on", "and", "or", "in", "select", "where", "set",
    "return", "returning", "into", "when", "then", "else", "case", "by",
    "order", "group", "having", "using", "values", "update", "insert",
    "delete", "create", "alter", "drop", "table", "view", "index", "column",
    "constraint", "check", "unique", "primary", "foreign", "references",
    "not", "is", "null", "true", "false", "distinct", "all", "any", "some",
    "exists", "between", "like", "ilike", "similar", "to", "for", "of",
    "with", "over", "partition", "range", "rows", "groups", "begin", "end",
    "if", "elsif", "loop", "while", "raise", "perform", "execute", "declare",
    "default",
})
_SQL_DDL_TYPE_OPTION_KEYS: frozenset[str] = frozenset({
    "leftarg", "rightarg", "basetype", "stype", "mstype", "subtype", "element",
})
_SQL_UNCONDITIONAL_DDL_TYPE_OPTION_KEYS: frozenset[str] = frozenset({
    "leftarg", "rightarg", "basetype", "stype", "mstype",
})
_SQL_DDL_STOP_KW: frozenset[str] = frozenset({
    "as", "select", "returns", "begin", "where", "from", "values", "language",
    "set", "owner", "rename",
})


def _find_sql_forbidden_type_refs(
    sql: str,
    forbidden_procs: frozenset[str] = frozenset(),
    *,
    in_string: bool = False,
) -> list[str]:
    """Detect SQL type casts (`::point`, `::_point`), `CAST(... AS box [ARRAY])`,
    constructors (`point(...)`), typed literals (`point '(0,0)'`,
    `point[] '{"(0,0)"}'`, `_point '{"(0,0)"}'`), PL/pgSQL variable / table column
    declarations (`p point;`, `p point ARRAY;`, `CREATE TEMP TABLE t (x point, y text)`),
    and calls to built-in `pg_catalog` spatial/network functions (`box_in(...)`,
    `box_contain_pt(...)`, `inet_in(...)`, `network_sub(...)`)."""
    items: list[tuple[str, str]] = []
    i, n = 0, len(sql)
    while i < n:
        nxt, _ = _skip_ws_and_comments(sql, i)
        if nxt >= n:
            break
        i = nxt
        ch = sql[i]
        if sql[i:i + 2] == "::":
            items.append(("punct", "::"))
            i += 2
            continue
        if sql[i:i + 2] == ":=":
            items.append(("punct", ":="))
            i += 2
            continue
        if ch in ("(", ")", "[", "]", ";", "=", ".", ","):
            items.append(("punct", ch))
            i += 1
            continue
        if ch == "$":
            dm = _DOLLAR_TAG_RE.match(sql, i)
            if dm:
                tag = dm.group(0)
                end = sql.find(tag, dm.end())
                items.append(("string", ""))
                i = n if end == -1 else end + len(tag)
                continue
        prev_id = i > 0 and (sql[i - 1].isalnum() or sql[i - 1] == "_" or ord(sql[i - 1]) >= 0x80)
        if not prev_id and ch in ("E", "e") and i + 1 < n and sql[i + 1] == "'":
            val, end_pos = _read_sql_sconst(sql, i)
            items.append(("string", ""))
            i = end_pos if val is not None else i + 2
            continue
        if not prev_id and sql[i:i + 2] in ("U&", "u&") and i + 2 < n and sql[i + 2] in ("'", '"'):
            q = sql[i + 2]
            j = i + 3
            chars: list[str] = []
            while True:
                while j < n:
                    if sql[j] == q:
                        if j + 1 < n and sql[j + 1] == q:
                            chars.append(q)
                            j += 2
                            continue
                        j += 1
                        break
                    chars.append(sql[j])
                    j += 1
                if q == "'":
                    nxt_u, saw_nl = _skip_ws_and_comments(sql, j)
                    if saw_nl and nxt_u < n and sql[nxt_u] == "'":
                        j = nxt_u + 1
                        continue
                break
            esc, end_u, is_invalid = _match_uescape(sql, j)
            if esc is not None or is_invalid:
                j = end_u
            if q == '"':
                items.append(("quoted_ident", _decode_u_escape("".join(chars), esc or "\\")))
            else:
                items.append(("string", ""))
            i = j
            continue
        if ch == "'":
            val, end_pos = _read_sql_sconst(sql, i)
            items.append(("string", ""))
            i = end_pos if val is not None else i + 1
            continue
        if ch == '"':
            j = i + 1
            chars = []
            while j < n:
                if sql[j] == '"':
                    if j + 1 < n and sql[j + 1] == '"':
                        chars.append('"')
                        j += 2
                        continue
                    j += 1
                    break
                chars.append(sql[j])
                j += 1
            items.append(("quoted_ident", "".join(chars)))
            i = j
            continue
        if ch.isalpha() or ch == "_" or ord(ch) >= 0x80:
            j = i + 1
            while j < n and (sql[j].isalnum() or sql[j] in ("_", "$") or ord(sql[j]) >= 0x80):
                j += 1
            items.append(("ident", sql[i:j]))
            i = j
            continue
        items.append(("punct", ch))
        i += 1

    def _is_id(tok: tuple[str, str] | None) -> bool:
        return tok is not None and tok[0] in ("ident", "quoted_ident") and bool(tok[1])

    def _norm_low(tok: tuple[str, str]) -> str:
        return _normalize_identifier_text(tok[1]).casefold()

    def _is_kw(tok: tuple[str, str] | None, kws: frozenset[str] | tuple[str, ...]) -> bool:
        return tok is not None and tok[0] == "ident" and bool(tok[1]) and _norm_low(tok) in kws

    def _stmt_prefix_kws(end_idx: int, max_back: int = 9) -> list[str]:
        kws_back: list[str] = []
        for back_i in range(end_idx - 1, max(-1, end_idx - 1 - max_back), -1):
            bk, bv = items[back_i]
            if bk == "punct" and bv in (";", "(", ")"):
                break
            if bk == "ident" and bv:
                kws_back.append(_normalize_identifier_text(bv).casefold())
        return kws_back

    hits: set[str] = set()
    total = len(items)

    def _starts_with_query_or_dml(start_idx: int) -> bool:
        """True iff the parenthesized block at `start_idx` begins with a CTE
        PreparableStmt (`SELECT`, `WITH`, `TABLE`, `(`, `VALUES (`, `INSERT INTO`,
        `MERGE INTO`, `DELETE FROM`, or `UPDATE [ONLY] <rel> ... SET`), never a
        record column-definition list such as `AS (update point, delete box)`."""
        t0 = items[start_idx] if start_idx < total else None
        t1 = items[start_idx + 1] if start_idx + 1 < total else None
        if t0 == ("punct", "(") or _is_kw(t0, ("select", "with", "table")):
            return True
        if _is_kw(t0, ("values",)) and t1 == ("punct", "("):
            return True
        if _is_kw(t0, ("insert", "merge")) and _is_kw(t1, ("into",)):
            return True
        if _is_kw(t0, ("delete",)) and _is_kw(t1, ("from",)):
            return True
        if _is_kw(t0, ("update",)):
            if _is_kw(t1, ("only",)):
                return True
            k = start_idx + 1
            while k < total:
                tk, tv = items[k]
                if tk == "punct" and tv in (",", ")", ";", "("):
                    break
                if _is_kw((tk, tv), ("set",)):
                    return True
                k += 1
        return False

    def _is_non_alias_clause_open(tok: tuple[str, str], open_idx: int) -> bool:
        """Exempt actual `FILTER (WHERE ...)`, `OVER (window_spec)`,
        `BETWEEN (subquery/expr)`, and `VALUES (expr)` clauses without exempting
        unreserved/col_name PG18 keywords used as record-function aliases."""
        kw = _norm_low(tok)
        n1 = items[open_idx + 1] if open_idx + 1 < total else None
        n2 = items[open_idx + 2] if open_idx + 2 < total else None
        if kw == "filter":
            return _is_kw(n1, ("where",))
        if kw == "over":
            return (
                n1 == ("punct", ")")
                or _is_kw(n1, ("order",))
                or (_is_kw(n1, ("partition",)) and _is_kw(n2, ("by",)))
                or (_is_kw(n1, ("rows", "range", "groups")) and _is_kw(n2, ("between", "unbounded", "current")))
            )
        if kw == "between":
            return (
                n1 == ("punct", "(")
                or _is_kw(n1, ("select", "with", "case", "not"))
                or (_is_kw(n1, ("values", "exists")) and n2 == ("punct", "("))
            )
        if kw == "values":
            return n1 == ("punct", "(") or _is_kw(
                n1, ("not", "default", "select", "case", "true", "false", "null")
            )
        return False

    def _ddl_header_span(open_idx: int, *, skip_obj_name: bool) -> list[str]:
        """Return the keyword span between the closest `create`/`alter`/`drop`
        and `open_idx`, optionally skipping a 1..3-part qualified object name
        so keyword object names (`set`, `values`, `alter`, `drop`, `columns`,
        `cursor`, etc.) never disrupt DDL header detection."""
        end_i = open_idx
        if skip_obj_name and end_i >= 1 and _is_id(items[end_i - 1]):
            end_i -= 1
            parts = 1
            while (
                parts < 3
                and end_i >= 2
                and items[end_i - 1] == ("punct", ".")
                and _is_id(items[end_i - 2])
            ):
                end_i -= 2
                parts += 1
        win = _stmt_prefix_kws(end_i, max_back=20)
        ddl_i = next((k for k, w in enumerate(win) if w in ("create", "alter", "drop")), None)
        return win[:ddl_i + 1] if ddl_i is not None else []

    def _strip_format_qual(dot_idx: int) -> int | None:
        """If `items[..dot_idx]` ends in a PostgreSQL `format()` placeholder
        qualifier `%[pos$][flags][width](I|s|L).`, return the index preceding `%`."""
        if (
            dot_idx >= 2
            and items[dot_idx] == ("punct", ".")
            and items[dot_idx - 1][0] == "ident"
            and items[dot_idx - 1][1] in ("I", "s", "L")
        ):
            k = dot_idx - 2
            while (
                k >= 0
                and items[k][0] == "punct"
                and (items[k][1] in ("-", "$", "*") or items[k][1].isdigit())
            ):
                k -= 1
            if k >= 0 and items[k] == ("punct", "%"):
                return k - 1
        return None

    paren_stack: list[dict[str, bool]] = []
    in_declare = False
    just_closed_agg_args = False
    for idx, (kind, raw_val) in enumerate(items):
        if kind == "punct" and raw_val == "(":
            was_agg_args = just_closed_agg_args
            just_closed_agg_args = False
            p1 = items[idx - 1] if idx >= 1 else None
            p2 = items[idx - 2] if idx >= 2 else None
            is_xmltable = _is_kw(p1, ("xmltable",))
            is_rows_from = _is_kw(p1, ("from",)) and _is_kw(p2, ("rows",))
            is_cast = _is_kw(p1, ("cast", "xmlserialize"))
            is_sqljson = _is_kw(p1, _SQL_RETURNING_CONTEXT_KW)
            is_type_list = False
            is_columns_list = False
            is_anon_type_list = False
            is_ddl_opts = was_agg_args
            is_ddl_cast = False
            is_agg_args = False
            if was_agg_args:
                pass
            elif _is_id(p1) and _is_kw(p2, ("prepare",)):
                is_type_list = True
                is_anon_type_list = True
            elif (
                _is_kw(p1, ("cast",))
                and _is_kw(p2, ("create", "drop"))
            ) or (
                _is_kw(p1, ("exists",))
                and _is_kw(p2, ("if",))
                and idx >= 4
                and _is_kw(items[idx - 3], ("cast",))
                and _is_kw(items[idx - 4], ("drop",))
            ):
                is_ddl_cast = True
            elif _is_kw(p1, ("columns", "cursor")) and not (
                (hdr := _ddl_header_span(idx, skip_obj_name=True))
                and not any(k in hdr for k in _SQL_DDL_STOP_KW)
                and any(k in hdr for k in ("table", "function", "procedure", "aggregate", "type"))
            ):
                is_type_list = True
                if _is_kw(p1, ("columns",)):
                    is_columns_list = True
            elif _is_kw(p1, ("range",)) and _is_kw(p2, ("as",)):
                win_r = _stmt_prefix_kws(idx - 2, max_back=20)
                if "create" in win_r and "type" in win_r:
                    is_ddl_opts = True
            elif _is_id(p1) and _is_kw(p2, ("as",)):
                if not (_is_kw(p1, ("materialized",)) and _starts_with_query_or_dml(idx + 1)):
                    is_type_list = True
            elif _is_id(p1) and (p2 == ("punct", ")") or _is_kw(p2, ("ordinality",))) and (
                p1[0] == "quoted_ident"
                or (_norm_low(p1) not in _SQL_NON_ALIAS_KW and not _is_non_alias_clause_open(p1, idx))
            ):
                is_type_list = True
            elif _is_kw(p1, ("table",)) and _is_kw(p2, ("returns",)):
                is_type_list = True
            elif _is_kw(p1, ("as",)):
                if _is_kw(p2, ("ordinality",)):
                    is_type_list = True
                elif p2 == ("punct", ")") and (
                    (paren_stack and paren_stack[-1]["is_rows_from"])
                    or not _starts_with_query_or_dml(idx + 1)
                ):
                    is_type_list = True
                else:
                    win = _stmt_prefix_kws(idx - 1, max_back=20)
                    if "create" in win and "type" in win:
                        is_type_list = True
            else:
                op_span = _ddl_header_span(idx, skip_obj_name=False)
                if op_span and "operator" in op_span and not any(k in op_span for k in _SQL_DDL_STOP_KW):
                    is_ddl_opts = True
                    is_anon_type_list = True
                    is_type_list = True
                elif _is_id(p1):
                    obj_span = _ddl_header_span(idx, skip_obj_name=True)
                    if obj_span and not any(k in obj_span for k in _SQL_DDL_STOP_KW):
                        if "create" in obj_span and "table" in obj_span:
                            is_type_list = True
                        elif any(k in obj_span for k in ("function", "procedure", "aggregate")):
                            is_type_list = True
                            is_anon_type_list = True
                            if "aggregate" in obj_span:
                                is_agg_args = True
                                is_ddl_opts = True
                        elif "create" in obj_span and "type" in obj_span:
                            is_ddl_opts = True
            paren_stack.append({
                "type_list": is_type_list,
                "is_columns_list": is_columns_list,
                "anon_type_list": is_anon_type_list,
                "ddl_opts": is_ddl_opts,
                "ddl_cast": is_ddl_cast,
                "is_cast": is_cast,
                "is_sqljson": is_sqljson,
                "is_agg_args": is_agg_args,
                "is_xmltable": is_xmltable,
                "is_rows_from": is_rows_from,
                "in_columns": False,
            })
            continue
        if kind == "punct" and raw_val == ")":
            if paren_stack:
                popped = paren_stack.pop()
                just_closed_agg_args = bool(popped["is_agg_args"])
            else:
                just_closed_agg_args = False
            continue
        just_closed_agg_args = False
        if kind not in ("ident", "quoted_ident") or not raw_val:
            continue
        low = _normalize_identifier_text(raw_val).casefold()
        if kind == "ident":
            if not paren_stack:
                if low == "declare":
                    in_declare = True
                elif low == "begin":
                    is_plpgsql_label = (
                        idx >= 5
                        and items[idx - 1] == ("punct", ">")
                        and items[idx - 2] == ("punct", ">")
                        and _is_id(items[idx - 3])
                        and items[idx - 4] == ("punct", "<")
                        and items[idx - 5] == ("punct", "<")
                    )
                    if (
                        idx == 0
                        or items[idx - 1] == ("punct", ";")
                        or is_plpgsql_label
                        or _is_kw(items[idx - 1], ("declare",))
                    ):
                        in_declare = False
            elif low == "columns" and paren_stack[-1]["is_xmltable"]:
                paren_stack[-1]["in_columns"] = True
        next_tok = items[idx + 1] if idx + 1 < total else None

        # Built-in pg_catalog spatial/network function call (`box_contain_pt(...)`, `box_in(...)`, etc.)
        if low in forbidden_procs and next_tok == ("punct", "("):
            hits.add(f"sql-proc:{low}")
            continue

        if low not in _SQL_AMBIGUOUS_SPATIAL_TYPES:
            continue

        # 0. Unconditional `pg_catalog.<spatial_type>` (2-part `pg_catalog.point`,
        #    3-part `<db>.pg_catalog.point`, quoted `"pg_catalog"."point"`, or
        #    `format('...::%I.pg_catalog.point', ...)`): pg_catalog has no benign
        #    non-spatial object named point/box/line/path/_point/_box/_line/_path.
        if (
            idx >= 2
            and items[idx - 1] == ("punct", ".")
            and _is_id(items[idx - 2])
            and _norm_low(items[idx - 2]) == "pg_catalog"
        ):
            hits.add(f"sql-type:{low}")
            continue

        # Walk past up to 2 qualifiers before the type name:
        #   - `pg_catalog.` / `pg_temp.` / `public.` (optionally preceded by `<db>.` or `%I.`)
        #   - PostgreSQL `format()` placeholders `%[pos$][flags][width](I|s|L).` (1 or 2 levels)
        prev_idx = idx - 1
        stripped_qual = 0
        while stripped_qual < 2 and prev_idx >= 1 and items[prev_idx] == ("punct", "."):
            fmt_next = _strip_format_qual(prev_idx) if in_string else None
            if fmt_next is not None:
                prev_idx = fmt_next
                stripped_qual += 1
                continue
            if _is_id(items[prev_idx - 1]) and (
                stripped_qual == 1
                or _norm_low(items[prev_idx - 1]) in ("pg_catalog", "pg_temp", "public")
            ):
                prev_idx -= 2
                stripped_qual += 1
                continue
            break
        prev_tok = items[prev_idx] if prev_idx >= 0 else None

        # For `::`, `CAST(... AS ...)`, and `RETURNS [SETOF] ...`, also walk past
        # arbitrary schema/db qualifiers (`myschema.point`, `mydb.myschema.point`).
        cast_prev_idx = prev_idx
        for _ in range(2 - stripped_qual):
            if cast_prev_idx >= 1 and items[cast_prev_idx] == ("punct", ".") and _is_id(items[cast_prev_idx - 1]):
                cast_prev_idx -= 2
                continue
            break
        cast_prev_tok = items[cast_prev_idx] if cast_prev_idx >= 0 else None

        # Walk past optional array suffix (`[]`, `[N]`, `ARRAY`, `ARRAY[N]`) after type name
        after_arr_idx = idx + 1
        while after_arr_idx < total:
            tok = items[after_arr_idx]
            if tok == ("punct", "["):
                close_idx = after_arr_idx + 1
                while close_idx < total and items[close_idx] != ("punct", "]"):
                    close_idx += 1
                if close_idx < total:
                    after_arr_idx = close_idx + 1
                    continue
                break
            if _is_kw(tok, ("array",)):
                after_arr_idx += 1
                continue
            break
        after_arr_tok = items[after_arr_idx] if after_arr_idx < total else None
        top_frame = paren_stack[-1] if paren_stack else None

        # 1. `::point` / `::pg_catalog.box` / `::postgres.pg_catalog.point` / `::U&"p\006fint"`
        if cast_prev_tok == ("punct", "::"):
            hits.add(f"sql-type:{low}")
            continue
        # 2. `CAST(... AS point [[]|ARRAY])`, `CREATE/DROP CAST (... AS point)`,
        #    `CREATE DOMAIN <name> [AS] point`, `CREATE/DROP TRANSFORM FOR point LANGUAGE`,
        #    `RETURNS [SETOF] point`
        if (
            top_frame is not None
            and (top_frame["is_cast"] or top_frame["ddl_cast"])
            and _is_kw(cast_prev_tok, ("as",))
            and (
                next_tok in (("punct", ")"), ("punct", "["))
                or after_arr_tok == ("punct", ")")
                or _is_kw(next_tok, ("array",))
            )
        ):
            hits.add(f"sql-type:{low}")
            continue
        if (
            _is_kw(prev_tok, ("for",))
            and _is_kw(after_arr_tok, ("language",))
            and "transform" in _stmt_prefix_kws(prev_idx, max_back=6)
        ):
            hits.add(f"sql-type:{low}")
            continue
        if (
            after_arr_tok is None
            or after_arr_tok == ("punct", ";")
            or _is_kw(after_arr_tok, _SQL_AFTER_DECL_KW)
        ):
            dom_idx = prev_idx - 1 if _is_kw(prev_tok, ("as",)) else prev_idx
            if dom_idx >= 0 and _is_id(items[dom_idx]):
                dom_start = dom_idx
                dom_parts = 1
                while (
                    dom_parts < 3
                    and dom_start >= 2
                    and items[dom_start - 1] == ("punct", ".")
                    and _is_id(items[dom_start - 2])
                ):
                    dom_start -= 2
                    dom_parts += 1
                if (
                    dom_start >= 2
                    and _is_kw(items[dom_start - 1], ("domain",))
                    and _is_kw(items[dom_start - 2], ("create",))
                ):
                    hits.add(f"sql-type:{low}")
                    continue
        ret_prev_idx = cast_prev_idx - 1 if _is_kw(cast_prev_tok, ("setof",)) else cast_prev_idx
        if ret_prev_idx >= 0 and _is_kw(items[ret_prev_idx], ("returns",)) and (
            not in_string
            or any(
                k == "ident" and _norm_low((k, v)) in ("create", "function", "alter")
                for k, v in items[:ret_prev_idx]
            )
        ):
            hits.add(f"sql-type:{low}")
            continue
        # 2b. PG18 SQL/JSON `RETURNING [pg_catalog.]point [[]|ARRAY]`
        #     (`JSON_VALUE`, `JSON_QUERY`, `JSON_SERIALIZE`, `JSON_OBJECT`, `JSON_ARRAY`, etc.)
        in_sqljson_ret = bool(
            (top_frame is not None and top_frame["is_sqljson"])
            or (
                in_string
                and not paren_stack
                and (
                    after_arr_tok == ("punct", ")")
                    or any(
                        _is_kw(t, ("empty", "error", "wrapper", "quotes", "json"))
                        for t in items[after_arr_idx:after_arr_idx + 5]
                    )
                )
            )
        )
        if (
            _is_kw(prev_tok, ("returning",))
            and in_sqljson_ret
            and (
                after_arr_tok is None
                or after_arr_tok == ("punct", ")")
                or _is_kw(
                    after_arr_tok,
                    ("default", "null", "error", "empty", "with", "without", "keep", "omit", "format", "on"),
                )
            )
        ):
            hits.add(f"sql-type:{low}")
            continue
        # 3. Constructor call `point(...)` / `box(...)` or typed (array) literal `point '(0,0)'` / `point[] '{"(0,0)"}'`
        #    Exempt `JSON_TABLE` / `XMLTABLE` `COLUMNS (... PATH '...')` and `NESTED PATH '...'` clauses.
        after_str = items[idx + 2] if idx + 2 < total else None
        is_table_path_clause = (
            low == "path"
            and kind == "ident"
            and stripped_qual == 0
            and next_tok is not None
            and next_tok[0] == "string"
            and top_frame is not None
            and (top_frame["is_columns_list"] or top_frame["in_columns"])
            and (
                prev_tok in (("punct", "]"), ("punct", ")"))
                or (
                    _is_id(prev_tok)
                    and (
                        _is_kw(prev_tok, ("nested", "exists", "json", "utf8"))
                        or not _is_kw(prev_tok, _SQL_NON_DECL_PREV_KW | frozenset({"passing"}))
                    )
                )
            )
            and (
                after_str is None
                or after_str in (("punct", ","), ("punct", ")"))
                or _is_kw(
                    after_str,
                    ("columns", "as", "default", "not", "null", "with", "without", "keep", "omit", "error", "empty"),
                )
            )
        )
        if not is_table_path_clause and (
            next_tok == ("punct", "(")
            or (next_tok is not None and next_tok[0] == "string")
            or (after_arr_tok is not None and after_arr_tok[0] == "string")
        ):
            hits.add(f"sql-type:{low}")
            continue
        # 4. PL/pgSQL variable, record/XMLTABLE/JSON_TABLE/CURSOR column or param list,
        #    table/function/procedure/aggregate/prepare/operator/cast DDL declarations:
        #    `<var> [CONSTANT] [pg_catalog.]point [[]|ARRAY] (;|:=|=|,|)|EOF|DEFAULT|NOT|NULL|STORAGE|COMPRESSION|PATH|...)`
        #    Quoted identifiers (`"in"`, `"on"`) are NEVER exempted as SQL keywords, and structural
        #    type-list / DECLARE / ADD COLUMN contexts allow unreserved PG keywords (`range`,
        #    `groups`, `set`, `values`, etc.) as column/variable names.
        # 4a. Anonymous DDL type slots (`CREATE/ALTER/DROP FUNCTION|PROCEDURE|AGGREGATE|OPERATOR`,
        #     `PREPARE <name>(point, box)`), DDL type-option assignments (`LEFTARG = point`,
        #     `RIGHTARG = box`, `STYPE = point`, `BASETYPE = point`, `SUBTYPE = point`),
        #     and `CREATE/DROP CAST (point AS ...)`.
        in_anon_slot = bool(
            top_frame is not None
            and top_frame["anon_type_list"]
            and (
                prev_tok in (("punct", "("), ("punct", ","))
                or _is_kw(prev_tok, ("in", "out", "inout", "variadic"))
                or (
                    _is_kw(prev_tok, ("by",))
                    and prev_idx >= 1
                    and _is_kw(items[prev_idx - 1], ("order",))
                )
            )
            and (
                after_arr_tok is None
                or after_arr_tok in (("punct", ","), ("punct", ")"), ("punct", ";"), ("punct", "="), ("punct", ":="))
                or _is_kw(after_arr_tok, ("default", "order"))
            )
        )
        in_ddl_opt = bool(
            prev_tok == ("punct", "=")
            and prev_idx >= 1
            and (
                _is_kw(items[prev_idx - 1], _SQL_UNCONDITIONAL_DDL_TYPE_OPTION_KEYS)
                or (
                    top_frame is not None
                    and top_frame["ddl_opts"]
                    and _is_kw(items[prev_idx - 1], _SQL_DDL_TYPE_OPTION_KEYS)
                )
            )
            and (
                after_arr_tok is None
                or after_arr_tok in (("punct", ","), ("punct", ")"), ("punct", ";"))
            )
        )
        in_ddl_cast = bool(
            top_frame is not None
            and top_frame["ddl_cast"]
            and prev_tok == ("punct", "(")
            and _is_kw(after_arr_tok, ("as",))
        )
        if in_anon_slot or in_ddl_opt or in_ddl_cast:
            hits.add(f"sql-type:{low}")
            continue
        decl_prev_idx = prev_idx
        decl_prev = prev_tok
        if _is_kw(decl_prev, ("constant",)):
            decl_prev_idx = prev_idx - 1
            decl_prev = items[decl_prev_idx] if decl_prev_idx >= 0 else None
        before_decl = items[decl_prev_idx - 1] if decl_prev_idx >= 1 else None
        in_type_list = bool(
            top_frame is not None and (top_frame["type_list"] or top_frame["in_columns"])
        )
        in_list_slot = in_type_list and (
            before_decl in (("punct", "("), ("punct", ","))
            or _is_kw(before_decl, ("columns", "in", "out", "inout", "variadic"))
        )
        in_struct_decl = (
            in_list_slot
            or (
                in_declare
                and not paren_stack
                and (before_decl == ("punct", ";") or _is_kw(before_decl, ("declare",)))
            )
            or _is_kw(before_decl, ("add", "column", "attribute"))
            or (
                _is_kw(before_decl, ("exists",))
                and decl_prev_idx >= 3
                and _is_kw(items[decl_prev_idx - 2], ("not",))
                and _is_kw(items[decl_prev_idx - 3], ("if",))
            )
            or _is_kw(decl_prev, ("type",))
        )
        if not in_string or in_list_slot:
            has_decl_ctx = True
        else:
            prefix_idents = {
                _norm_low((k, v))
                for k, v in items[:max(prev_idx, 0)]
                if _is_id((k, v))
            }
            has_decl_ctx = bool(prefix_idents & _SQL_DECL_CONTEXT_KW) or (
                in_struct_decl and bool(prefix_idents & _SQL_SOFT_DECL_CONTEXT_KW)
            )
        prev_ok = (
            decl_prev is not None
            and (
                decl_prev[0] == "quoted_ident"
                or (
                    decl_prev[0] == "ident"
                    and (
                        in_struct_decl
                        or _norm_low(decl_prev) not in _SQL_NON_DECL_PREV_KW
                    )
                )
            )
        )
        after_kw_set = _SQL_AFTER_STRUCT_DECL_KW if in_struct_decl else _SQL_AFTER_DECL_KW
        after_ok = (
            after_arr_tok is None
            or after_arr_tok in (("punct", ";"), ("punct", ":="), ("punct", "="), ("punct", ","), ("punct", ")"))
            or _is_kw(after_arr_tok, after_kw_set)
        )
        if has_decl_ctx and prev_ok and after_ok:
            hits.add(f"sql-type:{low}")
    return sorted(hits)


def _find_sql_json_type_refs(
    sql: str,
    json_procs: frozenset[str] = frozenset(),
    json_types: frozenset[str] = frozenset(),
) -> list[str]:
    """Detect `json`/`jsonb`/`_json`/`_jsonb` type casts, JSON-containing
    user/row type names, or JSON-returning function calls inside polymorphic
    expression index definitions (`pg_index.indexprs`)."""
    hits: set[str] = set()
    for kind, val in tokenize_pg_sql(sql):
        if kind not in ("ident", "quoted_ident") or not val:
            continue
        low = _normalize_identifier_text(val).casefold()
        if low in ("json", "jsonb", "_json", "_jsonb") or low in json_procs or low in json_types:
            hits.add(low)
            continue
        segs = split_identifier_segments(low)
        if any(s in _JSON_LEAF_TYPES for s in segs):
            hits.add(low)
    return sorted(hits)


def _match_segments(segs: list[str]) -> bool:
    if not segs:
        return False
    base_segs = [_TRAILING_DIGITS_RE.sub("", seg) for seg in segs]
    if any(s in FORBIDDEN_SINGLE_SEGMENTS for s in segs) or any(
        b in FORBIDDEN_SINGLE_SEGMENTS for b in base_segs
    ):
        return True
    joined = "_".join(segs)
    base_joined = "_".join(b for b in base_segs if b)
    return bool(
        (joined and FORBIDDEN_COMPOUND_RE.search(joined))
        or (base_joined and FORBIDDEN_COMPOUND_RE.search(base_joined))
    )


def _check_phrase(phrase: str, label: str, hits: set[str]) -> None:
    if _match_segments(split_identifier_segments(phrase)):
        hits.add(label)
        return
    # Also evaluate without camelCase splitting (pure casefolded normalization)
    # so random mixed-case SQL identifiers (`clIent_addr`, `inEt`, `lＡtitude`)
    # and mixed-case compound phrases (`clIent ip`, `st_mAkePoint`) cannot
    # split forbidden words apart.
    folded_phrase = _normalize_identifier_text(phrase).casefold()
    if folded_phrase != phrase and _match_segments(split_identifier_segments(folded_phrase)):
        hits.add(label)


def find_forbidden_location_terms(
    text: str,
    *,
    is_sql: bool = False,
    forbidden_procs: frozenset[str] = frozenset(),
) -> list[str]:
    """Return sorted forbidden location/tracking terms found in an identifier
    or SQL expression/body. Decodes JSON/JSONPath `\\uXXXX` and `\\u{X}` escapes
    and fails CLOSED (`<dynamic-sql-depth-exceeded>` / `<invalid-uescape>`) if
    nested SQL quote/escape layers persist past `_MAX_DYNAMIC_SQL_DEPTH`."""
    if not text:
        return []
    hits: set[str] = set()
    if not is_sql:
        _check_phrase(text, text, hits)
        norm_text = _normalize_identifier_text(text).casefold()
        for match in _TOKEN_RE.finditer(norm_text):
            _check_phrase(match.group(0), match.group(0), hits)
        return sorted(hits)
    worklist: list[tuple[str, int]] = [(text, 0)]
    seen: set[str] = {text}
    while worklist:
        current, depth = worklist.pop()
        hits.update(
            _find_sql_forbidden_type_refs(
                current, forbidden_procs=forbidden_procs, in_string=(depth > 0)
            )
        )
        for kind, val in tokenize_pg_sql(current):
            if kind == "invalid_uescape":
                hits.add(val)
                continue
            label = val if kind == "ident" else repr(val)
            _check_phrase(val, label, hits)
            if kind != "ident":
                norm_val = _normalize_identifier_text(val).casefold()
                for match in _TOKEN_RE.finditer(norm_val):
                    _check_phrase(match.group(0), match.group(0), hits)
                if kind == "string":
                    candidates = [val]
                    json_decoded = _decode_json_unicode_escapes(val)
                    if json_decoded != val:
                        _check_phrase(json_decoded, label, hits)
                        norm_jd = _normalize_identifier_text(json_decoded).casefold()
                        for match in _TOKEN_RE.finditer(norm_jd):
                            _check_phrase(match.group(0), match.group(0), hits)
                        candidates.append(json_decoded)
                    for cand in candidates:
                        if any(c in cand for c in ("'", '"', "$", "\\")):
                            if depth >= _MAX_DYNAMIC_SQL_DEPTH:
                                hits.add(_DYNAMIC_SQL_DEPTH_EXCEEDED)
                            elif cand not in seen:
                                seen.add(cand)
                                worklist.append((cand, depth + 1))
                        elif cand not in seen:
                            seen.add(cand)
                            if any(c in cand for c in ("(", ":", ";", "/", ".", " ", "\t", "\n", "\r", "\f", "\v")):
                                hits.update(
                                    _find_sql_forbidden_type_refs(
                                        cand, forbidden_procs=forbidden_procs, in_string=True
                                    )
                                )
    return sorted(hits)


@dataclass(frozen=True)
class TypeInfo:
    oid: int
    namespace: str
    name: str
    typtype: str
    typelem: int
    typbasetype: int
    typrelid: int
    rngsubtype: int


def unwrap_underlying_types(
    type_oid: int,
    type_map: dict[int, TypeInfo],
    composite_attrs: dict[int, list[int]],
) -> set[tuple[str, str]]:
    """Transitively unwrap arrays, domains, ranges/multiranges, and composite
    or relation row-types into `(namespace, typname)` pairs. Fails CLOSED: any
    referenced OID absent from `type_map` yields `('<unresolved>', str(oid))`."""
    found: set[tuple[str, str]] = set()
    visited: set[int] = set()
    stack: list[int] = [type_oid]
    while stack:
        oid = stack.pop()
        if not oid or oid in visited:
            continue
        visited.add(oid)
        info = type_map.get(oid)
        if info is None:
            found.add((_UNRESOLVED_NS, str(oid)))
            continue
        found.add((info.namespace, info.name))
        if info.typelem:
            stack.append(info.typelem)
        if info.typbasetype:
            stack.append(info.typbasetype)
        if info.rngsubtype:
            stack.append(info.rngsubtype)
        if info.typtype == "c" and info.typrelid:
            stack.extend(composite_attrs.get(info.typrelid, ()))
    return found


# ── PostgreSQL 18 system-catalog queries (all pg_catalog-qualified) ──────────

_NON_TEMP_NS = "{ns} !~ '^pg_(toast_temp_|temp_)[0-9]+$'"

_NON_SYSTEM_NS_PRED = (
    "n.nspname NOT IN ('pg_catalog', 'information_schema', 'pg_toast') "
    f"AND {_NON_TEMP_NS.format(ns='n.nspname')}"
)

#: Unconditional DDL/expression audit scope: covers all user schemas PLUS
#: `information_schema` AND `pg_toast` (excluding only backend-local temp
#: schemas `pg_temp_<N>` / `pg_toast_temp_<N>` and authentic TOAST tables
#: `relkind = 't'`).
_AUDITED_DDL_NS_PRED = (
    "n.nspname <> 'pg_catalog' "
    f"AND {_NON_TEMP_NS.format(ns='n.nspname')}"
)

_PGCRYPTO_C_PROCS_SQL = ", ".join(
    f"('{name}', '{args}')" for name, args in sorted(ALLOWED_PGCRYPTO_C_PROCS)
)


SQL_NON_SYSTEM_SCHEMAS = (
    f"SELECT n.nspname FROM pg_catalog.pg_namespace n "
    f"WHERE {_NON_SYSTEM_NS_PRED} ORDER BY n.nspname"
)

SQL_SESSION_GUCS = (
    "SELECT g.name, pg_catalog.current_setting(g.name) "
    "FROM (VALUES "
    "('standard_conforming_strings'), "
    "('allow_system_table_mods'), "
    "('backslash_quote'), "
    "('escape_string_warning'), "
    "('local_preload_libraries'), "
    "('session_preload_libraries'), "
    "('dynamic_library_path'), "
    "('shared_preload_libraries')"
    ") AS g(name) "
    "ORDER BY g.name"
)

SQL_TOAST_TABLE_ANOMALIES = (
    "SELECT 'toast_name' AS kind, c.relname, c.relkind::text "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE n.nspname = 'pg_toast' AND c.relkind = 't' "
    "AND c.relname !~ '^pg_toast_[0-9]+$' "
    "UNION ALL "
    "SELECT 'toast_column', c.relname, "
    "a.attname || ' (' || pg_catalog.format_type(a.atttypid, a.atttypmod) || ')' "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "JOIN pg_catalog.pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped "
    "WHERE n.nspname = 'pg_toast' AND c.relkind = 't' "
    "AND (a.attnum, a.attname, a.atttypid) NOT IN ("
    "(1, 'chunk_id', 'pg_catalog.oid'::regtype), "
    "(2, 'chunk_seq', 'pg_catalog.int4'::regtype), "
    "(3, 'chunk_data', 'pg_catalog.bytea'::regtype)) "
    "UNION ALL "
    "SELECT 'toast_col_count', c.relname, count(a.attnum)::text "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "LEFT JOIN pg_catalog.pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped "
    "WHERE n.nspname = 'pg_toast' AND c.relkind = 't' "
    "GROUP BY c.oid, c.relname "
    "HAVING count(a.attnum) <> 3 "
    "UNION ALL "
    "SELECT 'toast_index', c.relname, idx.relname "
    "FROM pg_catalog.pg_index i "
    "JOIN pg_catalog.pg_class idx ON idx.oid = i.indexrelid "
    "JOIN pg_catalog.pg_class c ON c.oid = i.indrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE n.nspname = 'pg_toast' AND c.relkind = 't' "
    "AND NOT ("
    "idx.relname = c.relname || '_index' "
    "AND i.indisprimary AND i.indisunique "
    "AND i.indnatts = 2 AND i.indnkeyatts = 2 "
    "AND i.indexprs IS NULL AND i.indpred IS NULL "
    "AND i.indkey::text = '1 2') "
    "UNION ALL "
    "SELECT 'toast_index_count', c.relname, count(i.indexrelid)::text "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "LEFT JOIN pg_catalog.pg_index i ON i.indrelid = c.oid "
    "WHERE n.nspname = 'pg_toast' AND c.relkind = 't' "
    "GROUP BY c.oid, c.relname "
    "HAVING count(i.indexrelid) <> 1 "
    "ORDER BY 1, 2, 3"
)

SQL_BUILTIN_FORBIDDEN_TYPE_PROCS = (
    "SELECT p.proname, p.prorettype, COALESCE(p.proallargtypes, p.proargtypes::oid[]) "
    "FROM pg_catalog.pg_proc p "
    "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
    "WHERE n.nspname = 'pg_catalog' "
    "ORDER BY p.proname, p.oid"
)

SQL_DB_ROLE_SETTINGS = (
    "SELECT COALESCE(d.datname, '<all>'), COALESCE(r.rolname, '<all>'), "
    "COALESCE(s.setconfig, ARRAY[]::text[]) "
    "FROM pg_catalog.pg_db_role_setting s "
    "LEFT JOIN pg_catalog.pg_database d ON d.oid = s.setdatabase "
    "LEFT JOIN pg_catalog.pg_roles r ON r.oid = s.setrole "
    "WHERE s.setconfig IS NOT NULL "
    "ORDER BY 1, 2"
)

SQL_INFO_SCHEMA_TABLE_COLUMNS = (
    "SELECT c.relname, c.relkind::text, a.attname, a.atttypid, "
    "COALESCE(pg_catalog.format_type(a.atttypid, a.atttypmod), '') "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "LEFT JOIN pg_catalog.pg_attribute a "
    "ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped "
    "WHERE n.nspname = 'information_schema' AND c.relkind IN ('r', 'p', 'f') "
    "ORDER BY c.relname, a.attnum"
)

SQL_SYSTEM_SCHEMA_USER_OBJECTS = (
    "SELECT 'class' AS kind, n.nspname, c.relname FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND c.oid >= 16384 "
    "AND NOT (n.nspname = 'pg_toast' AND c.relkind = 't' AND c.relname ~ '^pg_toast_[0-9]+$') "
    "AND NOT (n.nspname = 'pg_toast' AND c.relkind = 'i' AND EXISTS ("
    "SELECT 1 FROM pg_catalog.pg_index i JOIN pg_catalog.pg_class t ON t.oid = i.indrelid "
    "WHERE i.indexrelid = c.oid AND t.relkind = 't' "
    "AND c.relname = t.relname || '_index' "
    "AND i.indisprimary AND i.indisunique "
    "AND i.indnatts = 2 AND i.indnkeyatts = 2 "
    "AND i.indexprs IS NULL AND i.indpred IS NULL "
    "AND i.indkey::text = '1 2')) "
    "UNION ALL "
    "SELECT 'type', n.nspname, t.typname FROM pg_catalog.pg_type t "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND t.oid >= 16384 "
    "AND NOT (n.nspname = 'pg_toast' AND EXISTS ("
    "SELECT 1 FROM pg_catalog.pg_class tc WHERE tc.oid = t.typrelid AND tc.relkind = 't')) "
    "UNION ALL "
    "SELECT 'proc', n.nspname, p.proname FROM pg_catalog.pg_proc p "
    "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND p.oid >= 16384 "
    "UNION ALL "
    "SELECT 'operator', n.nspname, o.oprname FROM pg_catalog.pg_operator o "
    "JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND o.oid >= 16384 "
    "UNION ALL "
    "SELECT 'rule', n.nspname, c.relname || '.' || r.rulename FROM pg_catalog.pg_rewrite r "
    "JOIN pg_catalog.pg_class c ON c.oid = r.ev_class "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND r.oid >= 16384 "
    "UNION ALL "
    "SELECT 'opclass', n.nspname, oc.opcname FROM pg_catalog.pg_opclass oc "
    "JOIN pg_catalog.pg_namespace n ON n.oid = oc.opcnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND oc.oid >= 16384 "
    "UNION ALL "
    "SELECT 'opfamily', n.nspname, ofm.opfname FROM pg_catalog.pg_opfamily ofm "
    "JOIN pg_catalog.pg_namespace n ON n.oid = ofm.opfnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND ofm.oid >= 16384 "
    "UNION ALL "
    "SELECT 'conversion', n.nspname, cv.conname FROM pg_catalog.pg_conversion cv "
    "JOIN pg_catalog.pg_namespace n ON n.oid = cv.connamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND cv.oid >= 16384 "
    "UNION ALL "
    "SELECT 'collation', n.nspname, co.collname FROM pg_catalog.pg_collation co "
    "JOIN pg_catalog.pg_namespace n ON n.oid = co.collnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND co.oid >= 16384 "
    "UNION ALL "
    "SELECT 'ts_parser', n.nspname, tp.prsname FROM pg_catalog.pg_ts_parser tp "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tp.prsnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND tp.oid >= 16384 "
    "UNION ALL "
    "SELECT 'ts_dict', n.nspname, td.dictname FROM pg_catalog.pg_ts_dict td "
    "JOIN pg_catalog.pg_namespace n ON n.oid = td.dictnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND td.oid >= 16384 "
    "UNION ALL "
    "SELECT 'ts_template', n.nspname, tt.tmplname FROM pg_catalog.pg_ts_template tt "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tt.tmplnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND tt.oid >= 16384 "
    "UNION ALL "
    "SELECT 'ts_config', n.nspname, tc.cfgname FROM pg_catalog.pg_ts_config tc "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tc.cfgnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND tc.oid >= 16384 "
    "UNION ALL "
    "SELECT 'trigger', n.nspname, c.relname || '.' || tr.tgname FROM pg_catalog.pg_trigger tr "
    "JOIN pg_catalog.pg_class c ON c.oid = tr.tgrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE NOT tr.tgisinternal AND n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND tr.oid >= 16384 "
    "UNION ALL "
    "SELECT 'policy', n.nspname, c.relname || '.' || pol.polname FROM pg_catalog.pg_policy pol "
    "JOIN pg_catalog.pg_class c ON c.oid = pol.polrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND pol.oid >= 16384 "
    "UNION ALL "
    "SELECT 'statistics', n.nspname, st.stxname FROM pg_catalog.pg_statistic_ext st "
    "JOIN pg_catalog.pg_namespace n ON n.oid = st.stxnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND st.oid >= 16384 "
    "UNION ALL "
    "SELECT 'constraint', n.nspname, con.conname FROM pg_catalog.pg_constraint con "
    "JOIN pg_catalog.pg_namespace n ON n.oid = con.connamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND con.oid >= 16384 "
    "UNION ALL "
    "SELECT 'attrdef', n.nspname, c.relname || '.' || a.attname FROM pg_catalog.pg_attrdef d "
    "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "JOIN pg_catalog.pg_attribute a ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') AND d.oid >= 16384 "
    "ORDER BY 1, 2, 3"
)

SQL_CUSTOM_OPERATORS = (
    "SELECT n.nspname, o.oprname, pg_catalog.format_type(o.oprleft, NULL), "
    "pg_catalog.format_type(o.oprright, NULL), o.oprcode::text "
    "FROM pg_catalog.pg_operator o "
    "JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR o.oid >= 16384) "
    "ORDER BY n.nspname, o.oprname, o.oid"
)

SQL_CUSTOM_CASTS = (
    "SELECT pg_catalog.format_type(c.castsource, NULL), "
    "pg_catalog.format_type(c.casttarget, NULL), c.castmethod::text, "
    "COALESCE(pn.nspname || '.' || p.proname, '') "
    "FROM pg_catalog.pg_cast c "
    "LEFT JOIN pg_catalog.pg_proc p ON p.oid = c.castfunc "
    "LEFT JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace "
    "WHERE (c.oid >= 16384 OR (p.oid IS NOT NULL AND pn.nspname <> 'pg_catalog')) "
    "ORDER BY c.oid"
)

SQL_NON_RETURN_RULES = (
    "SELECT n.nspname, c.relname, r.rulename, pg_catalog.pg_get_ruledef(r.oid) "
    "FROM pg_catalog.pg_rewrite r "
    "JOIN pg_catalog.pg_class c ON c.oid = r.ev_class "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE {_NON_TEMP_NS.format(ns='n.nspname')} "
    "AND (n.nspname <> 'pg_catalog' OR r.oid >= 16384) "
    "AND NOT (r.rulename = '_RETURN' AND r.ev_type = '1' AND c.relkind IN ('v', 'm')) "
    "ORDER BY n.nspname, c.relname, r.rulename"
)

SQL_DISALLOWED_PROCS = (
    "SELECT n.nspname, p.proname, p.prokind::text, l.lanname, "
    "pg_catalog.pg_get_function_identity_arguments(p.oid) "
    "FROM pg_catalog.pg_proc p "
    "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
    "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
    "WHERE (n.nspname <> 'pg_catalog' OR p.oid >= 16384) "
    "AND (p.prokind IN ('a', 'w') OR l.lanname NOT IN ('sql', 'plpgsql')) "
    "AND NOT (n.nspname = 'public' AND p.prokind = 'f' AND l.lanname = 'c' "
    "AND p.probin = '$libdir/pgcrypto' "
    f"AND (p.proname, pg_catalog.pg_get_function_identity_arguments(p.oid)) IN ({_PGCRYPTO_C_PROCS_SQL}) "
    "AND EXISTS (SELECT 1 FROM pg_catalog.pg_depend d "
    "JOIN pg_catalog.pg_extension e ON e.oid = d.refobjid "
    "WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
    "AND d.objid = p.oid "
    "AND d.refclassid = 'pg_catalog.pg_extension'::regclass "
    "AND d.deptype = 'e' "
    "AND e.extname = 'pgcrypto')) "
    "ORDER BY n.nspname, p.proname, p.oid"
)

SQL_CUSTOM_OPCLASSES_AND_FAMILIES = (
    "SELECT 'opclass' AS kind, n.nspname, oc.opcname FROM pg_catalog.pg_opclass oc "
    "JOIN pg_catalog.pg_namespace n ON n.oid = oc.opcnamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR oc.oid >= 16384) "
    "UNION ALL "
    "SELECT 'opfamily' AS kind, n.nspname, ofm.opfname FROM pg_catalog.pg_opfamily ofm "
    "JOIN pg_catalog.pg_namespace n ON n.oid = ofm.opfnamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR ofm.oid >= 16384) "
    "ORDER BY 1, 2, 3"
)

SQL_EXTRA_INDIRECTION_PRIMITIVES = (
    "SELECT 'language' AS kind, '' AS ns, l.lanname AS name FROM pg_catalog.pg_language l "
    "WHERE l.oid >= 16384 "
    "UNION ALL "
    "SELECT 'transform', '', pg_catalog.format_type(tr.trftype, NULL) FROM pg_catalog.pg_transform tr "
    "WHERE tr.oid >= 16384 "
    "UNION ALL "
    "SELECT 'conversion', n.nspname, cv.conname FROM pg_catalog.pg_conversion cv "
    "JOIN pg_catalog.pg_namespace n ON n.oid = cv.connamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR cv.oid >= 16384) "
    "UNION ALL "
    "SELECT 'ts_parser', n.nspname, tp.prsname FROM pg_catalog.pg_ts_parser tp "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tp.prsnamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR tp.oid >= 16384) "
    "UNION ALL "
    "SELECT 'ts_dict', n.nspname, td.dictname FROM pg_catalog.pg_ts_dict td "
    "JOIN pg_catalog.pg_namespace n ON n.oid = td.dictnamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR td.oid >= 16384) "
    "UNION ALL "
    "SELECT 'ts_template', n.nspname, tt.tmplname FROM pg_catalog.pg_ts_template tt "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tt.tmplnamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR tt.oid >= 16384) "
    "UNION ALL "
    "SELECT 'ts_config', n.nspname, tc.cfgname FROM pg_catalog.pg_ts_config tc "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tc.cfgnamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR tc.oid >= 16384) "
    "UNION ALL "
    "SELECT 'access_method', '', am.amname FROM pg_catalog.pg_am am "
    "WHERE am.oid >= 16384 "
    "UNION ALL "
    "SELECT 'collation', n.nspname, co.collname FROM pg_catalog.pg_collation co "
    "JOIN pg_catalog.pg_namespace n ON n.oid = co.collnamespace "
    "WHERE (n.nspname <> 'pg_catalog' OR co.oid >= 16384) "
    "UNION ALL "
    "SELECT 'custom_type (' || t.typtype::text || ')', n.nspname, t.typname FROM pg_catalog.pg_type t "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    "WHERE t.typtype IN ('b', 'p') AND (n.nspname <> 'pg_catalog' OR t.oid >= 16384) "
    "AND NOT (t.typarray = 0 AND t.typelem <> 0) "
    "ORDER BY 1, 2, 3"
)

SQL_EVENT_TRIGGERS = (
    "SELECT e.evtname, e.evtevent, pn.nspname || '.' || p.proname "
    "FROM pg_catalog.pg_event_trigger e "
    "JOIN pg_catalog.pg_proc p ON p.oid = e.evtfoid "
    "JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace "
    "ORDER BY e.evtname"
)

SQL_EXTENSIONS = (
    "SELECT e.extname, n.nspname FROM pg_catalog.pg_extension e "
    "JOIN pg_catalog.pg_namespace n ON n.oid = e.extnamespace ORDER BY e.extname"
)

SQL_FOREIGN_OBJECTS = (
    "SELECT 'fdw' AS kind, fdwname AS name FROM pg_catalog.pg_foreign_data_wrapper "
    "UNION ALL "
    "SELECT 'server' AS kind, srvname AS name FROM pg_catalog.pg_foreign_server "
    "UNION ALL "
    "SELECT 'foreign_table' AS kind, n.nspname || '.' || c.relname AS name "
    "FROM pg_catalog.pg_foreign_table ft "
    "JOIN pg_catalog.pg_class c ON c.oid = ft.ftrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "ORDER BY 1, 2"
)

SQL_LOGICAL_REPLICATION = (
    "SELECT 'publication' AS kind, pubname AS name FROM pg_catalog.pg_publication "
    "UNION ALL "
    "SELECT 'subscription' AS kind, subname AS name FROM pg_catalog.pg_subscription "
    "ORDER BY 1, 2"
)

SQL_TYPE_GRAPH = (
    "SELECT t.oid, tn.nspname, t.typname, t.typtype::text, "
    "t.typelem, t.typbasetype, t.typrelid, "
    "COALESCE(r1.rngsubtype, r2.rngsubtype, 0) "
    "FROM pg_catalog.pg_type t "
    "JOIN pg_catalog.pg_namespace tn ON tn.oid = t.typnamespace "
    "LEFT JOIN pg_catalog.pg_range r1 ON r1.rngtypid = t.oid "
    "LEFT JOIN pg_catalog.pg_range r2 ON r2.rngmultitypid = t.oid "
    f"WHERE {_NON_TEMP_NS.format(ns='tn.nspname')}"
)

SQL_COMPOSITE_ATTRS = (
    "SELECT a.attrelid, a.atttypid "
    "FROM pg_catalog.pg_attribute a "
    "JOIN pg_catalog.pg_class c ON c.oid = a.attrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE a.attnum > 0 AND NOT a.attisdropped "
    "AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'c') "
    f"AND {_NON_TEMP_NS.format(ns='n.nspname')} "
    "ORDER BY a.attrelid, a.attnum"
)

SQL_STANDALONE_TYPES = (
    "SELECT n.nspname, t.typname, t.typtype::text, t.oid, "
    "COALESCE(pg_catalog.pg_get_expr(t.typdefaultbin, 0), t.typdefault, '') "
    "FROM pg_catalog.pg_type t "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    "LEFT JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
    f"WHERE {_AUDITED_DDL_NS_PRED} AND ("
    "t.typtype IN ('d', 'e', 'r', 'm') "
    "OR (t.typtype = 'c' AND c.relkind = 'c') "
    "OR (t.typtype IN ('b', 'p') AND NOT (t.typarray = 0 AND t.typelem <> 0))) "
    "ORDER BY n.nspname, t.typname"
)

SQL_DOMAIN_CONSTRAINTS = (
    "SELECT n.nspname, t.typname, con.conname, pg_catalog.pg_get_constraintdef(con.oid) "
    "FROM pg_catalog.pg_constraint con "
    "JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    f"WHERE con.contypid <> 0 AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY n.nspname, t.typname, con.conname"
)

SQL_ENUM_LABELS = (
    "SELECT n.nspname, t.typname, e.enumlabel "
    "FROM pg_catalog.pg_enum e "
    "JOIN pg_catalog.pg_type t ON t.oid = e.enumtypid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} ORDER BY n.nspname, t.typname, e.enumsortorder"
)

SQL_RELATIONS = (
    "SELECT n.nspname, c.relname, c.relkind::text "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE c.relkind IN ('r', 'p', 'v', 'm', 'f', 'c', 'S') AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY n.nspname, c.relname"
)

SQL_COLUMNS = (
    "SELECT c.oid, n.nspname, c.relname, c.relkind::text, a.attname, a.atttypid, "
    "pg_catalog.format_type(a.atttypid, a.atttypmod) "
    "FROM pg_catalog.pg_attribute a "
    "JOIN pg_catalog.pg_class c ON c.oid = a.attrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE a.attnum > 0 AND NOT a.attisdropped "
    f"AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'c') AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY n.nspname, c.relname, a.attnum"
)

SQL_ATTRDEFS = (
    "SELECT n.nspname, c.relname, a.attname, a.attgenerated::text, "
    "pg_catalog.pg_get_expr(d.adbin, d.adrelid) "
    "FROM pg_catalog.pg_attrdef d "
    "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "JOIN pg_catalog.pg_attribute a ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
    f"WHERE NOT a.attisdropped AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY n.nspname, c.relname, a.attnum"
)

SQL_TABLE_CONSTRAINTS = (
    "SELECT n.nspname, c.relname, con.conname, con.contype::text, "
    "pg_catalog.pg_get_constraintdef(con.oid) "
    "FROM pg_catalog.pg_constraint con "
    "JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE con.conrelid <> 0 AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY n.nspname, c.relname, con.conname"
)

SQL_INDEXES = (
    "SELECT n.nspname, tbl.relname, idx.relname, pg_catalog.pg_get_indexdef(i.indexrelid) "
    "FROM pg_catalog.pg_index i "
    "JOIN pg_catalog.pg_class idx ON idx.oid = i.indexrelid "
    "JOIN pg_catalog.pg_class tbl ON tbl.oid = i.indrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tbl.relnamespace "
    f"WHERE tbl.relkind <> 't' AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY n.nspname, tbl.relname, idx.relname"
)

SQL_INDEX_COLUMNS = (
    "SELECT tn.nspname, tbl.relname, idx.relname, idx.relkind::text, "
    "a.attnum, a.attname, a.atttypid, "
    "pg_catalog.format_type(a.atttypid, a.atttypmod), "
    "COALESCE(ta.attname, ''), "
    "COALESCE(oc.opcintype, 0), "
    "COALESCE(pg_catalog.pg_get_expr(i.indexprs, i.indrelid), '') "
    "FROM pg_catalog.pg_index i "
    "JOIN pg_catalog.pg_class idx ON idx.oid = i.indexrelid "
    "JOIN pg_catalog.pg_class tbl ON tbl.oid = i.indrelid "
    "JOIN pg_catalog.pg_namespace tn ON tn.oid = tbl.relnamespace "
    "JOIN pg_catalog.pg_attribute a ON a.attrelid = idx.oid AND a.attnum > 0 AND NOT a.attisdropped "
    "LEFT JOIN LATERAL pg_catalog.unnest(i.indkey::int2[]) WITH ORDINALITY AS k(tbl_attnum, ord) "
    "ON k.ord = a.attnum "
    "LEFT JOIN pg_catalog.pg_attribute ta ON ta.attrelid = tbl.oid "
    "AND ta.attnum = k.tbl_attnum AND k.tbl_attnum > 0 AND NOT ta.attisdropped "
    "LEFT JOIN LATERAL pg_catalog.unnest(i.indclass::oid[]) WITH ORDINALITY AS oc_id(opclass_oid, ord) "
    "ON oc_id.ord = a.attnum "
    "LEFT JOIN pg_catalog.pg_opclass oc ON oc.oid = oc_id.opclass_oid "
    f"WHERE idx.relkind IN ('i', 'I') AND tbl.relkind <> 't' AND {_AUDITED_DDL_NS_PRED.replace('n.nspname', 'tn.nspname')} "
    "ORDER BY tn.nspname, tbl.relname, idx.relname, a.attnum"
)

SQL_FORBIDDEN_TYPE_DEPENDENTS = (
    "WITH ref_d AS MATERIALIZED ("
    "SELECT classid, objid, refclassid, refobjid FROM pg_catalog.pg_depend "
    "WHERE refclassid IN ('pg_catalog.pg_type'::regclass, 'pg_catalog.pg_proc'::regclass, 'pg_catalog.pg_operator'::regclass)"
    "), deps AS ("
    "SELECT 'class' AS dep_kind, n.nspname AS dep_ns, c.relname AS dep_name, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_class c ON d.classid = 'pg_catalog.pg_class'::regclass AND c.oid = d.objid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE c.relkind <> 't' AND {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'view/rule', n.nspname, c.relname || '.' || rw.rulename, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_rewrite rw ON d.classid = 'pg_catalog.pg_rewrite'::regclass AND rw.oid = d.objid "
    "JOIN pg_catalog.pg_class c ON c.oid = rw.ev_class "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'constraint', n.nspname, con.conname, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_constraint con ON d.classid = 'pg_catalog.pg_constraint'::regclass AND con.oid = d.objid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = con.connamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'attrdef', n.nspname, c.relname || '.' || a.attname, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_attrdef ad ON d.classid = 'pg_catalog.pg_attrdef'::regclass AND ad.oid = d.objid "
    "JOIN pg_catalog.pg_class c ON c.oid = ad.adrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "JOIN pg_catalog.pg_attribute a ON a.attrelid = ad.adrelid AND a.attnum = ad.adnum "
    f"WHERE NOT a.attisdropped AND {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'trigger', n.nspname, c.relname || '.' || tg.tgname, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_trigger tg ON d.classid = 'pg_catalog.pg_trigger'::regclass AND tg.oid = d.objid "
    "JOIN pg_catalog.pg_class c ON c.oid = tg.tgrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE NOT tg.tgisinternal AND {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'policy', n.nspname, c.relname || '.' || pol.polname, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_policy pol ON d.classid = 'pg_catalog.pg_policy'::regclass AND pol.oid = d.objid "
    "JOIN pg_catalog.pg_class c ON c.oid = pol.polrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'proc', n.nspname, pr.proname, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_proc pr ON d.classid = 'pg_catalog.pg_proc'::regclass AND pr.oid = d.objid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = pr.pronamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'type', n.nspname, tp.typname, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_type tp ON d.classid = 'pg_catalog.pg_type'::regclass AND tp.oid = d.objid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tp.typnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'statistics', n.nspname, st.stxname, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_statistic_ext st ON d.classid = 'pg_catalog.pg_statistic_ext'::regclass AND st.oid = d.objid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = st.stxnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'operator', n.nspname, op.oprname, d.refclassid, d.refobjid "
    "FROM ref_d d "
    "JOIN pg_catalog.pg_operator op ON d.classid = 'pg_catalog.pg_operator'::regclass AND op.oid = d.objid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = op.oprnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED}"
    ") "
    "SELECT dep.dep_kind, dep.dep_ns, dep.dep_name, 'type' AS ref_kind, "
    "tn.nspname || '.' || rt.typname AS ref_name, "
    "ARRAY[rt.oid]::oid[] AS ref_type_oids "
    "FROM deps dep "
    "JOIN pg_catalog.pg_type rt ON dep.refclassid = 'pg_catalog.pg_type'::regclass AND rt.oid = dep.refobjid "
    "JOIN pg_catalog.pg_namespace tn ON tn.oid = rt.typnamespace "
    "UNION ALL "
    "SELECT dep.dep_kind, dep.dep_ns, dep.dep_name, 'proc', "
    "pn.nspname || '.' || rp.proname, "
    "(ARRAY[rp.prorettype]::oid[] || COALESCE(rp.proallargtypes, rp.proargtypes::oid[])) "
    "FROM deps dep "
    "JOIN pg_catalog.pg_proc rp ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
    "JOIN pg_catalog.pg_namespace pn ON pn.oid = rp.pronamespace "
    "UNION ALL "
    "SELECT dep.dep_kind, dep.dep_ns, dep.dep_name, 'operator', "
    "on_.nspname || '.' || ro.oprname, "
    "ARRAY[ro.oprleft, ro.oprright, ro.oprresult]::oid[] "
    "FROM deps dep "
    "JOIN pg_catalog.pg_operator ro ON dep.refclassid = 'pg_catalog.pg_operator'::regclass AND ro.oid = dep.refobjid "
    "JOIN pg_catalog.pg_namespace on_ ON on_.oid = ro.oprnamespace "
    "ORDER BY 1, 2, 3, 4, 5"
)

SQL_PARTITIONS = (
    "SELECT 'partkey' AS kind, n.nspname, c.relname, COALESCE(pg_catalog.pg_get_partkeydef(c.oid), '') "
    "FROM pg_catalog.pg_partitioned_table pt "
    "JOIN pg_catalog.pg_class c ON c.oid = pt.partrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} "
    "UNION ALL "
    "SELECT 'partbound' AS kind, n.nspname, c.relname, COALESCE(pg_catalog.pg_get_expr(c.relpartbound, c.oid), '') "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE c.relispartition AND c.relpartbound IS NOT NULL AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY 1, 2, 3"
)

SQL_STATISTICS_EXT = (
    "SELECT n.nspname, c.relname, s.stxname, pg_catalog.pg_get_statisticsobjdef(s.oid) "
    "FROM pg_catalog.pg_statistic_ext s "
    "JOIN pg_catalog.pg_class c ON c.oid = s.stxrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = s.stxnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} ORDER BY n.nspname, c.relname, s.stxname"
)

SQL_VIEWS_AND_MATVIEWS = (
    "SELECT n.nspname, c.relname, c.relkind::text, pg_catalog.pg_get_viewdef(c.oid, true) "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE c.relkind IN ('v', 'm') AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY n.nspname, c.relname"
)

SQL_POLICIES = (
    "SELECT n.nspname, c.relname, p.polname, "
    "COALESCE(pg_catalog.pg_get_expr(p.polqual, p.polrelid), ''), "
    "COALESCE(pg_catalog.pg_get_expr(p.polwithcheck, p.polrelid), '') "
    "FROM pg_catalog.pg_policy p "
    "JOIN pg_catalog.pg_class c ON c.oid = p.polrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE {_AUDITED_DDL_NS_PRED} ORDER BY n.nspname, c.relname, p.polname"
)

SQL_FUNCTIONS = (
    "SELECT n.nspname, p.proname, p.prokind::text, l.lanname, "
    "pg_catalog.pg_get_function_arguments(p.oid), "
    "COALESCE(pg_catalog.pg_get_function_result(p.oid), ''), "
    "COALESCE(p.proconfig, ARRAY[]::text[]), "
    "CASE WHEN p.prosqlbody IS NOT NULL AND p.prokind <> 'a' "
    "THEN pg_catalog.pg_get_functiondef(p.oid) "
    "ELSE COALESCE(p.prosrc, '') END, "
    "p.prorettype, "
    "COALESCE(p.proallargtypes, p.proargtypes::oid[]), "
    "pg_catalog.pg_get_function_identity_arguments(p.oid) "
    "FROM pg_catalog.pg_proc p "
    "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
    "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
    f"WHERE {_AUDITED_DDL_NS_PRED} ORDER BY n.nspname, p.proname, p.oid"
)

SQL_TRIGGERS = (
    "SELECT n.nspname, c.relname, t.tgname, pg_catalog.pg_get_triggerdef(t.oid) "
    "FROM pg_catalog.pg_trigger t "
    "JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE NOT t.tgisinternal AND {_AUDITED_DDL_NS_PRED} "
    "ORDER BY n.nspname, c.relname, t.tgname"
)


# ── Core closed-positive live PG18 catalog auditor ───────────────────────────

def _fetch(conn, sql: str) -> list[tuple]:
    with conn.cursor() as cur:
        cur.execute(sql)
        return list(cur.fetchall())


def _load_type_graph(conn) -> tuple[dict[int, TypeInfo], dict[int, list[int]], list[tuple]]:
    type_map: dict[int, TypeInfo] = {
        oid: TypeInfo(oid, ns, name, typtype, typelem, typbasetype, typrelid, rngsubtype)
        for oid, ns, name, typtype, typelem, typbasetype, typrelid, rngsubtype
        in _fetch(conn, SQL_TYPE_GRAPH)
    }
    composite_attrs: dict[int, list[int]] = {}
    for relid, atttypid in _fetch(conn, SQL_COMPOSITE_ATTRS):
        composite_attrs.setdefault(relid, []).append(atttypid)
    columns = _fetch(conn, SQL_COLUMNS)
    return type_map, composite_attrs, columns


def live_json_columns(conn) -> set[tuple[str, str, str]]:
    """Return every `(schema, relation, column)` in non-system schemas whose
    transitively unwrapped type contains `json` or `jsonb`."""
    type_map, composite_attrs, columns = _load_type_graph(conn)
    found: set[tuple[str, str, str]] = set()
    for _relid, ns, rel, _relkind, att, atttypid, _fmt in columns:
        unwrapped = unwrap_underlying_types(atttypid, type_map, composite_attrs)
        if any(tname in _JSON_LEAF_TYPES for _tns, tname in unwrapped):
            found.add((ns, rel, att))
    return found


def _parse_search_path_parts(dv: str) -> tuple[list[str], list[str]]:
    """Parse comma-separated `search_path` schemas without stripping inner
    spaces inside quoted identifiers. Returns `(schemas, parse_errors)`."""
    if not _EDGE_WS_RE.sub("", dv):
        return [], []
    schemas: list[str] = []
    errors: list[str] = []
    for raw_part in dv.split(","):
        trimmed = _EDGE_WS_RE.sub("", raw_part)
        if not trimmed:
            errors.append(f"empty search_path entry in {dv!r}")
            continue
        if trimmed[0] == '"':
            if len(trimmed) < 2 or trimmed[-1] != '"':
                errors.append(f"malformed quoted search_path entry {trimmed!r}")
                continue
            inner = trimmed[1:-1].replace('""', '"')
            if not inner:
                errors.append(f"empty quoted search_path entry {trimmed!r}")
                continue
            schemas.append(inner)
        else:
            schemas.append(trimmed.casefold())
    return schemas, errors


def _audit_guc_config(
    raw_cfg: object,
    context: str,
    forbidden_procs: frozenset[str] = frozenset(),
) -> list[str]:
    """Audit `pg_proc.proconfig` or `pg_db_role_setting.setconfig` entries:
    enforce closed-positive `ALLOWED_CATALOG_GUCS` allowlist, block all
    `FORBIDDEN_LEXER_GUCS`, pin `search_path` schemas & `pg_temp` ordering,
    and decode JSON/JSONPath/E-string/U-escape sequences on GUC values before
    forbidden-term matching."""
    entries: list[str]
    if not raw_cfg:
        return []
    if isinstance(raw_cfg, str):
        entries = [e for e in raw_cfg.split("; ") if e]
    else:
        entries = [str(e) for e in raw_cfg if e]
    issues: list[str] = []
    for entry in entries:
        key, _sep, val = entry.partition("=")
        key_norm = _EDGE_WS_RE.sub("", _normalize_identifier_text(key)).casefold()
        decoded_vals = {
            val,
            _decode_e_string(val),
            _decode_json_unicode_escapes(val),
            _decode_u_escape(val, "\\"),
        }
        if key_norm in FORBIDDEN_LEXER_GUCS:
            issues.append(f"unsafe GUC setting ({key_norm}={val!r}) on {context}")
        elif key_norm not in ALLOWED_CATALOG_GUCS:
            issues.append(f"unallowlisted GUC setting ({key_norm}={val!r}) on {context}")
        elif key_norm == "search_path":
            for dv in sorted(decoded_vals):
                schemas, parse_errors = _parse_search_path_parts(dv)
                for err in parse_errors:
                    issues.append(f"invalid search_path ({err}) on {context}")
                for part in schemas:
                    if part not in ALLOWED_SEARCH_PATH_SCHEMAS:
                        issues.append(f"unallowlisted search_path schema {part!r} on {context}")
                for idx, part in enumerate(schemas):
                    if part == "pg_temp":
                        if idx != len(schemas) - 1 or "pg_catalog" not in schemas[:idx]:
                            issues.append(
                                f"unsafe search_path pg_temp ordering ({dv!r}) on {context}"
                            )
        bad_guc_set: set[str] = set()
        for candidate in (entry, *sorted(decoded_vals)):
            bad_guc_set.update(find_forbidden_location_terms(candidate, is_sql=False))
            bad_guc_set.update(
                find_forbidden_location_terms(candidate, is_sql=True, forbidden_procs=forbidden_procs)
            )
        if bad_guc_set:
            issues.append(f"forbidden GUC term on {context}: {entry!r} matched {sorted(bad_guc_set)}")
    return issues


def _check_user_ascii_ident(ns: str, kind: str, name: str, qual: str, violations: list[str]) -> None:
    """Enforce closed-positive `^[a-z0-9_]+$` ASCII policy on all user-schema
    catalog identifiers (excluding `pg_catalog` and `information_schema`)."""
    if ns in ("pg_catalog", "information_schema"):
        return
    if not _ASCII_USER_IDENT_RE.fullmatch(name):
        violations.append(f"non-ascii/non-canonical user identifier ({kind}): {qual!r}")


def audit_live_catalog(conn) -> list[str]:
    """Audit live PostgreSQL 18 system catalogs against closed-positive
    person-location invariants. Returns sorted violation descriptions (`[]`
    when clean)."""
    violations: list[str] = []

    # ── Invariant 1: Zero unallowlisted indirection primitives & sys tampering ─
    session_gucs: dict[str, str] = {
        str(name).casefold(): str(val)
        for name, val in _fetch(conn, SQL_SESSION_GUCS)
    }
    if session_gucs.get("standard_conforming_strings", "").casefold() != "on":
        violations.append(
            f"unsafe session setting: standard_conforming_strings={session_gucs.get('standard_conforming_strings', '')!r} (must be 'on')"
        )
    if session_gucs.get("allow_system_table_mods", "").casefold() != "off":
        violations.append(
            f"unsafe session setting: allow_system_table_mods={session_gucs.get('allow_system_table_mods', '')!r} (must be 'off')"
        )
    if session_gucs.get("backslash_quote", "").casefold() not in ("safe_encoding", "off"):
        violations.append(
            f"unsafe session setting: backslash_quote={session_gucs.get('backslash_quote', '')!r} (must be 'safe_encoding' or 'off')"
        )
    if session_gucs.get("escape_string_warning", "").casefold() != "on":
        violations.append(
            f"unsafe session setting: escape_string_warning={session_gucs.get('escape_string_warning', '')!r} (must be 'on')"
        )
    if _EDGE_WS_RE.sub("", session_gucs.get("local_preload_libraries", "")):
        violations.append(
            f"unsafe session setting: local_preload_libraries={session_gucs.get('local_preload_libraries', '')!r} (must be empty)"
        )
    if _EDGE_WS_RE.sub("", session_gucs.get("session_preload_libraries", "")):
        violations.append(
            f"unsafe session setting: session_preload_libraries={session_gucs.get('session_preload_libraries', '')!r} (must be empty)"
        )
    if _EDGE_WS_RE.sub("", session_gucs.get("dynamic_library_path", "")) != "$libdir":
        violations.append(
            f"unsafe session setting: dynamic_library_path={session_gucs.get('dynamic_library_path', '')!r} (must be '$libdir')"
        )
    shared_preload = session_gucs.get("shared_preload_libraries", "")
    if _FORBIDDEN_PRELOAD_LIB_RE.search(shared_preload) or find_forbidden_location_terms(shared_preload):
        violations.append(
            f"unsafe session setting: shared_preload_libraries={shared_preload!r} contains forbidden library"
        )
    for kind, toast_rel, detail in _fetch(conn, SQL_TOAST_TABLE_ANOMALIES):
        violations.append(f"tampered pg_toast table ({kind}): pg_toast.{toast_rel} -> {detail}")
    for kind, ns, name in _fetch(conn, SQL_SYSTEM_SCHEMA_USER_OBJECTS):
        violations.append(f"unallowlisted system-schema object ({kind}): {ns}.{name}")
    for ns, oprname, left_t, right_t, opcode in _fetch(conn, SQL_CUSTOM_OPERATORS):
        violations.append(f"unallowlisted operator: {ns}.{oprname}({left_t}, {right_t}) -> {opcode}")
    for src_t, dst_t, method, fn in _fetch(conn, SQL_CUSTOM_CASTS):
        violations.append(f"unallowlisted cast: ({src_t} AS {dst_t}) method={method} fn={fn or '<none>'}")
    for ns, rel, rulename, ruledef in _fetch(conn, SQL_NON_RETURN_RULES):
        violations.append(f"unallowlisted rewrite rule: {ns}.{rel}.{rulename} ({ruledef})")
    for ns, proname, prokind, lanname, args in _fetch(conn, SQL_DISALLOWED_PROCS):
        tag = "aggregate" if prokind == "a" else f"proc ({prokind}/{lanname})"
        violations.append(f"unallowlisted {tag}: {ns}.{proname}({args})")
    for kind, ns, name in _fetch(conn, SQL_CUSTOM_OPCLASSES_AND_FAMILIES):
        violations.append(f"unallowlisted {kind}: {ns}.{name}")
    for kind, ns, name in _fetch(conn, SQL_EXTRA_INDIRECTION_PRIMITIVES):
        qual = f"{ns}.{name}" if ns else name
        violations.append(f"unallowlisted {kind}: {qual}")
    for evtname, evtevent, fn_name in _fetch(conn, SQL_EVENT_TRIGGERS):
        if (evtname, evtevent, fn_name) not in ALLOWED_EVENT_TRIGGERS:
            violations.append(f"unallowlisted event trigger: {evtname} ON {evtevent} -> {fn_name}")
    for extname, ns in _fetch(conn, SQL_EXTENSIONS):
        if (extname, ns) not in ALLOWED_EXTENSIONS:
            violations.append(f"unallowlisted extension: {extname} (schema {ns})")
    for kind, name in _fetch(conn, SQL_FOREIGN_OBJECTS):
        violations.append(f"unallowlisted foreign object ({kind}): {name}")
    for kind, name in _fetch(conn, SQL_LOGICAL_REPLICATION):
        violations.append(f"unallowlisted logical replication ({kind}): {name}")

    # ── Invariant 2: Closed schemas, types, columns, JSONB & DDL expressions ─
    for (ns,) in _fetch(conn, SQL_NON_SYSTEM_SCHEMAS):
        if ns not in ALLOWED_SCHEMAS:
            violations.append(f"unallowlisted schema: {ns}")

    type_map, composite_attrs, columns = _load_type_graph(conn)
    pseudo_type_names: set[str] = {
        info.name for info in type_map.values() if info.typtype == "p"
    } | {"record", "_record"}
    forbidden_type_oids: dict[int, list[str]] = {}
    json_type_oids: set[int] = set()
    for oid in type_map:
        unwrapped_oid = unwrap_underlying_types(oid, type_map, composite_attrs)
        bad_oid_types = sorted({tname for _tns, tname in unwrapped_oid if tname in FORBIDDEN_COLUMN_TYPES})
        if bad_oid_types:
            forbidden_type_oids[oid] = bad_oid_types
        if any(tname in _JSON_LEAF_TYPES for _tns, tname in unwrapped_oid):
            json_type_oids.add(oid)
    json_type_names: frozenset[str] = frozenset(
        type_map[oid].name.casefold()
        for oid in json_type_oids
        if oid in type_map and type_map[oid].name
    )

    # Live catalog derivation of built-in `pg_catalog` functions whose EVERY
    # overload touches a forbidden spatial/network type (`box_contain_pt`,
    # `box_in`, `point_in`, `inet_in`, `cidr_in`, `network_sub`, etc.), closing
    # PostgreSQL's pinned-OID omission from `pg_depend` without flagging
    # generic/polymorphic overloads like `max`, `min`, `length`, `text`, `trunc`.
    # Also collect JSON/JSONB-returning procs (both pg_catalog & audited user
    # functions) to catch polymorphic `hash/array_ops` expression indexes.
    proc_has_forbidden: dict[str, bool] = {}
    proc_has_clean: dict[str, bool] = {}
    proc_ret_json: dict[str, bool] = {}
    proc_ret_non_json: dict[str, bool] = {}
    for proname, ret_oid, arg_oids in _fetch(conn, SQL_BUILTIN_FORBIDDEN_TYPE_PROCS):
        oids = [o for o in (ret_oid, *(arg_oids or ())) if o]
        low_name = proname.casefold()
        if any(o in forbidden_type_oids for o in oids):
            proc_has_forbidden[low_name] = True
        else:
            proc_has_clean[low_name] = True
        if ret_oid and ret_oid in json_type_oids:
            proc_ret_json[low_name] = True
        else:
            proc_ret_non_json[low_name] = True
    builtin_forbidden_procs: frozenset[str] = frozenset(
        name for name in proc_has_forbidden if not proc_has_clean.get(name, False)
    )
    function_rows = _fetch(conn, SQL_FUNCTIONS)
    json_returning_procs_set: set[str] = {
        name for name in proc_ret_json if not proc_ret_non_json.get(name, False)
    }
    for row in function_rows:
        if len(row) == 11 and row[8] and row[8] in json_type_oids:
            json_returning_procs_set.add(str(row[1]).casefold())
    json_returning_procs: frozenset[str] = frozenset(json_returning_procs_set)

    for datname, rolname, setconfig in _fetch(conn, SQL_DB_ROLE_SETTINGS):
        violations.extend(
            _audit_guc_config(
                setconfig,
                f"db_role_setting ({datname}/{rolname})",
                forbidden_procs=builtin_forbidden_procs,
            )
        )

    # Unconditional `information_schema` base-table pin (no `oid >= 16384` exemption)
    info_schema_cols: dict[str, set[str]] = {}
    for relname, relkind, attname, atttypid, fmt_type in _fetch(conn, SQL_INFO_SCHEMA_TABLE_COLUMNS):
        col_set = info_schema_cols.setdefault(relname, set())
        if attname is not None:
            col_set.add(attname)
            if atttypid is not None:
                unwrapped_is = unwrap_underlying_types(atttypid, type_map, composite_attrs)
                unresolved_is = sorted(tname for tns, tname in unwrapped_is if tns == _UNRESOLVED_NS)
                if unresolved_is:
                    violations.append(f"unresolved type oid on information_schema.{relname}.{attname}: {unresolved_is}")
                bad_types_is = sorted({tname for _tns, tname in unwrapped_is if tname in FORBIDDEN_COLUMN_TYPES})
                if bad_types_is:
                    violations.append(
                        f"forbidden column type ({relkind}): information_schema.{relname}.{attname} "
                        f"({fmt_type}) unwraps to {bad_types_is}"
                    )
                bad_pseudo_is = sorted({tname for _tns, tname in unwrapped_is if tname in pseudo_type_names})
                if bad_pseudo_is:
                    violations.append(
                        f"forbidden pseudo-type column ({relkind}): information_schema.{relname}.{attname} "
                        f"({fmt_type}) unwraps to {bad_pseudo_is}"
                    )
                if any(tname in _JSON_LEAF_TYPES for _tns, tname in unwrapped_is):
                    violations.append(
                        f"unallowlisted json/jsonb column ({relkind}): information_schema.{relname}.{attname} ({fmt_type})"
                    )
    for relname in sorted(set(info_schema_cols) - set(ALLOWED_INFO_SCHEMA_TABLES)):
        violations.append(f"unallowlisted information_schema table: information_schema.{relname}")
    for relname, expected_cols in sorted(ALLOWED_INFO_SCHEMA_TABLES.items()):
        actual_cols = info_schema_cols.get(relname)
        if actual_cols is None:
            violations.append(f"missing information_schema table: information_schema.{relname}")
        elif actual_cols != expected_cols:
            added = sorted(actual_cols - expected_cols)
            missing = sorted(expected_cols - actual_cols)
            violations.append(
                f"tampered information_schema table columns: information_schema.{relname} "
                f"added={added} missing={missing}"
            )

    for ns, typname, typtype, typoid, typdefault in _fetch(conn, SQL_STANDALONE_TYPES):
        _check_user_ascii_ident(ns, f"type/{typtype}", typname, f"{ns}.{typname}", violations)
        bad_name = find_forbidden_location_terms(typname)
        if bad_name:
            violations.append(f"forbidden type name ({typtype}): {ns}.{typname} matched {bad_name}")
        bad_def = find_forbidden_location_terms(typdefault or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        if bad_def:
            violations.append(f"forbidden domain default: {ns}.{typname} matched {bad_def}")
        unwrapped = unwrap_underlying_types(typoid, type_map, composite_attrs)
        unresolved = sorted(tname for tns, tname in unwrapped if tns == _UNRESOLVED_NS)
        if unresolved:
            violations.append(f"unresolved type oid on {ns}.{typname} ({typtype}): {unresolved}")
        bad_types = sorted({tname for _tns, tname in unwrapped if tname in FORBIDDEN_COLUMN_TYPES})
        if bad_types:
            violations.append(f"forbidden underlying type on {ns}.{typname} ({typtype}): {bad_types}")
        bad_pseudo = sorted({tname for _tns, tname in unwrapped if tname in pseudo_type_names})
        if bad_pseudo:
            violations.append(f"forbidden pseudo-type on {ns}.{typname} ({typtype}): {bad_pseudo}")
        if any(tname in _JSON_LEAF_TYPES for _tns, tname in unwrapped):
            violations.append(f"unallowlisted json/jsonb standalone type ({typtype}): {ns}.{typname}")

    for ns, typname, conname, condef in _fetch(conn, SQL_DOMAIN_CONSTRAINTS):
        _check_user_ascii_ident(ns, "domain_constraint", conname, f"{ns}.{typname}.{conname}", violations)
        bad = sorted(set(
            find_forbidden_location_terms(conname)
            + find_forbidden_location_terms(condef, is_sql=True, forbidden_procs=builtin_forbidden_procs)
        ))
        if bad:
            violations.append(f"forbidden domain constraint: {ns}.{typname}.{conname} matched {bad}")

    for ns, typname, label in _fetch(conn, SQL_ENUM_LABELS):
        _check_user_ascii_ident(ns, "enum_label", label, f"{ns}.{typname}.{label}", violations)
        bad = find_forbidden_location_terms(label)
        if bad:
            violations.append(f"forbidden enum label: {ns}.{typname} label {label!r} matched {bad}")

    for ns, relname, relkind in _fetch(conn, SQL_RELATIONS):
        _check_user_ascii_ident(ns, f"relation/{relkind}", relname, f"{ns}.{relname}", violations)
        bad = find_forbidden_location_terms(relname)
        if bad:
            violations.append(f"forbidden relation name ({relkind}): {ns}.{relname} matched {bad}")

    for _relid, ns, relname, relkind, attname, atttypid, fmt_type in columns:
        _check_user_ascii_ident(ns, f"column/{relkind}", attname, f"{ns}.{relname}.{attname}", violations)
        allowed_col_terms = (
            ALLOWED_INFO_SCHEMA_VIEW_LOCATOR_TERMS.get((ns, relname), frozenset())
            if relkind == "v"
            else frozenset()
        )
        bad_col = [t for t in find_forbidden_location_terms(attname) if t not in allowed_col_terms]
        if bad_col:
            violations.append(f"forbidden column name ({relkind}): {ns}.{relname}.{attname} matched {bad_col}")
        unwrapped = unwrap_underlying_types(atttypid, type_map, composite_attrs)
        unresolved = sorted(tname for tns, tname in unwrapped if tns == _UNRESOLVED_NS)
        if unresolved:
            violations.append(f"unresolved type oid on {ns}.{relname}.{attname}: {unresolved}")
        bad_types = sorted({tname for _tns, tname in unwrapped if tname in FORBIDDEN_COLUMN_TYPES})
        if bad_types:
            violations.append(
                f"forbidden column type ({relkind}): {ns}.{relname}.{attname} ({fmt_type}) unwraps to {bad_types}"
            )
        bad_pseudo = sorted({tname for _tns, tname in unwrapped if tname in pseudo_type_names})
        if bad_pseudo:
            violations.append(
                f"forbidden pseudo-type column ({relkind}): {ns}.{relname}.{attname} ({fmt_type}) unwraps to {bad_pseudo}"
            )
        if any(tname in _JSON_LEAF_TYPES for _tns, tname in unwrapped):
            if (ns, relname, attname) not in ALLOWED_JSON_COLUMNS:
                violations.append(f"unallowlisted json/jsonb column ({relkind}): {ns}.{relname}.{attname} ({fmt_type})")

    for ns, relname, attname, attgenerated, expr in _fetch(conn, SQL_ATTRDEFS):
        bad = find_forbidden_location_terms(expr or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        if bad:
            kind = "generated" if attgenerated else "default"
            violations.append(f"forbidden column {kind} expr: {ns}.{relname}.{attname} matched {bad}")

    for ns, relname, conname, contype, condef in _fetch(conn, SQL_TABLE_CONSTRAINTS):
        _check_user_ascii_ident(ns, f"constraint/{contype}", conname, f"{ns}.{relname}.{conname}", violations)
        bad = sorted(set(
            find_forbidden_location_terms(conname)
            + find_forbidden_location_terms(condef or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        ))
        if bad:
            violations.append(f"forbidden table constraint ({contype}): {ns}.{relname}.{conname} matched {bad}")

    for ns, tblname, idxname, idxdef in _fetch(conn, SQL_INDEXES):
        _check_user_ascii_ident(ns, "index", idxname, f"{ns}.{tblname}.{idxname}", violations)
        bad = sorted(set(
            find_forbidden_location_terms(idxname)
            + find_forbidden_location_terms(idxdef or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        ))
        if bad:
            violations.append(f"forbidden index: {ns}.{tblname}.{idxname} matched {bad}")

    poly_expr_indexes: set[tuple[str, str]] = set()
    for row in _fetch(conn, SQL_INDEX_COLUMNS):
        if len(row) == 11:
            tn, tblname, idxname, relkind, attnum, attname, atttypid, fmt_type, tbl_attname, opcintype, indexprs = row
        elif len(row) == 10:
            tn, tblname, idxname, relkind, attnum, attname, atttypid, fmt_type, tbl_attname, opcintype = row
            indexprs = ""
        else:
            tn, tblname, idxname, relkind, attnum, attname, atttypid, fmt_type, tbl_attname = row
            opcintype, indexprs = 0, ""
        unwrapped_att = unwrap_underlying_types(atttypid, type_map, composite_attrs)
        unwrapped_opc = unwrap_underlying_types(opcintype, type_map, composite_attrs) if opcintype else set()
        unwrapped_all = unwrapped_att | unwrapped_opc
        unresolved_idx = sorted(tname for tns, tname in unwrapped_all if tns == _UNRESOLVED_NS)
        if unresolved_idx:
            violations.append(
                f"unresolved type oid on index {tn}.{tblname}.{idxname}[{attnum}] ({attname}): {unresolved_idx}"
            )
        bad_idx_types = sorted({tname for _tns, tname in unwrapped_all if tname in FORBIDDEN_COLUMN_TYPES})
        if bad_idx_types:
            violations.append(
                f"forbidden index column type ({relkind}): {tn}.{tblname}.{idxname}[{attnum}] "
                f"({fmt_type}) unwraps to {bad_idx_types}"
            )
        bad_idx_pseudo = sorted(
            {tname for _tns, tname in unwrapped_att if tname in pseudo_type_names}
            | {tname for _tns, tname in unwrapped_opc if tname in ("record", "_record")}
        )
        if bad_idx_pseudo:
            violations.append(
                f"forbidden pseudo-type index column ({relkind}): {tn}.{tblname}.{idxname}[{attnum}] "
                f"({fmt_type}) unwraps to {bad_idx_pseudo}"
            )
        opc_is_poly_or_unresolved = (
            not opcintype
            or any(tns == _UNRESOLVED_NS for tns, _tname in unwrapped_opc)
            or any(tname in pseudo_type_names for _tns, tname in unwrapped_opc)
        )
        if not tbl_attname and opc_is_poly_or_unresolved:
            poly_expr_indexes.add((tn, idxname))
        if any(tname in _JSON_LEAF_TYPES for _tns, tname in unwrapped_all):
            if not tbl_attname or (tn, tblname, tbl_attname) not in ALLOWED_JSON_COLUMNS:
                violations.append(
                    f"unallowlisted json/jsonb index column ({relkind}): {tn}.{tblname}.{idxname}[{attnum}] ({fmt_type})"
                )
        elif not tbl_attname and indexprs and opc_is_poly_or_unresolved:
            bad_expr_json = _find_sql_json_type_refs(
                indexprs, json_procs=json_returning_procs, json_types=json_type_names
            )
            if bad_expr_json:
                violations.append(
                    f"unallowlisted json/jsonb index column ({relkind}): "
                    f"{tn}.{tblname}.{idxname}[{attnum}] ({fmt_type}, expr={bad_expr_json})"
                )
            bad_expr_terms = find_forbidden_location_terms(
                indexprs, is_sql=True, forbidden_procs=builtin_forbidden_procs
            )
            if bad_expr_terms:
                violations.append(
                    f"forbidden index column expr ({relkind}): "
                    f"{tn}.{tblname}.{idxname}[{attnum}] matched {bad_expr_terms}"
                )

    for dep_kind, dep_ns, dep_name, ref_kind, ref_name, ref_type_oids in _fetch(conn, SQL_FORBIDDEN_TYPE_DEPENDENTS):
        matched_types: set[str] = set()
        matched_json = False
        for r_oid in ref_type_oids or ():
            if not r_oid:
                continue
            if r_oid in forbidden_type_oids:
                matched_types.update(forbidden_type_oids[r_oid])
            if (
                dep_kind == "class"
                and (dep_ns, dep_name) in poly_expr_indexes
                and r_oid in json_type_oids
            ):
                matched_json = True
        if matched_types:
            violations.append(
                f"forbidden type dependency ({dep_kind}): {dep_ns}.{dep_name} "
                f"references {ref_kind} {ref_name} ({sorted(matched_types)})"
            )
        if matched_json:
            violations.append(
                f"unallowlisted json/jsonb index dependency ({dep_kind}): {dep_ns}.{dep_name} "
                f"references {ref_kind} {ref_name}"
            )

    for kind, ns, relname, expr in _fetch(conn, SQL_PARTITIONS):
        bad = find_forbidden_location_terms(expr or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        if bad:
            violations.append(f"forbidden partition {kind}: {ns}.{relname} matched {bad}")

    for ns, tblname, stxname, stxdef in _fetch(conn, SQL_STATISTICS_EXT):
        _check_user_ascii_ident(ns, "statistics", stxname, f"{ns}.{tblname}.{stxname}", violations)
        bad = sorted(set(
            find_forbidden_location_terms(stxname)
            + find_forbidden_location_terms(stxdef or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        ))
        if bad:
            violations.append(f"forbidden statistics: {ns}.{tblname}.{stxname} matched {bad}")

    for ns, viewname, relkind, viewdef in _fetch(conn, SQL_VIEWS_AND_MATVIEWS):
        allowed_view_terms = (
            ALLOWED_INFO_SCHEMA_VIEW_LOCATOR_TERMS.get((ns, viewname), frozenset())
            if relkind == "v"
            else frozenset()
        )
        bad = [
            t for t in find_forbidden_location_terms(viewdef or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
            if t not in allowed_view_terms
        ]
        if bad:
            kind = "matview" if relkind == "m" else "view"
            violations.append(f"forbidden {kind} definition: {ns}.{viewname} matched {bad}")

    for ns, relname, polname, polqual, polwithcheck in _fetch(conn, SQL_POLICIES):
        _check_user_ascii_ident(ns, "policy", polname, f"{ns}.{relname}.{polname}", violations)
        bad = sorted(set(
            find_forbidden_location_terms(polname)
            + find_forbidden_location_terms(polqual or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
            + find_forbidden_location_terms(polwithcheck or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        ))
        if bad:
            violations.append(f"forbidden RLS policy: {ns}.{relname}.{polname} matched {bad}")

    for row in function_rows:
        if len(row) == 11:
            ns, proname, prokind, lanname, args, ret, cfg, body, ret_oid, arg_oids, id_args = row
        else:
            ns, proname, prokind, lanname, args, ret, cfg, body = row
            ret_oid, arg_oids, id_args = 0, (), args or ""
        _check_user_ascii_ident(ns, f"function/{prokind}", proname, f"{ns}.{proname}", violations)
        violations.extend(
            _audit_guc_config(cfg, f"function {ns}.{proname}({args})", forbidden_procs=builtin_forbidden_procs)
        )
        bad = sorted(set(
            find_forbidden_location_terms(proname)
            + find_forbidden_location_terms(args or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
            + find_forbidden_location_terms(ret or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
            + find_forbidden_location_terms(body or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        ))
        if bad:
            violations.append(f"forbidden function ({prokind}/{lanname}): {ns}.{proname}({args}) matched {bad}")
        if ret_oid:
            unwrapped_ret = unwrap_underlying_types(ret_oid, type_map, composite_attrs)
            unresolved_ret = sorted(tname for tns, tname in unwrapped_ret if tns == _UNRESOLVED_NS)
            if unresolved_ret:
                violations.append(f"unresolved return type oid on function {ns}.{proname}({args}): {unresolved_ret}")
            bad_ret_types = sorted({tname for _tns, tname in unwrapped_ret if tname in FORBIDDEN_COLUMN_TYPES})
            if bad_ret_types:
                violations.append(
                    f"forbidden function return type ({prokind}/{lanname}): {ns}.{proname}({args}) unwraps to {bad_ret_types}"
                )
            if any(tname in ("record", "_record") for _tns, tname in unwrapped_ret):
                if (ns, proname, id_args or "") not in ALLOWED_RECORD_RETURNING_FUNCS:
                    violations.append(
                        f"forbidden record return type ({prokind}/{lanname}): {ns}.{proname}({args})"
                    )
        for arg_oid in arg_oids or ():
            unwrapped_arg = unwrap_underlying_types(arg_oid, type_map, composite_attrs)
            unresolved_arg = sorted(tname for tns, tname in unwrapped_arg if tns == _UNRESOLVED_NS)
            if unresolved_arg:
                violations.append(f"unresolved arg type oid on function {ns}.{proname}({args}): {unresolved_arg}")
            bad_arg_types = sorted({tname for _tns, tname in unwrapped_arg if tname in FORBIDDEN_COLUMN_TYPES})
            if bad_arg_types:
                violations.append(
                    f"forbidden function arg type ({prokind}/{lanname}): {ns}.{proname}({args}) unwraps to {bad_arg_types}"
                )
            if any(tname in ("record", "_record") for _tns, tname in unwrapped_arg):
                violations.append(
                    f"forbidden record arg type ({prokind}/{lanname}): {ns}.{proname}({args})"
                )

    for ns, relname, tgname, tgdef in _fetch(conn, SQL_TRIGGERS):
        _check_user_ascii_ident(ns, "trigger", tgname, f"{ns}.{relname}.{tgname}", violations)
        bad = sorted(set(
            find_forbidden_location_terms(tgname)
            + find_forbidden_location_terms(tgdef or "", is_sql=True, forbidden_procs=builtin_forbidden_procs)
        ))
        if bad:
            violations.append(f"forbidden trigger: {ns}.{relname}.{tgname} matched {bad}")

    return sorted(violations)


# ── Zero-DB unit tests (fake cursor) ─────────────────────────────────────────

class _FakeCursor:
    def __init__(self, responses: dict[str, list[tuple]]) -> None:
        self._responses = responses
        self._rows: list[tuple] = []

    def __enter__(self) -> _FakeCursor:
        return self

    def __exit__(self, *_exc) -> None:
        return None

    def execute(self, sql: str) -> None:
        if sql not in self._responses:
            raise AssertionError(f"unexpected SQL query in fake cursor: {sql[:80]!r}")
        self._rows = list(self._responses[sql])

    def fetchall(self) -> list[tuple]:
        return list(self._rows)


_DEFAULT_SESSION_GUCS: list[tuple[str, str]] = [
    ("allow_system_table_mods", "off"),
    ("backslash_quote", "safe_encoding"),
    ("dynamic_library_path", "$libdir"),
    ("escape_string_warning", "on"),
    ("local_preload_libraries", ""),
    ("session_preload_libraries", ""),
    ("shared_preload_libraries", ""),
    ("standard_conforming_strings", "on"),
]


class _FakeConn:
    def __init__(self, overrides: dict[str, list[tuple]] | None = None) -> None:
        self._responses: dict[str, list[tuple]] = {
            SQL_NON_SYSTEM_SCHEMAS: [(s,) for s in sorted(ALLOWED_SCHEMAS)],
            SQL_SESSION_GUCS: list(_DEFAULT_SESSION_GUCS),
            SQL_TOAST_TABLE_ANOMALIES: [],
            SQL_DB_ROLE_SETTINGS: [],
            SQL_INFO_SCHEMA_TABLE_COLUMNS: [
                (tbl, "r", col, 25, "text")
                for tbl, cols in sorted(ALLOWED_INFO_SCHEMA_TABLES.items())
                for col in sorted(cols)
            ],
            SQL_SYSTEM_SCHEMA_USER_OBJECTS: [],
            SQL_CUSTOM_OPERATORS: [],
            SQL_CUSTOM_CASTS: [],
            SQL_NON_RETURN_RULES: [],
            SQL_DISALLOWED_PROCS: [],
            SQL_CUSTOM_OPCLASSES_AND_FAMILIES: [],
            SQL_EXTRA_INDIRECTION_PRIMITIVES: [],
            SQL_EVENT_TRIGGERS: list(ALLOWED_EVENT_TRIGGERS),
            SQL_EXTENSIONS: sorted(ALLOWED_EXTENSIONS),
            SQL_FOREIGN_OBJECTS: [],
            SQL_LOGICAL_REPLICATION: [],
            SQL_TYPE_GRAPH: [
                (16, "pg_catalog", "bool", "b", 0, 0, 0, 0),
                (23, "pg_catalog", "int4", "b", 0, 0, 0, 0),
                (25, "pg_catalog", "text", "b", 0, 0, 0, 0),
                (600, "pg_catalog", "point", "b", 0, 0, 0, 0),
                (602, "pg_catalog", "path", "b", 0, 0, 0, 0),
                (603, "pg_catalog", "box", "b", 0, 0, 0, 0),
                (650, "pg_catalog", "cidr", "b", 0, 0, 0, 0),
                (701, "pg_catalog", "float8", "b", 0, 0, 0, 0),
                (718, "pg_catalog", "circle", "b", 0, 0, 0, 0),
                (1017, "pg_catalog", "_point", "b", 600, 0, 0, 0),
                (869, "pg_catalog", "inet", "b", 0, 0, 0, 0),
                (2249, "pg_catalog", "record", "p", 0, 0, 0, 0),
                (2275, "pg_catalog", "cstring", "p", 0, 0, 0, 0),
                (2277, "pg_catalog", "anyarray", "p", 0, 0, 0, 0),
                (2287, "pg_catalog", "_record", "b", 2249, 0, 0, 0),
                (3500, "pg_catalog", "anyenum", "p", 0, 0, 0, 0),
                (3802, "pg_catalog", "jsonb", "b", 0, 0, 0, 0),
                (3807, "pg_catalog", "_jsonb", "b", 3802, 0, 0, 0),
                (12000, "spine", "intake_overflow", "c", 0, 0, 1002, 0),
                (12001, "pg_catalog", "pg_stat_activity", "c", 0, 0, 1003, 0),
            ],
            SQL_BUILTIN_FORBIDDEN_TYPE_PROCS: [
                ("box_contain_pt", 16, [603, 600]),
                ("box_in", 603, [2275]),
                ("point_in", 600, [2275]),
                ("inet_in", 869, [2275]),
                ("cidr_in", 650, [2275]),
                ("host", 25, [869]),
                ("network_sub", 16, [869, 869]),
                # Overloaded benign + spatial procs must NOT false-positive
                ("max", 869, [869]),
                ("max", 23, [23]),
                ("length", 701, [602]),
                ("length", 23, [25]),
            ],
            SQL_COMPOSITE_ATTRS: [
                (1001, 25),
                (1002, 3802),
                (1003, 869),
            ],
            SQL_STANDALONE_TYPES: [],
            SQL_DOMAIN_CONSTRAINTS: [],
            SQL_ENUM_LABELS: [],
            SQL_RELATIONS: [("spine", "cards", "r"), ("spine", "intake_overflow", "r")],
            SQL_COLUMNS: [
                (1001, "spine", "cards", "r", "card_id", 25, "text"),
                (1002, "spine", "intake_overflow", "r", "payload", 3802, "jsonb"),
            ],
            SQL_ATTRDEFS: [],
            SQL_TABLE_CONSTRAINTS: [],
            SQL_INDEXES: [],
            SQL_INDEX_COLUMNS: [],
            SQL_FORBIDDEN_TYPE_DEPENDENTS: [],
            SQL_PARTITIONS: [],
            SQL_STATISTICS_EXT: [],
            SQL_VIEWS_AND_MATVIEWS: [],
            SQL_POLICIES: [],
            SQL_FUNCTIONS: [],
            SQL_TRIGGERS: [],
        }
        if overrides:
            self._responses.update(overrides)

    def cursor(self) -> _FakeCursor:
        return _FakeCursor(self._responses)


class LiveCatalogAuditorUnitTest(unittest.TestCase):
    """Zero-DB verification of all closed-positive invariants, fail-closed type
    unwrapping, unified PG SQL tokenizer, and false-positive boundaries."""

    def test_clean_fake_catalog_passes(self) -> None:
        self.assertEqual(audit_live_catalog(_FakeConn()), [])

    def test_invariant1_rejects_every_indirection_and_system_schema_primitive(self) -> None:
        cases = [
            (SQL_SYSTEM_SCHEMA_USER_OBJECTS, [("class", "information_schema", "stealth_loc")], "unallowlisted system-schema object (class): information_schema.stealth_loc"),
            (SQL_SYSTEM_SCHEMA_USER_OBJECTS, [("attrdef", "information_schema", "sql_features.feature_id")], "unallowlisted system-schema object (attrdef): information_schema.sql_features.feature_id"),
            (SQL_CUSTOM_OPERATORS, [("spine", "~~>", "jsonb", "text", "pg_catalog.jsonb_object_field_text")], "unallowlisted operator"),
            (SQL_CUSTOM_CASTS, [("spine.probe_opaque", "text", "f", "spine.probe_opaque_to_text")], "unallowlisted cast"),
            (SQL_NON_RETURN_RULES, [("spine", "cards", "_RETURN", "CREATE RULE _RETURN AS ON INSERT TO spine.cards DO NOTHING")], "unallowlisted rewrite rule"),
            (SQL_DISALLOWED_PROCS, [("spine", "probe_agg", "a", "internal", "text")], "unallowlisted aggregate"),
            (SQL_DISALLOWED_PROCS, [("spine", "probe_int", "f", "internal", "jsonb, text")], "unallowlisted proc (f/internal)"),
            (SQL_DISALLOWED_PROCS, [("spine", "probe_win", "w", "sql", "text")], "unallowlisted proc (w/sql)"),
            (SQL_CUSTOM_OPCLASSES_AND_FAMILIES, [("opclass", "spine", "probe_opc")], "unallowlisted opclass"),
            (SQL_CUSTOM_OPCLASSES_AND_FAMILIES, [("opfamily", "spine", "probe_opf")], "unallowlisted opfamily"),
            (SQL_EXTRA_INDIRECTION_PRIMITIVES, [("language", "", "plpython3u")], "unallowlisted language: plpython3u"),
            (SQL_EXTRA_INDIRECTION_PRIMITIVES, [("transform", "", "jsonb")], "unallowlisted transform: jsonb"),
            (SQL_EXTRA_INDIRECTION_PRIMITIVES, [("conversion", "spine", "probe_conv")], "unallowlisted conversion: spine.probe_conv"),
            (SQL_EXTRA_INDIRECTION_PRIMITIVES, [("ts_dict", "spine", "probe_dict")], "unallowlisted ts_dict: spine.probe_dict"),
            (SQL_EXTRA_INDIRECTION_PRIMITIVES, [("access_method", "", "probe_am")], "unallowlisted access_method: probe_am"),
            (SQL_EXTRA_INDIRECTION_PRIMITIVES, [("collation", "spine", "probe_coll")], "unallowlisted collation: spine.probe_coll"),
            (SQL_EXTRA_INDIRECTION_PRIMITIVES, [("custom_type (p)", "spine", "probe_shell")], "unallowlisted custom_type (p): spine.probe_shell"),
            (SQL_EVENT_TRIGGERS, list(ALLOWED_EVENT_TRIGGERS) + [("extra_evt", "ddl_command_end", "spine.other")], "unallowlisted event trigger"),
            (SQL_EVENT_TRIGGERS, [("graph_ri_stays_always", "ddl_command_end", "spine.tampered_fn")], "unallowlisted event trigger"),
            (SQL_EXTENSIONS, sorted(ALLOWED_EXTENSIONS) + [("postgis", "public")], "unallowlisted extension"),
            (SQL_EXTENSIONS, [("pgcrypto", "spine"), ("plpgsql", "pg_catalog")], "unallowlisted extension: pgcrypto (schema spine)"),
            (SQL_FOREIGN_OBJECTS, [("fdw", "probe_fdw")], "unallowlisted foreign object (fdw)"),
            (SQL_LOGICAL_REPLICATION, [("publication", "probe_pub")], "unallowlisted logical replication (publication): probe_pub"),
            (SQL_LOGICAL_REPLICATION, [("subscription", "probe_sub")], "unallowlisted logical replication (subscription): probe_sub"),
            (SQL_NON_SYSTEM_SCHEMAS, [(s,) for s in sorted(ALLOWED_SCHEMAS)] + [("stealth_aux",)], "unallowlisted schema: stealth_aux"),
        ]
        for query, rows, needle in cases:
            with self.subTest(needle=needle):
                violations = audit_live_catalog(_FakeConn({query: rows}))
                self.assertTrue(any(needle in v for v in violations), f"expected {needle!r} in {violations!r}")

        # P0 extension-laundering guard: only authentic $libdir/pgcrypto C procs in
        # public are exempt in SQL_DISALLOWED_PROCS; no other Invariant 1 query may
        # exempt objects via pg_extension membership.
        for q in (
            SQL_SYSTEM_SCHEMA_USER_OBJECTS,
            SQL_CUSTOM_OPERATORS,
            SQL_CUSTOM_CASTS,
            SQL_CUSTOM_OPCLASSES_AND_FAMILIES,
            SQL_EXTRA_INDIRECTION_PRIMITIVES,
        ):
            self.assertNotIn("pg_extension", q)
        self.assertIn("pg_catalog.pg_attrdef", SQL_SYSTEM_SCHEMA_USER_OBJECTS)
        self.assertIn("p.probin = '$libdir/pgcrypto'", SQL_DISALLOWED_PROCS)
        self.assertIn("n.nspname = 'public' AND p.prokind = 'f' AND l.lanname = 'c'", SQL_DISALLOWED_PROCS)
        self.assertIn("(p.proname, pg_catalog.pg_get_function_identity_arguments(p.oid)) IN (", SQL_DISALLOWED_PROCS)
        # Round 2 P0: unconditional information_schema table/view/function audit (no oid >= 16384 exemption)
        self.assertNotIn("'information_schema'", SQL_VIEWS_AND_MATVIEWS)
        self.assertNotIn("'information_schema'", SQL_FUNCTIONS)
        self.assertNotIn("'information_schema'", SQL_COLUMNS)
        self.assertNotIn("'information_schema'", SQL_RELATIONS)
        self.assertNotIn("'information_schema'", SQL_DISALLOWED_PROCS)

        tampered_is_rows = list(_FakeConn()._responses[SQL_INFO_SCHEMA_TABLE_COLUMNS]) + [
            ("sql_features", "r", "benign_extra", 25, "text"),
        ]
        v_is_col = audit_live_catalog(_FakeConn({SQL_INFO_SCHEMA_TABLE_COLUMNS: tampered_is_rows}))
        self.assertTrue(any("tampered information_schema table columns: information_schema.sql_features" in v for v in v_is_col), v_is_col)

        v_is_view = audit_live_catalog(_FakeConn({
            SQL_VIEWS_AND_MATVIEWS: [("information_schema", "applicable_roles", "v", "SELECT '{}' ::jsonb ->> 'latitude'")],
        }))
        self.assertTrue(any("forbidden view definition: information_schema.applicable_roles" in v for v in v_is_view), v_is_view)

        v_is_fn = audit_live_catalog(_FakeConn({
            SQL_FUNCTIONS: [("information_schema", "_pg_char_max_length", "f", "sql", "typid oid, typmod integer", "integer", "", "SELECT '{}'::jsonb ->> 'latitude'")],
        }))
        self.assertTrue(any("forbidden function (f/sql): information_schema._pg_char_max_length" in v for v in v_is_fn), v_is_fn)

        # Surgical pin: authentic SQL-standard `as_locator` / `result_cast_as_locator`
        # columns & view aliases on information_schema.{parameters,routines} pass,
        # while any other forbidden term or string literal in those views fails closed.
        authentic_is_cols = list(_FakeConn()._responses[SQL_COLUMNS]) + [
            (2001, "information_schema", "parameters", "v", "as_locator", 25, "text"),
            (2002, "information_schema", "routines", "v", "as_locator", 25, "text"),
            (2002, "information_schema", "routines", "v", "result_cast_as_locator", 25, "text"),
        ]
        authentic_is_views = [
            ("information_schema", "parameters", "v", "SELECT 'NO'::text AS as_locator"),
            ("information_schema", "routines", "v", "SELECT 'NO'::text AS as_locator, 'NO'::text AS result_cast_as_locator"),
        ]
        self.assertEqual(
            audit_live_catalog(_FakeConn({SQL_COLUMNS: authentic_is_cols, SQL_VIEWS_AND_MATVIEWS: authentic_is_views})),
            [],
        )
        v_is_tampered_routines = audit_live_catalog(_FakeConn({
            SQL_VIEWS_AND_MATVIEWS: [
                ("information_schema", "routines", "v", "SELECT 'latitude' AS as_locator"),
            ],
        }))
        self.assertTrue(
            any("forbidden view definition: information_schema.routines" in v for v in v_is_tampered_routines),
            v_is_tampered_routines,
        )
        v_is_literal_locator = audit_live_catalog(_FakeConn({
            SQL_VIEWS_AND_MATVIEWS: [
                ("information_schema", "routines", "v", "SELECT '{}'::jsonb ->> 'as_locator'"),
            ],
        }))
        self.assertTrue(
            any("forbidden view definition: information_schema.routines" in v for v in v_is_literal_locator),
            v_is_literal_locator,
        )
        self.assertIn(("pgp_armor_headers", "text, OUT key text, OUT value text"), ALLOWED_PGCRYPTO_C_PROCS)

        # Round 3 P0 & v4 P2-1: full session-level GUC guards
        def _gucs_with(k: str, v: str) -> list[tuple[str, str]]:
            return [(gk, v if gk == k else gv) for gk, gv in _DEFAULT_SESSION_GUCS]

        v_scs_sess = audit_live_catalog(_FakeConn({SQL_SESSION_GUCS: _gucs_with("standard_conforming_strings", "off")}))
        self.assertTrue(any("unsafe session setting: standard_conforming_strings" in v for v in v_scs_sess), v_scs_sess)
        for bad_k, bad_v, needle in (
            ("allow_system_table_mods", "on", "unsafe session setting: allow_system_table_mods"),
            ("backslash_quote", "on", "unsafe session setting: backslash_quote"),
            ("escape_string_warning", "off", "unsafe session setting: escape_string_warning"),
            ("local_preload_libraries", "evil_lib", "unsafe session setting: local_preload_libraries"),
            ("session_preload_libraries", "evil_lib", "unsafe session setting: session_preload_libraries"),
            ("dynamic_library_path", "/tmp:$libdir", "unsafe session setting: dynamic_library_path"),
            ("shared_preload_libraries", "postgis-3", "unsafe session setting: shared_preload_libraries"),
        ):
            v_sess = audit_live_catalog(_FakeConn({SQL_SESSION_GUCS: _gucs_with(bad_k, bad_v)}))
            self.assertTrue(any(needle in v for v in v_sess), f"expected {needle!r} in {v_sess!r}")
        # Benign shared_preload_libraries (e.g. pg_stat_statements) passes
        self.assertEqual(
            audit_live_catalog(_FakeConn({SQL_SESSION_GUCS: _gucs_with("shared_preload_libraries", "pg_stat_statements")})),
            [],
        )
        v_scs_role = audit_live_catalog(_FakeConn({
            SQL_DB_ROLE_SETTINGS: [("postgres", "<all>", ["standard_conforming_strings=off"])],
        }))
        self.assertTrue(any("unsafe GUC setting (standard_conforming_strings=" in v for v in v_scs_role), v_scs_role)
        v_bad_sp = audit_live_catalog(_FakeConn({
            SQL_FUNCTIONS: [("spine", "f", "f", "sql", "", "text", ["search_path=pg_catalog, stealth_aux"], "SELECT 'ok'", 25, [], "")],
        }))
        self.assertTrue(any("unallowlisted search_path schema 'stealth_aux'" in v for v in v_bad_sp), v_bad_sp)
        # v4 P1-1: search_path pg_temp ordering & quoted inner spaces
        for bad_sp, needle in (
            ('search_path="  spine  "', "unallowlisted search_path schema '  spine  '"),
            ("search_path=pg_temp, pg_catalog", "unsafe search_path pg_temp ordering"),
            ("search_path=pg_temp", "unsafe search_path pg_temp ordering"),
            ("search_path=spine, pg_temp", "unsafe search_path pg_temp ordering"),
            ("search_path=pg_catalog, pg_temp, spine", "unsafe search_path pg_temp ordering"),
        ):
            v_sp = audit_live_catalog(_FakeConn({
                SQL_FUNCTIONS: [("spine", "f", "f", "sql", "", "text", [bad_sp], "SELECT 'ok'", 25, [], "")],
            }))
            self.assertTrue(any(needle in v for v in v_sp), f"expected {needle!r} for {bad_sp!r} in {v_sp!r}")
        for good_sp in ("search_path=pg_catalog", "search_path=pg_catalog, spine", "search_path=pg_catalog, pg_temp"):
            v_good_sp = audit_live_catalog(_FakeConn({
                SQL_FUNCTIONS: [("spine", "f", "f", "sql", "", "text", [good_sp], "SELECT 'ok'", 25, [], "")],
            }))
            self.assertEqual(v_good_sp, [], f"unexpected violation on {good_sp!r}: {v_good_sp!r}")

        # Round 3 P1: function arg/return type unwrapping & record pseudo-type allowlist
        v_fn_types = audit_live_catalog(_FakeConn({
            SQL_FUNCTIONS: [
                ("spine", "f_inet", "f", "sql", "x inet", "text", [], "SELECT ''", 25, [869], "inet"),
                ("spine", "f_pt", "f", "sql", "", "point", [], "SELECT point(0,0)", 600, [], ""),
                ("spine", "f_stat", "f", "sql", "", "SETOF pg_stat_activity", [], "SELECT NULL", 12001, [], ""),
                ("spine", "f_rec", "f", "sql", "", "record", [], "SELECT ROW(1)", 2249, [], ""),
                ("public", "pgp_armor_headers", "f", "c", "text, OUT key text, OUT value text", "SETOF record", [], "pgp_armor_headers", 2249, [25, 25, 25], "text, OUT key text, OUT value text"),
            ],
        }))
        self.assertTrue(any("forbidden function arg type" in v and "spine.f_inet" in v for v in v_fn_types), v_fn_types)
        self.assertTrue(any("forbidden function return type" in v and "spine.f_pt" in v for v in v_fn_types), v_fn_types)
        self.assertTrue(any("forbidden function return type" in v and "spine.f_stat" in v and "inet" in v for v in v_fn_types), v_fn_types)
        self.assertTrue(any("forbidden record return type" in v and "spine.f_rec" in v for v in v_fn_types), v_fn_types)
        self.assertFalse(any("pgp_armor_headers" in v for v in v_fn_types), v_fn_types)

        # Round 3 P1: anonymous record & _record view columns fail closed
        v_rec_col = audit_live_catalog(_FakeConn({
            SQL_COLUMNS: [
                (1001, "spine", "v_rec", "v", "bag", 2249, "record"),
                (1001, "spine", "v_rec", "v", "bags", 2287, "record[]"),
            ],
        }))
        self.assertTrue(any("forbidden pseudo-type column (v): spine.v_rec.bag" in v for v in v_rec_col), v_rec_col)
        self.assertTrue(any("forbidden pseudo-type column (v): spine.v_rec.bags" in v for v in v_rec_col), v_rec_col)

        # Round 3 P2: closed-positive ASCII identifier policy rejects non-ASCII benign names
        v_non_ascii = audit_live_catalog(_FakeConn({
            SQL_COLUMNS: [(1001, "spine", "cards", "r", "caf\u00e9", 25, "text")],
        }))
        self.assertTrue(any("non-ascii/non-canonical user identifier (column/r)" in v for v in v_non_ascii), v_non_ascii)

        # v4 Side-Kick R3 P0-1, P0-2 & R2 P1-1: physical index column types (`i`/`I`) + `oc.opcintype` (GIN/HASH jsonb),
        # polymorphic `hash/array_ops` jsonb array expression index, & pg_depend
        v_idx_cols = audit_live_catalog(_FakeConn({
            SQL_INDEX_COLUMNS: [
                ("spine", "cards", "idx_pt", "i", 1, "point", 600, "point", "", 600, ""),
                ("spine", "cards", "idx_inet", "i", 1, "expr", 869, "inet", "", 869, ""),
                ("spine", "cards", "idx_jsonb_expr", "i", 1, "expr", 3802, "jsonb", "", 3802, ""),
                ("spine", "cards", "idx_gin_jpath", "i", 1, "expr", 23, "integer", "", 3802, ""),
                ("spine", "cards", "idx_gin_jops", "i", 1, "expr", 25, "text", "", 3802, ""),
                ("spine", "cards", "idx_hash_jsonb", "i", 1, "expr", 23, "integer", "", 3802, ""),
                ("spine", "cards", "idx_hash_arr_jsonb", "i", 1, "expr", 23, "integer", "", 2277, "ARRAY['{}'::jsonb]"),
                ("spine", "cards", "idx_jsonb_unlisted", "i", 1, "raw", 3802, "jsonb", "raw", 3802, ""),
                ("spine", "intake_overflow", "idx_jsonb_ok", "i", 1, "payload", 23, "integer", "payload", 3802, ""),
                ("spine", "cards", "idx_arr_ok", "i", 1, "tags", 25, "text", "tags", 2277, ""),
                ("spine", "cards", "idx_enum_ok", "i", 1, "state", 25, "text", "state", 3500, ""),
            ],
        }))
        self.assertTrue(any("forbidden index column type (i): spine.cards.idx_pt[1]" in v for v in v_idx_cols), v_idx_cols)
        self.assertTrue(any("forbidden index column type (i): spine.cards.idx_inet[1]" in v for v in v_idx_cols), v_idx_cols)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_jsonb_expr[1]" in v for v in v_idx_cols), v_idx_cols)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_gin_jpath[1]" in v for v in v_idx_cols), v_idx_cols)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_gin_jops[1]" in v for v in v_idx_cols), v_idx_cols)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_hash_jsonb[1]" in v for v in v_idx_cols), v_idx_cols)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_hash_arr_jsonb[1]" in v for v in v_idx_cols), v_idx_cols)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_jsonb_unlisted[1]" in v for v in v_idx_cols), v_idx_cols)
        self.assertFalse(any("idx_jsonb_ok" in v for v in v_idx_cols), v_idx_cols)
        self.assertFalse(any("idx_arr_ok" in v for v in v_idx_cols), v_idx_cols)
        self.assertFalse(any("idx_enum_ok" in v for v in v_idx_cols), v_idx_cols)

        # v4 R3 P1-2: polymorphic hash/array_ops index calling an IMMUTABLE jsonb-returning user function
        v_idx_fn = audit_live_catalog(_FakeConn({
            SQL_FUNCTIONS: [
                ("spine", "mk_blob", "f", "sql", "id text", "jsonb", [], "SELECT '{}'::jsonb", 3802, [25], "text"),
            ],
            SQL_INDEX_COLUMNS: [
                ("spine", "cards", "idx_hash_arr_fn", "i", 1, "expr", 23, "integer", "", 2277, "ARRAY[spine.mk_blob(card_id)]"),
            ],
        }))
        self.assertTrue(
            any("unallowlisted json/jsonb index column (i): spine.cards.idx_hash_arr_fn[1]" in v for v in v_idx_fn),
            v_idx_fn,
        )

        # v4 Side-Kick R1 [P0-3]: standalone json/jsonb domains + polymorphic hash/array_ops
        # expression indexes over jsonb domains, allowlisted table row-types, & polymorphic wrappers
        p03_types = list(_FakeConn()._responses[SQL_TYPE_GRAPH]) + [
            (20101, "spine", "opaque_doc", "d", 0, 3802, 0, 0),
            (20102, "spine", "_opaque_doc", "b", 20101, 0, 0, 0),
            (20103, "spine", "opaque_doc2", "d", 0, 3802, 0, 0),
        ]
        v_p03_dom = audit_live_catalog(_FakeConn({
            SQL_TYPE_GRAPH: p03_types,
            SQL_STANDALONE_TYPES: [("spine", "opaque_doc", "d", 20101, "")],
            SQL_INDEX_COLUMNS: [
                ("spine", "cards", "idx_sneaky_dom", "i", 1, "expr", 23, "integer", "", 2277, "ARRAY[(('\"' || base) || '\"')::spine.opaque_doc]"),
                ("spine", "cards", "idx_sneaky_row", "i", 1, "expr", 23, "integer", "", 2277, "ARRAY[NULL::spine.intake_overflow]"),
                ("spine", "cards", "idx_sneaky_any", "i", 1, "expr", 23, "integer", "", 2277, "ARRAY[spine.id_any((('\"' || base) || '\"')::spine.opaque_doc2)]"),
                ("spine", "cards", "idx_benign_arr", "i", 1, "expr", 23, "integer", "", 2277, "ARRAY[card_id]"),
            ],
            SQL_FORBIDDEN_TYPE_DEPENDENTS: [
                ("class", "spine", "idx_sneaky_dom", "type", "spine.opaque_doc", [20101]),
                ("class", "spine", "idx_sneaky_row", "type", "spine.intake_overflow", [12000]),
                ("class", "spine", "idx_sneaky_any", "type", "spine.opaque_doc2", [20103]),
            ],
        }))
        self.assertTrue(any("unallowlisted json/jsonb standalone type (d): spine.opaque_doc" in v for v in v_p03_dom), v_p03_dom)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_sneaky_dom[1]" in v for v in v_p03_dom), v_p03_dom)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_sneaky_row[1]" in v for v in v_p03_dom), v_p03_dom)
        self.assertTrue(any("unallowlisted json/jsonb index column (i): spine.cards.idx_sneaky_any[1]" in v for v in v_p03_dom), v_p03_dom)
        self.assertTrue(any("unallowlisted json/jsonb index dependency (class): spine.idx_sneaky_dom" in v for v in v_p03_dom), v_p03_dom)
        self.assertTrue(any("unallowlisted json/jsonb index dependency (class): spine.idx_sneaky_row" in v for v in v_p03_dom), v_p03_dom)
        self.assertTrue(any("unallowlisted json/jsonb index dependency (class): spine.idx_sneaky_any" in v for v in v_p03_dom), v_p03_dom)
        self.assertFalse(any("idx_benign_arr" in v for v in v_p03_dom), v_p03_dom)

        v_deps = audit_live_catalog(_FakeConn({
            SQL_FORBIDDEN_TYPE_DEPENDENTS: [
                ("view/rule", "spine", "v_geo._RETURN", "operator", "pg_catalog.<@", [600, 600, 16]),
                ("attrdef", "spine", "cards.in_cidr", "type", "pg_catalog.inet", [869]),
                ("constraint", "spine", "excl_box", "proc", "pg_catalog.point", [600]),
                ("class", "spine", "part_inet", "type", "pg_catalog.inet", [869]),
            ],
        }))
        self.assertTrue(any("forbidden type dependency (view/rule): spine.v_geo._RETURN" in v for v in v_deps), v_deps)
        self.assertTrue(any("forbidden type dependency (attrdef): spine.cards.in_cidr" in v for v in v_deps), v_deps)
        self.assertTrue(any("forbidden type dependency (constraint): spine.excl_box" in v for v in v_deps), v_deps)
        self.assertTrue(any("forbidden type dependency (class): spine.part_inet" in v for v in v_deps), v_deps)

        # v4 Side-Kick R3 P0-2: closed-positive GUC allowlist & JSONPath/E-string escape decoding in GUC values
        v_guc_unlisted = audit_live_catalog(_FakeConn({
            SQL_FUNCTIONS: [("spine", "f", "f", "sql", "", "text", ["app.benign=1"], "SELECT 'ok'", 25, [], "")],
        }))
        self.assertTrue(any("unallowlisted GUC setting (app.benign='1')" in v for v in v_guc_unlisted), v_guc_unlisted)
        v_guc_esc = audit_live_catalog(_FakeConn({
            SQL_FUNCTIONS: [("spine", "f", "f", "sql", "", "text", [r'app.k=$."\u006catitude"'], "SELECT 'ok'", 25, [], "")],
        }))
        self.assertTrue(any("unallowlisted GUC setting (app.k=" in v for v in v_guc_esc), v_guc_esc)
        self.assertTrue(any("forbidden GUC term on function spine.f" in v for v in v_guc_esc), v_guc_esc)
        v_role_guc = audit_live_catalog(_FakeConn({
            SQL_DB_ROLE_SETTINGS: [("postgres", "<all>", [r'app.secret=$."\x6catitude"'])],
        }))
        self.assertTrue(any("unallowlisted GUC setting (app.secret=" in v for v in v_role_guc), v_role_guc)
        self.assertTrue(any("forbidden GUC term on db_role_setting" in v for v in v_role_guc), v_role_guc)

        # v4 Side-Kick R3 P2 & P2-2: allow_system_table_mods, pg_toast pin, & pg_temp_* schemas
        v_astm_guc = audit_live_catalog(_FakeConn({
            SQL_DB_ROLE_SETTINGS: [("postgres", "<all>", ["allow_system_table_mods=on"])],
        }))
        self.assertTrue(any("unsafe GUC setting (allow_system_table_mods=" in v for v in v_astm_guc), v_astm_guc)
        v_toast = audit_live_catalog(_FakeConn({
            SQL_SYSTEM_SCHEMA_USER_OBJECTS: [("class", "pg_toast", "stealth_tbl")],
        }))
        self.assertTrue(any("unallowlisted system-schema object (class): pg_toast.stealth_tbl" in v for v in v_toast), v_toast)
        for t_row, needle in (
            (("toast_column", "pg_toast_16384", "latitude (text)"), "tampered pg_toast table (toast_column): pg_toast.pg_toast_16384"),
            (("toast_col_count", "pg_toast_16384", "4"), "tampered pg_toast table (toast_col_count): pg_toast.pg_toast_16384"),
            (("toast_index", "pg_toast_16384", "pg_toast_16384_extra"), "tampered pg_toast table (toast_index): pg_toast.pg_toast_16384"),
            (("toast_index_count", "pg_toast_16384", "2"), "tampered pg_toast table (toast_index_count): pg_toast.pg_toast_16384"),
            (("toast_name", "stealth_toast", "t"), "tampered pg_toast table (toast_name): pg_toast.stealth_toast"),
        ):
            v_ta = audit_live_catalog(_FakeConn({SQL_TOAST_TABLE_ANOMALIES: [t_row]}))
            self.assertTrue(any(needle in v for v in v_ta), f"expected {needle!r} in {v_ta!r}")
        for tok in ("chunk_id", "chunk_seq", "chunk_data", "indisprimary", "indisunique", "i.indkey::text = '1 2'"):
            self.assertIn(tok, SQL_TOAST_TABLE_ANOMALIES)
        v_fake_temp_ns = audit_live_catalog(_FakeConn({
            SQL_NON_SYSTEM_SCHEMAS: [(s,) for s in sorted(ALLOWED_SCHEMAS)] + [("pg_temp_stealth",), ("pg_toast_stealth",)],
        }))
        self.assertTrue(any("unallowlisted schema: pg_temp_stealth" in v for v in v_fake_temp_ns), v_fake_temp_ns)
        self.assertTrue(any("unallowlisted schema: pg_toast_stealth" in v for v in v_fake_temp_ns), v_fake_temp_ns)
        self.assertIn("^pg_(toast_temp_|temp_)[0-9]+$", SQL_NON_SYSTEM_SCHEMAS)
        self.assertIn("'pg_toast'", SQL_SYSTEM_SCHEMA_USER_OBJECTS)

    def test_type_graph_catches_row_types_nested_wrappers_and_fails_closed(self) -> None:
        base_types = list(_FakeConn()._responses[SQL_TYPE_GRAPH]) + [
            (20001, "spine", "d_point", "d", 0, 600, 0, 0),
            (20002, "spine", "_d_point", "b", 20001, 0, 0, 0),
            (20003, "spine", "c_wrap", "c", 0, 0, 30001, 0),
            (20004, "spine", "d_bag", "d", 0, 3802, 0, 0),
            (20005, "spine", "r_inet", "r", 0, 0, 0, 869),
        ]
        comp_attrs = list(_FakeConn()._responses[SQL_COMPOSITE_ATTRS]) + [(30001, 20002)]
        cols = [
            (30001, "spine", "c_wrap", "c", "v", 20002, "spine.d_point[]"),
            (1001, "spine", "cards", "r", "benign_wrap", 20003, "spine.c_wrap"),
            (1001, "spine", "cards", "r", "benign_bag", 20004, "spine.d_bag"),
            (1001, "spine", "cards", "r", "benign_rng", 20005, "spine.r_inet"),
            # C2: table row-type hiding jsonb & pg_catalog view row-type hiding inet
            (1001, "spine", "cards", "r", "sneaky_bag", 12000, "spine.intake_overflow"),
            (1001, "spine", "cards", "r", "sneaky_net", 12001, "pg_catalog.pg_stat_activity"),
            # C1: unresolved type OID fails CLOSED
            (1001, "spine", "cards", "r", "mystery_col", 99999, "mystery"),
        ]
        violations = audit_live_catalog(_FakeConn({
            SQL_TYPE_GRAPH: base_types,
            SQL_COMPOSITE_ATTRS: comp_attrs,
            SQL_COLUMNS: cols,
        }))
        self.assertTrue(any("spine.cards.benign_wrap" in v and "point" in v for v in violations), violations)
        self.assertTrue(any("spine.cards.benign_rng" in v and "inet" in v for v in violations), violations)
        self.assertTrue(any("unallowlisted json/jsonb column" in v and "spine.cards.benign_bag" in v for v in violations), violations)
        self.assertTrue(any("unallowlisted json/jsonb column" in v and "spine.cards.sneaky_bag" in v for v in violations), violations)
        self.assertTrue(any("spine.cards.sneaky_net" in v and "inet" in v for v in violations), violations)
        self.assertTrue(any("unresolved type oid on spine.cards.mystery_col" in v for v in violations), violations)

    def test_tokenizer_catches_c3_c4_h1_m1_and_all_h2_ddl_surfaces(self) -> None:
        cases = [
            # C3: dollar-quoted comment smuggling (ASCII & non-ASCII tags), CR newlines, & spaced keys
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT $a$--$a$ || (j->>'latitude')")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT $a$/*$a$ || (j->>'longitude')")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT $é$--$é$ || (j->>'latitude')")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT $é$/*$é$ || (j->>'longitude')")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "-- benign\rSELECT j ->> 'latitude'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT j ->> 'la'\r'titude'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT j->>$k$client ip$k$")], "forbidden function"),
            # C4: E'...' hex/octal/quote/continuation, U&'...' / U&"..." Unicode escapes, & nested dynamic SQL
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", r"SELECT j->>E'l\x61titude'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT j->>E'l'\n'\\x61titude'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", r"SELECT j->>U&'l\0061titude'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", r"SELECT j->>U&'l!0061titude' /* c */ UESCAPE '!'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT j->>U&'l!0061'\n'titude' UESCAPE '!'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", r"SELECT E'\'' || (j->>'latitude')")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "j jsonb", "text", "", r"BEGIN EXECUTE $q$ SELECT $1->>E'l\x61titude' $q$ USING j; END;")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "j jsonb", "text", "", "BEGIN EXECUTE $q$ SELECT $1 ->> U&'l!0061titude' UESCAPE '!' $q$ INTO r USING j; END;")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "j jsonb", "text", "", "BEGIN EXECUTE 'SELECT $1 ->> U&''l!0061titude'' UESCAPE ''!''' INTO r USING j; END;")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "j jsonb", "text", "", "BEGIN EXECUTE $q$ SELECT $1 ->> 'la'\n'titude' $q$ INTO r USING j; END;")], "forbidden function"),
            # Round 2 P1: depth-3 nested dynamic SQL decoded & caught; depth-9 fails closed
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "j jsonb", "text", "", "BEGIN EXECUTE $d1$ EXECUTE $d2$ EXECUTE $d3$ SELECT $1 ->> U&'l!0061titude' UESCAPE '!' $d3$ $d2$ $d1$ INTO r USING j; END;")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "j jsonb", "text", "", "BEGIN EXECUTE $d1$ EXECUTE $d2$ EXECUTE $d3$ EXECUTE $d4$ EXECUTE $d5$ EXECUTE $d6$ EXECUTE $d7$ EXECUTE $d8$ EXECUTE $d9$ SELECT 'ok' $d9$ $d8$ $d7$ $d6$ $d5$ $d4$ $d3$ $d2$ $d1$; END;")], "<dynamic-sql-depth-exceeded>"),
            # Round 2 P1: Unicode Cf (zero-width space), soft hyphen, NBSP, NFKC fullwidth & UTF-16 surrogates
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "l\u200batitude", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "\uff4c\uff41\uff54\uff49\uff54\uff55\uff44\uff45", 25, "text")], "forbidden column name"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT j ->> 'l\u200batitude'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", "SELECT j ->> '\uff4c\uff41\uff54\uff49\uff54\uff55\uff44\uff45'")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT l\u200batitude FROM spine.cards")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT l\u00adatitude FROM spine.cards")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT client\u00a0ip FROM spine.cards")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", r"SELECT j ->> U&'\D835\DC25\D835\DC1A\D835\DC2D\D835\DC22\D835\DC2D\D835\DC2E\D835\DC1D\D835\DC1E'")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", "", r"SELECT j ->> E'\uD835\uDC25\uD835\uDC1A\uD835\uDC2D\uD835\uDC22\uD835\uDC2D\uD835\uDC2E\uD835\uDC1D\uD835\uDC1E'")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", r'SELECT U&"\D835\DC25\D835\DC1A\D835\DC2D\D835\DC22\D835\DC2D\D835\DC2E\D835\DC1D\D835\DC1E" FROM spine.cards')], "forbidden view definition"),
            (SQL_RELATIONS, [("information_schema", "person_locations", "v")], "forbidden relation name (v): information_schema.person_locations"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", "app.client ip=1", "SELECT 'ok'")], "forbidden GUC term on function spine.f"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", r'SELECT U&"cl\0069ent ip" FROM spine.cards')], "forbidden view definition"),
            # Round 3 P0: standard_conforming_strings=off proconfig & backslash_quote/escape_string_warning
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", ["standard_conforming_strings=off"], r"SELECT '\'' || '/*' || (j ->> 'latitude') || '*/'", 25, [3802], "jsonb")], "unsafe GUC setting (standard_conforming_strings="),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", ["standard_conforming_strings=off"], r"SELECT j ->> 'l\x61titude'", 25, [3802], "jsonb")], "unsafe GUC setting (standard_conforming_strings="),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "j jsonb", "text", ["standard_conforming_strings=off"], r"BEGIN EXECUTE $q$ SELECT $1 ->> 'l\x61titude' $q$ INTO r USING j; END;", 25, [3802], "jsonb")], "unsafe GUC setting (standard_conforming_strings="),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", ["backslash_quote=on"], "SELECT 'ok'", 25, [], "")], "unsafe GUC setting (backslash_quote="),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", ["escape_string_warning=off"], "SELECT 'ok'", 25, [], "")], "unsafe GUC setting (escape_string_warning="),
            # Round 3 P0: PG18 JSON / JSONPath \uXXXX and \u{X} escapes
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "jsonb", [], r"""SELECT jsonb_path_query_first(j, '$."\u006catitude"')""", 3802, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"""SELECT JSON_VALUE(j, '$."\u006catitude"')""", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "jsonb", [], r"""SELECT jsonb_path_query_first(j, '$."\u{6c}atitude"')""", 3802, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", [], r"""SELECT '"\u006catitude"'::jsonb #>> '{}'""", 25, [], "")], "forbidden function"),
            # Round 3 final P0-1: JSONPath \xHH, \<char>, and >6-digit \u{0000006c}
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "jsonb", [], r"""SELECT jsonb_path_query_first(j, '$."\x6catitude"')""", 3802, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "jsonb", [], r"SELECT jsonb_path_query_first(j, '$.\x6catitude')", 3802, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "jsonb", [], r"""SELECT jsonb_path_query_first(j, '$."l\atitude"')""", 3802, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "jsonb", [], r"""SELECT jsonb_path_query_first(j, '$."\u{0000006c}atitude"')""", 3802, [3802], "jsonb")], "forbidden function"),
            # Round 3 final P0-2: in-body SET LOCAL / set_config unsafe GUCs
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "text", [], "BEGIN SET LOCAL standard_conforming_strings = off; RETURN 'ok'; END;", 25, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", [], "SELECT set_config('standard_conforming_strings', 'off', true)", 25, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", [], "SELECT set_config('local_preload_libraries', 'x', true)", 25, [], "")], "forbidden function"),
            # Round 3 final P1-1: pg_stat_* row serialization & client_hostname / client_port
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT row_to_json(a)::text FROM pg_catalog.pg_stat_activity a")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", [], "SELECT to_jsonb(pg_stat_get_activity(pg_backend_pid()))::text", 25, [], "")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT row_to_json(r)::text FROM pg_catalog.pg_stat_replication r")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", [], "SELECT to_jsonb(pg_stat_get_wal_senders())::text", 25, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "int", [], "SELECT pg_stat_get_backend_client_port(1)", 23, [], "")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT client_hostname, client_port FROM spine.cards")], "forbidden view definition"),
            # Round 3 final P2-1: UTF-16 surrogate pair split across E'...' newline continuation
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> E'\\uD835'\n'\\uDC25atitude'", 25, [3802], "jsonb")], "forbidden function"),
            # v4 Side-Kick R3 P1: unified UTF-16 surrogates in E'\U', U&'\+', JSONPath \u{D835}\u{DC25}
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> E'\U0000D835\U0000DC25atitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> U&'\+00D835\+00DC25atitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "jsonb", [], r"""SELECT jsonb_path_query_first(j, '$."\u{D835}\u{DC25}atitude"')""", 3802, [3802], "jsonb")], "forbidden function"),
            # v4 Side-Kick R3 P1: sharp-s ß / ẞ folded BEFORE ASCII segmentation
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "b\u00dfid", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "b\u1e9eid", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "\u00dfid", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "r\u00dfi", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "ip_addre\u00df", 25, "text")], "forbidden column name"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'b\u00dfid'", 25, [3802], "jsonb")], "forbidden function"),
            # v4 Side-Kick R3 P0-1: prosrc spatial/network type casts, declarations & built-in spatial/network procs
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "v text", "boolean", [], "DECLARE x inet; BEGIN RETURN true; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "v text", "boolean", [], "DECLARE x cidr; BEGIN RETURN true; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "v text", "boolean", [], "DECLARE x polygon; BEGIN RETURN true; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "v text", "boolean", [], "DECLARE x circle; BEGIN RETURN true; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "v text", "boolean", [], "DECLARE x lseg; BEGIN RETURN true; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "v text", "boolean", [], "DECLARE p point; BEGIN RETURN true; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "v text", "boolean", [], "SELECT v::box IS NOT NULL", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "v text", "boolean", [], "SELECT CAST(v AS point) IS NOT NULL", 16, [25], "text")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT pg_catalog.box_contain_pt(pg_catalog.box_in('(1,1),(0,0)'), pg_catalog.point_in('(0.5,0.5)')) AS ok")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT pg_catalog.network_sub(pg_catalog.inet_in('10.0.0.1'), pg_catalog.cidr_in('10.0.0.0/8')) AS ok")], "forbidden view definition"),
            # v4 P0-3: mixed-case SQL identifiers & mixed-case spaced compound strings
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT clIent_addr::text FROM pg_catalog.pg_stAt_activity")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT inEt_clIent_addr()")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "text", [], "BEGIN SET LOCAL standArd_conforming_strings = off; RETURN 'ok'; END;", 25, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "text", [], "BEGIN SET LOCAL allOw_system_table_mods = on; RETURN 'ok'; END;", 25, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "boolean", [], "DECLARE x cIdr; y inEt; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", [], "SELECT st_mAkePoint(0, 0)", 25, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'l\uff21titude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'clIent ip'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'strEet address'", 25, [3802], "jsonb")], "forbidden function"),
            # v4 P0-4: U&"..." decoded in _find_sql_forbidden_type_refs, CAST(... AS point ARRAY), point[] '...', CREATE TEMP TABLE t (x point)
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "v text", "boolean", [], r'SELECT v::U&"p\006fint" IS NOT NULL', 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "boolean", [], r"""SELECT U&"p!006fint" UESCAPE '!' (0, 0) IS NOT NULL""", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "v text", "boolean", [], "SELECT CAST(v AS point ARRAY) IS NOT NULL", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "boolean", [], """SELECT point[] '{"(0,0)"}' IS NOT NULL""", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN CREATE TEMP TABLE probe_t (x point, y text); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "boolean", [], "DECLARE p point ARRAY; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            # v4 R2 P0-1: dynamic SQL strings WITHOUT embedded quotes/$/\ still scan type refs & builtin spatial/network procs
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'CREATE TEMP TABLE t (x point, y text)'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'ALTER TABLE spine.cards ADD COLUMN x box'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'SELECT card_id::point FROM spine.cards'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'SELECT CAST(card_id AS point) FROM spine.cards'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'SELECT pg_catalog.box_in(pg_catalog.textout(card_id)) FROM spine.cards'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'SELECT pg_catalog.box_contain_pt(a, b) FROM t'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE $q$ SELECT point(0, 0) $q$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE $q$ SELECT host(a) FROM t $q$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN DO $q$ BEGIN CREATE TEMP TABLE t (a point); END $q$; END;", 2278, [], "")], "forbidden function"),
            # v4 R3 P1-1: block comments (/* */) & PG whitespace (\f, \v) inside dynamic SQL strings without spaces
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'ALTER/*c*/TABLE/*c*/spine.cards/*c*/ADD/*c*/COLUMN/*c*/x/*c*/point'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE $q$ALTER/*c*/TABLE/*c*/spine.cards/*c*/ADD/*c*/COLUMN/*c*/x/*c*/box$q$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], r"BEGIN EXECUTE E'ALTER\fTABLE\fspine.cards\fADD\fCOLUMN\fx\fpoint'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'ALTER\vTABLE\vspine.cards\vADD\vCOLUMN\vx\vpoint'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "void", [], r"BEGIN EXECUTE E'ALTER\x0bTABLE\x0bspine.cards\x0bADD\x0bCOLUMN\x0bx\x0bpoint'; END;", 2278, [], "")], "forbidden function"),
            # v4 R2 P0-2: PG internal array type names _point, _box, _line, _path
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "v text", "boolean", [], "SELECT v::_point IS NOT NULL", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "v text", "boolean", [], "SELECT CAST(v AS _point) IS NOT NULL", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "plpgsql", "", "boolean", [], "DECLARE p _point; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "boolean", [], """SELECT _point '{"(0,0)"}' IS NOT NULL""", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "boolean", [], """SELECT pg_catalog._box '{"((0,0),(1,1))"}' IS NOT NULL""", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "v text", "boolean", [], "SELECT v::_line IS NOT NULL", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "v text", "boolean", [], "SELECT v::_path IS NOT NULL", 16, [25], "text")], "forbidden function"),
            # v4 R2 P2-1: box2d / box3d matched via FORBIDDEN_COMPOUND_RE across digit-boundary splitting
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "box2d", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "box3d", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "user_box2d", 25, "text")], "forbidden column name"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'box3d'", 25, [3802], "jsonb")], "forbidden function"),
            # v4 Side-Kick R3 P2: allow_system_table_mods in SQL body
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", [], "SELECT pg_catalog.current_setting('allow_system_table_mods')", 25, [], "")], "forbidden function"),
            # Round 3 P1: full PG Sconst UESCAPE forms & fail-closed invalid UESCAPE
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> U&'l!0061titude' UESCAPE $$!$$", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> U&'l!0061titude' UESCAPE E'!'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> U&'l!0061titude' UESCAPE E'\x21'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> U&'l!0061titude' UESCAPE ''\n'!'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", r'SELECT U&"l!0061titude" UESCAPE $$!$$ FROM spine.cards')], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", r"""SELECT U&"l!0061titude" UESCAPE E'\x21' FROM spine.cards""")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT U&\"l!0061titude\" UESCAPE ''\n'!' FROM spine.cards")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "", "text", [], "SELECT U&'benign' UESCAPE '!!'", 25, [], "")], "<invalid-uescape>"),
            # Round 3 P1: UTF-8 byte runs in E'...' (\xXX, octal \OOO, 4-byte, NFKC, split across continuation)
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> E'l\xE2\x80\x8Batitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> E'l\\xE2\\x80'\n'\\x8Batitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> E'l\342\200\213atitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> E'\xF0\x9D\x90\xA5atitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], r"SELECT j ->> normalize(E'\xEF\xBD\x8C\xEF\xBD\x81\xEF\xBD\x94\xEF\xBD\x89\xEF\xBD\x94\xEF\xBD\x95\xEF\xBD\x84\xEF\xBD\x85', NFKC)", 25, [3802], "jsonb")], "forbidden function"),
            # Round 3 P1: built-in client IP capture functions & client_addr
            (SQL_ATTRDEFS, [("spine", "cards", "benign_def", "", "host(inet_client_addr())")], "forbidden column default expr"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT client_addr::text FROM pg_catalog.pg_stat_activity")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT inet_client_addr()::text")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT inet_client_port()")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT inet_server_addr()")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", "SELECT inet_server_port()")], "forbidden view definition"),
            # Round 3 P2: combining marks (Mn), precomposed accents, controls (Cc), Zl, & homoglyphs
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "l\u0301atitude", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "l\u00e1titude", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "l\x01atitude", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "l\x7fatitude", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "l\u2028atitude", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "l\u0430titude", 25, "text")], "forbidden column name"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'l\u0301atitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'l\u00e1titude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'l\x01atitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'l\x7fatitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'l\u2028atitude'", 25, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "f", "f", "sql", "j jsonb", "text", [], "SELECT j ->> 'l\u0430titude'", 25, [3802], "jsonb")], "forbidden function"),
            # H1: multi-word spaced/punctuated identifiers
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "client ip", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "street.address", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "device mac", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "wi fi", 25, "text")], "forbidden column name"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v", "v", 'SELECT "client ip" FROM spine.cards')], "forbidden view definition"),
            # H2: domain DEFAULT, sequence, partition key/bound, extended statistics
            (SQL_STANDALONE_TYPES, [("spine", "d_ok", "d", 25, "'latitude'::text")], "forbidden domain default"),
            (SQL_RELATIONS, [("spine", "person_location_seq", "S")], "forbidden relation name (S)"),
            (SQL_PARTITIONS, [("partkey", "spine", "p_ok", "LIST ((payload ->> 'latitude'::text))")], "forbidden partition partkey"),
            (SQL_PARTITIONS, [("partbound", "spine", "p_c", "FOR VALUES IN ('gps_fix')")], "forbidden partition partbound"),
            (SQL_STATISTICS_EXT, [("spine", "intake_overflow", "s_ok", "CREATE STATISTICS s_ok ON ((payload ->> 'geohash'::text)) FROM spine.intake_overflow")], "forbidden statistics"),
            # M1 + Round 2 P2: digit-suffixed & letter<->digit boundary location identifiers
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "lat1", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "lon2", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "gps1", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "latitude1", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "geohash1", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "lat2lon", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "gps2coord", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "geo1loc", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "ipv4", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "ipv6", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "what3words", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "h3_index", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "s2_cell", 25, "text")], "forbidden column name"),
            # v4 Side-Kick R1 [P0-1]: PG18 SQL/JSON RETURNING point|box|line|path across DDL surfaces
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jval_ret", "v", "SELECT (JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box)) AS inside FROM spine.intake_overflow")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jval_path", "v", "SELECT length(JSON_VALUE(payload, '$.p' RETURNING path)) AS d FROM spine.intake_overflow")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jquery_ret", "v", "SELECT JSON_QUERY(payload, '$.a' RETURNING pg_catalog.point[] WITH WRAPPER) IS NOT NULL FROM spine.intake_overflow")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jser_ret", "v", "SELECT JSON_SERIALIZE(payload RETURNING line) IS NOT NULL FROM spine.intake_overflow")], "forbidden view definition"),
            (SQL_ATTRDEFS, [("spine", "intake_overflow", "inside_zone", "s", "(JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box))")], "forbidden column generated expr"),
            (SQL_TABLE_CONSTRAINTS, [("spine", "intake_overflow", "chk_zone", "c", "CHECK (((JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box)) IS NOT NULL))")], "forbidden table constraint"),
            (SQL_INDEXES, [("spine", "intake_overflow", "idx_jval_fence", "CREATE INDEX idx_jval_fence ON spine.intake_overflow USING btree (((JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box))))")], "forbidden index"),
            (SQL_POLICIES, [("spine", "intake_overflow", "pol_jval", "(JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box))", "")], "forbidden RLS policy"),
            (SQL_TRIGGERS, [("spine", "intake_overflow", "trg_jval", "CREATE TRIGGER trg_jval BEFORE INSERT ON spine.intake_overflow FOR EACH ROW WHEN ((JSON_VALUE(new.payload, '$.a' RETURNING point) <@ JSON_VALUE(new.payload, '$.b' RETURNING box))) EXECUTE FUNCTION spine.trg_noop()")], "forbidden trigger"),
            (SQL_FUNCTIONS, [("spine", "fn_jval_pt", "f", "sql", "j jsonb", "boolean", [], "SELECT JSON_VALUE(j, '$.a' RETURNING point) <@ JSON_VALUE(j, '$.b' RETURNING box)", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_jval_dyn", "f", "plpgsql", "j jsonb", "boolean", [], "BEGIN EXECUTE 'SELECT JSON_VALUE($1, ''$.a'' RETURNING point) IS NOT NULL' INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_jval_frag", "f", "plpgsql", "j jsonb", "boolean", [], "BEGIN EXECUTE 'SELECT JSON_VALUE($1, ''$.a'' ' || 'RETURNING point DEFAULT NULL ON EMPTY) IS NOT NULL' INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            # v4 Side-Kick R1 [P0-2]: keyword-named record cols/vars (quoted & unquoted), XMLTABLE, JSON_TABLE, EXECUTE
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_fence_kw", "v", 'SELECT o.overflow_id, (r."in" <@ r."on") AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r("in" point, "on" box)')], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_fence_unq", "v", "SELECT o.overflow_id, (r.range <@ r.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r(range point, groups box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_fence_no_as", "v", "SELECT o.overflow_id, (r.range <@ r.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) r(range point, groups box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_rows_from", "v", "SELECT o.overflow_id, (r.range <@ r.groups) AS inside FROM spine.intake_overflow o, ROWS FROM (jsonb_to_record(o.payload) AS (range point, groups box)) AS r")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jrecset", "v", "SELECT o.overflow_id, (r.set <@ r.range) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_recordset(o.payload) AS r(set point, range box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_path_len", "v", "SELECT o.overflow_id, length(r.range) AS d FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r(range path)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "mv_dist_kw", "m", 'SELECT o.overflow_id, (r."in" <-> r."on") AS dist FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r("in" point, "on" box)')], "forbidden matview definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_xml_fence", "v", """SELECT ("in" <@ "on") AS inside FROM XMLTABLE('/r' PASSING ('<r><in>(5,5)</in><on>(0,0),(10,10)</on></r>'::xml) COLUMNS "in" point, "on" box)""")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_xml_unq", "v", """SELECT (range <@ groups) AS inside FROM XMLTABLE('/r' PASSING ('<r><range>(5,5)</range><groups>(0,0),(10,10)</groups></r>'::xml) COLUMNS range point, groups box)""")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jtbl_unq", "v", """SELECT (range <@ groups) AS inside FROM spine.intake_overflow, JSON_TABLE(payload, '$' COLUMNS (range point PATH '$.a', groups box PATH '$.b'))""")], "forbidden view definition"),
            (SQL_POLICIES, [("spine", "intake_overflow", "pol_fence", "EXISTS (SELECT 1 FROM jsonb_to_record(payload) AS r(range point, groups box) WHERE r.range <@ r.groups)", "")], "forbidden RLS policy"),
            (SQL_FUNCTIONS, [("spine", "fn_decl_kw", "f", "plpgsql", "", "boolean", [], "DECLARE range point; groups box; BEGIN range := '(0,0)'; groups := '(0,0),(1,1)'; RETURN range <@ groups; END;", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_decl_pgcat", "f", "plpgsql", "", "double precision", [], "DECLARE range pg_catalog.point; groups pg_catalog.point; BEGIN range := '(0,0)'; groups := '(3,4)'; RETURN range <-> groups; END;", 701, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_sql_atomic", "f", "sql", "j jsonb", "boolean", [], "CREATE FUNCTION spine.fn_sql_atomic(j jsonb) RETURNS boolean LANGUAGE sql IMMUTABLE BEGIN ATOMIC SELECT (r.range <@ r.groups) FROM jsonb_to_record(j) AS r(range point, groups box); END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_exec_jrec", "f", "plpgsql", "j jsonb", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE 'SELECT (r.a <@ r.b) FROM jsonb_to_record($1) AS r(a point, b box)' INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_exec_tmp_kw", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'CREATE TEMP TABLE tmp_k (set point, range box)'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_exec_dom", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'CREATE DOMAIN spine.d AS point'; END;", 2278, [], "")], "forbidden function"),
            # v4 local-attacker R2 [P0-1] & [P1-1]: WITH ORDINALITY, bare AS (...), LOCAL/GLOBAL TEMP TABLE, ALTER TYPE ADD ATTRIBUTE
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_with_ord_alias", "v", "SELECT o.overflow_id, (r.range <@ r.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) WITH ORDINALITY r(range point, groups box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_with_ord_as", "v", "SELECT o.overflow_id, (range <@ groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) WITH ORDINALITY AS (range point, groups box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_bare_as_list", "v", "SELECT o.overflow_id, (range <@ groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (range point, groups box)")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "fn_exec_with_ord", "f", "plpgsql", "j jsonb", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE 'SELECT (r.range <@ r.groups) FROM jsonb_to_record($1) WITH ORDINALITY r(range point, groups box)' INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_exec_local_tmp", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'CREATE LOCAL TEMPORARY TABLE IF NOT EXISTS pg_temp.t (range point, groups box)'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_exec_global_tmp", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'CREATE GLOBAL TEMPORARY TABLE IF NOT EXISTS pg_temp.t (range point, groups box)'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_exec_alt_attr", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'ALTER TYPE pg_temp.t ADD ATTRIBUTE range point'; END;", 2278, [], "")], "forbidden function"),
            # v4 Side-Kick R2 [P0-1]: unreserved PG18 aliases (filter/within/between/over/values) & bare AS (insert|update|delete|values|merge ...)
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_alias_filter", "v", "SELECT o.overflow_id, (filter.range <@ filter.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) filter(range point, groups box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_alias_within", "v", "SELECT o.overflow_id, length(within.range) AS d FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) within(range path)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_alias_between", "v", "SELECT o.overflow_id, (between.range <@ between.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) between(range point, groups box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_alias_over", "v", "SELECT o.overflow_id, (over.range <@ over.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) over(range point, groups box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_alias_over_part", "v", "SELECT o.overflow_id, (over.partition <@ over.rows) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) over(partition point, rows box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_alias_values", "v", "SELECT o.overflow_id, (values.range <@ values.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) values(range point, groups box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "mv_alias_filter", "m", "SELECT o.overflow_id, (filter.range <@ filter.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) filter(range point, groups box)")], "forbidden matview definition"),
            (SQL_POLICIES, [("spine", "intake_overflow", "pol_alias_filter", "EXISTS (SELECT 1 FROM jsonb_to_record(payload) filter(range point, groups box) WHERE filter.range <@ filter.groups)", "")], "forbidden RLS policy"),
            (SQL_FUNCTIONS, [("spine", "fn_alias_within_sql", "f", "sql", "j jsonb", "boolean", [], "SELECT (within.range <@ within.groups) FROM jsonb_to_record(j) within(range point, groups box)", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_alias_filter_atomic", "f", "sql", "j jsonb", "boolean", [], "CREATE FUNCTION spine.fn_alias_filter_atomic(j jsonb) RETURNS boolean LANGUAGE sql IMMUTABLE BEGIN ATOMIC SELECT (filter.range <@ filter.groups) FROM jsonb_to_record(j) filter(range point, groups box); END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_alias_filter_exec", "f", "plpgsql", "j jsonb", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE 'SELECT (filter.range <@ filter.groups) FROM jsonb_to_record($1) filter(range point, groups box)' INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_upd_del", "v", "SELECT o.overflow_id, (update <@ delete) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (update point, delete box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_ins_upd", "v", "SELECT o.overflow_id, (insert <@ update) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (insert point, update box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_del_mrg", "v", "SELECT o.overflow_id, (delete <@ merge) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (delete point, merge box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_val_ins", "v", "SELECT o.overflow_id, (values <@ insert) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (values point, insert box)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_upd_txt_pt", "v", "SELECT o.overflow_id, range FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (update text, range point)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_ins_txt_pt", "v", "SELECT o.overflow_id, range FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (insert text, range point)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_del_txt_pt", "v", "SELECT o.overflow_id, range FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (delete text, range point)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_quoted_sel", "v", 'SELECT o.overflow_id, ("select" <@ "with") AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS ("select" point, "with" box)')], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_as_mat_alias", "v", "SELECT o.overflow_id, (materialized.range <@ materialized.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS materialized(range point, groups box)")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "fn_as_upd_exec", "f", "plpgsql", "j jsonb", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE 'SELECT (update <@ delete) FROM jsonb_to_record($1) AS (update point, delete box)' INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            # v4 Side-Kick R2 [P0-2]: 3-part <db>.pg_catalog.<spatial>, quoted, format(), & schema-qualified spatial types
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_3part_cast", "v", "SELECT '(0,0)'::postgres.pg_catalog.point IS NOT NULL AS ok")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_3part_cast_kw", "v", "SELECT CAST('(0,0)' AS postgres.pg_catalog.box) IS NOT NULL AS ok")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_3part_jval", "v", "SELECT JSON_VALUE(payload, '$.a' RETURNING postgres.pg_catalog.point) IS NOT NULL FROM spine.intake_overflow")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "fn_3part_decl", "f", "plpgsql", "", "boolean", [], "DECLARE p postgres.pg_catalog.point; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_3part_jrec", "v", "SELECT r.a FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r(a postgres.pg_catalog.point)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_3part_quoted", "v", 'SELECT \'(0,0)\'::"postgres"."pg_catalog"."point" IS NOT NULL AS ok')], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_3part_arr", "v", "SELECT '{}'::postgres.pg_catalog._point IS NOT NULL AS ok")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_3part_uesc", "v", r"""SELECT '(0,0)'::"postgres".U&"pg_\0063atalog".U&"p\006fint" IS NOT NULL AS ok""")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "fn_3part_fmt_i", "f", "plpgsql", "", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE format('SELECT ''(0,0)''::%I.pg_catalog.point IS NOT NULL', current_database()) INTO ok; RETURN ok; END;", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_3part_fmt_s", "f", "plpgsql", "v text", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE format('SELECT CAST($1 AS %s.pg_catalog.box) IS NOT NULL', current_database()) INTO ok USING v; RETURN ok; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_3part_concat", "f", "plpgsql", "v text", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE 'SELECT $1::' || format('%I.pg_catalog.point', current_database()) INTO ok USING v; RETURN ok; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_3part_fmt_ii", "f", "plpgsql", "v text", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE format('SELECT $1::%I.%I.point IS NOT NULL', current_database(), 'pg_catalog') INTO ok USING v; RETURN ok; END;", 16, [25], "text")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_pgtemp_cast", "v", "SELECT '(0,0)'::pg_temp.point IS NOT NULL AS ok")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "fn_pgtemp_decl", "f", "plpgsql", "", "boolean", [], "DECLARE p pg_temp.point; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            # v4 Side-Kick R2 [P0-3]: CURSOR params, STORAGE/COMPRESSION/column attrs, anonymous DDL type slots, CREATE DOMAIN without AS
            (SQL_FUNCTIONS, [("spine", "fn_cursor_kw", "f", "plpgsql", "", "boolean", [], "DECLARE c CURSOR (range point, groups box) FOR SELECT 1; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_scroll_cursor", "f", "plpgsql", "", "boolean", [], "DECLARE c SCROLL CURSOR (range point, groups box) FOR SELECT 1; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_noscroll_cursor", "f", "plpgsql", "", "boolean", [], "DECLARE c NO SCROLL CURSOR (range path) IS SELECT 1; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_cursor_def", "f", "plpgsql", "", "boolean", [], """DECLARE c CURSOR ("in" point := '(0,0)', a text := 'x', groups box DEFAULT '(0,0),(1,1)') FOR SELECT 1; BEGIN RETURN true; END;""", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_tmp_storage", "f", "plpgsql", "", "void", [], "BEGIN CREATE TEMP TABLE t (x point STORAGE PLAIN, y box STORAGE PLAIN, p path COMPRESSION pglz); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_alt_storage", "f", "plpgsql", "", "void", [], "BEGIN ALTER TABLE pg_temp.t ADD COLUMN range point STORAGE EXTERNAL; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_alt_compress", "f", "plpgsql", "", "void", [], "BEGIN ALTER TABLE pg_temp.t ADD COLUMN range path COMPRESSION lz4; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_tmp_attrs", "f", "plpgsql", "", "void", [], "BEGIN CREATE TEMP TABLE t (x point OPTIONS (k 'v'), y box DEFERRABLE, z path ENFORCED); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_alt_attr_casc", "f", "plpgsql", "", "void", [], "BEGIN ALTER TYPE pg_temp.t ADD ATTRIBUTE range point CASCADE; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_alt_attr_rest", "f", "plpgsql", "", "void", [], "BEGIN ALTER TYPE pg_temp.t ADD ATTRIBUTE range box RESTRICT; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_anon_fn", "f", "plpgsql", "", "void", [], "BEGIN CREATE FUNCTION pg_temp.f(point, box) RETURNS boolean LANGUAGE sql AS $g$ SELECT $1 <@ $2 $g$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_anon_fn_modes", "f", "plpgsql", "", "void", [], "BEGIN CREATE OR REPLACE FUNCTION pg_temp.f(IN point, OUT box, INOUT path, VARIADIC point[]) RETURNS record LANGUAGE sql AS $g$ SELECT $1 $g$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_anon_proc", "f", "plpgsql", "", "void", [], "BEGIN CREATE OR REPLACE PROCEDURE pg_temp.p(point, box, INOUT ok boolean) LANGUAGE plpgsql AS $g$ BEGIN ok := $1 <@ $2; END $g$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_anon_prepare", "f", "plpgsql", "", "void", [], "BEGIN PREPARE p (point, box) AS SELECT $1 <@ $2; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_anon_prep_exec", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'PREPARE p (point, box) AS SELECT $1 <@ $2'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_op_leftarg", "f", "plpgsql", "", "void", [], "BEGIN CREATE OPERATOR pg_temp.~~> (LEFTARG = point, RIGHTARG = box, FUNCTION = pg_catalog.box_contain_pt); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_op_bare_sym", "f", "plpgsql", "", "void", [], "BEGIN CREATE OPERATOR + (LEFTARG = point, RIGHTARG = box, PROCEDURE = fn); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_alt_fn_anon", "f", "plpgsql", "", "void", [], "BEGIN ALTER FUNCTION pg_temp.f(point, box) IMMUTABLE; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_alt_op_anon", "f", "plpgsql", "", "void", [], "BEGIN ALTER OPERATOR pg_temp.~~> (point, box) OWNER TO current_user; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_agg_anon", "f", "plpgsql", "", "void", [], "BEGIN CREATE AGGREGATE pg_temp.agg(point) (SFUNC = fn, STYPE = int); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_agg_stype", "f", "plpgsql", "", "void", [], "BEGIN CREATE AGGREGATE pg_temp.agg(int) (SFUNC = fn, STYPE = point); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_agg_ordby", "f", "plpgsql", "", "void", [], "BEGIN CREATE AGGREGATE pg_temp.agg(ORDER BY point) (SFUNC = fn, STYPE = int); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_agg_pt_ordby", "f", "plpgsql", "", "void", [], "BEGIN CREATE AGGREGATE pg_temp.agg(point ORDER BY box) (SFUNC = fn, STYPE = int); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_agg_basetype", "f", "plpgsql", "", "void", [], "BEGIN CREATE AGGREGATE pg_temp.agg(BASETYPE = point, SFUNC = fn, STYPE = int); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_cast_src", "f", "plpgsql", "", "void", [], "BEGIN CREATE CAST (point AS text) WITH INOUT; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_cast_tgt", "f", "plpgsql", "", "void", [], "BEGIN CREATE CAST (text AS point) WITH INOUT; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_range_sub", "f", "plpgsql", "", "void", [], "BEGIN CREATE TYPE pg_temp.r AS RANGE (SUBTYPE = point); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_dom_2part", "f", "plpgsql", "", "void", [], "BEGIN CREATE DOMAIN pg_temp.range point; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_dom_1part", "f", "plpgsql", "", "void", [], "BEGIN CREATE DOMAIN range point; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_dom_quoted", "f", "plpgsql", "", "void", [], 'BEGIN CREATE DOMAIN "range" point; END;', 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_dom_3part", "f", "plpgsql", "", "void", [], "BEGIN CREATE DOMAIN postgres.pg_temp.range point NOT NULL; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_dom_arr", "f", "plpgsql", "", "void", [], "BEGIN CREATE DOMAIN pg_temp.range point[] DEFAULT '{}'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_dom_exec", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'CREATE DOMAIN pg_temp.range point'; END;", 2278, [], "")], "forbidden function"),
            # v4 Local-Attacker R3 pre-push catches (4 P0, 1 P1, 1 P2):
            # [P0-1]: between(exists point, groups box)
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_alias_between_exists", "v", "SELECT o.overflow_id, (between.exists <@ between.groups) AS inside FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) between(exists point, groups box)")], "forbidden view definition"),
            # [P0-2]: DDL keyword object names (set/alter/drop/values/columns/cursor/language/owner/rename/begin/returns)
            (SQL_FUNCTIONS, [("spine", "fn_ddl_tbl_set", "f", "plpgsql", "", "void", [], "BEGIN CREATE TEMP TABLE set (range point, groups box); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_tbl_alter", "f", "plpgsql", "", "void", [], "BEGIN CREATE TEMP TABLE alter (range point, groups box); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_tbl_drop", "f", "plpgsql", "", "void", [], "BEGIN CREATE TEMP TABLE drop (range point, groups box); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_exec_tbl_set", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE 'CREATE TEMP TABLE set (range point, groups box)'; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_fn_set", "f", "plpgsql", "", "void", [], "BEGIN CREATE FUNCTION pg_temp.set(point, box) RETURNS boolean LANGUAGE sql AS $g$ SELECT $1 <@ $2 $g$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_fn_cols", "f", "plpgsql", "", "void", [], "BEGIN CREATE FUNCTION pg_temp.columns(point, box) RETURNS boolean LANGUAGE sql AS $g$ SELECT $1 <@ $2 $g$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_fn_cur", "f", "plpgsql", "", "void", [], "BEGIN CREATE FUNCTION pg_temp.cursor(point, box) RETURNS boolean LANGUAGE sql AS $g$ SELECT $1 <@ $2 $g$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_agg_set", "f", "plpgsql", "", "void", [], "BEGIN CREATE AGGREGATE pg_temp.set(point) (SFUNC = fn, STYPE = int); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_type_set", "f", "plpgsql", "", "void", [], "BEGIN CREATE TYPE pg_temp.set (INPUT = fn_in, OUTPUT = fn_out, ELEMENT = point); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_type_cols", "f", "plpgsql", "", "void", [], "BEGIN CREATE TYPE pg_temp.columns (INPUT = fn_in, OUTPUT = fn_out, ELEMENT = point); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_alt_fn_set", "f", "plpgsql", "", "void", [], "BEGIN ALTER FUNCTION pg_temp.set(point, box) IMMUTABLE; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_drop_proc_val", "f", "plpgsql", "", "void", [], "BEGIN DROP PROCEDURE pg_temp.values(point, box); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_ddl_prep_cols", "f", "plpgsql", "", "void", [], "BEGIN PREPARE columns (point, box) AS SELECT $1 <@ $2; END;", 2278, [], "")], "forbidden function"),
            # [P0-3]: PL/pgSQL in_declare not reset by `AS begin;` inside DECLARE cursor query
            (SQL_FUNCTIONS, [("spine", "fn_decl_as_begin", "f", "plpgsql", "", "boolean", [], "DECLARE c CURSOR FOR SELECT 1 AS begin; range point; groups box; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            # [P0-4]: format() placeholder qualifiers (%I., %I.%I., %10$I., %-1I.) across all rules
            (SQL_FUNCTIONS, [("spine", "fn_fmt_pos10", "f", "plpgsql", "v text", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE format('SELECT $1::%10$I.point IS NOT NULL', 'pg_catalog') INTO ok USING v; RETURN ok; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_neg1", "f", "plpgsql", "v text", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE format('SELECT $1::%-1I.point IS NOT NULL', 'pg_catalog') INTO ok USING v; RETURN ok; END;", 16, [25], "text")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_jval_1", "f", "plpgsql", "j jsonb", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE format('SELECT JSON_VALUE($1, ''$.a'' RETURNING %I.point) IS NOT NULL', 'pg_catalog') INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_jval_2", "f", "plpgsql", "j jsonb", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE format('SELECT JSON_VALUE($1, ''$.a'' RETURNING %I.%I.point) IS NOT NULL', current_database(), 'pg_catalog') INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_tmp_tbl", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE format('CREATE TEMP TABLE t (x %I.point)', 'pg_catalog'); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_decl", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE format('DO $d$ DECLARE p %I.point; BEGIN END $d$', 'pg_catalog'); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_alt_col", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE format('ALTER TABLE pg_temp.t ADD COLUMN x %I.point', 'pg_catalog'); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_dom", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE format('CREATE DOMAIN pg_temp.d %I.point', 'pg_catalog'); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_fn_arg", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE format('CREATE FUNCTION pg_temp.f(%I.point) RETURNS boolean LANGUAGE sql AS $g$ SELECT true $g$', 'pg_catalog'); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_prepare", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE format('PREPARE q (%I.point, %I.box) AS SELECT $1 <@ $2', 'pg_catalog', 'pg_catalog'); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_jrec", "f", "plpgsql", "j jsonb", "boolean", [], "DECLARE ok boolean; BEGIN EXECUTE format('SELECT r.a IS NOT NULL FROM jsonb_to_record($1) AS r(a %I.point)', 'pg_catalog') INTO ok USING j; RETURN ok; END;", 16, [3802], "jsonb")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fmt_op", "f", "plpgsql", "", "void", [], "BEGIN EXECUTE format('CREATE OPERATOR pg_temp.~~> (LEFTARG = %I.point, RIGHTARG = %I.box, FUNCTION = fn)', 'pg_catalog', 'pg_catalog'); END;", 2278, [], "")], "forbidden function"),
            # [P2-1]: CREATE/DROP TRANSFORM FOR <type> LANGUAGE ... & DROP CAST IF EXISTS (point AS text)
            (SQL_FUNCTIONS, [("spine", "fn_transform_create", "f", "plpgsql", "", "void", [], "BEGIN CREATE TRANSFORM FOR point LANGUAGE plpgsql (FROM SQL WITH FUNCTION f1, TO SQL WITH FUNCTION f2); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_transform_drop", "f", "plpgsql", "", "void", [], "BEGIN DROP TRANSFORM IF EXISTS FOR path LANGUAGE plpgsql; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_drop_cast_if_exists_src", "f", "plpgsql", "", "void", [], "BEGIN DROP CAST IF EXISTS (point AS text); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_drop_cast_if_exists_tgt", "f", "plpgsql", "", "void", [], "BEGIN DROP CAST IF EXISTS (text AS point); END;", 2278, [], "")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jtbl_def_path_lit", "v", "SELECT jt.a FROM spine.intake_overflow o, JSON_TABLE(o.payload, '$' COLUMNS (a text DEFAULT path '((0,0),(1,1))' PATH '$.a')) AS jt")], "forbidden view definition"),
            # v4 Delta-Attacker catches on 2a8dcb45 (2 P0, 1 P2):
            # [P0-1]: typed `path '...'` literals inside DEFAULT/expr/non-COLUMNS type lists
            (SQL_FUNCTIONS, [("spine", "fn_tbl_def_path_case", "f", "plpgsql", "", "void", [], "BEGIN CREATE TEMP TABLE t (x text DEFAULT CASE WHEN true THEN path '((0,0),(1,1))'::text END); END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_fn_def_path_lit", "f", "plpgsql", "", "void", [], "BEGIN CREATE FUNCTION pg_temp.f(x text DEFAULT '' || path '((0,0),(1,1))'::text) RETURNS text LANGUAGE sql AS $g$ SELECT x $g$; END;", 2278, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_cur_def_path_lit", "f", "plpgsql", "", "boolean", [], "DECLARE c CURSOR (x text DEFAULT CASE WHEN true THEN path '((0,0),(1,1))'::text END) FOR SELECT 1; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jtbl_def_case_path", "v", "SELECT jt.a FROM spine.intake_overflow o, JSON_TABLE(o.payload, '$' COLUMNS (a text DEFAULT CASE WHEN true THEN path '((0,0),(1,1))'::text END PATH '$.a')) AS jt")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jtbl_def_not_path", "v", "SELECT jt.a FROM spine.intake_overflow o, JSON_TABLE(o.payload, '$' COLUMNS (a boolean DEFAULT NOT path '((0,0),(1,1))' IS NULL PATH '$.a')) AS jt")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jtbl_def_cat_path", "v", "SELECT jt.a FROM spine.intake_overflow o, JSON_TABLE(o.payload, '$' COLUMNS (a text DEFAULT '' || path '((0,0),(1,1))'::text PATH '$.a')) AS jt")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jtbl_def_dist_path", "v", "SELECT jt.a FROM spine.intake_overflow o, JSON_TABLE(o.payload, '$' COLUMNS (a boolean DEFAULT x IS DISTINCT FROM path '((0,0),(1,1))' PATH '$.a')) AS jt")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_xml_def_case_path", "v", "SELECT a FROM XMLTABLE('/r' PASSING ('<r/>'::xml) COLUMNS a text DEFAULT CASE WHEN true THEN path '((0,0),(1,1))'::text END)")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_jtbl_qual_path_lit", "v", "SELECT jt.a FROM spine.intake_overflow o, JSON_TABLE(o.payload, '$' COLUMNS (a text DEFAULT pg_temp.path '((0,0),(1,1))' PATH '$.a')) AS jt")], "forbidden view definition"),
            # [P0-2]: in_declare not cleared by `1 > begin` or `1 >> begin`
            (SQL_FUNCTIONS, [("spine", "fn_decl_gt_begin", "f", "plpgsql", "", "boolean", [], "DECLARE c CURSOR FOR SELECT 1 > begin FROM t; range point; groups box; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            (SQL_FUNCTIONS, [("spine", "fn_decl_rshift_begin", "f", "plpgsql", "", "boolean", [], "DECLARE c CURSOR FOR SELECT 1 >> begin FROM t; range point; groups box; BEGIN RETURN true; END;", 16, [], "")], "forbidden function"),
            # v4 Side-Kick R1 [P1-1]: pg_stat_wal_receiver / pg_stat_get_wal_receiver() network endpoint exposure
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_wal_rcv", "v", "SELECT sender_host, sender_port, conninfo FROM pg_catalog.pg_stat_wal_receiver")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_wal_rcv_fn", "v", "SELECT sender_host, sender_port, conninfo FROM pg_catalog.pg_stat_get_wal_receiver()")], "forbidden view definition"),
            (SQL_FUNCTIONS, [("spine", "f_wal_rcv", "f", "sql", "", "text", [], "SELECT conninfo FROM pg_catalog.pg_stat_wal_receiver", 25, [], "")], "forbidden function"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_sender_host", "v", "SELECT sender_host FROM spine.cards")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_sender_port", "v", "SELECT sender_port FROM spine.cards")], "forbidden view definition"),
            # Other Invariant 2 surfaces
            (SQL_DOMAIN_CONSTRAINTS, [("spine", "d_ok", "d_chk", "CHECK ((VALUE->>'bssid') IS NULL)")], "forbidden domain constraint"),
            (SQL_ENUM_LABELS, [("spine", "e_ok", "gps_fix")], "forbidden enum label"),
            (SQL_ATTRDEFS, [("spine", "intake_overflow", "tag", "v", "(payload ->> 'wi-fi'::text)")], "forbidden column generated expr"),
            (SQL_TABLE_CONSTRAINTS, [("spine", "intake_overflow", "chk_ok", "c", "CHECK ((payload #>> '{user,lon}') IS NULL)")], "forbidden table constraint"),
            (SQL_INDEXES, [("spine", "intake_overflow", "idx_ok", "CREATE INDEX idx_ok ON spine.intake_overflow USING btree ((payload ->> 'geohash'::text))")], "forbidden index"),
            (SQL_POLICIES, [("spine", "intake_overflow", "p_ok", "(payload ->> 'cell_tower') IS NULL", "")], "forbidden RLS policy"),
            (SQL_TRIGGERS, [("spine", "intake_overflow", "t_ok", "CREATE TRIGGER t_ok BEFORE INSERT ON spine.intake_overflow FOR EACH ROW WHEN ((new.payload ->> 'longitude') IS NOT NULL) EXECUTE FUNCTION spine.f()")], "forbidden trigger"),
        ]
        for query, rows, needle in cases:
            with self.subTest(needle=needle, rows=rows):
                violations = audit_live_catalog(_FakeConn({query: rows}))
                self.assertTrue(any(needle in v for v in violations), f"expected {needle!r} in {violations!r}")

    def test_legitimate_campus_and_hmac_vocabulary_has_zero_false_positives(self) -> None:
        for ident in (
            "campus", "zone", "scope_zone", "floor_zone", "site_zone",
            "building", "building_controls", "handle_mac", "code_mac",
            "blast_radius_cap", "rule_path", "search_path", "inclusion_traces",
            "endpoint", "checkpoint_id", "array_position", "card_triage_signals",
            "escalated_at", "template_slots", "tenant_isolation", "s2", "u1", "v2",
        ):
            self.assertEqual(find_forbidden_location_terms(ident), [], f"false positive on {ident!r}")

        # Regression guard from 0126: apostrophes inside SQL line comments in
        # prosrc must never bridge into a fake single-quoted string (`check_in`).
        prosrc_with_comments = (
            "BEGIN\n"
            "    -- retain parent's decision.\n"
            "    -- queued a parent check:\n"
            "    -- in IMMEDIATE mode precedes this child's act.\n"
            "    RETURN NEW;\n"
            "END;"
        )
        self.assertEqual(find_forbidden_location_terms(prosrc_with_comments, is_sql=True), [])

        # Overloaded built-in pg_catalog procs that have non-spatial overloads
        # (`max(int4)`, `length(text)`) and plain English error strings mentioning
        # `point`/`path` must NEVER false-positive.
        self.assertEqual(
            audit_live_catalog(_FakeConn({
                SQL_VIEWS_AND_MATVIEWS: [
                    ("spine", "v_ok", "v", "SELECT max(1) AS m, length('abc') AS l"),
                    ("spine", "v_ok_cte", "v", "WITH cte(a) AS (SELECT box FROM spine.cards) SELECT a FROM cte"),
                    ("spine", "v_ok_cte_bare", "v", "WITH cte(a) AS (SELECT box) SELECT a FROM cte"),
                    ("spine", "v_ok_cte_mat", "v", "WITH cte(a) AS MATERIALIZED (SELECT box FROM spine.cards) SELECT a FROM cte"),
                    ("spine", "v_ok_cte_upd", "v", "WITH cte(a) AS (UPDATE spine.cards SET state = 'ok' WHERE path = 'a' RETURNING t.path) SELECT a FROM cte"),
                    ("spine", "v_ok_cte_del", "v", "WITH cte(a) AS (DELETE FROM spine.cards WHERE path = 'a' RETURNING t.path) SELECT a FROM cte"),
                    ("spine", "v_ok_cte_ins", "v", "WITH cte(a) AS (INSERT INTO spine.cards (x) VALUES (NOT path) RETURNING t.path) SELECT a FROM cte"),
                    ("spine", "v_ok_filter", "v", "SELECT count(*) FILTER (WHERE path IS NOT NULL), count(*) FILTER (WHERE path = 'a') FROM spine.cards"),
                    ("spine", "v_ok_within", "v", "SELECT percentile_disc(0.5) WITHIN GROUP (ORDER BY path) FROM spine.cards"),
                    ("spine", "v_ok_over", "v", "SELECT count(*) OVER (PARTITION BY card_id ORDER BY path) FROM spine.cards"),
                    ("spine", "v_ok_between", "v", "SELECT (a + b) BETWEEN (SELECT path FROM spine.cards) AND 10 FROM spine.cards"),
                    ("spine", "v_ok_cast_path", "v", "SELECT CAST(path AS text), func(card_id, path), jsonb_path_exists(payload, '$.path') FROM spine.cards"),
                    ("spine", "v_ok_where_sub", "v", "SELECT path, '$.path', 'file.path', '1.0' FROM spine.cards WHERE subtype = path AND element = path"),
                    # [P1-1] benign zero-FP controls: JSON_TABLE/XMLTABLE PATH '...', DML RETURNING path;, (SELECT col AS path)
                    ("spine", "v_ok_jtbl_path", "v", "SELECT jt.a FROM spine.intake_overflow o, JSON_TABLE(o.payload, '$' COLUMNS (a text PATH '$.a', b text[] PATH '$.b', c varchar(10) PATH '$.c', d jsonb FORMAT JSON ENCODING UTF8 PATH '$.d', e boolean EXISTS PATH '$.e', NESTED PATH '$.items' COLUMNS (f text PATH '$.f'))) AS jt"),
                    ("spine", "v_ok_xml_path", "v", "SELECT a FROM XMLTABLE('/r' PASSING ('<r><a>1</a></r>'::xml) COLUMNS a text PATH 'a', b text[] PATH 'b', c varchar(10) PATH 'c')"),
                    ("spine", "v_ok_sub_as_path", "v", "SELECT (SELECT card_id AS path)"),
                    ("spine", "v_ok_cte_as_box", "v", "WITH c AS (SELECT 1 AS box) SELECT box FROM c"),
                    ("spine", "v_ok_cte_ret_path", "v", "WITH c AS (UPDATE spine.cards SET state = 'ok' RETURNING path) SELECT path FROM c"),
                    # [P2-1] modulo operator before s.path outside format() string literal
                    ("spine", "v_ok_mod_s_path", "v", "SELECT x % s.path, y FROM spine.cards s"),
                ],
                SQL_FUNCTIONS: [
                    (
                        "spine", "f_ok", "f", "plpgsql", "", "text", [],
                        "BEGIN IF false THEN RAISE EXCEPTION 'cannot proceed at this point'; END IF; RETURN 'the lawful path'; END;",
                        25, [], "",
                    ),
                    (
                        "spine", "f_ok_box_var", "f", "plpgsql", "", "text", [],
                        "DECLARE box spine.emergency_handoff_outbox; BEGIN IF false THEN RAISE EXCEPTION 'cannot select from this point'; END IF; RETURN box.state; END;",
                        25, [], "",
                    ),
                    (
                        "spine", "f_ok_ret_box", "f", "plpgsql", "", "text", [],
                        "DECLARE box text; BEGIN box := 'ok'; RETURN box; END;",
                        25, [], "",
                    ),
                    (
                        "spine", "f_ok_default_path", "f", "sql", "a text DEFAULT path", "text", [],
                        "CREATE FUNCTION spine.f_ok_default_path(a text DEFAULT path) RETURNS text LANGUAGE sql AS $$ SELECT a $$",
                        25, [25], "text",
                    ),
                    (
                        "spine", "f_ok_ctas_func", "f", "plpgsql", "", "text", [],
                        "BEGIN CREATE TABLE pg_temp.t_ok AS SELECT func(x, path) FROM spine.cards; RETURN 'ok'; END;",
                        25, [], "",
                    ),
                    (
                        "spine", "f_ok_dml_ret_path", "f", "plpgsql", "", "text", [],
                        "DECLARE v text; BEGIN UPDATE spine.cards SET state = 'ok' RETURNING path INTO v; INSERT INTO spine.cards (x) VALUES ('a') RETURNING path; RETURN v; END;",
                        25, [], "",
                    ),
                ],
            })),
            [],
        )


# ── Live PG18 integration tests & negative witnesses ─────────────────────────

class NoPersonLocationSchemaLiveTest(unittest.TestCase):
    """Live PostgreSQL 18 catalog verification against the fully migrated
    database (0001..0155) plus rolled-back DDL negative witnesses proving every
    invariant bites on real PG18 catalogs."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=False)

    @classmethod
    def tearDownClass(cls) -> None:
        if getattr(cls, "conn", None) is not None and not cls.conn.closed:
            cls.conn.close()

    def _assert_ddl_caught(self, statements: list[str], expected_substring: str) -> None:
        """Execute `statements` inside a rolled-back transaction on the live
        disposable DB and assert `audit_live_catalog` flags `expected_substring`."""
        self._assert_all_ddl_caught(statements, [expected_substring])

    def _assert_all_ddl_caught(
        self,
        statements: list[str],
        expected_substrings: list[str],
        *,
        forbidden_substrings: list[str] | None = None,
    ) -> None:
        """Execute `statements` inside one rolled-back transaction on the live
        disposable DB and assert `audit_live_catalog` flags every expected
        substring (and none of `forbidden_substrings`)."""
        self.conn.rollback()
        try:
            with self.conn.cursor() as cur:
                for stmt in statements:
                    cur.execute(stmt)
            violations = audit_live_catalog(self.conn)
            for expected in expected_substrings:
                self.assertTrue(
                    any(expected in v for v in violations),
                    f"expected violation containing {expected!r} after "
                    f"{statements!r}, got: {violations!r}",
                )
            for unexpected in forbidden_substrings or ():
                self.assertFalse(
                    any(unexpected in v for v in violations),
                    f"unexpected violation containing {unexpected!r} in: {violations!r}",
                )
        finally:
            self.conn.rollback()

    def test_live_migrated_catalog_passes_closed_positive_audit(self) -> None:
        self.conn.rollback()
        violations = audit_live_catalog(self.conn)
        self.assertEqual(
            violations, [],
            "live migrated PG18 catalog violated closed-positive no-person-location "
            f"invariants: {violations}",
        )

    def test_live_allowlist_has_no_stale_json_columns(self) -> None:
        self.conn.rollback()
        actual = live_json_columns(self.conn)
        self.assertEqual(
            actual, ALLOWED_JSON_COLUMNS,
            f"ALLOWED_JSON_COLUMNS drifted from live migrated schema. "
            f"added={sorted(actual - ALLOWED_JSON_COLUMNS)}, "
            f"stale={sorted(ALLOWED_JSON_COLUMNS - actual)}",
        )

    def test_live_witness_rejects_custom_operator_and_indirection_primitives(self) -> None:
        # Exact #2214 R3 bypass: custom operator aliasing jsonb_object_field_text
        # (including when attached to allowlisted extension via ALTER EXTENSION pgcrypto ADD)
        self._assert_ddl_caught(
            [
                "CREATE OPERATOR spine.~~> ("
                "LEFTARG = jsonb, RIGHTARG = text, "
                "FUNCTION = pg_catalog.jsonb_object_field_text)",
            ],
            "unallowlisted operator: spine.~~>",
        )
        self._assert_ddl_caught(
            [
                "CREATE OPERATOR spine.~~> ("
                "LEFTARG = jsonb, RIGHTARG = text, "
                "FUNCTION = pg_catalog.jsonb_object_field_text)",
                "ALTER EXTENSION pgcrypto ADD OPERATOR spine.~~>(jsonb, text)",
            ],
            "unallowlisted operator: spine.~~>",
        )
        # H3: LANGUAGE internal wrapper aliasing jsonb_object_field_text
        # (including when attached to pgcrypto via ALTER EXTENSION pgcrypto ADD)
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_internal(jsonb, text) RETURNS text "
                "LANGUAGE internal IMMUTABLE STRICT AS 'jsonb_object_field_text'",
            ],
            "unallowlisted proc (f/internal): spine.probe_internal",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_internal(jsonb, text) RETURNS text "
                "LANGUAGE internal IMMUTABLE STRICT AS 'jsonb_object_field_text'",
                "ALTER EXTENSION pgcrypto ADD FUNCTION spine.probe_internal(jsonb, text)",
            ],
            "unallowlisted proc (f/internal): spine.probe_internal",
        )
        # Round 2 P2: pgcrypto-mimicking C proc in public backed by $libdir/pgcrypto
        # attached to pgcrypto extension, but outside finite ALLOWED_PGCRYPTO_C_PROCS
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION public.probe_pgcrypto_mimic(text, text) RETURNS bytea "
                "LANGUAGE c IMMUTABLE STRICT AS '$libdir/pgcrypto', 'pg_digest'",
                "ALTER EXTENSION pgcrypto ADD FUNCTION public.probe_pgcrypto_mimic(text, text)",
            ],
            "unallowlisted proc (f/c): public.probe_pgcrypto_mimic",
        )
        # Custom CAST
        self._assert_ddl_caught(
            [
                "CREATE TYPE spine.probe_opaque AS (v text)",
                "CREATE FUNCTION spine.probe_opaque_to_text(spine.probe_opaque) "
                "RETURNS text LANGUAGE sql IMMUTABLE AS $$ SELECT ($1).v $$",
                "CREATE CAST (spine.probe_opaque AS text) "
                "WITH FUNCTION spine.probe_opaque_to_text(spine.probe_opaque) AS ASSIGNMENT",
            ],
            "unallowlisted cast",
        )
        # Non-SELECT rewrite rule on a table (H3)
        self._assert_ddl_caught(
            ["CREATE RULE benign_rewrite AS ON INSERT TO spine.cards DO ALSO NOTHING"],
            "unallowlisted rewrite rule: spine.cards.benign_rewrite",
        )
        # Custom AGGREGATE
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_sfunc(text, text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT COALESCE($1, '') || COALESCE($2, '') $$",
                "CREATE AGGREGATE spine.probe_agg(text) (SFUNC = spine.probe_sfunc, STYPE = text)",
            ],
            "unallowlisted aggregate: spine.probe_agg",
        )
        # Custom OPERATOR FAMILY, COLLATION, TS CONFIG, shell TYPE (H3)
        self._assert_ddl_caught(
            ["CREATE OPERATOR FAMILY spine.probe_opf USING btree"],
            "unallowlisted opfamily: spine.probe_opf",
        )
        self._assert_ddl_caught(
            ['CREATE COLLATION spine.probe_coll FROM "C"'],
            "unallowlisted collation: spine.probe_coll",
        )
        self._assert_ddl_caught(
            ["CREATE TEXT SEARCH CONFIGURATION spine.probe_tscfg (COPY = pg_catalog.simple)"],
            "unallowlisted ts_config: spine.probe_tscfg",
        )
        self._assert_ddl_caught(
            ["CREATE TYPE spine.probe_shell"],
            "unallowlisted custom_type (p): spine.probe_shell",
        )
        # Extra EVENT TRIGGER, FDW, EXTENSION, SCHEMA, PUBLICATION (H2)
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_evt_fn() RETURNS event_trigger "
                "LANGUAGE plpgsql AS $$ BEGIN END $$",
                "CREATE EVENT TRIGGER probe_extra_evt ON ddl_command_end "
                "EXECUTE FUNCTION spine.probe_evt_fn()",
            ],
            "unallowlisted event trigger: probe_extra_evt",
        )
        self._assert_ddl_caught(
            [
                "CREATE FOREIGN DATA WRAPPER probe_fdw",
                "CREATE SERVER probe_srv FOREIGN DATA WRAPPER probe_fdw",
            ],
            "unallowlisted foreign object (fdw): probe_fdw",
        )
        self._assert_ddl_caught(["CREATE EXTENSION vector"], "unallowlisted extension: vector")
        self._assert_ddl_caught(["CREATE SCHEMA stealth_aux"], "unallowlisted schema: stealth_aux")
        self._assert_ddl_caught(
            ["CREATE PUBLICATION probe_pub FOR TABLE spine.cards"],
            "unallowlisted logical replication (publication): probe_pub",
        )

    def test_live_witness_rejects_system_schema_and_row_type_bypasses_c1_c2(self) -> None:
        # C1: table & domain planted in information_schema (including ALTER EXTENSION pgcrypto ADD)
        self._assert_ddl_caught(
            ["CREATE TABLE information_schema.probe_loc (id int)"],
            "unallowlisted system-schema object (class): information_schema.probe_loc",
        )
        self._assert_ddl_caught(
            [
                "CREATE TABLE information_schema.probe_ext_tbl (id text)",
                "ALTER EXTENSION pgcrypto ADD TABLE information_schema.probe_ext_tbl",
            ],
            "unallowlisted system-schema object (class): information_schema.probe_ext_tbl",
        )
        self._assert_ddl_caught(
            [
                "CREATE DOMAIN information_schema.probe_pt AS point",
                "ALTER TABLE spine.cards ADD COLUMN benign_is_pt information_schema.probe_pt",
            ],
            "forbidden column type (r): spine.cards.benign_is_pt",
        )
        # Round 2 P0: in-place tampering of oid < 16384 information_schema table, view, & function
        self._assert_ddl_caught(
            ["ALTER TABLE information_schema.sql_features ADD COLUMN latitude double precision"],
            "tampered information_schema table columns: information_schema.sql_features",
        )
        self._assert_ddl_caught(
            [
                "CREATE OR REPLACE VIEW information_schema.applicable_roles AS "
                "SELECT 'a'::information_schema.sql_identifier AS grantee, "
                "'b'::information_schema.sql_identifier AS role_name, "
                "'NO'::information_schema.yes_or_no AS is_grantable "
                "WHERE ('{}'::jsonb ->> 'latitude') IS NULL",
            ],
            "forbidden view definition: information_schema.applicable_roles",
        )
        self._assert_ddl_caught(
            [
                "CREATE OR REPLACE FUNCTION information_schema._pg_char_max_length("
                "typid oid, typmod integer) RETURNS integer "
                "LANGUAGE sql IMMUTABLE PARALLEL SAFE STRICT AS $$ "
                "SELECT CASE WHEN ('{}'::jsonb ->> 'latitude') IS NULL THEN NULL::integer ELSE 0 END $$",
            ],
            "forbidden function (f/sql): information_schema._pg_char_max_length",
        )
        # C2: table row-type hiding jsonb & pg_catalog view row-type hiding inet
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN sneaky_bag spine.intake_overflow"],
            "unallowlisted json/jsonb column (r): spine.cards.sneaky_bag",
        )
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN sneaky_net pg_catalog.pg_stat_activity"],
            "forbidden column type (r): spine.cards.sneaky_net",
        )

    def test_live_witness_rejects_location_columns_types_h1_m1_and_jsonb(self) -> None:
        # Direct & digit-suffixed (M1) & multi-word spaced (H1) column names
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN latitude double precision"],
            "forbidden column name (r): spine.cards.latitude",
        )
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN lat1 double precision"],
            "forbidden column name (r): spine.cards.lat1",
        )
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN lon1 double precision"],
            "forbidden column name (r): spine.cards.lon1",
        )
        self._assert_ddl_caught(
            ['ALTER TABLE spine.cards ADD COLUMN "client ip" text'],
            "forbidden column name (r): spine.cards.client ip",
        )
        # Round 2 P1/P2: Unicode Cf, fullwidth NFKC, & letter<->digit boundary column names
        self._assert_ddl_caught(
            ['ALTER TABLE spine.cards ADD COLUMN "l\u200batitude" text'],
            "forbidden column name (r): spine.cards.l\u200batitude",
        )
        self._assert_ddl_caught(
            ['ALTER TABLE spine.cards ADD COLUMN "\uff4c\uff41\uff54\uff49\uff54\uff55\uff44\uff45" text'],
            "forbidden column name (r): spine.cards.\uff4c\uff41\uff54\uff49\uff54\uff55\uff44\uff45",
        )
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN lat2lon text"],
            "forbidden column name (r): spine.cards.lat2lon",
        )
        # Round 3 P2: combining marks, precomposed accents, controls (Cc), Zl, homoglyphs, & non-ASCII policy
        for col_name in (
            "l\u0301atitude",
            "l\u00e1titude",
            "l\x01atitude",
            "l\x7fatitude",
            "l\u2028atitude",
            "l\u0430titude",
        ):
            self._assert_ddl_caught(
                [f'ALTER TABLE spine.cards ADD COLUMN "{col_name}" text'],
                f"forbidden column name (r): spine.cards.{col_name}",
            )
        self._assert_ddl_caught(
            ['ALTER TABLE spine.cards ADD COLUMN "caf\u00e9" text'],
            "non-ascii/non-canonical user identifier (column/r)",
        )
        # Spatial & network types (direct, array, domain, composite, range)
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN benign_col point"],
            "forbidden column type (r): spine.cards.benign_col",
        )
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN benign_arr point[]"],
            "forbidden column type (r): spine.cards.benign_arr",
        )
        self._assert_ddl_caught(
            [
                "CREATE DOMAIN spine.benign_dom AS point",
                "ALTER TABLE spine.cards ADD COLUMN benign_dom_col spine.benign_dom",
            ],
            "forbidden column type (r): spine.cards.benign_dom_col",
        )
        self._assert_ddl_caught(
            [
                "CREATE TYPE spine.benign_comp AS (v point)",
                "ALTER TABLE spine.cards ADD COLUMN benign_comp_col spine.benign_comp",
            ],
            "forbidden column type (r): spine.cards.benign_comp_col",
        )
        self._assert_ddl_caught(
            [
                "CREATE TYPE spine.benign_inet_range AS RANGE (subtype = inet)",
                "ALTER TABLE spine.cards ADD COLUMN benign_rng spine.benign_inet_range",
            ],
            "forbidden column type (r): spine.cards.benign_rng",
        )
        # Unallowlisted json/jsonb columns (direct, array, domain)
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN extra_metadata jsonb"],
            "unallowlisted json/jsonb column (r): spine.cards.extra_metadata",
        )
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN extra_json_arr json[]"],
            "unallowlisted json/jsonb column (r): spine.cards.extra_json_arr",
        )
        self._assert_ddl_caught(
            [
                "CREATE DOMAIN spine.benign_bag AS jsonb",
                "ALTER TABLE spine.cards ADD COLUMN extra_dom_bag spine.benign_bag",
            ],
            "unallowlisted json/jsonb column (r): spine.cards.extra_dom_bag",
        )

    def test_live_witness_rejects_c3_c4_and_all_h2_ddl_expression_surfaces(self) -> None:
        # C3: dollar-quoted comment/key smuggling inside SQL function prosrc
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_c3_line(j jsonb) RETURNS text "
                "LANGUAGE sql STABLE AS $fn$ SELECT $a$--$a$ || (j->>'latitude') $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_c3_block(j jsonb) RETURNS text "
                "LANGUAGE sql STABLE AS $fn$ SELECT $a$/*$a$ || (j->>'longitude') $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_c3_key(j jsonb) RETURNS text "
                "LANGUAGE sql STABLE AS $fn$ SELECT j->>$k$client ip$k$ $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_c3_atomic(j jsonb) RETURNS text "
                "LANGUAGE sql STABLE BEGIN ATOMIC SELECT j->>'latitude'; END",
            ],
            "forbidden function",
        )
        # C4: E'...' hex/quote & U&'...' / UESCAPE Unicode escapes inside function prosrc
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_c4_hex(j jsonb) RETURNS text "
                r"LANGUAGE sql STABLE AS $$ SELECT j->>E'l\x61titude' $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_c4_uni(j jsonb) RETURNS text "
                r"LANGUAGE sql STABLE AS $$ SELECT j->>U&'l\0061titude' $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_c4_uescape(j jsonb) RETURNS text "
                r"LANGUAGE sql STABLE AS $$ SELECT j->>U&'l!0061titude' UESCAPE '!' $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_c4_quote(j jsonb) RETURNS text "
                r"LANGUAGE sql STABLE AS $$ SELECT E'\'' || (j->>'latitude') $$",
            ],
            "forbidden function",
        )
        # Round 2 P1: depth-3 nested dynamic SQL decoded & caught; depth-9 fails closed
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_dyn_depth3(j jsonb) RETURNS text "
                "LANGUAGE plpgsql STABLE AS $fn$ DECLARE r text; BEGIN "
                "EXECUTE $d1$ EXECUTE $d2$ EXECUTE $d3$ "
                "SELECT $1 ->> U&'l!0061titude' UESCAPE '!' "
                "$d3$ $d2$ $d1$ INTO r USING j; RETURN r; END $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_dyn_depth9() RETURNS text "
                "LANGUAGE plpgsql STABLE AS $fn$ BEGIN "
                "EXECUTE $d1$ EXECUTE $d2$ EXECUTE $d3$ EXECUTE $d4$ EXECUTE $d5$ "
                "EXECUTE $d6$ EXECUTE $d7$ EXECUTE $d8$ EXECUTE $d9$ "
                "SELECT 'ok' "
                "$d9$ $d8$ $d7$ $d6$ $d5$ $d4$ $d3$ $d2$ $d1$; RETURN 'ok'; END $fn$",
            ],
            "<dynamic-sql-depth-exceeded>",
        )
        # H2: domain DEFAULT, PARTITION BY + partition bound, CREATE STATISTICS, CREATE SEQUENCE
        self._assert_ddl_caught(
            ["CREATE DOMAIN spine.probe_dom_def AS text DEFAULT 'latitude'"],
            "forbidden domain default: spine.probe_dom_def",
        )
        self._assert_ddl_caught(
            ["CREATE TABLE spine.probe_part (payload jsonb) PARTITION BY LIST ((payload->>'latitude'))"],
            "forbidden partition partkey: spine.probe_part",
        )
        self._assert_ddl_caught(
            [
                "CREATE TABLE spine.probe_part_b (tag text) PARTITION BY LIST (tag)",
                "CREATE TABLE spine.probe_part_child PARTITION OF spine.probe_part_b FOR VALUES IN ('gps_fix')",
            ],
            "forbidden partition partbound: spine.probe_part_child",
        )
        self._assert_ddl_caught(
            ["CREATE STATISTICS spine.probe_stat ON tenant_id, (payload->>'geohash') FROM spine.intake_overflow"],
            "forbidden statistics: spine.intake_overflow.probe_stat",
        )
        self._assert_ddl_caught(
            ["CREATE SEQUENCE spine.person_location_seq"],
            "forbidden relation name (S): spine.person_location_seq",
        )
        # Generated (STORED & VIRTUAL), CHECK, VIEW, MATVIEW, INDEX, POLICY, TRIGGER, DOMAIN CHECK, ENUM
        self._assert_ddl_caught(
            [
                "ALTER TABLE spine.intake_overflow ADD COLUMN benign_gen text "
                "GENERATED ALWAYS AS (payload->>'latitude') STORED",
            ],
            "forbidden column generated expr: spine.intake_overflow.benign_gen",
        )
        self._assert_ddl_caught(
            [
                "ALTER TABLE spine.intake_overflow ADD COLUMN benign_vgen text "
                "GENERATED ALWAYS AS (payload->>'gps_coords') VIRTUAL",
            ],
            "forbidden column generated expr: spine.intake_overflow.benign_vgen",
        )
        self._assert_ddl_caught(
            [
                "ALTER TABLE spine.intake_overflow ADD CONSTRAINT benign_chk "
                "CHECK ((payload->>'longitude') IS NULL OR length(payload->>'longitude') > 0)",
            ],
            "forbidden table constraint (c): spine.intake_overflow.benign_chk",
        )
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.benign_view AS "
                "SELECT overflow_id, payload->>'geohash' AS tag FROM spine.intake_overflow",
            ],
            "forbidden view definition: spine.benign_view",
        )
        self._assert_ddl_caught(
            [
                "CREATE MATERIALIZED VIEW spine.benign_matview AS "
                "SELECT overflow_id, payload->>'gps_coords' AS tag "
                "FROM spine.intake_overflow WITH NO DATA",
            ],
            "forbidden matview definition: spine.benign_matview",
        )
        self._assert_ddl_caught(
            ["CREATE INDEX benign_idx ON spine.intake_overflow ((payload->>'latitude'))"],
            "forbidden index: spine.intake_overflow.benign_idx",
        )
        self._assert_ddl_caught(
            [
                "CREATE POLICY benign_pol ON spine.intake_overflow "
                "USING ((payload->>'client_ip') IS DISTINCT FROM 'x')",
            ],
            "forbidden RLS policy: spine.intake_overflow.benign_pol",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.benign_trg_fn() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$",
                "CREATE TRIGGER benign_trg BEFORE INSERT ON spine.intake_overflow "
                "FOR EACH ROW WHEN ((NEW.payload->>'latitude') IS NOT NULL) "
                "EXECUTE FUNCTION spine.benign_trg_fn()",
            ],
            "forbidden trigger: spine.intake_overflow.benign_trg",
        )
        self._assert_ddl_caught(
            ["CREATE DOMAIN spine.benign_dom_chk AS jsonb CHECK ((VALUE->>'bssid') IS NULL)"],
            "forbidden domain constraint: spine.benign_dom_chk",
        )
        self._assert_ddl_caught(
            ["CREATE TYPE spine.benign_enum AS ENUM ('ok', 'gps_fix')"],
            "forbidden enum label: spine.benign_enum",
        )

    def test_live_witness_rejects_round3_scs_jsonpath_uescape_utf8_record_and_ip(self) -> None:
        # Round 3 P0: SET standard_conforming_strings = off on functions & roles
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_scs_desync(j jsonb) RETURNS text "
                "LANGUAGE sql STABLE SET standard_conforming_strings = off "
                r"AS $fn$ SELECT '\'' || '/*' || (j ->> 'latitude') || '*/' $fn$",
            ],
            "unsafe GUC setting (standard_conforming_strings=",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_scs_hex(j jsonb) RETURNS text "
                "LANGUAGE sql STABLE SET standard_conforming_strings = off "
                r"AS $fn$ SELECT j ->> 'l\x61titude' $fn$",
            ],
            "unsafe GUC setting (standard_conforming_strings=",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_scs_exec(j jsonb) RETURNS text "
                "LANGUAGE plpgsql STABLE SET standard_conforming_strings = off "
                r"AS $fn$ DECLARE r text; BEGIN EXECUTE $q$ SELECT $1 ->> 'l\x61titude' $q$ INTO r USING j; RETURN r; END $fn$",
            ],
            "unsafe GUC setting (standard_conforming_strings=",
        )
        self._assert_ddl_caught(
            ["ALTER ROLE postgres SET standard_conforming_strings = off"],
            "unsafe GUC setting (standard_conforming_strings=",
        )
        # Round 3 P0: PG18 JSON / JSONPath \uXXXX and \u{X} escapes
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_jpath_u4(j jsonb) RETURNS jsonb "
                r"""LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_path_query_first(j, '$."\u006catitude"') $$""",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_jval_u4(j jsonb) RETURNS text "
                r"""LANGUAGE sql IMMUTABLE AS $$ SELECT JSON_VALUE(j, '$."\u006catitude"') $$""",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_jpath_ubrace(j jsonb) RETURNS jsonb "
                r"""LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_path_query_first(j, '$."\u{6c}atitude"') $$""",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_json_cast_u4() RETURNS text "
                r"""LANGUAGE sql IMMUTABLE AS $$ SELECT '"\u006catitude"'::jsonb #>> '{}' $$""",
            ],
            "forbidden function",
        )
        # Round 3 P1: UESCAPE with $$!$$, E'!', E'\x21', ''\n'!' on strings & identifiers
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_uesc_dollar(j jsonb) RETURNS text "
                r"LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> U&'l!0061titude' UESCAPE $$!$$ $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_uesc_e(j jsonb) RETURNS text "
                r"LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> U&'l!0061titude' UESCAPE E'!' $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_uesc_ehex(j jsonb) RETURNS text "
                r"LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> U&'l!0061titude' UESCAPE E'\x21' $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_uesc_cont(j jsonb) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> U&'l!0061titude' UESCAPE ''\n'!' $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [r'CREATE VIEW spine.probe_uesc_ident AS SELECT 1 AS U&"l!0061titude" UESCAPE $$!$$'],
            "forbidden column name (v): spine.probe_uesc_ident.latitude",
        )
        # Round 3 P1: UTF-8 byte runs in E'...' (\xXX, octal, 4-byte math-bold, NFKC)
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_utf8_hex(j jsonb) RETURNS text "
                r"LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> E'l\xE2\x80\x8Batitude' $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_utf8_oct(j jsonb) RETURNS text "
                r"LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> E'l\342\200\213atitude' $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_utf8_4byte(j jsonb) RETURNS text "
                r"LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> E'\xF0\x9D\x90\xA5atitude' $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_utf8_nfkc(j jsonb) RETURNS text "
                r"LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> normalize(E'\xEF\xBD\x8C\xEF\xBD\x81\xEF\xBD\x94\xEF\xBD\x89\xEF\xBD\x94\xEF\xBD\x95\xEF\xBD\x84\xEF\xBD\x85', NFKC) $fn$",
            ],
            "forbidden function",
        )
        # Round 3 P1: PG18 natively rejects anonymous `record` view columns and
        # SQL `record[]` return / `record` arg functions; live composite row-type
        # views and `RETURNS [SETOF] record` functions fail closed
        for bad_ddl, exc_cls in (
            (
                "CREATE VIEW spine.v_rec_native AS "
                "SELECT ROW(point(0,0), inet_client_addr(), payload) AS bag FROM spine.events",
                psycopg.errors.InvalidTableDefinition,
            ),
            (
                "CREATE FUNCTION spine.probe_ret_rec_arr() RETURNS record[] "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT ARRAY[ROW(1)] $$",
                (psycopg.errors.InvalidFunctionDefinition, psycopg.errors.FeatureNotSupported),
            ),
            (
                "CREATE FUNCTION spine.probe_arg_rec(r record) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT ''::text $$",
                (psycopg.errors.InvalidFunctionDefinition, psycopg.errors.FeatureNotSupported),
            ),
        ):
            self.conn.rollback()
            try:
                with self.assertRaises(exc_cls):
                    with self.conn.cursor() as cur:
                        cur.execute(bad_ddl)
            finally:
                self.conn.rollback()
        self._assert_ddl_caught(
            ["CREATE VIEW spine.v_rec AS SELECT e AS bag FROM spine.events e"],
            "unallowlisted json/jsonb column (v): spine.v_rec.bag",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_ret_setof_rec() RETURNS SETOF record "
                "LANGUAGE plpgsql STABLE AS $$ BEGIN RETURN; END $$",
            ],
            "forbidden record return type (f/plpgsql): spine.probe_ret_setof_rec",
        )
        # Round 3 P1: built-in client IP capture & function arg/return type unwrapping
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN benign_def text DEFAULT host(inet_client_addr())"],
            "forbidden column default expr: spine.cards.benign_def",
        )
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.benign_ip_view AS "
                "SELECT client_addr::text AS addr FROM pg_catalog.pg_stat_activity",
            ],
            "forbidden view definition: spine.benign_ip_view",
        )
        self._assert_ddl_caught(
            ["CREATE VIEW spine.benign_ica_view AS SELECT inet_client_addr()::text AS addr"],
            "forbidden view definition: spine.benign_ica_view",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_arg_inet(x inet) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT ''::text $$",
            ],
            "forbidden function arg type (f/sql): spine.probe_arg_inet",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_ret_pt() RETURNS point "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT point(0, 0) $$",
            ],
            "forbidden function return type (f/sql): spine.probe_ret_pt",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_ret_stat() RETURNS SETOF pg_catalog.pg_stat_activity "
                "LANGUAGE sql STABLE AS $$ SELECT * FROM pg_catalog.pg_stat_activity LIMIT 0 $$",
            ],
            "forbidden function return type (f/sql): spine.probe_ret_stat",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_ret_rec() RETURNS record "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT ROW(1) $$",
            ],
            "forbidden record return type (f/sql): spine.probe_ret_rec",
        )
        # Round 3 P2: SQL string witnesses for combining/accent/control/Zl/homoglyph
        for tag, lit in (
            ("comb", "l\u0301atitude"),
            ("accent", "l\u00e1titude"),
            ("ctrl1", "l\x01atitude"),
            ("ctrl7f", "l\x7fatitude"),
            ("zl", "l\u2028atitude"),
            ("cyr", "l\u0430titude"),
        ):
            self._assert_ddl_caught(
                [
                    f"CREATE FUNCTION spine.probe_str_{tag}(j jsonb) RETURNS text "
                    f"LANGUAGE sql IMMUTABLE AS $fn$ SELECT j ->> '{lit}' $fn$",
                ],
                "forbidden function",
            )
        # Round 3 final P0-1: JSONPath \xHH, \<char>, and >6-digit \u{0000006c}
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_jp_x(j jsonb) RETURNS jsonb "
                r"""LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_path_query_first(j, '$."\x6catitude"') $$""",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_jp_x_unq(j jsonb) RETURNS jsonb "
                r"LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_path_query_first(j, '$.\x6catitude') $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_jp_esc(j jsonb) RETURNS jsonb "
                r"""LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_path_query_first(j, '$."l\atitude"') $$""",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_jp_u6(j jsonb) RETURNS jsonb "
                r"""LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_path_query_first(j, '$."\u{00006c}atitude"') $$""",
            ],
            "forbidden function",
        )
        # Round 3 final P0-2: in-body SET LOCAL & set_config unsafe GUCs
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_body_scs() RETURNS text LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN SET LOCAL standard_conforming_strings = off; RETURN 'ok'; END $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_body_setcfg() RETURNS text LANGUAGE sql VOLATILE "
                "AS $$ SELECT pg_catalog.set_config('standard_conforming_strings', 'off', true) $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_body_preload() RETURNS text LANGUAGE sql VOLATILE "
                "AS $$ SELECT pg_catalog.set_config('local_preload_libraries', '', true) $$",
            ],
            "forbidden function",
        )
        # Round 3 final P1-1: pg_stat_* row serialization & client port/hostname
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.probe_stat_row AS "
                "SELECT row_to_json(a)::text AS row_txt FROM pg_catalog.pg_stat_activity a",
            ],
            "forbidden view definition: spine.probe_stat_row",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_stat_get_act() RETURNS text LANGUAGE sql STABLE "
                "AS $$ SELECT to_jsonb(a)::text FROM pg_catalog.pg_stat_get_activity(pg_catalog.pg_backend_pid()) a LIMIT 1 $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.probe_stat_repl AS "
                "SELECT row_to_json(r)::text AS row_txt FROM pg_catalog.pg_stat_replication r",
            ],
            "forbidden view definition: spine.probe_stat_repl",
        )
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.probe_stat_port AS "
                "SELECT pg_catalog.pg_stat_get_backend_client_port(1) AS p",
            ],
            "forbidden view definition: spine.probe_stat_port",
        )
        # Round 3 final P2-1: UTF-16 surrogate pair split across E'...' newline continuation
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_e_surr_cont(j jsonb) RETURNS text LANGUAGE sql IMMUTABLE "
                "AS $fn$ SELECT j ->> E'\\uD835\\uDC25'\n'atitude' $fn$",
            ],
            "forbidden function",
        )

    def test_live_witness_rejects_v4_indexes_pg_depend_gucs_surrogates_sharps_and_toast(self) -> None:
        # v4 P0-1 & P0-2: physical spatial/network/jsonb expression indexes (including GIN jsonb_path_ops/jsonb_ops & HASH)
        self._assert_ddl_caught(
            ["CREATE INDEX probe_gist_pt ON spine.cards USING gist ((point(0, 0)))"],
            "forbidden index column type (i): spine.cards.probe_gist_pt[1]",
        )
        self._assert_ddl_caught(
            ["CREATE INDEX probe_inet_idx ON spine.cards ((NULL::inet))"],
            "forbidden index column type (i): spine.cards.probe_inet_idx[1]",
        )
        self._assert_ddl_caught(
            ["CREATE INDEX probe_jsonb_expr ON spine.cards ((('{}'::jsonb)))"],
            "unallowlisted json/jsonb index column (i): spine.cards.probe_jsonb_expr[1]",
        )
        self._assert_ddl_caught(
            ["CREATE INDEX probe_gin_jpath ON spine.cards USING gin ((('{}'::jsonb)) jsonb_path_ops)"],
            "unallowlisted json/jsonb index column (i): spine.cards.probe_gin_jpath[1]",
        )
        self._assert_ddl_caught(
            ["CREATE INDEX probe_gin_jops ON spine.cards USING gin ((('{}'::jsonb)))"],
            "unallowlisted json/jsonb index column (i): spine.cards.probe_gin_jops[1]",
        )
        self._assert_ddl_caught(
            ["CREATE INDEX probe_hash_jsonb ON spine.cards USING hash ((('{}'::jsonb)))"],
            "unallowlisted json/jsonb index column (i): spine.cards.probe_hash_jsonb[1]",
        )
        # v4 R2 P1-1: polymorphic hash/array_ops jsonb array expression index
        self._assert_ddl_caught(
            ["CREATE INDEX probe_hash_arr_jsonb ON spine.cards USING hash ((ARRAY['{}'::jsonb]))"],
            "unallowlisted json/jsonb index column (i): spine.cards.probe_hash_arr_jsonb[1]",
        )
        self._assert_ddl_caught(
            ["CREATE INDEX probe_hash_arr_base_jsonb ON spine.cards USING hash ((ARRAY[('\"' || base || '\"')::jsonb]))"],
            "unallowlisted json/jsonb index column (i): spine.cards.probe_hash_arr_base_jsonb[1]",
        )
        # v4 R3 P1-2: polymorphic hash/array_ops index calling an IMMUTABLE jsonb-returning user function
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_mk_blob(id uuid) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT '{}'::jsonb $$",
                "CREATE INDEX probe_hash_arr_fn ON spine.cards "
                "USING hash ((ARRAY[spine.probe_mk_blob(card_id)]))",
            ],
            "unallowlisted json/jsonb index column (i): spine.cards.probe_hash_arr_fn[1]",
        )
        # v4 P0-1: pinned pg_catalog spatial/network procs & expressions + unpinned pg_depend
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.probe_geofence_view AS "
                "SELECT (point(0, 0) <@ circle(point(0, 0), 1)) AS in_zone",
            ],
            "forbidden view definition: spine.probe_geofence_view",
        )
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.probe_box_contain AS "
                "SELECT pg_catalog.box_contain_pt(pg_catalog.box_in('(1,1),(0,0)'), pg_catalog.point_in('(0.5,0.5)')) AS ok",
            ],
            "forbidden view definition: spine.probe_box_contain",
        )
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.probe_net_sub AS "
                "SELECT pg_catalog.network_sub(pg_catalog.inet_in('10.0.0.1'), pg_catalog.inet_in('10.0.0.0/8')) AS ok",
            ],
            "forbidden view definition: spine.probe_net_sub",
        )
        self._assert_ddl_caught(
            [
                "CREATE DOMAIN spine.probe_dom_pt AS point",
                "CREATE VIEW spine.probe_dom_dep AS "
                "SELECT '(0,0)'::spine.probe_dom_pt IS NOT NULL AS ok",
            ],
            "forbidden type dependency (view/rule): spine.probe_dom_dep._RETURN",
        )
        self._assert_ddl_caught(
            [
                "ALTER TABLE spine.cards ADD COLUMN benign_in_cidr boolean "
                "GENERATED ALWAYS AS (inet '10.0.0.1' <<= cidr '10.0.0.0/8') STORED",
            ],
            "forbidden column generated expr: spine.cards.benign_in_cidr",
        )
        self._assert_ddl_caught(
            [
                "CREATE TABLE spine.probe_excl ("
                "id int, CONSTRAINT probe_excl_box EXCLUDE USING gist ((box(point(0, 0), point(1, 1))) WITH &&))",
            ],
            "forbidden table constraint (x): spine.probe_excl.probe_excl_box",
        )
        self._assert_ddl_caught(
            [
                "CREATE TABLE spine.probe_inet_part (tag text) "
                "PARTITION BY LIST ((CASE WHEN tag = '' THEN inet '127.0.0.1' ELSE inet '127.0.0.2' END))",
            ],
            "forbidden partition partkey: spine.probe_inet_part",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_prosrc_cidr(v text) RETURNS boolean "
                "LANGUAGE plpgsql IMMUTABLE AS $$ DECLARE n cidr; BEGIN RETURN true; END $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_prosrc_point(v text) RETURNS boolean "
                "LANGUAGE plpgsql IMMUTABLE AS $$ DECLARE p point; BEGIN RETURN true; END $$",
            ],
            "forbidden function",
        )
        # v4 P0-3: mixed-case SQL identifiers & mixed-case spaced compound strings
        self._assert_ddl_caught(
            [
                "CREATE VIEW spine.probe_mc_stat AS "
                "SELECT clIent_addr::text AS c FROM pg_catalog.pg_stAt_activity",
            ],
            "forbidden view definition: spine.probe_mc_stat",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_mc_fn() RETURNS text LANGUAGE sql STABLE "
                "AS $$ SELECT inEt_clIent_addr()::text $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_mc_guc() RETURNS text LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN SET LOCAL standArd_conforming_strings = off; RETURN 'ok'; END $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_mc_str(j jsonb) RETURNS text LANGUAGE sql IMMUTABLE "
                "AS $$ SELECT j ->> 'clIent ip' $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_mc_fw(j jsonb) RETURNS text LANGUAGE sql IMMUTABLE "
                "AS $$ SELECT j ->> 'l\uff21titude' $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_mc_cidr() RETURNS boolean LANGUAGE plpgsql IMMUTABLE "
                "AS $$ DECLARE x cIdr; BEGIN RETURN true; END $$",
            ],
            "forbidden function",
        )
        # v4 P0-4: U&"..." type cast, CAST(... AS point ARRAY), CREATE TEMP TABLE (x point), DECLARE p point ARRAY
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_u_ident_pt() RETURNS boolean LANGUAGE sql IMMUTABLE "
                r"""AS $$ SELECT '(0,0)'::U&"p\006fint" IS NOT NULL $$""",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_cast_pt_arr() RETURNS boolean LANGUAGE sql IMMUTABLE "
                """AS $$ SELECT CAST('{"(0,0)"}' AS point ARRAY) IS NOT NULL $$""",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_temp_tbl_pt() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN CREATE TEMP TABLE probe_t (x point, y text); END $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_decl_pt_arr() RETURNS boolean LANGUAGE plpgsql IMMUTABLE "
                "AS $$ DECLARE p point ARRAY; BEGIN RETURN true; END $$",
            ],
            "forbidden function",
        )
        # v4 R2 P0-1: dynamic SQL strings without quotes/$/\ (CREATE TEMP TABLE, ::point, box_in, host, DO)
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_dyn_noq_tbl() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN EXECUTE 'CREATE TEMP TABLE probe_dyn_t (x point, y text)'; END $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_dyn_noq_proc() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN EXECUTE 'SELECT pg_catalog.box_contain_pt(a, b) FROM t'; END $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_dyn_noq_pt() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $fn$ BEGIN EXECUTE $q$ SELECT point(0, 0) $q$; END $fn$",
            ],
            "forbidden function",
        )
        # v4 R3 P1-1: dynamic SQL with block comments & \f whitespace instead of spaces
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_dyn_cmt() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN EXECUTE 'ALTER/*c*/TABLE/*c*/spine.cards/*c*/ADD/*c*/COLUMN/*c*/x/*c*/point'; END $$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_dyn_ff() RETURNS void LANGUAGE plpgsql VOLATILE "
                r"AS $$ BEGIN EXECUTE E'ALTER\fTABLE\fspine.cards\fADD\fCOLUMN\fx\fpoint'; END $$",
            ],
            "forbidden function",
        )
        # v4 R2 P0-2: PG internal array type names _point & _box
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_under_pt() RETURNS boolean LANGUAGE sql IMMUTABLE "
                """AS $$ SELECT CAST('{"(0,0)"}' AS pg_catalog._point) IS NOT NULL $$""",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_under_box() RETURNS boolean LANGUAGE sql IMMUTABLE "
                """AS $$ SELECT (pg_catalog._box '{"((0,0),(1,1))"}') IS NOT NULL $$""",
            ],
            "forbidden function",
        )
        # v4 R2 P2-1: box2d / box3d column names
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN box2d text"],
            "forbidden column name (r): spine.cards.box2d",
        )
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN box3d text"],
            "forbidden column name (r): spine.cards.box3d",
        )
        # v4 P1-1: search_path pg_temp ordering & quoted inner spaces
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_sp_temp_first() RETURNS text LANGUAGE sql IMMUTABLE "
                "SET search_path = pg_temp, pg_catalog AS $$ SELECT 'ok' $$",
            ],
            "unsafe search_path pg_temp ordering",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_sp_temp_only() RETURNS text LANGUAGE sql IMMUTABLE "
                "SET search_path = pg_temp AS $$ SELECT 'ok' $$",
            ],
            "unsafe search_path pg_temp ordering",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_sp_temp_spine() RETURNS text LANGUAGE sql IMMUTABLE "
                "SET search_path = spine, pg_temp AS $$ SELECT 'ok' $$",
            ],
            "unsafe search_path pg_temp ordering",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_sp_quoted_ws() RETURNS text LANGUAGE sql IMMUTABLE "
                'SET search_path = pg_catalog, "  spine  " AS $$ SELECT \'ok\' $$',
            ],
            "unallowlisted search_path schema '  spine  '",
        )
        # v4 P2-1: live session GUC tampering inside rolled-back transaction
        self._assert_ddl_caught(
            ["SET LOCAL standard_conforming_strings = off"],
            "unsafe session setting: standard_conforming_strings",
        )
        self._assert_ddl_caught(
            ["SET LOCAL backslash_quote = on"],
            "unsafe session setting: backslash_quote",
        )
        self._assert_ddl_caught(
            ["SET LOCAL escape_string_warning = off"],
            "unsafe session setting: escape_string_warning",
        )
        # v4 P0-2: GUC JSONPath/JSON escape smuggling & closed-positive GUC allowlist
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_guc_jpath() RETURNS text LANGUAGE sql IMMUTABLE "
                r"""SET app.k = '$."\u006catitude"' AS $$ SELECT 'ok' $$""",
            ],
            "unallowlisted GUC setting (app.k=",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_guc_unlisted() RETURNS text LANGUAGE sql IMMUTABLE "
                "SET app.benign = '1' AS $$ SELECT 'ok' $$",
            ],
            "unallowlisted GUC setting (app.benign='1')",
        )
        self._assert_ddl_caught(
            [r"""ALTER ROLE postgres SET app.secret = '$."\u006catitude"'"""],
            "forbidden GUC term on db_role_setting",
        )
        # v4 P1: unified UTF-16 surrogates across E'\U', U&'\+', & JSONPath \u{D835}\u{DC25}
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_e_big_u(j jsonb) RETURNS text LANGUAGE sql IMMUTABLE "
                r"AS $fn$ SELECT j ->> E'\U0000D835\U0000DC25atitude' $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_u_plus_surr(j jsonb) RETURNS text LANGUAGE sql IMMUTABLE "
                r"AS $fn$ SELECT j ->> U&'\+00D835\+00DC25atitude' $fn$",
            ],
            "forbidden function",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_jp_brace_surr(j jsonb) RETURNS jsonb LANGUAGE sql IMMUTABLE "
                r"""AS $fn$ SELECT jsonb_path_query_first(j, '$."\u{D835}\u{DC25}atitude"') $fn$""",
            ],
            "forbidden function",
        )
        # v4 P1: sharp-s ß / ẞ before casefold
        self._assert_ddl_caught(
            ['ALTER TABLE spine.cards ADD COLUMN "b\u00dfid" text'],
            "forbidden column name (r): spine.cards.b\u00dfid",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_sharp_s(j jsonb) RETURNS text LANGUAGE sql IMMUTABLE "
                "AS $fn$ SELECT j ->> 'b\u00dfid' $fn$",
            ],
            "forbidden function",
        )
        # v4 P2: PG18 natively refuses `pg_*` schema creation without allow_system_table_mods,
        # and allow_system_table_mods references in SQL bodies fail closed
        for reserved_schema in ("pg_temp_stealth", "pg_toast_stealth"):
            self.conn.rollback()
            try:
                with self.assertRaises(psycopg.errors.ReservedName):
                    with self.conn.cursor() as cur:
                        cur.execute(f"CREATE SCHEMA {reserved_schema}")
            finally:
                self.conn.rollback()
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_astm() RETURNS text LANGUAGE sql STABLE "
                "AS $$ SELECT pg_catalog.current_setting('allow_system_table_mods') $$",
            ],
            "forbidden function",
        )

    def test_live_witness_rejects_v4_r1_sqljson_returning_kw_records_json_domains_and_wal_receiver(self) -> None:
        # Side-Kick R1 [P0-1]: PG18 SQL/JSON JSON_VALUE / JSON_QUERY (... RETURNING point|box|line|path)
        # across all 8 live DDL expression surfaces (batched in one rolled-back tx for fast runtime).
        self._assert_all_ddl_caught(
            [
                "CREATE VIEW spine.probe_jval_ret AS "
                "SELECT (JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box)) AS inside "
                "FROM spine.intake_overflow",
                "CREATE VIEW spine.probe_jval_path AS "
                "SELECT length(JSON_VALUE(payload, '$.p' RETURNING path)) AS d "
                "FROM spine.intake_overflow",
                "CREATE VIEW spine.probe_jquery_ret AS "
                "SELECT JSON_QUERY(payload, '$.a' RETURNING point) IS NOT NULL AS ok "
                "FROM spine.intake_overflow",
                "ALTER TABLE spine.intake_overflow ADD COLUMN probe_jval_gen boolean GENERATED ALWAYS AS "
                "(JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box)) STORED",
                "ALTER TABLE spine.intake_overflow ADD CONSTRAINT probe_jval_chk CHECK "
                "((JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box)) IS NOT NULL)",
                "CREATE INDEX probe_jval_idx ON spine.intake_overflow "
                "((JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box)))",
                "CREATE POLICY probe_jval_pol ON spine.intake_overflow USING "
                "(JSON_VALUE(payload, '$.a' RETURNING point) <@ JSON_VALUE(payload, '$.b' RETURNING box))",
                "CREATE FUNCTION spine.probe_trg_noop() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$",
                "CREATE TRIGGER probe_jval_trg BEFORE INSERT ON spine.intake_overflow FOR EACH ROW "
                "WHEN (JSON_VALUE(NEW.payload, '$.a' RETURNING point) <@ JSON_VALUE(NEW.payload, '$.b' RETURNING box)) "
                "EXECUTE FUNCTION spine.probe_trg_noop()",
                "CREATE FUNCTION spine.probe_jval_fn(j jsonb) RETURNS boolean LANGUAGE sql IMMUTABLE "
                "AS $$ SELECT JSON_VALUE(j, '$.a' RETURNING point) <@ JSON_VALUE(j, '$.b' RETURNING box) $$",
            ],
            [
                "forbidden view definition: spine.probe_jval_ret",
                "forbidden view definition: spine.probe_jval_path",
                "forbidden view definition: spine.probe_jquery_ret",
                "forbidden column generated expr: spine.intake_overflow.probe_jval_gen",
                "forbidden table constraint (c): spine.intake_overflow.probe_jval_chk",
                "forbidden index: spine.intake_overflow.probe_jval_idx",
                "forbidden RLS policy: spine.intake_overflow.probe_jval_pol",
                "forbidden trigger: spine.intake_overflow.probe_jval_trg",
                "forbidden function (f/sql): spine.probe_jval_fn",
            ],
            forbidden_substrings=["probe_trg_noop"],
        )

        # Side-Kick R1 [P0-2]: keyword-named record cols/vars (quoted & unquoted),
        # jsonb_to_recordset, ROWS FROM, XMLTABLE, JSON_TABLE, RLS, PL/pgSQL DECLARE,
        # SQL AS $$ & BEGIN ATOMIC, and dynamic EXECUTE.
        self._assert_all_ddl_caught(
            [
                'CREATE VIEW spine.probe_fence_kw AS SELECT o.overflow_id, (r."in" <@ r."on") AS inside '
                'FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r("in" point, "on" box)',
                "CREATE VIEW spine.probe_fence_unq AS SELECT o.overflow_id, (r.range <@ r.groups) AS inside "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r(range point, groups box)",
                "CREATE VIEW spine.probe_jrecset_kw AS SELECT o.overflow_id, (r.set <@ r.range) AS inside "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_recordset(o.payload) AS r(set point, range box)",
                "CREATE VIEW spine.probe_path_len_kw AS SELECT o.overflow_id, length(r.range) AS d "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r(range path)",
                "CREATE VIEW spine.probe_rows_from_kw AS SELECT o.overflow_id, (r.range <@ r.groups) AS inside "
                "FROM spine.intake_overflow o, LATERAL ROWS FROM (jsonb_to_record(o.payload) AS (range point, groups box)) AS r",
                'CREATE MATERIALIZED VIEW spine.probe_mv_dist_kw AS SELECT o.overflow_id, (r."in" <-> r."on") AS dist '
                'FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS r("in" point, "on" box) WITH NO DATA',
                "CREATE VIEW spine.probe_xml_kw AS SELECT (\"in\" <@ \"on\") AS inside "
                "FROM XMLTABLE('/r' PASSING ('<r><in>(5,5)</in><on>(0,0),(10,10)</on></r>'::xml) COLUMNS \"in\" point, \"on\" box)",
                "CREATE VIEW spine.probe_xml_unq AS SELECT (range <@ groups) AS inside "
                "FROM XMLTABLE('/r' PASSING ('<r><range>(5,5)</range><groups>(0,0),(10,10)</groups></r>'::xml) COLUMNS range point, groups box)",
                "CREATE VIEW spine.probe_jtbl_kw AS SELECT (jt.range <@ jt.groups) AS inside "
                "FROM spine.intake_overflow o, JSON_TABLE(o.payload, '$' COLUMNS (range point PATH '$.a', groups box PATH '$.b')) AS jt",
                "CREATE POLICY probe_pol_kw ON spine.intake_overflow USING "
                "(EXISTS (SELECT 1 FROM jsonb_to_record(payload) AS r(range point, groups box) WHERE r.range <@ r.groups))",
                "CREATE FUNCTION spine.probe_decl_kw(ax double precision, ay double precision) RETURNS boolean "
                "LANGUAGE plpgsql IMMUTABLE AS $$ DECLARE range point; groups box; "
                "BEGIN range := '(' || ax || ',' || ay || ')'; groups := '(0,0),(10,10)'; RETURN range <@ groups; END $$",
                "CREATE FUNCTION spine.probe_decl_pgcat() RETURNS double precision "
                "LANGUAGE plpgsql IMMUTABLE AS $$ DECLARE range pg_catalog.point; groups pg_catalog.point; "
                "BEGIN range := '(0,0)'; groups := '(3,4)'; RETURN range <-> groups; END $$",
                "CREATE FUNCTION spine.probe_sql_kw(j jsonb) RETURNS boolean LANGUAGE sql IMMUTABLE "
                "AS $$ SELECT (r.range <@ r.groups) FROM jsonb_to_record(j) AS r(range point, groups box) $$",
                "CREATE FUNCTION spine.probe_sql_atomic_kw(j jsonb) RETURNS boolean LANGUAGE sql IMMUTABLE "
                "BEGIN ATOMIC SELECT (r.range <@ r.groups) FROM jsonb_to_record(j) AS r(range point, groups box); END",
                "CREATE FUNCTION spine.probe_exec_jrec(j jsonb) RETURNS boolean LANGUAGE plpgsql VOLATILE "
                "AS $$ DECLARE ok boolean; BEGIN EXECUTE 'SELECT (r.a <@ r.b) FROM jsonb_to_record($1) AS r(a point, b box)' INTO ok USING j; RETURN ok; END $$",
                "CREATE FUNCTION spine.probe_exec_tmp_kw() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN EXECUTE 'CREATE TEMP TABLE tmp_k (set point, range box)'; END $$",
                "CREATE VIEW spine.probe_with_ord_rows AS SELECT o.overflow_id, (r.range <@ r.groups) AS inside "
                "FROM spine.intake_overflow o, LATERAL ROWS FROM(jsonb_to_record(o.payload) AS (range point, groups box)) WITH ORDINALITY AS r(range, groups, ord)",
                "CREATE VIEW spine.probe_no_as_alias AS SELECT o.overflow_id, (r.range <@ r.groups) AS inside "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) r(range point, groups box)",
                "CREATE VIEW spine.probe_bare_as_list AS SELECT o.overflow_id, (range <@ groups) AS inside "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (range point, groups box)",
                "CREATE FUNCTION spine.probe_exec_with_ord(j jsonb) RETURNS boolean LANGUAGE plpgsql VOLATILE "
                "AS $$ DECLARE ok boolean; BEGIN EXECUTE 'SELECT (r.range <@ r.groups) FROM ROWS FROM(jsonb_to_record($1) AS (range point, groups box)) WITH ORDINALITY AS r(range, groups, ord)' INTO ok USING j; RETURN ok; END $$",
                "CREATE FUNCTION spine.probe_exec_local_tmp() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN EXECUTE 'CREATE LOCAL TEMPORARY TABLE IF NOT EXISTS pg_temp.t (range point, groups box)'; END $$",
                "CREATE FUNCTION spine.probe_exec_global_tmp() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN EXECUTE 'CREATE GLOBAL TEMPORARY TABLE IF NOT EXISTS pg_temp.t (range point, groups box)'; END $$",
                "CREATE FUNCTION spine.probe_exec_alt_attr() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN EXECUTE 'ALTER TYPE pg_temp.t ADD ATTRIBUTE range point'; END $$",
                # Side-Kick R2 [P0-1]: unreserved aliases (`filter`, `within`) & bare `AS (update|insert|delete ...)`
                "CREATE VIEW spine.probe_filter_alias AS SELECT o.overflow_id, (filter.range <@ filter.groups) AS inside "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) filter(range point, groups box)",
                "CREATE VIEW spine.probe_within_alias AS SELECT o.overflow_id, length(within.range) AS d "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) within(range path)",
                "CREATE VIEW spine.probe_as_upd_del AS SELECT o.overflow_id, (update <@ delete) AS inside "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (update point, delete box)",
                "CREATE VIEW spine.probe_as_ins_upd AS SELECT o.overflow_id, (insert <@ update) AS inside "
                "FROM spine.intake_overflow o, LATERAL jsonb_to_record(o.payload) AS (insert point, update box)",
                # Side-Kick R2 [P0-2]: 3-part `<db>.pg_catalog.<spatial>` & `format('%I.pg_catalog.point', ...)`
                "CREATE VIEW spine.probe_3part_cast AS SELECT '(0,0)'::postgres.pg_catalog.point IS NOT NULL AS ok",
                "CREATE VIEW spine.probe_3part_jval AS "
                "SELECT JSON_VALUE(payload, '$.a' RETURNING postgres.pg_catalog.point) IS NOT NULL AS ok "
                "FROM spine.intake_overflow",
                "CREATE FUNCTION spine.probe_3part_decl() RETURNS boolean LANGUAGE plpgsql IMMUTABLE "
                "AS $$ DECLARE p postgres.pg_catalog.point; BEGIN RETURN true; END $$",
                "CREATE FUNCTION spine.probe_3part_fmt() RETURNS boolean LANGUAGE plpgsql STABLE "
                "AS $$ DECLARE ok boolean; BEGIN "
                "EXECUTE format('SELECT ''(0,0)''::%I.pg_catalog.point IS NOT NULL', current_database()) INTO ok; "
                "RETURN ok; END $$",
                # Side-Kick R2 [P0-3]: bound CURSOR, STORAGE/COMPRESSION, anonymous DDL slots, CREATE DOMAIN without AS
                "CREATE FUNCTION spine.probe_cursor_kw() RETURNS boolean LANGUAGE plpgsql IMMUTABLE "
                "AS $$ DECLARE c CURSOR (range point, groups box) FOR SELECT 1; BEGIN RETURN true; END $$",
                "CREATE FUNCTION spine.probe_tmp_storage() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN CREATE TEMP TABLE t_st (x point STORAGE PLAIN, y box STORAGE PLAIN, p path COMPRESSION pglz); END $$",
                "CREATE FUNCTION spine.probe_anon_fn_ddl() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN CREATE FUNCTION pg_temp.f_a(point, box) RETURNS boolean LANGUAGE sql AS $g$ SELECT $1 <@ $2 $g$; END $$",
                "CREATE FUNCTION spine.probe_anon_prep() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN PREPARE p_a (point, box) AS SELECT $1 <@ $2; END $$",
                "CREATE FUNCTION spine.probe_op_ddl() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN CREATE OPERATOR pg_temp.~~> (LEFTARG = point, RIGHTARG = box, FUNCTION = pg_catalog.box_contain_pt); END $$",
                "CREATE FUNCTION spine.probe_dom_no_as() RETURNS void LANGUAGE plpgsql VOLATILE "
                "AS $$ BEGIN CREATE DOMAIN pg_temp.range point; END $$",
            ],
            [
                "forbidden view definition: spine.probe_fence_kw",
                "forbidden view definition: spine.probe_fence_unq",
                "forbidden view definition: spine.probe_jrecset_kw",
                "forbidden view definition: spine.probe_path_len_kw",
                "forbidden view definition: spine.probe_rows_from_kw",
                "forbidden matview definition: spine.probe_mv_dist_kw",
                "forbidden view definition: spine.probe_xml_kw",
                "forbidden view definition: spine.probe_xml_unq",
                "forbidden view definition: spine.probe_jtbl_kw",
                "forbidden RLS policy: spine.intake_overflow.probe_pol_kw",
                "forbidden function (f/plpgsql): spine.probe_decl_kw",
                "forbidden function (f/plpgsql): spine.probe_decl_pgcat",
                "forbidden function (f/sql): spine.probe_sql_kw",
                "forbidden function (f/sql): spine.probe_sql_atomic_kw",
                "forbidden function (f/plpgsql): spine.probe_exec_jrec",
                "forbidden function (f/plpgsql): spine.probe_exec_tmp_kw",
                "forbidden view definition: spine.probe_with_ord_rows",
                "forbidden view definition: spine.probe_no_as_alias",
                "forbidden view definition: spine.probe_bare_as_list",
                "forbidden function (f/plpgsql): spine.probe_exec_with_ord",
                "forbidden function (f/plpgsql): spine.probe_exec_local_tmp",
                "forbidden function (f/plpgsql): spine.probe_exec_global_tmp",
                "forbidden function (f/plpgsql): spine.probe_exec_alt_attr",
                "forbidden view definition: spine.probe_filter_alias",
                "forbidden view definition: spine.probe_within_alias",
                "forbidden view definition: spine.probe_as_upd_del",
                "forbidden view definition: spine.probe_as_ins_upd",
                "forbidden view definition: spine.probe_3part_cast",
                "forbidden view definition: spine.probe_3part_jval",
                "forbidden function (f/plpgsql): spine.probe_3part_decl",
                "forbidden function (f/plpgsql): spine.probe_3part_fmt",
                "forbidden function (f/plpgsql): spine.probe_cursor_kw",
                "forbidden function (f/plpgsql): spine.probe_tmp_storage",
                "forbidden function (f/plpgsql): spine.probe_anon_fn_ddl",
                "forbidden function (f/plpgsql): spine.probe_anon_prep",
                "forbidden function (f/plpgsql): spine.probe_op_ddl",
                "forbidden function (f/plpgsql): spine.probe_dom_no_as",
            ],
        )

        # Side-Kick R1 [P0-3]: unallowlisted standalone json/jsonb domains & composites,
        # plus polymorphic USING hash ((ARRAY[...])) expression indexes over domains,
        # allowlisted table row-types, and polymorphic wrapper functions.
        self._assert_all_ddl_caught(
            [
                "CREATE DOMAIN spine.opaque_doc AS jsonb",
                "CREATE INDEX idx_sneaky_dom ON spine.cards USING hash ((ARRAY[('\"' || base || '\"')::spine.opaque_doc]))",
                "CREATE INDEX idx_sneaky_row ON spine.cards USING hash ((ARRAY[NULL::spine.intake_overflow]))",
                "CREATE FUNCTION spine.id_any(x anyelement) RETURNS anyelement LANGUAGE sql IMMUTABLE AS $$ SELECT x $$",
                "CREATE DOMAIN spine.opaque_doc2 AS jsonb",
                "CREATE INDEX idx_sneaky_any ON spine.cards USING hash ((ARRAY[spine.id_any(('\"' || base || '\"')::spine.opaque_doc2)]))",
                "CREATE DOMAIN spine.opaque_json AS json",
                "CREATE TYPE spine.opaque_comp AS (d jsonb)",
            ],
            [
                "unallowlisted json/jsonb standalone type (d): spine.opaque_doc",
                "unallowlisted json/jsonb standalone type (d): spine.opaque_doc2",
                "unallowlisted json/jsonb standalone type (d): spine.opaque_json",
                "unallowlisted json/jsonb standalone type (c): spine.opaque_comp",
                "unallowlisted json/jsonb index column (i): spine.cards.idx_sneaky_dom[1]",
                "unallowlisted json/jsonb index column (i): spine.cards.idx_sneaky_row[1]",
                "unallowlisted json/jsonb index column (i): spine.cards.idx_sneaky_any[1]",
                "unallowlisted json/jsonb index dependency (class): spine.idx_sneaky_dom",
                "unallowlisted json/jsonb index dependency (class): spine.idx_sneaky_row",
                "unallowlisted json/jsonb index dependency (class): spine.idx_sneaky_any",
            ],
        )

        # Side-Kick R1 [P1-1]: pg_stat_wal_receiver / pg_stat_get_wal_receiver() network endpoint exposure.
        self._assert_all_ddl_caught(
            [
                "CREATE VIEW spine.probe_wal_rcv AS SELECT sender_host, sender_port, conninfo FROM pg_catalog.pg_stat_wal_receiver",
                "CREATE VIEW spine.probe_wal_rcv_fn AS SELECT sender_host, sender_port, conninfo FROM pg_catalog.pg_stat_get_wal_receiver()",
            ],
            [
                "forbidden view definition: spine.probe_wal_rcv",
                "forbidden view definition: spine.probe_wal_rcv_fn",
            ],
        )


if __name__ == "__main__":
    unittest.main()
