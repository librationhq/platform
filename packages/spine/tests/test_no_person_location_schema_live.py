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

#: Allowed schema tokens inside `SET search_path` GUC values.
ALLOWED_SEARCH_PATH_SCHEMAS: frozenset[str] = ALLOWED_SCHEMAS | frozenset({
    "pg_catalog", "pg_temp", "$user",
})

#: GUC keys that alter SQL string/escaping or library-loading semantics and must
#: never appear in `pg_proc.proconfig`, `pg_db_role_setting.setconfig`, or SQL bodies.
FORBIDDEN_LEXER_GUCS: frozenset[str] = frozenset({
    "standard_conforming_strings",
    "backslash_quote",
    "escape_string_warning",
    "local_preload_libraries",
    "session_preload_libraries",
    "dynamic_library_path",
})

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
    r"ipv_?[46]|what_?3_?words|"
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
    r"standard_conforming_strings|backslash_quote|escape_string_warning|"
    r"local_preload_libraries|session_preload_libraries|dynamic_library_path)(?:_|$)"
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
_EDGE_WS_QUOTE_RE = re.compile(r'^[\s"]+|[\s"]+$')
_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")


# ── Unified single-pass PostgreSQL SQL tokenizer & term/type helpers ─────────

def _safe_chr(codepoint: int) -> str:
    if 0 <= codepoint <= 0x10FFFF and not (0xD800 <= codepoint <= 0xDFFF):
        return chr(codepoint)
    return ""


def _decode_e_string_parts(parts: list[str]) -> str:
    """Decode PostgreSQL C-style `E'...'` escape sequences across newline-
    continued fragments, accumulating contiguous `\\xXX` and octal `\\OOO` byte
    runs into UTF-8 and combining UTF-16 `\\uD800..\\uDBFF` + `\\uDC00..\\uDFFF`
    surrogate pairs even when split across newline continuations."""
    out: list[str] = []
    pending_bytes = bytearray()
    pending_hi: int | None = None
    simple = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}

    def _flush_bytes() -> None:
        if pending_bytes:
            out.append(pending_bytes.decode("utf-8", errors="replace"))
            pending_bytes.clear()

    def _clear_hi() -> None:
        nonlocal pending_hi
        pending_hi = None

    for raw in parts:
        i, n = 0, len(raw)
        while i < n:
            ch = raw[i]
            if ch == "'" and i + 1 < n and raw[i + 1] == "'":
                _clear_hi()
                _flush_bytes()
                out.append("'")
                i += 2
            elif ch == "\\" and i + 1 < n:
                nxt = raw[i + 1]
                if nxt in simple:
                    _clear_hi()
                    _flush_bytes()
                    out.append(simple[nxt])
                    i += 2
                elif nxt == "x":
                    _clear_hi()
                    m = _HEX12_RE.match(raw, i + 2)
                    if m:
                        pending_bytes.append(int(m.group(0), 16) & 0xFF)
                        i = m.end()
                    else:
                        _flush_bytes()
                        out.append("x")
                        i += 2
                elif nxt == "u" and _HEX4_RE.fullmatch(raw[i + 2:i + 6]):
                    _flush_bytes()
                    cp = int(raw[i + 2:i + 6], 16)
                    if pending_hi is not None:
                        if 0xDC00 <= cp <= 0xDFFF:
                            out.append(chr(0x10000 + ((pending_hi - 0xD800) << 10) + (cp - 0xDC00)))
                            pending_hi = None
                            i += 6
                            continue
                        pending_hi = None
                    if 0xD800 <= cp <= 0xDBFF:
                        pending_hi = cp
                    else:
                        out.append(_safe_chr(cp))
                    i += 6
                elif nxt == "U" and _HEX8_RE.fullmatch(raw[i + 2:i + 10]):
                    _clear_hi()
                    _flush_bytes()
                    out.append(_safe_chr(int(raw[i + 2:i + 10], 16)))
                    i += 10
                elif nxt in "01234567":
                    _clear_hi()
                    m = _OCT13_RE.match(raw, i + 1)
                    assert m is not None
                    pending_bytes.append(int(m.group(0), 8) & 0xFF)
                    i = m.end()
                else:
                    _clear_hi()
                    _flush_bytes()
                    out.append(nxt)
                    i += 2
            else:
                _clear_hi()
                _flush_bytes()
                out.append(ch)
                i += 1
    _clear_hi()
    _flush_bytes()
    return "".join(out)


