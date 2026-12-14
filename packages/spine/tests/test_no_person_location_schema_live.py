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
#   1. ZERO UNALLOWLISTED INDIRECTION PRIMITIVES:
#      No non-pg_catalog operators (`pg_operator`), custom casts (`pg_cast`),
#      non-`_RETURN` rules (`pg_rewrite`), custom aggregates (`pg_aggregate`),
#      custom operator classes/families (`pg_opclass`, `pg_opfamily`), foreign
#      data wrappers/servers/tables, unallowlisted event triggers
#      (`pg_event_trigger`), or unallowlisted extensions (`pg_extension`) may
#      exist. This closes custom-operator JSONB aliasing (e.g. aliasing
#      `pg_catalog.jsonb_object_field_text`), custom casts, rules, FDWs, and
#      spatial extensions structurally rather than by spelling.
#
#   2. CLOSED SCHEMA, TYPE, JSONB-COLUMN, AND DDL EXPRESSION AUDIT:
#      - Non-system schemas are closed to the exact five schemas created by
#        migrations 0001..0155 plus `public`.
#      - Every table, view, materialized view, partitioned table, composite
#        type, domain, enum, column, default/generated expression, constraint,
#        index, RLS policy, trigger, and function in non-system schemas is
#        checked for person-location/tracking/coordinate/sensor/IP-geo terms
#        and JSONB location-key extraction.
#      - All PostgreSQL geometric/spatial and network-tracking column types
#        (`point`, `line`, `lseg`, `box`, `path`, `polygon`, `circle`,
#        `geometry`, `geography`, `earth`, `cube`, `inet`, `cidr`, `macaddr`,
#        `macaddr8`) are forbidden even when wrapped in arrays, domains,
#        ranges/multiranges, or composite types (resolved transitively via
#        `pg_type`).
#      - Every `json`/`jsonb`-bearing column across non-system relations must
#        appear in the closed-positive `ALLOWED_JSON_COLUMNS` allowlist derived
#        from migrations 0001..0155, preventing stealth JSONB columns.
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

ALLOWED_EXTENSIONS: frozenset[str] = frozenset({
    "pgcrypto",  # 0092_the_seat_gets_a_witnessed_name.sql (crypt/gen_salt)
    "plpgsql",   # PostgreSQL built-in procedural language
})

ALLOWED_EVENT_TRIGGERS: frozenset[tuple[str, str, str]] = frozenset({
    # 0035_the_ri_hardening_becomes_a_law.sql
    ("graph_ri_stays_always", "ddl_command_end", "spine.harden_graph_ri_on_ddl"),
})

#: Exact closed-positive set of `(schema, relation, column)` triples carrying
#: `json` or `jsonb` (directly or wrapped) across migrations 0001..0155.
#: Adding any new JSON/JSONB column requires an explicit, reviewed addition here.
ALLOWED_JSON_COLUMNS: frozenset[tuple[str, str, str]] = frozenset({
    # Views (7)
    ("console", "card_evidence", "claim"),                        # 0124
    ("graph", "edge_expansion", "rule"),                          # 0052
    ("graph", "edges", "attrs"),                                  # 0033
    ("graph", "edges", "provenance"),                             # 0033
    ("graph", "nodes", "attrs"),                                  # 0031
    ("graph", "nodes", "provenance"),                             # 0031
    ("graph", "releases", "compiled_from"),                       # 0039
    # Sequestered short-clock intake metadata table (1)
    ("intake_meta", "report_meta", "device_meta"),                # 0004
    # Core spine tables (49)
    ("spine", "ai_prose", "prose"),                               # 0124
    ("spine", "ai_runs", "input_refs"),                           # 0004
    ("spine", "ai_runs", "output"),                               # 0004
    ("spine", "ai_runs", "source_refs"),                          # 0004
    ("spine", "appeals", "concerns"),                             # 0004
    ("spine", "approval_tokens", "policy"),                       # 0006
    ("spine", "approvals", "artifact"),                           # 0006
    ("spine", "assertion_ratifications", "assertion_refs"),       # 0007
    ("spine", "coherence_tasks", "conflicting_notice_refs"),      # 0007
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
    ("spine", "event_staging", "payload"),                        # 0002
    ("spine", "events", "payload"),                               # 0002
    ("spine", "graph_edges", "attrs"),                            # 0031
    ("spine", "graph_edges", "provenance"),                       # 0031
    ("spine", "graph_nodes", "attrs"),                            # 0031
    ("spine", "graph_nodes", "provenance"),                       # 0031
    ("spine", "graph_releases", "compiled_from"),                 # 0031
    ("spine", "impact_deltas", "delta"),                          # 0007
    ("spine", "impact_snapshots", "inclusion_traces"),            # 0006
    ("spine", "impact_snapshots", "threshold_versions"),          # 0006
    ("spine", "intake_overflow", "payload"),                      # 0004
    ("spine", "legal_holds", "scope"),                            # 0007
    ("spine", "legal_holds", "two_person_review"),                # 0007
    ("spine", "notices", "template_slots"),                       # 0103
    ("spine", "ontology_types", "meta"),                          # 0005
    ("spine", "outbox", "claimed_epoch"),                         # 0002
    ("spine", "outbox", "payload_ref"),                           # 0002
    ("spine", "pipeline_claims", "claim"),                        # 0004
    ("spine", "provider_health", "outcomes"),                     # 0066
    ("spine", "reports", "provenance"),                           # 0004
    ("spine", "routing_records", "rule_path"),                    # 0004
    ("spine", "send_policy", "value"),                            # 0067
    ("spine", "staging_quarantine", "staging_row"),               # 0002
})

