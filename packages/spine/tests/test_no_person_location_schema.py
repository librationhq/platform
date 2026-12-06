"""THE SCHEMA HOLDS NO PLACE FOR A PERSON'S LOCATION (`3_Engineering.md` §7).

Promise kept:
    "Libration is not an emergency-number replacement, a dispatch or evidence
    system, a public feed, mass notification or surveillance: it senses
    conditions, never identity — OWED: a test that the schema holds no place
    for a person's location; the scope is the founder's judgment"

Two complementary layers share ONE policy engine (`audit_schema`) so the static
and live checks cannot drift apart:

1. `NoPersonLocationInMigrations` + `NoPersonLocationSelfTest` (zero-DB):
   Lexes and parses every migration in `db/migrations/*.sql` (stripping `--`
   and nested `/* ... */` comments, honouring quoted identifiers, dollar-quoted
   strings, `CREATE TABLE`, `ALTER TABLE` add/drop/rename/retype/multi-action,
   `CREATE VIEW` / `MATERIALIZED VIEW`, `CREATE TYPE` / `DOMAIN`, `CREATE
   EXTENSION`, `DO $$ ... $$` DDL bodies, and JSONB `DEFAULT` / `CHECK`
   clauses) and enforces four invariants:
     (A) No spatial, geometric, coordinate, or network-tracking types or
         extensions anywhere in the schema.
     (B) No person-location, GPS, telemetry, IP, MAC-address, badge-swipe,
         presence, or tracking table/view/column/JSONB-key names anywhere in
         any schema (and `device_meta` permitted ONLY on the sequestered
         `intake_meta.report_meta` table, which carries no person column).
     (C) Strict separation between person-identifying tables/views and
         campus-place / node / building / room / zone columns, except for a
         pinned, per-column, reasoned structural allowlist of the three
         existing non-tracking tables (`spine.memberships.entity_ref`,
         `spine.declared_dependencies.target_ref`,
         `spine.operator_roles.zone`), where any additional place column still
         fails immediately.
     (D) Sequestration of `intake_meta` from every view in every schema.

2. `NoPersonLocationInLiveSchema` (live PostgreSQL catalog):
   Applies all migrations via `db_util.start_db()`, introspects the live
   migrated PostgreSQL catalog (`information_schema.columns`, `pg_class`,
   `pg_attribute`, `pg_type`, `pg_extension`, `pg_views`, `pg_depend`,
   `pg_rewrite`, `pg_attrdef`, `pg_constraint`) across EVERY non-system schema,
   runs the exact same `audit_schema` policy, and proves via rolled-back
   savepoints that live DDL mutations (`latitude double precision`, `client_ip
   inet`, `gps point`, `member_locations`, `location_node_id`, and an
   `intake_meta` view) make the live guard FAIL.

CEILINGS, STATED HONESTLY:
  - A free-form `text` or `jsonb` column with an innocuous name (e.g.
    `spine.reports.content_text`, `spine.events.payload`) can hold arbitrary
    prose or JSON at runtime; no schema guard can prove what application code
    writes into untyped JSONB or free text. This guard bounds the SCHEMA:
    tables, columns, types, domains, extensions, views, and DDL-level JSONB
    defaults/constraints.
  - The static parser cannot evaluate dynamically assembled SQL inside
    `EXECUTE format(...)`; `NoPersonLocationInLiveSchema` closes that blind
    spot against the live migrated PostgreSQL catalog.
  - Because `NoPersonLocationInLiveSchema` imports `db_util`, `road/suite.py`
    runs this module in the database suite job; the zero-DB classes can also be
    run directly without Docker via `unittest` by class name.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import unittest
from dataclasses import dataclass, field

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.tests import db_util  # noqa: E402

MIGRATIONS_DIR = REPO / "db" / "migrations"


# ── Shared policy definitions (used by BOTH static and live-PG layers) ────────

#: Extensions that add spatial, geographic, coordinate, or IP-geolocation
#: storage/indexing capabilities.
FORBIDDEN_EXTENSIONS: frozenset[str] = frozenset({
    "postgis",
    "postgis_topology",
    "postgis_raster",
    "postgis_sfcgal",
    "postgis_tiger_geocoder",
    "address_standardizer",
    "address_standardizer_data_us",
    "earthdistance",
    "cube",
    "pgrouting",
    "h3",
    "h3_postgis",
    "mobilitydb",
    "pointcloud",
    "pointcloud_postgis",
    "pg_sphere",
    "q3c",
    "s2",
    "ip4r",
    "geoip",
})

#: PostgreSQL built-in geometric/network types and spatial extension types that
#: represent coordinates, shapes, IP addresses, or hardware MAC addresses.
FORBIDDEN_TYPES: frozenset[str] = frozenset({
    # Built-in PostgreSQL geometric types
    "point",
    "line",
    "lseg",
    "box",
    "path",
    "polygon",
    "circle",
    # Built-in PostgreSQL network / hardware-tracking types
    "inet",
    "cidr",
    "macaddr",
    "macaddr8",
    # PostGIS / earthdistance / MobilityDB / H3 / custom spatial types
    "geometry",
    "geography",
    "box2d",
    "box3d",
    "box2df",
    "gidx",
    "raster",
    "topogeometry",
    "spheroid",
    "earth",
    "cube",
    "h3index",
    "tgeompoint",
    "tgeogpoint",
    "stbox",
    "ts_location",
    "geopoint",
    "latlng",
    "latlon",
    "coordinates",
    "coordinate",
    "location",
})

#: Single identifier tokens (after snake_case / camelCase splitting) that are
#: forbidden in ANY table, view, column, custom type, or DDL JSONB key across
#: all non-system schemas.
FORBIDDEN_SINGLE_TOKENS: frozenset[str] = frozenset({
    "lat",
    "lng",
    "lon",
    "long",
    "latitude",
    "longitude",
    "gps",
    "coord",
    "coords",
    "coordinate",
    "coordinates",
    "geocoord",
    "geocoords",
    "geohash",
    "geojson",
    "geofence",
    "geolocation",
    "geoloc",
    "geopoint",
    "bbox",
    "altitude",
    "elevation",
    "heading",
    "bearing",
    "speed",
    "velocity",
    "accuracy",
    "location",
    "locations",
    "loc",
    "trajectory",
    "trajectories",
    "waypoint",
    "waypoints",
    "checkin",
    "checkins",
    "bssid",
    "ssid",
    "wifi",
    "bluetooth",
    "ble",
    "beacon",
    "beacons",
    "imei",
    "imsi",
    "iccid",
    "msisdn",
    "cellid",
    "proximity",
    "whereabouts",
    "tracker",
    "tracking",
    "telemetry",
    "fingerprint",
    "useragent",
    "macaddr",
    "macaddr8",
    "ipaddr",
    "ipv4",
    "ipv6",
    "turnstile",
    "swipe",
    "swipes",
    "street",
    "postcode",
    "zipcode",
    "suburb",
})

#: Multi-token phrases (or exact bare tokens like `ip`) that are forbidden in
#: any table, view, column, custom type, or DDL JSONB key. Kept separate from
#: `FORBIDDEN_SINGLE_TOKENS` so legitimate cryptographic columns like
#: `handle_mac` / `code_mac` (32-byte SHA-256 HMACs in `spine.member_sign_ins`)
#: are not confused with hardware `mac_address` columns.
FORBIDDEN_PHRASES: frozenset[tuple[str, ...]] = frozenset({
    ("ip",),
    ("ip", "address"),
    ("ip", "addr"),
    ("client", "ip"),
    ("remote", "ip"),
    ("source", "ip"),
    ("sender", "ip"),
    ("reporter", "ip"),
    ("member", "ip"),
    ("user", "ip"),
    ("device", "ip"),
    ("origin", "ip"),
    ("last", "ip"),
    ("peer", "ip"),
    ("forwarded", "ip"),
    ("user", "agent"),
    ("client", "agent"),
    ("browser", "agent"),
    ("mac", "address"),
    ("mac", "addr"),
    ("device", "mac"),
    ("hw", "mac"),
    ("hardware", "mac"),
    ("wifi", "mac"),
    ("client", "mac"),
    ("nic", "mac"),
    ("cell", "tower"),
    ("cell", "site"),
    ("cell", "sector"),
    ("tower", "id"),
    ("route", "history"),
    ("movement", "history"),
    ("travel", "history"),
    ("visit", "history"),
    ("path", "history"),
    ("badge", "swipe"),
    ("card", "swipe"),
    ("door", "swipe"),
    ("swipe", "log"),
    ("swipe", "event"),
    ("swipe", "time"),
    ("badge", "tap"),
    ("card", "tap"),
    ("door", "access"),
    ("presence", "log"),
    ("presence", "status"),
    ("presence", "state"),
    ("presence", "node"),
    ("last", "seen"),
    ("last", "known"),
    ("last", "active"),
    ("last", "ping"),
    ("check", "in"),
    ("checked", "in"),
    ("current", "node"),
    ("current", "room"),
    ("current", "building"),
    ("current", "floor"),
    ("current", "space"),
    ("current", "zone"),
    ("current", "place"),
    ("current", "position"),
    ("current", "site"),
    ("current", "area"),
    ("device", "location"),
    ("device", "position"),
    ("device", "coords"),
    ("device", "fingerprint"),
    ("device", "id"),
    ("device", "identifier"),
    ("geo", "point"),
    ("geo", "hash"),
    ("geo", "json"),
    ("geo", "fence"),
    ("geo", "ip"),
    ("geo", "code"),
    ("x", "coord"),
    ("y", "coord"),
    ("z", "coord"),
    ("gps", "fix"),
    ("pin", "drop"),
})

#: `device_meta` is sequestered to `intake_meta.report_meta` ONLY (short clock,
#: no person column, never joined into views — 0004_intake_and_cures.sql).
#: Appearing on any other table/view is a violation.
SEQUESTERED_DEVICE_META_TABLE: tuple[str, str] = ("intake_meta", "report_meta")

#: Person-identifying role nouns used with ref/id/handle/name/contact suffixes.
_PERSON_ROLE_NOUNS: frozenset[str] = frozenset({
    "member",
    "reporter",
    "sender",
    "recipient",
    "person",
    "actor",
    "operator",
    "approver",
    "assignee",
    "owner",
    "ratifier",
    "revoker",
    "holder",
    "witness",
    "seat",
    "contact",
    "user",
    "student",
    "resident",
    "staff",
    "faculty",
    "caller",
    "requester",
    "appellant",
    "claimant",
    "individual",
    "human",
    "employee",
    "account",
    "profile",
})

_PERSON_ID_SUFFIXES: frozenset[str] = frozenset({
    "ref",
    "refs",
    "id",
    "ids",
    "handle",
    "name",
    "email",
    "phone",
    "number",
    "endpoint",
})

_EXACT_PERSON_COLUMNS: frozenset[str] = frozenset({
    "endpoint",
    "phone",
    "phone_number",
    "mobile",
    "email",
    "email_address",
    "handle",
    "handle_ref",
    "handle_mac",
    "oidc_subject",
    "username",
    "user_name",
    "claimant",
    "reached_ref",
    "routed_to",
    "subject_ref",
    "person",
    "member",
    "operator",
    "reporter",
    "sender",
    "recipient",
    "assignee",
    "approver",
})

#: Tokens marking a campus-place, building, room, node, zone, or spatial
#: column for the person-plus-place separation check (Invariant C).
_PLACE_TOKENS: frozenset[str] = frozenset({
    "node",
    "nodes",
    "zone",
    "zones",
    "building",
    "buildings",
    "room",
    "rooms",
    "floor",
    "floors",
    "wing",
    "wings",
    "space",
    "spaces",
    "hall",
    "halls",
    "dorm",
    "dorms",
    "facility",
    "facilities",
    "campus",
    "site",
    "sites",
    "area",
    "areas",
    "sector",
    "sectors",
    "place",
    "places",
    "address",
    "addresses",
    "venue",
    "venues",
    "elevator",
    "elevators",
    "door",
    "doors",
    "gate",
    "gates",
    "entrance",
    "entrances",
    "stairwell",
    "corridor",
    "hallway",
    "parking",
    "quad",
    "suite",
    "bed",
    "desk",
    "location",
    "locations",
    "loc",
    "coord",
    "coords",
    "coordinate",
    "coordinates",
    "lat",
    "lng",
    "lon",
    "latitude",
    "longitude",
    "gps",
    "geo",
    "geohash",
    "geojson",
    "bbox",
    "position",
    "whereabouts",
})

#: Existing campus-infrastructure pointer columns whose names do not contain a
#: physical-place noun above (`entity_ref` in `spine.memberships`, `target_ref`
#: in `spine.declared_dependencies`, etc.).
_EXACT_PLACE_POINTER_COLUMNS: frozenset[str] = frozenset({
    "entity_ref",
    "target_ref",
    "asset_ref",
    "route_ref",
})

#: Pinned per-table structural allowlist for Invariant C (person + place
#: co-occurrence). Each entry names the EXACT audited place column(s) permitted
#: on that table and why. Adding ANY OTHER place/location column to one of
#: these tables (e.g. `location_node_id`, `room_id`, `building_id`) STILL fails
#: immediately. Stale allowlist entries also fail.
ALLOWED_PERSON_PLACE_COLUMNS: dict[tuple[str, str], tuple[frozenset[str], str]] = {
    ("spine", "memberships"): (
        frozenset({"entity_ref"}),
        "Bitemporal SIS mirror (0050, §5.5) holding static residence/"
        "registration/role relations only (`meeting` schedules are explicitly "
        "excluded by CHECK constraint); guarded against all view/ad-hoc reads "
        "by test_memberships.py.",
    ),
    ("spine", "declared_dependencies"): (
        frozenset({"target_ref"}),
        "Member-volunteered, revocable infrastructure dependency (0006, Goal "
        "§4.6 / D-047) with target_kind IN ('asset','route','space','service')"
        " — records infrastructure dependence, never a person's location.",
    ),
    ("spine", "operator_roles"): (
        frozenset({"zone"}),
        "Administrative authority scope (0137, ARCHITECTURE §7.1) scoping "
        "approver/on_call authority to a campus graph zone or NULL "
        "(campus-wide), never tracking an operator's physical whereabouts.",
    ),
}


def split_ident_tokens(name: str) -> tuple[str, ...]:
    """Split a snake_case or camelCase/PascalCase SQL identifier into lowercase
    word tokens so `Last_Seen_Location`, `clientIp`, and `gps_coords` are all
    seen uniformly without substring false positives like `escalated_at`."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", s)
    return tuple(p.lower() for p in re.split(r"[^A-Za-z0-9]+", s) if p)