def _decode_e_string(raw: str) -> str:
    """Decode PostgreSQL C-style `E'...'` escape sequences."""
    return _decode_e_string_parts([raw])


def _decode_json_unicode_escapes(raw: str) -> str:
    """Decode JSON and PG18 JSONPath escapes inside a SQL string literal:
    `\\uXXXX` (including UTF-16 surrogate pairs), `\\u{X...}` (with arbitrary
    leading zeros), `\\xHH`, `\\b/\\f/\\n/\\r/\\t/\\v`, and PG18 `jsonpath_scan.l`
    fallback `\\<c>` -> `<c>`."""
    if "\\" not in raw:
        return raw
    out: list[str] = []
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
                                out.append(_safe_chr(cp))
                        i = m.end() + 1
                        continue
                if i + 6 <= n and _HEX4_RE.fullmatch(raw[i + 2:i + 6]):
                    cp = int(raw[i + 2:i + 6], 16)
                    if (
                        0xD800 <= cp <= 0xDBFF
                        and i + 12 <= n
                        and raw[i + 6:i + 8] == "\\u"
                        and _HEX4_RE.fullmatch(raw[i + 8:i + 12])
                    ):
                        lo = int(raw[i + 8:i + 12], 16)
                        if 0xDC00 <= lo <= 0xDFFF:
                            out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)))
                            i += 12
                            continue
                    out.append(_safe_chr(cp))
                    i += 6
                    continue
            if nxt == "x" and i + 4 <= n and _HEX2_RE.fullmatch(raw[i + 2:i + 4]):
                out.append(_safe_chr(int(raw[i + 2:i + 4], 16)))
                i += 4
                continue
            if nxt in simple:
                out.append(simple[nxt])
                i += 2
                continue
            out.append(nxt)
            i += 2
            continue
        out.append(raw[i])
        i += 1
    return "".join(out)


def _decode_u_escape(raw: str, esc: str = "\\") -> str:
    """Decode PostgreSQL `U&'...'` / `U&"..."` Unicode escapes (with optional UESCAPE)."""
    out: list[str] = []
    i, n = 0, len(raw)
    while i < n:
        if raw[i] == esc and i + 1 < n:
            if raw[i + 1] == esc:
                out.append(esc)
                i += 2
            elif raw[i + 1] == "+" and _HEX6_RE.fullmatch(raw[i + 2:i + 8]):
                out.append(_safe_chr(int(raw[i + 2:i + 8], 16)))
                i += 8
            elif _HEX4_RE.fullmatch(raw[i + 1:i + 5]):
                cp = int(raw[i + 1:i + 5], 16)
                if (
                    0xD800 <= cp <= 0xDBFF
                    and i + 10 <= n
                    and raw[i + 5] == esc
                    and _HEX4_RE.fullmatch(raw[i + 6:i + 10])
                ):
                    lo = int(raw[i + 6:i + 10], 16)
                    if 0xDC00 <= lo <= 0xDFFF:
                        out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)))
                        i += 10
                        continue
                out.append(_safe_chr(cp))
                i += 5
            else:
                out.append(raw[i])
                i += 1
        else:
            out.append(raw[i])
            i += 1
    return "".join(out)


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