#: Leaf PostgreSQL types forbidden on any column (directly or transitively
#: wrapped in arrays, domains, ranges/multiranges, or composite types).
FORBIDDEN_COLUMN_TYPES: frozenset[str] = frozenset({
    "point", "line", "lseg", "box", "path", "polygon", "circle",
    "geometry", "geography", "box2d", "box3d", "topogeometry", "raster",
    "earth", "cube", "h3index",
    "inet", "cidr", "macaddr", "macaddr8",
})

_JSON_LEAF_TYPES: frozenset[str] = frozenset({"json", "jsonb"})

#: Single identifier segments that unconditionally denote person location,
#: coordinates, geospatial indexing, RF/cell/Wi-Fi/BLE sensing, or IP/MAC geo.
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

#: Compound snake-normalized patterns for terms that can be benign alone
#: (e.g. `handle_mac` HMAC digest, `blast_radius_cap`, `s2` table alias)
#: but denote person tracking/geolocation in location-bearing combinations.
FORBIDDEN_COMPOUND_RE = re.compile(
    r"(?:"
    r"(?:^|_)(?:wi_fi|geo_hash|geo_fence|geo_fencing|geo_loc|geo_location|"
    r"geo_point|geo_coord|geo_coords|geo_ip|geo_json|geo_tag|check_in|check_ins|"
    r"plus_code|bounding_box|cell_id|cell_tower|cell_towers|cell_site|cell_sector|"
    r"tower_id|mac_addr|mac_address|ip_addr|ip_address|lat_lon|lat_lng|lon_lat|lng_lat|"
    r"h3_index|h3_cell|h3_token|s2_cell|s2_index|s2_token|"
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
    r"st_contains|st_intersects|ll_to_earth|earth_distance|earth_box)(?:_|$)"
    r")",
    re.IGNORECASE,
)

_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")
_SQL_STRING_RE = re.compile(r"'((?:''|[^'])*)'")


# ── Pure lexing, term detection, and type-graph helpers ──────────────────────