def normalize_type_name(raw_type: str) -> str:
    """Reduce a SQL or PostgreSQL catalog type spelling (`public.geometry(Point,
    4326)`, `pg_catalog.point[]`, `_inet`) to its lowercase base type name."""
    s = raw_type.strip().lower()
    # Strip trailing array brackets and whitespace
    s = re.sub(r"(\s*\[\s*\])+$", "", s).strip()
    # Strip type modifiers such as `(Point, 4326)` or `(64)`
    if "(" in s:
        s = s.split("(", 1)[0].strip()
    # Strip schema qualifier such as `public.` or `pg_catalog.`
    if "." in s:
        s = s.rsplit(".", 1)[-1].strip()
    s = s.strip('"')
    # PostgreSQL internal array type names begin with `_` (e.g. `_point`)
    if s.startswith("_") and len(s) > 1 and s[1:] in FORBIDDEN_TYPES:
        s = s[1:]
    return s


def check_forbidden_name(name: str) -> str | None:
    """Return a human-readable violation reason if `name` carries a forbidden
    location/GPS/tracking/IP/MAC/telemetry token or phrase, else None."""
    toks = split_ident_tokens(name)
    for t in toks:
        if t in FORBIDDEN_SINGLE_TOKENS:
            return f"forbidden location/tracking token {t!r} in {name!r}"
    if toks in FORBIDDEN_PHRASES:
        return f"forbidden location/tracking identifier {name!r}"
    for length in (2, 3):
        for i in range(len(toks) - length + 1):
            sub = toks[i:i + length]
            if sub in FORBIDDEN_PHRASES:
                return f"forbidden location/tracking phrase {'_'.join(sub)!r} in {name!r}"
    return None


def is_person_column(name: str) -> bool:
    """True when a column carries a person, member, reporter, operator, seat,
    or contact endpoint identity (excludes aggregate counts and slot indices)."""
    low = name.lower()
    if low in _EXACT_PERSON_COLUMNS:
        return True
    toks = split_ident_tokens(name)
    if not toks:
        return False
    # `opened_by`, `answered_by`, `resolved_by`, `ratified_by`, etc.
    if len(toks) >= 2 and toks[-1] == "by":
        return True
    # Exclude non-identifying counters/indices/types (`recipient_count`,
    # `contact_index`, `actor_type`, `subject_kind`).
    if toks[-1] in {"count", "index", "kind", "type"}:
        return False
    if toks[-1] in _PERSON_ID_SUFFIXES and any(t in _PERSON_ROLE_NOUNS for t in toks[:-1]):
        return True
    return False


def is_place_column(name: str) -> bool:
    """True when a column names a campus place, building, room, floor, zone,
    graph node, or spatial/entity reference."""
    if name.lower() in _EXACT_PLACE_POINTER_COLUMNS:
        return True
    toks = split_ident_tokens(name)
    return any(t in _PLACE_TOKENS for t in toks)