def _normalize_identifier_text(text: str) -> str:
    """Decompose accents/fullwidth/math forms via NFKD, drop Unicode format,
    combining, control, separator, and default-ignorable characters both before
    and after normalization, and map Cyrillic/Greek confusables to ASCII."""
    cleaned = _drop_ignorable_and_controls(text)
    decomposed = unicodedata.normalize("NFKD", cleaned)
    return _drop_ignorable_and_controls(decomposed)


def split_identifier_segments(name: str) -> list[str]:
    """Normalize Unicode format/fullwidth/combining/control/homoglyph forms and
    split snake_case, kebab-case, spaced, dotted, camelCase, and letter<->digit
    boundaries into casefolded alphanumeric segments."""
    norm = _normalize_identifier_text(name)
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", norm)
    spaced = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", spaced)
    spaced = re.sub(r"([A-Za-z])([0-9])", r"\1_\2", spaced)
    spaced = re.sub(r"([0-9])([A-Za-z])", r"\1_\2", spaced)
    return [tok.casefold() for tok in re.split(r"[^A-Za-z0-9]+", spaced) if tok]


def _check_phrase(phrase: str, label: str, hits: set[str]) -> None:
    segs = split_identifier_segments(phrase)
    if not segs:
        return
    base_segs = [_TRAILING_DIGITS_RE.sub("", seg) for seg in segs]
    if any(s in FORBIDDEN_SINGLE_SEGMENTS for s in segs) or any(
        b in FORBIDDEN_SINGLE_SEGMENTS for b in base_segs
    ):
        hits.add(label)
        return
    joined = "_".join(segs)
    base_joined = "_".join(b for b in base_segs if b)
    if (joined and FORBIDDEN_COMPOUND_RE.search(joined)) or (
        base_joined and FORBIDDEN_COMPOUND_RE.search(base_joined)
    ):
        hits.add(label)


def find_forbidden_location_terms(text: str, *, is_sql: bool = False) -> list[str]:
    """Return sorted forbidden location/tracking terms found in an identifier
    or SQL expression/body. Decodes JSON/JSONPath `\\uXXXX` and `\\u{X}` escapes
    and fails CLOSED (`<dynamic-sql-depth-exceeded>` / `<invalid-uescape>`) if
    nested SQL quote/escape layers persist past `_MAX_DYNAMIC_SQL_DEPTH`."""
    if not text:
        return []
    hits: set[str] = set()
    if not is_sql:
        _check_phrase(text, text, hits)
        norm_text = _normalize_identifier_text(text)
        for match in _TOKEN_RE.finditer(norm_text):
            _check_phrase(match.group(0), match.group(0), hits)
        return sorted(hits)
    worklist: list[tuple[str, int]] = [(text, 0)]
    seen: set[str] = {text}
    while worklist:
        current, depth = worklist.pop()
        for kind, val in tokenize_pg_sql(current):
            if kind == "invalid_uescape":
                hits.add(val)
                continue
            label = val if kind == "ident" else repr(val)
            _check_phrase(val, label, hits)
            if kind != "ident":
                norm_val = _normalize_identifier_text(val)
                for match in _TOKEN_RE.finditer(norm_val):
                    _check_phrase(match.group(0), match.group(0), hits)
                if kind == "string":
                    candidates = [val]
                    json_decoded = _decode_json_unicode_escapes(val)
                    if json_decoded != val:
                        _check_phrase(json_decoded, label, hits)
                        norm_jd = _normalize_identifier_text(json_decoded)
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

_NON_TOAST_TEMP_NS = (
    "pg_catalog.left({ns}, 8) <> 'pg_toast' "
    "AND pg_catalog.left({ns}, 7) <> 'pg_temp'"
)

_NON_SYSTEM_NS_PRED = (
    "n.nspname NOT IN ('pg_catalog', 'information_schema') "
    f"AND {_NON_TOAST_TEMP_NS.format(ns='n.nspname')}"
)