def strip_sql_comments(sql: str) -> str:
    """Strip `--` and nested `/* ... */` SQL comments while keeping strings
    (`'...'`, `E'...'`) and quoted identifiers (`"..."`) intact."""
    out: list[str] = []
    i, n = 0, len(sql)
    while i < n:
        ch = sql[i]
        if ch == "'":
            is_escape = i > 0 and sql[i - 1] in ("e", "E") and (
                i == 1 or not (sql[i - 2].isalnum() or sql[i - 2] == "_")
            )
            j = i + 1
            while j < n:
                if is_escape and sql[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        j += 2
                        continue
                    j += 1
                    break
                j += 1
            out.append(sql[i:j])
            i = j
        elif ch == '"':
            j = i + 1
            while j < n:
                if sql[j] == '"':
                    if j + 1 < n and sql[j + 1] == '"':
                        j += 2
                        continue
                    j += 1
                    break
                j += 1
            out.append(sql[i:j])
            i = j
        elif sql[i:i + 2] == "--":
            j = sql.find("\n", i + 2)
            out.append(" ")
            i = n if j == -1 else j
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
                    j += 1
            out.append(" ")
            i = j
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def split_identifier_segments(name: str) -> list[str]:
    """Split snake_case, kebab-case, dot-separated, and camelCase names into
    lowercase alphanumeric segments."""
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    spaced = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", spaced)
    return [tok.lower() for tok in re.split(r"[^A-Za-z0-9]+", spaced) if tok]


def find_forbidden_location_terms(text: str, *, is_sql: bool = False) -> list[str]:
    """Return sorted forbidden location/tracking terms found in an identifier
    or SQL expression/body."""
    if not text:
        return []
    body = strip_sql_comments(text) if is_sql else text
    hits: set[str] = set()
    for match in _TOKEN_RE.finditer(body):
        raw = match.group(0)
        segs = split_identifier_segments(raw)
        if any(seg in FORBIDDEN_SINGLE_SEGMENTS for seg in segs):
            hits.add(raw)
        else:
            joined = "_".join(segs)
            if joined and FORBIDDEN_COMPOUND_RE.search(joined):
                hits.add(raw)
    if is_sql:
        for match in _SQL_STRING_RE.finditer(body):
            literal = match.group(1).replace("''", "'")
            segs = split_identifier_segments(literal)
            if any(seg in FORBIDDEN_SINGLE_SEGMENTS for seg in segs):
                hits.add(repr(literal))
            else:
                joined = "_".join(segs)
                if joined and FORBIDDEN_COMPOUND_RE.search(joined):
                    hits.add(repr(literal))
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
    types into their set of `(namespace, typname)` types (cycle-safe)."""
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

_NON_SYSTEM_NS_PRED = (
    "n.nspname NOT IN ('pg_catalog', 'information_schema') "
    "AND pg_catalog.left(n.nspname, 8) <> 'pg_toast' "
    "AND pg_catalog.left(n.nspname, 7) <> 'pg_temp'"
)

SQL_NON_SYSTEM_SCHEMAS = (
    f"SELECT n.nspname FROM pg_catalog.pg_namespace n "
    f"WHERE {_NON_SYSTEM_NS_PRED} ORDER BY n.nspname"
)

SQL_CUSTOM_OPERATORS = (
    "SELECT n.nspname, o.oprname, pg_catalog.format_type(o.oprleft, NULL), "
    "pg_catalog.format_type(o.oprright, NULL), o.oprcode::text "
    "FROM pg_catalog.pg_operator o "
    "JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
    "WHERE n.nspname <> 'pg_catalog' ORDER BY n.nspname, o.oprname, o.oid"
)

SQL_CUSTOM_CASTS = (
    "SELECT pg_catalog.format_type(c.castsource, NULL), "
    "pg_catalog.format_type(c.casttarget, NULL), c.castmethod::text, "
    "COALESCE(pn.nspname || '.' || p.proname, '') "
    "FROM pg_catalog.pg_cast c "
    "LEFT JOIN pg_catalog.pg_proc p ON p.oid = c.castfunc "
    "LEFT JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace "
    "WHERE c.oid >= 16384 OR (p.oid IS NOT NULL AND pn.nspname <> 'pg_catalog') "
    "ORDER BY c.oid"
)

SQL_NON_RETURN_RULES = (
    "SELECT n.nspname, c.relname, r.rulename, pg_catalog.pg_get_ruledef(r.oid) "
    "FROM pg_catalog.pg_rewrite r "
    "JOIN pg_catalog.pg_class c ON c.oid = r.ev_class "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE {_NON_SYSTEM_NS_PRED} AND r.rulename <> '_RETURN' "
    "ORDER BY n.nspname, c.relname, r.rulename"
)

SQL_CUSTOM_AGGREGATES = (
    "SELECT n.nspname, p.proname, pg_catalog.pg_get_function_identity_arguments(p.oid) "
    "FROM pg_catalog.pg_aggregate a "
    "JOIN pg_catalog.pg_proc p ON p.oid = a.aggfnoid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
    "WHERE n.nspname <> 'pg_catalog' AND p.prokind = 'a' "
    "ORDER BY n.nspname, p.proname, p.oid"
)

SQL_CUSTOM_OPCLASSES_AND_FAMILIES = (
    "SELECT 'opclass' AS kind, n.nspname, oc.opcname "
    "FROM pg_catalog.pg_opclass oc "
    "JOIN pg_catalog.pg_namespace n ON n.oid = oc.opcnamespace "
    "WHERE n.nspname <> 'pg_catalog' "
    "UNION ALL "
    "SELECT 'opfamily' AS kind, n.nspname, ofm.opfname "
    "FROM pg_catalog.pg_opfamily ofm "
    "JOIN pg_catalog.pg_namespace n ON n.oid = ofm.opfnamespace "
    "WHERE n.nspname <> 'pg_catalog' ORDER BY 1, 2, 3"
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

SQL_TYPE_GRAPH = (
    "SELECT t.oid, tn.nspname, t.typname, t.typtype::text, "
    "t.typelem, t.typbasetype, t.typrelid, "
    "COALESCE(r1.rngsubtype, r2.rngsubtype, 0) "
    "FROM pg_catalog.pg_type t "
    "JOIN pg_catalog.pg_namespace tn ON tn.oid = t.typnamespace "
    "LEFT JOIN pg_catalog.pg_range r1 ON r1.rngtypid = t.oid "
    "LEFT JOIN pg_catalog.pg_range r2 ON r2.rngmultitypid = t.oid "
    "WHERE tn.nspname <> 'information_schema' "
    "AND pg_catalog.left(tn.nspname, 8) <> 'pg_toast' "
    "AND pg_catalog.left(tn.nspname, 7) <> 'pg_temp'"
)

SQL_STANDALONE_TYPES = (
    "SELECT n.nspname, t.typname, t.typtype::text, t.oid "
    "FROM pg_catalog.pg_type t "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    "LEFT JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
    f"WHERE {_NON_SYSTEM_NS_PRED} AND ("
    "t.typtype IN ('d', 'e', 'r', 'm') "
    "OR (t.typtype = 'c' AND c.relkind = 'c') "
    "OR (t.typtype = 'b' AND t.typelem = 0)) "
    "ORDER BY n.nspname, t.typname"
)

SQL_DOMAIN_CONSTRAINTS = (
    "SELECT n.nspname, t.typname, con.conname, pg_catalog.pg_get_constraintdef(con.oid) "
    "FROM pg_catalog.pg_constraint con "
    "JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    f"WHERE con.contypid <> 0 AND {_NON_SYSTEM_NS_PRED} "
    "ORDER BY n.nspname, t.typname, con.conname"
)

SQL_ENUM_LABELS = (
    "SELECT n.nspname, t.typname, e.enumlabel "
    "FROM pg_catalog.pg_enum e "
    "JOIN pg_catalog.pg_type t ON t.oid = e.enumtypid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
    f"WHERE {_NON_SYSTEM_NS_PRED} ORDER BY n.nspname, t.typname, e.enumsortorder"
)

SQL_RELATIONS = (
    "SELECT n.nspname, c.relname, c.relkind::text "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE c.relkind IN ('r', 'p', 'v', 'm', 'f', 'c') AND {_NON_SYSTEM_NS_PRED} "
    "ORDER BY n.nspname, c.relname"
)

SQL_COLUMNS = (
    "SELECT c.oid, n.nspname, c.relname, c.relkind::text, a.attname, a.atttypid, "
    "pg_catalog.format_type(a.atttypid, a.atttypmod) "
    "FROM pg_catalog.pg_attribute a "
    "JOIN pg_catalog.pg_class c ON c.oid = a.attrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "WHERE a.attnum > 0 AND NOT a.attisdropped "
    f"AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'c') AND {_NON_SYSTEM_NS_PRED} "
    "ORDER BY n.nspname, c.relname, a.attnum"
)

SQL_ATTRDEFS = (
    "SELECT n.nspname, c.relname, a.attname, a.attgenerated::text, "
    "pg_catalog.pg_get_expr(d.adbin, d.adrelid) "
    "FROM pg_catalog.pg_attrdef d "
    "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    "JOIN pg_catalog.pg_attribute a ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
    f"WHERE NOT a.attisdropped AND {_NON_SYSTEM_NS_PRED} "
    "ORDER BY n.nspname, c.relname, a.attnum"
)

SQL_TABLE_CONSTRAINTS = (
    "SELECT n.nspname, c.relname, con.conname, con.contype::text, "
    "pg_catalog.pg_get_constraintdef(con.oid) "
    "FROM pg_catalog.pg_constraint con "
    "JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE con.conrelid <> 0 AND {_NON_SYSTEM_NS_PRED} "
    "ORDER BY n.nspname, c.relname, con.conname"
)

SQL_INDEXES = (
    "SELECT n.nspname, tbl.relname, idx.relname, pg_catalog.pg_get_indexdef(i.indexrelid) "
    "FROM pg_catalog.pg_index i "
    "JOIN pg_catalog.pg_class idx ON idx.oid = i.indexrelid "
    "JOIN pg_catalog.pg_class tbl ON tbl.oid = i.indrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = tbl.relnamespace "
    f"WHERE {_NON_SYSTEM_NS_PRED} ORDER BY n.nspname, tbl.relname, idx.relname"
)

SQL_VIEWS_AND_MATVIEWS = (
    "SELECT n.nspname, c.relname, c.relkind::text, pg_catalog.pg_get_viewdef(c.oid, true) "
    "FROM pg_catalog.pg_class c "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE c.relkind IN ('v', 'm') AND {_NON_SYSTEM_NS_PRED} "
    "ORDER BY n.nspname, c.relname"
)

SQL_POLICIES = (
    "SELECT n.nspname, c.relname, p.polname, "
    "COALESCE(pg_catalog.pg_get_expr(p.polqual, p.polrelid), ''), "
    "COALESCE(pg_catalog.pg_get_expr(p.polwithcheck, p.polrelid), '') "
    "FROM pg_catalog.pg_policy p "
    "JOIN pg_catalog.pg_class c ON c.oid = p.polrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE {_NON_SYSTEM_NS_PRED} ORDER BY n.nspname, c.relname, p.polname"
)

SQL_FUNCTIONS = (
    "SELECT n.nspname, p.proname, p.prokind::text, l.lanname, "
    "pg_catalog.pg_get_function_identity_arguments(p.oid), "
    "CASE WHEN p.prokind <> 'a' THEN pg_catalog.pg_get_functiondef(p.oid) "
    "ELSE COALESCE(p.prosrc, '') END "
    "FROM pg_catalog.pg_proc p "
    "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
    "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
    f"WHERE {_NON_SYSTEM_NS_PRED} ORDER BY n.nspname, p.proname, p.oid"
)

SQL_TRIGGERS = (
    "SELECT n.nspname, c.relname, t.tgname, pg_catalog.pg_get_triggerdef(t.oid) "
    "FROM pg_catalog.pg_trigger t "
    "JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid "
    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE NOT t.tgisinternal AND {_NON_SYSTEM_NS_PRED} "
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
    columns = _fetch(conn, SQL_COLUMNS)
    composite_attrs: dict[int, list[int]] = {}
    for relid, _ns, _rel, relkind, _att, atttypid, _fmt in columns:
        if relkind == "c":
            composite_attrs.setdefault(relid, []).append(atttypid)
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


def audit_live_catalog(conn) -> list[str]:
    """Audit live PostgreSQL 18 system catalogs against closed-positive
    person-location invariants. Returns sorted violation descriptions (`[]`
    when clean)."""
    violations: list[str] = []

    # ── Invariant 1: Zero unallowlisted indirection primitives ───────────────
    for ns, oprname, left_t, right_t, opcode in _fetch(conn, SQL_CUSTOM_OPERATORS):
        violations.append(f"unallowlisted operator: {ns}.{oprname}({left_t}, {right_t}) -> {opcode}")
    for src_t, dst_t, method, fn in _fetch(conn, SQL_CUSTOM_CASTS):
        violations.append(f"unallowlisted cast: ({src_t} AS {dst_t}) method={method} fn={fn or '<none>'}")
    for ns, rel, rulename, ruledef in _fetch(conn, SQL_NON_RETURN_RULES):
        violations.append(f"unallowlisted rewrite rule: {ns}.{rel}.{rulename} ({ruledef})")
    for ns, proname, args in _fetch(conn, SQL_CUSTOM_AGGREGATES):
        violations.append(f"unallowlisted aggregate: {ns}.{proname}({args})")
    for kind, ns, name in _fetch(conn, SQL_CUSTOM_OPCLASSES_AND_FAMILIES):
        violations.append(f"unallowlisted {kind}: {ns}.{name}")
    for evtname, evtevent, fn_name in _fetch(conn, SQL_EVENT_TRIGGERS):
        if (evtname, evtevent, fn_name) not in ALLOWED_EVENT_TRIGGERS:
            violations.append(f"unallowlisted event trigger: {evtname} ON {evtevent} -> {fn_name}")
    for extname, ns in _fetch(conn, SQL_EXTENSIONS):
        if extname not in ALLOWED_EXTENSIONS:
            violations.append(f"unallowlisted extension: {extname} (schema {ns})")
    for kind, name in _fetch(conn, SQL_FOREIGN_OBJECTS):
        violations.append(f"unallowlisted foreign object ({kind}): {name}")

    # ── Invariant 2: Closed schemas, types, columns, JSONB & DDL expressions ─
    for (ns,) in _fetch(conn, SQL_NON_SYSTEM_SCHEMAS):
        if ns not in ALLOWED_SCHEMAS:
            violations.append(f"unallowlisted schema: {ns}")

    type_map, composite_attrs, columns = _load_type_graph(conn)

    for ns, typname, typtype, typoid in _fetch(conn, SQL_STANDALONE_TYPES):
        bad_name = find_forbidden_location_terms(typname)
        if bad_name:
            violations.append(f"forbidden type name ({typtype}): {ns}.{typname} matched {bad_name}")
        unwrapped = unwrap_underlying_types(typoid, type_map, composite_attrs)
        bad_types = sorted({tname for _tns, tname in unwrapped if tname in FORBIDDEN_COLUMN_TYPES})
        if bad_types:
            violations.append(f"forbidden underlying type on {ns}.{typname} ({typtype}): {bad_types}")

    for ns, typname, conname, condef in _fetch(conn, SQL_DOMAIN_CONSTRAINTS):
        bad = sorted(set(find_forbidden_location_terms(conname) + find_forbidden_location_terms(condef, is_sql=True)))
        if bad:
            violations.append(f"forbidden domain constraint: {ns}.{typname}.{conname} matched {bad}")

    for ns, typname, label in _fetch(conn, SQL_ENUM_LABELS):
        bad = find_forbidden_location_terms(label)
        if bad:
            violations.append(f"forbidden enum label: {ns}.{typname} label {label!r} matched {bad}")

    for ns, relname, relkind in _fetch(conn, SQL_RELATIONS):
        bad = find_forbidden_location_terms(relname)
        if bad:
            violations.append(f"forbidden relation name ({relkind}): {ns}.{relname} matched {bad}")

    for _relid, ns, relname, relkind, attname, atttypid, fmt_type in columns:
        bad_col = find_forbidden_location_terms(attname)
        if bad_col:
            violations.append(f"forbidden column name ({relkind}): {ns}.{relname}.{attname} matched {bad_col}")
        unwrapped = unwrap_underlying_types(atttypid, type_map, composite_attrs)
        bad_types = sorted({tname for _tns, tname in unwrapped if tname in FORBIDDEN_COLUMN_TYPES})
        if bad_types:
            violations.append(
                f"forbidden column type ({relkind}): {ns}.{relname}.{attname} ({fmt_type}) unwraps to {bad_types}"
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
        bad = sorted(set(find_forbidden_location_terms(conname) + find_forbidden_location_terms(condef or "", is_sql=True)))
        if bad:
            violations.append(f"forbidden table constraint ({contype}): {ns}.{relname}.{conname} matched {bad}")

    for ns, tblname, idxname, idxdef in _fetch(conn, SQL_INDEXES):
        bad = sorted(set(find_forbidden_location_terms(idxname) + find_forbidden_location_terms(idxdef or "", is_sql=True)))
        if bad:
            violations.append(f"forbidden index: {ns}.{tblname}.{idxname} matched {bad}")

    for ns, viewname, relkind, viewdef in _fetch(conn, SQL_VIEWS_AND_MATVIEWS):
        bad = find_forbidden_location_terms(viewdef or "", is_sql=True)
        if bad:
            kind = "matview" if relkind == "m" else "view"
            violations.append(f"forbidden {kind} definition: {ns}.{viewname} matched {bad}")

    for ns, relname, polname, polqual, polwithcheck in _fetch(conn, SQL_POLICIES):
        bad = sorted(set(
            find_forbidden_location_terms(polname)
            + find_forbidden_location_terms(polqual or "", is_sql=True)
            + find_forbidden_location_terms(polwithcheck or "", is_sql=True)
        ))
        if bad:
            violations.append(f"forbidden RLS policy: {ns}.{relname}.{polname} matched {bad}")

    for ns, proname, prokind, lanname, args, fndef in _fetch(conn, SQL_FUNCTIONS):
        bad = sorted(set(find_forbidden_location_terms(proname) + find_forbidden_location_terms(fndef or "", is_sql=True)))
        if bad:
            violations.append(f"forbidden function ({prokind}/{lanname}): {ns}.{proname}({args}) matched {bad}")

    for ns, relname, tgname, tgdef in _fetch(conn, SQL_TRIGGERS):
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
            SQL_CUSTOM_OPERATORS: [],
            SQL_CUSTOM_CASTS: [],
            SQL_NON_RETURN_RULES: [],
            SQL_CUSTOM_AGGREGATES: [],
            SQL_CUSTOM_OPCLASSES_AND_FAMILIES: [],
            SQL_EVENT_TRIGGERS: list(ALLOWED_EVENT_TRIGGERS),
            SQL_EXTENSIONS: [("pgcrypto", "public"), ("plpgsql", "pg_catalog")],
            SQL_FOREIGN_OBJECTS: [],
            SQL_TYPE_GRAPH: [
                (25, "pg_catalog", "text", "b", 0, 0, 0, 0),
                (600, "pg_catalog", "point", "b", 0, 0, 0, 0),
                (1017, "pg_catalog", "_point", "b", 600, 0, 0, 0),
                (869, "pg_catalog", "inet", "b", 0, 0, 0, 0),
                (3802, "pg_catalog", "jsonb", "b", 0, 0, 0, 0),
                (3807, "pg_catalog", "_jsonb", "b", 3802, 0, 0, 0),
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
    """Zero-DB verification of the closed-positive auditor logic, transitive
    type unwrapper, comment-aware SQL lexer, and false-positive boundaries."""

    def test_clean_fake_catalog_passes(self) -> None:
        self.assertEqual(audit_live_catalog(_FakeConn()), [])

    def test_invariant1_rejects_every_indirection_primitive(self) -> None:
        cases = [
            (SQL_CUSTOM_OPERATORS, [("spine", "~~>", "jsonb", "text", "pg_catalog.jsonb_object_field_text")], "unallowlisted operator"),
            (SQL_CUSTOM_CASTS, [("spine.probe_opaque", "text", "f", "spine.probe_opaque_to_text")], "unallowlisted cast"),
            (SQL_NON_RETURN_RULES, [("spine", "cards", "stealth_rule", "CREATE RULE stealth_rule AS ON INSERT TO spine.cards DO NOTHING")], "unallowlisted rewrite rule"),
            (SQL_CUSTOM_AGGREGATES, [("spine", "probe_agg", "text")], "unallowlisted aggregate"),
            (SQL_CUSTOM_OPCLASSES_AND_FAMILIES, [("opclass", "spine", "probe_opc")], "unallowlisted opclass"),
            (SQL_CUSTOM_OPCLASSES_AND_FAMILIES, [("opfamily", "spine", "probe_opf")], "unallowlisted opfamily"),
            (SQL_EVENT_TRIGGERS, list(ALLOWED_EVENT_TRIGGERS) + [("extra_evt", "ddl_command_end", "spine.other")], "unallowlisted event trigger"),
            (SQL_EVENT_TRIGGERS, [("graph_ri_stays_always", "ddl_command_end", "spine.tampered_fn")], "unallowlisted event trigger"),
            (SQL_EXTENSIONS, [("pgcrypto", "public"), ("plpgsql", "pg_catalog"), ("postgis", "public")], "unallowlisted extension"),
            (SQL_FOREIGN_OBJECTS, [("fdw", "probe_fdw")], "unallowlisted foreign object (fdw)"),
            (SQL_FOREIGN_OBJECTS, [("foreign_table", "spine.remote_pings")], "unallowlisted foreign object (foreign_table)"),
            (SQL_NON_SYSTEM_SCHEMAS, [(s,) for s in sorted(ALLOWED_SCHEMAS)] + [("stealth_aux",)], "unallowlisted schema: stealth_aux"),
        ]
        for query, rows, needle in cases:
            with self.subTest(needle=needle):
                violations = audit_live_catalog(_FakeConn({query: rows}))
                self.assertTrue(any(needle in v for v in violations), f"expected {needle!r} in {violations!r}")

    def test_transitive_type_unwrapper_catches_nested_spatial_network_and_jsonb(self) -> None:
        base_types = list(_FakeConn()._responses[SQL_TYPE_GRAPH]) + [
            (20001, "spine", "d_point", "d", 0, 600, 0, 0),
            (20002, "spine", "_d_point", "b", 20001, 0, 0, 0),
            (20003, "spine", "c_wrap", "c", 0, 0, 30001, 0),
            (20004, "spine", "d_bag", "d", 0, 3802, 0, 0),
            (20005, "spine", "r_inet", "r", 0, 0, 0, 869),
        ]
        cols = [
            (30001, "spine", "c_wrap", "c", "v", 20002, "spine.d_point[]"),
            (1001, "spine", "cards", "r", "benign_wrap", 20003, "spine.c_wrap"),
            (1001, "spine", "cards", "r", "benign_bag", 20004, "spine.d_bag"),
            (1001, "spine", "cards", "r", "benign_rng", 20005, "spine.r_inet"),
        ]
        violations = audit_live_catalog(_FakeConn({SQL_TYPE_GRAPH: base_types, SQL_COLUMNS: cols}))
        self.assertTrue(any("spine.cards.benign_wrap" in v and "point" in v for v in violations), violations)
        self.assertTrue(any("spine.cards.benign_rng" in v and "inet" in v for v in violations), violations)
        self.assertTrue(any("unallowlisted json/jsonb column" in v and "spine.cards.benign_bag" in v for v in violations), violations)

    def test_invariant2_catches_all_ddl_expression_surfaces(self) -> None:
        cases = [
            (SQL_RELATIONS, [("spine", "person_locations", "r")], "forbidden relation name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "gpsCoords", 25, "text")], "forbidden column name"),
            (SQL_COLUMNS, [(1001, "spine", "cards", "r", "benign_net", 869, "inet")], "forbidden column type"),
            (SQL_STANDALONE_TYPES, [("spine", "geo_fix", "e", 21000)], "forbidden type name"),
            (SQL_DOMAIN_CONSTRAINTS, [("spine", "d_ok", "d_chk", "CHECK ((VALUE->>'bssid') IS NULL)")], "forbidden domain constraint"),
            (SQL_ENUM_LABELS, [("spine", "e_ok", "gps_fix")], "forbidden enum label"),
            (SQL_ATTRDEFS, [("spine", "intake_overflow", "tag", "s", "(payload ->> 'latitude'::text)")], "forbidden column generated expr"),
            (SQL_ATTRDEFS, [("spine", "intake_overflow", "tag", "v", "(payload ->> 'wi-fi'::text)")], "forbidden column generated expr"),
            (SQL_TABLE_CONSTRAINTS, [("spine", "intake_overflow", "chk_ok", "c", "CHECK ((payload #>> '{user,lon}') IS NULL)")], "forbidden table constraint"),
            (SQL_INDEXES, [("spine", "intake_overflow", "idx_ok", "CREATE INDEX idx_ok ON spine.intake_overflow USING btree ((payload ->> 'geohash'::text))")], "forbidden index"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "v_ok", "v", "SELECT payload ->> 'client ip' FROM spine.intake_overflow")], "forbidden view definition"),
            (SQL_VIEWS_AND_MATVIEWS, [("spine", "mv_ok", "m", "SELECT payload @? '$.location.lat' FROM spine.intake_overflow")], "forbidden matview definition"),
            (SQL_POLICIES, [("spine", "intake_overflow", "p_ok", "(payload ->> 'cell_tower') IS NULL", "")], "forbidden RLS policy"),
            (SQL_FUNCTIONS, [("spine", "f_ok", "f", "sql", "j jsonb", "CREATE FUNCTION spine.f_ok(j jsonb) RETURNS text LANGUAGE sql AS $$ SELECT j->>'geofence' $$")], "forbidden function"),
            (SQL_TRIGGERS, [("spine", "intake_overflow", "t_ok", "CREATE TRIGGER t_ok BEFORE INSERT ON spine.intake_overflow FOR EACH ROW WHEN ((new.payload ->> 'longitude') IS NOT NULL) EXECUTE FUNCTION spine.f()")], "forbidden trigger"),
        ]
        for query, rows, needle in cases:
            with self.subTest(needle=needle):
                violations = audit_live_catalog(_FakeConn({query: rows}))
                self.assertTrue(any(needle in v for v in violations), f"expected {needle!r} in {violations!r}")

    def test_legitimate_campus_and_hmac_vocabulary_has_zero_false_positives(self) -> None:
        for ident in (
            "campus", "zone", "scope_zone", "floor_zone", "site_zone",
            "building", "building_controls", "handle_mac", "code_mac",
            "blast_radius_cap", "rule_path", "search_path", "inclusion_traces",
            "endpoint", "checkpoint_id", "array_position", "card_triage_signals",
            "escalated_at", "template_slots", "tenant_isolation", "s2",
        ):
            self.assertEqual(find_forbidden_location_terms(ident), [], f"false positive on {ident!r}")

        # Regression guard from 0126: apostrophes inside SQL line comments must
        # never bridge into a fake single-quoted string matching `check_in`.
        sql_with_comments = (
            "CREATE FUNCTION spine.ok() RETURNS trigger LANGUAGE plpgsql AS $$\n"
            "BEGIN\n"
            "    -- retain parent's decision.\n"
            "    -- queued a parent check:\n"
            "    -- in IMMEDIATE mode precedes this child's act.\n"
            "    RETURN NEW;\n"
            "END $$;"
        )
        self.assertEqual(find_forbidden_location_terms(sql_with_comments, is_sql=True), [])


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

    def test_live_witness_rejects_custom_operator_aliasing_jsonb_extract(self) -> None:
        # Exact #2214 Round-3 bypass: aliasing `pg_catalog.jsonb_object_field_text`
        # under a custom operator to hide JSONB extraction behind an innocuous symbol.
        self._assert_ddl_caught(
            [
                "CREATE OPERATOR spine.~~> ("
                "LEFTARG = jsonb, RIGHTARG = text, "
                "FUNCTION = pg_catalog.jsonb_object_field_text)",
            ],
            "unallowlisted operator: spine.~~>",
        )

    def test_live_witness_rejects_indirection_primitives_and_extensions(self) -> None:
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
        self._assert_ddl_caught(
            ["CREATE RULE probe_stealth_rule AS ON INSERT TO spine.cards DO ALSO NOTHING"],
            "unallowlisted rewrite rule: spine.cards.probe_stealth_rule",
        )
        self._assert_ddl_caught(
            [
                "CREATE FUNCTION spine.probe_sfunc(text, text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT COALESCE($1, '') || COALESCE($2, '') $$",
                "CREATE AGGREGATE spine.probe_agg(text) (SFUNC = spine.probe_sfunc, STYPE = text)",
            ],
            "unallowlisted aggregate: spine.probe_agg",
        )
        self._assert_ddl_caught(
            ["CREATE OPERATOR FAMILY spine.probe_opf USING btree"],
            "unallowlisted opfamily: spine.probe_opf",
        )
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

    def test_live_witness_rejects_location_columns_and_spatial_or_network_types(self) -> None:
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN latitude double precision"],
            "forbidden column name (r): spine.cards.latitude",
        )
        self._assert_ddl_caught(
            ["ALTER TABLE spine.cards ADD COLUMN gps_coords text"],
            "forbidden column name (r): spine.cards.gps_coords",
        )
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
            ["ALTER TABLE spine.cards ADD COLUMN benign_net inet"],
            "forbidden column type (r): spine.cards.benign_net",
        )
        self._assert_ddl_caught(
            [
                "CREATE TYPE spine.benign_inet_range AS RANGE (subtype = inet)",
                "ALTER TABLE spine.cards ADD COLUMN benign_rng spine.benign_inet_range",
            ],
            "forbidden column type (r): spine.cards.benign_rng",
        )

    def test_live_witness_rejects_location_extraction_across_ddl_surfaces(self) -> None:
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
                "CREATE FUNCTION spine.benign_fn(j jsonb) RETURNS text "
                "LANGUAGE sql STABLE AS $$ SELECT j->>'geofence' $$",
            ],
            "forbidden function",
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

    def test_live_witness_rejects_unallowlisted_jsonb_columns(self) -> None:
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


if __name__ == "__main__":
    unittest.main()