def _walk_json_keys(obj: object) -> list[str]:
    keys: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.append(str(k))
            keys.extend(_walk_json_keys(v))
    elif isinstance(obj, list):
        for item in obj:
            keys.extend(_walk_json_keys(item))
    return keys


def extract_jsonb_keys_from_expr(expr: str) -> list[str]:
    """Extract JSON object keys from SQL JSONB literals (`'{"lat": 0}'`) and
    JSONB key-access operators (`->'lat'`, `->>'gps'`, `?'latitude'`,
    `jsonb_build_object('lat', ...)`)."""
    found: list[str] = []
    # 1. JSON object string literals
    for m in re.finditer(r"'(\{[^']*\})'", expr):
        try:
            parsed = json.loads(m.group(1).replace("''", "'"))
        except ValueError:
            continue
        found.extend(_walk_json_keys(parsed))
    # 2. JSONB operators: ->, ->>, ?, ?|, ?&
    for m in re.finditer(r"(?:->>|->|\?\||\?&|\?)\s*'([^']+)'", expr):
        found.append(m.group(1))
    # 3. jsonb_build_object('k1', v1, 'k2', v2, ...) — extract odd-position string args
    for m in re.finditer(r"\bjsonb_build_object\s*\(([^)]*)\)", expr, re.IGNORECASE):
        args = [a.strip() for a in m.group(1).split(",")]
        for k_arg in args[0::2]:
            km = re.fullmatch(r"'([^']+)'", k_arg)
            if km:
                found.append(km.group(1))
    return found


# ── Schema Snapshot representation (shared by static & live layers) ───────────

@dataclass
class SchemaSnapshot:
    """Normalized snapshot of every non-system schema object inspected by
    `audit_schema`."""

    # (schema, table) -> {col_name: normalized_or_raw_type}
    tables: dict[tuple[str, str], dict[str, str]] = field(default_factory=dict)
    # (schema, view) -> {col_name: type_or_empty}
    views: dict[tuple[str, str], dict[str, str]] = field(default_factory=dict)
    # (schema, view) -> set of (ref_schema, ref_name) referenced (or raw schemas)
    view_intake_meta_refs: set[tuple[str, str]] = field(default_factory=set)
    # installed / created extension names (lowercase)
    extensions: set[str] = field(default_factory=set)
    # custom types & domains: (schema, type_name) -> {base_type, attrs}
    custom_types: dict[tuple[str, str], tuple[str | None, dict[str, str]]] = field(
        default_factory=dict
    )
    # DDL JSONB defaults & CHECK constraints: list of (where_label, sql_expr)
    ddl_exprs: list[tuple[str, str]] = field(default_factory=list)


def audit_schema(
    snap: SchemaSnapshot,
    *,
    require_allowlist_present: bool = True,
) -> list[str]:
    """Run ALL four no-person-location invariants over `snap`.
    Returns a sorted list of violation messages (empty == clean)."""
    violations: list[str] = []

    # ── Invariant A: No spatial / geometric / network-tracking extensions or types ──
    for ext in sorted(snap.extensions):
        if ext.lower() in FORBIDDEN_EXTENSIONS:
            violations.append(
                f"[A-extension] forbidden spatial/location extension {ext!r}"
            )

    for (sc, tname), (base_type, attrs) in sorted(snap.custom_types.items()):
        if normalize_type_name(tname) in FORBIDDEN_TYPES:
            violations.append(
                f"[A-type] forbidden spatial/location custom type {sc}.{tname}"
            )
        if reason := check_forbidden_name(tname):
            violations.append(
                f"[B-type-name] custom type {sc}.{tname}: {reason}"
            )
        if base_type and normalize_type_name(base_type) in FORBIDDEN_TYPES:
            violations.append(
                f"[A-domain] domain {sc}.{tname} wraps forbidden type {base_type!r}"
            )
        for attr_name, attr_type in sorted(attrs.items()):
            if normalize_type_name(attr_type) in FORBIDDEN_TYPES:
                violations.append(
                    f"[A-composite] {sc}.{tname}.{attr_name} has forbidden type {attr_type!r}"
                )
            if reason := check_forbidden_name(attr_name):
                violations.append(
                    f"[B-composite-attr] {sc}.{tname}.{attr_name}: {reason}"
                )

    def _audit_relation(kind: str, sc: str, rname: str, cols: dict[str, str]) -> None:
        if reason := check_forbidden_name(rname):
            violations.append(f"[B-{kind}-name] {sc}.{rname}: {reason}")

        person_cols: list[str] = []
        place_cols: list[str] = []

        for cname, ctype in sorted(cols.items()):
            # Invariant A: column type
            if ctype:
                base = normalize_type_name(ctype)
                if base in FORBIDDEN_TYPES:
                    violations.append(
                        f"[A-col-type] {kind} {sc}.{rname}.{cname} uses forbidden type {ctype!r}"
                    )
            # Invariant B: column name
            if reason := check_forbidden_name(cname):
                violations.append(
                    f"[B-col-name] {kind} {sc}.{rname}.{cname}: {reason}"
                )
            # Sequestration of `device_meta` to `intake_meta.report_meta` only
            if split_ident_tokens(cname) == ("device", "meta") and (
                kind != "table" or (sc, rname) != SEQUESTERED_DEVICE_META_TABLE
            ):
                violations.append(
                    f"[B-device-meta] {kind} {sc}.{rname}.{cname} places device_meta "
                    f"outside sequestered {SEQUESTERED_DEVICE_META_TABLE[0]}."
                    f"{SEQUESTERED_DEVICE_META_TABLE[1]}"
                )
            if is_person_column(cname):
                person_cols.append(cname)
            if is_place_column(cname):
                place_cols.append(cname)

        # Invariant C: person-identifying + campus-place co-occurrence
        if person_cols and place_cols:
            if kind == "table" and (sc, rname) in ALLOWED_PERSON_PLACE_COLUMNS:
                allowed_place_cols = ALLOWED_PERSON_PLACE_COLUMNS[(sc, rname)][0]
                unexpected = sorted(set(place_cols) - allowed_place_cols)
                if unexpected:
                    violations.append(
                        f"[C-person-place] table {sc}.{rname} carries person columns "
                        f"{person_cols} alongside unallowlisted place column(s) "
                        f"{unexpected} (allowlist permits only {sorted(allowed_place_cols)})"
                    )
            else:
                violations.append(
                    f"[C-person-place] {kind} {sc}.{rname} combines person columns "
                    f"{person_cols} with place/location columns {place_cols}"
                )

    for (sc, tname), cols in sorted(snap.tables.items()):
        _audit_relation("table", sc, tname, cols)

    for (sc, vname), cols in sorted(snap.views.items()):
        _audit_relation("view", sc, vname, cols)

    # Verify no allowlist entry has gone stale (keeps the allowlist honest)
    if require_allowlist_present:
        for (sc, tname), (allowed_cols, _reason) in sorted(ALLOWED_PERSON_PLACE_COLUMNS.items()):
            if (sc, tname) not in snap.tables:
                violations.append(
                    f"[C-stale-allowlist] allowlisted table {sc}.{tname} not found in schema"
                )
            else:
                missing = sorted(allowed_cols - set(snap.tables[(sc, tname)]))
                if missing:
                    violations.append(
                        f"[C-stale-allowlist] allowlisted column(s) {missing} "
                        f"not found on {sc}.{tname}"
                    )

    # ── Invariant B (JSONB defaults & CHECK constraints) ──
    for where, expr in snap.ddl_exprs:
        for key in extract_jsonb_keys_from_expr(expr):
            if reason := check_forbidden_name(key):
                violations.append(f"[B-jsonb-ddl] {where}: JSONB key {key!r}: {reason}")

    # ── Invariant D: No view in any schema may reference intake_meta ──
    for sc, vname in sorted(snap.view_intake_meta_refs):
        violations.append(
            f"[D-intake-meta-view] view {sc}.{vname} references sequestered "
            "schema `intake_meta` (0004/0011 sequestration wall)"
        )

    return sorted(set(violations))


# ── PostgreSQL-aware SQL lexer & DDL parser (stdlib only, zero-DB) ────────────

_TABLE_CONSTRAINT_STARTS = frozenset({
    "CONSTRAINT", "PRIMARY", "UNIQUE", "CHECK", "FOREIGN", "EXCLUDE",
})
_COL_CONSTRAINT_WORDS = frozenset({
    "NOT", "NULL", "DEFAULT", "CHECK", "PRIMARY", "UNIQUE", "REFERENCES",
    "GENERATED", "CONSTRAINT", "COLLATE", "DEFERRABLE", "INITIALLY",
    "COMPRESSION", "STORAGE", "USING",
})
_CREATE_MODIFIERS = frozenset({
    "OR", "REPLACE", "TEMP", "TEMPORARY", "UNLOGGED", "GLOBAL", "LOCAL",
    "MATERIALIZED", "RECURSIVE",
})