#: Unconditional DDL/expression audit scope: covers all user schemas PLUS
#: `information_schema` so in-place `ALTER TABLE` / `CREATE OR REPLACE VIEW` /
#: `CREATE OR REPLACE FUNCTION` on `information_schema` (`oid < 16384`) can
#: never evade inspection.
_AUDITED_DDL_NS_PRED = (
    "n.nspname <> 'pg_catalog' "
    f"AND {_NON_TOAST_TEMP_NS.format(ns='n.nspname')}"
)

_PGCRYPTO_C_PROCS_SQL = ", ".join(
    f"('{name}', '{args}')" for name, args in sorted(ALLOWED_PGCRYPTO_C_PROCS)
)


SQL_NON_SYSTEM_SCHEMAS = (
    f"SELECT n.nspname FROM pg_catalog.pg_namespace n "
    f"WHERE {_NON_SYSTEM_NS_PRED} ORDER BY n.nspname"
)

SQL_STANDARD_CONFORMING_STRINGS = (
    "SELECT pg_catalog.current_setting('standard_conforming_strings')"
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
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND c.oid >= 16384 "
    "UNION ALL "
    "SELECT 'type', n.nspname, t.typname FROM pg_catalog.pg_type t "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND t.oid >= 16384 "
    "UNION ALL "
    "SELECT 'proc', n.nspname, p.proname FROM pg_catalog.pg_proc p "
    "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND p.oid >= 16384 "
    "UNION ALL "
    "SELECT 'operator', n.nspname, o.oprname FROM pg_catalog.pg_operator o "
    "JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND o.oid >= 16384 "
    "UNION ALL "
    "SELECT 'rule', n.nspname, c.relname || '.' || r.rulename FROM pg_catalog.pg_rewrite r "
    "JOIN pg_catalog.pg_class c ON c.oid = r.ev_class "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND r.oid >= 16384 "
    "UNION ALL "
    "SELECT 'opclass', n.nspname, oc.opcname FROM pg_catalog.pg_opclass oc "
    "JOIN pg_catalog.pg_namespace n ON n.oid = oc.opcnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND oc.oid >= 16384 "
    "UNION ALL "
    "SELECT 'opfamily', n.nspname, ofm.opfname FROM pg_catalog.pg_opfamily ofm "
    "JOIN pg_catalog.pg_namespace n ON n.oid = ofm.opfnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND ofm.oid >= 16384 "
    "UNION ALL "
    "SELECT 'conversion', n.nspname, cv.conname FROM pg_catalog.pg_conversion cv "
    "JOIN pg_catalog.pg_namespace n ON n.oid = cv.connamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND cv.oid >= 16384 "
    "UNION ALL "
    "SELECT 'collation', n.nspname, co.collname FROM pg_catalog.pg_collation co "
    "JOIN pg_catalog.pg_namespace n ON n.oid = co.collnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND co.oid >= 16384 "
    "UNION ALL "
    "SELECT 'ts_parser', n.nspname, tp.prsname FROM pg_catalog.pg_ts_parser tp "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tp.prsnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND tp.oid >= 16384 "
    "UNION ALL "
    "SELECT 'ts_dict', n.nspname, td.dictname FROM pg_catalog.pg_ts_dict td "
    "JOIN pg_catalog.pg_namespace n ON n.oid = td.dictnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND td.oid >= 16384 "
    "UNION ALL "
    "SELECT 'ts_template', n.nspname, tt.tmplname FROM pg_catalog.pg_ts_template tt "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tt.tmplnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND tt.oid >= 16384 "
    "UNION ALL "
    "SELECT 'ts_config', n.nspname, tc.cfgname FROM pg_catalog.pg_ts_config tc "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tc.cfgnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND tc.oid >= 16384 "
    "UNION ALL "
    "SELECT 'trigger', n.nspname, c.relname || '.' || tr.tgname FROM pg_catalog.pg_trigger tr "
    "JOIN pg_catalog.pg_class c ON c.oid = tr.tgrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE NOT tr.tgisinternal AND n.nspname IN ('pg_catalog', 'information_schema') AND tr.oid >= 16384 "
    "UNION ALL "
    "SELECT 'policy', n.nspname, c.relname || '.' || pol.polname FROM pg_catalog.pg_policy pol "
    "JOIN pg_catalog.pg_class c ON c.oid = pol.polrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND pol.oid >= 16384 "
    "UNION ALL "
    "SELECT 'statistics', n.nspname, st.stxname FROM pg_catalog.pg_statistic_ext st "
    "JOIN pg_catalog.pg_namespace n ON n.oid = st.stxnamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND st.oid >= 16384 "
    "UNION ALL "
    "SELECT 'constraint', n.nspname, con.conname FROM pg_catalog.pg_constraint con "
    "JOIN pg_catalog.pg_namespace n ON n.oid = con.connamespace "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND con.oid >= 16384 "
    "UNION ALL "
    "SELECT 'attrdef', n.nspname, c.relname || '.' || a.attname FROM pg_catalog.pg_attrdef d "
    "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "JOIN pg_catalog.pg_attribute a ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
    "WHERE n.nspname IN ('pg_catalog', 'information_schema') AND d.oid >= 16384 "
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
    f"WHERE {_NON_TOAST_TEMP_NS.format(ns='n.nspname')} "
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
    f"WHERE {_NON_TOAST_TEMP_NS.format(ns='tn.nspname')}"
)