def tokenize_sql(text: str) -> list[tuple[str, str]]:
    """PostgreSQL-aware lexer yielding `(kind, value)` tokens.
    Strips `--` line comments and nested `/* /* */ */` block comments while
    honouring double-quoted identifiers, single-quoted / E-escaped strings,
    and `$tag$...$tag$` dollar-quoted blocks."""
    i, n = 0, len(text)
    tokens: list[tuple[str, str]] = []
    while i < n:
        c = text[i]
        if c.isspace():
            i += 1
        elif c == "-" and i + 1 < n and text[i + 1] == "-":
            j = text.find("\n", i + 2)
            i = n if j == -1 else j + 1
        elif c == "/" and i + 1 < n and text[i + 1] == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if text[i] == "/" and i + 1 < n and text[i + 1] == "*":
                    depth += 1
                    i += 2
                elif text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    i += 1
        elif c == '"':
            j = i + 1
            buf: list[str] = []
            while j < n:
                if text[j] == '"':
                    if j + 1 < n and text[j + 1] == '"':
                        buf.append('"')
                        j += 2
                    else:
                        j += 1
                        break
                else:
                    buf.append(text[j])
                    j += 1
            tokens.append(("qident", "".join(buf)))
            i = j
        elif c == "'" or (c in ("E", "e") and i + 1 < n and text[i + 1] == "'"):
            escaped = c in ("E", "e")
            j = i + (2 if escaped else 1)
            buf = []
            while j < n:
                if escaped and text[j] == "\\" and j + 1 < n:
                    buf.append(text[j:j + 2])
                    j += 2
                elif text[j] == "'":
                    if j + 1 < n and text[j + 1] == "'":
                        buf.append("'")
                        j += 2
                    else:
                        j += 1
                        break
                else:
                    buf.append(text[j])
                    j += 1
            tokens.append(("string", "".join(buf)))
            i = j
        elif c == "$":
            m = re.match(r"\$([A-Za-z_][A-Za-z0-9_]*)?\$", text[i:])
            if m:
                tag = m.group(0)
                end = text.find(tag, i + len(tag))
                if end == -1:
                    tokens.append(("dollar_str", text[i + len(tag):]))
                    i = n
                else:
                    tokens.append(("dollar_str", text[i + len(tag):end]))
                    i = end + len(tag)
            else:
                tokens.append(("punct", c))
                i += 1
        elif c.isalpha() or c == "_":
            j = i + 1
            while j < n and (text[j].isalnum() or text[j] in ("_", "$")):
                j += 1
            tokens.append(("ident", text[i:j]))
            i = j
        elif c.isdigit():
            j = i + 1
            while j < n and (text[j].isdigit() or text[j] == "."):
                j += 1
            tokens.append(("number", text[i:j]))
            i = j
        elif c in "(),.;[]":
            tokens.append(("punct", c))
            i += 1
        else:
            # Capture multi-char operators like `->>`, `->`, `?|`, `?&`, `::`
            if text[i:i + 3] == "->>":
                tokens.append(("op", "->>"))
                i += 3
            elif text[i:i + 2] in ("->", "?|", "?&", "::", "<>", "!=", "<=", ">="):
                tokens.append(("op", text[i:i + 2]))
                i += 2
            else:
                tokens.append(("op", c))
                i += 1
    return tokens