SQL_COMPOSITE_ATTRS = (
    "SELECT a.attrelid, a.atttypid "
    "FROM pg_catalog.pg_attribute a "
    "JOIN pg_catalog.pg_class c ON c.oid = a.attrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE a.attnum > 0 AND NOT a.attisdropped "
    "AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'c') "
    f"AND {_NON_TOAST_TEMP_NS.format(ns='n.nspname')} "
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
    f"WHERE {_AUDITED_DDL_NS_PRED} ORDER BY n.nspname, tbl.relname, idx.relname"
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


def _audit_guc_config(raw_cfg: object, context: str) -> list[str]:
    """Audit `pg_proc.proconfig` or `pg_db_role_setting.setconfig` entries for
    unsafe lexer GUCs (`standard_conforming_strings`, `backslash_quote`,
    `escape_string_warning`), unallowlisted `search_path` schemas, and
    forbidden location terms."""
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
        if key_norm in FORBIDDEN_LEXER_GUCS:
            issues.append(f"unsafe GUC setting ({key_norm}={val!r}) on {context}")
        elif key_norm == "search_path":
            for raw_part in val.split(","):
                part = _EDGE_WS_QUOTE_RE.sub("", raw_part)
                if not part:
                    continue
                if part not in ALLOWED_SEARCH_PATH_SCHEMAS:
                    issues.append(f"unallowlisted search_path schema {part!r} on {context}")
        bad_guc = sorted(set(
            find_forbidden_location_terms(entry, is_sql=False)
            + find_forbidden_location_terms(entry, is_sql=True)
        ))
        if bad_guc:
            issues.append(f"forbidden GUC term on {context}: {entry!r} matched {bad_guc}")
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
    scs_rows = _fetch(conn, SQL_STANDARD_CONFORMING_STRINGS)
    scs_val = str(scs_rows[0][0]).casefold() if scs_rows else ""
    if scs_val != "on":
        violations.append(f"unsafe session setting: standard_conforming_strings={scs_val!r} (must be 'on')")
    for datname, rolname, setconfig in _fetch(conn, SQL_DB_ROLE_SETTINGS):
        violations.extend(_audit_guc_config(setconfig, f"db_role_setting ({datname}/{rolname})"))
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
        bad_def = find_forbidden_location_terms(typdefault or "", is_sql=True)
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

    for ns, typname, conname, condef in _fetch(conn, SQL_DOMAIN_CONSTRAINTS):
        _check_user_ascii_ident(ns, "domain_constraint", conname, f"{ns}.{typname}.{conname}", violations)
        bad = sorted(set(find_forbidden_location_terms(conname) + find_forbidden_location_terms(condef, is_sql=True)))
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
        bad = find_forbidden_location_terms(expr or "", is_sql=True)
        if bad:
            kind = "generated" if attgenerated else "default"
            violations.append(f"forbidden column {kind} expr: {ns}.{relname}.{attname} matched {bad}")

    for ns, relname, conname, contype, condef in _fetch(conn, SQL_TABLE_CONSTRAINTS):
        _check_user_ascii_ident(ns, f"constraint/{contype}", conname, f"{ns}.{relname}.{conname}", violations)
        bad = sorted(set(find_forbidden_location_terms(conname) + find_forbidden_location_terms(condef or "", is_sql=True)))
        if bad:
            violations.append(f"forbidden table constraint ({contype}): {ns}.{relname}.{conname} matched {bad}")

    for ns, tblname, idxname, idxdef in _fetch(conn, SQL_INDEXES):
        _check_user_ascii_ident(ns, "index", idxname, f"{ns}.{tblname}.{idxname}", violations)
        bad = sorted(set(find_forbidden_location_terms(idxname) + find_forbidden_location_terms(idxdef or "", is_sql=True)))
        if bad:
            violations.append(f"forbidden index: {ns}.{tblname}.{idxname} matched {bad}")

    for kind, ns, relname, expr in _fetch(conn, SQL_PARTITIONS):
        bad = find_forbidden_location_terms(expr or "", is_sql=True)
        if bad:
            violations.append(f"forbidden partition {kind}: {ns}.{relname} matched {bad}")

    for ns, tblname, stxname, stxdef in _fetch(conn, SQL_STATISTICS_EXT):
        _check_user_ascii_ident(ns, "statistics", stxname, f"{ns}.{tblname}.{stxname}", violations)
        bad = sorted(set(find_forbidden_location_terms(stxname) + find_forbidden_location_terms(stxdef or "", is_sql=True)))
        if bad:
            violations.append(f"forbidden statistics: {ns}.{tblname}.{stxname} matched {bad}")

    for ns, viewname, relkind, viewdef in _fetch(conn, SQL_VIEWS_AND_MATVIEWS):
        allowed_view_terms = (
            ALLOWED_INFO_SCHEMA_VIEW_LOCATOR_TERMS.get((ns, viewname), frozenset())
            if relkind == "v"
            else frozenset()
        )
        bad = [
            t for t in find_forbidden_location_terms(viewdef or "", is_sql=True)
            if t not in allowed_view_terms
        ]
        if bad:
            kind = "matview" if relkind == "m" else "view"
            violations.append(f"forbidden {kind} definition: {ns}.{viewname} matched {bad}")

    for ns, relname, polname, polqual, polwithcheck in _fetch(conn, SQL_POLICIES):
        _check_user_ascii_ident(ns, "policy", polname, f"{ns}.{relname}.{polname}", violations)
        bad = sorted(set(
            find_forbidden_location_terms(polname)
            + find_forbidden_location_terms(polqual or "", is_sql=True)
            + find_forbidden_location_terms(polwithcheck or "", is_sql=True)
        ))
        if bad:
            violations.append(f"forbidden RLS policy: {ns}.{relname}.{polname} matched {bad}")

    for row in _fetch(conn, SQL_FUNCTIONS):
        if len(row) == 11:
            ns, proname, prokind, lanname, args, ret, cfg, body, ret_oid, arg_oids, id_args = row
        else:
            ns, proname, prokind, lanname, args, ret, cfg, body = row
            ret_oid, arg_oids, id_args = 0, (), args or ""
        _check_user_ascii_ident(ns, f"function/{prokind}", proname, f"{ns}.{proname}", violations)
        violations.extend(_audit_guc_config(cfg, f"function {ns}.{proname}({args})"))
        bad = sorted(set(
            find_forbidden_location_terms(proname)
            + find_forbidden_location_terms(args or "", is_sql=True)
            + find_forbidden_location_terms(ret or "", is_sql=True)
            + find_forbidden_location_terms(body or "", is_sql=True)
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
        bad = sorted(set(find_forbidden_location_terms(tgname) + find_forbidden_location_terms(tgdef or "", is_sql=True)))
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


class _FakeConn:
    def __init__(self, overrides: dict[str, list[tuple]] | None = None) -> None:
        self._responses: dict[str, list[tuple]] = {
            SQL_NON_SYSTEM_SCHEMAS: [(s,) for s in sorted(ALLOWED_SCHEMAS)],
            SQL_STANDARD_CONFORMING_STRINGS: [("on",)],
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
                (23, "pg_catalog", "int4", "b", 0, 0, 0, 0),
                (25, "pg_catalog", "text", "b", 0, 0, 0, 0),
                (600, "pg_catalog", "point", "b", 0, 0, 0, 0),
                (1017, "pg_catalog", "_point", "b", 600, 0, 0, 0),
                (869, "pg_catalog", "inet", "b", 0, 0, 0, 0),
                (2249, "pg_catalog", "record", "p", 0, 0, 0, 0),
                (2287, "pg_catalog", "_record", "b", 2249, 0, 0, 0),
                (3802, "pg_catalog", "jsonb", "b", 0, 0, 0, 0),
                (3807, "pg_catalog", "_jsonb", "b", 3802, 0, 0, 0),
                (12000, "spine", "intake_overflow", "c", 0, 0, 1002, 0),
                (12001, "pg_catalog", "pg_stat_activity", "c", 0, 0, 1003, 0),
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

        # Round 3 P0: standard_conforming_strings session/role/db/proc GUC guards
        v_scs_sess = audit_live_catalog(_FakeConn({SQL_STANDARD_CONFORMING_STRINGS: [("off",)]}))
        self.assertTrue(any("unsafe session setting: standard_conforming_strings" in v for v in v_scs_sess), v_scs_sess)
        v_scs_role = audit_live_catalog(_FakeConn({
            SQL_DB_ROLE_SETTINGS: [("postgres", "<all>", ["standard_conforming_strings=off"])],
        }))
        self.assertTrue(any("unsafe GUC setting (standard_conforming_strings=" in v for v in v_scs_role), v_scs_role)
        v_bad_sp = audit_live_catalog(_FakeConn({
            SQL_FUNCTIONS: [("spine", "f", "f", "sql", "", "text", ["search_path=pg_catalog, stealth_aux"], "SELECT 'ok'", 25, [], "")],
        }))
        self.assertTrue(any("unallowlisted search_path schema 'stealth_aux'" in v for v in v_bad_sp), v_bad_sp)
        v_good_sp = audit_live_catalog(_FakeConn({
            SQL_FUNCTIONS: [("spine", "f", "f", "sql", "", "text", ["search_path=pg_catalog, spine"], "SELECT 'ok'", 25, [], "")],
        }))
        self.assertEqual(v_good_sp, [])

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
        self.conn.rollback()
        try:
            with self.conn.cursor() as cur:
                for stmt in statements:
                    cur.execute(stmt)
            violations = audit_live_catalog(self.conn)
            self.assertTrue(
                any(expected_substring in v for v in violations),
                f"expected violation containing {expected_substring!r} after "
                f"{statements!r}, got: {violations!r}",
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
                "CREATE FUNCTION spine.probe_jp_u8(j jsonb) RETURNS jsonb "
                r"""LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_path_query_first(j, '$."\u{0000006c}atitude"') $$""",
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
                "AS $fn$ SELECT j ->> E'\\uD835'\n'\\uDC25atitude' $fn$",
            ],
            "forbidden function",
        )


if __name__ == "__main__":
    unittest.main()