def _split_statements(tokens: list[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    stmts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    pdepth = bdepth = 0
    for tok in tokens:
        if tok == ("punct", "("):
            pdepth += 1
            cur.append(tok)
        elif tok == ("punct", ")"):
            pdepth = max(0, pdepth - 1)
            cur.append(tok)
        elif tok == ("punct", "["):
            bdepth += 1
            cur.append(tok)
        elif tok == ("punct", "]"):
            bdepth = max(0, bdepth - 1)
            cur.append(tok)
        elif tok == ("punct", ";") and pdepth == 0 and bdepth == 0:
            if cur:
                stmts.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        stmts.append(cur)
    return stmts


def _tok_upper(tok: tuple[str, str]) -> str | None:
    return tok[1].upper() if tok[0] == "ident" else None


def _tok_name(tok: tuple[str, str]) -> str | None:
    if tok[0] == "ident":
        return tok[1].lower()
    if tok[0] == "qident":
        return tok[1]
    return None


def _parse_qualified(
    stmt: list[tuple[str, str]], idx: int
) -> tuple[str, str, int]:
    first = _tok_name(stmt[idx]) or ""
    if idx + 2 < len(stmt) and stmt[idx + 1] == ("punct", "."):
        second = _tok_name(stmt[idx + 2]) or ""
        return first.lower(), second, idx + 3
    return "public", first, idx + 1


def _split_top_level_commas(
    toks: list[tuple[str, str]],
) -> list[list[tuple[str, str]]]:
    parts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    pdepth = bdepth = 0
    for t in toks:
        if t == ("punct", "("):
            pdepth += 1
            cur.append(t)
        elif t == ("punct", ")"):
            pdepth -= 1
            cur.append(t)
        elif t == ("punct", "["):
            bdepth += 1
            cur.append(t)
        elif t == ("punct", "]"):
            bdepth -= 1
            cur.append(t)
        elif t == ("punct", ",") and pdepth == 0 and bdepth == 0:
            parts.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        parts.append(cur)
    return parts


def _render_tokens(toks: list[tuple[str, str]]) -> str:
    out: list[str] = []
    for kind, val in toks:
        if kind == "string":
            out.append("'" + val.replace("'", "''") + "'")
        elif kind == "qident":
            out.append('"' + val.replace('"', '""') + '"')
        else:
            out.append(val)
    return " ".join(out)


def _parse_col_type_and_rest(
    toks: list[tuple[str, str]],
) -> tuple[str, list[tuple[str, str]]]:
    out: list[str] = []
    depth = 0
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == ("punct", "("):
            depth += 1
            out.append("(")
        elif t == ("punct", ")"):
            depth -= 1
            out.append(")")
        elif depth == 0 and _tok_upper(t) in _COL_CONSTRAINT_WORDS:
            break
        else:
            out.append(t[1].lower() if t[0] == "ident" else t[1])
        i += 1
    rendered = (
        " ".join(out)
        .replace(" . ", ".")
        .replace(" ( ", "(")
        .replace(" )", ")")
        .replace(" [ ]", "[]")
    )
    return rendered, toks[i:]


def _extract_view_columns(
    explicit_cols: list[str], query_toks: list[tuple[str, str]]
) -> dict[str, str]:
    """Extract exposed column names from a CREATE VIEW statement's explicit
    column list or top-level SELECT projection list."""
    if explicit_cols:
        return {c: "" for c in explicit_cols}
    # Locate the first SELECT
    sel_idx = None
    for idx, t in enumerate(query_toks):
        if _tok_upper(t) == "SELECT":
            sel_idx = idx + 1
            break
    if sel_idx is None:
        return {}
    # Skip DISTINCT [ON (...)]
    if sel_idx < len(query_toks) and _tok_upper(query_toks[sel_idx]) == "DISTINCT":
        sel_idx += 1
        if sel_idx < len(query_toks) and _tok_upper(query_toks[sel_idx]) == "ON":
            sel_idx += 1
            if sel_idx < len(query_toks) and query_toks[sel_idx] == ("punct", "("):
                d = 1
                sel_idx += 1
                while sel_idx < len(query_toks) and d > 0:
                    if query_toks[sel_idx] == ("punct", "("):
                        d += 1
                    elif query_toks[sel_idx] == ("punct", ")"):
                        d -= 1
                    sel_idx += 1
    # Collect up to top-level FROM / WHERE / UNION / END
    proj: list[tuple[str, str]] = []
    depth = 0
    for t in query_toks[sel_idx:]:
        if t == ("punct", "("):
            depth += 1
        elif t == ("punct", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _tok_upper(t) in ("FROM", "WHERE", "UNION", "INTERSECT", "EXCEPT"):
            break
        proj.append(t)
    cols: dict[str, str] = {}
    for item in _split_top_level_commas(proj):
        if not item:
            continue
        # Look for top-level `AS <alias>`
        alias = None
        d = 0
        for j, t in enumerate(item):
            if t == ("punct", "("):
                d += 1
            elif t == ("punct", ")"):
                d = max(0, d - 1)
            elif d == 0 and _tok_upper(t) == "AS" and j + 1 < len(item):
                alias = _tok_name(item[j + 1])
        if alias:
            cols[alias] = ""
        elif item[-1][0] in ("ident", "qident"):
            cname = _tok_name(item[-1])
            if cname:
                cols[cname] = ""
    return cols


def _statement_references_intake_meta(toks: list[tuple[str, str]]) -> bool:
    for idx in range(len(toks) - 2):
        if (
            (_tok_name(toks[idx]) or "").lower() == "intake_meta"
            and toks[idx + 1] == ("punct", ".")
            and toks[idx + 2][0] in ("ident", "qident")
        ):
            return True
    return False


def _unwrap_plpgsql_ddl(
    stmt: list[tuple[str, str]],
) -> list[list[tuple[str, str]]]:
    """Unwrap PL/pgSQL block wrappers (`BEGIN`, `IF ... THEN`, `ELSE`, `LOOP`,
    and static `EXECUTE '...'`) inside a `DO $$ ... $$` body so embedded DDL
    statements reach the normal SQL parser."""
    if not stmt:
        return []
    u0 = _tok_upper(stmt[0])
    if u0 in ("CREATE", "ALTER", "DROP", "DO"):
        return [stmt]
    out: list[list[tuple[str, str]]] = []
    # Strip leading PL/pgSQL control tokens (BEGIN / ELSE / LOOP / ... THEN)
    i = 0
    while i < len(stmt):
        ui = _tok_upper(stmt[i])
        if ui in ("CREATE", "ALTER", "DROP"):
            out.append(stmt[i:])
            return out
        if ui == "EXECUTE" and i + 1 < len(stmt) and stmt[i + 1][0] in (
            "string", "dollar_str"
        ):
            out.extend(_split_statements(tokenize_sql(stmt[i + 1][1])))
            return out
        if ui in ("BEGIN", "ELSE", "LOOP", "THEN"):
            i += 1
            continue
        i += 1
    return out


def apply_sql_to_snapshot(
    sql_text: str,
    snap: SchemaSnapshot,
    *,
    source: str,
    in_do_block: bool = False,
) -> None:
    """Apply DDL statements from `sql_text` onto `snap` in migration order."""
    tokens = tokenize_sql(sql_text)
    raw_stmts = _split_statements(tokens)
    stmts: list[list[tuple[str, str]]] = []
    if in_do_block:
        for rs in raw_stmts:
            stmts.extend(_unwrap_plpgsql_ddl(rs))
    else:
        stmts = raw_stmts
    for stmt in stmts:
        if not stmt:
            continue
        u0 = _tok_upper(stmt[0])

        # Static DDL inside `DO $$ ... $$` blocks
        if u0 == "DO":
            for kind, val in stmt[1:]:
                if kind in ("dollar_str", "string"):
                    if re.search(
                        r"\b(?:CREATE\s+(?:TABLE|VIEW|MATERIALIZED\s+VIEW|"
                        r"EXTENSION|TYPE|DOMAIN)|ALTER\s+TABLE)\b",
                        val,
                        re.IGNORECASE,
                    ):
                        apply_sql_to_snapshot(
                            val, snap, source=f"{source}::DO", in_do_block=True
                        )
            continue

        if u0 == "CREATE":
            i = 1
            while i < len(stmt) and _tok_upper(stmt[i]) in _CREATE_MODIFIERS:
                i += 1
            if i >= len(stmt):
                continue
            kind = _tok_upper(stmt[i])

            if kind == "EXTENSION":
                i += 1
                if (
                    i + 2 < len(stmt)
                    and _tok_upper(stmt[i]) == "IF"
                    and _tok_upper(stmt[i + 1]) == "NOT"
                    and _tok_upper(stmt[i + 2]) == "EXISTS"
                ):
                    i += 3
                if i < len(stmt):
                    ext = _tok_name(stmt[i])
                    if ext:
                        snap.extensions.add(ext.lower())

            elif kind == "TABLE":
                i += 1
                if (
                    i + 2 < len(stmt)
                    and _tok_upper(stmt[i]) == "IF"
                    and _tok_upper(stmt[i + 1]) == "NOT"
                    and _tok_upper(stmt[i + 2]) == "EXISTS"
                ):
                    i += 3
                if i >= len(stmt):
                    continue
                schema, tname, i = _parse_qualified(stmt, i)
                cols = snap.tables.setdefault((schema, tname), {})
                if i < len(stmt) and stmt[i] == ("punct", "("):
                    depth = 1
                    j = i + 1
                    while j < len(stmt) and depth > 0:
                        if stmt[j] == ("punct", "("):
                            depth += 1
                        elif stmt[j] == ("punct", ")"):
                            depth -= 1
                        j += 1
                    inner = stmt[i + 1:j - 1]
                    for item in _split_top_level_commas(inner):
                        if not item:
                            continue
                        first_u = _tok_upper(item[0])
                        if first_u == "LIKE" and len(item) >= 2:
                            lsc, lt, _ = _parse_qualified(item, 1)
                            cols.update(snap.tables.get((lsc, lt), {}))
                            continue
                        if first_u in _TABLE_CONSTRAINT_STARTS:
                            snap.ddl_exprs.append(
                                (f"{source}:{schema}.{tname}", _render_tokens(item))
                            )
                            continue
                        cname = _tok_name(item[0])
                        if cname:
                            ctype, rest = _parse_col_type_and_rest(item[1:])
                            cols[cname] = ctype
                            if rest:
                                snap.ddl_exprs.append(
                                    (
                                        f"{source}:{schema}.{tname}.{cname}",
                                        _render_tokens(rest),
                                    )
                                )
                # Handle `CREATE TABLE x AS SELECT ...`
                elif i < len(stmt) and _tok_upper(stmt[i]) == "AS":
                    cols.update(_extract_view_columns([], stmt[i + 1:]))

            elif kind == "VIEW":
                i += 1
                if (
                    i + 2 < len(stmt)
                    and _tok_upper(stmt[i]) == "IF"
                    and _tok_upper(stmt[i + 1]) == "NOT"
                    and _tok_upper(stmt[i + 2]) == "EXISTS"
                ):
                    i += 3
                if i >= len(stmt):
                    continue
                schema, vname, i = _parse_qualified(stmt, i)
                explicit_cols: list[str] = []
                if i < len(stmt) and stmt[i] == ("punct", "("):
                    depth = 1
                    j = i + 1
                    while j < len(stmt) and depth > 0:
                        if stmt[j] == ("punct", "("):
                            depth += 1
                        elif stmt[j] == ("punct", ")"):
                            depth -= 1
                        j += 1
                    for part in _split_top_level_commas(stmt[i + 1:j - 1]):
                        if part:
                            cn = _tok_name(part[0])
                            if cn:
                                explicit_cols.append(cn)
                    i = j
                # Advance to AS
                while i < len(stmt) and _tok_upper(stmt[i]) != "AS":
                    i += 1
                query_toks = stmt[i + 1:] if i < len(stmt) else []
                snap.views[(schema, vname)] = _extract_view_columns(
                    explicit_cols, query_toks
                )
                if _statement_references_intake_meta(query_toks):
                    snap.view_intake_meta_refs.add((schema, vname))
                else:
                    snap.view_intake_meta_refs.discard((schema, vname))

            elif kind == "TYPE":
                i += 1
                if i >= len(stmt):
                    continue
                schema, tname, i = _parse_qualified(stmt, i)
                attrs: dict[str, str] = {}
                if (
                    i + 1 < len(stmt)
                    and _tok_upper(stmt[i]) == "AS"
                    and stmt[i + 1] == ("punct", "(")
                ):
                    depth = 1
                    j = i + 2
                    while j < len(stmt) and depth > 0:
                        if stmt[j] == ("punct", "("):
                            depth += 1
                        elif stmt[j] == ("punct", ")"):
                            depth -= 1
                        j += 1
                    for item in _split_top_level_commas(stmt[i + 2:j - 1]):
                        if not item:
                            continue
                        aname = _tok_name(item[0])
                        if aname:
                            atype, _ = _parse_col_type_and_rest(item[1:])
                            attrs[aname] = atype
                snap.custom_types[(schema, tname)] = (None, attrs)

            elif kind == "DOMAIN":
                i += 1
                if i >= len(stmt):
                    continue
                schema, dname, i = _parse_qualified(stmt, i)
                if i < len(stmt) and _tok_upper(stmt[i]) == "AS":
                    i += 1
                base_type, rest = _parse_col_type_and_rest(stmt[i:])
                snap.custom_types[(schema, dname)] = (base_type, {})
                if rest:
                    snap.ddl_exprs.append(
                        (f"{source}:domain {schema}.{dname}", _render_tokens(rest))
                    )

        elif u0 == "ALTER" and len(stmt) > 2 and _tok_upper(stmt[1]) == "TABLE":
            i = 2
            if (
                i + 1 < len(stmt)
                and _tok_upper(stmt[i]) == "IF"
                and _tok_upper(stmt[i + 1]) == "EXISTS"
            ):
                i += 2
            if i < len(stmt) and _tok_upper(stmt[i]) == "ONLY":
                i += 1
            if i >= len(stmt):
                continue
            schema, tname, i = _parse_qualified(stmt, i)
            for act in _split_top_level_commas(stmt[i:]):
                if not act:
                    continue
                a0 = _tok_upper(act[0])
                if a0 == "ADD":
                    k = 1
                    if k < len(act) and _tok_upper(act[k]) in _TABLE_CONSTRAINT_STARTS:
                        snap.ddl_exprs.append(
                            (f"{source}:{schema}.{tname}", _render_tokens(act))
                        )
                        continue
                    if k < len(act) and _tok_upper(act[k]) == "COLUMN":
                        k += 1
                    if (
                        k + 2 < len(act)
                        and _tok_upper(act[k]) == "IF"
                        and _tok_upper(act[k + 1]) == "NOT"
                        and _tok_upper(act[k + 2]) == "EXISTS"
                    ):
                        k += 3
                    if k < len(act):
                        cname = _tok_name(act[k])
                        if cname:
                            ctype, rest = _parse_col_type_and_rest(act[k + 1:])
                            snap.tables.setdefault((schema, tname), {})[cname] = ctype
                            if rest:
                                snap.ddl_exprs.append(
                                    (
                                        f"{source}:{schema}.{tname}.{cname}",
                                        _render_tokens(rest),
                                    )
                                )
                elif a0 == "DROP":
                    k = 1
                    if k < len(act) and _tok_upper(act[k]) in (
                        "CONSTRAINT", "PRIMARY", "UNIQUE", "CHECK", "FOREIGN",
                    ):
                        continue
                    if k < len(act) and _tok_upper(act[k]) == "COLUMN":
                        k += 1
                    if (
                        k + 1 < len(act)
                        and _tok_upper(act[k]) == "IF"
                        and _tok_upper(act[k + 1]) == "EXISTS"
                    ):
                        k += 2
                    if k < len(act):
                        cname = _tok_name(act[k])
                        if cname:
                            snap.tables.get((schema, tname), {}).pop(cname, None)
                elif a0 == "RENAME":
                    if len(act) >= 5 and _tok_upper(act[1]) == "COLUMN":
                        old = _tok_name(act[2])
                        new = _tok_name(act[4])
                        t = snap.tables.get((schema, tname), {})
                        if old and new and old in t:
                            t[new] = t.pop(old)
                    elif (
                        len(act) >= 4
                        and _tok_upper(act[2]) == "TO"
                        and _tok_upper(act[1]) not in ("CONSTRAINT", "TO")
                    ):
                        old = _tok_name(act[1])
                        new = _tok_name(act[3])
                        t = snap.tables.get((schema, tname), {})
                        if old and new and old in t:
                            t[new] = t.pop(old)
                    elif len(act) >= 3 and _tok_upper(act[1]) == "TO":
                        new_t = _tok_name(act[2])
                        if new_t and (schema, tname) in snap.tables:
                            snap.tables[(schema, new_t)] = snap.tables.pop((schema, tname))
                elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                    new_sc = (_tok_name(act[2]) or "").lower()
                    if new_sc and (schema, tname) in snap.tables:
                        snap.tables[(new_sc, tname)] = snap.tables.pop((schema, tname))
                elif a0 == "ALTER":
                    k = 1
                    if k < len(act) and _tok_upper(act[k]) == "COLUMN":
                        k += 1
                    if k < len(act):
                        cname = _tok_name(act[k])
                        k += 1
                        if (
                            k + 1 < len(act)
                            and _tok_upper(act[k]) == "SET"
                            and _tok_upper(act[k + 1]) == "DATA"
                        ):
                            k += 2
                        if k < len(act) and _tok_upper(act[k]) == "TYPE" and cname:
                            ctype, rest = _parse_col_type_and_rest(act[k + 1:])
                            snap.tables.setdefault((schema, tname), {})[cname] = ctype
                            if rest:
                                snap.ddl_exprs.append(
                                    (
                                        f"{source}:{schema}.{tname}.{cname}",
                                        _render_tokens(rest),
                                    )
                                )
                        elif (
                            k + 1 < len(act)
                            and _tok_upper(act[k]) == "SET"
                            and _tok_upper(act[k + 1]) == "DEFAULT"
                            and cname
                        ):
                            snap.ddl_exprs.append(
                                (
                                    f"{source}:{schema}.{tname}.{cname}",
                                    _render_tokens(act[k + 2:]),
                                )
                            )

        elif u0 == "DROP" and len(stmt) > 2:
            kind = _tok_upper(stmt[1])
            if kind == "MATERIALIZED" and len(stmt) > 3 and _tok_upper(stmt[2]) == "VIEW":
                kind = "VIEW"
                i = 3
            else:
                i = 2
            if (
                i + 1 < len(stmt)
                and _tok_upper(stmt[i]) == "IF"
                and _tok_upper(stmt[i + 1]) == "EXISTS"
            ):
                i += 2
            if i >= len(stmt):
                continue
            if kind == "TABLE":
                sc, tn, _ = _parse_qualified(stmt, i)
                snap.tables.pop((sc, tn), None)
            elif kind == "VIEW":
                sc, vn, _ = _parse_qualified(stmt, i)
                snap.views.pop((sc, vn), None)
                snap.view_intake_meta_refs.discard((sc, vn))
            elif kind == "EXTENSION":
                ext = _tok_name(stmt[i])
                if ext:
                    snap.extensions.discard(ext.lower())
            elif kind in ("TYPE", "DOMAIN"):
                sc, tn, _ = _parse_qualified(stmt, i)
                snap.custom_types.pop((sc, tn), None)


def parse_migrations(
    migrations_dir: pathlib.Path = MIGRATIONS_DIR,
    extra_sql: tuple[tuple[str, str], ...] = (),
) -> SchemaSnapshot:
    """Parse every numbered SQL migration in order, optionally followed by
    synthetic `(label, sql)` migration payloads for mutation self-tests."""
    snap = SchemaSnapshot()
    files = sorted(migrations_dir.glob("[0-9]*.sql"))
    for path in files:
        apply_sql_to_snapshot(
            path.read_text(encoding="utf-8"), snap, source=path.name
        )
    for label, sql_text in extra_sql:
        apply_sql_to_snapshot(sql_text, snap, source=label)
    return snap


# ── Live PostgreSQL catalog loader (shared policy, zero SQL-parser trust) ─────

def snapshot_live_catalog(cur) -> SchemaSnapshot:
    """Build a `SchemaSnapshot` directly from live PostgreSQL system catalogs
    (`information_schema.columns`, `pg_class`, `pg_attribute`, `pg_type`,
    `pg_extension`, `pg_views`, `pg_depend`, `pg_rewrite`, `pg_attrdef`,
    `pg_constraint`) across ALL non-system schemas."""
    snap = SchemaSnapshot()

    # 1. Installed extensions
    cur.execute("SELECT extname FROM pg_catalog.pg_extension")
    for (extname,) in cur.fetchall():
        snap.extensions.add(extname.lower())

    # 2. All tables, partitioned tables, views, materialized views, foreign tables
    #    via pg_catalog (includes materialized views that information_schema omits)
    cur.execute(
        "SELECT n.nspname, c.relname, c.relkind::text, a.attname, "
        "       pg_catalog.format_type(a.atttypid, a.atttypmod), "
        "       t.typname "
        "FROM pg_catalog.pg_class c "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_catalog.pg_attribute a ON a.attrelid = c.oid "
        "JOIN pg_catalog.pg_type t ON t.oid = a.atttypid "
        "WHERE c.relkind IN ('r', 'p', 'v', 'm', 'f') "
        "  AND a.attnum > 0 "
        "  AND NOT a.attisdropped "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%' "
        "ORDER BY n.nspname, c.relname, a.attnum"
    )
    for schema, relname, relkind, attname, formatted_type, typname in cur.fetchall():
        chosen_type = (
            typname
            if normalize_type_name(typname) in FORBIDDEN_TYPES
            else formatted_type
        )
        if relkind in ("v", "m"):
            snap.views.setdefault((schema, relname), {})[attname] = chosen_type
        else:
            snap.tables.setdefault((schema, relname), {})[attname] = chosen_type

    # Cross-check with standard `information_schema.columns` so any column
    # visible there is also included.
    cur.execute(
        "SELECT table_schema, table_name, column_name, data_type, udt_name "
        "FROM information_schema.columns "
        "WHERE table_schema NOT IN ('pg_catalog', 'information_schema') "
        "  AND table_schema NOT LIKE 'pg_toast%' "
        "  AND table_schema NOT LIKE 'pg_temp%' "
        "ORDER BY table_schema, table_name, ordinal_position"
    )
    for schema, rname, cname, data_type, udt_name in cur.fetchall():
        target = (
            snap.views
            if (schema, rname) in snap.views
            else snap.tables
        )
        col_map = target.setdefault((schema, rname), {})
        if cname not in col_map:
            col_map[cname] = (
                udt_name
                if normalize_type_name(udt_name) in FORBIDDEN_TYPES
                else data_type
            )

    # 3. Standalone custom types (composite, domain, enum, range) in user schemas
    cur.execute(
        "SELECT n.nspname, t.typname, t.typtype::text, t.typrelid, "
        "       CASE WHEN t.typbasetype <> 0 "
        "            THEN pg_catalog.format_type(t.typbasetype, t.typtypmod) "
        "            ELSE NULL END "
        "FROM pg_catalog.pg_type t "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "LEFT JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%' "
        "  AND left(t.typname, 1) <> '_' "
        "  AND (t.typtype IN ('d', 'e', 'r', 'm') "
        "       OR (t.typtype = 'c' AND c.relkind = 'c')) "
        "ORDER BY n.nspname, t.typname"
    )
    custom_rows = cur.fetchall()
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
        snap.custom_types[(schema, typname)] = (base_type, attrs)

    # 4. Views referencing `intake_meta` (direct or transitive via pg_depend,
    #    plus pg_views textual check)
    cur.execute(
        "WITH RECURSIVE deps AS ("
        "  SELECT rw.ev_class AS view_oid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_rewrite rw ON rw.oid = d.objid "
        "  JOIN pg_catalog.pg_class c_ref ON c_ref.oid = d.refobjid "
        "  JOIN pg_catalog.pg_namespace n_ref ON n_ref.oid = c_ref.relnamespace "
        "  WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "    AND n_ref.nspname = 'intake_meta' "
        "    AND rw.ev_class <> c_ref.oid "
        "  UNION "
        "  SELECT rw.ev_class AS view_oid "
        "  FROM deps "
        "  JOIN pg_catalog.pg_depend d ON d.refobjid = deps.view_oid "
        "  JOIN pg_catalog.pg_rewrite rw ON rw.oid = d.objid "
        "  WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "    AND rw.ev_class <> deps.view_oid"
        ") "
        "SELECT DISTINCT nv.nspname, cv.relname "
        "FROM deps "
        "JOIN pg_catalog.pg_class cv ON cv.oid = deps.view_oid "
        "JOIN pg_catalog.pg_namespace nv ON nv.oid = cv.relnamespace"
    )
    for vschema, vname in cur.fetchall():
        snap.view_intake_meta_refs.add((vschema, vname))

    cur.execute(
        "SELECT schemaname, viewname, definition "
        "FROM pg_catalog.pg_views "
        "WHERE schemaname NOT IN ('pg_catalog', 'information_schema')"
    )
    for vschema, vname, definition in cur.fetchall():
        snap.views.setdefault((vschema, vname), {})
        if definition and "intake_meta." in definition.lower():
            snap.view_intake_meta_refs.add((vschema, vname))

    # 5. Live column defaults and CHECK constraints (JSONB key checks)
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

    return snap


# ── Layer 1: Zero-DB Static Migration & DDL Guard ─────────────────────────────

class NoPersonLocationInMigrations(unittest.TestCase):
    """Static DDL guard over every SQL file in `db/migrations/*.sql` (zero-DB)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.migrations = sorted(MIGRATIONS_DIR.glob("[0-9]*.sql"))
        cls.snapshot = parse_migrations(MIGRATIONS_DIR)

    def test_parser_actually_sees_the_migration_corpus(self) -> None:
        """Reachability anchor: a blind parser over an empty dict would pass
        every invariant vacuously."""
        self.assertGreater(
            len(self.migrations), 100,
            "migration glob saw too few files — the guard would be vacuous",
        )
        self.assertGreater(
            len(self.snapshot.tables), 70,
            "static DDL parser saw too few tables — check SQL tokenizer/parser",
        )
        self.assertGreater(
            len(self.snapshot.views), 5,
            "static DDL parser saw too few views — check CREATE VIEW parsing",
        )
        # Verify anchor tables in every known schema were parsed with columns
        for expected in (
            ("spine", "memberships"),
            ("spine", "reports"),
            ("spine", "operators"),
            ("spine", "operator_roles"),
            ("spine", "declared_dependencies"),
            ("spine", "graph_nodes"),
            ("spine", "graph_edges"),
            ("intake_meta", "report_meta"),
            ("intake_meta", "content_keys"),
        ):
            self.assertIn(expected, self.snapshot.tables)
            self.assertTrue(self.snapshot.tables[expected])
        # Verify array-default bracket parsing did not mint phantom columns
        self.assertNotIn(
            "gen_random_uuid",
            self.snapshot.tables[("spine", "emergency_handoffs")],
        )

    def test_no_spatial_geometric_or_network_types_or_extensions(self) -> None:
        """Invariant A: no spatial/geometric/network-address types or
        extensions anywhere in `db/migrations/*.sql`."""
        bad = [
            v for v in audit_schema(self.snapshot)
            if v.startswith("[A-")
        ]
        self.assertEqual(
            bad, [],
            "spatial, geometric, or network-tracking types/extensions landed "
            f"in migrations: {bad}",
        )

    def test_no_person_location_or_tracking_names_in_migrations(self) -> None:
        """Invariant B: no GPS, coordinate, IP, MAC-address, badge-swipe,
        presence, or person-location column/table/view/JSONB-key names."""
        bad = [
            v for v in audit_schema(self.snapshot)
            if v.startswith("[B-")
        ]
        self.assertEqual(
            bad, [],
            "person-location or device-tracking names landed in migrations: "
            f"{bad}",
        )

    def test_person_and_place_tables_remain_strictly_separated(self) -> None:
        """Invariant C: no table or view combines person identity with a
        campus-place/node/building/room/zone column outside the pinned,
        per-column three-table structural allowlist."""
        bad = [
            v for v in audit_schema(self.snapshot)
            if v.startswith("[C-")
        ]
        self.assertEqual(
            bad, [],
            "person-identifying and campus-place columns co-occur outside the "
            f"audited structural allowlist: {bad}",
        )

    def test_no_view_crosses_the_intake_meta_sequestration_wall(self) -> None:
        """Invariant D: no view in any schema references `intake_meta.*`."""
        bad = [
            v for v in audit_schema(self.snapshot)
            if v.startswith("[D-")
        ]
        self.assertEqual(
            bad, [],
            "a view crosses the `intake_meta` sequestration boundary: "
            f"{bad}",
        )


# ── Layer 1 Self-Tests: Mutation proofs (zero-DB) ─────────────────────────────

class NoPersonLocationSelfTest(unittest.TestCase):
    """Mutation proofs that every invariant actually bites on planted
    migrations and does not false-fire on lawful changes or comments."""

    def _audit_with_planted(self, sql: str) -> list[str]:
        snap = parse_migrations(
            MIGRATIONS_DIR, extra_sql=(("9999_planted.sql", sql),)
        )
        return audit_schema(snap)

    def test_catches_latitude_added_to_memberships(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.memberships ADD COLUMN latitude double precision;"
        )
        self.assertTrue(
            any("[B-col-name]" in h and "latitude" in h for h in hits),
            f"expected forbidden column hit for latitude, got {hits}",
        )

    def test_catches_member_locations_table(self) -> None:
        hits = self._audit_with_planted(
            "CREATE TABLE spine.member_locations (member_ref text, node_id text);"
        )
        self.assertTrue(
            any("[B-table-name]" in h and "member_locations" in h for h in hits),
            f"expected table-name hit for member_locations, got {hits}",
        )
        self.assertTrue(
            any("[C-person-place]" in h and "member_locations" in h for h in hits),
            f"expected person+place co-occurrence hit for member_locations, got {hits}",
        )

    def test_catches_gps_coords_point_on_reports(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD COLUMN gps_coords point;"
        )
        self.assertTrue(
            any("[A-col-type]" in h and "point" in h for h in hits),
            f"expected forbidden type hit for point, got {hits}",
        )
        self.assertTrue(
            any("[B-col-name]" in h and "gps_coords" in h for h in hits),
            f"expected forbidden name hit for gps_coords, got {hits}",
        )

    def test_catches_create_extension_postgis(self) -> None:
        hits = self._audit_with_planted("CREATE EXTENSION postgis;")
        self.assertTrue(
            any("[A-extension]" in h and "postgis" in h for h in hits),
            f"expected extension hit for postgis, got {hits}",
        )

    def test_catches_quoted_lowercase_alter_last_seen_location(self) -> None:
        hits = self._audit_with_planted(
            'alter table "spine"."operators" add column "Last_Seen_Location" text;'
        )
        self.assertTrue(
            any("[B-col-name]" in h and "Last_Seen_Location" in h for h in hits),
            f"expected forbidden name hit for quoted Last_Seen_Location, got {hits}",
        )

    def test_catches_client_ip_inet_on_memberships(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.memberships ADD COLUMN client_ip inet;"
        )
        self.assertTrue(
            any("[A-col-type]" in h and "inet" in h for h in hits),
            f"expected forbidden type hit for inet, got {hits}",
        )
        self.assertTrue(
            any("[B-col-name]" in h and "client_ip" in h for h in hits),
            f"expected forbidden name hit for client_ip, got {hits}",
        )

    def test_catches_location_node_id_on_memberships(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.memberships ADD COLUMN location_node_id text;"
        )
        self.assertTrue(
            any("[B-col-name]" in h and "location_node_id" in h for h in hits),
            f"expected forbidden name hit for location_node_id, got {hits}",
        )
        self.assertTrue(
            any("[C-person-place]" in h and "location_node_id" in h for h in hits),
            f"expected allowlist-breach hit on spine.memberships, got {hits}",
        )

    def test_catches_non_gps_place_column_added_to_allowlisted_table(self) -> None:
        """Even on an allowlisted table (`spine.memberships`), adding a NEW
        campus-place column outside its pinned column set (`entity_ref`) must
        still fail."""
        hits = self._audit_with_planted(
            "ALTER TABLE spine.memberships ADD COLUMN building_id text;"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "building_id" in h for h in hits),
            f"expected allowlist-breach hit for building_id, got {hits}",
        )

    def test_catches_non_gps_person_plus_place_table(self) -> None:
        hits = self._audit_with_planted(
            "CREATE TABLE spine.resident_rooms (member_ref text, room_number text);"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "resident_rooms" in h for h in hits),
            f"expected person+place hit for resident_rooms, got {hits}",
        )

    def test_catches_inline_comments_omitted_column_keyword_and_camel_case(self) -> None:
        hits = self._audit_with_planted(
            'ALTER TABLE /* comment */ spine.operators '
            'ADD /* omitted COLUMN keyword */ "clientIp" text;'
        )
        self.assertTrue(
            any("[B-col-name]" in h and "clientIp" in h for h in hits),
            f"expected hit for camelCase clientIp with inline comments, got {hits}",
        )

    def test_catches_rename_and_retype_attacks(self) -> None:
        rename_hits = self._audit_with_planted(
            "ALTER TABLE spine.reports RENAME COLUMN content_text TO current_node;"
        )
        self.assertTrue(
            any("current_node" in h for h in rename_hits),
            f"expected hit for RENAME COLUMN to current_node, got {rename_hits}",
        )
        retype_hits = self._audit_with_planted(
            "ALTER TABLE spine.reports ALTER COLUMN content_text TYPE pg_catalog.point;"
        )
        self.assertTrue(
            any("[A-col-type]" in h and "point" in h for h in retype_hits),
            f"expected hit for ALTER COLUMN TYPE point, got {retype_hits}",
        )

    def test_catches_custom_composite_type_and_domain(self) -> None:
        type_hits = self._audit_with_planted(
            "CREATE TYPE spine.reading AS (lat double precision, lon double precision);"
        )
        self.assertTrue(
            any("[B-composite-attr]" in h for h in type_hits),
            f"expected hit for composite type with lat/lon, got {type_hits}",
        )
        dom_hits = self._audit_with_planted(
            "CREATE DOMAIN spine.pin AS public.point;"
        )
        self.assertTrue(
            any("[A-domain]" in h for h in dom_hits),
            f"expected hit for domain wrapping point, got {dom_hits}",
        )

    def test_catches_jsonb_default_and_check_location_keys(self) -> None:
        default_hits = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD COLUMN extra jsonb "
            "NOT NULL DEFAULT '{\"latitude\": 0.0}'::jsonb;"
        )
        self.assertTrue(
            any("[B-jsonb-ddl]" in h and "latitude" in h for h in default_hits),
            f"expected JSONB default hit for latitude, got {default_hits}",
        )
        check_hits = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD CONSTRAINT has_gps "
            "CHECK (provenance ? 'gps_coords');"
        )
        self.assertTrue(
            any("[B-jsonb-ddl]" in h and "gps_coords" in h for h in check_hits),
            f"expected JSONB CHECK hit for gps_coords, got {check_hits}",
        )

    def test_catches_view_breaking_intake_meta_sequestration_and_device_meta_leak(self) -> None:
        view_hits = self._audit_with_planted(
            "CREATE VIEW spine.dedup_dashboard AS "
            "SELECT * FROM intake_meta.report_meta "
            "WHERE tenant_id = spine.current_tenant();"
        )
        self.assertTrue(
            any("[D-intake-meta-view]" in h for h in view_hits),
            f"expected intake_meta sequestration hit, got {view_hits}",
        )
        leak_hits = self._audit_with_planted(
            "ALTER TABLE spine.operators ADD COLUMN device_meta jsonb;"
        )
        self.assertTrue(
            any("[B-device-meta]" in h for h in leak_hits),
            f"expected device_meta leak hit outside intake_meta, got {leak_hits}",
        )

    def test_catches_ddl_inside_do_block_and_new_schema(self) -> None:
        do_hits = self._audit_with_planted(
            "DO $$ BEGIN "
            "ALTER TABLE spine.memberships ADD COLUMN latitude double precision; "
            "END $$;"
        )
        self.assertTrue(
            any("[B-col-name]" in h and "latitude" in h for h in do_hits),
            f"expected DO-block DDL hit, got {do_hits}",
        )
        exec_hits = self._audit_with_planted(
            "DO $$ BEGIN IF true THEN "
            "EXECUTE 'ALTER TABLE spine.memberships ADD COLUMN client_ip inet'; "
            "END IF; END $$;"
        )
        self.assertTrue(
            any("[A-col-type]" in h and "inet" in h for h in exec_hits),
            f"expected DO-block static EXECUTE hit, got {exec_hits}",
        )
        schema_hits = self._audit_with_planted(
            "CREATE SCHEMA telemetry_drop; "
            "CREATE TABLE telemetry_drop.pings (member_ref text, lat double precision);"
        )
        self.assertTrue(
            any("lat" in h for h in schema_hits),
            f"expected hit in newly created schema, got {schema_hits}",
        )

    def test_ignores_comments_and_accepts_lawful_non_location_column(self) -> None:
        """Negative control: comments mentioning forbidden words and lawful
        non-location schema additions must NOT false-fire."""
        hits = self._audit_with_planted(
            "-- Never add latitude, gps_coords point, or CREATE EXTENSION postgis.\n"
            "/* Nested /* block comment mentioning client_ip inet */ still comment */\n"
            "ALTER TABLE spine.cards ADD COLUMN escalated_flag boolean NOT NULL DEFAULT false;\n"
            "COMMENT ON COLUMN spine.cards.escalated_flag IS "
            "'not a location, never latitude or gps';\n"
        )
        self.assertEqual(
            hits, [],
            f"lawful non-location migration or comment false-fired: {hits}",
        )


# ── Layer 2: Live PostgreSQL Catalog Introspection Guard ──────────────────────

class NoPersonLocationInLiveSchema(unittest.TestCase):
    """Live PostgreSQL catalog guard over the fully migrated database.
    Closes every static-parsing blind spot (dynamic `EXECUTE`, `DO $$ ... $$`,
    expanded view columns, composite types, domains, installed extensions)."""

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
        rolled-back savepoints, proving the catalog queries catch live DDL."""
        probes = (
            (
                "latitude_double_precision",
                "ALTER TABLE spine.memberships ADD COLUMN latitude double precision",
                "[B-col-name]",
            ),
            (
                "client_ip_inet",
                "ALTER TABLE spine.memberships ADD COLUMN client_ip inet",
                "[A-col-type]",
            ),
            (
                "gps_point",
                "ALTER TABLE spine.reports ADD COLUMN gps point",
                "[A-col-type]",
            ),
            (
                "member_locations_table",
                "CREATE TABLE spine.member_locations (member_ref text, node_id text)",
                "[C-person-place]",
            ),
            (
                "location_node_id_on_memberships",
                "ALTER TABLE spine.memberships ADD COLUMN location_node_id text",
                "[C-person-place]",
            ),
            (
                "intake_meta_view",
                "CREATE VIEW spine.dedup_dashboard AS "
                "SELECT * FROM intake_meta.report_meta "
                "WHERE tenant_id = spine.current_tenant()",
                "[D-intake-meta-view]",
            ),
            (
                "dynamic_execute_in_do_block",
                "DO $$ BEGIN EXECUTE "
                "'ALTER TABLE spine.operators ADD COLUMN ' || quote_ident('Last_Seen_Location') || ' text'; "
                "END $$",
                "[B-col-name]",
            ),
        )
        try:
            with self.conn.cursor() as cur:
                for name, ddl, expected_tag in probes:
                    with self.subTest(probe=name):
                        cur.execute("SAVEPOINT loc_probe")
                        try:
                            cur.execute(ddl)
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
