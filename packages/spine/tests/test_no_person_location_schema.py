"""THE SCHEMA HOLDS NO PLACE FOR A PERSON'S LOCATION (`3_Engineering.md` §7).

Promise kept:
    "Libration is not an emergency-number replacement, a dispatch or evidence
    system, a public feed, mass notification or surveillance: it senses
    conditions, never identity — OWED: a test that the schema holds no place
    for a person's location; the scope is the founder's judgment"

This module is strictly ZERO-DATABASE (imports neither `db_util` nor `psycopg`,
so `road/suite.py --no-database` and `road/check-fast` run it automatically on
every change). Its companion live-PostgreSQL module
`packages/spine/tests/test_no_person_location_schema_live.py` imports the EXACT
SAME policy engine (`audit_schema`) and runs it against the live migrated
PostgreSQL 18 catalog so static and live guards cannot drift apart.

Four invariants enforced across ALL non-system schemas:
  (A) No spatial, geometric, coordinate, or network-tracking extensions,
      column types, domains, or range subtypes anywhere in the schema.
  (B) No person-location, GPS, coordinate, GIS, telemetry, IP, HTTP-forwarding,
      MAC-address, RFID/NFC, badge-swipe, presence, or tracking names on ANY
      table, view, column, custom type/attribute, or DDL JSONB key;
      `device_meta` is permitted ONLY on sequestered `intake_meta.report_meta`.
  (C) Strict separation between person-identifying relations/types/columns
      (including person-named tables with generic `id` PKs, single-column
      person+place names like `person_room`, and composite types) and
      campus-place / node / building / room / office / zone columns, except
      for a pinned per-column 3-table structural allowlist where any
      additional place column still fails immediately.
  (D) Sequestration of `intake_meta` from EVERY view, materialized view, and
      non-`intake_meta` function/procedure in every schema.

CEILINGS, STATED HONESTLY:
  - Free-form `text` or untyped `jsonb` columns with innocuous names (e.g.
    `spine.reports.content_text`, `spine.events.payload`) can hold arbitrary
    prose or JSON at runtime; no schema guard can prove what application code
    writes into untyped JSONB or free text. This guard bounds the SCHEMA:
    tables, columns, types, domains, ranges, extensions, views, functions,
    and DDL-level JSONB defaults/constraints.
  - Dynamically constructed SQL inside `EXECUTE format(...)` cannot be
    evaluated statically; `test_no_person_location_schema_live.py` closes that
    blind spot against the live migrated PostgreSQL catalog.
"""
from __future__ import annotations

import copy
import functools
import hashlib
import json
import pathlib
import re
import string
import unittest
from dataclasses import dataclass, field

REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO / "db" / "migrations"


# ── Shared policy definitions (imported by live-PG companion module too) ──────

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
    "geom",
    "geog",
    "wkt",
    "wkb",
    "srid",
    "wgs84",
    "easting",
    "northing",
    "gpx",
    "nmea",
    "what3words",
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
    "rssi",
    "bluetooth",
    "ble",
    "beacon",
    "beacons",
    "rfid",
    "nfc",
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
    # Unseparated compound location/coordinate/IP/MAC/tracking tokens ([P1-2])
    "latlng",
    "latlon",
    "longlat",
    "lonlat",
    "lnglat",
    "ipaddress",
    "ipaddresses",
    "macaddress",
    "macaddresses",
    "clientip",
    "remoteip",
    "sourceip",
    "senderip",
    "reporterip",
    "memberip",
    "userip",
    "deviceip",
    "originip",
    "lastip",
    "peerip",
    "forwardedip",
    "remoteaddr",
    "sourceaddr",
    "peeraddr",
    "xforwardedfor",
    "devicemac",
    "hwmac",
    "hardwaremac",
    "wifimac",
    "clientmac",
    "apmac",
    "routermac",
    "userlocation",
    "personlocation",
    "devicelocation",
    "memberlocation",
    "operatorlocation",
    "studentlocation",
    "reporterlocation",
    "actorlocation",
    "stafflocation",
    "lastlocation",
    "currentlocation",
    "userposition",
    "personposition",
    "deviceposition",
    "memberposition",
    "homeaddress",
    "streetaddress",
    "gpscoord",
    "gpscoords",
    "gpsfix",
    "gpslat",
    "gpslon",
    "gpslng",
    "gpslocation",
    "gpspoint",
    "gpsdata",
    "geocoordinate",
    "geocoordinates",
    "geoip",
    "geocode",
    "celltower",
    "cellsite",
    "rfidtag",
    "nfcuid",
    "badgereader",
    "cardreader",
    "badgeswipe",
    "cardswipe",
    "doorswipe",
    "swipelog",
    "accesslog",
    "movementlog",
    "presencelog",
    "lastseen",
    "lastknown",
    "pindrop",
    "pluscode",
    "postalcode",
    "deviceid",
    "devicefingerprint",
    "clientagent",
    "browseragent",
    "homelocation",
    "badgetap",
    "dooraccess",
    "coord2d",
    "coord3d",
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
    ("remote", "addr"),
    ("source", "addr"),
    ("peer", "addr"),
    ("client", "host"),
    ("x", "forwarded", "for"),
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
    ("ap", "mac"),
    ("router", "mac"),
    ("cell", "tower"),
    ("cell", "site"),
    ("cell", "sector"),
    ("tower", "id"),
    ("rfid", "tag"),
    ("nfc", "uid"),
    ("badge", "reader"),
    ("card", "reader"),
    ("access", "log"),
    ("movement", "log"),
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
    ("h3", "cell"),
    ("s2", "cell"),
    ("plus", "code"),
    ("postal", "code"),
    ("zip", "code"),
    ("home", "address"),
    ("x", "coord"),
    ("y", "coord"),
    ("z", "coord"),
    ("gps", "fix"),
    ("pin", "drop"),
})

#: `device_meta` is sequestered to `intake_meta.report_meta` ONLY (short clock,
#: no person column, never joined into views — 0004_intake_and_cures.sql).
SEQUESTERED_DEVICE_META_TABLE: tuple[str, str] = ("intake_meta", "report_meta")

#: Person-identifying role nouns used in columns (`member_ref`, `person_room`)
#: and relation/type names (`students`, `operators`).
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
    "patient",
    "caller",
    "requester",
    "appellant",
    "claimant",
    "individual",
    "human",
    "employee",
    "account",
    "profile",
    "badge",
    "identity",
    "principal",
    "subject",
    "netid",
    "victim",
    "responder",
    "visitor",
    "guest",
})

#: Singular + plural person nouns for relation/type names (e.g. `spine.students`
#: with generic `id` PK + `building_id`) and single-column person+place names.
_PERSON_TABLE_NOUNS: frozenset[str] = _PERSON_ROLE_NOUNS | frozenset({
    "members",
    "reporters",
    "senders",
    "recipients",
    "persons",
    "people",
    "actors",
    "operators",
    "approvers",
    "assignees",
    "owners",
    "ratifiers",
    "revokers",
    "holders",
    "witnesses",
    "seats",
    "contacts",
    "users",
    "students",
    "residents",
    "patients",
    "callers",
    "requesters",
    "appellants",
    "claimants",
    "individuals",
    "humans",
    "employees",
    "accounts",
    "profiles",
    "badges",
    "identities",
    "principals",
    "subjects",
    "netids",
    "victims",
    "responders",
    "visitors",
    "guests",
})

_PERSON_ID_SUFFIXES: frozenset[str] = frozenset({
    "ref",
    "refs",
    "id",
    "ids",
    "fk",
    "fks",
    "identifier",
    "identifiers",
    "uuid",
    "uuids",
    "uid",
    "uids",
    "sub",
    "key",
    "keys",
    "hash",
    "code",
    "codes",
    "token",
    "handle",
    "handles",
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
    "netid",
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

#: Tokens marking a campus-place, building, room, office, lab, node, zone, or
#: spatial column for the person-plus-place separation check (Invariant C).
_PLACE_TOKENS: frozenset[str] = frozenset({
    "node",
    "nodes",
    "zone",
    "zones",
    "building",
    "buildings",
    "bldg",
    "room",
    "rooms",
    "office",
    "offices",
    "classroom",
    "classrooms",
    "lab",
    "labs",
    "locker",
    "lockers",
    "cubicle",
    "cubicles",
    "lobby",
    "garage",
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
    "desks",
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
    ("spine", "serious_event_modes"): (
        frozenset({"scope_zone"}),
        "Append-only per-tenant notify-channel serious-event mode episode "
        "ledger (0154, §7 line 242): `scope_zone` scopes campus-wide/zone "
        "notify posture (NULL = campus-wide) alongside authorizing staff "
        "approver seat handles (`activated_by`, `ended_by`), never tracking "
        "a person's physical location.",
    ),
}

#: Exact pinned trigger routines permitted to inspect staff-seat authority
#: tables (`operator_roles`, `operators`, `serious_event_modes`) together.
#: Maps `(schema, routine_name)` -> `(arg_sig, target_table, allowed_relations, rationale)`.
#: Must return `trigger` (cannot be called from SQL/views), may only be attached
#: to `target_table`, and fails closed if any other relation is referenced.
ALLOWED_AUTHORITY_TRIGGER_ROUTINES: dict[
    tuple[str, str], tuple[str, tuple[str, str], frozenset[tuple[str, str]], str]
] = {
    ("spine", "operator_roles_shield_enclosure"): (
        "()",
        ("spine", "operator_roles"),
        frozenset({
            ("spine", "operator_roles"),
            ("spine", "tenants"),
        }),
        "Shield-seat enclosure guard trigger on spine.operator_roles (0137, "
        "Ruling 140): reads only `spine.tenants.synthetic` to refuse "
        "non-synthetic shield seats and never returns or copies rows.",
    ),
    ("spine", "a_serious_event_mode_is_kept"): (
        "()",
        ("spine", "serious_event_modes"),
        frozenset({
            ("spine", "operator_roles"),
            ("spine", "operators"),
            ("spine", "serious_event_modes"),
        }),
        "Immutability and approver-authority guard trigger on "
        "spine.serious_event_modes (0154, §7 line 242): checks active campus "
        "approver authority for `scope_zone` (Ruling 140 excludes shield seats) "
        "and never returns or copies rows.",
    ),
}


#: Exact landed ontology provenance foreign keys from place tables to
#: `spine.derivation_rules` (where `ratified_by` is a governance ratification
#: stamp, never a person-location record). Every other FK from ANY place table
#: to ANY person-bearing table (including `spine.memberships` or any table with
#: a person column like `member_ref`) fails closed with `[C-person-place-fk]`.
ALLOWED_PLACE_GOVERNANCE_FKS: dict[tuple[str, str, str, str, str], tuple[frozenset[str], str]] = {
    (
        "spine",
        "graph_nodes",
        "graph_nodes_derivation_fk",
        "spine",
        "derivation_rules",
    ): (
        frozenset({"ratified_by"}),
        "Ontology derivation-rule provenance FK (derivation_rules.ratified_by is a governance ratification stamp, not a person record).",
    ),
    (
        "spine",
        "graph_edges",
        "graph_edges_derivation_fk",
        "spine",
        "derivation_rules",
    ): (
        frozenset({"ratified_by"}),
        "Ontology derivation-rule provenance FK (derivation_rules.ratified_by is a governance ratification stamp, not a person record).",
    ),
}

#: Exact landed ontology governance tables whose ONLY person-like column is a
#: governance ratification stamp (`ratified_by`), never a person record. Used
#: solely so transitive FK reachability from place tables (`graph_nodes` ->
#: `releases`, `graph_edges` -> `graph_nodes` -> `releases`/`derivation_rules`)
#: does not false-positive while STILL failing closed if any real person column
#: (e.g. `member_ref`) is ever added to those tables.
ALLOWED_GOVERNANCE_STAMP_TABLES: dict[tuple[str, str], tuple[frozenset[str], str]] = {
    ("spine", "derivation_rules"): (
        frozenset({"ratified_by"}),
        "Ontology derivation-rule governance table (`ratified_by` is a ratification stamp, not a person record).",
    ),
    ("spine", "releases"): (
        frozenset({"ratified_by"}),
        "Ontology release governance table (`ratified_by` is a ratification stamp, not a person record).",
    ),
}


#: Exact landed migrations permitted to use dynamic `EXECUTE` inside a `DO`
#: block (all other dynamic `EXECUTE` statements fail closed in static analysis
#: so dynamically assembled DDL cannot slip past Layer 1).
ALLOWED_DYNAMIC_EXECUTE_DO_MIGRATIONS: frozenset[str] = frozenset({
    "0034_the_type_gate_survives_replica_mode.sql",
    "0109_a_stated_line_may_not_reverse_itself.sql",
})


def canonical_body_sha256(body_text: str) -> str:
    """Whitespace-normalized SHA-256 of a routine body for exact allowlist pinning."""
    return hashlib.sha256(" ".join(body_text.split()).encode("utf-8")).hexdigest()


#: Exact pinned live-catalog allowlist for the ONLY routine permitted to use
#: dynamic `EXECUTE`: `(schema, proname, identity_args, return_type, canonical_body_sha256)`.
#: Any overload (e.g. `spine.harden_graph_ri(integer)`) or modified body fails closed.
ALLOWED_DYNAMIC_EXECUTE_LIVE_PIN: tuple[str, str, str, str, str] = (
    "spine",
    "harden_graph_ri",
    "",
    "void",
    "36d43b0e5ab12bcb2b850da5a01df3ab90b0a3fd367cf7c5dceda9f7ac7582f7",
)

#: Exact landed `(migration_filename, schema, func_name, arg_sig, return_type)`
#: -> canonical body SHA-256 pins for static migration replay of `spine.harden_graph_ri()`.
ALLOWED_DYNAMIC_EXECUTE_STATIC_PINS: dict[tuple[str, str, str, str, str], str] = {
    ("0035_the_ri_hardening_becomes_a_law.sql", "spine", "harden_graph_ri", "()", "void"): (
        "bf049be72655130dcf5d5834fc5811c2e559f5251085b3443a6aa6eff62b64a3"
    ),
    ("0046_the_hardening_stops_naming_its_tables.sql", "spine", "harden_graph_ri", "()", "void"): (
        "d11d6ffa6d9942a3d0271bdfaf76c0a9acccde1bdab42fa9524d1ef9abc7c926"
    ),
    ("0047_the_hardening_stops_naming_its_schema.sql", "spine", "harden_graph_ri", "()", "void"): (
        "ef8dcaf423631d24fab7d52fdd8ac0ba32539f464a4e7be27ed4527b35792501"
    ),
    ("0129_the_hardener_names_its_catalogs.sql", "spine", "harden_graph_ri", "()", "void"): (
        "7a09886ec60307e9e8f7ede6e51dff500d890ee78af1c7732bfa6b498183e98f"
    ),
    ("0135_the_hardener_rechecks_each_pending_trigger.sql", "spine", "harden_graph_ri", "()", "void"): (
        "36d43b0e5ab12bcb2b850da5a01df3ab90b0a3fd367cf7c5dceda9f7ac7582f7"
    ),
}


#: Exact landed `(schema, routine_name)` -> pinned canonical body SHA-256 hashes
#: for the 8 already-landed safe routines in `db/migrations/` that legitimately
#: use dynamic JSONB key/column-list subtraction (`to_jsonb(NEW) - mutable`,
#: `eh_progress_shape`, `eh_canonical`, `eh_keys`, etc.). Every other routine
#: (and any modified version of these 8) is audited closed-positive with ZERO
#: `only_func_calls=True` blind spot ([P0-6b]).
ALLOWED_DYNAMIC_JSONB_ROUTINE_SHAS: dict[tuple[str, str], frozenset[str]] = {
    ("spine", "delivery_moves_are_lawful"): frozenset({
        "5e20d13545e40a720ec24ce2ad11c12a9f1b7f19408e54c888826d9616f8c733",
        "12b67a95122633082e224f77de35eb3299156d5c01566d86fe5d7140759819b2",
        "884c08d85b3145bf99310133c22f8f4a1fe5e7541aed4afbeddd2dc069cec7c7",
        "2cc90b2ec2cf5b5f4a8ed3d5eccd3eafa256731c1d5bb373ee6d0a64a8a643f6",
        "6447eddfd62c5a67bfd0feef96e59f6ad4d0a43a368f1a1c5e98d83a96448593",
        "ca127df5a15927ef1b913eb0c907b008036cdb3cb47dfdb745bb004af8b994fa",
        "afad1553912cb6b824fa8ab3f98f0c40b280dd23cc29c0af5474b49ce7773883",
        "df53e844a2449af8a2ff4a1dad3e979c35fef61cf9ad033db3d7ae3ef8a5c636",
        "9cefa4722d77f964eda97a32044e6aeef1ad1a1c86b9d6f66de932fa3af00e9b",
        "ffdf08a1a09ab77ecf83f191c2658c38c2d71220eb602c4cc18d463ed9eb78e1",
        "daeff076b5878273ef7f0d3cf471b1cf7aae7953cee19765fee4df39b3cc89c8",
    }),
    ("spine", "eh_attempt_guard"): frozenset({
        "f72ff3112b123f5b9ad26517852d82748f3773a723fb646a703a93004111f96e",
    }),
    ("spine", "eh_canonical"): frozenset({
        "69605d89600bda9476cfacdd38766b4e13d4aed80d8fea2a30a640bcbea58bfc",
    }),
    ("spine", "eh_episode_guard"): frozenset({
        "7d5be4965afe716a6f74324b104fa03b495f2d61af772fe5663f8e110eb883f2",
        "3c97e7eef96e8fd7b1c5bf43a3af8c8509d1d3467a0ef1b45e24cf38dfff342d",
    }),
    ("spine", "eh_keys"): frozenset({
        "0034c3499b8db03db1433e795d63cb997286146607499e65f099491d23538b6a",
    }),
    ("spine", "eh_outbox_guard"): frozenset({
        "0e4b3999d95fcd52626cd4e0a6af9ef7d618df183e20fc834a46826eca4dcece",
    }),
    ("spine", "eh_progress_shape"): frozenset({
        "f682965cd94bfd2c5dc5a10eb11a137ec542e1c0595e5411b9cd1848c90284de",
    }),
    ("spine", "eh_validate_capture"): frozenset({
        "38c4ecad8a2176f2908f99a4ef1a6c5774d3f08a9dc83582402be4c39553ca29",
    }),
}


def _quote_sql_ident(name: str) -> str:
    """Losslessly double-quote a PostgreSQL identifier so names containing `.`,
    `(`, `)`, `[`, `]`, whitespace, quotes, or mixed case round-trip cleanly."""
    return '"' + name.replace('"', '""') + '"'


def _format_qual_type_ref(schema: str, typname: str) -> str:
    """Serialize a `(schema, typname)` pair losslessly using PostgreSQL
    double-quoted identifier syntax ([P0-3])."""
    return f"{_quote_sql_ident(schema)}.{_quote_sql_ident(typname)}"


@functools.lru_cache(maxsize=8192)
def split_ident_tokens(name: str) -> tuple[str, ...]:
    """Split a snake_case or camelCase/PascalCase SQL identifier into lowercase
    word tokens so `Last_Seen_Location`, `clientIp`, and `gps_coords` are all
    seen uniformly without substring false positives like `escalated_at`."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", s)
    return tuple(p.lower() for p in re.split(r"[^A-Za-z0-9]+", s) if p)


def _strip_trailing_digits(tok: str) -> str:
    """Strip trailing ASCII digits (`latitude1` -> `latitude`, `ip1` -> `ip`)
    while preserving pure-digit tokens."""
    stripped = tok.rstrip(string.digits)
    return stripped if stripped else tok


def _token_variants(name: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return both raw lowercase tokens (preserving `wgs84`, `ipv4`, `h3`, `s2`)
    and trailing-digit-stripped tokens (catching `latitude1`, `gps1`, `ip1`)."""
    raw = split_ident_tokens(name)
    stripped = tuple(_strip_trailing_digits(t) for t in raw)
    return raw, stripped


def normalize_type_name(raw_type: str) -> str:
    """Reduce a SQL or PostgreSQL catalog type spelling (`public.geometry(Point,
    4326)`, `pg_catalog.point[3]`, `inet ARRAY`, `point ARRAY[2]`, `_inet`,
    `spine."a.b"`, `spine."a(1)"`) to its lowercase base type name without
    splitting inside double-quoted identifiers ([P0-3])."""
    _sc, base = _parse_type_ref(raw_type)
    s = base.strip().lower()
    # PostgreSQL internal array type names begin with `_` (e.g. `_point`)
    if s.startswith("_") and len(s) > 1 and s[1:] in FORBIDDEN_TYPES:
        s = s[1:]
    return s


@functools.lru_cache(maxsize=8192)
def check_forbidden_name(name: str) -> str | None:
    """Return a human-readable violation reason if `name` carries a forbidden
    location/GPS/GIS/tracking/IP/MAC/RFID/telemetry token or phrase, else None."""
    raw, stripped = _token_variants(name)
    for toks in (raw, stripped):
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


@functools.lru_cache(maxsize=8192)
def is_device_meta_name(name: str) -> bool:
    """True when a column, composite attribute, or JSONB key names `device_meta`
    (including prefixed/suffixed/concatenated forms like `raw_device_meta`,
    `devicemeta`, `device_metadata`, `device_meta1`)."""
    raw, stripped = _token_variants(name)
    for toks in (raw, stripped):
        for t in toks:
            if t in ("devicemeta", "devicemetadata"):
                return True
        for i in range(len(toks) - 1):
            if toks[i] == "device" and toks[i + 1] in ("meta", "metadata"):
                return True
    return False


def is_person_column(name: str) -> bool:
    """True when a column carries a person, member, reporter, operator, seat,
    or contact endpoint identity — including plural array columns (`members`,
    `students`, `operators`) while excluding aggregate counts and slot indices."""
    low = name.lower()
    if low in _EXACT_PERSON_COLUMNS:
        return True
    raw, stripped = _token_variants(name)
    for toks in (raw, stripped):
        if not toks:
            continue
        # `opened_by`, `answered_by`, `resolved_by`, `ratified_by`, etc.
        if len(toks) >= 2 and toks[-1] == "by":
            return True
        # Exclude non-identifying counters/indices/types (`recipient_count`,
        # `contact_index`, `actor_type`, `subject_kind`).
        if toks[-1] in {"count", "index", "kind", "type"}:
            return False
        # Bare, plural, or adjective-prefixed person role nouns (`student`,
        # `members`, `students`, `operators`, `victim`, `responder`, `staff`)
        if toks[-1] in _PERSON_TABLE_NOUNS:
            return True
        if toks[-1] in _PERSON_ID_SUFFIXES and any(t in _PERSON_TABLE_NOUNS for t in toks[:-1]):
            return True
    return False


def is_place_column(name: str) -> bool:
    """True when a column names a campus place, building, room, office, lab,
    floor, zone, graph node, or spatial/entity reference."""
    if name.lower() in _EXACT_PLACE_POINTER_COLUMNS:
        return True
    raw, stripped = _token_variants(name)
    return any(t in _PLACE_TOKENS for t in raw) or any(t in _PLACE_TOKENS for t in stripped)


def is_single_column_person_and_place(name: str) -> bool:
    """True when ONE column name encodes BOTH a person noun and a place noun
    (e.g. `person_room`, `member_building`, `student_dorm`)."""
    raw, stripped = _token_variants(name)
    toks = set(raw) | set(stripped)
    return bool(toks & _PERSON_TABLE_NOUNS) and bool(toks & _PLACE_TOKENS)


def is_person_named_relation(name: str) -> bool:
    """True when a table, view, or composite type's own name carries a person
    noun (e.g. `students`, `operators`, `residents`)."""
    raw, stripped = _token_variants(name)
    toks = set(raw) | set(stripped)
    return bool(toks & _PERSON_TABLE_NOUNS)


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


def _parse_pg_text_array_literal(raw: str) -> list[str]:
    """Parse a PostgreSQL text-array literal like `'{gps,latitude}'` or
    `'{"gps","last_seen"}'` into element strings."""
    s = raw.strip()
    if not (s.startswith("{") and s.endswith("}")):
        return []
    inner = s[1:-1]
    out: list[str] = []
    cur: list[str] = []
    in_quote = False
    i = 0
    while i < len(inner):
        c = inner[i]
        if in_quote:
            if c == "\\" and i + 1 < len(inner):
                cur.append(inner[i + 1])
                i += 2
            elif c == '"':
                in_quote = False
                i += 1
            else:
                cur.append(c)
                i += 1
        else:
            if c == '"':
                in_quote = True
                i += 1
            elif c == ",":
                item = "".join(cur).strip()
                if item:
                    out.append(item)
                cur = []
                i += 1
            else:
                cur.append(c)
                i += 1
    item = "".join(cur).strip()
    if item:
        out.append(item)
    return out


def _consume_cast_type_tail(toks: list[tuple[str, str]], start_idx: int) -> int:
    """Given `toks[start_idx] == ('op', '::')`, advance past a full PostgreSQL
    type name (`[schema.]type[(mod)][[]]`, including multi-word types like
    `character varying(64)`, `double precision`, `timestamp with time zone`)."""
    n = len(toks)
    j = start_idx + 1
    if j >= n or toks[j][0] not in ("ident", "qident"):
        return start_idx
    if j + 2 < n and toks[j + 1] == ("punct", ".") and toks[j + 2][0] in ("ident", "qident"):
        j += 3
    else:
        u0 = _tok_upper(toks[j])
        j += 1
        if u0 == "CHARACTER" and j < n and _tok_upper(toks[j]) == "VARYING":
            j += 1
        elif u0 == "DOUBLE" and j < n and _tok_upper(toks[j]) == "PRECISION":
            j += 1
        elif u0 == "BIT" and j < n and _tok_upper(toks[j]) == "VARYING":
            j += 1
        elif u0 in ("TIME", "TIMESTAMP") and j + 2 < n and _tok_upper(toks[j]) in ("WITH", "WITHOUT") and _tok_upper(toks[j + 1]) == "TIME" and _tok_upper(toks[j + 2]) == "ZONE":
            j += 3
        elif u0 == "NATIONAL" and j < n and _tok_upper(toks[j]) in ("CHARACTER", "CHAR"):
            j += 1
            if j < n and _tok_upper(toks[j]) == "VARYING":
                j += 1
    if j < n and toks[j] == ("punct", "("):
        j = _skip_parens(toks, j)
    if j < n and _tok_upper(toks[j]) == "ARRAY":
        j += 1
    while j + 1 < n and toks[j] == ("punct", "["):
        k = j + 1
        while k < n and toks[k][0] == "number":
            k += 1
        if k < n and toks[k] == ("punct", "]"):
            j = k + 1
        else:
            break
    return j


def _extract_rhs_operand_with_end(
    toks: list[tuple[str, str]],
    start_idx: int,
    *,
    allow_concat: bool = False,
) -> tuple[list[tuple[str, str]], int]:
    """Extract a complete single SQL primary/cast operand starting at
    `toks[start_idx]`, handling `(...)`, `CAST(...)`, `CASE ... END`,
    `ARRAY[...]`, function calls, qualified identifiers, and trailing `::type`
    casts. When `allow_concat=True`, also consumes chained `|| <operand>`."""
    n = len(toks)
    if start_idx >= n:
        return [], start_idx

    def _consume_one(pos: int) -> int:
        j = pos
        if j < n and toks[j] in (("op", "+"), ("op", "-")):
            j += 1
        if j >= n:
            return j
        if toks[j] == ("punct", "("):
            j = _skip_parens(toks, j)
        elif _tok_upper(toks[j]) == "CASE":
            cdepth = 1
            pdepth = 0
            j += 1
            while j < n and cdepth > 0:
                if toks[j] == ("punct", "("):
                    pdepth += 1
                elif toks[j] == ("punct", ")"):
                    pdepth = max(0, pdepth - 1)
                elif pdepth == 0:
                    uj = _tok_upper(toks[j])
                    if uj == "CASE":
                        cdepth += 1
                    elif uj == "END":
                        cdepth -= 1
                j += 1
        elif _tok_upper(toks[j]) == "ARRAY" and j + 1 < n and toks[j + 1] == ("punct", "["):
            d = 1
            j += 2
            while j < n and d > 0:
                if toks[j] == ("punct", "["):
                    d += 1
                elif toks[j] == ("punct", "]"):
                    d -= 1
                j += 1
        elif toks[j][0] in ("ident", "qident"):
            j += 1
            while j + 1 < n and toks[j] == ("punct", ".") and toks[j + 1][0] in ("ident", "qident"):
                j += 2
            if j < n and toks[j] == ("punct", "("):
                j = _skip_parens(toks, j)
            elif j < n and toks[j] == ("punct", "["):
                d = 1
                j += 1
                while j < n and d > 0:
                    if toks[j] == ("punct", "["):
                        d += 1
                    elif toks[j] == ("punct", "]"):
                        d -= 1
                    j += 1
        else:
            j += 1
        while j < n:
            if toks[j] == ("op", "::"):
                nxt_j = _consume_cast_type_tail(toks, j)
                if nxt_j > j:
                    j = nxt_j
                    continue
            if toks[j] == ("punct", "["):
                d = 1
                j += 1
                while j < n and d > 0:
                    if toks[j] == ("punct", "["):
                        d += 1
                    elif toks[j] == ("punct", "]"):
                        d -= 1
                    j += 1
                continue
            break
        return j

    end = _consume_one(start_idx)
    if allow_concat:
        while end < n and toks[end] == ("op", "||"):
            nxt = _consume_one(end + 1)
            if nxt <= end + 1:
                break
            end = nxt
    return toks[start_idx:end], end


def _truncate_sql_string(s: str, spec: tuple[str, int]) -> str:
    """Apply a PostgreSQL character-count (`varchar(N)`/`char(N)`) or
    UTF-8 byte-count (`name`, 63 bytes) cast truncation ([P0-1], [P1-1])."""
    mode, lim = spec
    if mode == "bytes":
        return s.encode("utf-8")[:lim].decode("utf-8", errors="ignore")
    return s[:lim]


def _parse_string_cast_length(
    type_toks: list[tuple[str, str]],
) -> tuple[bool, tuple[str, int] | None]:
    """Inspect a SQL cast target (after `::` or `AS` in `CAST(...)`).
    Returns `(ok, trunc_spec)`:
    - `(True, ('chars', N))` when the target truncates a string to static
      character length `N >= 0` (`varchar(N)`, `character varying(N)`,
      `char(N)`, `bpchar(N)`, or bare `char`/`character`/`nchar` -> 1).
    - `(True, ('bytes', 63))` for PostgreSQL `name` (63-byte UTF-8 truncation).
    - `(True, None)` for non-truncating scalar cast targets (`text`, `varchar`,
      `bpchar`, `jsonb`, `jsonpath`, etc.).
    - `(False, None)` when a length modifier `(...)` is non-static / invalid or
      the target is an array type (`[]`), so callers REFUSE to unwrap and fail
      closed ([P0-1], [P1-1])."""
    if not type_toks:
        return False, None
    if any(t == ("punct", "[") for t in type_toks):
        return False, None
    j = 0
    n = len(type_toks)
    if j + 2 < n and type_toks[j][0] in ("ident", "qident") and type_toks[j + 1] == ("punct", "."):
        j += 2
    if j >= n or type_toks[j][0] not in ("ident", "qident"):
        return False, None
    tn = (_tok_name(type_toks[j]) or "").lower()
    j += 1
    is_varying = False
    if tn == "national" and j < n and type_toks[j][0] in ("ident", "qident"):
        tn = (_tok_name(type_toks[j]) or "").lower()
        j += 1
    if tn in ("character", "char", "nchar") and j < n and _tok_upper(type_toks[j]) == "VARYING":
        is_varying = True
        j += 1
    is_char_family = tn in ("varchar", "char", "bpchar", "character", "nchar")
    if j < n and type_toks[j] == ("punct", "("):
        end_p = _skip_parens(type_toks, j)
        len_inner = type_toks[j + 1:end_p - 1]
        if end_p != n:
            return False, None
        if not is_char_family:
            return False, None
        n_len = _extract_static_int_expr(len_inner)
        if n_len is None or n_len < 0:
            return False, None
        return True, ("chars", n_len)
    if j < n:
        # Allow multi-word non-string types like `double precision` / `time with time zone`
        if any(t == ("punct", "(") for t in type_toks[j:]):
            return False, None
        return True, None
    # PostgreSQL `name` truncates to 63 UTF-8 bytes (NAMEDATALEN - 1, [P1-1])
    if tn == "name":
        return True, ("bytes", 63)
    # PostgreSQL bare `char` / `character` / `nchar` (without VARYING or `(N)`) has length 1
    if tn in ("char", "character", "nchar") and not is_varying:
        return True, ("chars", 1)
    return True, None


def _unwrap_static_string_toks(expr_toks: list[tuple[str, str]]) -> str | None:
    """Unwrap outer `(...)`, `CAST(... AS <type>)`, and trailing `::type` casts
    on `expr_toks` without folding, honouring length-truncating character/name
    casts in inner-to-outer order and failing closed on non-static length
    modifiers ([P0-1], [P1-1])."""
    toks = list(expr_toks)
    trunc_limits: list[tuple[str, int]] = []
    while toks:
        if len(toks) >= 2 and toks[0] == ("punct", "(") and _skip_parens(toks, 0) == len(toks):
            toks = toks[1:-1]
            continue
        if (
            len(toks) >= 4
            and _tok_upper(toks[0]) == "CAST"
            and toks[1] == ("punct", "(")
            and _skip_parens(toks, 1) == len(toks)
        ):
            inner = toks[2:-1]
            d = 0
            as_pos = -1
            for j, t in enumerate(inner):
                if t == ("punct", "("):
                    d += 1
                elif t == ("punct", ")"):
                    d = max(0, d - 1)
                elif d == 0 and _tok_upper(t) == "AS":
                    as_pos = j
                    break
            if as_pos > 0:
                ok_c, trunc_spec = _parse_string_cast_length(inner[as_pos + 1:])
                if not ok_c:
                    return None
                if trunc_spec is not None:
                    trunc_limits.append(trunc_spec)
                toks = inner[:as_pos]
                continue
        # Strip trailing top-level `::type` cast only if the cast consumes to end of `toks`
        d = b = 0
        last_cast = -1
        for j, t in enumerate(toks):
            if t == ("punct", "("):
                d += 1
            elif t == ("punct", ")"):
                d = max(0, d - 1)
            elif t == ("punct", "["):
                b += 1
            elif t == ("punct", "]"):
                b = max(0, b - 1)
            elif d == 0 and b == 0 and t == ("op", "::"):
                last_cast = j
        if last_cast > 0 and _consume_cast_type_tail(toks, last_cast) == len(toks):
            ok_c, trunc_spec = _parse_string_cast_length(toks[last_cast + 1:])
            if not ok_c:
                return None
            if trunc_spec is not None:
                trunc_limits.append(trunc_spec)
            toks = toks[:last_cast]
            continue
        break
    if len(toks) == 1 and toks[0][0] in ("string", "dollar_str"):
        sval = toks[0][1]
        for spec in reversed(trunc_limits):
            sval = _truncate_sql_string(sval, spec)
        return sval
    return None


def _eval_static_string_expr(expr_toks: list[tuple[str, str]]) -> str | None:
    """Whole-expression static-string verifier: folds pure constant string
    concatenations and foldable functions, strips ONLY whole-expression outer
    parentheses, `CAST(... AS <type>)`, and trailing `::type` casts (honouring
    length-truncating casts like `varchar(N)`/`char(N)`), and returns the
    string value ONLY iff no non-literal tokens or trailing operators remain.
    Returns None (DYNAMIC -> fail closed) on any trailing `|| p`, function
    call, identifier, `CASE`, non-static cast length, or mixed expression ([P0-1])."""
    if not expr_toks:
        return None
    toks = _fold_static_string_exprs(expr_toks)
    return _unwrap_static_string_toks(toks)


def _eval_static_string_operand_at(
    toks: list[tuple[str, str]],
    start_idx: int,
    *,
    allow_concat: bool = False,
) -> tuple[str | None, int]:
    """Consume the complete SQL operand at `start_idx` and verify it evaluates
    as a WHOLE expression to a single static string literal."""
    op_toks, end_idx = _extract_rhs_operand_with_end(
        toks, start_idx, allow_concat=allow_concat
    )
    if not op_toks:
        return None, start_idx
    return _eval_static_string_expr(op_toks), end_idx


def _strip_trailing_as_alias(expr_toks: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Strip a trailing top-level `AS <alias>` from a SQL projection or
    `PASSING <expr> AS <var>` item."""
    d = 0
    for idx, tk in enumerate(expr_toks):
        if tk == ("punct", "("):
            d += 1
        elif tk == ("punct", ")"):
            d = max(0, d - 1)
        elif d == 0 and _tok_upper(tk) == "AS" and idx > 0:
            return expr_toks[:idx]
    return expr_toks


_SQL_JSON_CLAUSE_STOP: frozenset[str] = frozenset({
    "PASSING", "RETURNING", "COLUMNS", "ON", "DEFAULT", "ERROR", "EMPTY",
    "TRUE", "FALSE", "UNKNOWN", "WITH", "WITHOUT", "KEEP", "OMIT", "FORMAT",
    "WRAPPER", "QUOTES",
})


def _slice_before_sql_json_clause(expr_toks: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Slice a SQL/JSON path argument before top-level clause keywords
    (`PASSING`, `RETURNING`, `COLUMNS`, `ON`, etc.)."""
    d = 0
    for idx, tk in enumerate(expr_toks):
        if tk == ("punct", "("):
            d += 1
        elif tk == ("punct", ")"):
            d = max(0, d - 1)
        elif d == 0 and _tok_upper(tk) in _SQL_JSON_CLAUSE_STOP:
            return expr_toks[:idx]
    return expr_toks


def _unwrap_whole_expr_wrappers(
    expr_toks: list[tuple[str, str]],
) -> list[tuple[str, str]]:
    """Strip ONLY whole-expression outer parentheses, `CAST(... AS <type>)`,
    and trailing `::type` casts from `expr_toks`."""
    toks = list(expr_toks)
    while toks:
        if len(toks) >= 2 and toks[0] == ("punct", "(") and _skip_parens(toks, 0) == len(toks):
            toks = toks[1:-1]
            continue
        if (
            len(toks) >= 4
            and _tok_upper(toks[0]) == "CAST"
            and toks[1] == ("punct", "(")
            and _skip_parens(toks, 1) == len(toks)
        ):
            inner = toks[2:-1]
            d = 0
            as_pos = -1
            for j, t in enumerate(inner):
                if t == ("punct", "("):
                    d += 1
                elif t == ("punct", ")"):
                    d = max(0, d - 1)
                elif d == 0 and _tok_upper(t) == "AS":
                    as_pos = j
                    break
            if as_pos > 0:
                toks = inner[:as_pos]
                continue
        d = b = 0
        last_cast = -1
        for j, t in enumerate(toks):
            if t == ("punct", "("):
                d += 1
            elif t == ("punct", ")"):
                d = max(0, d - 1)
            elif t == ("punct", "["):
                b += 1
            elif t == ("punct", "]"):
                b = max(0, b - 1)
            elif d == 0 and b == 0 and t == ("op", "::"):
                last_cast = j
        if last_cast > 0 and _consume_cast_type_tail(toks, last_cast) == len(toks):
            toks = toks[:last_cast]
            continue
        break
    return toks


def _collect_array_string_elements(
    toks: list[tuple[str, str]], start_idx: int
) -> tuple[list[str], int]:
    """Extract string elements from `ARRAY[...]` (including nested `ARRAY[...]`
    and parenthesized/`CAST(...)` items) or a text-array literal starting at
    `start_idx`. Returns `(elements, next_index)`."""
    op_toks, end_idx = _extract_rhs_operand_with_end(toks, start_idx)
    if not op_toks:
        return [], start_idx
    unwrapped = _unwrap_whole_expr_wrappers(_fold_static_string_exprs(op_toks))
    if not unwrapped:
        return [], end_idx
    if len(unwrapped) == 1 and unwrapped[0][0] in ("string", "dollar_str"):
        return _parse_pg_text_array_literal(unwrapped[0][1]), end_idx
    if (
        _tok_upper(unwrapped[0]) == "ARRAY"
        and len(unwrapped) >= 3
        and unwrapped[1] == ("punct", "[")
        and unwrapped[-1] == ("punct", "]")
    ):
        inner = unwrapped[2:-1]
        elems: list[str] = []
        for part in _split_top_level_commas(inner):
            if not part:
                continue
            sval = _eval_static_string_expr(part)
            if sval is not None:
                elems.append(sval)
            else:
                nested, _ = _collect_array_string_elements(part, 0)
                elems.extend(nested)
        return elems, end_idx
    return [], start_idx


def _is_all_static_array_expr(expr_toks: list[tuple[str, str]]) -> bool:
    """True iff the ENTIRE `expr_toks` is a static text-array literal OR an
    `ARRAY[...]` whose EVERY element is a static string literal (or nested
    all-static `ARRAY[...]`). Rejects mixed arrays (`ARRAY['safe', k]`) AND
    array concatenations (`ARRAY['safe'] || ARRAY[k]`) ([P0-1c], [P0-6b/d])."""
    if not expr_toks:
        return False
    toks = _unwrap_whole_expr_wrappers(_fold_static_string_exprs(expr_toks))
    if not toks:
        return False
    if len(toks) == 1 and toks[0][0] in ("string", "dollar_str"):
        return bool(_parse_pg_text_array_literal(toks[0][1]))
    if (
        _tok_upper(toks[0]) == "ARRAY"
        and len(toks) >= 3
        and toks[1] == ("punct", "[")
    ):
        depth = 1
        j = 2
        while j < len(toks) and depth > 0:
            if toks[j] == ("punct", "["):
                depth += 1
            elif toks[j] == ("punct", "]"):
                depth -= 1
            j += 1
        if j != len(toks):
            return False
        parts = [p for p in _split_top_level_commas(toks[2:-1]) if p]
        if not parts:
            return False
        for part in parts:
            if _eval_static_string_expr(part) is None and not _is_all_static_array_expr(part):
                return False
        return True
    return False


def _is_all_static_array(toks: list[tuple[str, str]], start_idx: int) -> bool:
    """Whole-operand static array check starting at `toks[start_idx]`."""
    op_toks, _ = _extract_rhs_operand_with_end(toks, start_idx)
    return _is_all_static_array_expr(op_toks)


def _is_static_scalar_literal(expr_toks: list[tuple[str, str]]) -> bool:
    """True when `expr_toks` is a static string, numeric, boolean, or NULL
    literal (optionally parenthesized or cast `::type`)."""
    if not expr_toks:
        return False
    if _eval_static_string_expr(expr_toks) is not None:
        return True
    toks = _unwrap_whole_expr_wrappers(expr_toks)
    if toks and toks[0] in (("op", "-"), ("op", "+")):
        toks = toks[1:]
    if len(toks) == 1:
        if toks[0][0] == "number":
            return True
        if _tok_upper(toks[0]) in ("TRUE", "FALSE", "NULL"):
            return True
    return False


def _is_all_static_vars(vars_toks: list[tuple[str, str]]) -> bool:
    """True ONLY when a `jsonb_path_*` `vars` expression is a single static JSON
    string literal OR a `jsonb_build_object` / `json_build_object` /
    `JSON_OBJECT` / `jsonb_object` call whose keys AND values are ALL static
    literals (catches `jsonb_build_object('k', k)` where `k` is dynamic — [P0-3d])."""
    toks = _unwrap_whole_expr_wrappers(vars_toks)
    if not toks:
        return False
    if _eval_static_string_expr(toks) is not None:
        return True
    fn_idx = 0
    if (
        len(toks) >= 4
        and toks[0][0] in ("ident", "qident")
        and (_tok_name(toks[0]) or "").lower() == "pg_catalog"
        and toks[1] == ("punct", ".")
    ):
        fn_idx = 2
    if (
        fn_idx + 1 < len(toks)
        and toks[fn_idx][0] in ("ident", "qident")
        and toks[fn_idx + 1] == ("punct", "(")
        and _skip_parens(toks, fn_idx + 1) == len(toks)
    ):
        fn = (_tok_name(toks[fn_idx]) or "").lower()
        args = _split_top_level_commas(toks[fn_idx + 2:-1])
        if fn in ("jsonb_build_object", "json_build_object"):
            if len(args) == 1 and args[0] and _tok_upper(args[0][0]) == "VARIADIC":
                return _is_all_static_array_expr(args[0][1:])
            for idx_a, a in enumerate(args):
                _, av = _unwrap_named_arg(a)
                if not av:
                    return False
                if idx_a % 2 == 0:
                    if _eval_static_string_expr(av) is None:
                        return False
                else:
                    if not (
                        _is_static_scalar_literal(av)
                        or _is_all_static_vars(av)
                        or _is_all_static_array_expr(av)
                    ):
                        return False
            return True
        if fn in ("jsonb_object", "json_object"):
            is_sql_json = any(
                any(t == ("op", ":") or _tok_upper(t) in ("VALUE", "KEY") for t in a)
                for a in args
            )
            if is_sql_json:
                for a in args:
                    if not a:
                        continue
                    k_idx = 1 if _tok_upper(a[0]) == "KEY" else 0
                    sep_pos = -1
                    pd = 0
                    for ti, tk in enumerate(a):
                        if tk == ("punct", "("):
                            pd += 1
                        elif tk == ("punct", ")"):
                            pd = max(0, pd - 1)
                        elif pd == 0 and (tk == ("op", ":") or _tok_upper(tk) == "VALUE"):
                            sep_pos = ti
                            break
                    if sep_pos == -1 or sep_pos <= k_idx or sep_pos + 1 >= len(a):
                        return False
                    if _eval_static_string_expr(a[k_idx:sep_pos]) is None:
                        return False
                    val_toks = a[sep_pos + 1:]
                    stop_v = frozenset({"RETURNING", "WITH", "WITHOUT", "NULL", "ABSENT"})
                    end_v = len(val_toks)
                    pd = 0
                    for vi, vtk in enumerate(val_toks):
                        if vtk == ("punct", "("):
                            pd += 1
                        elif vtk == ("punct", ")"):
                            pd = max(0, pd - 1)
                        elif pd == 0 and _tok_upper(vtk) in stop_v and not (vi == 0 and _tok_upper(vtk) == "NULL"):
                            end_v = vi
                            break
                    v_slice = val_toks[:end_v]
                    if not (
                        _is_static_scalar_literal(v_slice)
                        or _is_all_static_vars(v_slice)
                        or _is_all_static_array_expr(v_slice)
                    ):
                        return False
                return True
            if args:
                return all(_is_all_static_array_expr(_unwrap_named_arg(a)[1]) for a in args if a)
    return False


def _walk_json_string_values(obj: object) -> list[str]:
    """Recursively collect string VALUES inside a JSON object/array (used for
    `jsonb_path_*` `vars` arguments like `'{"k": "latitude"}'::jsonb`)."""
    vals: list[str] = []
    if isinstance(obj, str):
        vals.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            vals.extend(_walk_json_string_values(v))
    elif isinstance(obj, list):
        for item in obj:
            vals.extend(_walk_json_string_values(item))
    return vals


def _extract_vars_string_values(arg_toks: list[tuple[str, str]]) -> list[str]:
    """Extract string values from a `jsonb_path_*` 3rd `vars` argument or a
    SQL/JSON `PASSING` expression (handles JSON literals, `jsonb_build_object`,
    `JSON_OBJECT`, and plain string literals)."""
    out: list[str] = []
    for k, v in arg_toks:
        if k in ("string", "dollar_str"):
            s = v.lstrip()
            if s.startswith(("{", "[")):
                try:
                    parsed = json.loads(v)
                except ValueError:
                    out.append(v)
                else:
                    out.extend(_walk_json_string_values(parsed))
            else:
                out.append(v)
    return out


def _extract_hstore_keys(raw: str) -> list[str]:
    """Extract keys from a PostgreSQL hstore literal (`'latitude => 0.0, "lon" => "1"'`)."""
    keys: list[str] = []
    for m in re.finditer(
        r'(?:"([^"\\]*(?:\\.[^"\\]*)*)"|([^,\s=>"]+))\s*=>',
        raw,
    ):
        key = m.group(1) if m.group(1) is not None else m.group(2)
        if key:
            keys.append(key.replace('\\"', '"'))
    return keys


def _decode_jsonpath_escapes(raw: str) -> str:
    """Decode PostgreSQL SQL/JSON path string escapes (`\\uXXXX`, UTF-16
    surrogate pairs, `\\u{XXXXXX}`, `\\"`, `\\\\`, etc.) so `$."l\\u0061titude"`
    normalizes to `latitude`."""
    if "\\" not in raw:
        return raw
    hex_chars = frozenset(string.hexdigits)
    simple = {"\"": "\"", "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
    out: list[str] = []
    i = 0
    n = len(raw)
    while i < n:
        if raw[i] == "\\" and i + 1 < n:
            nxt = raw[i + 1]
            if nxt in simple:
                out.append(simple[nxt])
                i += 2
                continue
            if nxt == "u":
                if i + 2 < n and raw[i + 2] == "{":
                    end_b = raw.find("}", i + 3)
                    if end_b != -1 and end_b > i + 3 and all(c in hex_chars for c in raw[i + 3:end_b]):
                        cp = int(raw[i + 3:end_b], 16)
                        if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                            out.append(chr(cp))
                        i = end_b + 1
                        continue
                if i + 6 <= n and all(c in hex_chars for c in raw[i + 2:i + 6]):
                    cp = int(raw[i + 2:i + 6], 16)
                    i += 6
                    if (
                        0xD800 <= cp <= 0xDBFF
                        and i + 6 <= n
                        and raw[i:i + 2] == "\\u"
                        and all(c in hex_chars for c in raw[i + 2:i + 6])
                    ):
                        lo = int(raw[i + 2:i + 6], 16)
                        if 0xDC00 <= lo <= 0xDFFF:
                            cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                            i += 6
                    if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                        out.append(chr(cp))
                    continue
            out.append(nxt)
            i += 2
            continue
        out.append(raw[i])
        i += 1
    return "".join(out)


def _extract_jsonpath_keys(path_str: str) -> list[str]:
    """Extract object member keys from a PostgreSQL SQL/JSON path expression
    (e.g. `$.gps.latitude`, `$."Last_Seen_Location"`, `$."l\\u0061titude"`,
    `$.** ? (@.client_ip != null)`, `$.keyvalue() ? (@."key" == "latitude")`,
    `((@."key") == "latitude")`)."""
    keys: list[str] = []
    # `.ident` or `."quoted_ident"` (ignoring method calls followed by `(`)
    for m in re.finditer(
        r'\.\s*(?:"([^"\\]*(?:\\.[^"\\]*)*)"|([A-Za-z_][A-Za-z0-9_$]*))(?!\s*\()',
        path_str,
    ):
        key = m.group(1) if m.group(1) is not None else m.group(2)
        if key:
            keys.append(_decode_jsonpath_escapes(key))
    # Bracketed string keys `['key']` / `["key"]`
    for m in re.finditer(r"""\[\s*(?:'([^'\\]*(?:\\.[^'\\]*)*)'|"([^"\\]*(?:\\.[^"\\]*)*)")\s*\]""", path_str):
        key = m.group(1) if m.group(1) is not None else m.group(2)
        if key:
            keys.append(_decode_jsonpath_escapes(key))
    # `.keyvalue()` filter predicates: when `.keyvalue()` appears anywhere in a
    # JSONPath (e.g. `$.keyvalue() ? (@."key" == "latitude")`,
    # `$.keyvalue().key ? (@ == "latitude")`, `$.keyvalue().key == "longitude"`),
    # extract ALL string literals in the path as candidate keys ([P0-6d]).
    if re.search(r"\.\s*keyvalue\s*\(\s*\)", path_str, flags=re.IGNORECASE):
        for m in re.finditer(
            r'(?:"([^"\\]*(?:\\.[^"\\]*)*)"|\'([^\']*)\')',
            path_str,
        ):
            key = m.group(1) if m.group(1) is not None else m.group(2)
            if key:
                keys.append(_decode_jsonpath_escapes(key))
    return keys


def _unwrap_named_arg(
    arg_toks: list[tuple[str, str]],
) -> tuple[str | None, list[tuple[str, str]]]:
    """Strip a PostgreSQL named-argument prefix (`param => expr` or legacy
    `param := expr`) from a function argument token slice."""
    if (
        len(arg_toks) >= 3
        and arg_toks[0][0] in ("ident", "qident")
        and arg_toks[1] == ("op", "=")
        and arg_toks[2] == ("op", ">")
    ):
        return (_tok_name(arg_toks[0]) or "").lower(), arg_toks[3:]
    if (
        len(arg_toks) >= 2
        and arg_toks[0][0] in ("ident", "qident")
        and arg_toks[1] in (("op", "=>"), ("op", ":="))
    ):
        return (_tok_name(arg_toks[0]) or "").lower(), arg_toks[2:]
    return None, arg_toks


def _is_text_like_cast_target(
    toks: list[tuple[str, str]], start_idx: int
) -> tuple[bool, int, tuple[str, int] | None]:
    """If `toks[start_idx:]` starts with `:: [pg_catalog.]text|varchar|character varying|bpchar|char|name`,
    return `(True, end_idx, trunc_spec_or_None)`, else `(False, start_idx, None)`.
    Refuses non-static length modifiers like `::varchar(n)` ([P0-1], [P1-1])."""
    n = len(toks)
    if start_idx + 1 >= n or toks[start_idx] != ("op", "::"):
        return False, start_idx, None
    j = start_idx + 1
    if j + 2 < n and toks[j][0] in ("ident", "qident") and toks[j + 1] == ("punct", "."):
        j += 2
    if j >= n or toks[j][0] not in ("ident", "qident"):
        return False, start_idx, None
    tn = (_tok_name(toks[j]) or "").lower()
    if tn == "national" and j + 1 < n and toks[j + 1][0] in ("ident", "qident"):
        j += 1
        tn = (_tok_name(toks[j]) or "").lower()
    if tn in ("text", "varchar", "bpchar", "char", "nchar", "name", "character"):
        end_j = j + 1
        if tn in ("character", "char", "nchar") and end_j < n and _tok_upper(toks[end_j]) == "VARYING":
            end_j += 1
        if end_j < n and toks[end_j] == ("punct", "("):
            end_j = _skip_parens(toks, end_j)
        ok_c, max_len = _parse_string_cast_length(toks[start_idx + 1:end_j])
        if not ok_c:
            return False, start_idx, None
        return True, end_j, max_len
    return False, start_idx, None


def _consume_static_text_chunk(
    cur: list[tuple[str, str]], start_idx: int
) -> tuple[str | None, int]:
    """If `cur[start_idx:]` starts with a static string literal (including JSON
    string fragments starting with `{` or `[` — [P0-6a]), a parenthesized static
    string literal `( 'a' [::text] )`, or `CAST('a' AS text)`, optionally
    followed by text-like `::text`/`::varchar(N)` casts (honouring length
    truncation and NOT immediately cast to json/jsonb/hstore), return
    `(value, next_idx)` ([P0-1])."""
    n = len(cur)
    if start_idx >= n:
        return None, start_idx
    if cur[start_idx][0] in ("string", "dollar_str"):
        s0 = cur[start_idx][1]
        k = start_idx + 1
    elif (
        _tok_upper(cur[start_idx]) == "CAST"
        and start_idx + 1 < n
        and cur[start_idx + 1] == ("punct", "(")
    ):
        end_p = _skip_parens(cur, start_idx + 1)
        inner = cur[start_idx + 2:end_p - 1]
        d = 0
        as_pos = -1
        for j_i, tk_i in enumerate(inner):
            if tk_i == ("punct", "("):
                d += 1
            elif tk_i == ("punct", ")"):
                d = max(0, d - 1)
            elif d == 0 and _tok_upper(tk_i) == "AS":
                as_pos = j_i
                break
        if as_pos <= 0:
            return None, start_idx
        target_toks = inner[as_pos + 1:]
        tgt_name = (_tok_name(target_toks[-1]) or "").lower() if target_toks else ""
        if tgt_name in ("json", "jsonb", "hstore"):
            return None, start_idx
        ok_c, trunc_spec = _parse_string_cast_length(target_toks)
        if not ok_c:
            return None, start_idx
        s0 = _eval_static_string_expr(inner[:as_pos])
        if s0 is None:
            return None, start_idx
        if trunc_spec is not None:
            s0 = _truncate_sql_string(s0, trunc_spec)
        k = end_p
    elif (
        cur[start_idx] == ("punct", "(")
        and (start_idx == 0 or cur[start_idx - 1][0] not in ("ident", "qident"))
    ):
        end_p = _skip_parens(cur, start_idx)
        inner = cur[start_idx + 1:end_p - 1]
        s0, inner_end = _consume_static_text_chunk(inner, 0)
        if s0 is None or inner_end != len(inner):
            return None, start_idx
        k = end_p
    else:
        return None, start_idx
    # Reject if immediately cast to json/jsonb/hstore (preserves `jsonb || jsonb`)
    if (
        k + 1 < n
        and cur[k] == ("op", "::")
        and (_tok_name(cur[k + 1]) or "").lower() in ("json", "jsonb", "hstore")
    ):
        return None, start_idx
    while k < n:
        ok_c, nxt_k, trunc_spec = _is_text_like_cast_target(cur, k)
        if ok_c:
            if trunc_spec is not None:
                s0 = _truncate_sql_string(s0, trunc_spec)
            k = nxt_k
        elif cur[k] == ("op", "::"):
            # Unconsumed cast (e.g. non-static `::varchar(n)` or non-text type) -> refuse to fold
            return None, start_idx
        else:
            break
    return s0, k


def _extract_static_int_expr(expr_toks: list[tuple[str, str]]) -> int | None:
    """If `expr_toks` is a static integer literal (optionally signed,
    parenthesized, or cast `::int`/`::integer`/`CAST(... AS int)`), return its
    int value."""
    toks = _unwrap_whole_expr_wrappers(expr_toks)
    sign = 1
    if toks and toks[0] == ("op", "-"):
        sign = -1
        toks = toks[1:]
    elif toks and toks[0] == ("op", "+"):
        toks = toks[1:]
    if len(toks) == 1 and toks[0][0] == "number" and toks[0][1].isdigit():
        return sign * int(toks[0][1])
    return None


def _eval_static_int_operand_at(
    toks: list[tuple[str, str]], start_idx: int
) -> tuple[int | None, int]:
    """Consume the complete SQL operand at `start_idx` and verify it evaluates
    as a WHOLE expression to a single static integer literal."""
    op_toks, end_idx = _extract_rhs_operand_with_end(toks, start_idx)
    if not op_toks:
        return None, start_idx
    return _extract_static_int_expr(op_toks), end_idx


def _eval_pg_format(fmt: str, args: list[str]) -> str | None:
    """Evaluate PostgreSQL `format(fmt, args...)` for static string args."""
    out: list[str] = []
    i = 0
    n = len(fmt)
    next_arg = 0
    while i < n:
        if fmt[i] != "%":
            out.append(fmt[i])
            i += 1
            continue
        if i + 1 < n and fmt[i + 1] == "%":
            out.append("%")
            i += 2
            continue
        m = re.match(r"%(?:(\d+)\$)?(-?\d*)([sIL])", fmt[i:])
        if not m:
            return None
        pos_s, _width, conv = m.groups()
        if pos_s is not None:
            idx = int(pos_s) - 1
        else:
            idx = next_arg
            next_arg += 1
        if idx < 0 or idx >= len(args):
            return None
        val = args[idx]
        if conv == "s":
            out.append(val)
        elif conv == "I":
            out.append(val)
        elif conv == "L":
            out.append("'" + val.replace("'", "''") + "'")
        i += m.end()
    return "".join(out)


_FOLDABLE_STRING_FUNCS: frozenset[str] = frozenset({
    "chr",
    "concat",
    "concat_ws",
    "lower",
    "upper",
    "initcap",
    "reverse",
    "btrim",
    "ltrim",
    "rtrim",
    "trim",
    "replace",
    "substr",
    "substring",
    "left",
    "right",
    "repeat",
    "translate",
    "format",
    "overlay",
})


def _fold_static_string_exprs(toks: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Fold static SQL string-building expressions (`'la' || 'titude'`,
    `'la'::text || 'titude'::text`, `(('la'::text || 'ti'::text) || 'tude'::text)`,
    `chr(108)`, `concat(...)`, `concat_ws(...)`, and standard immutable string
    functions `lower`, `upper`, `initcap`, `reverse`, `btrim`/`ltrim`/`rtrim`/
    `trim`, `replace`, `substr`/`substring`, `left`, `right`, `repeat`,
    `translate`, `format`, `overlay`) to single `('string', ...)` tokens."""
    has_concat = False
    has_fold_fn = False
    for tk in toks:
        k_t, v_t = tk
        if k_t == "op" and v_t == "||":
            has_concat = True
            break
        if k_t == "ident" and v_t.lower() in _FOLDABLE_STRING_FUNCS:
            has_fold_fn = True
            break
        if k_t == "qident" and (_tok_name(tk) or "").lower() in _FOLDABLE_STRING_FUNCS:
            has_fold_fn = True
            break
    if not has_concat and not has_fold_fn:
        return toks
    cur = list(toks)
    for _ in range(10):
        out: list[tuple[str, str]] = []
        i = 0
        n = len(cur)
        changed = False
        while i < n:
            # 1. Optional `pg_catalog.` prefix before a foldable string function
            fn_idx = i
            if (
                cur[i][0] in ("ident", "qident")
                and (_tok_name(cur[i]) or "").lower() == "pg_catalog"
                and i + 3 < n
                and cur[i + 1] == ("punct", ".")
                and cur[i + 2][0] in ("ident", "qident")
                and cur[i + 3] == ("punct", "(")
                and (_tok_name(cur[i + 2]) or "").lower() in _FOLDABLE_STRING_FUNCS
            ):
                fn_idx = i + 2

            if (
                cur[fn_idx][0] in ("ident", "qident")
                and (_tok_name(cur[fn_idx]) or "").lower() in _FOLDABLE_STRING_FUNCS
                and fn_idx + 1 < n
                and cur[fn_idx + 1] == ("punct", "(")
            ):
                fn = (_tok_name(cur[fn_idx]) or "").lower()
                end_p = _skip_parens(cur, fn_idx + 1)
                inner = cur[fn_idx + 2:end_p - 1]
                args = _split_top_level_commas(inner)
                folded_str: str | None = None

                if fn == "chr" and len(args) == 1:
                    cp = _extract_static_int_expr(args[0])
                    if cp is not None and 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                        folded_str = chr(cp)
                elif fn in ("concat", "concat_ws") and args:
                    s_args: list[str] = []
                    ok = True
                    for arg in args:
                        s_val = _extract_static_string_expr(_fold_static_string_exprs(arg))
                        if s_val is None:
                            ok = False
                            break
                        s_args.append(s_val)
                    if ok:
                        folded_str = "".join(s_args) if fn == "concat" else s_args[0].join(s_args[1:])
                elif fn in ("lower", "upper", "initcap", "reverse") and len(args) == 1:
                    s0 = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                    if s0 is not None:
                        if fn == "lower":
                            folded_str = s0.lower()
                        elif fn == "upper":
                            folded_str = s0.upper()
                        elif fn == "initcap":
                            folded_str = s0.title()
                        else:
                            folded_str = s0[::-1]
                elif fn in ("btrim", "ltrim", "rtrim") and len(args) in (1, 2):
                    s0 = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                    s1 = (
                        _extract_static_string_expr(_fold_static_string_exprs(args[1]))
                        if len(args) == 2
                        else " "
                    )
                    if s0 is not None and s1 is not None:
                        if fn == "btrim":
                            folded_str = s0.strip(s1)
                        elif fn == "ltrim":
                            folded_str = s0.lstrip(s1)
                        else:
                            folded_str = s0.rstrip(s1)
                elif fn == "trim" and inner:
                    # Handle `trim([LEADING|TRAILING|BOTH] [chars] FROM s)` or `trim(s[, chars])`
                    from_pos = -1
                    pd = 0
                    for tk_i, tk in enumerate(inner):
                        if tk == ("punct", "("):
                            pd += 1
                        elif tk == ("punct", ")"):
                            pd = max(0, pd - 1)
                        elif pd == 0 and _tok_upper(tk) == "FROM":
                            from_pos = tk_i
                            break
                    if from_pos != -1:
                        mode = "BOTH"
                        pre = inner[:from_pos]
                        if pre and _tok_upper(pre[0]) in ("LEADING", "TRAILING", "BOTH"):
                            mode = _tok_upper(pre[0]) or "BOTH"
                            pre = pre[1:]
                        chars = (
                            _extract_static_string_expr(_fold_static_string_exprs(pre))
                            if pre
                            else " "
                        )
                        src_s = _extract_static_string_expr(_fold_static_string_exprs(inner[from_pos + 1:]))
                        if src_s is not None and chars is not None:
                            if mode == "LEADING":
                                folded_str = src_s.lstrip(chars)
                            elif mode == "TRAILING":
                                folded_str = src_s.rstrip(chars)
                            else:
                                folded_str = src_s.strip(chars)
                    elif len(args) in (1, 2):
                        s0 = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                        s1 = (
                            _extract_static_string_expr(_fold_static_string_exprs(args[1]))
                            if len(args) == 2
                            else " "
                        )
                        if s0 is not None and s1 is not None:
                            folded_str = s0.strip(s1)
                elif fn == "replace" and len(args) == 3:
                    s0 = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                    s1 = _extract_static_string_expr(_fold_static_string_exprs(args[1]))
                    s2 = _extract_static_string_expr(_fold_static_string_exprs(args[2]))
                    if s0 is not None and s1 is not None and s2 is not None:
                        folded_str = s0.replace(s1, s2)
                elif fn in ("substr", "substring"):
                    # Handle `substr(s, start[, count])` AND `substring(s FROM start [FOR count])`
                    from_pos = -1
                    for_pos = -1
                    pd = 0
                    for tk_i, tk in enumerate(inner):
                        if tk == ("punct", "("):
                            pd += 1
                        elif tk == ("punct", ")"):
                            pd = max(0, pd - 1)
                        elif pd == 0:
                            utk = _tok_upper(tk)
                            if utk == "FROM" and from_pos == -1:
                                from_pos = tk_i
                            elif utk == "FOR" and for_pos == -1:
                                for_pos = tk_i
                    if from_pos != -1:
                        s0 = _extract_static_string_expr(_fold_static_string_exprs(inner[:from_pos]))
                        start_slice = inner[from_pos + 1:for_pos] if for_pos != -1 else inner[from_pos + 1:]
                        st_i = _extract_static_int_expr(start_slice)
                        cnt_i = _extract_static_int_expr(inner[for_pos + 1:]) if for_pos != -1 else None
                        if s0 is not None and st_i is not None and (for_pos == -1 or (cnt_i is not None and cnt_i >= 0)):
                            p0 = max(0, st_i - 1)
                            if cnt_i is not None:
                                p1 = max(0, (st_i - 1) + cnt_i)
                                folded_str = s0[p0:p1]
                            else:
                                folded_str = s0[p0:]
                    elif len(args) in (2, 3):
                        s0 = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                        st_i = _extract_static_int_expr(args[1])
                        cnt_i = _extract_static_int_expr(args[2]) if len(args) == 3 else None
                        if s0 is not None and st_i is not None and (len(args) == 2 or (cnt_i is not None and cnt_i >= 0)):
                            p0 = max(0, st_i - 1)
                            if cnt_i is not None:
                                p1 = max(0, (st_i - 1) + cnt_i)
                                folded_str = s0[p0:p1]
                            else:
                                folded_str = s0[p0:]
                elif fn in ("left", "right") and len(args) == 2:
                    s0 = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                    cnt = _extract_static_int_expr(args[1])
                    if s0 is not None and cnt is not None:
                        if fn == "left":
                            folded_str = s0[:cnt] if cnt >= 0 else s0[:max(0, len(s0) + cnt)]
                        else:
                            folded_str = (s0[-cnt:] if cnt > 0 else "") if cnt >= 0 else s0[min(len(s0), -cnt):]
                elif fn == "repeat" and len(args) == 2:
                    s0 = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                    cnt = _extract_static_int_expr(args[1])
                    if s0 is not None and cnt is not None and 0 <= cnt <= 256:
                        folded_str = s0 * cnt
                elif fn == "translate" and len(args) == 3:
                    s0 = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                    s1 = _extract_static_string_expr(_fold_static_string_exprs(args[1]))
                    s2 = _extract_static_string_expr(_fold_static_string_exprs(args[2]))
                    if s0 is not None and s1 is not None and s2 is not None:
                        trans_map = {
                            c: (s2[idx_c] if idx_c < len(s2) else "")
                            for idx_c, c in enumerate(s1)
                        }
                        folded_str = "".join(trans_map.get(ch, ch) for ch in s0)
                elif fn == "format" and len(args) >= 1:
                    fmt_s = _extract_static_string_expr(_fold_static_string_exprs(args[0]))
                    if fmt_s is not None:
                        f_args: list[str] = []
                        ok = True
                        for a in args[1:]:
                            sa = _extract_static_string_expr(_fold_static_string_exprs(a))
                            if sa is None:
                                ia = _extract_static_int_expr(a)
                                if ia is not None:
                                    sa = str(ia)
                            if sa is None:
                                ok = False
                                break
                            f_args.append(sa)
                        if ok:
                            folded_str = _eval_pg_format(fmt_s, f_args)
                elif fn == "overlay" and inner:
                    pl_pos = fr_pos = fo_pos = -1
                    pd = 0
                    for tk_i, tk in enumerate(inner):
                        if tk == ("punct", "("):
                            pd += 1
                        elif tk == ("punct", ")"):
                            pd = max(0, pd - 1)
                        elif pd == 0:
                            utk = _tok_upper(tk)
                            if utk == "PLACING" and pl_pos == -1:
                                pl_pos = tk_i
                            elif utk == "FROM" and fr_pos == -1:
                                fr_pos = tk_i
                            elif utk == "FOR" and fo_pos == -1:
                                fo_pos = tk_i
                    if pl_pos != -1 and fr_pos != -1:
                        s0 = _extract_static_string_expr(_fold_static_string_exprs(inner[:pl_pos]))
                        s1 = _extract_static_string_expr(_fold_static_string_exprs(inner[pl_pos + 1:fr_pos]))
                        st_i = _extract_static_int_expr(inner[fr_pos + 1:fo_pos] if fo_pos != -1 else inner[fr_pos + 1:])
                        cnt_i = _extract_static_int_expr(inner[fo_pos + 1:]) if fo_pos != -1 else (len(s1) if s1 is not None else None)
                        if (
                            s0 is not None
                            and s1 is not None
                            and st_i is not None
                            and cnt_i is not None
                            and st_i >= 1
                            and cnt_i >= 0
                        ):
                            p0 = st_i - 1
                            folded_str = s0[:p0] + s1 + s0[p0 + cnt_i:]

                if folded_str is not None:
                    out.append(("string", folded_str))
                    i = end_p
                    changed = True
                    continue

            # 2. Chained `<chunk> || <chunk> ...` (including parenthesized & `::text` chunks)
            tk_i = cur[i]
            if tk_i[0] in ("string", "dollar_str") or tk_i == ("punct", "(") or (
                tk_i[0] == "ident" and tk_i[1].upper() == "CAST"
            ):
                s0, k = _consume_static_text_chunk(cur, i)
                if s0 is not None and k < n and cur[k] == ("op", "||"):
                    s1, j = _consume_static_text_chunk(cur, k + 1)
                    if s1 is not None:
                        acc = s0 + s1
                        while j < n and cur[j] == ("op", "||"):
                            sn, j_next = _consume_static_text_chunk(cur, j + 1)
                            if sn is None:
                                break
                            acc += sn
                            j = j_next
                        out.append(("string", acc))
                        i = j
                        changed = True
                        continue
            out.append(cur[i])
            i += 1
        cur = out
        if not changed:
            break
    return cur


def _string_cast_targets(toks: list[tuple[str, str]], after_idx: int) -> list[str]:
    """Return all chained `:: [schema.]<type>` (or enclosing `CAST(... AS <type>)`)
    target base type names immediately following a string literal at `after_idx - 1`."""
    targets: list[str] = []
    n = len(toks)
    j = after_idx
    # Skip closing grouping parens right before `::` (e.g. `('$.lat'::text)::jsonpath`)
    while j < n:
        if toks[j] == ("op", "::") and j + 1 < n:
            t_idx = j + 1
            if (
                t_idx + 2 < n
                and toks[t_idx][0] in ("ident", "qident")
                and toks[t_idx + 1] == ("punct", ".")
            ):
                t_idx += 2
            tn = (_tok_name(toks[t_idx]) or "").lower()
            if tn:
                targets.append(tn)
            j = t_idx + 1
            if j < n and toks[j] == ("punct", "("):
                j = _skip_parens(toks, j)
            continue
        if toks[j] == ("punct", ")") and j + 1 < n and toks[j + 1] == ("op", "::"):
            j += 1
            continue
        if _tok_upper(toks[j]) == "AS" and j + 1 < n:
            t_idx = j + 1
            if (
                t_idx + 2 < n
                and toks[t_idx][0] in ("ident", "qident")
                and toks[t_idx + 1] == ("punct", ".")
            ):
                t_idx += 2
            tn = (_tok_name(toks[t_idx]) or "").lower()
            if tn:
                targets.append(tn)
            break
        break
    return targets


_DYNAMIC_JSONB_KEY_FUNCS: frozenset[str] = frozenset({
    "jsonb_extract_path",
    "jsonb_extract_path_text",
    "json_extract_path",
    "json_extract_path_text",
    "jsonb_object_field",
    "jsonb_object_field_text",
    "json_object_field",
    "json_object_field_text",
    "jsonb_exists",
    "jsonb_exists_any",
    "jsonb_exists_all",
    "jsonb_set",
    "jsonb_set_lax",
    "jsonb_insert",
    "jsonb_delete",
    "jsonb_delete_array",
    "jsonb_delete_path",
    "jsonb_path_exists",
    "jsonb_path_exists_opr",
    "jsonb_path_exists_tz",
    "jsonb_path_match",
    "jsonb_path_match_opr",
    "jsonb_path_match_tz",
    "jsonb_path_query",
    "jsonb_path_query_tz",
    "jsonb_path_query_array",
    "jsonb_path_query_array_tz",
    "jsonb_path_query_first",
    "jsonb_path_query_first_tz",
    "json_exists",
    "json_value",
    "json_query",
    "json_table",
    "jsonb_build_object",
    "json_build_object",
    "jsonb_object",
    "json_object",
    "jsonb_object_agg",
    "json_object_agg",
    "jsonb_object_agg_strict",
    "json_object_agg_strict",
    "jsonb_object_agg_unique",
    "json_object_agg_unique",
    "jsonb_object_agg_unique_strict",
    "json_object_agg_unique_strict",
    "json_objectagg",
    "hstore",
})


def _body_is_dynamic_jsonb_key_accessor(
    toks: list[tuple[str, str]],
    *,
    has_json_param: bool = False,
) -> bool:
    """True when a user-defined routine body accesses JSON/JSONB/hstore keys
    dynamically (e.g. `SELECT doc->>k`, `doc->>('' || k)`,
    `jsonb_extract_path_text(doc, k)`, `jsonb_object_keys(doc)`,
    `jsonb_each_text(doc)`, `doc[k]`, `doc @? p`). Used to audit string/array
    literals passed into user-defined JSONB wrapper functions across CHECK,
    VIEW, INDEX, POLICY, and other DDL expressions."""
    toks = _fold_static_string_exprs(toks)
    n = len(toks)
    i = 0
    while i < n:
        kind, val = toks[i]
        # 1. Dynamic key operators: ->, ->>, ?, ?|, ?&, #>, #>>, #-, @?, @@
        #    plus binary `-` when the routine accepts a JSON/hstore param (`doc - k`).
        if kind == "op" and (
            val in ("->", "->>", "?", "?|", "?&", "#>", "#>>", "#-", "@?", "@@")
            or (
                has_json_param
                and val == "-"
                and i > 0
                and (
                    toks[i - 1][0] in ("ident", "qident", "number")
                    or toks[i - 1] in (("punct", ")"), ("punct", "]"))
                )
            )
        ) and i + 1 < n:
            if val == "-" and _tok_upper(toks[i + 1]) == "INTERVAL":
                i += 1
                continue
            sval, _ = _eval_static_string_operand_at(toks, i + 1)
            all_static_arr = _is_all_static_array(toks, i + 1)
            ival, _ = _eval_static_int_operand_at(toks, i + 1)
            if sval is None and not all_static_arr and not (val in ("->", "->>", "-") and ival is not None):
                return True
        # 1b. Schema-qualified `OPERATOR(pg_catalog.->>)` etc. with dynamic RHS
        if (
            kind == "ident"
            and val.upper() == "OPERATOR"
            and i + 1 < n
            and toks[i + 1] == ("punct", "(")
        ):
            end_op = _skip_parens(toks, i + 1)
            op_inner = toks[i + 2:end_op - 1]
            dot_pos = max((k for k, tk in enumerate(op_inner) if tk == ("punct", ".")), default=-1)
            op_slice = op_inner[dot_pos + 1:] if dot_pos != -1 else op_inner
            op_str = "".join(tk[1] for tk in op_slice if tk[0] == "op")
            if (
                op_str in ("->", "->>", "?", "?|", "?&", "#>", "#>>", "#-", "@?", "@@")
                or (has_json_param and op_str == "-")
            ) and end_op < n:
                sval, _ = _eval_static_string_operand_at(toks, end_op)
                all_static_arr = _is_all_static_array(toks, end_op)
                ival, _ = _eval_static_int_operand_at(toks, end_op)
                if sval is None and not all_static_arr and not (op_str in ("->", "->>", "-") and ival is not None):
                    return True
            i = end_op
            continue
        # 2. JSONB subscripting `doc[k]` with dynamic key (only when routine touches JSON)
        if (
            has_json_param
            and kind == "punct"
            and val == "["
            and i > 0
            and (
                (toks[i - 1][0] in ("ident", "qident") and _tok_upper(toks[i - 1]) != "ARRAY")
                or toks[i - 1] in (("punct", ")"), ("punct", "]"))
            )
        ):
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if toks[j] == ("punct", "["):
                    depth += 1
                elif toks[j] == ("punct", "]"):
                    depth -= 1
                j += 1
            sub_inner = toks[i + 1:j - 1]
            if (
                sub_inner
                and not _is_pure_static_array_slice(sub_inner)
                and _eval_static_string_expr(sub_inner) is None
                and _extract_static_int_expr(sub_inner) is None
            ):
                return True
            if sub_inner and _body_is_dynamic_jsonb_key_accessor(sub_inner, has_json_param=has_json_param):
                return True
        # 3. JSONB key-iteration or dynamic-key built-in calls
        if kind in ("ident", "qident") and i + 1 < n and toks[i + 1] == ("punct", "("):
            fn = (_tok_name(toks[i]) or "").lower()
            if fn in (
                "jsonb_each",
                "jsonb_each_text",
                "json_each",
                "json_each_text",
                "jsonb_object_keys",
                "json_object_keys",
            ):
                return True
            if fn in _DYNAMIC_JSONB_KEY_FUNCS:
                end_p = _skip_parens(toks, i + 1)
                args = _split_top_level_commas(toks[i + 2:end_p - 1])
                if fn in ("jsonb_build_object", "json_build_object"):
                    if len(args) == 1 and args[0] and _tok_upper(args[0][0]) == "VARIADIC":
                        if not _is_all_static_array_expr(args[0][1:]):
                            return True
                    else:
                        for k_arg in args[0::2]:
                            _, k_val = _unwrap_named_arg(k_arg)
                            if k_val and _eval_static_string_expr(k_val) is None:
                                return True
                elif fn in (
                    "jsonb_object_agg", "json_object_agg",
                    "jsonb_object_agg_strict", "json_object_agg_strict",
                    "jsonb_object_agg_unique", "json_object_agg_unique",
                    "jsonb_object_agg_unique_strict", "json_object_agg_unique_strict",
                ) and args:
                    _, a0 = _unwrap_named_arg(args[0])
                    if a0 and _eval_static_string_expr(a0) is None:
                        return True
                elif fn in ("jsonb_object", "json_object", "json_objectagg") and args:
                    is_sql_json_obj = fn == "json_objectagg" or any(
                        any(t == ("op", ":") or _tok_upper(t) in ("VALUE", "KEY") for t in a)
                        for a in args
                    )
                    if is_sql_json_obj:
                        for arg in args:
                            if not arg:
                                continue
                            k_idx = 1 if _tok_upper(arg[0]) == "KEY" else 0
                            sep_pos = -1
                            pd = 0
                            for ti, tk in enumerate(arg):
                                if tk == ("punct", "("):
                                    pd += 1
                                elif tk == ("punct", ")"):
                                    pd = max(0, pd - 1)
                                elif pd == 0 and (tk == ("op", ":") or _tok_upper(tk) == "VALUE"):
                                    sep_pos = ti
                                    break
                            k_slice = arg[k_idx:sep_pos] if sep_pos > k_idx else arg[k_idx:]
                            if _eval_static_string_expr(k_slice) is None:
                                return True
                    else:
                        _, a0 = _unwrap_named_arg(args[0])
                        if not _is_all_static_array_expr(a0):
                            return True
                elif fn in ("json_exists", "json_value", "json_query", "json_table"):
                    # Dynamic path OR dynamic PASSING expression (`PASSING k AS k`)
                    if len(args) >= 2:
                        _, a1 = _unwrap_named_arg(args[1])
                        path_slice = _slice_before_sql_json_clause(a1)
                        if _eval_static_string_expr(path_slice) is None:
                            return True
                    inner_j = toks[i + 2:end_p - 1]
                    pass_stop = frozenset({
                        "RETURNING", "COLUMNS", "ON", "DEFAULT", "ERROR", "EMPTY",
                        "TRUE", "FALSE", "UNKNOWN", "WRAPPER", "QUOTES", "KEEP", "OMIT",
                    })
                    for kj, tkj in enumerate(inner_j):
                        if _tok_upper(tkj) == "PASSING":
                            pe = kj + 1
                            pd = 0
                            while pe < len(inner_j):
                                if inner_j[pe] == ("punct", "("):
                                    pd += 1
                                elif inner_j[pe] == ("punct", ")"):
                                    pd = max(0, pd - 1)
                                elif pd == 0 and _tok_upper(inner_j[pe]) in pass_stop:
                                    break
                                pe += 1
                            for p_item in _split_top_level_commas(inner_j[kj + 1:pe]):
                                p_expr = _strip_trailing_as_alias(p_item)
                                if p_expr and _eval_static_string_expr(p_expr) is None and not _is_static_scalar_literal(p_expr):
                                    return True
                elif fn in (
                    "jsonb_path_exists", "jsonb_path_exists_opr", "jsonb_path_exists_tz",
                    "jsonb_path_match", "jsonb_path_match_opr", "jsonb_path_match_tz",
                    "jsonb_path_query", "jsonb_path_query_tz",
                    "jsonb_path_query_array", "jsonb_path_query_array_tz",
                    "jsonb_path_query_first", "jsonb_path_query_first_tz",
                ) and len(args) >= 2:
                    named_a = [_unwrap_named_arg(a) for a in args]
                    path_a = next((av for an, av in named_a if an == "path"), named_a[1][1])
                    if _eval_static_string_expr(path_a) is None:
                        return True
                    vars_a = next(
                        (av for an, av in named_a if an == "vars"),
                        named_a[2][1] if len(named_a) >= 3 and named_a[2][0] is None else [],
                    )
                    if vars_a and not _is_all_static_vars(vars_a):
                        return True
                elif fn in ("jsonb_extract_path", "jsonb_extract_path_text", "json_extract_path", "json_extract_path_text"):
                    for p_arg in args[1:]:
                        _, p_val = _unwrap_named_arg(p_arg)
                        if not p_val:
                            continue
                        p_slice = p_val[1:] if _tok_upper(p_val[0]) == "VARIADIC" else p_val
                        if _eval_static_string_expr(p_slice) is None and not _is_all_static_array_expr(p_slice):
                            return True
                elif len(args) >= 2:
                    _, a1 = _unwrap_named_arg(args[1])
                    if _eval_static_string_expr(a1) is None and not _is_all_static_array_expr(a1) and not (
                        fn in ("jsonb_delete", "json_delete") and _extract_static_int_expr(a1) is not None
                    ):
                        return True
        i += 1
    return False


def _is_pure_static_array_slice(sub_inner: list[tuple[str, str]]) -> bool:
    """True ONLY when `sub_inner` is a top-level PostgreSQL array slice
    `[lower:upper]` where BOTH bounds (if non-empty) are static integers ([P0-2])."""
    if not sub_inner:
        return False
    pd = bd = 0
    colon_positions: list[int] = []
    for idx, tk in enumerate(sub_inner):
        if tk == ("punct", "("):
            pd += 1
        elif tk == ("punct", ")"):
            pd = max(0, pd - 1)
        elif tk == ("punct", "["):
            bd += 1
        elif tk == ("punct", "]"):
            bd = max(0, bd - 1)
        elif pd == 0 and bd == 0 and tk == ("op", ":"):
            colon_positions.append(idx)
    if len(colon_positions) != 1:
        return False
    cpos = colon_positions[0]
    left = sub_inner[:cpos]
    right = sub_inner[cpos + 1:]
    left_ok = (not left) or (_extract_static_int_expr(left) is not None)
    right_ok = (not right) or (_extract_static_int_expr(right) is not None)
    return left_ok and right_ok


def _find_dynamic_json_table_paths(col_toks: list[tuple[str, str]]) -> list[str]:
    """Walk `JSON_TABLE(... COLUMNS (...))` (including `NESTED [PATH]`) and
    return rendered snippets for any `PATH` expression that does not evaluate
    to a static string literal ([P1-2])."""
    bad: list[str] = []
    for part in _split_top_level_commas(col_toks):
        if not part:
            continue
        u0 = _tok_upper(part[0])
        if u0 == "NESTED":
            k = 1
            if k < len(part) and _tok_upper(part[k]) == "PATH":
                k += 1
            path_s, nxt = _eval_static_string_operand_at(part, k, allow_concat=True)
            if path_s is None:
                bad.append(_render_tokens(part[k:min(len(part), k + 6)]))
            for idx in range(k, len(part) - 1):
                if _tok_upper(part[idx]) == "COLUMNS" and part[idx + 1] == ("punct", "("):
                    end_c = _skip_parens(part, idx + 1)
                    bad.extend(_find_dynamic_json_table_paths(part[idx + 2:end_c - 1]))
                    break
            continue
        pd = 0
        for idx in range(1, len(part) - 1):
            if part[idx] == ("punct", "("):
                pd += 1
            elif part[idx] == ("punct", ")"):
                pd = max(0, pd - 1)
            elif pd == 0 and _tok_upper(part[idx]) == "PATH":
                p_str, _ = _eval_static_string_operand_at(part, idx + 1, allow_concat=True)
                if p_str is None:
                    bad.append(_render_tokens(part[idx:min(len(part), idx + 6)]))
    return bad


def _extract_json_table_columns_keys(col_toks: list[tuple[str, str]]) -> list[str]:
    """Extract column names and explicit `PATH '$.key'` JSONPath keys from a
    SQL/JSON `JSON_TABLE(... COLUMNS (...))` clause (including `NESTED`)."""
    keys: list[str] = []
    for part in _split_top_level_commas(col_toks):
        if not part:
            continue
        u0 = _tok_upper(part[0])
        if u0 == "NESTED":
            k = 1
            if k < len(part) and _tok_upper(part[k]) == "PATH":
                k += 1
            path_s, nxt = _eval_static_string_operand_at(part, k, allow_concat=True)
            if path_s:
                keys.extend(_extract_jsonpath_keys(path_s))
            for idx in range(nxt, len(part) - 1):
                if _tok_upper(part[idx]) == "COLUMNS" and part[idx + 1] == ("punct", "("):
                    end_c = _skip_parens(part, idx + 1)
                    keys.extend(_extract_json_table_columns_keys(part[idx + 2:end_c - 1]))
                    break
            continue
        cname = _tok_name(part[0])
        if cname:
            keys.append(cname)
        for idx in range(1, len(part) - 1):
            if _tok_upper(part[idx]) == "PATH":
                p_str, _ = _eval_static_string_operand_at(part, idx + 1, allow_concat=True)
                if p_str:
                    keys.extend(_extract_jsonpath_keys(p_str))
    return keys


def _extract_subquery_column_aliases(toks: list[tuple[str, str]]) -> list[str]:
    """Extract column names and aliases from nested `(SELECT ...)` / `(WITH ...)`
    subqueries (e.g. `to_jsonb((SELECT x FROM (SELECT 0.0 AS latitude) x))` or
    `to_jsonb((SELECT 0.0) x(latitude))` — [P0-6f])."""
    found: list[str] = []
    i = 0
    n = len(toks)
    while i < n:
        if toks[i] == ("punct", "("):
            end_p = _skip_parens(toks, i)
            inner = toks[i + 1:end_p - 1]
            if inner and _tok_upper(inner[0]) in ("SELECT", "WITH"):
                cols = _extract_view_columns([], inner)
                found.extend(cols.keys())
                # Check optional trailing `[AS] alias (col1, col2)` after closing `)`
                k = end_p
                if k < n and _tok_upper(toks[k]) == "AS":
                    k += 1
                if k < n and toks[k][0] in ("ident", "qident"):
                    k += 1
                    if k < n and toks[k] == ("punct", "("):
                        end_ca = _skip_parens(toks, k)
                        for p in _split_top_level_commas(toks[k + 1:end_ca - 1]):
                            if p and _tok_name(p[0]):
                                found.append(_tok_name(p[0]) or "")
            if inner:
                found.extend(_extract_subquery_column_aliases(inner))
            i = end_p
            continue
        i += 1
    return found


def _extract_keys_from_tokens(
    toks: list[tuple[str, str]],
    *,
    jsonb_accessor_funcs: set[tuple[str, str]] | None = None,
    jsonb_accessor_ops: set[tuple[str, str]] | None = None,
) -> list[str]:
    """Token-based JSONB key extractor covering JSON object & array literals
    (single-quoted and dollar-quoted), `->`/`->>`/`?`/`?|`/`?&`/`#>`/`#>>`/
    `#-`/`@?`/`@@`, PG14+ JSONB subscripting `col['key']`, `ARRAY[...]`,
    `jsonb_build_object`/`json_build_object`, `jsonb_object`/`json_object`,
    PG16-18 strict/unique `json[b]_object_agg*`, PG17/18 SQL/JSON (`JSON_OBJECT`,
    `JSON_EXISTS`, `JSON_VALUE`, `JSON_QUERY`, `JSON_TABLE`), `jsonb_extract_path*`,
    `jsonb_exists*`, `jsonb_set*`/`jsonb_insert`/`jsonb_delete_path`, SQL/JSON
    path functions (positional & named args, Unicode escapes, `::jsonpath`),
    `to_jsonb`/`to_json`/`row_to_json` subquery aliases, concat & immutable
    string-function folding, all `jsonb_each*`/`jsonb_object_keys` key
    predicates, and user-defined dynamic JSONB key-accessor functions &
    operators recursively."""
    toks = _fold_static_string_exprs(toks)
    found: list[str] = []
    i = 0
    n = len(toks)
    accessor_names: set[str] = (
        {fn for (_sc, fn) in jsonb_accessor_funcs} if jsonb_accessor_funcs else set()
    )
    accessor_op_syms: set[str] = (
        {op for (_sc, op) in jsonb_accessor_ops} if jsonb_accessor_ops else set()
    )
    saw_to_json = False

    def _trailing_string_before(idx: int) -> str | None:
        """Walk backward from `toks[idx]` past grouping `)` and `:: <type>` /
        `CAST(... AS <type>)` casts to extract a LHS string literal."""
        j = idx
        grouping_prev_kw = frozenset({
            "WHERE", "AND", "OR", "NOT", "ON", "HAVING", "WHEN", "THEN",
            "ELSE", "CASE", "SELECT", "CHECK", "USING", "VALUES", "IN",
        })
        while j >= 0:
            if toks[j] == ("punct", ")"):
                d = 1
                m = j - 1
                while m >= 0 and d > 0:
                    if toks[m] == ("punct", ")"):
                        d += 1
                    elif toks[m] == ("punct", "("):
                        d -= 1
                    m -= 1
                if d != 0:
                    return None
                if m < 0 or toks[m][0] not in ("ident", "qident") or _tok_upper(toks[m]) in grouping_prev_kw or _tok_upper(toks[m]) == "CAST":
                    j -= 1
                    continue
                return None
            if toks[j][0] in ("ident", "qident") or toks[j] in (("punct", "]"), ("punct", "[")):
                m = j
                while m >= 0 and (
                    toks[m][0] in ("ident", "qident")
                    or toks[m] in (("punct", "."), ("punct", "["), ("punct", "]"))
                ):
                    m -= 1
                if m >= 0 and (toks[m] == ("op", "::") or _tok_upper(toks[m]) == "AS"):
                    j = m - 1
                    continue
                return None
            if toks[j][0] in ("string", "dollar_str"):
                return toks[j][1]
            return None
        return None

    def _append_candidate_key(sval: str) -> None:
        found.append(sval)
        if sval.lstrip().startswith("$") or "$." in sval or "@." in sval:
            found.extend(_extract_jsonpath_keys(sval))
        if sval.strip().startswith("{") and sval.strip().endswith("}"):
            found.extend(_parse_pg_text_array_literal(sval))
    while i < n:
        kind, val = toks[i]

        # 1. Any JSON object OR array string literal (single-quoted or dollar-quoted),
        #    PostgreSQL `hstore` literals, and `::[text::]jsonpath` casts
        if kind in ("string", "dollar_str"):
            stripped = val.lstrip()
            if stripped.startswith(("{", "[")):
                try:
                    parsed = json.loads(val)
                except ValueError:
                    pass
                else:
                    found.extend(_walk_json_keys(parsed))
            cast_targets = _string_cast_targets(toks, i + 1)
            if i > 0 and toks[i - 1][0] in ("ident", "qident"):
                cast_targets.append((_tok_name(toks[i - 1]) or "").lower())
            if "hstore" in cast_targets and "=>" in val:
                found.extend(_extract_hstore_keys(val))
            if "jsonpath" in cast_targets:
                found.extend(_extract_jsonpath_keys(val))

        # 1b. PG14+ JSONB subscripting: `expr['key']`, `(expr)['key'::text]`, `expr['a']['b']`
        if (
            kind == "punct"
            and val == "["
            and i > 0
            and (
                (toks[i - 1][0] in ("ident", "qident") and _tok_upper(toks[i - 1]) != "ARRAY")
                or toks[i - 1] in (("punct", ")"), ("punct", "]"))
            )
        ):
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if toks[j] == ("punct", "["):
                    depth += 1
                elif toks[j] == ("punct", "]"):
                    depth -= 1
                j += 1
            sub_inner = toks[i + 1:j - 1]
            sub_key = _eval_static_string_expr(sub_inner)
            if sub_key is not None:
                found.append(sub_key)
            found.extend(
                _extract_keys_from_tokens(
                    sub_inner,
                    jsonb_accessor_funcs=jsonb_accessor_funcs,
                    jsonb_accessor_ops=jsonb_accessor_ops,
                )
            )
            i = j
            continue

        # 1c. Schema-qualified `OPERATOR(pg_catalog.->>)` or user JSONB accessor operator ([P0-6a])
        if (
            kind == "ident"
            and val.upper() == "OPERATOR"
            and i + 1 < n
            and toks[i + 1] == ("punct", "(")
        ):
            end_op = _skip_parens(toks, i + 1)
            op_inner = toks[i + 2:end_op - 1]
            dot_pos = -1
            for k_idx, tk in enumerate(op_inner):
                if tk == ("punct", "."):
                    dot_pos = k_idx
            op_sc = _tok_name(op_inner[dot_pos - 1]) if dot_pos >= 1 else ""
            op_slice = op_inner[dot_pos + 1:] if dot_pos != -1 else op_inner
            op_str = "".join(tk[1] for tk in op_slice if tk[0] == "op")
            if op_str in ("->", "->>", "?", "-") and end_op < n:
                sval, _ = _eval_static_string_operand_at(toks, end_op)
                if sval is not None:
                    found.append(sval)
                if op_str == "-":
                    elems, _ = _collect_array_string_elements(toks, end_op)
                    found.extend(elems)
            elif op_str in ("@?", "@@") and end_op < n:
                sval, _ = _eval_static_string_operand_at(toks, end_op)
                if sval is not None:
                    found.extend(_extract_jsonpath_keys(sval))
            elif op_str in ("?|", "?&", "#>", "#>>", "#-") and end_op < n:
                elems, _ = _collect_array_string_elements(toks, end_op)
                found.extend(elems)
            elif jsonb_accessor_ops and op_str and (
                (op_sc and (op_sc, op_str) in jsonb_accessor_ops)
                or (not op_sc and op_str in accessor_op_syms)
            ):
                if end_op < n:
                    sval, _ = _eval_static_string_operand_at(toks, end_op)
                    if sval is not None:
                        _append_candidate_key(sval)
                    elems, _ = _collect_array_string_elements(toks, end_op)
                    found.extend(elems)
                lhs_s = _trailing_string_before(i - 1)
                if lhs_s is not None:
                    _append_candidate_key(lhs_s)
            i = end_op
            continue

        # 1d. Bare user-defined JSONB key-accessor operator (`provenance >>> 'latitude'`) ([P0-6a])
        if kind == "op" and accessor_op_syms and (i == 0 or toks[i - 1][0] != "op"):
            op_end = i
            op_parts: list[str] = []
            while op_end < n and toks[op_end][0] == "op":
                op_parts.append(toks[op_end][1])
                op_end += 1
            op_full = "".join(op_parts)
            if op_full in accessor_op_syms:
                if op_end < n:
                    sval, _ = _eval_static_string_operand_at(toks, op_end)
                    if sval is not None:
                        _append_candidate_key(sval)
                    elems, _ = _collect_array_string_elements(toks, op_end)
                    found.extend(elems)
                lhs_s = _trailing_string_before(i - 1)
                if lhs_s is not None:
                    _append_candidate_key(lhs_s)
                i = op_end
                continue

        # 2. Single-key operators: ->, ->>, ?, and JSONB minus key `-`
        if kind == "op" and val in ("->", "->>", "?", "-") and i + 1 < n:
            sval, _ = _eval_static_string_operand_at(toks, i + 1)
            if sval is not None:
                found.append(sval)
            if val == "-":
                elems, _ = _collect_array_string_elements(toks, i + 1)
                found.extend(elems)

        # 2b. JSONPath operators: @?, @@
        if kind == "op" and val in ("@?", "@@") and i + 1 < n:
            sval, _ = _eval_static_string_operand_at(toks, i + 1)
            if sval is not None:
                found.extend(_extract_jsonpath_keys(sval))

        # 3. Array/path operators: ?|, ?&, #>, #>>, #-
        if kind == "op" and val in ("?|", "?&", "#>", "#>>", "#-") and i + 1 < n:
            elems, _ = _collect_array_string_elements(toks, i + 1)
            found.extend(elems)

        # 4. Balanced-parenthesis JSONB / SQL-JSON functions (handles nesting & named args)
        if kind in ("ident", "qident") and i + 1 < n and toks[i + 1] == ("punct", "("):
            fn = (_tok_name(toks[i]) or val).lower()
            prev_schema = ""
            if i >= 2 and toks[i - 1] == ("punct", ".") and toks[i - 2][0] in ("ident", "qident"):
                prev_schema = _tok_name(toks[i - 2]) or ""
            if fn in ("to_jsonb", "to_json", "row_to_json"):
                saw_to_json = True
                j = _skip_parens(toks, i + 1)
                inner = toks[i + 2:j - 1]
                found.extend(_extract_subquery_column_aliases(inner))
                found.extend(
                    _extract_keys_from_tokens(
                        inner,
                        jsonb_accessor_funcs=jsonb_accessor_funcs,
                        jsonb_accessor_ops=jsonb_accessor_ops,
                    )
                )
                i = j
                continue
            if fn in (
                "jsonb_build_object",
                "json_build_object",
                "jsonb_object",
                "json_object",
                "jsonb_object_agg",
                "json_object_agg",
                "jsonb_object_agg_strict",
                "json_object_agg_strict",
                "jsonb_object_agg_unique",
                "json_object_agg_unique",
                "jsonb_object_agg_unique_strict",
                "json_object_agg_unique_strict",
                "json_objectagg",
                "jsonb_object_field",
                "jsonb_object_field_text",
                "json_object_field",
                "json_object_field_text",
                "jsonb_extract_path",
                "jsonb_extract_path_text",
                "json_extract_path",
                "json_extract_path_text",
                "jsonb_exists",
                "jsonb_exists_any",
                "jsonb_exists_all",
                "jsonb_contains",
                "jsonb_contained",
                "jsonb_set",
                "jsonb_set_lax",
                "jsonb_insert",
                "jsonb_delete",
                "jsonb_delete_array",
                "jsonb_delete_path",
                "jsonb_path_exists",
                "jsonb_path_exists_opr",
                "jsonb_path_exists_tz",
                "jsonb_path_match",
                "jsonb_path_match_opr",
                "jsonb_path_match_tz",
                "jsonb_path_query",
                "jsonb_path_query_tz",
                "jsonb_path_query_array",
                "jsonb_path_query_array_tz",
                "jsonb_path_query_first",
                "jsonb_path_query_first_tz",
                "json_exists",
                "json_value",
                "json_query",
                "json_table",
                "jsonb_to_record",
                "jsonb_to_recordset",
                "json_to_record",
                "json_to_recordset",
                "hstore",
            ):
                j = _skip_parens(toks, i + 1)
                inner = toks[i + 2:j - 1]
                args = _split_top_level_commas(inner)
                named_args = [_unwrap_named_arg(a) for a in args]
                arg_vals = [av for (_an, av) in named_args]
                if fn in ("jsonb_build_object", "json_build_object"):
                    if len(arg_vals) == 1 and arg_vals[0] and _tok_upper(arg_vals[0][0]) == "VARIADIC":
                        elems, _ = _collect_array_string_elements(arg_vals[0], 1)
                        found.extend(elems[0::2])
                    else:
                        for k_arg in arg_vals[0::2]:
                            sval = _eval_static_string_expr(k_arg)
                            if sval is not None:
                                found.append(sval)
                elif fn in (
                    "jsonb_object_agg",
                    "json_object_agg",
                    "jsonb_object_agg_strict",
                    "json_object_agg_strict",
                    "jsonb_object_agg_unique",
                    "json_object_agg_unique",
                    "jsonb_object_agg_unique_strict",
                    "json_object_agg_unique_strict",
                ) and arg_vals:
                    key_arg = next(
                        (av for an, av in named_args if an in ("key", "k")),
                        arg_vals[0],
                    )
                    sval = _eval_static_string_expr(key_arg)
                    if sval is not None:
                        found.append(sval)
                elif fn == "json_objectagg" and arg_vals:
                    arg0 = arg_vals[0]
                    k_idx = 1 if (arg0 and _tok_upper(arg0[0]) == "KEY") else 0
                    sep_pos = -1
                    pd = 0
                    for ti, tk in enumerate(arg0):
                        if tk == ("punct", "("):
                            pd += 1
                        elif tk == ("punct", ")"):
                            pd = max(0, pd - 1)
                        elif pd == 0 and (tk == ("op", ":") or _tok_upper(tk) == "VALUE"):
                            sep_pos = ti
                            break
                    k_slice = arg0[k_idx:sep_pos] if sep_pos > k_idx else arg0[k_idx:]
                    sval = _eval_static_string_expr(k_slice)
                    if sval is not None:
                        found.append(sval)
                elif fn in ("jsonb_object", "json_object"):
                    is_sql_json_obj = any(
                        any(
                            t == ("op", ":") or _tok_upper(t) in ("VALUE", "KEY")
                            for t in arg
                        )
                        for arg in arg_vals
                    )
                    if is_sql_json_obj:
                        for arg in arg_vals:
                            if not arg:
                                continue
                            k_idx = 1 if _tok_upper(arg[0]) == "KEY" else 0
                            sep_pos = -1
                            pd = 0
                            for ti, tk in enumerate(arg):
                                if tk == ("punct", "("):
                                    pd += 1
                                elif tk == ("punct", ")"):
                                    pd = max(0, pd - 1)
                                elif pd == 0 and (tk == ("op", ":") or _tok_upper(tk) == "VALUE"):
                                    sep_pos = ti
                                    break
                            k_slice = arg[k_idx:sep_pos] if sep_pos > k_idx else arg[k_idx:]
                            sval = _eval_static_string_expr(k_slice)
                            if sval is not None:
                                found.append(sval)
                    elif len(arg_vals) >= 2:
                        elems, _ = _collect_array_string_elements(arg_vals[0], 0)
                        found.extend(elems)
                    elif len(arg_vals) == 1:
                        elems, _ = _collect_array_string_elements(arg_vals[0], 0)
                        found.extend(elems[0::2])
                elif fn in (
                    "jsonb_extract_path",
                    "jsonb_extract_path_text",
                    "json_extract_path",
                    "json_extract_path_text",
                ):
                    path_args = [
                        av for idx_a, (an, av) in enumerate(named_args)
                        if (an == "path_elems" or (an is None and idx_a >= 1))
                    ]
                    for p_arg in path_args:
                        if not p_arg:
                            continue
                        p_start = 1 if _tok_upper(p_arg[0]) == "VARIADIC" else 0
                        sval = _eval_static_string_expr(p_arg[p_start:])
                        if sval is not None:
                            found.append(sval)
                        else:
                            elems, _ = _collect_array_string_elements(p_arg, p_start)
                            found.extend(elems)
                elif fn in (
                    "jsonb_exists",
                    "jsonb_object_field",
                    "jsonb_object_field_text",
                    "json_object_field",
                    "json_object_field_text",
                ) and len(arg_vals) >= 2:
                    key_arg = next(
                        (av for an, av in named_args if an in ("key", "field_name")),
                        arg_vals[1],
                    )
                    sval = _eval_static_string_expr(key_arg)
                    if sval is not None:
                        found.append(sval)
                elif fn == "jsonb_delete" and len(arg_vals) >= 2:
                    key_arg = next(
                        (av for an, av in named_args if an in ("key", "keys")),
                        arg_vals[1],
                    )
                    sval = _eval_static_string_expr(key_arg)
                    if sval is not None:
                        found.append(sval)
                    else:
                        elems, _ = _collect_array_string_elements(key_arg, 0)
                        found.extend(elems)
                elif fn in (
                    "jsonb_exists_any",
                    "jsonb_exists_all",
                    "jsonb_set",
                    "jsonb_set_lax",
                    "jsonb_insert",
                    "jsonb_delete_array",
                    "jsonb_delete_path",
                ) and len(arg_vals) >= 2:
                    path_arg = next(
                        (av for an, av in named_args if an in ("path", "keys", "key")),
                        arg_vals[1],
                    )
                    elems, _ = _collect_array_string_elements(path_arg, 0)
                    found.extend(elems)
                elif fn in (
                    "jsonb_path_exists",
                    "jsonb_path_exists_opr",
                    "jsonb_path_exists_tz",
                    "jsonb_path_match",
                    "jsonb_path_match_opr",
                    "jsonb_path_match_tz",
                    "jsonb_path_query",
                    "jsonb_path_query_tz",
                    "jsonb_path_query_array",
                    "jsonb_path_query_array_tz",
                    "jsonb_path_query_first",
                    "jsonb_path_query_first_tz",
                ) and len(arg_vals) >= 2:
                    path_arg = next(
                        (av for an, av in named_args if an == "path"),
                        arg_vals[1] if named_args[1][0] is None else [],
                    )
                    sval = _eval_static_string_expr(path_arg)
                    if sval is not None:
                        found.extend(_extract_jsonpath_keys(sval))
                    vars_arg = next(
                        (av for an, av in named_args if an == "vars"),
                        arg_vals[2] if len(arg_vals) >= 3 and named_args[2][0] is None else [],
                    )
                    if vars_arg:
                        found.extend(_extract_vars_string_values(vars_arg))
                elif fn in ("json_exists", "json_value", "json_query", "json_table"):
                    if len(arg_vals) >= 2:
                        sval = _eval_static_string_expr(_slice_before_sql_json_clause(arg_vals[1]))
                        if sval is not None:
                            found.extend(_extract_jsonpath_keys(sval))
                    pass_stop = frozenset({
                        "RETURNING", "COLUMNS", "ON", "DEFAULT", "ERROR", "EMPTY",
                        "TRUE", "FALSE", "UNKNOWN", "WRAPPER", "QUOTES", "KEEP", "OMIT",
                    })
                    k = 0
                    while k < len(inner):
                        uk = _tok_upper(inner[k])
                        if uk == "PASSING":
                            k += 1
                            pass_end = k
                            pd = 0
                            while pass_end < len(inner):
                                if inner[pass_end] == ("punct", "("):
                                    pd += 1
                                elif inner[pass_end] == ("punct", ")"):
                                    pd = max(0, pd - 1)
                                elif pd == 0 and _tok_upper(inner[pass_end]) in pass_stop:
                                    break
                                pass_end += 1
                            found.extend(_extract_vars_string_values(inner[k:pass_end]))
                            k = pass_end
                            continue
                        if (
                            fn == "json_table"
                            and uk == "COLUMNS"
                            and k + 1 < len(inner)
                            and inner[k + 1] == ("punct", "(")
                        ):
                            end_c = _skip_parens(inner, k + 1)
                            found.extend(
                                _extract_json_table_columns_keys(inner[k + 2:end_c - 1])
                            )
                            k = end_c
                            continue
                        if fn == "json_table" and uk == "PATH" and k + 1 < len(inner):
                            p_str, nxt = _eval_static_string_operand_at(inner, k + 1, allow_concat=True)
                            if p_str:
                                found.extend(_extract_jsonpath_keys(p_str))
                                k = nxt
                                continue
                        k += 1
                elif fn == "hstore":
                    if len(arg_vals) == 2:
                        s0 = _eval_static_string_expr(arg_vals[0])
                        if s0 is not None:
                            found.append(s0)
                        else:
                            elems, _ = _collect_array_string_elements(arg_vals[0], 0)
                            found.extend(elems)
                    elif len(arg_vals) == 1:
                        s0 = _eval_static_string_expr(arg_vals[0])
                        if s0 is not None:
                            found.extend(_extract_hstore_keys(s0))
                        else:
                            elems, _ = _collect_array_string_elements(arg_vals[0], 0)
                            found.extend(elems[0::2])
                elif fn in (
                    "jsonb_to_record",
                    "jsonb_to_recordset",
                    "json_to_record",
                    "json_to_recordset",
                ):
                    r_idx = j
                    if r_idx < n and _tok_upper(toks[r_idx]) == "AS":
                        r_idx += 1
                    if r_idx < n and toks[r_idx][0] in ("ident", "qident"):
                        r_idx += 1
                    if r_idx < n and toks[r_idx] == ("punct", "("):
                        end_rec = _skip_parens(toks, r_idx)
                        for part in _split_top_level_commas(toks[r_idx + 1:end_rec - 1]):
                            if part and _tok_name(part[0]):
                                found.append(_tok_name(part[0]) or "")
                for arg in arg_vals:
                    found.extend(
                        _extract_keys_from_tokens(
                            arg,
                            jsonb_accessor_funcs=jsonb_accessor_funcs,
                            jsonb_accessor_ops=jsonb_accessor_ops,
                        )
                    )
                i = j
                continue
            # 4b. User-defined dynamic JSONB key-accessor wrappers ([P0-7a])
            if jsonb_accessor_funcs and (
                (prev_schema and (prev_schema, fn) in jsonb_accessor_funcs)
                or (not prev_schema and fn in accessor_names)
            ):
                j = _skip_parens(toks, i + 1)
                inner = toks[i + 2:j - 1]
                for raw_arg in _split_top_level_commas(inner):
                    _an, av = _unwrap_named_arg(raw_arg)
                    if not av:
                        continue
                    sval = _eval_static_string_expr(av)
                    if sval is not None:
                        _append_candidate_key(sval)
                    elems, _ = _collect_array_string_elements(av, 0)
                    found.extend(elems)
                    found.extend(
                        _extract_keys_from_tokens(
                            av,
                            jsonb_accessor_funcs=jsonb_accessor_funcs,
                            jsonb_accessor_ops=jsonb_accessor_ops,
                        )
                    )
                i = j
                continue

        i += 1

    if saw_to_json:
        found.extend(_extract_subquery_column_aliases(toks))

    # 5. If expression invokes `jsonb_each[_text]` / `json_each[_text]` /
    #    `jsonb_object_keys` / `json_object_keys`, extract ALL string literals
    #    (covering `=`, `^@`, `NULLIF`, `SIMILAR TO`, `OPERATOR(pg_catalog.=)`,
    #    `BETWEEN`, `LIKE`, `IN`, `ANY`, `CASE`, `VALUES`, `SELECT`, `unnest`,
    #    `starts_with`, etc. structurally — [P0-6d], [L1-4]).
    has_key_iter = any(
        toks[idx][0] in ("ident", "qident")
        and idx + 1 < n
        and toks[idx + 1] == ("punct", "(")
        and (_tok_name(toks[idx]) or "").lower() in (
            "jsonb_each",
            "jsonb_each_text",
            "json_each",
            "json_each_text",
            "jsonb_object_keys",
            "json_object_keys",
        )
        for idx in range(n)
    )
    if has_key_iter:
        for tk_kind, tk_val in toks:
            if tk_kind in ("string", "dollar_str") and tk_val:
                _append_candidate_key(tk_val)

    return found


_NON_FUNC_CALL_KW: frozenset[str] = frozenset({
    "CAST", "ROW", "ARRAY", "EXISTS", "VALUES", "SELECT", "NOT", "AND", "OR",
    "IN", "ANY", "SOME", "ALL", "CASE", "WHEN", "THEN", "ELSE", "FILTER",
    "OVER", "WITHIN", "VARIADIC", "TABLE",
})


def _slice_has_func_call(expr_toks: list[tuple[str, str]]) -> bool:
    """True when `expr_toks` invokes any SQL function."""
    n = len(expr_toks)
    for k in range(n - 1):
        if expr_toks[k][0] in ("ident", "qident") and expr_toks[k + 1] == ("punct", "("):
            if (_tok_upper(expr_toks[k]) or "") not in _NON_FUNC_CALL_KW:
                return True
    return False


def _extract_rhs_operand(
    toks: list[tuple[str, str]], start_idx: int
) -> list[tuple[str, str]]:
    """Extract the single SQL operand expression starting at `toks[start_idx]`."""
    op_toks, _ = _extract_rhs_operand_with_end(toks, start_idx)
    return op_toks


_NON_KEY_PARAM_TYPES: frozenset[str] = frozenset({
    "json", "jsonb", "boolean", "bool", "uuid", "integer", "int", "int2",
    "int4", "int8", "smallint", "bigint", "numeric", "decimal", "real",
    "float4", "float8", "double precision", "timestamptz", "timestamp",
    "timestamp with time zone", "timestamp without time zone", "date",
    "time", "interval", "bytea", "oid", "regclass", "regproc",
})


def _param_type_can_hold_jsonb_key(
    raw_type: str,
    cur_schema: str = "public",
    snap: SchemaSnapshot | None = None,
) -> bool:
    """True when a routine parameter type can carry a JSONB key/path/vars
    value (`text`, `varchar`, `char`, `name`, `jsonpath`, `text[]`, `any*`,
    etc.) rather than being strictly a JSON doc (direct or domain/row-type) or
    non-text scalar."""
    norm = (raw_type or "").strip().lower()
    if not norm:
        return True
    if snap is not None and _type_contains_json_or_hstore(raw_type, cur_schema, snap):
        return False
    base = normalize_type_name(norm)
    return base not in _NON_KEY_PARAM_TYPES


_UNARY_MINUS_PREV_KW: frozenset[str] = frozenset({
    "SELECT", "WHERE", "AND", "OR", "NOT", "ON", "HAVING", "WHEN", "THEN",
    "ELSE", "CASE", "RETURN", "SET", "VALUES", "IN", "FROM", "USING",
    "CHECK", "DEFAULT", "INTERVAL", "BY", "LIMIT", "OFFSET", "AS", "TO",
    "INTO", "IS", "LIKE", "ILIKE", "SIMILAR", "BETWEEN", "ELSIF", "IF",
    "PERFORM", "BEGIN", "LOOP",
})


_KEY_ITER_PRED_FUNCS: frozenset[str] = frozenset({
    "nullif", "starts_with", "strpos", "position", "regexp_like",
    "regexp_match", "regexp_matches", "regexp_replace", "similar_to_escape",
    "texteq", "textne", "textlike", "texticlike", "textregexeq",
    "texticregexeq", "text_starts_with",
})


def _find_dynamic_jsonb_key_exprs(
    toks: list[tuple[str, str]],
    *,
    jsonb_accessor_key_slots: frozenset[tuple[str, str, frozenset[int], frozenset[str]]] | None = None,
    jsonb_accessor_ops: set[tuple[str, str]] | None = None,
) -> list[str]:
    """Closed-positive dynamic JSONB key/path/vars detector (runs at FULL
    strength on ALL DDL expressions AND non-pinned routine bodies — [P0-1c/d],
    [P0-6b/d/e]):
    - Built-in JSONB key operators (`->`, `->>`, `?`, `?|`, `?&`, `#>`, `#>>`,
      `#-`, `@?`, `@@`, binary `-`), bare or `OPERATOR(...)`,
    - User-defined JSONB-accessor operators,
    - JSONB subscripting `expr[non_literal]`,
    - ALL `_DYNAMIC_JSONB_KEY_FUNCS`,
    - User-defined `jsonb_accessor_funcs` key-bearing parameter slots,
    - Dynamic `jsonb_each*`/`jsonb_object_keys` key predicates."""
    toks = _fold_static_string_exprs(toks)
    hits: list[str] = []
    n = len(toks)
    accessor_op_syms = {op for (_sc, op) in jsonb_accessor_ops} if jsonb_accessor_ops else set()
    slots_by_qual: dict[tuple[str, str], tuple[set[int], set[str]]] = {}
    slots_by_name: dict[str, tuple[set[int], set[str]]] = {}
    if jsonb_accessor_key_slots:
        for asc, afn, aslots, anames in jsonb_accessor_key_slots:
            if aslots:
                q_entry = slots_by_qual.setdefault((asc, afn), (set(), set()))
                q_entry[0].update(aslots)
                q_entry[1].update(anames)
                n_entry = slots_by_name.setdefault(afn, (set(), set()))
                n_entry[0].update(aslots)
                n_entry[1].update(anames)

    def _is_binary_minus(idx: int) -> bool:
        if idx <= 0:
            return False
        prev = toks[idx - 1]
        if prev in (("punct", ")"), ("punct", "]")):
            return True
        if prev[0] == "number":
            return True
        if prev[0] in ("ident", "qident"):
            return (_tok_upper(prev) or "") not in _UNARY_MINUS_PREV_KW
        return False

    i = 0
    while i < n:
        kind, val = toks[i]
        # 1. Built-in JSONB key operators + binary `-` ([P0-1c], [P0-6e])
        if kind == "op" and (
            val in ("->", "->>", "?", "?|", "?&", "#>", "#>>", "#-", "@?", "@@")
            or (val == "-" and _is_binary_minus(i))
        ) and i + 1 < n:
            if val == "-" and _tok_upper(toks[i + 1]) == "INTERVAL":
                i += 1
                continue
            sval, _ = _eval_static_string_operand_at(toks, i + 1)
            all_static_arr = _is_all_static_array(toks, i + 1)
            ival, _ = _eval_static_int_operand_at(toks, i + 1)
            if sval is None and not all_static_arr and not (val in ("->", "->>", "-") and ival is not None):
                hits.append(_render_tokens(toks[max(0, i - 1):min(n, i + 5)]))
        # 2. Schema-qualified `OPERATOR(...)` (built-in or user JSONB accessor op)
        elif (
            kind == "ident"
            and val.upper() == "OPERATOR"
            and i + 1 < n
            and toks[i + 1] == ("punct", "(")
        ):
            end_op = _skip_parens(toks, i + 1)
            op_inner = toks[i + 2:end_op - 1]
            dot_pos = max((k for k, tk in enumerate(op_inner) if tk == ("punct", ".")), default=-1)
            op_sc = _tok_name(op_inner[dot_pos - 1]) if dot_pos >= 1 else ""
            op_slice = op_inner[dot_pos + 1:] if dot_pos != -1 else op_inner
            op_str = "".join(tk[1] for tk in op_slice if tk[0] == "op")
            if op_str in ("->", "->>", "?", "?|", "?&", "#>", "#>>", "#-", "@?", "@@", "-") and end_op < n:
                if op_str == "-" and _tok_upper(toks[end_op]) == "INTERVAL":
                    i = end_op
                    continue
                sval, _ = _eval_static_string_operand_at(toks, end_op)
                all_static_arr = _is_all_static_array(toks, end_op)
                ival, _ = _eval_static_int_operand_at(toks, end_op)
                if sval is None and not all_static_arr and not (op_str in ("->", "->>", "-") and ival is not None):
                    hits.append(_render_tokens(toks[i:min(n, end_op + 4)]))
            elif jsonb_accessor_ops and op_str and (
                (op_sc and (op_sc, op_str) in jsonb_accessor_ops)
                or (not op_sc and op_str in accessor_op_syms)
            ) and end_op < n:
                sval, _ = _eval_static_string_operand_at(toks, end_op)
                all_static_arr = _is_all_static_array(toks, end_op)
                ival, _ = _eval_static_int_operand_at(toks, end_op)
                if sval is None and not all_static_arr and ival is None:
                    hits.append(_render_tokens(toks[i:min(n, end_op + 4)]))
            i = end_op
            continue
        # 3. Bare user-defined JSONB accessor operator
        elif kind == "op" and accessor_op_syms and (i == 0 or toks[i - 1][0] != "op"):
            op_end = i
            op_parts: list[str] = []
            while op_end < n and toks[op_end][0] == "op":
                op_parts.append(toks[op_end][1])
                op_end += 1
            op_full = "".join(op_parts)
            if op_full in accessor_op_syms and op_end < n:
                sval, _ = _eval_static_string_operand_at(toks, op_end)
                all_static_arr = _is_all_static_array(toks, op_end)
                ival, _ = _eval_static_int_operand_at(toks, op_end)
                if sval is None and not all_static_arr and ival is None:
                    hits.append(_render_tokens(toks[max(0, i - 1):min(n, op_end + 4)]))
                i = op_end
                continue
        # 4. JSONB subscripting `expr[non_literal]` ([P0-3a], [P0-6b/c])
        elif (
            kind == "punct"
            and val == "["
            and i > 0
            and (
                (toks[i - 1][0] in ("ident", "qident") and _tok_upper(toks[i - 1]) != "ARRAY")
                or toks[i - 1] in (("punct", ")"), ("punct", "]"))
            )
        ):
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if toks[j] == ("punct", "["):
                    depth += 1
                elif toks[j] == ("punct", "]"):
                    depth -= 1
                j += 1
            sub_inner = toks[i + 1:j - 1]
            if (
                sub_inner
                and not _is_pure_static_array_slice(sub_inner)
                and _eval_static_string_expr(sub_inner) is None
                and _extract_static_int_expr(sub_inner) is None
            ):
                hits.append(_render_tokens(toks[max(0, i - 1):j]))
            if sub_inner:
                hits.extend(
                    _find_dynamic_jsonb_key_exprs(
                        sub_inner,
                        jsonb_accessor_key_slots=jsonb_accessor_key_slots,
                        jsonb_accessor_ops=jsonb_accessor_ops,
                    )
                )
            i = j
            continue
        # 5. Built-in `_DYNAMIC_JSONB_KEY_FUNCS` & user `jsonb_accessor_funcs` ([P0-1c], [P0-3b..f])
        elif kind in ("ident", "qident") and i + 1 < n and toks[i + 1] == ("punct", "("):
            fn = (_tok_name(toks[i]) or "").lower()
            fn_sc = ""
            if i >= 2 and toks[i - 1] == ("punct", ".") and toks[i - 2][0] in ("ident", "qident"):
                fn_sc = _tok_name(toks[i - 2]) or ""
            end_p = _skip_parens(toks, i + 1)
            inner_f = toks[i + 2:end_p - 1]
            args = _split_top_level_commas(inner_f)
            if fn in _DYNAMIC_JSONB_KEY_FUNCS:
                bad_arg: list[tuple[str, str]] | None = None
                if fn in ("jsonb_build_object", "json_build_object"):
                    if len(args) == 1 and args[0] and _tok_upper(args[0][0]) == "VARIADIC":
                        if not _is_all_static_array_expr(args[0][1:]):
                            bad_arg = args[0][1:]
                    else:
                        for k_arg in args[0::2]:
                            _, k_val = _unwrap_named_arg(k_arg)
                            if k_val and _eval_static_string_expr(k_val) is None:
                                bad_arg = k_val
                                break
                elif fn in (
                    "jsonb_object_agg", "json_object_agg",
                    "jsonb_object_agg_strict", "json_object_agg_strict",
                    "jsonb_object_agg_unique", "json_object_agg_unique",
                    "jsonb_object_agg_unique_strict", "json_object_agg_unique_strict",
                ) and args:
                    _, a0 = _unwrap_named_arg(args[0])
                    if a0 and _eval_static_string_expr(a0) is None:
                        bad_arg = a0
                elif fn in ("jsonb_object", "json_object", "json_objectagg") and args:
                    is_sql_json_obj = fn == "json_objectagg" or any(
                        any(t == ("op", ":") or _tok_upper(t) in ("VALUE", "KEY") for t in a)
                        for a in args
                    )
                    if is_sql_json_obj:
                        for arg in args:
                            if not arg:
                                continue
                            k_idx = 1 if _tok_upper(arg[0]) == "KEY" else 0
                            sep_pos = -1
                            pd = 0
                            for ti, tk in enumerate(arg):
                                if tk == ("punct", "("):
                                    pd += 1
                                elif tk == ("punct", ")"):
                                    pd = max(0, pd - 1)
                                elif pd == 0 and (tk == ("op", ":") or _tok_upper(tk) == "VALUE"):
                                    sep_pos = ti
                                    break
                            k_slice = arg[k_idx:sep_pos] if sep_pos > k_idx else arg[k_idx:]
                            if _eval_static_string_expr(k_slice) is None:
                                bad_arg = k_slice
                                break
                    else:
                        _, a0 = _unwrap_named_arg(args[0])
                        if not _is_all_static_array_expr(a0):
                            bad_arg = a0
                elif fn in ("json_exists", "json_value", "json_query", "json_table"):
                    if len(args) >= 2:
                        _, a1 = _unwrap_named_arg(args[1])
                        path_slice = _slice_before_sql_json_clause(a1)
                        if _eval_static_string_expr(path_slice) is None:
                            bad_arg = path_slice
                    if bad_arg is None:
                        pass_stop = frozenset({
                            "RETURNING", "COLUMNS", "ON", "DEFAULT", "ERROR", "EMPTY",
                            "TRUE", "FALSE", "UNKNOWN", "WRAPPER", "QUOTES", "KEEP", "OMIT",
                        })
                        for kj, tkj in enumerate(inner_f):
                            if _tok_upper(tkj) == "PASSING":
                                pe = kj + 1
                                pd = 0
                                while pe < len(inner_f):
                                    if inner_f[pe] == ("punct", "("):
                                        pd += 1
                                    elif inner_f[pe] == ("punct", ")"):
                                        pd = max(0, pd - 1)
                                    elif pd == 0 and _tok_upper(inner_f[pe]) in pass_stop:
                                        break
                                    pe += 1
                                for p_item in _split_top_level_commas(inner_f[kj + 1:pe]):
                                    p_expr = _strip_trailing_as_alias(p_item)
                                    if p_expr and _eval_static_string_expr(p_expr) is None and not _is_static_scalar_literal(p_expr):
                                        bad_arg = p_expr
                                        break
                                if bad_arg is not None:
                                    break
                    if bad_arg is None and fn == "json_table":
                        # Walk `COLUMNS (...)` (including `NESTED [PATH]`) for dynamic `PATH` exprs ([P1-2])
                        pd_c = 0
                        for kc, tkc in enumerate(inner_f):
                            if tkc == ("punct", "("):
                                pd_c += 1
                            elif tkc == ("punct", ")"):
                                pd_c = max(0, pd_c - 1)
                            elif pd_c == 0 and _tok_upper(tkc) == "COLUMNS" and kc + 1 < len(inner_f) and inner_f[kc + 1] == ("punct", "("):
                                end_c = _skip_parens(inner_f, kc + 1)
                                dyn_paths = _find_dynamic_json_table_paths(inner_f[kc + 2:end_c - 1])
                                if dyn_paths:
                                    hits.extend(dyn_paths)
                                break
                elif fn in (
                    "jsonb_path_exists", "jsonb_path_exists_opr", "jsonb_path_exists_tz",
                    "jsonb_path_match", "jsonb_path_match_opr", "jsonb_path_match_tz",
                    "jsonb_path_query", "jsonb_path_query_tz",
                    "jsonb_path_query_array", "jsonb_path_query_array_tz",
                    "jsonb_path_query_first", "jsonb_path_query_first_tz",
                ) and len(args) >= 2:
                    named_a = [_unwrap_named_arg(a) for a in args]
                    path_a = next((av for an, av in named_a if an == "path"), named_a[1][1])
                    if _eval_static_string_expr(path_a) is None:
                        bad_arg = path_a
                    else:
                        vars_a = next(
                            (av for an, av in named_a if an == "vars"),
                            named_a[2][1] if len(named_a) >= 3 and named_a[2][0] is None else [],
                        )
                        if vars_a and not _is_all_static_vars(vars_a):
                            bad_arg = vars_a
                elif fn in ("jsonb_extract_path", "jsonb_extract_path_text", "json_extract_path", "json_extract_path_text"):
                    for p_arg in args[1:]:
                        _, p_val = _unwrap_named_arg(p_arg)
                        if not p_val:
                            continue
                        p_slice = p_val[1:] if _tok_upper(p_val[0]) == "VARIADIC" else p_val
                        if _eval_static_string_expr(p_slice) is None and not _is_all_static_array_expr(p_slice):
                            bad_arg = p_slice
                            break
                elif len(args) >= 2:
                    _, a1 = _unwrap_named_arg(args[1])
                    if _eval_static_string_expr(a1) is None and not _is_all_static_array_expr(a1) and not (
                        fn in ("jsonb_delete", "json_delete") and _extract_static_int_expr(a1) is not None
                    ):
                        bad_arg = a1
                if bad_arg is not None:
                    hits.append(_render_tokens(toks[i:min(end_p, i + 12)]))
            elif slots_by_name and (
                (fn_sc and (fn_sc, fn) in slots_by_qual)
                or (not fn_sc and fn in slots_by_name)
            ):
                key_slots, key_names = (
                    slots_by_qual[(fn_sc, fn)] if fn_sc else slots_by_name[fn]
                )
                for arg_i, arg in enumerate(args):
                    arg_nm, av = _unwrap_named_arg(arg)
                    if not av:
                        continue
                    in_key_slot = (
                        (arg_nm is not None and arg_nm.lower() in key_names)
                        or (arg_nm is None and arg_i in key_slots)
                    )
                    if not in_key_slot:
                        continue
                    is_static_arg = (
                        _eval_static_string_expr(av) is not None
                        or _is_all_static_array_expr(av)
                        or _is_static_scalar_literal(av)
                    )
                    if not is_static_arg:
                        hits.append(_render_tokens(toks[i:min(end_p, i + 12)]))
                        break
        i += 1

    # 6. Closed-positive fail-closed check for `jsonb_each*` /
    #    `jsonb_object_keys` key iteration ([P0-3], [P0-6d], [L1-4]).
    #    The only 2 landed routines using key iteration (`eh_keys`,
    #    `eh_canonical`) are SHA-256 pinned in `ALLOWED_DYNAMIC_JSONB_ROUTINE_SHAS`.
    for idx in range(n):
        if (
            toks[idx][0] in ("ident", "qident")
            and idx + 1 < n
            and toks[idx + 1] == ("punct", "(")
            and (_tok_name(toks[idx]) or "").lower() in (
                "jsonb_each",
                "jsonb_each_text",
                "json_each",
                "json_each_text",
                "jsonb_object_keys",
                "json_object_keys",
            )
        ):
            end_k = _skip_parens(toks, idx + 1)
            hits.append(_render_tokens(toks[idx:min(end_k, idx + 10)]))

    return hits


def extract_jsonb_keys_from_expr(expr: str) -> list[str]:
    """Extract JSON object keys from SQL JSONB literals, operators, and
    function calls inside DDL DEFAULT and CHECK clauses."""
    return _extract_keys_from_tokens(tokenize_sql(expr))


# ── Schema Snapshot representation (shared by static & live layers) ───────────

@dataclass
class SchemaSnapshot:
    """Normalized snapshot of every non-system schema object inspected by
    `audit_schema`."""

    # explicit / observed non-system schema names (exact PostgreSQL case)
    schemas: set[str] = field(default_factory=set)
    # (schema, table) -> {col_name: normalized_or_raw_type}
    tables: dict[tuple[str, str], dict[str, str]] = field(default_factory=dict)
    # (schema, view) -> {col_name: type_or_empty}
    views: dict[tuple[str, str], dict[str, str]] = field(default_factory=dict)
    # (schema, view) -> transitive set of source (schema, rel) relations read by the view
    view_source_relations: dict[tuple[str, str], set[tuple[str, str]]] = field(
        default_factory=dict
    )
    # (schema, view) -> set of (schema_or_empty, func_name) routines invoked by the view
    view_called_routines: dict[tuple[str, str], set[tuple[str, str]]] = field(
        default_factory=dict
    )
    # (schema, table) -> transitive source relations for CTAS / SELECT INTO tables ([P0-5a])
    table_source_relations: dict[tuple[str, str], set[tuple[str, str]]] = field(
        default_factory=dict
    )
    # (schema, table) -> routines called inside CTAS / SELECT INTO queries
    table_called_routines: dict[tuple[str, str], set[tuple[str, str]]] = field(
        default_factory=dict
    )
    # Non-`_RETURN` rules: (tbl_sc, tbl_name, rule_name) -> {source_relations, called_routines} ([P0-5c])
    rules: dict[tuple[str, str, str], dict[str, object]] = field(
        default_factory=dict
    )
    # User triggers: (tbl_sc, tbl_name, trg_name) -> {func, when_relations, when_routines} ([P0-5d])
    triggers: dict[tuple[str, str, str], dict[str, object]] = field(
        default_factory=dict
    )
    # RLS policies: (tbl_sc, tbl_name, pol_name) -> {source_relations, called_routines} ([P0-5a])
    policies: dict[tuple[str, str, str], dict[str, object]] = field(
        default_factory=dict
    )
    # Table-level DDL expressions (CHECK/EXCLUDE, DEFAULT/GENERATED, INDEX, PARTITION):
    # (tbl_sc, tbl_name) -> list of (label, called_routines, source_relations) ([P0-5a])
    table_ddl_refs: dict[
        tuple[str, str],
        list[tuple[str, set[tuple[str, str]], set[tuple[str, str]]]],
    ] = field(default_factory=dict)
    # Domain DEFAULT/CHECK DDL expressions:
    # (dom_sc, dom_name) -> (called_routines, source_relations) ([P0-7])
    domain_ddl_refs: dict[
        tuple[str, str],
        tuple[set[tuple[str, str]], set[tuple[str, str]]],
    ] = field(default_factory=dict)
    # Typed tables `CREATE TABLE t OF <type>`: (tbl_sc, tbl_name) -> (type_sc, type_name) ([L1-3b])
    _table_of_type: dict[tuple[str, str], tuple[str, str]] = field(
        default_factory=dict
    )
    # (schema, view) referencing sequestered `intake_meta` (directly or via func)
    view_intake_meta_refs: set[tuple[str, str]] = field(default_factory=set)
    # (schema, table, detail) tables outside `intake_meta` typed OF / LIKE / INHERITS /
    # PARTITION OF an `intake_meta` type or table
    intake_meta_table_types: set[tuple[str, str, str]] = field(default_factory=set)
    # (schema, range_type, detail) range types outside `intake_meta` whose support
    # functions (`CANONICAL`, `SUBTYPE_DIFF`, `SUBTYPE_OPCLASS`, `pg_type` `pg_depend`) cross `intake_meta`
    intake_meta_range_funcs: set[tuple[str, str, str]] = field(default_factory=set)
    # Routines (functions, procedures, aggregates, window functions) audited across
    # ALL four invariants (A, B, C, D): (schema, name, arg_sig) -> metadata dict
    routines: dict[tuple[str, str, str], dict[str, object]] = field(
        default_factory=dict
    )
    # (schema, func_name) outside `intake_meta` referencing `intake_meta`
    # (includes functions, procedures, aggregates, and window functions)
    intake_meta_functions: set[tuple[str, str]] = field(default_factory=set)
    # function/procedure/aggregate names defined INSIDE `intake_meta`
    intake_meta_owned_functions: set[str] = field(default_factory=set)
    # operator symbols defined INSIDE `intake_meta` (for search_path resolution)
    intake_meta_owned_operators: set[str] = field(default_factory=set)
    # operator class / family names defined INSIDE `intake_meta` ([P0-4d/e])
    intake_meta_owned_opclasses: set[str] = field(default_factory=set)
    # (schema, opclass_name) outside `intake_meta` tainted by `intake_meta` ([P0-4d/e])
    intake_meta_opclasses: set[tuple[str, str]] = field(default_factory=set)
    # (schema, func_name) user-defined routines performing dynamic JSONB key access ([P0-7a])
    jsonb_key_accessor_funcs: set[tuple[str, str]] = field(default_factory=set)
    # (schema, op_sym) user-defined operators backed by dynamic JSONB key accessors ([P0-6a])
    jsonb_key_accessor_ops: set[tuple[str, str]] = field(default_factory=set)
    # (op_schema, op_sym) -> {(fn_schema, fn_name)} backing functions ([P0-5b], [P0-6a])
    operator_funcs: dict[tuple[str, str], set[tuple[str, str]]] = field(default_factory=dict)
    # User cast entries: ((src_sc_or_empty, src_nm), (dst_sc_or_empty, dst_nm), (fn_sc, fn_nm), is_implicit) ([P1 L1-3])
    cast_funcs: set[tuple[tuple[str, str], tuple[str, str], tuple[str, str], bool]] = field(
        default_factory=set
    )
    # (schema, table, trigger_name) crossing the `intake_meta` wall
    intake_meta_triggers: set[tuple[str, str, str]] = field(default_factory=set)
    # (schema, table, rule_name) crossing the `intake_meta` wall
    intake_meta_rules: set[tuple[str, str, str]] = field(default_factory=set)
    # (schema, op_name) crossing the `intake_meta` wall
    intake_meta_operators: set[tuple[str, str]] = field(default_factory=set)
    # (src_type, dst_type) casts crossing the `intake_meta` wall
    intake_meta_casts: set[tuple[str, str]] = field(default_factory=set)
    # event trigger names invoking `intake_meta` / tainted functions
    intake_meta_event_triggers: set[str] = field(default_factory=set)
    # (schema, table, policy_name) referencing `intake_meta`
    intake_meta_policies: set[tuple[str, str, str]] = field(default_factory=set)
    # (where_label, expr_text) column defaults / generated / CHECK / index /
    # statistics exprs outside `intake_meta` referencing `intake_meta`
    intake_meta_exprs: list[tuple[str, str]] = field(default_factory=list)
    # Foreign keys: (src_sc, src_tbl, conname, dst_sc, dst_tbl, src_cols)
    foreign_keys: set[tuple[str, str, str, str, str, tuple[str, ...]]] = field(
        default_factory=set
    )
    # (where_label, exec_expr) non-allowlisted dynamic EXECUTE in static or live SQL
    dynamic_execute_violations: list[tuple[str, str]] = field(default_factory=list)
    # installed / created extension names (lowercase)
    extensions: set[str] = field(default_factory=set)
    # custom types, domains & ranges: (schema, type_name) -> (kind, base_type, attrs)
    # where kind in ('domain', 'range', 'composite', 'other')
    custom_types: dict[tuple[str, str], tuple[str, str | None, dict[str, str]]] = field(
        default_factory=dict
    )
    # DDL JSONB defaults, CHECK/EXCLUDE constraints, views, policies, triggers,
    # rules, statistics, & index expressions
    ddl_exprs: list[tuple[str, str]] = field(default_factory=list)
    # Exact owner schema per `ddl_exprs` index (unspoofable by quoted names — [P1-1])
    ddl_expr_owners: dict[int, str] = field(default_factory=dict)
    # Exact owning routine `(schema, func_name)` per `ddl_exprs` index ([P0-6c])
    ddl_expr_routines: dict[int, tuple[str, str]] = field(default_factory=dict)
    # Static-parser registries for multi-pass closure (overloads, forward calls,
    # ALTER FUNCTION SET search_path, INHERITS/PARTITION OF propagation)
    _func_registry: dict[tuple[str, str, str], dict[str, object]] = field(
        default_factory=dict
    )
    _view_registry: dict[tuple[str, str], tuple[list[tuple[str, str]], list[str]]] = field(
        default_factory=dict
    )
    _table_parents: dict[tuple[str, str], set[tuple[str, str]]] = field(
        default_factory=dict
    )
    # (schema, func_name) -> return type (for static `_infer_expr_type` UDF projection)
    _func_return_types: dict[tuple[str, str], str] = field(default_factory=dict)

    def add_ddl_expr(
        self,
        where: str,
        expr: str,
        owner_schema: str,
        *,
        routine: tuple[str, str] | None = None,
    ) -> None:
        """Append a DDL expression together with its exact unspoofable owner schema."""
        idx = len(self.ddl_exprs)
        self.ddl_exprs.append((where, expr))
        self.ddl_expr_owners[idx] = owner_schema
        if routine is not None:
            self.ddl_expr_routines[idx] = routine


def _parse_type_ref(raw_type: str) -> tuple[str | None, str]:
    """Structurally extract optional schema qualifier and base type name from a
    SQL or PostgreSQL catalog type spelling using the SQL lexer so double-quoted
    identifiers containing `.` or `(` (`spine."a.b"`, `spine."a(1)"`,
    `intake_meta."x.y"[]`) NEVER split inside quotes ([P0-3])."""
    toks = tokenize_sql(raw_type.strip())
    if not toks:
        return None, ""
    # Strip trailing array suffixes (`[]`, `[3]`, `ARRAY`, `ARRAY[2]`)
    while toks:
        if len(toks) >= 2 and toks[-1] == ("punct", "]"):
            k = len(toks) - 2
            while k >= 0 and toks[k][0] == "number":
                k -= 1
            if k >= 0 and toks[k] == ("punct", "["):
                toks = toks[:k]
                continue
        if _tok_upper(toks[-1]) == "ARRAY":
            toks = toks[:-1]
            continue
        break
    if not toks:
        return None, ""
    # Strip trailing type modifier `(...)` (at token level, NEVER inside qident!)
    if toks[-1] == ("punct", ")"):
        d = 1
        k = len(toks) - 2
        while k >= 0 and d > 0:
            if toks[k] == ("punct", ")"):
                d += 1
            elif toks[k] == ("punct", "("):
                d -= 1
            k -= 1
        if d == 0 and k >= 0:
            toks = toks[:k + 1]
    # Schema-qualified `<schema>.<typname>` (preserving exact qident case & punctuation)
    if (
        len(toks) >= 3
        and toks[0][0] in ("ident", "qident")
        and toks[1] == ("punct", ".")
        and toks[2][0] in ("ident", "qident")
    ):
        sc = _tok_name(toks[0]) or ""
        nm = _tok_name(toks[2]) or ""
        return sc, nm
    # Unqualified (possibly multi-word like `double precision`, `character varying`)
    parts: list[str] = []
    for tk in toks:
        if tk == ("punct", "("):
            break
        nm = _tok_name(tk)
        if nm is not None:
            parts.append(nm)
    if not parts:
        return None, raw_type.strip().strip('"')
    return None, " ".join(parts)


def _type_contains_json_or_hstore(
    raw_type: str,
    cur_schema: str,
    snap: SchemaSnapshot,
    visited: set[tuple[str, str, str]] | None = None,
) -> bool:
    """True when `raw_type` IS or wraps (via domain, range, composite type, or
    table/view row-type) a `json`, `jsonb`, or `hstore` type ([P0-6c])."""
    if not raw_type:
        return False
    if visited is None:
        visited = set()
    sc, name = _parse_type_ref(raw_type)
    if not name:
        return False
    base_low = name.lower().lstrip("_")
    if base_low in ("json", "jsonb", "hstore"):
        return True
    if sc == "pg_catalog":
        return False
    ct_hit = _lookup_schema_obj(snap.custom_types, sc, name, cur_schema)
    if ct_hit is not None:
        (tsc, tname), entry = ct_hit
        key = ("type", tsc, tname)
        if key not in visited:
            visited.add(key)
            _tkind, base_type, attrs = entry  # type: ignore[misc]
            if base_type and _type_contains_json_or_hstore(base_type, tsc, snap, visited):
                return True
            for atype in attrs.values():
                if atype and _type_contains_json_or_hstore(atype, tsc, snap, visited):
                    return True
        return False
    for rel_kind, mapping in (("table", snap.tables), ("view", snap.views)):
        rel_hit = _lookup_schema_obj(mapping, sc, name, cur_schema)
        if rel_hit is not None:
            (rsc, rname), cols = rel_hit
            key = (rel_kind, rsc, rname)
            if key not in visited:
                visited.add(key)
                for ctype in cols.values():  # type: ignore[union-attr]
                    if ctype and _type_contains_json_or_hstore(ctype, rsc, snap, visited):
                        return True
            return False
    return False


def _lookup_schema_obj(
    mapping: dict[tuple[str, str], object],
    sc: str | None,
    name: str,
    cur_schema: str,
) -> tuple[tuple[str, str], object] | None:
    """Resolve `(sc, name)` against `mapping`, preserving exact mixed-case
    schema and object names first before trying lowercase / array `_` fallbacks."""
    if sc == "pg_catalog" or not name:
        return None
    name_low = name.lower()
    candidates: list[str] = [sc] if sc is not None else [cur_schema, "public"]
    for cand_sc in candidates:
        if (cand_sc, name) in mapping:
            return (cand_sc, name), mapping[(cand_sc, name)]
        if (cand_sc, name_low) in mapping:
            return (cand_sc, name_low), mapping[(cand_sc, name_low)]
        if name.startswith("_") and len(name) > 1:
            if (cand_sc, name[1:]) in mapping:
                return (cand_sc, name[1:]), mapping[(cand_sc, name[1:])]
            if (cand_sc, name_low[1:]) in mapping:
                return (cand_sc, name_low[1:]), mapping[(cand_sc, name_low[1:])]
    if sc is None:
        matches = [
            (k, v)
            for k, v in mapping.items()
            if k[1] == name or k[1].lower() == name_low
        ]
        if len(matches) == 1:
            return matches[0]
    return None


def _resolve_type_traits(
    raw_type: str,
    cur_schema: str,
    snap: SchemaSnapshot,
    visited: set[tuple[str, str, str]] | None = None,
) -> tuple[bool, bool, bool, list[str], bool]:
    """Recursively resolve composite types, domains, ranges, and implicit
    table/view row-types. Returns `(has_person, has_place, has_person_place_col,
    forbidden_base_types, refs_intake_meta)`."""
    if not raw_type:
        return False, False, False, [], False
    if visited is None:
        visited = set()

    sc, name = _parse_type_ref(raw_type)
    if sc == "pg_catalog" or not name:
        return False, False, False, [], False

    has_person = False
    has_place = False
    has_pp_col = False
    forbidden_types: list[str] = []
    refs_im = (sc == "intake_meta")

    # 1. Custom types (composite, domain, range)
    ct_hit = _lookup_schema_obj(snap.custom_types, sc, name, cur_schema)
    if ct_hit is not None:
        (tsc, tname), entry = ct_hit
        if tsc == "intake_meta":
            refs_im = True
        key = ("type", tsc, tname)
        if key not in visited:
            visited.add(key)
            _tkind, base_type, attrs = entry  # type: ignore[misc]
            if is_person_named_relation(tname) or is_person_named_relation(tsc):
                has_person = True
            if is_place_column(tname) or is_place_column(tsc):
                has_place = True
            if is_single_column_person_and_place(tname):
                has_pp_col = True
            if base_type:
                if normalize_type_name(base_type) in FORBIDDEN_TYPES:
                    forbidden_types.append(base_type)
                bp, bl, bpp, bft, bim = _resolve_type_traits(base_type, tsc, snap, visited)
                has_person = has_person or bp
                has_place = has_place or bl
                has_pp_col = has_pp_col or bpp
                forbidden_types.extend(bft)
                refs_im = refs_im or bim
            for aname, atype in attrs.items():
                if is_person_column(aname):
                    has_person = True
                if is_place_column(aname):
                    has_place = True
                if is_single_column_person_and_place(aname):
                    has_pp_col = True
                if atype and normalize_type_name(atype) in FORBIDDEN_TYPES:
                    forbidden_types.append(atype)
                ap, al, app, aft, aim = _resolve_type_traits(atype, tsc, snap, visited)
                has_person = has_person or ap
                has_place = has_place or al
                has_pp_col = has_pp_col or app
                forbidden_types.extend(aft)
                refs_im = refs_im or aim
        return has_person, has_place, has_pp_col, forbidden_types, refs_im

    # 2. Implicit table or view row-type (e.g. `spine.graph_nodes`, `intake_meta.report_meta`)
    for rel_kind, mapping in (("table", snap.tables), ("view", snap.views)):
        rel_hit = _lookup_schema_obj(mapping, sc, name, cur_schema)
        if rel_hit is not None:
            (rsc, rname), cols = rel_hit
            if rsc == "intake_meta":
                refs_im = True
            key = (rel_kind, rsc, rname)
            if key not in visited:
                visited.add(key)
                if is_person_named_relation(rname) or is_person_named_relation(rsc):
                    has_person = True
                if is_place_column(rname) or is_place_column(rsc):
                    has_place = True
                if is_single_column_person_and_place(rname):
                    has_pp_col = True
                for cname, ctype in cols.items():  # type: ignore[union-attr]
                    if is_person_column(cname):
                        has_person = True
                    if is_place_column(cname):
                        has_place = True
                    if is_single_column_person_and_place(cname):
                        has_pp_col = True
                    if ctype and normalize_type_name(ctype) in FORBIDDEN_TYPES:
                        forbidden_types.append(ctype)
                    cp, cl, cpp, cft, cim = _resolve_type_traits(ctype, rsc, snap, visited)
                    has_person = has_person or cp
                    has_place = has_place or cl
                    has_pp_col = has_pp_col or cpp
                    forbidden_types.extend(cft)
                    refs_im = refs_im or cim
            return has_person, has_place, has_pp_col, forbidden_types, refs_im

    return has_person, has_place, has_pp_col, forbidden_types, refs_im


def _ddl_expr_is_owned_by_intake_meta(where: str) -> bool:
    """True when a `ddl_exprs` label belongs to an object inside `intake_meta`.
    Uses exact left-anchored owner-schema parsing (never substring search) so a
    quoted identifier like `spine."x:intake_meta.y"` cannot spoof ownership."""
    if where.startswith("live-"):
        _prefix, sep, rest = where.partition(":")
        if not sep:
            return False
        return rest.split(".", 1)[0] == "intake_meta"
    m = re.match(r"^[^:]+(?:::DO)*:(.*)$", where)
    if not m:
        return False
    rest = m.group(1)
    for kind_prefix in (
        "domain ",
        "view ",
        "ctas ",
        "index ",
        "rule ",
        "trigger ",
        "policy ",
        "statistics ",
        "partition ",
        "func-body ",
        "func-default ",
    ):
        if rest.startswith(kind_prefix):
            rest = rest[len(kind_prefix):]
            break
    return rest.split(".", 1)[0] == "intake_meta"


def finalize_snapshot(snap: SchemaSnapshot) -> None:
    """Run fixed-point closures over static parser registries:
    1. Propagate `INHERITS` / `PARTITION OF` columns from parents to children
       even when parent columns are added via later `ALTER TABLE`.
    2. Propagate `intake_meta` taint across overloaded functions, forward-declared
       calls, and late `ALTER FUNCTION ... SET search_path`, then re-check views.
    3. Propagate source relations across routines, views, CTAS tables, and rules,
       and propagate dynamic JSONB key-accessor wrappers transitively."""
    # 1. Table inheritance / partition column propagation
    if snap._table_parents:
        changed = True
        while changed:
            changed = False
            for child_key, parents in list(snap._table_parents.items()):
                if child_key not in snap.tables:
                    continue
                child_cols = snap.tables[child_key]
                for pkey in parents:
                    pcols = snap.tables.get(pkey)
                    if not pcols:
                        continue
                    for cname, ctype in pcols.items():
                        if cname not in child_cols or (not child_cols[cname] and ctype):
                            child_cols[cname] = ctype
                            changed = True

    # 1b. Typed tables `CREATE TABLE t OF <composite_type>` attribute propagation
    #     so later `ALTER TYPE ... ADD/ALTER ATTRIBUTE` updates table columns ([L1-3b]).
    if snap._table_of_type:
        for tbl_key, type_key in list(snap._table_of_type.items()):
            if tbl_key not in snap.tables:
                continue
            ct_entry = snap.custom_types.get(type_key)
            if ct_entry is not None:
                tbl_cols = snap.tables[tbl_key]
                for aname, atype in ct_entry[2].items():
                    if aname not in tbl_cols or (atype and tbl_cols[aname] != atype):
                        tbl_cols[aname] = atype

    # 2. Multi-pass function overload / forward-call / ALTER FUNCTION closure
    if snap._func_registry:
        im_tables = {tn for (sc, tn) in snap.tables if sc == "intake_meta"} | {
            "report_meta", "content_keys"
        }
        changed = True
        while changed:
            changed = False
            for (fsc, fname, _sig), info in snap._func_registry.items():
                if fsc == "intake_meta":
                    continue
                if info.get("refs_im"):
                    if (fsc, fname) not in snap.intake_meta_functions:
                        snap.intake_meta_functions.add((fsc, fname))
                        changed = True
                    continue
                fn_sp: list[str] = info.get("fn_sp", ["public"])  # type: ignore[assignment]
                sp_pinned: bool = bool(info.get("search_path_pinned", False))
                rest_toks: list[tuple[str, str]] = info.get("rest_toks", [])  # type: ignore[assignment]
                body_toks_list: list[list[tuple[str, str]]] = info.get("body_toks", [])  # type: ignore[assignment]
                im_in_sp = "intake_meta" in fn_sp
                def_sc = _default_schema(fn_sp)
                tainted = _statement_references_intake_meta(
                    rest_toks,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=im_in_sp,
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=def_sc,
                    scan_string_literals=True,
                    search_path_pinned=sp_pinned,
                )
                if not tainted:
                    for btoks in body_toks_list:
                        if _statement_references_intake_meta(
                            btoks,
                            intake_meta_tables=im_tables,
                            intake_meta_in_search_path=im_in_sp,
                            intake_meta_functions=snap.intake_meta_functions,
                            intake_meta_owned_functions=snap.intake_meta_owned_functions,
                            intake_meta_owned_operators=snap.intake_meta_owned_operators,
                            intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                            intake_meta_opclasses=snap.intake_meta_opclasses,
                            default_schema=def_sc,
                            scan_string_literals=True,
                            search_path_pinned=sp_pinned,
                        ):
                            tainted = True
                            break
                if tainted:
                    info["refs_im"] = True
                    snap.intake_meta_functions.add((fsc, fname))
                    changed = True

    # 3. Re-check registered views against final tainted function set
    if snap._view_registry:
        im_tables = {tn for (sc, tn) in snap.tables if sc == "intake_meta"} | {
            "report_meta", "content_keys"
        }
        for (vsc, vname), (qtoks, vsp) in snap._view_registry.items():
            if (vsc, vname) not in snap.views:
                continue
            if _statement_references_intake_meta(
                qtoks,
                intake_meta_tables=im_tables,
                intake_meta_in_search_path=("intake_meta" in vsp),
                intake_meta_functions=snap.intake_meta_functions,
                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                intake_meta_owned_operators=snap.intake_meta_owned_operators,
                intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                intake_meta_opclasses=snap.intake_meta_opclasses,
                default_schema=_default_schema(vsp),
            ):
                snap.view_intake_meta_refs.add((vsc, vname))

    # 4. Flag ANY inheritance/partition edge crossing the `intake_meta` wall in
    #    EITHER direction (`spine` child of `intake_meta` OR `intake_meta` child
    #    of `spine` — [P0-3]).
    for (csc, ctbl), parents in snap._table_parents.items():
        if (csc, ctbl) not in snap.tables:
            continue
        for psc, ptbl in parents:
            if (csc == "intake_meta") != (psc == "intake_meta"):
                snap.intake_meta_table_types.add(
                    (csc, ctbl, f"INHERITS/PARTITION OF {psc}.{ptbl}")
                )

    # 4b. Resolve user-defined operator & cast backing routines into registered
    #     views and routines ([P0-5b], [P1 L1-3]).
    if snap.operator_funcs or snap.cast_funcs:
        for (vsc, vname), (qtoks, vsp) in snap._view_registry.items():
            if (vsc, vname) in snap.views:
                snap.view_called_routines.setdefault((vsc, vname), set()).update(
                    _collect_operator_and_cast_routines(qtoks, snap, _default_schema(vsp))
                )
        for (fsc, fname, fsig), info in snap._func_registry.items():
            rinfo = snap.routines.get((fsc, fname, fsig))
            if rinfo is None:
                continue
            rcalls: set[tuple[str, str]] = rinfo.setdefault("called_routines", set())  # type: ignore[assignment]
            fn_sp: list[str] = info.get("fn_sp", [fsc, "public"])  # type: ignore[assignment]
            extra_tnames = _routine_signature_type_names(
                rinfo.get("params", []),  # type: ignore[arg-type]
                rinfo.get("out_cols", []),  # type: ignore[arg-type]
                str(rinfo.get("return_type", "") or ""),
            )
            for btoks in info.get("body_toks", []):  # type: ignore[union-attr]
                rcalls.update(
                    _collect_operator_and_cast_routines(
                        btoks, snap, _default_schema(fn_sp), extra_type_names=extra_tnames
                    )
                )

    # 5. Transitive closure over routines, views, CTAS tables, and rules:
    #    routine -> routine/view -> relation & write_targets, view/CTAS/rule ->
    #    routine/view -> relation, plus transitive dynamic JSONB key-accessor
    #    wrappers & operators ([P0-7a], [P0-5b/c], [P0-6a]).
    def _resolve_called_routine_sources(
        callee: tuple[str, str],
        caller_sc: str,
        by_name: dict[tuple[str, str], set[tuple[str, str]]],
    ) -> set[tuple[str, str]]:
        csc, cname = callee
        if csc:
            return by_name.get((csc, cname), set())
        out: set[tuple[str, str]] = set()
        for cand_sc in (caller_sc, "public"):
            if (cand_sc, cname) in by_name:
                out.update(by_name[(cand_sc, cname)])
        if not out:
            matches = [srcs for (_s, fn), srcs in by_name.items() if fn == cname]
            if len(matches) == 1:
                out.update(matches[0])
        return out

    if (
        snap.view_source_relations
        or snap.view_called_routines
        or snap.table_source_relations
        or snap.table_called_routines
        or snap.rules
        or snap.policies
        or snap.table_ddl_refs
        or snap.domain_ddl_refs
        or snap.routines
    ):
        changed = True
        while changed:
            changed = False
            # Aggregate routine source relations & write targets by (schema, func_name)
            routine_by_name: dict[tuple[str, str], set[tuple[str, str]]] = {}
            routine_writes_by_name: dict[tuple[str, str], set[tuple[str, str]]] = {}
            for (fsc, fname, _sig), rinfo in snap.routines.items():
                rsrcs: set[tuple[str, str]] = rinfo.setdefault("source_relations", set())  # type: ignore[assignment]
                rwrites: set[tuple[str, str]] = rinfo.setdefault("write_targets", set())  # type: ignore[assignment]
                routine_by_name.setdefault((fsc, fname), set()).update(rsrcs)
                routine_writes_by_name.setdefault((fsc, fname), set()).update(rwrites)

            # 5a. Routine -> view and routine -> routine propagation
            for (fsc, fname, _sig), rinfo in snap.routines.items():
                rsrcs = rinfo.setdefault("source_relations", set())  # type: ignore[assignment]
                rwrites = rinfo.setdefault("write_targets", set())  # type: ignore[assignment]
                rcalls: set[tuple[str, str]] = rinfo.get("called_routines", set())  # type: ignore[assignment]
                added_r: set[tuple[str, str]] = set()
                added_w: set[tuple[str, str]] = set()
                for skey in list(rsrcs):
                    if skey in snap.view_source_relations:
                        for tkey in snap.view_source_relations[skey]:
                            if tkey not in rsrcs:
                                added_r.add(tkey)
                for callee in rcalls:
                    for tkey in _resolve_called_routine_sources(callee, fsc, routine_by_name):
                        if tkey not in rsrcs:
                            added_r.add(tkey)
                    for wkey in _resolve_called_routine_sources(callee, fsc, routine_writes_by_name):
                        if wkey not in rwrites:
                            added_w.add(wkey)
                if added_r:
                    rsrcs.update(added_r)
                    routine_by_name.setdefault((fsc, fname), set()).update(added_r)
                    changed = True
                if added_w:
                    rwrites.update(added_w)
                    routine_writes_by_name.setdefault((fsc, fname), set()).update(added_w)
                    changed = True

            # 5b. View -> routine propagation
            for vkey, vcalls in snap.view_called_routines.items():
                if vkey not in snap.views:
                    continue
                vsrcs = snap.view_source_relations.setdefault(vkey, set())
                added_v: set[tuple[str, str]] = set()
                for callee in vcalls:
                    for tkey in _resolve_called_routine_sources(callee, vkey[0], routine_by_name):
                        if tkey not in vsrcs and tkey != vkey:
                            added_v.add(tkey)
                if added_v:
                    vsrcs.update(added_v)
                    changed = True

            # 5c. View -> view propagation
            for vkey, srcs in list(snap.view_source_relations.items()):
                added_vv: set[tuple[str, str]] = set()
                for skey in srcs:
                    if skey in snap.view_source_relations and skey != vkey:
                        for tkey in snap.view_source_relations[skey]:
                            if tkey not in srcs and tkey != vkey:
                                added_vv.add(tkey)
                if added_vv:
                    srcs.update(added_vv)
                    changed = True

            # 5d. CTAS / SELECT INTO table -> view/routine propagation ([P0-5a])
            for tkey in set(snap.table_source_relations) | set(snap.table_called_routines):
                if tkey not in snap.tables:
                    continue
                tsrcs = snap.table_source_relations.setdefault(tkey, set())
                added_t: set[tuple[str, str]] = set()
                for skey in list(tsrcs):
                    if skey in snap.view_source_relations:
                        for vt in snap.view_source_relations[skey]:
                            if vt not in tsrcs:
                                added_t.add(vt)
                for callee in snap.table_called_routines.get(tkey, set()):
                    for rt in _resolve_called_routine_sources(callee, tkey[0], routine_by_name):
                        if rt not in tsrcs:
                            added_t.add(rt)
                if added_t:
                    tsrcs.update(added_t)
                    changed = True

            # 5e. Non-`_RETURN` rules -> view/routine propagation ([P0-5c])
            for (rsc, rtbl, _rname), rinfo in snap.rules.items():
                rsrcs = rinfo.setdefault("source_relations", set())  # type: ignore[assignment]
                rwtargets: set[tuple[str, str]] = rinfo.setdefault("write_targets", set())  # type: ignore[assignment]
                rcalls = rinfo.get("called_routines", set())  # type: ignore[assignment]
                added_rl: set[tuple[str, str]] = set()
                added_rw: set[tuple[str, str]] = set()
                for skey in list(rsrcs):
                    if skey in snap.view_source_relations:
                        for vt in snap.view_source_relations[skey]:
                            if vt not in rsrcs:
                                added_rl.add(vt)
                for callee in rcalls:
                    for rt in _resolve_called_routine_sources(callee, rsc, routine_by_name):
                        if rt not in rsrcs:
                            added_rl.add(rt)
                    for wt in _resolve_called_routine_sources(callee, rsc, routine_writes_by_name):
                        if wt not in rwtargets:
                            added_rw.add(wt)
                if added_rl:
                    rsrcs.update(added_rl)
                    changed = True
                if added_rw:
                    rwtargets.update(added_rw)
                    changed = True

            # 5f. RLS policies -> view/routine propagation ([P0-5a])
            for (psc, ptbl, _polname), pinfo in snap.policies.items():
                psrcs: set[tuple[str, str]] = pinfo.setdefault("source_relations", set())  # type: ignore[assignment]
                pcalls: set[tuple[str, str]] = pinfo.get("called_routines", set())  # type: ignore[assignment]
                added_p: set[tuple[str, str]] = set()
                for skey in list(psrcs):
                    if skey in snap.view_source_relations:
                        for vt in snap.view_source_relations[skey]:
                            if vt not in psrcs:
                                added_p.add(vt)
                for callee in pcalls:
                    for rt in _resolve_called_routine_sources(callee, psc, routine_by_name):
                        if rt not in psrcs:
                            added_p.add(rt)
                if added_p:
                    psrcs.update(added_p)
                    changed = True

            # 5g. Table-level DDL expressions (CHECK/DEFAULT/INDEX/PARTITION) -> view/routine propagation ([P0-5a])
            for (tsc, _ttbl), entries in snap.table_ddl_refs.items():
                for _lbl, dcalls, drels in entries:
                    added_d: set[tuple[str, str]] = set()
                    for skey in list(drels):
                        if skey in snap.view_source_relations:
                            for vt in snap.view_source_relations[skey]:
                                if vt not in drels:
                                    added_d.add(vt)
                    for callee in dcalls:
                        for rt in _resolve_called_routine_sources(callee, tsc, routine_by_name):
                            if rt not in drels:
                                added_d.add(rt)
                    if added_d:
                        drels.update(added_d)
                        changed = True

            # 5h. Domain DEFAULT/CHECK expressions -> view/routine/parent-domain propagation ([P0-7])
            for (dsc, dname), (dom_calls, dom_rels) in list(snap.domain_ddl_refs.items()):
                added_dr: set[tuple[str, str]] = set()
                for skey in list(dom_rels):
                    if skey in snap.view_source_relations:
                        for vt in snap.view_source_relations[skey]:
                            if vt not in dom_rels:
                                added_dr.add(vt)
                for callee in dom_calls:
                    for rt in _resolve_called_routine_sources(callee, dsc, routine_by_name):
                        if rt not in dom_rels:
                            added_dr.add(rt)
                if added_dr:
                    dom_rels.update(added_dr)
                    changed = True

    # 6. Transitive closure of dynamic JSONB key-accessor user routines & operators ([P0-7a], [P0-6a/c])
    if snap.routines:
        for (fsc, fname, fsig), rinfo in snap.routines.items():
            if not rinfo.get("is_jsonb_accessor"):
                rparams: list[tuple[str, str]] = rinfo.get("params", [])  # type: ignore[assignment]
                if any(_type_contains_json_or_hstore(pt, fsc, snap) for _, pt in rparams):
                    reg = snap._func_registry.get((fsc, fname, fsig))
                    if reg is not None:
                        for btoks in reg.get("body_toks", []):  # type: ignore[union-attr]
                            if _body_is_dynamic_jsonb_key_accessor(btoks, has_json_param=True):
                                rinfo["is_jsonb_accessor"] = True
                                break
            if rinfo.get("is_jsonb_accessor"):
                snap.jsonb_key_accessor_funcs.add((fsc, fname))
        changed = True
        while changed:
            changed = False
            accessor_names = {fn for (_s, fn) in snap.jsonb_key_accessor_funcs}
            for (fsc, fname, _sig), rinfo in snap.routines.items():
                if (fsc, fname) in snap.jsonb_key_accessor_funcs:
                    continue
                rcalls: set[tuple[str, str]] = rinfo.get("called_routines", set())  # type: ignore[assignment]
                if any(
                    (csc, cname) in snap.jsonb_key_accessor_funcs
                    or (not csc and (cname in accessor_names))
                    for csc, cname in rcalls
                ):
                    snap.jsonb_key_accessor_funcs.add((fsc, fname))
                    changed = True
    if snap.operator_funcs and snap.jsonb_key_accessor_funcs:
        accessor_names = {fn for (_s, fn) in snap.jsonb_key_accessor_funcs}
        for (osc, osym), ofns in snap.operator_funcs.items():
            if any(
                (fsc, fnm) in snap.jsonb_key_accessor_funcs
                or (not fsc and fnm in accessor_names)
                for (fsc, fnm) in ofns
            ):
                snap.jsonb_key_accessor_ops.add((osc, osym))


@functools.lru_cache(maxsize=8192)
def _audit_single_ddl_expr(
    where: str,
    expr: str,
    owned_im: bool,
    is_accessor_routine: bool,
    skip_dynamic_jsonb: bool,
    accessor_funcs: frozenset[tuple[str, str]],
    accessor_key_slots: frozenset[tuple[str, str, frozenset[int], frozenset[str]]],
    accessor_ops: frozenset[tuple[str, str]],
    im_funcs: frozenset[tuple[str, str]],
    im_owned_funcs: frozenset[str],
    im_owned_ops: frozenset[str],
    im_owned_opclasses: frozenset[str],
    im_opclasses: frozenset[tuple[str, str]],
) -> tuple[str, ...]:
    """Pure memoized single-DDL-expression audit (exact same rules as inline
    loop; avoids re-auditing identical baseline expressions across mutation
    self-tests)."""
    out: list[str] = []
    expr_toks = _fold_static_string_exprs(tokenize_sql(expr))
    extracted_keys = _extract_keys_from_tokens(
        expr_toks,
        jsonb_accessor_funcs=accessor_funcs,  # type: ignore[arg-type]
        jsonb_accessor_ops=accessor_ops,  # type: ignore[arg-type]
    )
    if is_accessor_routine:
        for tk_kind, tk_val in expr_toks:
            if tk_kind in ("string", "dollar_str") and tk_val:
                extracted_keys.append(tk_val)
                if tk_val.lstrip().startswith("$") or "$." in tk_val or "@." in tk_val:
                    extracted_keys.extend(_extract_jsonpath_keys(tk_val))
                if tk_val.strip().startswith("{") and tk_val.strip().endswith("}"):
                    extracted_keys.extend(_parse_pg_text_array_literal(tk_val))
    for key in extracted_keys:
        if reason := check_forbidden_name(key):
            out.append(f"[B-jsonb-ddl] {where}: JSONB key {key!r}: {reason}")
        elif is_device_meta_name(key) and not owned_im:
            out.append(
                f"[B-jsonb-ddl] {where}: JSONB key {key!r} exposes device_meta "
                f"outside sequestered {SEQUESTERED_DEVICE_META_TABLE[0]}."
                f"{SEQUESTERED_DEVICE_META_TABLE[1]}"
            )
    if not owned_im and not skip_dynamic_jsonb:
        for dyn_snip in _find_dynamic_jsonb_key_exprs(
            expr_toks,
            jsonb_accessor_key_slots=accessor_key_slots,
            jsonb_accessor_ops=accessor_ops,  # type: ignore[arg-type]
        ):
            out.append(
                f"[B-jsonb-ddl] {where}: non-literal dynamic JSONB key expression "
                f"{dyn_snip!r} bypasses static key audit"
            )
    if not owned_im and _statement_references_intake_meta(
        expr_toks,
        intake_meta_functions=im_funcs,  # type: ignore[arg-type]
        intake_meta_owned_functions=im_owned_funcs,  # type: ignore[arg-type]
        intake_meta_owned_operators=im_owned_ops,  # type: ignore[arg-type]
        intake_meta_owned_opclasses=im_owned_opclasses,  # type: ignore[arg-type]
        intake_meta_opclasses=im_opclasses,  # type: ignore[arg-type]
    ):
        out.append(
            f"[D-intake-meta-expr] {where}: DDL expression references "
            "sequestered schema `intake_meta`"
        )
    return tuple(out)


def audit_schema(
    snap: SchemaSnapshot,
    *,
    require_allowlist_present: bool = True,
) -> list[str]:
    """Run ALL four no-person-location invariants over `snap`.
    Returns a sorted list of violation messages (empty == clean)."""
    finalize_snapshot(snap)
    violations: list[str] = []

    # ── Schema-name audit (Invariant B & C) ──────────────────────────────────
    all_schemas: set[str] = (
        set(snap.schemas)
        | {sc for sc, _ in snap.tables}
        | {sc for sc, _ in snap.views}
        | {sc for sc, _ in snap.custom_types}
    )
    for sc in sorted(all_schemas):
        if reason := check_forbidden_name(sc):
            violations.append(f"[B-schema-name] schema {sc}: {reason}")
        if is_single_column_person_and_place(sc):
            violations.append(
                f"[C-person-place-schema] schema {sc} encodes both person and place"
            )

    # ── Invariant A: No spatial / geometric / network-tracking extensions or types ──
    for ext in sorted(snap.extensions):
        if ext.lower() in FORBIDDEN_EXTENSIONS:
            violations.append(
                f"[A-extension] forbidden spatial/location extension {ext!r}"
            )

    comp_is_person_map: dict[tuple[str, str], bool] = {}
    comp_is_place_map: dict[tuple[str, str], bool] = {}

    for (sc, tname), (tkind, base_type, attrs) in sorted(snap.custom_types.items()):
        if normalize_type_name(tname) in FORBIDDEN_TYPES:
            violations.append(
                f"[A-type] forbidden spatial/location custom type {sc}.{tname}"
            )
        if reason := check_forbidden_name(tname):
            violations.append(
                f"[B-type-name] custom type {sc}.{tname}: {reason}"
            )
        base_is_person = False
        base_is_place = False
        if base_type:
            if normalize_type_name(base_type) in FORBIDDEN_TYPES:
                tag = "[A-range]" if tkind == "range" else "[A-domain]"
                violations.append(
                    f"{tag} {tkind} {sc}.{tname} wraps forbidden type {base_type!r}"
                )
            bp, bl, bpp, bft, bim = _resolve_type_traits(base_type, sc, snap)
            base_is_person = bp
            base_is_place = bl
            if bpp:
                violations.append(
                    f"[C-person-place-col] {tkind} {sc}.{tname} wraps type "
                    f"{base_type!r} carrying both person and place"
                )
            if bft:
                tag = "[A-range]" if tkind == "range" else "[A-domain]"
                violations.append(
                    f"{tag} {tkind} {sc}.{tname} transitively wraps forbidden type {bft[0]!r}"
                )
            if bim and sc != "intake_meta":
                violations.append(
                    f"[D-intake-meta-type] {tkind} {sc}.{tname} wraps sequestered "
                    f"`intake_meta` type {base_type!r}"
                )
        comp_person_attrs: list[str] = []
        comp_place_attrs: list[str] = []
        for attr_name, attr_type in sorted(attrs.items()):
            if attr_type and normalize_type_name(attr_type) in FORBIDDEN_TYPES:
                violations.append(
                    f"[A-composite] {sc}.{tname}.{attr_name} has forbidden type {attr_type!r}"
                )
            if reason := check_forbidden_name(attr_name):
                violations.append(
                    f"[B-composite-attr] {sc}.{tname}.{attr_name}: {reason}"
                )
            if is_device_meta_name(attr_name) and sc != "intake_meta":
                violations.append(
                    f"[B-device-meta] composite type {sc}.{tname}.{attr_name} "
                    f"places device_meta outside sequestered "
                    f"{SEQUESTERED_DEVICE_META_TABLE[0]}.{SEQUESTERED_DEVICE_META_TABLE[1]}"
                )
            if is_single_column_person_and_place(attr_name):
                violations.append(
                    f"[C-person-place-col] composite type {sc}.{tname}.{attr_name} "
                    "encodes both person and place in one attribute"
                )
            a_person = is_person_column(attr_name)
            a_place = is_place_column(attr_name)
            if attr_type:
                tp, tl, tpp, tft, tim = _resolve_type_traits(attr_type, sc, snap)
                if tft:
                    violations.append(
                        f"[A-composite] {sc}.{tname}.{attr_name} transitively wraps "
                        f"forbidden type {tft[0]!r}"
                    )
                if tim and sc != "intake_meta":
                    violations.append(
                        f"[D-intake-meta-type] composite type {sc}.{tname}.{attr_name} "
                        f"embeds sequestered `intake_meta` type {attr_type!r}"
                    )
                if tpp:
                    violations.append(
                        f"[C-person-place-col] composite type {sc}.{tname}.{attr_name} "
                        f"type {attr_type!r} encodes both person and place"
                    )
                a_person = a_person or tp
                a_place = a_place or tl
            if a_person:
                comp_person_attrs.append(attr_name)
            if a_place:
                comp_place_attrs.append(attr_name)
        comp_is_person = bool(comp_person_attrs) or base_is_person or is_person_named_relation(tname) or is_person_named_relation(sc)
        comp_is_place = bool(comp_place_attrs) or base_is_place or is_place_column(tname) or is_place_column(sc)
        comp_is_person_map[(sc, tname)] = comp_is_person
        comp_is_place_map[(sc, tname)] = comp_is_place
        if comp_is_person and sc == "intake_meta":
            who = comp_person_attrs or [f"<type:{sc}.{tname}>"]
            violations.append(
                f"[D-intake-meta-person] composite type {sc}.{tname} places person "
                f"attribute(s) {who} inside sequestered schema `intake_meta`"
            )
        if comp_is_person and comp_is_place:
            who = comp_person_attrs or [f"<type:{sc}.{tname}>"]
            where_place = comp_place_attrs or [f"<type:{sc}.{tname}>"]
            violations.append(
                f"[C-person-place] composite type {sc}.{tname} combines person "
                f"{who} with place/location attributes {where_place}"
            )

    table_is_person: dict[tuple[str, str], bool] = {}
    table_is_place: dict[tuple[str, str], bool] = {}
    table_person_cols: dict[tuple[str, str], set[str]] = {}
    table_is_person_named: dict[tuple[str, str], bool] = {}
    table_is_intake_meta: dict[tuple[str, str], bool] = {}
    view_is_person: dict[tuple[str, str], bool] = {}
    view_is_place: dict[tuple[str, str], bool] = {}

    def _audit_relation(kind: str, sc: str, rname: str, cols: dict[str, str]) -> None:
        if reason := check_forbidden_name(rname):
            violations.append(f"[B-{kind}-name] {sc}.{rname}: {reason}")

        person_cols: list[str] = []
        place_cols: list[str] = []
        has_dev_meta = False

        for cname, ctype in sorted(cols.items()):
            # Invariant A: column type (direct and via custom/row types)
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
            # Sequestration of `device_meta` (and variants) to `intake_meta.report_meta` only
            if is_device_meta_name(cname):
                has_dev_meta = True
                if kind != "table" or (sc, rname) != SEQUESTERED_DEVICE_META_TABLE:
                    violations.append(
                        f"[B-device-meta] {kind} {sc}.{rname}.{cname} places device_meta "
                        f"outside sequestered {SEQUESTERED_DEVICE_META_TABLE[0]}."
                        f"{SEQUESTERED_DEVICE_META_TABLE[1]}"
                    )
            # Single-column person+place (e.g. `person_room`, `member_building`)
            if is_single_column_person_and_place(cname):
                violations.append(
                    f"[C-person-place-col] {kind} {sc}.{rname}.{cname} encodes "
                    "both person and place in a single column"
                )
            col_is_person = is_person_column(cname)
            col_is_place = is_place_column(cname)
            if ctype:
                tp, tl, tpp, tft, tim = _resolve_type_traits(ctype, sc, snap)
                if tft:
                    violations.append(
                        f"[A-col-type] {kind} {sc}.{rname}.{cname} uses type {ctype!r} "
                        f"wrapping forbidden type {tft[0]!r}"
                    )
                if tim and sc != "intake_meta":
                    violations.append(
                        f"[D-intake-meta-type] {kind} {sc}.{rname}.{cname} embeds "
                        f"sequestered `intake_meta` type {ctype!r}"
                    )
                if tpp:
                    violations.append(
                        f"[C-person-place-col] {kind} {sc}.{rname}.{cname} uses type "
                        f"{ctype!r} carrying both person and place"
                    )
                col_is_person = col_is_person or tp
                col_is_place = col_is_place or tl
            if col_is_person:
                person_cols.append(cname)
            if col_is_place:
                place_cols.append(cname)

        # Invariant C & D: person-identifying + place OR person inside `intake_meta` ([P0-4a])
        rel_is_person = is_person_named_relation(rname) or is_person_named_relation(sc)
        rel_is_place = is_place_column(rname) or is_place_column(sc)
        if kind == "table":
            table_is_person[(sc, rname)] = bool(person_cols) or rel_is_person
            table_is_place[(sc, rname)] = bool(place_cols) or rel_is_place
            table_person_cols[(sc, rname)] = set(person_cols) | (
                {"<relation>"} if rel_is_person else set()
            )
            table_is_person_named[(sc, rname)] = rel_is_person
            table_is_intake_meta[(sc, rname)] = (sc == "intake_meta") or has_dev_meta
        elif kind == "view":
            view_is_person[(sc, rname)] = bool(person_cols) or rel_is_person
            view_is_place[(sc, rname)] = bool(place_cols) or rel_is_place
        if sc == "intake_meta" and (person_cols or rel_is_person):
            who = person_cols or [f"<relation:{sc}.{rname}>"]
            violations.append(
                f"[D-intake-meta-person] {kind} {sc}.{rname} places person "
                f"column(s) {who} inside sequestered schema `intake_meta`"
            )
        if (person_cols or rel_is_person) and (place_cols or rel_is_place):
            who = person_cols or [f"<relation:{sc}.{rname}>"]
            effective_place = place_cols or [f"<relation:{sc}.{rname}>"]
            if kind == "table" and (sc, rname) in ALLOWED_PERSON_PLACE_COLUMNS:
                allowed_place_cols = ALLOWED_PERSON_PLACE_COLUMNS[(sc, rname)][0]
                unexpected = sorted(set(effective_place) - allowed_place_cols)
                if unexpected:
                    violations.append(
                        f"[C-person-place] table {sc}.{rname} carries person "
                        f"{who} alongside unallowlisted place column(s) "
                        f"{unexpected} (allowlist permits only {sorted(allowed_place_cols)})"
                    )
            else:
                violations.append(
                    f"[C-person-place] {kind} {sc}.{rname} combines person "
                    f"{who} with place/location columns {effective_place}"
                )

    for (sc, tname), cols in sorted(snap.tables.items()):
        _audit_relation("table", sc, tname, cols)

    for (sc, vname), cols in sorted(snap.views.items()):
        _audit_relation("view", sc, vname, cols)

    def _is_intake_meta_rel(rel: tuple[str, str]) -> bool:
        return rel[0] == "intake_meta" or table_is_intake_meta.get(rel, False)

    # Pre-index routine sources & DML write-targets so chained trigger/rule
    # write-target taint propagates transitively before auditing views/CTAS/
    # routines/rules/triggers ([P0-5c]).
    routine_sources_by_name: dict[tuple[str, str], set[tuple[str, str]]] = {}
    routine_writes_by_name: dict[tuple[str, str], set[tuple[str, str]]] = {}
    routine_mutates_new_by_name: dict[tuple[str, str], bool] = {}
    for (fsc, fname, _fsig), rinfo in snap.routines.items():
        routine_sources_by_name.setdefault((fsc, fname), set()).update(
            rinfo.get("source_relations", set())  # type: ignore[arg-type]
        )
        routine_writes_by_name.setdefault((fsc, fname), set()).update(
            rinfo.get("write_targets", set())  # type: ignore[arg-type]
        )
        if rinfo.get("mutates_new"):
            routine_mutates_new_by_name[(fsc, fname)] = True

    eff_table_is_person: dict[tuple[str, str], bool] = dict(table_is_person)
    eff_table_is_place: dict[tuple[str, str], bool] = dict(table_is_place)
    trigger_tainted_person: set[tuple[str, str]] = set()

    def _trigger_joint_rels_and_writes(
        tsc: str, ttbl: str, tinfo: dict[str, object]
    ) -> tuple[set[tuple[str, str]], set[tuple[str, str]]]:
        fn_pair: tuple[str, str] = tinfo.get("func", ("", ""))  # type: ignore[assignment]
        when_rels: set[tuple[str, str]] = tinfo.get("when_relations", set())  # type: ignore[assignment]
        when_routines: set[tuple[str, str]] = tinfo.get("when_routines", set())  # type: ignore[assignment]
        jrels: set[tuple[str, str]] = {(tsc, ttbl)} | set(when_rels)
        writes: set[tuple[str, str]] = set()
        if fn_pair[1]:
            if fn_pair in routine_sources_by_name:
                jrels.update(routine_sources_by_name[fn_pair])
                writes.update(routine_writes_by_name.get(fn_pair, set()))
                if routine_mutates_new_by_name.get(fn_pair):
                    writes.add((tsc, ttbl))
            elif not fn_pair[0]:
                for cand_sc in (tsc, "public"):
                    if (cand_sc, fn_pair[1]) in routine_sources_by_name:
                        jrels.update(routine_sources_by_name[(cand_sc, fn_pair[1])])
                        writes.update(routine_writes_by_name.get((cand_sc, fn_pair[1]), set()))
                        if routine_mutates_new_by_name.get((cand_sc, fn_pair[1])):
                            writes.add((tsc, ttbl))
        for wc_sc, wc_fn in when_routines:
            if wc_sc and (wc_sc, wc_fn) in routine_sources_by_name:
                jrels.update(routine_sources_by_name[(wc_sc, wc_fn)])
            elif not wc_sc:
                for cand_sc in (tsc, "public"):
                    if (cand_sc, wc_fn) in routine_sources_by_name:
                        jrels.update(routine_sources_by_name[(cand_sc, wc_fn)])
        for skey in list(jrels):
            if skey in snap.view_source_relations:
                jrels.update(snap.view_source_relations[skey])
        return jrels, writes

    if snap.triggers or snap.rules:
        taint_changed = True
        while taint_changed:
            taint_changed = False
            for (tsc, ttbl, _tgname), tinfo in snap.triggers.items():
                fn_pair = tinfo.get("func", ("", ""))  # type: ignore[assignment]
                jrels, writes = _trigger_joint_rels_and_writes(tsc, ttbl, tinfo)
                if not writes:
                    continue
                if jrels == {(tsc, ttbl)} and (tsc, ttbl) in ALLOWED_PERSON_PLACE_COLUMNS:
                    continue
                auth_pin = ALLOWED_AUTHORITY_TRIGGER_ROUTINES.get(fn_pair)  # type: ignore[arg-type]
                if auth_pin is not None and (tsc, ttbl) == auth_pin[1] and jrels <= auth_pin[2]:
                    continue
                has_p = any(eff_table_is_person.get(s, False) or comp_is_person_map.get(s, False) for s in jrels)
                has_l = any(eff_table_is_place.get(s, False) or comp_is_place_map.get(s, False) for s in jrels)
                for w in writes:
                    if (w in snap.tables or w in snap.views) and w not in ALLOWED_PERSON_PLACE_COLUMNS:
                        if has_p:
                            trigger_tainted_person.add(w)
                            if not eff_table_is_person.get(w, False):
                                eff_table_is_person[w] = True
                                taint_changed = True
                        if has_l and not eff_table_is_place.get(w, False):
                            eff_table_is_place[w] = True
                            taint_changed = True
            for (rsc, rtbl, _rname), rinfo in snap.rules.items():
                rsrcs_rl: set[tuple[str, str]] = rinfo.get("source_relations", set())  # type: ignore[assignment]
                rwtargets: set[tuple[str, str]] = rinfo.get("write_targets", set())  # type: ignore[assignment]
                if not rwtargets:
                    continue
                has_p = any(eff_table_is_person.get(s, False) or comp_is_person_map.get(s, False) for s in rsrcs_rl)
                has_l = any(eff_table_is_place.get(s, False) or comp_is_place_map.get(s, False) for s in rsrcs_rl)
                for w in rwtargets:
                    if (w in snap.tables or w in snap.views) and w not in ALLOWED_PERSON_PLACE_COLUMNS:
                        if has_p:
                            trigger_tainted_person.add(w)
                            if not eff_table_is_person.get(w, False):
                                eff_table_is_person[w] = True
                                taint_changed = True
                        if has_l and not eff_table_is_place.get(w, False):
                            eff_table_is_place[w] = True
                            taint_changed = True

    # ── Invariant C: Views / matviews joining person + place tables/rowtypes OR
    #    coupling view name/columns with opposite-domain sources ([P0-5g]) ──
    # No single-table allowlist waiver ([P0-5b]): 0 landed views touch allowlisted person+place tables.
    for (vsc, vname), srcs in sorted(snap.view_source_relations.items()):
        if (vsc, vname) not in snap.views:
            continue
        person_srcs = sorted(
            s for s in srcs if eff_table_is_person.get(s, False) or comp_is_person_map.get(s, False)
        )
        place_srcs = sorted(
            s for s in srcs if eff_table_is_place.get(s, False) or comp_is_place_map.get(s, False)
        )
        im_srcs = sorted(s for s in srcs if _is_intake_meta_rel(s))
        v_has_p = bool(person_srcs) or view_is_person.get((vsc, vname), False)
        v_has_l = bool(place_srcs) or view_is_place.get((vsc, vname), False)
        if v_has_p and v_has_l:
            p_lbl = [f"{s}.{t}" for s, t in person_srcs] or [f"<view:{vsc}.{vname}>"]
            l_lbl = [f"{s}.{t}" for s, t in place_srcs] or [f"<view:{vsc}.{vname}>"]
            violations.append(
                f"[C-person-place-view] view {vsc}.{vname} couples person "
                f"{p_lbl} with place {l_lbl}"
            )
        if (person_srcs or view_is_person.get((vsc, vname), False)) and im_srcs:
            p_lbl = [f"{s}.{t}" for s, t in person_srcs] or [f"<view:{vsc}.{vname}>"]
            im_lbl = [f"{s}.{t}" for s, t in im_srcs]
            violations.append(
                f"[D-intake-meta-person] view {vsc}.{vname} couples person "
                f"relation(s) {p_lbl} with sequestered `intake_meta` relation(s) {im_lbl}"
            )

    # ── Invariant C: CTAS / SELECT INTO source-query coupling ([P0-5a], [P0-5g]) ──
    for (tsc, tname), srcs in sorted(snap.table_source_relations.items()):
        if (tsc, tname) not in snap.tables:
            continue
        person_srcs = sorted(
            s for s in srcs if eff_table_is_person.get(s, False) or comp_is_person_map.get(s, False)
        )
        place_srcs = sorted(
            s for s in srcs if eff_table_is_place.get(s, False) or comp_is_place_map.get(s, False)
        )
        im_srcs = sorted(s for s in srcs if _is_intake_meta_rel(s))
        ctas_has_p = bool(person_srcs) or eff_table_is_person.get((tsc, tname), False)
        ctas_has_l = bool(place_srcs) or eff_table_is_place.get((tsc, tname), False)
        if ctas_has_p and ctas_has_l:
            p_lbl = [f"{s}.{t}" for s, t in person_srcs] or [f"<table:{tsc}.{tname}>"]
            l_lbl = [f"{s}.{t}" for s, t in place_srcs] or [f"<table:{tsc}.{tname}>"]
            violations.append(
                f"[C-person-place-ctas] table {tsc}.{tname} (CTAS/SELECT INTO) couples "
                f"person {p_lbl} with place {l_lbl}"
            )
        if (person_srcs or eff_table_is_person.get((tsc, tname), False)) and im_srcs:
            p_lbl = [f"{s}.{t}" for s, t in person_srcs] or [f"<table:{tsc}.{tname}>"]
            im_lbl = [f"{s}.{t}" for s, t in im_srcs]
            violations.append(
                f"[D-intake-meta-person] table {tsc}.{tname} (CTAS/SELECT INTO) couples "
                f"person relation(s) {p_lbl} with sequestered `intake_meta` relation(s) {im_lbl}"
            )

    # ── Cross-table Foreign Key audit (Invariant C & Invariant D) ────────────
    fk_inh_adj: dict[tuple[str, str], set[tuple[str, str]]] = {}
    for fk in sorted(snap.foreign_keys):
        src_sc, src_tbl, conname, dst_sc, dst_tbl, src_cols = fk
        if (src_sc, src_tbl) != (dst_sc, dst_tbl):
            # Per-column (NEVER per-table) allowlist skip for transitive FK reachability ([P0-5d])
            allowed_src_cols = ALLOWED_PERSON_PLACE_COLUMNS.get(
                (src_sc, src_tbl), (frozenset(), "")
            )[0]
            if not (allowed_src_cols and src_cols and set(src_cols) <= allowed_src_cols):
                fk_inh_adj.setdefault((src_sc, src_tbl), set()).add((dst_sc, dst_tbl))
        # [D-intake-meta-fk]: no FK may cross the `intake_meta` boundary
        if (src_sc == "intake_meta") != (dst_sc == "intake_meta"):
            violations.append(
                f"[D-intake-meta-fk] foreign key {conname} on {src_sc}.{src_tbl} "
                f"references {dst_sc}.{dst_tbl} across the `intake_meta` sequestration wall"
            )
        # [C-person-place-fk]: uses `eff_table_is_person` / `eff_table_is_place`
        # so trigger/rule-tainted mirror tables cannot bridge via FK ([P0-5c]).
        src_is_p = eff_table_is_person.get((src_sc, src_tbl), False)
        src_is_l = eff_table_is_place.get((src_sc, src_tbl), False)
        dst_is_p = eff_table_is_person.get((dst_sc, dst_tbl), False)
        dst_is_l = eff_table_is_place.get((dst_sc, dst_tbl), False)
        if src_is_p and dst_is_l and (src_sc, src_tbl) != (dst_sc, dst_tbl):
            allowed = ALLOWED_PERSON_PLACE_COLUMNS.get((src_sc, src_tbl), (frozenset(), ""))[0]
            if not (src_cols and set(src_cols) <= allowed):
                violations.append(
                    f"[C-person-place-fk] foreign key {conname} links person table "
                    f"{src_sc}.{src_tbl} to place table {dst_sc}.{dst_tbl}"
                )
        elif src_is_l and dst_is_p and (src_sc, src_tbl) != (dst_sc, dst_tbl):
            gov_fk = ALLOWED_PLACE_GOVERNANCE_FKS.get(
                (src_sc, src_tbl, conname, dst_sc, dst_tbl)
            )
            gov_ok = (
                gov_fk is not None
                and table_person_cols.get((dst_sc, dst_tbl), set()) <= gov_fk[0]
                and (dst_sc, dst_tbl) not in trigger_tainted_person
            )
            if (src_sc, src_tbl) not in ALLOWED_PERSON_PLACE_COLUMNS and not gov_ok:
                violations.append(
                    f"[C-person-place-fk] foreign key {conname} links place table "
                    f"{src_sc}.{src_tbl} to person table {dst_sc}.{dst_tbl}"
                )

    for child_key, parents in snap._table_parents.items():
        for pkey in parents:
            if pkey != child_key:
                fk_inh_adj.setdefault(child_key, set()).add(pkey)

    def _is_pure_governance_stamp_table(tkey: tuple[str, str]) -> bool:
        if tkey in trigger_tainted_person:
            return False
        entry = ALLOWED_GOVERNANCE_STAMP_TABLES.get(tkey)
        return entry is not None and table_person_cols.get(tkey, set()) <= entry[0]

    # [P0-2] + [P0-4] + [P0-5c/d]: Transitive FK + INHERITS reachability using
    # `eff_table_is_person` / `eff_table_is_place` and per-column allowlist
    # filtering (NEVER skipping entire allowlisted tables like `memberships`).
    for src_key in sorted(fk_inh_adj):
        src_sc, src_tbl = src_key
        reachable: set[tuple[str, str]] = set()
        queue = list(fk_inh_adj[src_key])
        while queue:
            nxt = queue.pop()
            if nxt in reachable or nxt == src_key:
                continue
            reachable.add(nxt)
            for nb in fk_inh_adj.get(nxt, ()):
                if nb not in reachable and nb != src_key:
                    queue.append(nb)
        p_reach = sorted(
            f"{r[0]}.{r[1]}"
            for r in reachable
            if eff_table_is_person.get(r, False) and not _is_pure_governance_stamp_table(r)
        )
        l_reach = sorted(
            f"{r[0]}.{r[1]}"
            for r in reachable
            if eff_table_is_place.get(r, False)
        )
        if p_reach and l_reach:
            violations.append(
                f"[C-person-place-fk] junction table {src_sc}.{src_tbl} links "
                f"person table(s) {p_reach} and place table(s) "
                f"{l_reach} via foreign keys/inheritance"
            )
        elif eff_table_is_person.get(src_key, False) and not _is_pure_governance_stamp_table(src_key) and l_reach:
            violations.append(
                f"[C-person-place-fk] person table {src_sc}.{src_tbl} transitively "
                f"links to place table(s) {l_reach} via foreign keys/inheritance"
            )
        elif (
            src_key not in ALLOWED_PERSON_PLACE_COLUMNS
            and eff_table_is_place.get(src_key, False)
            and p_reach
        ):
            violations.append(
                f"[C-person-place-fk] place table {src_sc}.{src_tbl} transitively "
                f"links to person table(s) {p_reach} via foreign keys/inheritance"
            )

    # ── Routine & Aggregate Audit across ALL 4 Invariants (A, B, C, D) ───────
    routine_sig_is_person: dict[tuple[str, str], bool] = {}
    routine_sig_is_place: dict[tuple[str, str], bool] = {}
    for (fsc, fname, fsig), rinfo in sorted(snap.routines.items()):
        rkind = str(rinfo.get("kind", "function"))
        rlabel = f"{rkind} {fsc}.{fname}{fsig}"
        if reason := check_forbidden_name(fname):
            violations.append(f"[B-func-name] {rlabel}: {reason}")
        if is_device_meta_name(fname) and fsc != "intake_meta":
            violations.append(
                f"[B-device-meta] {rlabel} exposes device_meta outside sequestered "
                f"{SEQUESTERED_DEVICE_META_TABLE[0]}.{SEQUESTERED_DEVICE_META_TABLE[1]}"
            )
        if is_single_column_person_and_place(fname):
            violations.append(
                f"[C-person-place-col] {rlabel} encodes both person and place in routine name"
            )

        fn_person_cols: list[str] = []
        fn_place_cols: list[str] = []
        rparams: list[tuple[str, str]] = rinfo.get("params", [])  # type: ignore[assignment]
        rout_cols: list[tuple[str, str]] = rinfo.get("out_cols", [])  # type: ignore[assignment]
        ret_type = str(rinfo.get("return_type", "") or "")

        for role_lbl, items in (("param", rparams), ("output", rout_cols)):
            for pname, ptype in items:
                if ptype:
                    if normalize_type_name(ptype) in FORBIDDEN_TYPES:
                        violations.append(
                            f"[A-func-type] {rlabel} {role_lbl} {pname or '<unnamed>'} "
                            f"uses forbidden type {ptype!r}"
                        )
                    tp, tl, tpp, tft, tim = _resolve_type_traits(ptype, fsc, snap)
                    if tft:
                        violations.append(
                            f"[A-func-type] {rlabel} {role_lbl} {pname or '<unnamed>'} "
                            f"wraps forbidden type {tft[0]!r}"
                        )
                    if tim and fsc != "intake_meta":
                        violations.append(
                            f"[D-intake-meta-type] {rlabel} {role_lbl} {pname or '<unnamed>'} "
                            f"references sequestered `intake_meta` type {ptype!r}"
                        )
                    if tpp:
                        violations.append(
                            f"[C-person-place-col] {rlabel} {role_lbl} {pname or '<unnamed>'} "
                            f"uses type {ptype!r} carrying both person and place"
                        )
                    if tp:
                        fn_person_cols.append(pname or f"<{role_lbl}:{ptype}>")
                    if tl:
                        fn_place_cols.append(pname or f"<{role_lbl}:{ptype}>")
                if pname:
                    if reason := check_forbidden_name(pname):
                        violations.append(
                            f"[B-func-param] {rlabel} {role_lbl} {pname}: {reason}"
                        )
                    if is_device_meta_name(pname) and fsc != "intake_meta":
                        violations.append(
                            f"[B-device-meta] {rlabel} {role_lbl} {pname} exposes device_meta "
                            f"outside sequestered {SEQUESTERED_DEVICE_META_TABLE[0]}."
                            f"{SEQUESTERED_DEVICE_META_TABLE[1]}"
                        )
                    if is_single_column_person_and_place(pname):
                        violations.append(
                            f"[C-person-place-col] {rlabel} {role_lbl} {pname} "
                            "encodes both person and place"
                        )
                    if is_person_column(pname):
                        fn_person_cols.append(pname)
                    if is_place_column(pname):
                        fn_place_cols.append(pname)

        if ret_type:
            ret_clean = re.sub(r"^SETOF\s+", "", ret_type.strip(), flags=re.IGNORECASE)
            if normalize_type_name(ret_clean) in FORBIDDEN_TYPES:
                violations.append(
                    f"[A-func-type] {rlabel} returns forbidden type {ret_type!r}"
                )
            tp, tl, tpp, tft, tim = _resolve_type_traits(ret_clean, fsc, snap)
            if tft:
                violations.append(
                    f"[A-func-type] {rlabel} return type {ret_type!r} "
                    f"wraps forbidden type {tft[0]!r}"
                )
            if tim and fsc != "intake_meta":
                violations.append(
                    f"[D-intake-meta-type] {rlabel} return type {ret_type!r} "
                    "references sequestered `intake_meta`"
                )
            if tpp:
                violations.append(
                    f"[C-person-place-col] {rlabel} return type {ret_type!r} "
                    "carries both person and place"
                )
            if tp:
                fn_person_cols.append(f"<return:{ret_type}>")
            if tl:
                fn_place_cols.append(f"<return:{ret_type}>")

        # Audit aggregate `STYPE` & `MSTYPE` state types ([P0-7a], [L2-1])
        state_types: list[str] = rinfo.get("state_types", [])  # type: ignore[assignment]
        for st_type in state_types:
            if not st_type:
                continue
            if normalize_type_name(st_type) in FORBIDDEN_TYPES:
                violations.append(
                    f"[A-func-type] {rlabel} state type uses forbidden type {st_type!r}"
                )
            tp, tl, tpp, tft, tim = _resolve_type_traits(st_type, fsc, snap)
            if tft:
                violations.append(
                    f"[A-func-type] {rlabel} state type {st_type!r} "
                    f"wraps forbidden type {tft[0]!r}"
                )
            if tim and fsc != "intake_meta":
                violations.append(
                    f"[D-intake-meta-type] {rlabel} state type {st_type!r} "
                    "references sequestered `intake_meta`"
                )
            if tpp:
                violations.append(
                    f"[C-person-place-col] {rlabel} state type {st_type!r} "
                    "carries both person and place"
                )
            if tp:
                fn_person_cols.append(f"<state:{st_type}>")
            if tl:
                fn_place_cols.append(f"<state:{st_type}>")

        fn_is_person = (
            bool(fn_person_cols)
            or is_person_named_relation(fname)
            or is_person_named_relation(fsc)
        )
        fn_is_place = (
            bool(fn_place_cols)
            or is_place_column(fname)
            or is_place_column(fsc)
        )
        if fn_is_person:
            routine_sig_is_person[(fsc, fname)] = True
        if fn_is_place:
            routine_sig_is_place[(fsc, fname)] = True
        if fn_is_person and fn_is_place:
            who = fn_person_cols or [f"<routine:{fsc}.{fname}>"]
            where_place = fn_place_cols or [f"<routine:{fsc}.{fname}>"]
            violations.append(
                f"[C-person-place-func] {rlabel} signature combines person "
                f"{who} with place {where_place}"
            )

        rsrcs: set[tuple[str, str]] = rinfo.get("source_relations", set())  # type: ignore[assignment]
        fn_person_srcs = sorted(
            s for s in rsrcs if eff_table_is_person.get(s, False) or comp_is_person_map.get(s, False)
        )
        fn_place_srcs = sorted(
            s for s in rsrcs if eff_table_is_place.get(s, False) or comp_is_place_map.get(s, False)
        )
        fn_im_srcs = sorted(s for s in rsrcs if _is_intake_meta_rel(s))

        # [P0-4b]: `intake_meta` routine touching person data/relations, OR any
        # routine coupling person relations/columns with `intake_meta` relations.
        if fsc == "intake_meta" and (fn_person_srcs or fn_is_person):
            p_lbl = [f"{s}.{t}" for s, t in fn_person_srcs] or fn_person_cols or [f"<routine:{fsc}.{fname}>"]
            violations.append(
                f"[D-intake-meta-person] {rlabel} inside sequestered `intake_meta` "
                f"accesses person relation(s)/field(s) {p_lbl}"
            )
        elif (fn_person_srcs or fn_is_person) and fn_im_srcs:
            p_lbl = [f"{s}.{t}" for s, t in fn_person_srcs] or fn_person_cols or [f"<routine:{fsc}.{fname}>"]
            im_lbl = [f"{s}.{t}" for s, t in fn_im_srcs]
            violations.append(
                f"[D-intake-meta-person] {rlabel} couples person {p_lbl} with "
                f"sequestered `intake_meta` relation(s) {im_lbl}"
            )

        # [P0-5b] + [P0-5g]: Enforce BOTH body-vs-body AND signature-vs-body
        # person+place separation; only exact pinned `ALLOWED_AUTHORITY_TRIGGER_ROUTINES`
        # returning `trigger` are exempted.
        fn_any_person = fn_is_person or bool(fn_person_srcs)
        fn_any_place = fn_is_place or bool(fn_place_srcs)
        if fn_any_person and fn_any_place and not (fn_is_person and fn_is_place):
            auth_pin = ALLOWED_AUTHORITY_TRIGGER_ROUTINES.get((fsc, fname))
            auth_ok = (
                auth_pin is not None
                and fsig == auth_pin[0]
                and ret_type.strip().lower() == "trigger"
                and rsrcs <= auth_pin[2]
            )
            if not auth_ok:
                p_lbl = [f"{s}.{t}" for s, t in fn_person_srcs] or fn_person_cols or [f"<routine:{fsc}.{fname}>"]
                l_lbl = [f"{s}.{t}" for s, t in fn_place_srcs] or fn_place_cols or [f"<routine:{fsc}.{fname}>"]
                violations.append(
                    f"[C-person-place-func] {rlabel} couples person "
                    f"{p_lbl} with place {l_lbl}"
                )

        # Aggregate `INITCOND` / `MINITCOND` JSONB or hstore key audit
        initconds: list[str] = rinfo.get("initconds", [])  # type: ignore[assignment]
        for init_val in initconds:
            stripped = init_val.lstrip()
            ic_keys: list[str] = []
            if stripped.startswith(("{", "[")):
                try:
                    ic_keys.extend(_walk_json_keys(json.loads(init_val)))
                except ValueError:
                    pass
            elif "=>" in init_val:
                ic_keys.extend(_extract_hstore_keys(init_val))
            for key in ic_keys:
                if reason := check_forbidden_name(key):
                    violations.append(
                        f"[B-jsonb-ddl] {rlabel} INITCOND: JSONB key {key!r}: {reason}"
                    )
                elif is_device_meta_name(key) and fsc != "intake_meta":
                    violations.append(
                        f"[B-jsonb-ddl] {rlabel} INITCOND: JSONB key {key!r} exposes "
                        f"device_meta outside sequestered "
                        f"{SEQUESTERED_DEVICE_META_TABLE[0]}.{SEQUESTERED_DEVICE_META_TABLE[1]}"
                    )

    # ── Invariant C & D: Non-`_RETURN` rules person+place / `intake_meta` coupling ([P0-5c]) ──
    for (rsc, rtbl, rname), rinfo in sorted(snap.rules.items()):
        rsrcs_rl: set[tuple[str, str]] = rinfo.get("source_relations", set())  # type: ignore[assignment]
        rl_p = sorted(
            s for s in rsrcs_rl if eff_table_is_person.get(s, False) or comp_is_person_map.get(s, False)
        )
        rl_l = sorted(
            s for s in rsrcs_rl if eff_table_is_place.get(s, False) or comp_is_place_map.get(s, False)
        )
        rl_im = sorted(s for s in rsrcs_rl if _is_intake_meta_rel(s))
        if rl_p and rl_l:
            p_lbl = [f"{s}.{t}" for s, t in rl_p]
            l_lbl = [f"{s}.{t}" for s, t in rl_l]
            violations.append(
                f"[C-person-place-rule] rule {rname} on {rsc}.{rtbl} couples "
                f"person relation(s) {p_lbl} with place relation(s) {l_lbl}"
            )
        if rl_p and rl_im:
            p_lbl = [f"{s}.{t}" for s, t in rl_p]
            im_lbl = [f"{s}.{t}" for s, t in rl_im]
            violations.append(
                f"[D-intake-meta-person] rule {rname} on {rsc}.{rtbl} couples "
                f"person relation(s) {p_lbl} with sequestered `intake_meta` relation(s) {im_lbl}"
            )

    # ── Invariant C & D: Triggers checked jointly (target table + trigger func + WHEN) ([P0-5d]) ──
    for (tsc, ttbl, tgname), tinfo in sorted(snap.triggers.items()):
        fn_pair: tuple[str, str] = tinfo.get("func", ("", ""))  # type: ignore[assignment]
        joint_rels, _trg_writes = _trigger_joint_rels_and_writes(tsc, ttbl, tinfo)

        trg_p = sorted(
            s for s in joint_rels if eff_table_is_person.get(s, False) or comp_is_person_map.get(s, False)
        )
        trg_l = sorted(
            s for s in joint_rels if eff_table_is_place.get(s, False) or comp_is_place_map.get(s, False)
        )
        trg_im = sorted(s for s in joint_rels if _is_intake_meta_rel(s))
        if trg_p and trg_l:
            self_only_allowlisted = (
                joint_rels == {(tsc, ttbl)} and (tsc, ttbl) in ALLOWED_PERSON_PLACE_COLUMNS
            )
            auth_pin = ALLOWED_AUTHORITY_TRIGGER_ROUTINES.get(fn_pair)
            auth_trg_ok = (
                auth_pin is not None
                and (tsc, ttbl) == auth_pin[1]
                and joint_rels <= auth_pin[2]
            )
            if not self_only_allowlisted and not auth_trg_ok:
                p_lbl = [f"{s}.{t}" for s, t in trg_p]
                l_lbl = [f"{s}.{t}" for s, t in trg_l]
                violations.append(
                    f"[C-person-place-trigger] trigger {tgname} on {tsc}.{ttbl} "
                    f"(function {fn_pair[0]}.{fn_pair[1]}) couples person "
                    f"relation(s) {p_lbl} with place relation(s) {l_lbl}"
                )
        if trg_p and trg_im:
            p_lbl = [f"{s}.{t}" for s, t in trg_p]
            im_lbl = [f"{s}.{t}" for s, t in trg_im]
            violations.append(
                f"[D-intake-meta-person] trigger {tgname} on {tsc}.{ttbl} "
                f"(function {fn_pair[0]}.{fn_pair[1]}) couples person "
                f"relation(s) {p_lbl} with sequestered `intake_meta` relation(s) {im_lbl}"
            )

    def _called_routine_sig_flags(
        calls: set[tuple[str, str]], default_sc: str
    ) -> tuple[bool, bool]:
        has_sig_p = False
        has_sig_l = False
        for csc, cfn in calls:
            if csc:
                if routine_sig_is_person.get((csc, cfn)):
                    has_sig_p = True
                if routine_sig_is_place.get((csc, cfn)):
                    has_sig_l = True
            else:
                for cand in (default_sc, "public"):
                    if routine_sig_is_person.get((cand, cfn)):
                        has_sig_p = True
                    if routine_sig_is_place.get((cand, cfn)):
                        has_sig_l = True
        return has_sig_p, has_sig_l

    # ── Invariant C & D: RLS policies (`USING` & `WITH CHECK`) ([P0-5a]) ─────
    for (psc, ptbl, polname), pinfo in sorted(snap.policies.items()):
        psrcs: set[tuple[str, str]] = pinfo.get("source_relations", set())  # type: ignore[assignment]
        pcalls: set[tuple[str, str]] = pinfo.get("called_routines", set())  # type: ignore[assignment]
        joint_rels = {(psc, ptbl)} | set(psrcs)
        sig_p, sig_l = _called_routine_sig_flags(pcalls, psc)
        pol_p = sorted(
            s for s in joint_rels if eff_table_is_person.get(s, False) or comp_is_person_map.get(s, False)
        )
        pol_l = sorted(
            s for s in joint_rels if eff_table_is_place.get(s, False) or comp_is_place_map.get(s, False)
        )
        pol_im = sorted(s for s in joint_rels if _is_intake_meta_rel(s))
        if (pol_p or sig_p) and (pol_l or sig_l):
            self_only_allowlisted = (
                joint_rels == {(psc, ptbl)}
                and (psc, ptbl) in ALLOWED_PERSON_PLACE_COLUMNS
                and not sig_p
                and not sig_l
            )
            if not self_only_allowlisted:
                p_lbl = [f"{s}.{t}" for s, t in pol_p] or ["<routine-sig>"]
                l_lbl = [f"{s}.{t}" for s, t in pol_l] or ["<routine-sig>"]
                violations.append(
                    f"[C-person-place-policy] policy {polname} on {psc}.{ptbl} "
                    f"couples person {p_lbl} with place {l_lbl}"
                )
        if (pol_p or sig_p) and pol_im:
            p_lbl = [f"{s}.{t}" for s, t in pol_p] or ["<routine-sig>"]
            im_lbl = [f"{s}.{t}" for s, t in pol_im]
            violations.append(
                f"[D-intake-meta-person] policy {polname} on {psc}.{ptbl} couples "
                f"person {p_lbl} with sequestered `intake_meta` relation(s) {im_lbl}"
            )

    # ── Invariant C & D: Table/View-level CHECK / DEFAULT / INDEX / PARTITION
    #    & Domain-type DEFAULT / CHECK DDL ([P0-5a], [P0-7]) ──
    def _collect_type_domain_refs(
        raw_type: str,
        cur_sc: str,
        visited: set[tuple[str, str, str]] | None = None,
    ) -> tuple[set[tuple[str, str]], set[tuple[str, str]]]:
        if not raw_type or not snap.domain_ddl_refs:
            return set(), set()
        if visited is None:
            visited = set()
        sc_t, nm_t = _parse_type_ref(raw_type)
        if sc_t == "pg_catalog" or not nm_t:
            return set(), set()
        out_c: set[tuple[str, str]] = set()
        out_r: set[tuple[str, str]] = set()
        ct_hit = _lookup_schema_obj(snap.custom_types, sc_t, nm_t, cur_sc)
        if ct_hit is not None:
            (ct_sc, ct_nm), entry = ct_hit
            vkey = ("type", ct_sc, ct_nm)
            if vkey not in visited:
                visited.add(vkey)
                if (ct_sc, ct_nm) in snap.domain_ddl_refs:
                    dc, dr = snap.domain_ddl_refs[(ct_sc, ct_nm)]
                    out_c.update(dc)
                    out_r.update(dr)
                _tkind, btype, attrs = entry  # type: ignore[misc]
                if btype:
                    bc, br = _collect_type_domain_refs(btype, ct_sc, visited)
                    out_c.update(bc)
                    out_r.update(br)
                for atype in attrs.values():
                    if atype:
                        ac, ar = _collect_type_domain_refs(atype, ct_sc, visited)
                        out_c.update(ac)
                        out_r.update(ar)
            return out_c, out_r
        for rkind, mapping in (("table", snap.tables), ("view", snap.views)):
            rel_hit = _lookup_schema_obj(mapping, sc_t, nm_t, cur_sc)
            if rel_hit is not None:
                (rsc, rnm), rcols = rel_hit
                vkey = (rkind, rsc, rnm)
                if vkey not in visited:
                    visited.add(vkey)
                    for ctype in rcols.values():  # type: ignore[union-attr]
                        if ctype:
                            cc, cr = _collect_type_domain_refs(ctype, rsc, visited)
                            out_c.update(cc)
                            out_r.update(cr)
                return out_c, out_r
        return out_c, out_r

    combined_ddl_refs: dict[
        tuple[str, str],
        list[tuple[str, set[tuple[str, str]], set[tuple[str, str]]]],
    ] = {k: list(v) for k, v in snap.table_ddl_refs.items()}
    if snap.domain_ddl_refs:
        for rel_map in (snap.tables, snap.views):
            for (rsc, rnm), cols in rel_map.items():
                for cname, ctype in cols.items():
                    if not ctype:
                        continue
                    dc, dr = _collect_type_domain_refs(ctype, rsc)
                    if dc or dr:
                        combined_ddl_refs.setdefault((rsc, rnm), []).append(
                            (f"domain-type:{cname}", dc, dr)
                        )

    for (tsc, ttbl), entries in sorted(combined_ddl_refs.items()):
        if (tsc, ttbl) not in snap.tables and (tsc, ttbl) not in snap.views:
            continue
        base_view_srcs = snap.view_source_relations.get((tsc, ttbl), set())
        for lbl, dcalls, drels in entries:
            joint_rels = {(tsc, ttbl)} | set(drels) | set(base_view_srcs)
            sig_p, sig_l = _called_routine_sig_flags(dcalls, tsc)
            ddl_p = sorted(
                s for s in joint_rels
                if eff_table_is_person.get(s, False)
                or view_is_person.get(s, False)
                or comp_is_person_map.get(s, False)
            )
            ddl_l = sorted(
                s for s in joint_rels
                if eff_table_is_place.get(s, False)
                or view_is_place.get(s, False)
                or comp_is_place_map.get(s, False)
            )
            ddl_im = sorted(s for s in joint_rels if _is_intake_meta_rel(s))
            if (ddl_p or sig_p) and (ddl_l or sig_l):
                self_only_allowlisted = (
                    joint_rels == {(tsc, ttbl)}
                    and (tsc, ttbl) in ALLOWED_PERSON_PLACE_COLUMNS
                    and not sig_p
                    and not sig_l
                )
                if not self_only_allowlisted:
                    p_lbl = [f"{s}.{t}" for s, t in ddl_p] or ["<routine-sig>"]
                    l_lbl = [f"{s}.{t}" for s, t in ddl_l] or ["<routine-sig>"]
                    violations.append(
                        f"[C-person-place-ddl] {lbl} on {tsc}.{ttbl} couples "
                        f"person {p_lbl} with place {l_lbl}"
                    )
            if (ddl_p or sig_p) and ddl_im:
                p_lbl = [f"{s}.{t}" for s, t in ddl_p] or ["<routine-sig>"]
                im_lbl = [f"{s}.{t}" for s, t in ddl_im]
                violations.append(
                    f"[D-intake-meta-person] {lbl} on {tsc}.{ttbl} couples "
                    f"person {p_lbl} with sequestered `intake_meta` relation(s) {im_lbl}"
                )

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
        present_fk_keys = {
            (s_sc, s_tbl, cname, d_sc, d_tbl)
            for (s_sc, s_tbl, cname, d_sc, d_tbl, _cols) in snap.foreign_keys
        }
        for fk_key, (gov_cols, _reason) in sorted(ALLOWED_PLACE_GOVERNANCE_FKS.items()):
            if fk_key not in present_fk_keys:
                violations.append(
                    f"[C-stale-allowlist] allowlisted governance FK "
                    f"{fk_key[0]}.{fk_key[1]}.{fk_key[2]} -> {fk_key[3]}.{fk_key[4]} "
                    "not found in schema"
                )
            elif (fk_key[3], fk_key[4]) in snap.tables:
                missing_gov = sorted(gov_cols - set(snap.tables[(fk_key[3], fk_key[4])]))
                if missing_gov:
                    violations.append(
                        f"[C-stale-allowlist] allowlisted governance FK target "
                        f"{fk_key[3]}.{fk_key[4]} missing pinned column(s) {missing_gov}"
                    )
        for (gsc, gtbl), (gcols, _reason) in sorted(ALLOWED_GOVERNANCE_STAMP_TABLES.items()):
            if (gsc, gtbl) not in snap.tables:
                violations.append(
                    f"[C-stale-allowlist] allowlisted governance table {gsc}.{gtbl} not found in schema"
                )
            else:
                missing_gc = sorted(gcols - set(snap.tables[(gsc, gtbl)]))
                if missing_gc:
                    violations.append(
                        f"[C-stale-allowlist] allowlisted governance table {gsc}.{gtbl} "
                        f"missing pinned column(s) {missing_gc}"
                    )
        for (asc, afn), (asig, _atbl, _asrcs, _reason) in sorted(ALLOWED_AUTHORITY_TRIGGER_ROUTINES.items()):
            if (asc, afn, asig) not in snap.routines:
                violations.append(
                    f"[C-stale-allowlist] allowlisted authority trigger routine "
                    f"{asc}.{afn}{asig} not found in schema"
                )

    # ── Invariant B (JSONB defaults, CHECK/EXCLUDE, views, policies, triggers,
    #    rules, statistics, & indexes) + Invariant D exprs ──
    acc_funcs_fs = frozenset(snap.jsonb_key_accessor_funcs)
    acc_slot_map: dict[tuple[str, str], tuple[set[int], set[str]]] = {}
    for (fsc, fname, _fsig), rinfo in snap.routines.items():
        if (fsc, fname) not in snap.jsonb_key_accessor_funcs:
            continue
        rparams: list[tuple[str, str]] = rinfo.get("params", [])  # type: ignore[assignment]
        key_idxs: set[int] = set()
        key_nms: set[str] = set()
        for idx_p, (pn, pt) in enumerate(rparams):
            if _param_type_can_hold_jsonb_key(pt, fsc, snap):
                key_idxs.add(idx_p)
                if pn:
                    key_nms.add(pn.lower())
        if key_idxs:
            entry = acc_slot_map.setdefault((fsc, fname), (set(), set()))
            entry[0].update(key_idxs)
            entry[1].update(key_nms)
    acc_key_slots_fs = frozenset(
        (sc, fn, frozenset(slots), frozenset(nms))
        for (sc, fn), (slots, nms) in acc_slot_map.items()
    )
    acc_ops_fs = frozenset(snap.jsonb_key_accessor_ops)
    im_funcs_fs = frozenset(snap.intake_meta_functions)
    im_owned_funcs_fs = frozenset(snap.intake_meta_owned_functions)
    im_owned_ops_fs = frozenset(snap.intake_meta_owned_operators)
    im_owned_opclasses_fs = frozenset(snap.intake_meta_owned_opclasses)
    im_opclasses_fs = frozenset(snap.intake_meta_opclasses)
    for expr_idx, (where, expr) in enumerate(snap.ddl_exprs):
        if expr_idx in snap.ddl_expr_owners:
            owned_im = snap.ddl_expr_owners[expr_idx] == "intake_meta"
        else:
            owned_im = _ddl_expr_is_owned_by_intake_meta(where)
        routine_owner = snap.ddl_expr_routines.get(expr_idx)
        is_accessor_routine = (
            routine_owner is not None and routine_owner in snap.jsonb_key_accessor_funcs
        )
        pinned_shas = (
            ALLOWED_DYNAMIC_JSONB_ROUTINE_SHAS.get(routine_owner)
            if routine_owner is not None
            else None
        )
        skip_dynamic_jsonb = (
            pinned_shas is not None and canonical_body_sha256(expr) in pinned_shas
        )
        violations.extend(
            _audit_single_ddl_expr(
                where,
                expr,
                owned_im,
                is_accessor_routine,
                skip_dynamic_jsonb,
                acc_funcs_fs,
                acc_key_slots_fs,
                acc_ops_fs,
                im_funcs_fs,
                im_owned_funcs_fs,
                im_owned_ops_fs,
                im_owned_opclasses_fs,
                im_opclasses_fs,
            )
        )

    # ── Fail-closed dynamic EXECUTE audit (static & live) ────────────────────
    for where, exec_expr in snap.dynamic_execute_violations:
        violations.append(
            f"[B-dynamic-execute] {where}: unallowlisted dynamic EXECUTE "
            f"({exec_expr!r}) bypasses schema inspection"
        )

    # ── Invariant D: Sequestration of `intake_meta` across ALL DDL surfaces ──
    for sc, fname in sorted(snap.intake_meta_functions):
        violations.append(
            f"[D-intake-meta-func] routine {sc}.{fname} outside `intake_meta` "
            "references sequestered schema `intake_meta`"
        )
    for sc, vname in sorted(snap.view_intake_meta_refs):
        violations.append(
            f"[D-intake-meta-view] view {sc}.{vname} references sequestered "
            "schema `intake_meta` (0004/0011 sequestration wall)"
        )
    for sc, tname, trgname in sorted(snap.intake_meta_triggers):
        violations.append(
            f"[D-intake-meta-trigger] trigger {trgname} on {sc}.{tname} "
            "crosses the `intake_meta` sequestration wall"
        )
    for sc, tname, rname in sorted(snap.intake_meta_rules):
        violations.append(
            f"[D-intake-meta-rule] rule {rname} on {sc}.{tname} "
            "crosses the `intake_meta` sequestration wall"
        )
    for sc, opname in sorted(snap.intake_meta_operators):
        violations.append(
            f"[D-intake-meta-operator] operator {sc}.{opname} "
            "crosses the `intake_meta` sequestration wall"
        )
    for src_t, dst_t in sorted(snap.intake_meta_casts):
        violations.append(
            f"[D-intake-meta-cast] cast ({src_t} AS {dst_t}) "
            "crosses the `intake_meta` sequestration wall"
        )
    for evtname in sorted(snap.intake_meta_event_triggers):
        violations.append(
            f"[D-intake-meta-event-trigger] event trigger {evtname} "
            "invokes an `intake_meta` or tainted function"
        )
    for sc, tname, polname in sorted(snap.intake_meta_policies):
        violations.append(
            f"[D-intake-meta-policy] policy {polname} on {sc}.{tname} "
            "references sequestered schema `intake_meta`"
        )
    for where, _expr in snap.intake_meta_exprs:
        violations.append(
            f"[D-intake-meta-expr] {where}: DDL expression references "
            "sequestered schema `intake_meta`"
        )
    for sc, tname, detail in sorted(snap.intake_meta_table_types):
        violations.append(
            f"[D-intake-meta-type] table {sc}.{tname} ({detail}) "
            "depends on sequestered schema `intake_meta`"
        )
    for sc, tname, detail in sorted(snap.intake_meta_range_funcs):
        violations.append(
            f"[D-intake-meta-range] range type {sc}.{tname} ({detail}) "
            "crosses the `intake_meta` sequestration wall"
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
    "MATERIALIZED", "RECURSIVE", "FOREIGN", "UNIQUE",
})


def _skip_ws_and_comments(text: str, pos: int) -> tuple[int, bool]:
    """Advance `pos` past whitespace, `--` line comments, and nested `/* */`
    block comments. Returns `(new_pos, saw_newline)`."""
    n = len(text)
    saw_nl = False
    while pos < n:
        c = text[pos]
        if c.isspace():
            if c in ("\n", "\r"):
                saw_nl = True
            pos += 1
        elif c == "-" and pos + 1 < n and text[pos + 1] == "-":
            j = text.find("\n", pos + 2)
            if j == -1:
                pos = n
            else:
                saw_nl = True
                pos = j + 1
        elif c == "/" and pos + 1 < n and text[pos + 1] == "*":
            depth = 1
            pos += 2
            while pos < n and depth > 0:
                if text[pos] in ("\n", "\r"):
                    saw_nl = True
                if text[pos] == "/" and pos + 1 < n and text[pos + 1] == "*":
                    depth += 1
                    pos += 2
                elif text[pos] == "*" and pos + 1 < n and text[pos + 1] == "/":
                    depth -= 1
                    pos += 2
                else:
                    pos += 1
        else:
            break
    return pos, saw_nl


def _maybe_read_uescape(text: str, pos: int) -> tuple[str, int]:
    """If `UESCAPE '<char>'` follows `pos` (after optional whitespace and
    comments), consume it and return `(escape_char, new_pos)`. Otherwise return
    `('\\', pos)` without consuming anything."""
    n = len(text)
    k, _ = _skip_ws_and_comments(text, pos)
    if (
        k + 7 <= n
        and text[k:k + 7].upper() == "UESCAPE"
        and (k + 7 == n or not (text[k + 7].isalnum() or text[k + 7] in ("_", "$")))
    ):
        k2, _ = _skip_ws_and_comments(text, k + 7)
        if k2 + 2 < n and text[k2] == "'" and text[k2 + 2] == "'":
            return text[k2 + 1], k2 + 3
    return "\\", pos


def _decode_pg_unicode_escapes(raw: str, esc: str = "\\") -> str:
    """Decode PostgreSQL `U&"..."` / `U&'...'` Unicode escapes (`\\XXXX`,
    `\\+XXXXXX`, doubled escape char, and UTF-16 surrogate pairs)."""
    hex_chars = frozenset(string.hexdigits)
    out: list[str] = []
    i = 0
    n = len(raw)
    while i < n:
        if raw[i] == esc and i + 1 < n:
            if raw[i + 1] == esc:
                out.append(esc)
                i += 2
                continue
            if (
                raw[i + 1] == "+"
                and i + 8 <= n
                and all(ch in hex_chars for ch in raw[i + 2:i + 8])
            ):
                cp = int(raw[i + 2:i + 8], 16)
                if 0 <= cp <= 0x10FFFF:
                    out.append(chr(cp))
                i += 8
                continue
            if i + 5 <= n and all(ch in hex_chars for ch in raw[i + 1:i + 5]):
                cp = int(raw[i + 1:i + 5], 16)
                i += 5
                # Combine UTF-16 surrogate pair if immediately followed by low surrogate
                if (
                    0xD800 <= cp <= 0xDBFF
                    and i + 5 <= n
                    and raw[i] == esc
                    and all(ch in hex_chars for ch in raw[i + 1:i + 5])
                ):
                    lo = int(raw[i + 1:i + 5], 16)
                    if 0xDC00 <= lo <= 0xDFFF:
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                        i += 5
                if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                    out.append(chr(cp))
                continue
        out.append(raw[i])
        i += 1
    return "".join(out)


def _read_pg_string(
    text: str,
    quote_pos: int,
    *,
    escaped: bool = False,
) -> tuple[str, int]:
    """Read a PostgreSQL single-quoted string starting at `quote_pos` (`'`),
    decoding `E'...'` C-style escapes when `escaped=True` and concatenating ISO
    SQL multi-line adjacent string literal chunks (`'a'\\n'b'`)."""
    hex_chars = frozenset(string.hexdigits)
    oct_chars = frozenset(string.octdigits)
    simple_esc = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
    n = len(text)
    buf: list[str] = []
    j = quote_pos + 1
    while True:
        while j < n:
            ch = text[j]
            if escaped and ch == "\\" and j + 1 < n:
                nxt = text[j + 1]
                if nxt in simple_esc:
                    buf.append(simple_esc[nxt])
                    j += 2
                elif nxt == "x":
                    h_end = j + 2
                    while h_end < n and h_end < j + 4 and text[h_end] in hex_chars:
                        h_end += 1
                    if h_end > j + 2:
                        buf.append(chr(int(text[j + 2:h_end], 16)))
                        j = h_end
                    else:
                        buf.append("x")
                        j += 2
                elif nxt == "u" and j + 6 <= n and all(c in hex_chars for c in text[j + 2:j + 6]):
                    cp = int(text[j + 2:j + 6], 16)
                    if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                        buf.append(chr(cp))
                    j += 6
                elif nxt == "U" and j + 10 <= n and all(c in hex_chars for c in text[j + 2:j + 10]):
                    cp = int(text[j + 2:j + 10], 16)
                    if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                        buf.append(chr(cp))
                    j += 10
                elif nxt in oct_chars:
                    o_end = j + 1
                    while o_end < n and o_end < j + 4 and text[o_end] in oct_chars:
                        o_end += 1
                    buf.append(chr(int(text[j + 1:o_end], 8) & 0xFF))
                    j = o_end
                else:
                    buf.append(nxt)
                    j += 2
            elif ch == "'":
                if j + 1 < n and text[j + 1] == "'":
                    buf.append("'")
                    j += 2
                else:
                    j += 1
                    break
            else:
                buf.append(ch)
                j += 1
        # ISO SQL adjacent multi-line string continuation: `'foo'\n'bar'`
        after_ws, saw_nl = _skip_ws_and_comments(text, j)
        if saw_nl and after_ws < n and text[after_ws] == "'":
            j = after_ws + 1
            continue
        break
    return "".join(buf), j


@functools.lru_cache(maxsize=4096)
def _tokenize_sql_cached(text: str) -> tuple[tuple[str, str], ...]:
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
        elif (
            c in ("U", "u")
            and i + 2 < n
            and text[i + 1] == "&"
            and text[i + 2] == '"'
        ):
            j = i + 3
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
            esc, j = _maybe_read_uescape(text, j)
            tokens.append(("qident", _decode_pg_unicode_escapes("".join(buf), esc)))
            i = j
        elif (
            c in ("U", "u")
            and i + 2 < n
            and text[i + 1] == "&"
            and text[i + 2] == "'"
        ):
            raw, j = _read_pg_string(text, i + 2, escaped=False)
            esc, j = _maybe_read_uescape(text, j)
            tokens.append(("string", _decode_pg_unicode_escapes(raw, esc)))
            i = j
        elif c == '"':
            j = i + 1
            buf = []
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
        elif c == "'" or (c in ("E", "e", "N", "n") and i + 1 < n and text[i + 1] == "'"):
            escaped = c in ("E", "e")
            qpos = i if c == "'" else i + 1
            val, j = _read_pg_string(text, qpos, escaped=escaped)
            tokens.append(("string", val))
            i = j
        elif c == "$":
            m = re.match(
                r"\$(?:[A-Za-z_\x80-\U0010FFFF][A-Za-z0-9_\x80-\U0010FFFF]*)?\$",
                text[i:],
            )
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
            if text[i:i + 3] in ("->>", "#>>", "!~*"):
                tokens.append(("op", text[i:i + 3]))
                i += 3
            elif text[i:i + 2] in (
                "->", "#>", "#-", "?|", "?&", "@?", "@@", "::", ":=", "||",
                "<>", "!=", "<=", ">=", "^@", "~*", "!~", "=>",
            ):
                tokens.append(("op", text[i:i + 2]))
                i += 2
            else:
                tokens.append(("op", c))
                i += 1
    return tuple(tokens)


def tokenize_sql(text: str) -> list[tuple[str, str]]:
    """PostgreSQL-aware lexer yielding `(kind, value)` tokens.
    Strips `--` line comments and nested `/* /* */ */` block comments while
    honouring double-quoted and `U&"..."` Unicode-escaped identifiers (with
    optional `UESCAPE`), single-quoted / `E'...'` C-escaped / `U&'...'`
    Unicode-escaped strings (with ISO multi-line continuation), and
    `$tag$...$tag$` dollar-quoted blocks."""
    return list(_tokenize_sql_cached(text))


def _split_statements(tokens: list[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    """Split a token stream on top-level `;`, keeping parenthesized clauses and
    PG14+ `BEGIN ATOMIC ... END` SQL function bodies intact as single statements."""
    stmts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    pdepth = bdepth = atomic_depth = case_depth = 0
    n = len(tokens)
    for idx, tok in enumerate(tokens):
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
        elif pdepth == 0 and bdepth == 0:
            u = _tok_upper(tok)
            if (
                u == "BEGIN"
                and idx + 1 < n
                and _tok_upper(tokens[idx + 1]) == "ATOMIC"
            ):
                atomic_depth += 1
                cur.append(tok)
            elif atomic_depth > 0 and u == "CASE":
                case_depth += 1
                cur.append(tok)
            elif atomic_depth > 0 and u == "END":
                if case_depth > 0:
                    case_depth -= 1
                else:
                    atomic_depth -= 1
                cur.append(tok)
            elif tok == ("punct", ";") and atomic_depth == 0:
                if cur:
                    stmts.append(cur)
                    cur = []
            else:
                cur.append(tok)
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


def _default_schema(search_path: list[str]) -> str:
    for entry in search_path:
        cleaned = entry.strip()
        if cleaned and cleaned.lower() != "$user":
            return cleaned
    return "public"


def _parse_qualified(
    stmt: list[tuple[str, str]],
    idx: int,
    *,
    default_schema: str = "public",
) -> tuple[str, str, int]:
    first = _tok_name(stmt[idx]) or ""
    if idx + 2 < len(stmt) and stmt[idx + 1] == ("punct", "."):
        second = _tok_name(stmt[idx + 2]) or ""
        return first, second, idx + 3
    return default_schema, first, idx + 1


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
    """Render token slices back to SQL text, preserving dollar-quoted literals
    as single-quoted SQL literals so downstream JSONB extractors see them."""
    out: list[str] = []
    for kind, val in toks:
        if kind in ("string", "dollar_str"):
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
            if t[0] == "qident":
                out.append(_quote_sql_ident(t[1]))
            elif t[0] == "ident":
                out.append(t[1].lower())
            else:
                out.append(t[1])
        i += 1
    rendered = (
        " ".join(out)
        .replace(" . ", ".")
        .replace(" ( ", "(")
        .replace(" )", ")")
        .replace(" [ ", "[")
        .replace(" ]", "]")
        .replace("[]", "[]")
    )
    return rendered, toks[i:]


def _skip_parens(toks: list[tuple[str, str]], open_idx: int) -> int:
    """Given `toks[open_idx] == ('punct', '(')`, return index right after the
    matching `)`."""
    depth = 1
    j = open_idx + 1
    while j < len(toks) and depth > 0:
        if toks[j] == ("punct", "("):
            depth += 1
        elif toks[j] == ("punct", ")"):
            depth -= 1
        j += 1
    return j


def _infer_expr_type(
    expr_toks: list[tuple[str, str]],
    aliases: dict[str, dict[str, str]],
    snap: SchemaSnapshot | None,
    default_schema: str,
) -> str:
    """Infer the PostgreSQL column type of a projected SELECT expression for
    typed literals (`point '(0,0)'`), postfix casts (`'(0,0)'::point`),
    `CAST(expr AS inet)`, spatial constructors (`point(0, 0)`, `ST_Point(...)`),
    and direct column references (`alias.col`, `col`)."""
    toks = list(expr_toks)
    # Strip enclosing outer parentheses `((...))`
    while (
        len(toks) >= 2
        and toks[0] == ("punct", "(")
        and _skip_parens(toks, 0) == len(toks)
    ):
        toks = toks[1:-1]
    if not toks:
        return ""

    # 1. `CAST(expr AS type)`
    if (
        _tok_upper(toks[0]) == "CAST"
        and len(toks) >= 4
        and toks[1] == ("punct", "(")
        and _skip_parens(toks, 1) == len(toks)
    ):
        inner = toks[2:-1]
        d = 0
        for j, t in enumerate(inner):
            if t == ("punct", "("):
                d += 1
            elif t == ("punct", ")"):
                d = max(0, d - 1)
            elif d == 0 and _tok_upper(t) == "AS":
                ctype, _ = _parse_col_type_and_rest(inner[j + 1:])
                if ctype:
                    return ctype
                break

    # 2. Outermost postfix `::type` cast (check last top-level `::` with only type tokens after)
    d = 0
    b = 0
    last_cast = -1
    for j, t in enumerate(toks):
        if t == ("punct", "("):
            d += 1
        elif t == ("punct", ")"):
            d = max(0, d - 1)
        elif t == ("punct", "["):
            b += 1
        elif t == ("punct", "]"):
            b = max(0, b - 1)
        elif d == 0 and b == 0 and t == ("op", "::"):
            last_cast = j
    if last_cast != -1 and last_cast + 1 < len(toks):
        after = toks[last_cast + 1:]
        # Ensure no top-level operator follows the type (e.g. `x::int + 1`)
        has_outer_op = False
        ad = ab = 0
        for t in after:
            if t == ("punct", "("):
                ad += 1
            elif t == ("punct", ")"):
                ad = max(0, ad - 1)
            elif t == ("punct", "["):
                ab += 1
            elif t == ("punct", "]"):
                ab = max(0, ab - 1)
            elif ad == 0 and ab == 0 and t[0] == "op":
                has_outer_op = True
                break
        if not has_outer_op:
            ctype, _ = _parse_col_type_and_rest(after)
            if ctype:
                return ctype

    # 3. Typed literal syntax: `[schema.]type 'literal'` (e.g. `point '(0,0)'`, `inet '127.0.0.1'`)
    if len(toks) >= 2 and toks[-1][0] in ("string", "dollar_str"):
        prefix = toks[:-1]
        if all(t[0] in ("ident", "qident") or t == ("punct", ".") for t in prefix):
            ctype, _ = _parse_col_type_and_rest(prefix)
            if ctype:
                return ctype

    # 3b. `ARRAY[elem1, ...]` or `ARRAY(SELECT ...)` constructor ([L1-1])
    if _tok_upper(toks[0]) == "ARRAY" and len(toks) >= 3:
        if toks[1] == ("punct", "[") and toks[-1] == ("punct", "]"):
            depth = 1
            j = 2
            while j < len(toks) and depth > 0:
                if toks[j] == ("punct", "["):
                    depth += 1
                elif toks[j] == ("punct", "]"):
                    depth -= 1
                j += 1
            if j == len(toks):
                fallback_elem = ""
                for elem in _split_top_level_commas(toks[2:-1]):
                    et = _infer_expr_type(elem, aliases, snap, default_schema)
                    if et:
                        if normalize_type_name(et) in FORBIDDEN_TYPES:
                            return f"{et}[]"
                        if not fallback_elem:
                            fallback_elem = et
                if fallback_elem:
                    return f"{fallback_elem}[]"
        elif toks[1] == ("punct", "(") and _skip_parens(toks, 1) == len(toks):
            sub_cols = _extract_view_columns(
                [], toks[2:-1], snap=snap, default_schema=default_schema
            )
            if sub_cols:
                first_t = next(iter(sub_cols.values()))
                if first_t:
                    return f"{first_t}[]"

    # 4. Constructor / PostGIS / network built-ins / polymorphic (`COALESCE`, `NULLIF`, `GREATEST`, `LEAST`)
    fn_idx = None
    paren_idx = None
    if len(toks) >= 3 and toks[0][0] in ("ident", "qident") and toks[1] == ("punct", "("):
        if _skip_parens(toks, 1) == len(toks):
            fn_idx, paren_idx = 0, 1
    elif (
        len(toks) >= 5
        and toks[0][0] in ("ident", "qident")
        and toks[1] == ("punct", ".")
        and toks[2][0] in ("ident", "qident")
        and toks[3] == ("punct", "(")
        and _skip_parens(toks, 3) == len(toks)
    ):
        fn_idx, paren_idx = 2, 3
    if fn_idx is not None and paren_idx is not None:
        fn = (_tok_name(toks[fn_idx]) or "").lower()
        if fn in FORBIDDEN_TYPES:
            return fn
        _forbidden_return_funcs = {
            "inet_client_addr": "inet",
            "inet_server_addr": "inet",
            "broadcast": "inet",
            "network": "cidr",
            "netmask": "inet",
            "hostmask": "inet",
            "set_masklen": "inet",
            "inet_merge": "cidr",
            "macaddr8_set7bit": "macaddr8",
            "bound_box": "box",
            "center": "point",
            "pclose": "path",
            "popen": "path",
        }
        if fn in _forbidden_return_funcs:
            return _forbidden_return_funcs[fn]
        if fn.startswith("st_"):
            return "geometry"
        if fn in ("coalesce", "nullif", "greatest", "least"):
            fallback_type = ""
            for arg in _split_top_level_commas(toks[paren_idx + 1:-1]):
                at = _infer_expr_type(arg, aliases, snap, default_schema)
                if at:
                    if normalize_type_name(at) in FORBIDDEN_TYPES:
                        return at
                    if not fallback_type:
                        fallback_type = at
            if fallback_type:
                return fallback_type
        # 4a-udf. User-defined function return type lookup (`CREATE FUNCTION ... RETURNS point`)
        if snap is not None and snap._func_return_types:
            fn_raw = _tok_name(toks[fn_idx]) or fn
            fn_sc = (_tok_name(toks[0]) if fn_idx == 2 else None)
            hit = _lookup_schema_obj(snap._func_return_types, fn_sc, fn_raw, default_schema)
            if hit is not None and hit[1]:
                return str(hit[1])

    # 4b. `CASE ... THEN <expr> ... [ELSE <expr>] END`
    if _tok_upper(toks[0]) == "CASE" and _tok_upper(toks[-1]) == "END":
        d = 0
        branch_starts: list[int] = []
        branch_ends: list[int] = []
        for idx in range(1, len(toks) - 1):
            t = toks[idx]
            if t == ("punct", "("):
                d += 1
            elif t == ("punct", ")"):
                d = max(0, d - 1)
            elif d == 0 and _tok_upper(t) in ("THEN", "ELSE"):
                branch_starts.append(idx + 1)
            elif d == 0 and _tok_upper(t) == "WHEN" and len(branch_starts) > len(branch_ends):
                branch_ends.append(idx)
        while len(branch_ends) < len(branch_starts):
            branch_ends.append(len(toks) - 1)
        fallback_type = ""
        for bs, be in zip(branch_starts, branch_ends):
            bt = _infer_expr_type(toks[bs:be], aliases, snap, default_schema)
            if bt:
                if normalize_type_name(bt) in FORBIDDEN_TYPES:
                    return bt
                if not fallback_type:
                    fallback_type = bt
        if fallback_type:
            return fallback_type

    # 5. Direct column reference (`col`, `alias.col`, `schema.table.col`)
    if len(toks) == 1 and toks[0][0] in ("ident", "qident"):
        cn = _tok_name(toks[0]) or ""
        for rel_cols in aliases.values():
            if cn in rel_cols and rel_cols[cn]:
                return rel_cols[cn]
    elif (
        len(toks) == 3
        and toks[0][0] in ("ident", "qident")
        and toks[1] == ("punct", ".")
        and toks[2][0] in ("ident", "qident")
    ):
        al = _tok_name(toks[0]) or ""
        cn = _tok_name(toks[2]) or ""
        if al in aliases and cn in aliases[al]:
            return aliases[al][cn]
    elif (
        snap is not None
        and len(toks) == 5
        and toks[1] == ("punct", ".")
        and toks[3] == ("punct", ".")
    ):
        sc = _tok_name(toks[0]) or ""
        rel = _tok_name(toks[2]) or ""
        cn = _tok_name(toks[4]) or ""
        if (sc, rel) in snap.tables and cn in snap.tables[(sc, rel)]:
            return snap.tables[(sc, rel)][cn]
        if (sc, rel) in snap.views and cn in snap.views[(sc, rel)]:
            return snap.views[(sc, rel)][cn]

    return ""


def _parse_from_aliases(
    toks: list[tuple[str, str]],
    snap: SchemaSnapshot,
    cte_cols: dict[str, dict[str, str]],
    default_schema: str,
) -> dict[str, dict[str, str]]:
    """Collect `{alias_or_table: {col: type}}` from top-level FROM / JOIN
    clauses — including subqueries `FROM (SELECT ...) sub` and parenthesized
    joins — so `SELECT *`, `SELECT alias.*`, and column types propagate."""
    aliases: dict[str, dict[str, str]] = {}
    i = 0
    n = len(toks)
    depth = 0
    in_from = False
    sub_counter = 0
    stop_words = {"WHERE", "GROUP", "HAVING", "ORDER", "LIMIT", "OFFSET", "UNION", "INTERSECT", "EXCEPT", "WINDOW"}
    alias_stop = stop_words | {"ON", "USING", "JOIN", "INNER", "LEFT", "RIGHT", "FULL", "CROSS", "NATURAL", "LATERAL"}
    while i < n:
        t = toks[i]
        if t == ("punct", "("):
            if in_from and depth == 0:
                end_p = _skip_parens(toks, i)
                sub_toks = toks[i + 1:end_p - 1]
                sub_cols: dict[str, str] = {}
                first_u = _tok_upper(sub_toks[0]) if sub_toks else None
                if first_u in ("SELECT", "WITH", "TABLE", "VALUES"):
                    sub_cols = _extract_view_columns(
                        [],
                        sub_toks,
                        snap=snap,
                        default_schema=default_schema,
                        parent_ctes=cte_cols,
                    )
                elif sub_toks:
                    # Parenthesized join expression e.g. `FROM (a JOIN b ON ...)`
                    nested_aliases = _parse_from_aliases(
                        [("ident", "FROM")] + sub_toks,
                        snap,
                        cte_cols,
                        default_schema,
                    )
                    aliases.update(nested_aliases)
                i = end_p
                alias_name = ""
                if i < n and _tok_upper(toks[i]) == "AS":
                    i += 1
                    if i < n and toks[i][0] in ("ident", "qident"):
                        alias_name = _tok_name(toks[i]) or ""
                        i += 1
                elif i < n and toks[i][0] in ("ident", "qident") and _tok_upper(toks[i]) not in alias_stop:
                    alias_name = _tok_name(toks[i]) or ""
                    i += 1
                # Optional column alias list: `sub(c1, c2)`
                if i < n and toks[i] == ("punct", "("):
                    end_ca = _skip_parens(toks, i)
                    col_aliases = [
                        _tok_name(p[0]) or ""
                        for p in _split_top_level_commas(toks[i + 1:end_ca - 1])
                        if p and _tok_name(p[0])
                    ]
                    if col_aliases:
                        orig_types = list(sub_cols.values())
                        sub_cols = {
                            ca: (orig_types[idx] if idx < len(orig_types) else "")
                            for idx, ca in enumerate(col_aliases)
                        }
                    i = end_ca
                if sub_cols:
                    if not alias_name:
                        sub_counter += 1
                        alias_name = f"__sub_{sub_counter}"
                    aliases[alias_name] = sub_cols
                continue
            depth += 1
            i += 1
            continue
        if t == ("punct", ")"):
            depth = max(0, depth - 1)
            i += 1
            continue
        if depth != 0:
            i += 1
            continue
        u = _tok_upper(t)
        if not in_from:
            if u == "FROM":
                in_from = True
            i += 1
            continue
        if u in stop_words:
            break
        if u in ("JOIN", "INNER", "LEFT", "RIGHT", "FULL", "CROSS", "NATURAL", "OUTER", "LATERAL", "ONLY") or t == ("punct", ","):
            i += 1
            continue
        if u in ("ON", "USING"):
            # Skip ON condition until next JOIN / comma / stop word at depth 0,
            # keeping SQL `CASE ... THEN/ELSE/END` expressions intact ([P0-2]).
            i += 1
            on_case_depth = 0
            while i < n:
                if toks[i] == ("punct", "("):
                    i = _skip_parens(toks, i)
                    continue
                ui_on = _tok_upper(toks[i])
                if ui_on == "CASE":
                    on_case_depth += 1
                    i += 1
                    continue
                if ui_on == "END" and on_case_depth > 0:
                    on_case_depth -= 1
                    i += 1
                    continue
                if on_case_depth == 0 and (
                    ui_on in ("JOIN", "INNER", "LEFT", "RIGHT", "FULL", "CROSS", "NATURAL")
                    or ui_on in stop_words
                    or toks[i] == ("punct", ",")
                ):
                    break
                i += 1
            continue
        if t[0] in ("ident", "qident"):
            sc, rel, nxt = _parse_qualified(toks, i, default_schema=default_schema)
            # Lookup columns in CTEs first (if unqualified), then tables, then views
            rel_cols: dict[str, str] = {}
            if nxt == i + 1 and rel in cte_cols:
                rel_cols = dict(cte_cols[rel])
            elif (sc, rel) in snap.tables:
                rel_cols = dict(snap.tables[(sc, rel)])
            elif (sc, rel) in snap.views:
                rel_cols = dict(snap.views[(sc, rel)])
            alias_name = rel
            i = nxt
            # Skip function arguments if FROM func(...)
            if i < n and toks[i] == ("punct", "("):
                i = _skip_parens(toks, i)
            if i < n and _tok_upper(toks[i]) == "AS":
                i += 1
                if i < n and toks[i][0] in ("ident", "qident"):
                    alias_name = _tok_name(toks[i]) or rel
                    i += 1
            elif i < n and toks[i][0] in ("ident", "qident") and _tok_upper(toks[i]) not in alias_stop:
                alias_name = _tok_name(toks[i]) or rel
                i += 1
            # Optional column alias list after table/function alias
            if i < n and toks[i] == ("punct", "("):
                end_ca = _skip_parens(toks, i)
                if not rel_cols:
                    for part in _split_top_level_commas(toks[i + 1:end_ca - 1]):
                        if part and _tok_name(part[0]):
                            cn = _tok_name(part[0]) or ""
                            ct, _ = _parse_col_type_and_rest(part[1:]) if len(part) > 1 else ("", [])
                            rel_cols[cn] = ct
                i = end_ca
            if rel_cols:
                aliases[alias_name] = rel_cols
                aliases.setdefault(rel, rel_cols)
            continue
        i += 1
    return aliases


_IMPLICIT_ALIAS_BLOCKLIST = frozenset({
    "PRECISION", "VARYING", "ZONE", "ARRAY", "END", "NULL", "TRUE", "FALSE",
    "AND", "OR", "NOT", "IS", "IN", "LIKE", "ILIKE", "BETWEEN", "CASE",
    "WHEN", "THEN", "ELSE", "DISTINCT", "ALL", "ASC", "DESC", "NULLS",
    "FIRST", "LAST", "FILTER", "OVER", "WITHIN",
})


def _split_set_op_branches(
    toks: list[tuple[str, str]],
) -> list[list[tuple[str, str]]]:
    """Split a query token stream on top-level `UNION [ALL|DISTINCT]`,
    `INTERSECT [ALL|DISTINCT]`, and `EXCEPT [ALL|DISTINCT]`."""
    branches: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    depth = 0
    i = 0
    n = len(toks)
    while i < n:
        t = toks[i]
        if t == ("punct", "("):
            depth += 1
            cur.append(t)
        elif t == ("punct", ")"):
            depth = max(0, depth - 1)
            cur.append(t)
        elif depth == 0 and _tok_upper(t) in ("UNION", "INTERSECT", "EXCEPT"):
            if cur:
                branches.append(cur)
                cur = []
            i += 1
            if i < n and _tok_upper(toks[i]) in ("ALL", "DISTINCT"):
                i += 1
            continue
        else:
            cur.append(t)
        i += 1
    if cur:
        branches.append(cur)
    return branches


def _extract_single_branch_ordered_cols(
    branch_toks: list[tuple[str, str]],
    cte_cols: dict[str, dict[str, str]],
    snap: SchemaSnapshot | None,
    default_schema: str,
) -> list[tuple[str, str]]:
    """Extract ordered `[(col_name, inferred_type)]` from one `SELECT`,
    `TABLE`, or `VALUES` query branch."""
    toks = list(branch_toks)
    while len(toks) >= 2 and toks[0] == ("punct", "(") and _skip_parens(toks, 0) == len(toks):
        toks = toks[1:-1]
    n = len(toks)
    if n == 0:
        return []

    u0 = _tok_upper(toks[0])

    # 1. `TABLE [ONLY] <rel>` shorthand
    if u0 == "TABLE" and snap is not None:
        t_idx = 1
        if t_idx < n and _tok_upper(toks[t_idx]) == "ONLY":
            t_idx += 1
        if t_idx < n and toks[t_idx][0] in ("ident", "qident"):
            sc, rel, _ = _parse_qualified(toks, t_idx, default_schema=default_schema)
            src_cols = snap.tables.get((sc, rel)) or snap.views.get((sc, rel)) or {}
            return list(src_cols.items())
        return []

    # 2. `VALUES (...), (...)` query
    if u0 == "VALUES":
        row_types: list[str] = []
        pos = 1
        while pos < n:
            if toks[pos] == ("punct", "("):
                end_r = _skip_parens(toks, pos)
                row_items = _split_top_level_commas(toks[pos + 1:end_r - 1])
                for col_i, expr_toks in enumerate(row_items):
                    t_inf = _infer_expr_type(expr_toks, {}, snap, default_schema)
                    while len(row_types) <= col_i:
                        row_types.append("")
                    if t_inf and (
                        not row_types[col_i]
                        or normalize_type_name(t_inf) in FORBIDDEN_TYPES
                    ):
                        row_types[col_i] = t_inf
                pos = end_r
                if pos < n and toks[pos] == ("punct", ","):
                    pos += 1
                    continue
                break
            pos += 1
        return [(f"column{idx + 1}", ctype) for idx, ctype in enumerate(row_types)]

    # 3. `SELECT ...`
    sel_idx = None
    for idx in range(n):
        if _tok_upper(toks[idx]) == "SELECT":
            sel_idx = idx + 1
            break
    if sel_idx is None:
        return []

    if sel_idx < n and _tok_upper(toks[sel_idx]) == "DISTINCT":
        sel_idx += 1
        if sel_idx < n and _tok_upper(toks[sel_idx]) == "ON":
            sel_idx += 1
            if sel_idx < n and toks[sel_idx] == ("punct", "("):
                sel_idx = _skip_parens(toks, sel_idx)

    proj: list[tuple[str, str]] = []
    depth = 0
    for t in toks[sel_idx:]:
        if t == ("punct", "("):
            depth += 1
        elif t == ("punct", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _tok_upper(t) in (
            "FROM", "WHERE", "GROUP", "HAVING", "WINDOW", "ORDER", "LIMIT",
            "OFFSET", "FETCH", "FOR", "WITH", "UNION", "INTERSECT", "EXCEPT",
        ):
            break
        proj.append(t)

    aliases = (
        _parse_from_aliases(toks[sel_idx:], snap, cte_cols, default_schema)
        if snap is not None
        else {}
    )

    ordered_cols: list[tuple[str, str]] = []
    for item in _split_top_level_commas(proj):
        if not item:
            continue
        if len(item) == 1 and item[0] == ("op", "*"):
            seen_rel_objs: list[dict[str, str]] = []
            for rel_cols in aliases.values():
                if not any(rel_cols is prev for prev in seen_rel_objs):
                    seen_rel_objs.append(rel_cols)
                    for k, v in rel_cols.items():
                        ordered_cols.append((k, v))
            continue
        if len(item) >= 3 and item[-2] == ("punct", ".") and item[-1] == ("op", "*"):
            al = _tok_name(item[-3]) or ""
            if al in aliases:
                for k, v in aliases[al].items():
                    ordered_cols.append((k, v))
            elif (
                snap is not None
                and len(item) >= 5
                and item[-4] == ("punct", ".")
            ):
                sc = _tok_name(item[-5]) or ""
                src_cols = snap.tables.get((sc, al)) or snap.views.get((sc, al)) or {}
                for k, v in src_cols.items():
                    ordered_cols.append((k, v))
            continue
        # Look for top-level `AS <alias>`
        alias = None
        as_pos = -1
        d = 0
        for j, t in enumerate(item):
            if t == ("punct", "("):
                d += 1
            elif t == ("punct", ")"):
                d = max(0, d - 1)
            elif d == 0 and _tok_upper(t) == "AS" and j + 1 < len(item):
                alias = _tok_name(item[j + 1])
                as_pos = j
        # Detect implicit alias without `AS` (e.g. `'(0,0)'::point pt`, `col alias`)
        if as_pos == -1 and len(item) >= 2 and item[-1][0] in ("ident", "qident"):
            last_u = _tok_upper(item[-1])
            prev_t = item[-2]
            prev_can_end_expr = (
                prev_t[0] in ("ident", "qident", "string", "dollar_str", "number")
                or prev_t in (("punct", ")"), ("punct", "]"))
            )
            prev_is_prefix_kw = _tok_upper(prev_t) in (
                "NOT", "IS", "AND", "OR", "CASE", "WHEN", "THEN", "ELSE",
                "IN", "LIKE", "ILIKE", "AS", "FROM", "BETWEEN", "DISTINCT",
                "ALL", "ANY", "SOME", "EXISTS", "CAST", "COLLATE",
            )
            if (
                prev_can_end_expr
                and not prev_is_prefix_kw
                and (last_u is None or last_u not in _IMPLICIT_ALIAS_BLOCKLIST)
            ):
                # Do not split typed literals like `point '(0,0)'` (ends with string, not ident)
                alias = _tok_name(item[-1])
                expr_slice = item[:-1]
            else:
                expr_slice = item
        else:
            expr_slice = item[:as_pos] if as_pos != -1 else item
        inferred_type = _infer_expr_type(expr_slice, aliases, snap, default_schema)
        if alias:
            ordered_cols.append((alias, inferred_type))
        elif item[-1][0] in ("ident", "qident") and _tok_upper(item[-1]) not in _IMPLICIT_ALIAS_BLOCKLIST:
            cname = _tok_name(item[-1])
            if cname:
                ordered_cols.append((cname, inferred_type))
        else:
            synth_name = ""
            if (
                len(expr_slice) >= 2
                and expr_slice[0][0] in ("ident", "qident")
                and expr_slice[1] == ("punct", "(")
            ):
                synth_name = (_tok_name(expr_slice[0]) or "").lower()
            elif (
                len(expr_slice) >= 4
                and expr_slice[0][0] in ("ident", "qident")
                and expr_slice[1] == ("punct", ".")
                and expr_slice[2][0] in ("ident", "qident")
                and expr_slice[3] == ("punct", "(")
            ):
                synth_name = (_tok_name(expr_slice[2]) or "").lower()
            elif inferred_type:
                synth_name = f"__expr_{len(ordered_cols) + 1}"
            if synth_name and any(prev_n == synth_name for prev_n, _ in ordered_cols):
                synth_name = f"{synth_name}_{len(ordered_cols) + 1}"
            ordered_cols.append((synth_name, inferred_type))
    return ordered_cols


def _parse_set_config_search_path(
    toks: list[tuple[str, str]], start_idx: int
) -> tuple[list[str] | None, bool]:
    """If `toks[start_idx:]` is `set_config(param, val, ...)`, return
    `(parsed_schemas_or_None, is_dynamic_search_path)`. Folds static string
    expressions (`chr(115) || 'earch_path'`) before matching ([P0-2])."""
    n = len(toks)
    if (
        start_idx + 1 >= n
        or (_tok_name(toks[start_idx]) or "").lower() != "set_config"
        or toks[start_idx + 1] != ("punct", "(")
    ):
        return None, False
    end_p = _skip_parens(toks, start_idx + 1)
    args = _split_top_level_commas(toks[start_idx + 2:end_p - 1])
    if len(args) < 2:
        return None, False
    named = [_unwrap_named_arg(a) for a in args]
    a0 = next((av for an, av in named if an == "setting_name"), named[0][1])
    a1 = next((av for an, av in named if an == "new_value"), named[1][1])
    param = _eval_static_string_expr(a0)
    val = _eval_static_string_expr(a1)
    if param is None or val is None:
        return None, True
    if param.strip().lower() != "search_path":
        return None, False
    schemas: list[str] = []
    for part in val.split(","):
        cleaned = part.strip().strip('"')
        if cleaned:
            schemas.append(cleaned)
    return (schemas or None), False


def _collect_query_source_relations(
    query_toks: list[tuple[str, str]],
    *,
    snap: SchemaSnapshot,
    search_path: list[str],
    cte_names: set[str] | None = None,
    unpinned_search_path: bool = False,
) -> set[tuple[str, str]]:
    """Collect all `(schema, rel)` source and DML-target tables/views referenced
    by a SQL query or PL/pgSQL block (CTEs including DML CTEs `INSERT INTO` /
    `UPDATE` / `DELETE FROM` / `MERGE INTO`, `SELECT`/`PERFORM` `FROM`/`JOIN`/
    comma-joins, `TABLE` shorthand including `FOR r IN TABLE <rel>`, set
    operations, nested subqueries, and in-body `SET [LOCAL] search_path` /
    `set_config('search_path', ...)`), skipping CTE names and function calls."""
    sources: set[tuple[str, str]] = set()
    local_ctes: set[str] = set(cte_names) if cte_names else set()
    active_sp: list[str] = list(search_path) if search_path else ["public"]
    allow_any_schema: bool = unpinned_search_path

    def _cur_default_schema() -> str:
        return _default_schema(active_sp)

    def _resolve_rel(sc: str, rel: str, was_qualified: bool) -> list[tuple[str, str]]:
        if was_qualified:
            return [(sc, rel)]
        for cand_sc in active_sp:
            if (
                (cand_sc, rel) in snap.tables
                or (cand_sc, rel) in snap.views
                or (cand_sc, rel) in snap.custom_types
            ):
                return [(cand_sc, rel)]
        if allow_any_schema:
            matches = [
                k
                for k in (set(snap.tables) | set(snap.views) | set(snap.custom_types))
                if k[1] == rel
            ]
            if matches:
                return matches
        return [(sc, rel)]

    def _add_rel(sc: str, rel: str, was_qualified: bool) -> None:
        for cand in _resolve_rel(sc, rel, was_qualified):
            sources.add(cand)

    def _update_sp(new_sp: list[str]) -> None:
        if not new_sp:
            return
        merged = list(new_sp)
        for s in active_sp:
            if s not in merged:
                merged.append(s)
        active_sp[:] = merged

    # 0. Scan `:: <qual_type>` and `CAST(... AS <qual_type>)` for table/view
    #    row-types & composite types (catches `jsonb_populate_record(NULL::spine.graph_nodes, ...)`).
    for idx_t in range(len(query_toks) - 1):
        if query_toks[idx_t] == ("op", "::") and query_toks[idx_t + 1][0] in ("ident", "qident"):
            ty_sc, ty_nm, nxt_t = _parse_qualified(
                query_toks, idx_t + 1, default_schema=_cur_default_schema()
            )
            for cand in _resolve_rel(ty_sc, ty_nm, nxt_t > idx_t + 2):
                if cand in snap.tables or cand in snap.views or cand in snap.custom_types:
                    sources.add(cand)
        elif (
            _tok_upper(query_toks[idx_t]) == "CAST"
            and query_toks[idx_t + 1] == ("punct", "(")
        ):
            end_c = _skip_parens(query_toks, idx_t + 1)
            c_inner = query_toks[idx_t + 2:end_c - 1]
            cd = 0
            for j_c, ct in enumerate(c_inner):
                if ct == ("punct", "("):
                    cd += 1
                elif ct == ("punct", ")"):
                    cd = max(0, cd - 1)
                elif cd == 0 and _tok_upper(ct) == "AS" and j_c + 1 < len(c_inner):
                    if c_inner[j_c + 1][0] in ("ident", "qident"):
                        ty_sc, ty_nm, nxt_t = _parse_qualified(
                            c_inner, j_c + 1, default_schema=_cur_default_schema()
                        )
                        for cand in _resolve_rel(ty_sc, ty_nm, nxt_t > j_c + 2):
                            if cand in snap.tables or cand in snap.views or cand in snap.custom_types:
                                sources.add(cand)
                    break

    i = 0
    n = len(query_toks)
    # 1. Leading WITH [RECURSIVE] CTEs — only advance if at least one genuine
    #    `cte_name [(cols)] AS [(NOT)? MATERIALIZED] (...)` is parsed so
    #    policy `WITH CHECK (...)` is never swallowed ([P0-4]).
    if i < n and _tok_upper(query_toks[i]) == "WITH":
        i_save = i
        k = i + 1
        if k < n and _tok_upper(query_toks[k]) == "RECURSIVE":
            k += 1
        parsed_any_cte = False
        while k < n:
            if query_toks[k][0] not in ("ident", "qident"):
                break
            cte_name = _tok_name(query_toks[k]) or ""
            k_item_save = k
            k += 1
            if k < n and query_toks[k] == ("punct", "("):
                k = _skip_parens(query_toks, k)
            if k < n and _tok_upper(query_toks[k]) == "AS":
                k += 1
            else:
                k = k_item_save
                break
            while k < n and _tok_upper(query_toks[k]) in ("NOT", "MATERIALIZED"):
                k += 1
            if k < n and query_toks[k] == ("punct", "("):
                if cte_name:
                    local_ctes.add(cte_name)
                end_b = _skip_parens(query_toks, k)
                sources.update(
                    _collect_query_source_relations(
                        query_toks[k + 1:end_b - 1],
                        snap=snap,
                        search_path=active_sp,
                        cte_names=local_ctes,
                        unpinned_search_path=allow_any_schema,
                    )
                )
                k = end_b
                parsed_any_cte = True
            else:
                k = k_item_save
                break
            if k < n and query_toks[k] == ("punct", ","):
                k += 1
                continue
            break
        i = k if parsed_any_cte else i_save

    stop_words = {
        "WHERE", "GROUP", "HAVING", "WINDOW", "ORDER", "LIMIT", "OFFSET",
        "FETCH", "FOR", "UNION", "INTERSECT", "EXCEPT", "RETURNING",
        "LOOP", "THEN", "ELSE", "ELSIF", "END", "RETURN", "SET", "VALUES",
    }
    join_words = {
        "JOIN", "INNER", "LEFT", "RIGHT", "FULL", "CROSS", "NATURAL",
        "OUTER", "LATERAL", "ONLY",
    }
    alias_stop = stop_words | join_words | {
        "ON", "USING", "AS", "SET", "VALUES", "SELECT", "WHERE", "FROM",
        "TABLESAMPLE", "WITH", "INTO",
    }
    table_kw_prev_skip = frozenset({
        "CREATE", "ALTER", "DROP", "RETURNS", "LOCK", "TEMPORARY", "TEMP",
        "UNLOGGED", "FOREIGN", "TRUNCATE",
    })
    dml_prev_skip = frozenset({"FOR", "ON", "BEFORE", "AFTER", "INSTEAD", "OR"})

    saw_select = False
    in_from = False
    after_delete_or_merge = False
    case_depth = 0
    while i < n:
        t = query_toks[i]
        u = _tok_upper(t)
        prev_u = _tok_upper(query_toks[i - 1]) if i > 0 else None

        # Statement / block boundary resets query state ([P0-6c])
        if t == ("punct", ";"):
            saw_select = False
            in_from = False
            after_delete_or_merge = False
            case_depth = 0
            i += 1
            continue

        # Track SQL `CASE ... WHEN ... THEN ... ELSE ... END` expressions so
        # `THEN` / `ELSE` / `END` inside a SELECT list or clause NEVER reset
        # `saw_select` or `in_from` ([P0-2a..d]).
        if u == "CASE" and (saw_select or in_from):
            case_depth += 1
            i += 1
            continue
        if u == "END" and case_depth > 0:
            case_depth -= 1
            i += 1
            continue
        if case_depth > 0 and u in ("THEN", "ELSE", "WHEN"):
            i += 1
            continue

        # In-body `SET [SESSION|LOCAL] search_path` / `SET SCHEMA` / `set_config` ([P0-6a], [P0-2])
        if u == "SET" and not in_from:
            parsed_sp = _parse_set_search_path(query_toks[i:])
            if parsed_sp is not None:
                _update_sp(parsed_sp)
                i += 1
                continue
        if (_tok_name(query_toks[i]) or "").lower() == "set_config":
            sc_sp, is_dyn_sp = _parse_set_config_search_path(query_toks, i)
            if sc_sp is not None:
                _update_sp(sc_sp)
            elif is_dyn_sp:
                allow_any_schema = True

        # Nested `WITH [RECURSIVE] cte AS (...)` after statement boundaries inside routine bodies
        if u == "WITH" and not in_from and prev_u in (None, "BEGIN", "THEN", "ELSE", "LOOP", "QUERY", "RETURN", "ALSO", "INSTEAD", "(") or (
            u == "WITH" and not in_from and i > 0 and query_toks[i - 1] == ("punct", ";")
        ):
            k = i + 1
            if k < n and _tok_upper(query_toks[k]) == "RECURSIVE":
                k += 1
            parsed_any_cte = False
            while k < n:
                if query_toks[k][0] not in ("ident", "qident"):
                    break
                cte_name = _tok_name(query_toks[k]) or ""
                k_save = k
                k += 1
                if k < n and query_toks[k] == ("punct", "("):
                    k = _skip_parens(query_toks, k)
                if k < n and _tok_upper(query_toks[k]) == "AS":
                    k += 1
                else:
                    k = k_save
                    break
                while k < n and _tok_upper(query_toks[k]) in ("NOT", "MATERIALIZED"):
                    k += 1
                if k < n and query_toks[k] == ("punct", "("):
                    if cte_name:
                        local_ctes.add(cte_name)
                    end_b = _skip_parens(query_toks, k)
                    sources.update(
                        _collect_query_source_relations(
                            query_toks[k + 1:end_b - 1],
                            snap=snap,
                            search_path=active_sp,
                            cte_names=local_ctes,
                            unpinned_search_path=allow_any_schema,
                        )
                    )
                    k = end_b
                    parsed_any_cte = True
                else:
                    break
                if k < n and query_toks[k] == ("punct", ","):
                    k += 1
                    continue
                break
            if parsed_any_cte:
                i = k
                continue

        if t == ("punct", "("):
            end_p = _skip_parens(query_toks, i)
            inner = query_toks[i + 1:end_p - 1]
            if inner:
                first_u = _tok_upper(inner[0])
                if in_from and first_u not in ("SELECT", "WITH", "TABLE", "VALUES", "INSERT", "UPDATE", "DELETE", "MERGE"):
                    # Parenthesized join expression e.g. `FROM (a JOIN b ON ...)`
                    sources.update(
                        _collect_query_source_relations(
                            [("ident", "SELECT"), ("ident", "FROM")] + inner,
                            snap=snap,
                            search_path=active_sp,
                            cte_names=local_ctes,
                            unpinned_search_path=allow_any_schema,
                        )
                    )
                else:
                    sources.update(
                        _collect_query_source_relations(
                            inner,
                            snap=snap,
                            search_path=active_sp,
                            cte_names=local_ctes,
                            unpinned_search_path=allow_any_schema,
                        )
                    )
            i = end_p
            if in_from:
                if i < n and _tok_upper(query_toks[i]) == "AS":
                    i += 2
                elif i < n and query_toks[i][0] in ("ident", "qident") and _tok_upper(query_toks[i]) not in alias_stop:
                    i += 1
                if i < n and query_toks[i] == ("punct", "("):
                    i = _skip_parens(query_toks, i)
            continue

        if u in ("SELECT", "PERFORM"):
            saw_select = True
            in_from = False
            after_delete_or_merge = False
            i += 1
            continue

        # DML targets: `INSERT INTO`, `DELETE FROM`, `UPDATE`, `MERGE INTO`, `TRUNCATE` ([P0-6b], [P0-5d])
        if u == "INSERT" and i + 1 < n and _tok_upper(query_toks[i + 1]) == "INTO" and prev_u not in dml_prev_skip:
            k = i + 2
            if k < n and query_toks[k][0] in ("ident", "qident"):
                sc, rel, nxt = _parse_qualified(query_toks, k, default_schema=_cur_default_schema())
                was_q = nxt > k + 1
                if not (not was_q and rel in local_ctes):
                    _add_rel(sc, rel, was_q)
                saw_select = False
                in_from = False
                after_delete_or_merge = False
                i = nxt
                continue
        if u == "DELETE" and i + 1 < n and _tok_upper(query_toks[i + 1]) == "FROM" and prev_u not in dml_prev_skip:
            k = i + 2
            if k < n and _tok_upper(query_toks[k]) == "ONLY":
                k += 1
            if k < n and query_toks[k][0] in ("ident", "qident"):
                sc, rel, nxt = _parse_qualified(query_toks, k, default_schema=_cur_default_schema())
                was_q = nxt > k + 1
                if not (not was_q and rel in local_ctes):
                    _add_rel(sc, rel, was_q)
                if nxt < n and query_toks[nxt] == ("op", "*"):
                    nxt += 1
                saw_select = False
                in_from = False
                after_delete_or_merge = True
                i = nxt
                continue
        if u == "MERGE" and i + 1 < n and _tok_upper(query_toks[i + 1]) == "INTO" and prev_u not in dml_prev_skip:
            k = i + 2
            if k < n and _tok_upper(query_toks[k]) == "ONLY":
                k += 1
            if k < n and query_toks[k][0] in ("ident", "qident"):
                sc, rel, nxt = _parse_qualified(query_toks, k, default_schema=_cur_default_schema())
                was_q = nxt > k + 1
                if not (not was_q and rel in local_ctes):
                    _add_rel(sc, rel, was_q)
                if nxt < n and query_toks[nxt] == ("op", "*"):
                    nxt += 1
                saw_select = False
                in_from = False
                after_delete_or_merge = True
                i = nxt
                continue
        if u == "UPDATE" and not in_from and prev_u not in dml_prev_skip and i + 1 < n:
            k = i + 1
            if _tok_upper(query_toks[k]) == "ONLY":
                k += 1
            if (
                k < n
                and query_toks[k][0] in ("ident", "qident")
                and _tok_upper(query_toks[k]) not in ("OR", "ON", "OF", "NO", "KEY", "NOWAIT", "SKIP", "CASCADE", "RESTRICT", "SET")
            ):
                sc, rel, nxt = _parse_qualified(query_toks, k, default_schema=_cur_default_schema())
                # Confirm it's a real UPDATE statement (optional `*` + optional alias + SET — [P0-5d])
                probe = nxt
                if probe < n and query_toks[probe] == ("op", "*"):
                    probe += 1
                if probe < n and _tok_upper(query_toks[probe]) == "AS":
                    probe += 2
                elif probe < n and query_toks[probe][0] in ("ident", "qident") and _tok_upper(query_toks[probe]) != "SET":
                    probe += 1
                if probe < n and _tok_upper(query_toks[probe]) == "SET":
                    was_q = nxt > k + 1
                    if not (not was_q and rel in local_ctes):
                        _add_rel(sc, rel, was_q)
                    saw_select = True  # allow `UPDATE t SET ... FROM src`
                    in_from = False
                    after_delete_or_merge = False
                    i = probe
                    continue
        if u == "TRUNCATE" and not in_from and prev_u not in dml_prev_skip and i + 1 < n:
            k = i + 1
            if k < n and _tok_upper(query_toks[k]) == "TABLE":
                k += 1
            if k < n and _tok_upper(query_toks[k]) == "ONLY":
                k += 1
            if k < n and query_toks[k][0] in ("ident", "qident"):
                sc, rel, nxt = _parse_qualified(query_toks, k, default_schema=_cur_default_schema())
                was_q = nxt > k + 1
                if not (not was_q and rel in local_ctes):
                    _add_rel(sc, rel, was_q)
                if nxt < n and query_toks[nxt] == ("op", "*"):
                    nxt += 1
                i = nxt
                continue

        # `TABLE [ONLY] <rel> [*]` (query shorthand, `FOR r IN TABLE <rel>`, `RETURN QUERY TABLE <rel>`) ([P0-6c])
        if (
            u == "TABLE"
            and not in_from
            and prev_u not in table_kw_prev_skip
            and (not saw_select or prev_u in ("IN", "QUERY", "FOR", "UNION", "INTERSECT", "EXCEPT", "AS"))
        ):
            k = i + 1
            if k < n and _tok_upper(query_toks[k]) == "ONLY":
                k += 1
            if k < n and query_toks[k][0] in ("ident", "qident") and not (k + 1 < n and query_toks[k + 1] == ("punct", "(")):
                sc, rel, nxt = _parse_qualified(query_toks, k, default_schema=_cur_default_schema())
                was_q = nxt > k + 1
                if not (not was_q and rel in local_ctes):
                    _add_rel(sc, rel, was_q)
                if nxt < n and query_toks[nxt] == ("op", "*"):
                    nxt += 1
                i = nxt
                continue

        if saw_select and not in_from and u == "FROM" and prev_u != "DISTINCT":
            in_from = True
            i += 1
            continue

        if after_delete_or_merge and not in_from and u == "USING":
            in_from = True
            after_delete_or_merge = False
            i += 1
            continue

        if in_from:
            if u in stop_words and not (case_depth > 0 and u in ("THEN", "ELSE", "END")):
                in_from = False
                if u in ("UNION", "INTERSECT", "EXCEPT", "LOOP", "THEN", "ELSE", "ELSIF", "END", "RETURN"):
                    saw_select = False
                i += 1
                continue
            if u in join_words or t == ("punct", ","):
                i += 1
                continue
            if u in ("ON", "USING"):
                i += 1
                on_case_depth = 0
                while i < n:
                    if query_toks[i] == ("punct", "("):
                        end_p = _skip_parens(query_toks, i)
                        sources.update(
                            _collect_query_source_relations(
                                query_toks[i + 1:end_p - 1],
                                snap=snap,
                                search_path=active_sp,
                                cte_names=local_ctes,
                                unpinned_search_path=allow_any_schema,
                            )
                        )
                        i = end_p
                        continue
                    ui = _tok_upper(query_toks[i])
                    if ui == "CASE":
                        on_case_depth += 1
                        i += 1
                        continue
                    if ui == "END" and on_case_depth > 0:
                        on_case_depth -= 1
                        i += 1
                        continue
                    if on_case_depth == 0 and (
                        ui in join_words
                        or ui in stop_words
                        or query_toks[i] in (("punct", ","), ("punct", ";"))
                    ):
                        break
                    i += 1
                continue
            if t[0] in ("ident", "qident"):
                sc, rel, nxt = _parse_qualified(query_toks, i, default_schema=_cur_default_schema())
                was_q = nxt > i + 1
                if nxt < n and query_toks[nxt] == ("punct", "("):
                    # Table-returning function call (e.g. `jsonb_each_text(...)`, `unnest(...)`)
                    end_f = _skip_parens(query_toks, nxt)
                    sources.update(
                        _collect_query_source_relations(
                            query_toks[nxt + 1:end_f - 1],
                            snap=snap,
                            search_path=active_sp,
                            cte_names=local_ctes,
                            unpinned_search_path=allow_any_schema,
                        )
                    )
                    i = end_f
                    if i + 1 < n and _tok_upper(query_toks[i]) == "WITH" and _tok_upper(query_toks[i + 1]) == "ORDINALITY":
                        i += 2
                else:
                    if not (not was_q and rel in local_ctes):
                        _add_rel(sc, rel, was_q)
                    i = nxt
                    if i < n and query_toks[i] == ("op", "*"):
                        i += 1
                    if i < n and _tok_upper(query_toks[i]) == "TABLESAMPLE":
                        i += 2
                        if i < n and query_toks[i] == ("punct", "("):
                            i = _skip_parens(query_toks, i)
                # Skip optional `[AS] alias [(col_aliases)]`
                if i < n and _tok_upper(query_toks[i]) == "AS":
                    i += 1
                    if i < n and query_toks[i][0] in ("ident", "qident"):
                        i += 1
                elif i < n and query_toks[i][0] in ("ident", "qident") and _tok_upper(query_toks[i]) not in alias_stop:
                    i += 1
                if i < n and query_toks[i] == ("punct", "("):
                    i = _skip_parens(query_toks, i)
                continue

        if case_depth == 0 and u in ("UNION", "INTERSECT", "EXCEPT", "LOOP", "BEGIN", "THEN", "ELSE", "ELSIF", "END", "RETURN", "DO"):
            saw_select = False
            in_from = False
            after_delete_or_merge = False
        i += 1

    return sources


def _collect_query_write_targets(
    query_toks: list[tuple[str, str]],
    *,
    snap: SchemaSnapshot,
    search_path: list[str],
    unpinned_search_path: bool = False,
) -> set[tuple[str, str]]:
    """Collect DML write-target relations (`INSERT INTO`, `UPDATE`, `MERGE INTO`)
    from a routine or rule body so chained trigger/rule write-targets propagate
    person/place taint transitively ([P0-5c])."""
    writes: set[tuple[str, str]] = set()
    active_sp: list[str] = list(search_path) if search_path else ["public"]
    allow_any_schema: bool = unpinned_search_path
    dml_prev_skip = frozenset({"FOR", "ON", "BEFORE", "AFTER", "INSTEAD", "OR"})

    def _add_w(sc: str, rel: str, was_q: bool) -> None:
        if was_q:
            writes.add((sc, rel))
            return
        for cand_sc in active_sp:
            if (cand_sc, rel) in snap.tables or (cand_sc, rel) in snap.views:
                writes.add((cand_sc, rel))
                return
        if allow_any_schema:
            matches = [k for k in (set(snap.tables) | set(snap.views)) if k[1] == rel]
            if matches:
                writes.update(matches)
                return
        writes.add((sc, rel))

    i = 0
    n = len(query_toks)
    while i < n:
        u = _tok_upper(query_toks[i])
        prev_u = _tok_upper(query_toks[i - 1]) if i > 0 else None
        if u == "SET":
            parsed_sp = _parse_set_search_path(query_toks[i:])
            if parsed_sp is not None:
                active_sp[:] = parsed_sp + [s for s in active_sp if s not in parsed_sp]
        elif (_tok_name(query_toks[i]) or "").lower() == "set_config":
            sc_sp, is_dyn = _parse_set_config_search_path(query_toks, i)
            if sc_sp is not None:
                active_sp[:] = sc_sp + [s for s in active_sp if s not in sc_sp]
            elif is_dyn:
                allow_any_schema = True
        elif u in ("INSERT", "MERGE") and i + 1 < n and _tok_upper(query_toks[i + 1]) == "INTO" and prev_u not in dml_prev_skip:
            k = i + 2
            if k < n and _tok_upper(query_toks[k]) == "ONLY":
                k += 1
            if k < n and query_toks[k][0] in ("ident", "qident"):
                sc, rel, nxt = _parse_qualified(query_toks, k, default_schema=_default_schema(active_sp))
                _add_w(sc, rel, nxt > k + 1)
                i = nxt
                continue
        elif u == "UPDATE" and prev_u not in dml_prev_skip and i + 1 < n:
            k = i + 1
            if _tok_upper(query_toks[k]) == "ONLY":
                k += 1
            if (
                k < n
                and query_toks[k][0] in ("ident", "qident")
                and _tok_upper(query_toks[k]) not in ("OR", "ON", "OF", "NO", "KEY", "NOWAIT", "SKIP", "CASCADE", "RESTRICT", "SET")
            ):
                sc, rel, nxt = _parse_qualified(query_toks, k, default_schema=_default_schema(active_sp))
                probe = nxt
                if probe < n and query_toks[probe] == ("op", "*"):
                    probe += 1
                if probe < n and _tok_upper(query_toks[probe]) == "AS":
                    probe += 2
                elif probe < n and query_toks[probe][0] in ("ident", "qident") and _tok_upper(query_toks[probe]) != "SET":
                    probe += 1
                if probe < n and _tok_upper(query_toks[probe]) == "SET":
                    _add_w(sc, rel, nxt > k + 1)
                    i = probe
                    continue
        i += 1
    return writes


def _is_trivial_trigger_return_expr(expr: list[tuple[str, str]]) -> bool:
    """True ONLY when a trigger `RETURN <expr>;` returns `NEW`, `OLD`, `NULL`,
    or a `CASE ... END` whose every `THEN`/`ELSE` branch is `NEW`, `OLD`, or
    `NULL` (so `RETURN ROW(...)` or `RETURN rec` is caught as mutating `NEW`)."""
    toks = _unwrap_whole_expr_wrappers(expr)
    if not toks:
        return True
    if len(toks) == 1 and _tok_upper(toks[0]) in ("NEW", "OLD", "NULL"):
        return True
    if _tok_upper(toks[0]) == "CASE" and _tok_upper(toks[-1]) == "END":
        d = 0
        branch_starts: list[int] = []
        branch_ends: list[int] = []
        for idx in range(1, len(toks) - 1):
            t = toks[idx]
            if t == ("punct", "("):
                d += 1
            elif t == ("punct", ")"):
                d = max(0, d - 1)
            elif d == 0 and _tok_upper(t) in ("THEN", "ELSE"):
                branch_starts.append(idx + 1)
            elif d == 0 and _tok_upper(t) == "WHEN" and len(branch_starts) > len(branch_ends):
                branch_ends.append(idx)
        while len(branch_ends) < len(branch_starts):
            branch_ends.append(len(toks) - 1)
        return bool(branch_starts) and all(
            _is_trivial_trigger_return_expr(toks[bs:be])
            for bs, be in zip(branch_starts, branch_ends)
        )
    return False


def _body_mutates_new_row(
    toks: list[tuple[str, str]],
    *,
    is_trigger: bool = False,
) -> bool:
    """True when a PL/pgSQL trigger body mutates `NEW`:
    - column assignment `NEW.<col> := ...` / `NEW.<col> = ...`
    - column `SELECT ... INTO [STRICT] NEW.<col>`
    - whole-row assignment `NEW := ...` / statement-start `NEW = ...`
    - whole-row `SELECT ... INTO [STRICT] NEW`
    - trigger `RETURN <expr>` replacing `NEW` (e.g. `RETURN ROW(...)` or
      `RETURN rec` — [P0-5e])."""
    n = len(toks)
    stmt_starts = (None, "BEGIN", "THEN", "ELSE", "LOOP", "EXCEPTION")
    into_stops = frozenset({"SELECT", "PERFORM", "RETURNING", "BEGIN", "THEN", "ELSE", "LOOP", "FROM"})
    for i in range(n):
        u = _tok_upper(toks[i])
        if u == "NEW":
            # Advance past chained `. <ident|qident>` and balanced `[ ... ]` segments ([P0-6])
            j = i + 1
            while j < n:
                if toks[j] == ("punct", ".") and j + 1 < n and toks[j + 1][0] in ("ident", "qident"):
                    j += 2
                elif toks[j] == ("punct", "["):
                    bd = 1
                    j += 1
                    while j < n and bd > 0:
                        if toks[j] == ("punct", "["):
                            bd += 1
                        elif toks[j] == ("punct", "]"):
                            bd -= 1
                        j += 1
                else:
                    break
            prev_tok = toks[i - 1] if i > 0 else None
            at_stmt_start = (
                prev_tok is None
                or prev_tok == ("punct", ";")
                or _tok_upper(prev_tok) in stmt_starts
            )
            # 1. Column / subscript / composite field or whole-row assignment
            if j < n and (
                toks[j] == ("op", ":=")
                or (toks[j] == ("op", "=") and at_stmt_start)
            ):
                return True
            # 2. `SELECT ... INTO [STRICT] ..., NEW[.<col>...]` (unbounded to stmt boundary — [P0-6])
            if i >= 1 and (_tok_upper(toks[i - 1]) in ("INTO", "STRICT") or toks[i - 1] == ("punct", ",")):
                for back in range(i - 1, -1, -1):
                    if toks[back] == ("punct", ";"):
                        break
                    bu = _tok_upper(toks[back])
                    if bu == "INTO":
                        return True
                    if bu in into_stops:
                        break
        elif is_trigger and u == "RETURN":
            # Skip `RETURN NEXT` / `RETURN QUERY`
            if i + 1 < n and _tok_upper(toks[i + 1]) in ("NEXT", "QUERY"):
                continue
            end_r = i + 1
            while end_r < n and toks[end_r] != ("punct", ";"):
                end_r += 1
            ret_expr = toks[i + 1:end_r]
            if ret_expr and not _is_trivial_trigger_return_expr(ret_expr):
                return True
    return False


def _routine_signature_type_names(
    r_params: list[tuple[str, str]],
    r_out_cols: list[tuple[str, str]],
    r_ret_type: str = "",
) -> set[str]:
    """Return base type names referenced in a routine's parameter/OUT/return
    signature so implicit user casts on parameter types are discovered even
    when the type name does not appear inside the routine body ([P0-5])."""
    names: set[str] = set()
    raw_types = [pt for _, pt in r_params] + [ot for _, ot in r_out_cols]
    if r_ret_type:
        raw_types.append(r_ret_type)
    for rt in raw_types:
        if not rt:
            continue
        _sc, tnm = _parse_type_ref(rt)
        if tnm:
            names.add(tnm)
            if tnm.startswith("_") and len(tnm) > 1:
                names.add(tnm[1:])
    return names


def _collect_operator_and_cast_routines(
    toks: list[tuple[str, str]],
    snap: SchemaSnapshot,
    default_schema: str = "public",
    extra_type_names: set[str] | None = None,
) -> set[tuple[str, str]]:
    """Collect `(fn_schema, fn_name)` for any user-defined operator (`CREATE
    OPERATOR`) or user-defined cast (`CREATE CAST ... WITH FUNCTION ...`)
    invoked inside `toks` — including `AS IMPLICIT` casts without an explicit
    `::dst_type` token and casts triggered by routine parameter/return types
    ([P0-5], [P0-5b], [P1 L1-3])."""
    found: set[tuple[str, str]] = set()
    if not snap.operator_funcs and not snap.cast_funcs:
        return found
    n = len(toks)
    op_by_sym: dict[str, set[tuple[str, str]]] = {}
    for (_osc, osym), fns in snap.operator_funcs.items():
        op_by_sym.setdefault(osym, set()).update(fns)

    mentioned_idents: set[str] = set(extra_type_names) if extra_type_names else set()
    explicit_cast_targets: set[tuple[str, str]] = set()
    explicit_cast_target_names: set[str] = set()

    def _canon_cast_type(sc: str, nm: str) -> str:
        if sc in ("", "pg_catalog"):
            low = " ".join(nm.lower().split())
            return _PG_TYPE_ALIASES.get(low, low)
        return nm

    i = 0
    while i < n:
        kind, val = toks[i]
        if kind in ("ident", "qident"):
            nm = _tok_name(toks[i])
            if nm:
                mentioned_idents.add(nm)
        # 1. `OPERATOR([sc.]sym)`
        if kind == "ident" and val.upper() == "OPERATOR" and i + 1 < n and toks[i + 1] == ("punct", "("):
            end_op = _skip_parens(toks, i + 1)
            op_inner = toks[i + 2:end_op - 1]
            dot_pos = max((k for k, tk in enumerate(op_inner) if tk == ("punct", ".")), default=-1)
            op_sc = _tok_name(op_inner[dot_pos - 1]) if dot_pos >= 1 else ""
            op_slice = op_inner[dot_pos + 1:] if dot_pos != -1 else op_inner
            op_sym = "".join(tk[1] for tk in op_slice if tk[0] == "op")
            if op_sym:
                if op_sc and (op_sc, op_sym) in snap.operator_funcs:
                    found.update(snap.operator_funcs[(op_sc, op_sym)])
                elif not op_sc and op_sym in op_by_sym:
                    found.update(op_by_sym[op_sym])
            i = end_op
            continue
        # 2. Bare multi-char / user-defined operator symbol
        if kind == "op" and op_by_sym and (i == 0 or toks[i - 1][0] != "op"):
            op_end = i
            parts: list[str] = []
            while op_end < n and toks[op_end][0] == "op":
                parts.append(toks[op_end][1])
                op_end += 1
            op_sym = "".join(parts)
            if op_sym in op_by_sym:
                found.update(op_by_sym[op_sym])
            i = op_end
            continue
        # 3. `:: [sc.]dst_type` or `CAST(... AS [sc.]dst_type)` for user-defined casts,
        #    normalizing multi-word SQL types & PG built-in aliases ([P0-1]).
        if snap.cast_funcs and toks[i] == ("op", "::") and i + 1 < n and toks[i + 1][0] in ("ident", "qident"):
            end_t = _consume_cast_type_tail(toks, i)
            if end_t > i + 1:
                tsc_opt, tnm = _parse_type_ref(_render_tokens(toks[i + 1:end_t]))
                if tnm:
                    tsc = tsc_opt or default_schema
                    ctnm = _canon_cast_type(tsc_opt or "", tnm)
                    explicit_cast_targets.add((tsc, ctnm))
                    explicit_cast_target_names.add(ctnm)
        elif snap.cast_funcs and _tok_upper(toks[i]) == "CAST" and i + 1 < n and toks[i + 1] == ("punct", "("):
            end_c = _skip_parens(toks, i + 1)
            c_inner = toks[i + 2:end_c - 1]
            cd = 0
            for j_c, ct in enumerate(c_inner):
                if ct == ("punct", "("):
                    cd += 1
                elif ct == ("punct", ")"):
                    cd = max(0, cd - 1)
                elif cd == 0 and _tok_upper(ct) == "AS" and j_c + 1 < len(c_inner):
                    if c_inner[j_c + 1][0] in ("ident", "qident"):
                        tsc_opt, tnm = _parse_type_ref(_render_tokens(c_inner[j_c + 1:]))
                        if tnm:
                            tsc = tsc_opt or default_schema
                            ctnm = _canon_cast_type(tsc_opt or "", tnm)
                            explicit_cast_targets.add((tsc, ctnm))
                            explicit_cast_target_names.add(ctnm)
                    break
        i += 1

    for src_key, dst_key, fn_key, is_implicit in snap.cast_funcs:
        src_sc, src_nm = src_key
        dst_sc, dst_nm = dst_key
        c_src_nm = _canon_cast_type(src_sc, src_nm)
        c_dst_nm = _canon_cast_type(dst_sc, dst_nm)
        src_is_user = bool(src_sc) or any(nm == src_nm for (_s, nm) in snap.custom_types) or any(
            nm == src_nm for (_s, nm) in snap.tables
        )
        dst_is_user = bool(dst_sc) or any(nm == dst_nm for (_s, nm) in snap.custom_types) or any(
            nm == dst_nm for (_s, nm) in snap.tables
        )
        dst_matched = (
            (dst_key in explicit_cast_targets)
            or ((dst_sc, c_dst_nm) in explicit_cast_targets)
            or (dst_nm in explicit_cast_target_names)
            or (c_dst_nm in explicit_cast_target_names)
        )
        src_mentioned = (src_nm in mentioned_idents) or (c_src_nm in mentioned_idents)
        if dst_matched and (not src_is_user or src_mentioned or dst_is_user):
            found.add(fn_key)
        elif src_is_user and src_mentioned and (is_implicit or dst_matched):
            found.add(fn_key)
    return found


def _extract_view_columns(
    explicit_cols: list[str],
    query_toks: list[tuple[str, str]],
    snap: SchemaSnapshot | None = None,
    default_schema: str = "public",
    parent_ctes: dict[str, dict[str, str]] | None = None,
) -> dict[str, str]:
    """Extract exposed column names and inferred types from a CREATE VIEW (or
    SELECT INTO / CTAS / subquery) statement, skipping leading `WITH [RECURSIVE]`
    CTEs, expanding `*` / `alias.*` against CTEs/subqueries/tables/views,
    supporting `VALUES`, `UNION [ALL]`/`INTERSECT`/`EXCEPT`, implicit aliases,
    and preserving inferred cast/column types even when `explicit_cols` renames them."""
    cte_cols: dict[str, dict[str, str]] = dict(parent_ctes) if parent_ctes else {}
    i = 0
    n = len(query_toks)
    # 1. Skip leading WITH [RECURSIVE] CTE definitions while recording their cols
    if i < n and _tok_upper(query_toks[i]) == "WITH":
        i += 1
        if i < n and _tok_upper(query_toks[i]) == "RECURSIVE":
            i += 1
        while i < n:
            if query_toks[i][0] not in ("ident", "qident"):
                break
            cte_name = _tok_name(query_toks[i]) or ""
            i += 1
            cte_explicit: list[str] = []
            if i < n and query_toks[i] == ("punct", "("):
                end_p = _skip_parens(query_toks, i)
                for part in _split_top_level_commas(query_toks[i + 1:end_p - 1]):
                    if part and _tok_name(part[0]):
                        cte_explicit.append(_tok_name(part[0]) or "")
                i = end_p
            if i < n and _tok_upper(query_toks[i]) == "AS":
                i += 1
            while i < n and _tok_upper(query_toks[i]) in ("NOT", "MATERIALIZED"):
                i += 1
            if i < n and query_toks[i] == ("punct", "("):
                end_b = _skip_parens(query_toks, i)
                sub_cols = _extract_view_columns(
                    cte_explicit,
                    query_toks[i + 1:end_b - 1],
                    snap=snap,
                    default_schema=default_schema,
                    parent_ctes=cte_cols,
                )
                if cte_name:
                    cte_cols[cte_name] = sub_cols
                i = end_b
            if i < n and query_toks[i] == ("punct", ","):
                i += 1
                continue
            break

    branches = _split_set_op_branches(query_toks[i:])
    if not branches:
        return {c: "" for c in explicit_cols} if explicit_cols else {}

    merged: list[tuple[str, str]] = _extract_single_branch_ordered_cols(
        branches[0], cte_cols, snap, default_schema
    )
    # Merge column types from subsequent UNION / INTERSECT / EXCEPT branches
    for extra_branch in branches[1:]:
        extra_cols = _extract_single_branch_ordered_cols(
            extra_branch, cte_cols, snap, default_schema
        )
        for idx, (_ecn, ectype) in enumerate(extra_cols):
            if idx < len(merged) and ectype:
                cur_cn, cur_ct = merged[idx]
                if not cur_ct or normalize_type_name(ectype) in FORBIDDEN_TYPES:
                    merged[idx] = (cur_cn, ectype)

    if explicit_cols:
        return {
            c: (merged[idx][1] if idx < len(merged) else "")
            for idx, c in enumerate(explicit_cols)
        }
    return {cname: ctype for cname, ctype in merged if cname}


def _fold_string_concat(toks: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Fold adjacent SQL string-literal concatenations (`'a' || 'b' || 'c'`)
    into a single `('string', 'abc')` token so split `intake_meta` references
    like `'SELECT ... FROM ' || 'intake_meta' || '.report_meta'` are visible."""
    out: list[tuple[str, str]] = []
    i = 0
    n = len(toks)
    while i < n:
        if toks[i][0] in ("string", "dollar_str"):
            acc = toks[i][1]
            j = i + 1
            while (
                j + 1 < n
                and toks[j] == ("op", "||")
                and toks[j + 1][0] in ("string", "dollar_str")
            ):
                acc += toks[j + 1][1]
                j += 2
            out.append(("string", acc) if j > i + 1 else toks[i])
            i = j
        else:
            out.append(toks[i])
            i += 1
    return out


def _tokens_set_search_path_to_intake_meta(toks: list[tuple[str, str]]) -> bool:
    """True when `toks` contains `SET [SESSION|LOCAL] search_path ... intake_meta`,
    `SET [SESSION|LOCAL] SCHEMA 'intake_meta'`, or `set_config(...)` whose 1st
    arg is dynamic OR folds to `'search_path'` with a dynamic or `intake_meta`
    value ([P0-2])."""
    toks = _fold_static_string_exprs(toks)
    n = len(toks)
    for idx in range(n):
        u = _tok_upper(toks[idx])
        if u == "SET":
            parsed = _parse_set_search_path(toks[idx:])
            if parsed is not None and any(s.lower() == "intake_meta" for s in parsed):
                return True
        elif (_tok_name(toks[idx]) or "").lower() == "set_config" and idx + 1 < n and toks[idx + 1] == ("punct", "("):
            end_p = _skip_parens(toks, idx + 1)
            args = _split_top_level_commas(toks[idx + 2:end_p - 1])
            if len(args) >= 2:
                named = [_unwrap_named_arg(a) for a in args]
                a0 = next((av for an, av in named if an == "setting_name"), named[0][1])
                a1 = next((av for an, av in named if an == "new_value"), named[1][1])
                param = _eval_static_string_expr(a0)
                val = _eval_static_string_expr(a1)
                if param is None or val is None:
                    # Dynamic parameter name OR value (e.g. `set_config('s' || p, 'i' || v, true)`): fail closed ([P0-1a])
                    return True
                if param.strip().lower() == "search_path" and "intake_meta" in val.lower():
                    return True
    return False


def _collect_called_routines(
    toks: list[tuple[str, str]],
) -> set[tuple[str, str]]:
    """Collect `(schema_or_empty, func_name)` for every routine call in `toks`
    (used for transitive `view -> routine -> relation` and `routine -> routine`
    person+place closure in both Layer 1 and Layer 2)."""
    skip_kw = frozenset({
        "SELECT", "WHERE", "AND", "OR", "NOT", "IN", "EXISTS", "VALUES",
        "TABLE", "FROM", "USING", "ON", "CASE", "WHEN", "CAST", "COALESCE",
        "NULLIF", "GREATEST", "LEAST", "ARRAY", "ROW", "OVER", "FILTER",
        "WITHIN", "EXTRACT", "SUBSTRING", "TRIM", "POSITION", "OVERLAY",
        "LATERAL", "RETURNING", "CHECK", "UNIQUE", "PRIMARY", "FOREIGN",
        "REFERENCES", "INDEX", "PARTITION", "SET", "DEFAULT", "INTO", "AS",
        "IF", "ELSIF", "WHILE", "FOR", "LOOP", "PERFORM", "RETURN", "ANY",
        "SOME", "ALL", "OPERATOR", "CREATE", "ALTER", "DROP", "EXECUTE",
    })
    calls: set[tuple[str, str]] = set()
    n = len(toks)
    for idx in range(n):
        if toks[idx][0] not in ("ident", "qident"):
            continue
        if (
            idx + 3 < n
            and toks[idx + 1] == ("punct", ".")
            and toks[idx + 2][0] in ("ident", "qident")
            and toks[idx + 3] == ("punct", "(")
        ):
            sc = _tok_name(toks[idx]) or ""
            fn = _tok_name(toks[idx + 2]) or ""
            if sc and fn and sc.lower() != "pg_catalog":
                calls.add((sc, fn))
        elif (
            idx + 1 < n
            and toks[idx + 1] == ("punct", "(")
            and (idx == 0 or toks[idx - 1] != ("punct", "."))
        ):
            u = _tok_upper(toks[idx])
            if u not in skip_kw:
                fn = _tok_name(toks[idx]) or ""
                if fn:
                    calls.add(("", fn))
    return calls


def _parse_routine_args_and_return(
    arg_toks: list[tuple[str, str]],
    ret_toks: list[tuple[str, str]],
) -> tuple[list[tuple[str, str]], list[tuple[str, str]], str, list[str]]:
    """Parse PostgreSQL routine parameter list and `RETURNS` specification
    (shared by Layer 1 DDL parsing AND Layer 2 `pg_get_function_arguments` /
    `pg_get_function_result`).

    Returns `(params, out_cols, return_type, param_defaults)`."""
    params: list[tuple[str, str]] = []
    out_cols: list[tuple[str, str]] = []
    param_defaults: list[str] = []
    multi_starts = frozenset({
        "DOUBLE", "CHARACTER", "TIMESTAMP", "TIME", "BIT", "SETOF", "NATIONAL",
    })

    for part in _split_top_level_commas(arg_toks):
        if not part:
            continue
        k = 0
        mode = "IN"
        if _tok_upper(part[k]) in ("IN", "OUT", "INOUT", "VARIADIC"):
            mode = _tok_upper(part[k]) or "IN"
            k += 1
        end_arg = len(part)
        for j in range(k, len(part)):
            if _tok_upper(part[j]) == "DEFAULT" or part[j] == ("op", "="):
                end_arg = j
                def_toks = part[j + 1:]
                if def_toks:
                    param_defaults.append(_render_tokens(def_toks))
                break
        rem = part[k:end_arg]
        if not rem:
            continue
        if (
            len(rem) >= 2
            and rem[0][0] in ("ident", "qident")
            and rem[1] not in (("punct", "."), ("punct", "["), ("punct", "("))
            and _tok_upper(rem[0]) not in multi_starts
            and _tok_upper(rem[1]) != "ARRAY"
        ):
            pname = _tok_name(rem[0]) or ""
            ptype, _ = _parse_col_type_and_rest(rem[1:])
        else:
            pname = ""
            ptype, _ = _parse_col_type_and_rest(rem)
        if mode == "OUT":
            out_cols.append((pname, ptype))
        elif mode == "INOUT":
            params.append((pname, ptype))
            out_cols.append((pname, ptype))
        else:
            params.append((pname, ptype))

    return_type = ""
    if ret_toks:
        if (
            _tok_upper(ret_toks[0]) == "TABLE"
            and len(ret_toks) >= 2
            and ret_toks[1] == ("punct", "(")
        ):
            end_t = _skip_parens(ret_toks, 1)
            for col_part in _split_top_level_commas(ret_toks[2:end_t - 1]):
                if not col_part:
                    continue
                cname = _tok_name(col_part[0]) or ""
                ctype, _ = _parse_col_type_and_rest(col_part[1:]) if len(col_part) > 1 else ("", [])
                out_cols.append((cname, ctype))
        else:
            rt = ret_toks[1:] if _tok_upper(ret_toks[0]) == "SETOF" else ret_toks
            ctype, _ = _parse_col_type_and_rest(rt)
            return_type = ctype

    return params, out_cols, return_type, param_defaults


def _statement_references_intake_meta(
    toks: list[tuple[str, str]],
    *,
    intake_meta_tables: set[str] | None = None,
    intake_meta_in_search_path: bool = False,
    intake_meta_functions: set[tuple[str, str]] | None = None,
    intake_meta_owned_functions: set[str] | None = None,
    intake_meta_owned_operators: set[str] | None = None,
    intake_meta_owned_opclasses: set[str] | None = None,
    intake_meta_opclasses: set[tuple[str, str]] | None = None,
    default_schema: str = "public",
    scan_string_literals: bool = False,
    search_path_pinned: bool = True,
) -> bool:
    """True when `toks` references `intake_meta.<obj>`, sets `search_path` to
    `intake_meta` (via `SET [LOCAL] search_path` or `set_config`), references an
    unqualified `intake_meta` table/function/operator/opclass while `intake_meta`
    is on `search_path` (or when a routine's `search_path` is not pinned — [P0-6d]),
    or calls a function/opclass known to bridge `intake_meta`."""
    toks = _fold_static_string_exprs(toks)
    if _tokens_set_search_path_to_intake_meta(toks):
        return True
    can_resolve_unqualified_im = intake_meta_in_search_path or (not search_path_pinned)
    n = len(toks)
    for idx in range(n):
        # 1. Qualified `intake_meta.<obj>` (including `OPERATOR(intake_meta.==>)`)
        if (
            idx + 2 < n
            and (_tok_name(toks[idx]) or "").lower() == "intake_meta"
            and toks[idx + 1] == ("punct", ".")
            and toks[idx + 2][0] in ("ident", "qident", "op")
        ):
            return True
        # 2. Unqualified `intake_meta` table name when `intake_meta` is reachable
        #    (explicitly on `search_path` OR routine `search_path` not pinned — [P0-2])
        if (
            can_resolve_unqualified_im
            and intake_meta_tables
            and toks[idx][0] in ("ident", "qident")
            and (idx == 0 or toks[idx - 1] != ("punct", "."))
            and (_tok_name(toks[idx]) or "") in intake_meta_tables
        ):
            return True
        # 2b. Unqualified call to a function owned by `intake_meta` when reachable ([P0-6d])
        if (
            can_resolve_unqualified_im
            and intake_meta_owned_functions
            and toks[idx][0] in ("ident", "qident")
            and (idx == 0 or toks[idx - 1] != ("punct", "."))
            and idx + 1 < n
            and toks[idx + 1] == ("punct", "(")
            and (_tok_name(toks[idx]) or "") in intake_meta_owned_functions
        ):
            return True
        # 2c. Unqualified operator owned by `intake_meta` when reachable
        if (
            can_resolve_unqualified_im
            and intake_meta_owned_operators
            and toks[idx][0] == "op"
            and (idx == 0 or toks[idx - 1][0] != "op")
        ):
            op_end = idx
            op_parts: list[str] = []
            while op_end < n and toks[op_end][0] == "op":
                op_parts.append(toks[op_end][1])
                op_end += 1
            if "".join(op_parts) in intake_meta_owned_operators:
                return True
        # 2d. `intake_meta`-owned or tainted operator class/family reference ([P0-4d/e])
        if intake_meta_owned_opclasses and toks[idx][0] in ("ident", "qident"):
            if (
                can_resolve_unqualified_im
                and (idx == 0 or toks[idx - 1] != ("punct", "."))
                and (_tok_name(toks[idx]) or "") in intake_meta_owned_opclasses
            ):
                return True
        if intake_meta_opclasses and toks[idx][0] in ("ident", "qident"):
            if (
                idx + 2 < n
                and toks[idx + 1] == ("punct", ".")
                and toks[idx + 2][0] in ("ident", "qident")
            ):
                sc = _tok_name(toks[idx]) or ""
                oc = _tok_name(toks[idx + 2]) or ""
                if (sc, oc) in intake_meta_opclasses:
                    return True
            elif idx == 0 or toks[idx - 1] != ("punct", "."):
                oc = _tok_name(toks[idx]) or ""
                if (default_schema, oc) in intake_meta_opclasses or any(
                    c == oc for _s, c in intake_meta_opclasses
                ):
                    return True
        # 3. Call to a known `intake_meta`-reading function
        if intake_meta_functions and toks[idx][0] in ("ident", "qident"):
            if (
                idx + 3 < n
                and toks[idx + 1] == ("punct", ".")
                and toks[idx + 2][0] in ("ident", "qident")
                and toks[idx + 3] == ("punct", "(")
            ):
                sc = _tok_name(toks[idx]) or ""
                fn = _tok_name(toks[idx + 2]) or ""
                if (sc, fn) in intake_meta_functions or (sc.lower(), fn) in intake_meta_functions:
                    return True
            elif idx + 1 < n and toks[idx + 1] == ("punct", "("):
                fn = _tok_name(toks[idx]) or ""
                if (default_schema, fn) in intake_meta_functions or any(
                    f == fn for _s, f in intake_meta_functions
                ):
                    return True
        # 4. String literals inside PL/pgSQL functions (handles double-quoted
        #    `"intake_meta"."report_meta"`, `SET LOCAL search_path`, etc.)
        if (
            scan_string_literals
            and toks[idx][0] in ("string", "dollar_str")
        ):
            low = toks[idx][1].lower()
            should_scan = (
                "intake_meta" in low
                or "search_path" in low
                or "u&" in low
                or (
                    can_resolve_unqualified_im
                    and bool(intake_meta_tables)
                    and any(t in low for t in intake_meta_tables)
                )
                or (
                    can_resolve_unqualified_im
                    and bool(intake_meta_owned_functions)
                    and any(f in low for f in intake_meta_owned_functions)
                )
            )
            if should_scan and _statement_references_intake_meta(
                tokenize_sql(toks[idx][1]),
                intake_meta_tables=intake_meta_tables,
                intake_meta_in_search_path=intake_meta_in_search_path,
                intake_meta_functions=intake_meta_functions,
                intake_meta_owned_functions=intake_meta_owned_functions,
                intake_meta_owned_operators=intake_meta_owned_operators,
                intake_meta_owned_opclasses=intake_meta_owned_opclasses,
                intake_meta_opclasses=intake_meta_opclasses,
                default_schema=default_schema,
                scan_string_literals=False,
                search_path_pinned=search_path_pinned,
            ):
                return True
        # 5. Direct or parenthesized `EXECUTE ('...')` / `EXECUTE CAST('...' AS text)`
        if _tok_upper(toks[idx]) == "EXECUTE" and idx + 1 < n:
            exec_str, _ = _eval_static_string_operand_at(toks, idx + 1, allow_concat=True)
            if exec_str is not None and _statement_references_intake_meta(
                tokenize_sql(exec_str),
                intake_meta_tables=intake_meta_tables,
                intake_meta_in_search_path=intake_meta_in_search_path,
                intake_meta_functions=intake_meta_functions,
                intake_meta_owned_functions=intake_meta_owned_functions,
                intake_meta_owned_operators=intake_meta_owned_operators,
                intake_meta_owned_opclasses=intake_meta_owned_opclasses,
                intake_meta_opclasses=intake_meta_opclasses,
                default_schema=default_schema,
                scan_string_literals=False,
                search_path_pinned=search_path_pinned,
            ):
                return True
    return False


_SEARCH_PATH_STOP_WORDS = frozenset({
    "AS", "BEGIN", "RETURN", "RETURNS", "LANGUAGE", "IMMUTABLE", "STABLE",
    "VOLATILE", "STRICT", "CALLED", "SECURITY", "PARALLEL", "COST", "ROWS",
    "SET", "LEAKPROOF", "WINDOW", "EXTERNAL", "TRANSFORM", "NOT", "SUPPORT",
})


def _parse_set_search_path(stmt: list[tuple[str, str]]) -> list[str] | None:
    """Parse `SET [SESSION|LOCAL] search_path TO|= ...` or `SET SCHEMA ...`.
    Preserves exact case for double-quoted schema identifiers. Returns the new
    schema list, or None if not a search_path/schema SET."""
    i = 1
    if i < len(stmt) and _tok_upper(stmt[i]) in ("SESSION", "LOCAL"):
        i += 1
    if i >= len(stmt):
        return None
    u = _tok_upper(stmt[i])
    if u == "SCHEMA":
        i += 1
        if i < len(stmt):
            if stmt[i][0] == "string":
                return [stmt[i][1]]
            nm = _tok_name(stmt[i])
            if nm:
                return [nm]
        return None
    if u != "SEARCH_PATH":
        return None
    i += 1
    if i < len(stmt) and (_tok_upper(stmt[i]) == "TO" or stmt[i] == ("op", "=")):
        i += 1
    if i < len(stmt) and _tok_upper(stmt[i]) == "DEFAULT":
        return ["public"]
    # Stop before function-option keywords (`AS`, `BEGIN`, `LANGUAGE`, etc.) or `;`
    end = i
    while end < len(stmt):
        if stmt[end] == ("punct", ";") or _tok_upper(stmt[end]) in _SEARCH_PATH_STOP_WORDS:
            break
        end += 1
    schemas: list[str] = []
    for part in _split_top_level_commas(stmt[i:end]):
        if not part:
            continue
        if part[0][0] == "string":
            schemas.append(part[0][1])
        else:
            nm = _tok_name(part[0])
            if nm:
                schemas.append(nm)
    return schemas or ["public"]


def _extract_static_string_expr(expr_toks: list[tuple[str, str]]) -> str | None:
    """If `expr_toks` is a static SQL string literal (optionally wrapped in
    parentheses, `CAST(... AS text)`, or `::text`/`::varchar(N)` cast,
    honouring length truncation and failing closed on non-static length
    modifiers), return the string value; otherwise return None ([P0-1])."""
    return _unwrap_static_string_toks(expr_toks)


def _extract_execute_expr(
    stmt: list[tuple[str, str]], exec_idx: int
) -> list[tuple[str, str]]:
    """Return the token slice of the SQL expression following `EXECUTE` up to
    top-level `INTO`, `USING`, or end of statement."""
    out: list[tuple[str, str]] = []
    depth = 0
    for tok in stmt[exec_idx + 1:]:
        if tok == ("punct", "("):
            depth += 1
        elif tok == ("punct", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _tok_upper(tok) in ("INTO", "USING"):
            break
        out.append(tok)
    return out


_DDL_OBJECT_WORDS: frozenset[str] = frozenset({
    "OR", "TABLE", "VIEW", "MATERIALIZED", "FOREIGN", "TEMP", "TEMPORARY",
    "UNLOGGED", "GLOBAL", "LOCAL", "SCHEMA", "TYPE", "DOMAIN", "FUNCTION",
    "PROCEDURE", "ROUTINE", "PROCEDURAL", "AGGREGATE", "TRIGGER", "EVENT",
    "CONSTRAINT", "RULE", "POLICY", "OPERATOR", "CAST", "INDEX", "UNIQUE",
    "EXTENSION", "STATISTICS", "SEQUENCE", "ROLE", "USER", "DATABASE",
    "RECURSIVE", "DEFAULT", "SYSTEM", "LANGUAGE", "SERVER", "PUBLICATION",
    "SUBSCRIPTION", "CONVERSION", "COLLATION", "ACCESS", "TABLESPACE",
})


def _is_trigger_execute(stmt: list[tuple[str, str]], exec_idx: int) -> bool:
    """True ONLY when `stmt[exec_idx]` is the `EXECUTE FUNCTION|PROCEDURE`
    clause of a top-level `CREATE [OR REPLACE] [CONSTRAINT|EVENT] TRIGGER`
    statement — NEVER when `create` is a dotted attribute (`x.create`) or
    inside a PL/pgSQL routine body ([P0-1])."""
    n = len(stmt)
    if exec_idx + 1 >= n or _tok_upper(stmt[exec_idx + 1]) not in ("FUNCTION", "PROCEDURE"):
        return False
    pdepth = 0
    for k in range(exec_idx):
        if stmt[k] == ("punct", "("):
            pdepth += 1
            continue
        if stmt[k] == ("punct", ")"):
            pdepth = max(0, pdepth - 1)
            continue
        if pdepth != 0:
            continue
        if _tok_upper(stmt[k]) != "CREATE":
            continue
        if k > 0 and stmt[k - 1] == ("punct", "."):
            continue
        prev_u = _tok_upper(stmt[k - 1]) if k > 0 else None
        if prev_u not in (None, "BEGIN", "THEN", "ELSE", "LOOP", "EXCEPTION"):
            continue
        j = k + 1
        while j < exec_idx and _tok_upper(stmt[j]) in (_CREATE_MODIFIERS | {"CONSTRAINT", "EVENT"}):
            j += 1
        if j < exec_idx and _tok_upper(stmt[j]) == "TRIGGER":
            # Confirm real trigger syntax (`TRIGGER <name> BEFORE|AFTER|INSTEAD|ON`)
            # before `EXECUTE FUNCTION|PROCEDURE`.
            if j + 2 < exec_idx and stmt[j + 1][0] in ("ident", "qident") and _tok_upper(stmt[j + 2]) in (
                "BEFORE", "AFTER", "INSTEAD", "ON",
            ):
                return True
    return False


def _is_grant_revoke_execute(stmt: list[tuple[str, str]], exec_idx: int) -> bool:
    """True ONLY when `EXECUTE` is a privilege name inside a top-level
    `GRANT`/`REVOKE ... EXECUTE ON FUNCTION|PROCEDURE|ROUTINE|ALL ...`
    statement (immune to dotted-attribute spoofing like `x.grant`)."""
    n = len(stmt)
    next_u = _tok_upper(stmt[exec_idx + 1]) if exec_idx + 1 < n else None
    if next_u != "ON":
        return False
    after_on = _tok_upper(stmt[exec_idx + 2]) if exec_idx + 2 < n else None
    if after_on not in ("FUNCTION", "PROCEDURE", "ROUTINE", "ALL"):
        return False
    block_starts = (None, "BEGIN", "THEN", "ELSE", "LOOP", "EXCEPTION")
    pdepth = 0
    for k in range(exec_idx):
        if stmt[k] == ("punct", "("):
            pdepth += 1
            continue
        if stmt[k] == ("punct", ")"):
            pdepth = max(0, pdepth - 1)
            continue
        if pdepth != 0:
            continue
        if _tok_upper(stmt[k]) in ("GRANT", "REVOKE"):
            if k > 0 and stmt[k - 1] == ("punct", "."):
                continue
            prev_u = _tok_upper(stmt[k - 1]) if k > 0 else None
            if prev_u in block_starts or (k > 0 and stmt[k - 1] == ("op", ">>")):
                return True
    return False


def _unwrap_plpgsql_ddl(
    stmt: list[tuple[str, str]],
    *,
    source: str,
    snap: SchemaSnapshot,
    allow_dynamic_execute: bool = False,
) -> list[list[tuple[str, str]]]:
    """Unwrap PL/pgSQL block wrappers (`BEGIN`, `IF ... THEN`, `ELSE`, `LOOP`,
    `SET search_path`, and static `EXECUTE ('...')`) inside a `DO $$ ... $$`
    body so embedded DDL statements reach the normal SQL parser. Tracks
    parenthesis depth AND statement-start context so identifiers like `t(set)`
    or `DECLARE alter boolean := true` ([P1 L1-1]) never prematurely terminate
    scanning. Fails closed on any non-allowlisted dynamic `EXECUTE`."""
    if not stmt:
        return []
    u0 = _tok_upper(stmt[0])
    if u0 in ("CREATE", "ALTER", "DROP", "DO", "SET", "RESET", "PREPARE"):
        return [stmt]
    out: list[list[tuple[str, str]]] = []
    i = 0
    n = len(stmt)
    pdepth = 0
    block_starts = (None, "BEGIN", "THEN", "ELSE", "LOOP", "EXCEPTION")
    while i < n:
        t = stmt[i]
        if t == ("punct", "("):
            pdepth += 1
            i += 1
            continue
        if t == ("punct", ")"):
            pdepth = max(0, pdepth - 1)
            i += 1
            continue
        if pdepth != 0:
            i += 1
            continue
        ui = _tok_upper(t)
        prev_u = _tok_upper(stmt[i - 1]) if i > 0 else None
        after_dot = i > 0 and stmt[i - 1] == ("punct", ".")
        if ui in ("CREATE", "ALTER", "DROP"):
            if (
                not after_dot
                and prev_u in block_starts
                and i + 1 < n
                and _tok_upper(stmt[i + 1]) in _DDL_OBJECT_WORDS
            ):
                out.append(stmt[i:])
                return out
            i += 1
            continue
        if ui == "DO":
            if (
                not after_dot
                and prev_u in block_starts
                and i + 1 < n
                and (
                    stmt[i + 1][0] in ("dollar_str", "string")
                    or _tok_upper(stmt[i + 1]) == "LANGUAGE"
                )
            ):
                out.append(stmt[i:])
                return out
            i += 1
            continue
        if ui == "PREPARE":
            if not after_dot and prev_u in block_starts and i + 1 < n and stmt[i + 1][0] in ("ident", "qident"):
                out.append(stmt[i:])
                return out
            i += 1
            continue
        if ui in ("SET", "RESET"):
            next_u = _tok_upper(stmt[i + 1]) if i + 1 < n else None
            if not after_dot and prev_u in block_starts and next_u in (
                "SEARCH_PATH", "SESSION", "LOCAL", "SCHEMA", "ALL",
            ):
                out.append(stmt[i:])
                return out
            i += 1
            continue
        if ui == "EXECUTE":
            if _is_grant_revoke_execute(stmt, i) or _is_trigger_execute(stmt, i):
                i += 1
                continue
            exec_expr = _extract_execute_expr(stmt, i)
            static_sql = _extract_static_string_expr(exec_expr)
            if static_sql is not None:
                out.extend(_split_statements(tokenize_sql(static_sql)))
            elif exec_expr and not allow_dynamic_execute:
                snap.dynamic_execute_violations.append(
                    (source, _render_tokens(exec_expr))
                )
            return out
        i += 1
    return out


def _audit_function_body_dynamic_execute(
    body_toks: list[tuple[str, str]],
    *,
    base_source: str,
    fsc: str,
    fname: str,
    snap: SchemaSnapshot,
    allow_dynamic: bool | None = None,
    arg_sig: str = "",
    return_type: str = "",
    raw_body: str = "",
    static_exec_payloads: list[str] | None = None,
    routine_lang: str = "",
) -> bool:
    """Fail closed on any non-allowlisted `EXECUTE` (dynamic OR static literal,
    including `EXECUTE function` / `EXECUTE procedure` — [P0-1], [P0-3], [P0-4c]),
    embedded `DO` blocks inside shipped routines ([P0-4a/b]), table-creating
    `SELECT ... INTO` inside `LANGUAGE sql` routines ([P0-4c]), or embedded DDL
    inside a routine body across ALL schemas (including `intake_meta`). Returns
    True if a violation was recorded."""
    if allow_dynamic is None:
        pin_key = (base_source, fsc, fname, arg_sig, return_type.strip().lower())
        expected_hash = ALLOWED_DYNAMIC_EXECUTE_STATIC_PINS.get(pin_key)
        allow_dynamic = (
            expected_hash is not None
            and bool(raw_body)
            and canonical_body_sha256(raw_body) == expected_hash
        )
    if allow_dynamic:
        return False
    found_any = False
    is_sql_lang = routine_lang.strip().lower() == "sql"
    for stmt in _split_statements(body_toks):
        n = len(stmt)
        # [P0-4c]: Table-creating `SELECT ... INTO <table>` inside `LANGUAGE sql` routines
        if is_sql_lang and n >= 3 and _tok_upper(stmt[0]) in ("SELECT", "WITH", "BEGIN"):
            pd = 0
            for s_idx, s_tok in enumerate(stmt):
                if s_tok == ("punct", "("):
                    pd += 1
                elif s_tok == ("punct", ")"):
                    pd = max(0, pd - 1)
                elif pd == 0 and _tok_upper(s_tok) == "INTO":
                    prev_s = _tok_upper(stmt[s_idx - 1]) if s_idx > 0 else None
                    if prev_s not in ("INSERT", "MERGE"):
                        snap.dynamic_execute_violations.append(
                            (f"{base_source}:func {fsc}.{fname}", _render_tokens(stmt)[:120])
                        )
                        found_any = True
                        break
        for idx, tok in enumerate(stmt):
            u_tok = _tok_upper(tok)
            if (
                u_tok in ("CREATE", "ALTER", "DROP")
                and (idx == 0 or stmt[idx - 1] != ("punct", "."))
                and idx + 1 < n
                and _tok_upper(stmt[idx + 1]) in _DDL_OBJECT_WORDS
            ):
                snap.dynamic_execute_violations.append(
                    (f"{base_source}:func {fsc}.{fname}", _render_tokens(stmt[idx:])[:120])
                )
                found_any = True
                break
            if (
                u_tok == "PREPARE"
                and (idx == 0 or stmt[idx - 1] != ("punct", "."))
                and idx + 1 < n
                and stmt[idx + 1][0] in ("ident", "qident")
            ):
                snap.dynamic_execute_violations.append(
                    (f"{base_source}:func {fsc}.{fname}", _render_tokens(stmt[idx:])[:120])
                )
                found_any = True
                break
            if u_tok == "DO":
                # [P0-4a/b]: Reject ANY embedded `DO [LANGUAGE plpgsql] $in$ ... $in$`
                # inside a shipped routine (fail closed) AND unwrap its payload into
                # `static_exec_payloads` for relation/taint extraction defense-in-depth.
                k = idx + 1
                if k + 1 < n and _tok_upper(stmt[k]) == "LANGUAGE":
                    k += 2
                if k < n and stmt[k][0] in ("dollar_str", "string"):
                    snap.dynamic_execute_violations.append(
                        (f"{base_source}:func {fsc}.{fname}", _render_tokens(stmt[idx:])[:120])
                    )
                    found_any = True
                    nested_raw = stmt[k][1]
                    if static_exec_payloads is not None:
                        static_exec_payloads.append(nested_raw)
                    nested_toks = tokenize_sql(nested_raw)
                    snap.add_ddl_expr(
                        f"{base_source}:func-body {fsc}.{fname}::DO",
                        nested_raw,
                        fsc,
                        routine=(fsc, fname),
                    )
                    _audit_function_body_dynamic_execute(
                        nested_toks,
                        base_source=base_source,
                        fsc=fsc,
                        fname=fname,
                        snap=snap,
                        allow_dynamic=False,
                        static_exec_payloads=static_exec_payloads,
                    )
                continue
            if u_tok != "EXECUTE":
                continue
            if _is_grant_revoke_execute(stmt, idx):
                continue
            exec_expr = _extract_execute_expr(stmt, idx)
            if exec_expr:
                # Zero shipped routines outside pinned `spine.harden_graph_ri()`
                # use `EXECUTE`; reject ALL unallowlisted `EXECUTE` (static or
                # dynamic, including `SELECT ... INTO` table creation — [P0-3c]).
                snap.dynamic_execute_violations.append(
                    (f"{base_source}:func {fsc}.{fname}", _render_tokens(exec_expr)[:120])
                )
                found_any = True
                static_sql = _extract_static_string_expr(exec_expr)
                if static_sql is not None:
                    if static_exec_payloads is not None:
                        static_exec_payloads.append(static_sql)
                    snap.add_ddl_expr(
                        f"{base_source}:func-body {fsc}.{fname}::EXECUTE",
                        static_sql,
                        fsc,
                        routine=(fsc, fname),
                    )
                    static_toks = tokenize_sql(static_sql)
                    _audit_function_body_dynamic_execute(
                        static_toks,
                        base_source=base_source,
                        fsc=fsc,
                        fname=fname,
                        snap=snap,
                        allow_dynamic=False,
                        static_exec_payloads=static_exec_payloads,
                    )
    return found_any


_PG_TYPE_ALIASES: dict[str, str] = {
    "int": "integer",
    "int4": "integer",
    "int2": "smallint",
    "int8": "bigint",
    "float4": "real",
    "float8": "double precision",
    "bool": "boolean",
    "varchar": "character varying",
    "char": "character",
    "bpchar": "character",
    "decimal": "numeric",
    "varbit": "bit varying",
    "timestamptz": "timestamp with time zone",
    "timestamp without time zone": "timestamp",
    "timetz": "time with time zone",
    "time without time zone": "time",
}


def _canonical_arg_type(raw_type: str) -> str:
    sc, base = _parse_type_ref(raw_type)
    arr_count = raw_type.count("[]")
    arr = "[]" * arr_count
    base_low = base.lower()
    if sc and sc.lower() != "pg_catalog":
        return f"{_format_qual_type_ref(sc, base)}{arr}"
    return _PG_TYPE_ALIASES.get(base_low, base_low) + arr


def _parse_func_arg_signature(
    toks: list[tuple[str, str]], open_idx: int
) -> tuple[str, int]:
    """Parse a PostgreSQL function parameter list `(arg1 type1, ...)` starting
    at `open_idx` (`(`) into a canonical signature string for overload tracking."""
    if open_idx >= len(toks) or toks[open_idx] != ("punct", "("):
        return "", open_idx
    end_p = _skip_parens(toks, open_idx)
    inner = toks[open_idx + 1:end_p - 1]
    sig_parts: list[str] = []
    for part in _split_top_level_commas(inner):
        if not part:
            continue
        k = 0
        # Skip optional mode: IN, OUT, INOUT, VARIADIC
        mode = "IN"
        if _tok_upper(part[k]) in ("IN", "OUT", "INOUT", "VARIADIC"):
            mode = _tok_upper(part[k]) or "IN"
            k += 1
        if mode == "OUT":
            continue
        # Cut off at DEFAULT or `=`
        end_arg = len(part)
        for j in range(k, len(part)):
            if _tok_upper(part[j]) == "DEFAULT" or part[j] == ("op", "="):
                end_arg = j
                break
        rem = part[k:end_arg]
        if not rem:
            continue
        # If first token is parameter name followed by a type (not a multi-word SQL type)
        multi_starts = frozenset({
            "DOUBLE", "CHARACTER", "TIMESTAMP", "TIME", "BIT", "SETOF", "NATIONAL",
        })
        if (
            len(rem) >= 2
            and rem[0][0] in ("ident", "qident")
            and rem[1] != ("punct", ".")
            and rem[1] != ("punct", "[")
            and rem[1] != ("punct", "(")
            and _tok_upper(rem[0]) not in multi_starts
            and _tok_upper(rem[1]) != "ARRAY"
        ):
            rem = rem[1:]
        ctype, _ = _parse_col_type_and_rest(rem)
        sig_parts.append(_canonical_arg_type(ctype))
    return "(" + ",".join(sig_parts) + ")", end_p


def _extract_fk_refs(
    toks: list[tuple[str, str]],
    *,
    default_schema: str,
    implicit_col: str | None = None,
) -> list[tuple[str, str, str, tuple[str, ...]]]:
    """Extract `(conname, dst_sc, dst_tbl, src_cols)` for any `REFERENCES`
    clauses in a column or table constraint definition."""
    out: list[tuple[str, str, str, tuple[str, ...]]] = []
    n = len(toks)
    conname = ""
    src_cols: tuple[str, ...] = (implicit_col,) if implicit_col else ()
    for idx in range(n):
        u = _tok_upper(toks[idx])
        if u == "CONSTRAINT" and idx + 1 < n and _tok_name(toks[idx + 1]):
            conname = _tok_name(toks[idx + 1]) or ""
        elif (
            u == "FOREIGN"
            and idx + 2 < n
            and _tok_upper(toks[idx + 1]) == "KEY"
            and toks[idx + 2] == ("punct", "(")
        ):
            end_c = _skip_parens(toks, idx + 2)
            cols_found = tuple(
                _tok_name(p[0]) or ""
                for p in _split_top_level_commas(toks[idx + 3:end_c - 1])
                if p and _tok_name(p[0])
            )
            if cols_found:
                src_cols = cols_found
        elif u == "REFERENCES" and idx + 1 < n and toks[idx + 1][0] in ("ident", "qident"):
            dst_sc, dst_tbl, _ = _parse_qualified(toks, idx + 1, default_schema=default_schema)
            out.append((conname or f"<fk:{','.join(src_cols)}>", dst_sc, dst_tbl, src_cols))
    return out


def _split_schema_inline_elements(
    toks: list[tuple[str, str]],
) -> list[list[tuple[str, str]]]:
    """Split inline DDL elements inside `CREATE SCHEMA name CREATE TABLE ...
    CREATE VIEW ...` at top-level `CREATE` / `GRANT` boundaries."""
    parts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    depth = 0
    for tok in toks:
        if tok == ("punct", "("):
            depth += 1
            cur.append(tok)
        elif tok == ("punct", ")"):
            depth = max(0, depth - 1)
            cur.append(tok)
        elif depth == 0 and _tok_upper(tok) in ("CREATE", "GRANT"):
            if cur:
                parts.append(cur)
            cur = [tok]
        else:
            cur.append(tok)
    if cur:
        parts.append(cur)
    return parts


def _find_ctas_as_index(stmt: list[tuple[str, str]], start_idx: int) -> int | None:
    """For `CREATE TABLE <name> [(cols)] [USING method] [WITH (...)] [WITHOUT
    OIDS] [ON COMMIT ...] [TABLESPACE ts] AS <query>`, return the index of the
    top-level `AS` keyword if this is a CTAS statement, else None."""
    i = start_idx
    n = len(stmt)
    if i < n and stmt[i] == ("punct", "("):
        i = _skip_parens(stmt, i)
    while i < n:
        u = _tok_upper(stmt[i])
        if u == "AS":
            return i
        if u == "USING" and i + 1 < n:
            i += 2
            continue
        if u == "WITH" and i + 1 < n and stmt[i + 1] == ("punct", "("):
            i = _skip_parens(stmt, i + 1)
            continue
        if u == "WITHOUT" and i + 1 < n and _tok_upper(stmt[i + 1]) == "OIDS":
            i += 2
            continue
        if u == "ON" and i + 2 < n and _tok_upper(stmt[i + 1]) == "COMMIT":
            i += 3
            if i < n and _tok_upper(stmt[i]) == "ROWS":
                i += 1
            continue
        if u == "TABLESPACE" and i + 1 < n:
            i += 2
            continue
        break
    return None


def _strip_trailing_query_options(toks: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Strip trailing PostgreSQL view/matview/CTAS clauses (`WITH [NO] DATA`,
    `WITH [CASCADED|LOCAL] CHECK OPTION`) at paren depth 0 so unaliased
    expressions like `SELECT '(0,0)'::point WITH NO DATA` preserve their type."""
    if not toks:
        return toks
    # Find last top-level `WITH` that introduces `DATA` or `CHECK OPTION`
    depth = 0
    cut = len(toks)
    for idx, t in enumerate(toks):
        if t == ("punct", "("):
            depth += 1
        elif t == ("punct", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _tok_upper(t) == "WITH":
            tail = [_tok_upper(x) for x in toks[idx + 1:]]
            if tail in (
                ["DATA"],
                ["NO", "DATA"],
                ["CHECK", "OPTION"],
                ["LOCAL", "CHECK", "OPTION"],
                ["CASCADED", "CHECK", "OPTION"],
            ):
                cut = idx
                break
    return toks[:cut]


def _rename_table_in_snapshot(
    snap: SchemaSnapshot,
    old_key: tuple[str, str],
    new_key: tuple[str, str],
) -> None:
    """Update ALL table/relation registries and source/write/trigger/rule/policy
    references when a table is renamed (`ALTER TABLE ... RENAME TO` / `SET
    SCHEMA`) so OID-bound views, routines, rules, triggers, policies, and FKs
    track the renamed relation accurately ([L1-3a])."""
    old_sc, old_t = old_key
    new_sc, new_t = new_key
    if old_key == new_key:
        return
    if old_key in snap.tables:
        snap.tables[new_key] = snap.tables.pop(old_key)
    if old_key in snap.table_source_relations:
        snap.table_source_relations[new_key] = snap.table_source_relations.pop(old_key)
    if old_key in snap.table_called_routines:
        snap.table_called_routines[new_key] = snap.table_called_routines.pop(old_key)
    if old_key in snap.table_ddl_refs:
        snap.table_ddl_refs[new_key] = snap.table_ddl_refs.pop(old_key)
    if old_key in snap._table_of_type:
        snap._table_of_type[new_key] = snap._table_of_type.pop(old_key)
    if old_key in snap._table_parents:
        snap._table_parents[new_key] = snap._table_parents.pop(old_key)
    snap._table_parents = {
        k: {new_key if p == old_key else p for p in ps}
        for k, ps in snap._table_parents.items()
    }
    snap.foreign_keys = {
        (
            new_sc if (s_sc, s_t) == old_key else s_sc,
            new_t if (s_sc, s_t) == old_key else s_t,
            cn,
            new_sc if (d_sc, d_t) == old_key else d_sc,
            new_t if (d_sc, d_t) == old_key else d_t,
            fcols,
        )
        for (s_sc, s_t, cn, d_sc, d_t, fcols) in snap.foreign_keys
    }
    snap.triggers = {
        (new_sc if (s, t) == old_key else s, new_t if (s, t) == old_key else t, tg): {
            **v,
            "when_relations": {new_key if r == old_key else r for r in v.get("when_relations", set())},  # type: ignore[union-attr]
        }
        for (s, t, tg), v in snap.triggers.items()
    }
    snap.rules = {
        (new_sc if (s, t) == old_key else s, new_t if (s, t) == old_key else t, rn): {
            **v,
            "source_relations": {new_key if r == old_key else r for r in v.get("source_relations", set())},  # type: ignore[union-attr]
            "write_targets": {new_key if r == old_key else r for r in v.get("write_targets", set())},  # type: ignore[union-attr]
        }
        for (s, t, rn), v in snap.rules.items()
    }
    snap.policies = {
        (new_sc if (s, t) == old_key else s, new_t if (s, t) == old_key else t, pn): {
            **v,
            "source_relations": {new_key if r == old_key else r for r in v.get("source_relations", set())},  # type: ignore[union-attr]
        }
        for (s, t, pn), v in snap.policies.items()
    }
    snap.intake_meta_table_types = {
        (new_sc, new_t, d) if (s, t) == old_key else (s, t, d)
        for (s, t, d) in snap.intake_meta_table_types
    }
    for vsrcs in snap.view_source_relations.values():
        if old_key in vsrcs:
            vsrcs.discard(old_key)
            vsrcs.add(new_key)
    for tsrcs in snap.table_source_relations.values():
        if old_key in tsrcs:
            tsrcs.discard(old_key)
            tsrcs.add(new_key)
    for rinfo in snap.routines.values():
        rsrcs: set[tuple[str, str]] = rinfo.get("source_relations", set())  # type: ignore[assignment]
        if old_key in rsrcs:
            rsrcs.discard(old_key)
            rsrcs.add(new_key)
        rw: set[tuple[str, str]] = rinfo.get("write_targets", set())  # type: ignore[assignment]
        if old_key in rw:
            rw.discard(old_key)
            rw.add(new_key)
    for entries in snap.table_ddl_refs.values():
        for _lbl, _calls, drels in entries:
            if old_key in drels:
                drels.discard(old_key)
                drels.add(new_key)
    for _dcalls, drels in snap.domain_ddl_refs.values():
        if old_key in drels:
            drels.discard(old_key)
            drels.add(new_key)


def _rewrite_type_ref_str(
    raw_type: str,
    cur_sc: str,
    old_key: tuple[str, str],
    new_key: tuple[str, str],
) -> str:
    """Rewrite a single stored type string if it resolves to `old_key` ([P1-1])."""
    if not raw_type:
        return raw_type
    sc, name = _parse_type_ref(raw_type)
    if not name or sc == "pg_catalog":
        return raw_type
    is_arr = raw_type.rstrip().endswith("[]") or (name.startswith("_") and len(name) > 1)
    base_nm = name[1:] if name.startswith("_") and len(name) > 1 else name
    matched = (
        (sc is not None and (sc, base_nm) == old_key)
        or (sc is None and base_nm == old_key[1] and old_key[0] in (cur_sc, "public"))
    )
    if not matched:
        return raw_type
    rewritten = _format_qual_type_ref(new_key[0], new_key[1])
    return f"{rewritten}[]" if is_arr else rewritten


def _rename_view_in_snapshot(
    snap: SchemaSnapshot,
    old_key: tuple[str, str],
    new_key: tuple[str, str],
) -> None:
    """Update ALL view registries and downstream view/routine/rule/trigger/
    policy/DDL/row-type references on `ALTER VIEW ... RENAME TO / SET SCHEMA`
    ([P1-1])."""
    old_sc, old_v = old_key
    new_sc, new_v = new_key
    if old_key == new_key:
        return
    if old_key in snap.views:
        snap.views[new_key] = snap.views.pop(old_key)
    if old_key in snap.view_source_relations:
        snap.view_source_relations[new_key] = snap.view_source_relations.pop(old_key)
    if old_key in snap.view_called_routines:
        snap.view_called_routines[new_key] = snap.view_called_routines.pop(old_key)
    if old_key in snap._view_registry:
        snap._view_registry[new_key] = snap._view_registry.pop(old_key)
    if old_key in snap.view_intake_meta_refs:
        snap.view_intake_meta_refs.discard(old_key)
        snap.view_intake_meta_refs.add(new_key)
    if old_key in snap.table_ddl_refs:
        snap.table_ddl_refs[new_key] = snap.table_ddl_refs.pop(old_key)
    for vsrcs in snap.view_source_relations.values():
        if old_key in vsrcs:
            vsrcs.discard(old_key)
            vsrcs.add(new_key)
    for tsrcs in snap.table_source_relations.values():
        if old_key in tsrcs:
            tsrcs.discard(old_key)
            tsrcs.add(new_key)
    for rinfo in snap.routines.values():
        rsrcs: set[tuple[str, str]] = rinfo.get("source_relations", set())  # type: ignore[assignment]
        if old_key in rsrcs:
            rsrcs.discard(old_key)
            rsrcs.add(new_key)
        rw: set[tuple[str, str]] = rinfo.get("write_targets", set())  # type: ignore[assignment]
        if old_key in rw:
            rw.discard(old_key)
            rw.add(new_key)
    snap.rules = {
        (new_sc if (s, t) == old_key else s, new_v if (s, t) == old_key else t, rn): {
            **v,
            "source_relations": {new_key if r == old_key else r for r in v.get("source_relations", set())},  # type: ignore[union-attr]
            "write_targets": {new_key if r == old_key else r for r in v.get("write_targets", set())},  # type: ignore[union-attr]
        }
        for (s, t, rn), v in snap.rules.items()
    }
    snap.triggers = {
        (new_sc if (s, t) == old_key else s, new_v if (s, t) == old_key else t, tg): {
            **v,
            "when_relations": {new_key if r == old_key else r for r in v.get("when_relations", set())},  # type: ignore[union-attr]
        }
        for (s, t, tg), v in snap.triggers.items()
    }
    snap.policies = {
        (new_sc if (s, t) == old_key else s, new_v if (s, t) == old_key else t, pn): {
            **v,
            "source_relations": {new_key if r == old_key else r for r in v.get("source_relations", set())},  # type: ignore[union-attr]
        }
        for (s, t, pn), v in snap.policies.items()
    }
    for entries in snap.table_ddl_refs.values():
        for _lbl, _calls, drels in entries:
            if old_key in drels:
                drels.discard(old_key)
                drels.add(new_key)
    for _dcalls, drels in snap.domain_ddl_refs.values():
        if old_key in drels:
            drels.discard(old_key)
            drels.add(new_key)
    # Rewrite view row-type references in columns/types/routines
    for (tsc, _tn), cols in snap.tables.items():
        for c, ct in list(cols.items()):
            cols[c] = _rewrite_type_ref_str(ct, tsc, old_key, new_key)
    for (vsc, _vn), cols in snap.views.items():
        for c, ct in list(cols.items()):
            cols[c] = _rewrite_type_ref_str(ct, vsc, old_key, new_key)


def _rename_type_in_snapshot(
    snap: SchemaSnapshot,
    old_key: tuple[str, str],
    new_key: tuple[str, str],
) -> None:
    """Update ALL custom-type/domain registries and column/attribute/routine/
    table-OF/cast references on `ALTER TYPE/DOMAIN ... RENAME TO / SET SCHEMA`
    ([P1-1])."""
    old_sc, old_t = old_key
    new_sc, new_t = new_key
    if old_key == new_key:
        return
    if old_key in snap.custom_types:
        snap.custom_types[new_key] = snap.custom_types.pop(old_key)
    if old_key in snap.domain_ddl_refs:
        snap.domain_ddl_refs[new_key] = snap.domain_ddl_refs.pop(old_key)
    snap._table_of_type = {
        k: new_key if v == old_key else v
        for k, v in snap._table_of_type.items()
    }
    snap.intake_meta_range_funcs = {
        (new_sc, new_t, d) if (s, t) == old_key else (s, t, d)
        for (s, t, d) in snap.intake_meta_range_funcs
    }
    snap.cast_funcs = {
        (
            new_key if sk == old_key else sk,
            new_key if dk == old_key else dk,
            fk,
            imp,
        )
        for (sk, dk, fk, imp) in snap.cast_funcs
    }
    for (tsc, _tn), cols in snap.tables.items():
        for c, ct in list(cols.items()):
            cols[c] = _rewrite_type_ref_str(ct, tsc, old_key, new_key)
    for (vsc, _vn), cols in snap.views.items():
        for c, ct in list(cols.items()):
            cols[c] = _rewrite_type_ref_str(ct, vsc, old_key, new_key)
    for (ct_sc, ct_nm), (tkind, btype, attrs) in list(snap.custom_types.items()):
        nbtype = _rewrite_type_ref_str(btype, ct_sc, old_key, new_key) if btype else btype
        nattrs = {
            an: _rewrite_type_ref_str(at, ct_sc, old_key, new_key)
            for an, at in attrs.items()
        }
        snap.custom_types[(ct_sc, ct_nm)] = (tkind, nbtype, nattrs)
    for (fsc, _fn, _fsig), rinfo in snap.routines.items():
        rinfo["params"] = [
            (pn, _rewrite_type_ref_str(pt, fsc, old_key, new_key))
            for pn, pt in rinfo.get("params", [])  # type: ignore[misc]
        ]
        rinfo["out_cols"] = [
            (on, _rewrite_type_ref_str(ot, fsc, old_key, new_key))
            for on, ot in rinfo.get("out_cols", [])  # type: ignore[misc]
        ]
        if rinfo.get("return_type"):
            rinfo["return_type"] = _rewrite_type_ref_str(
                str(rinfo["return_type"]), fsc, old_key, new_key
            )
        if rinfo.get("state_types"):
            rinfo["state_types"] = [
                _rewrite_type_ref_str(st, fsc, old_key, new_key)
                for st in rinfo["state_types"]  # type: ignore[union-attr]
            ]
    for (fsc, fnm), ret_t in list(snap._func_return_types.items()):
        snap._func_return_types[(fsc, fnm)] = _rewrite_type_ref_str(ret_t, fsc, old_key, new_key)


def _rewrite_routine_calls_in_sql(
    expr_sql: str,
    old_sc: str,
    old_fn: str,
    new_sc: str,
    new_fn: str,
) -> str:
    """Token-level rewrite of calls to `old_sc.old_fn(...)` or unqualified
    `old_fn(...)` inside a stored DDL expression after `ALTER FUNCTION ...
    RENAME TO` / `SET SCHEMA` ([L1-3c])."""
    if old_fn.lower() not in expr_sql.lower():
        return expr_sql
    toks = tokenize_sql(expr_sql)
    n = len(toks)
    changed = False
    out: list[tuple[str, str]] = []
    i = 0
    while i < n:
        if (
            i + 3 < n
            and toks[i][0] in ("ident", "qident")
            and toks[i + 1] == ("punct", ".")
            and toks[i + 2][0] in ("ident", "qident")
            and toks[i + 3] == ("punct", "(")
            and (_tok_name(toks[i]) or "") == old_sc
            and (_tok_name(toks[i + 2]) or "") == old_fn
        ):
            out.append(("qident", new_sc))
            out.append(("punct", "."))
            out.append(("qident", new_fn))
            i += 3
            changed = True
            continue
        if (
            i + 1 < n
            and toks[i][0] in ("ident", "qident")
            and toks[i + 1] == ("punct", "(")
            and (i == 0 or toks[i - 1] != ("punct", "."))
            and (_tok_name(toks[i]) or "") == old_fn
        ):
            out.append(("qident", new_sc))
            out.append(("punct", "."))
            out.append(("qident", new_fn))
            i += 1
            changed = True
            continue
        out.append(toks[i])
        i += 1
    return _render_tokens(out) if changed else expr_sql


def _rename_routine_refs_in_snapshot(
    snap: SchemaSnapshot,
    old_sc: str,
    old_fn: str,
    new_sc: str,
    new_fn: str,
) -> None:
    """Update ALL cross-references (`view_called_routines`, `table_called_routines`,
    `routines`, `triggers`, `rules`, `policies`, `table_ddl_refs`,
    `operator_funcs`, `cast_funcs`, `ddl_expr_routines`, and `ddl_exprs`) when
    a routine is renamed or moved to another schema ([L1-3c])."""
    old_pair = (old_sc, old_fn)
    new_pair = (new_sc, new_fn)

    def _map_call_set(calls: set[tuple[str, str]]) -> set[tuple[str, str]]:
        return {
            new_pair if (c == old_pair or (c[0] == "" and c[1] == old_fn)) else c
            for c in calls
        }

    for k in list(snap.view_called_routines):
        snap.view_called_routines[k] = _map_call_set(snap.view_called_routines[k])
    for k in list(snap.table_called_routines):
        snap.table_called_routines[k] = _map_call_set(snap.table_called_routines[k])
    for rinfo in snap.routines.values():
        if "called_routines" in rinfo:
            rinfo["called_routines"] = _map_call_set(rinfo["called_routines"])  # type: ignore[arg-type]
    for tinfo in snap.triggers.values():
        fn_p = tinfo.get("func")
        if fn_p == old_pair or (isinstance(fn_p, tuple) and fn_p[0] == "" and fn_p[1] == old_fn):
            tinfo["func"] = new_pair
        if "when_routines" in tinfo:
            tinfo["when_routines"] = _map_call_set(tinfo["when_routines"])  # type: ignore[arg-type]
    for rinfo in snap.rules.values():
        if "called_routines" in rinfo:
            rinfo["called_routines"] = _map_call_set(rinfo["called_routines"])  # type: ignore[arg-type]
    for pinfo in snap.policies.values():
        if "called_routines" in pinfo:
            pinfo["called_routines"] = _map_call_set(pinfo["called_routines"])  # type: ignore[arg-type]
    for tkey, entries in snap.table_ddl_refs.items():
        snap.table_ddl_refs[tkey] = [
            (lbl, _map_call_set(calls), rels) for (lbl, calls, rels) in entries
        ]
    for ok in list(snap.operator_funcs):
        snap.operator_funcs[ok] = _map_call_set(snap.operator_funcs[ok])
    snap.cast_funcs = {
        (src_k, dst_k, new_pair if fn_k == old_pair else fn_k, is_imp)
        for (src_k, dst_k, fn_k, is_imp) in snap.cast_funcs
    }
    for idx_r, rt in list(snap.ddl_expr_routines.items()):
        if rt == old_pair:
            snap.ddl_expr_routines[idx_r] = new_pair
    for idx_e, (w_lbl, e_sql) in enumerate(snap.ddl_exprs):
        rewritten = _rewrite_routine_calls_in_sql(e_sql, old_sc, old_fn, new_sc, new_fn)
        if rewritten != e_sql:
            snap.ddl_exprs[idx_e] = (w_lbl, rewritten)


def _apply_statements(
    stmts: list[list[tuple[str, str]]],
    snap: SchemaSnapshot,
    *,
    source: str,
    base_source: str,
    active_sp: list[str],
) -> None:
    """Execute a list of parsed SQL DDL statements onto `snap`."""
    for stmt in stmts:
        if not stmt:
            continue
        u0 = _tok_upper(stmt[0])
        def_sc = _default_schema(active_sp)
        im_tables = {tn for (sc, tn) in snap.tables if sc == "intake_meta"} | {
            "report_meta", "content_keys"
        }

        if u0 == "SET":
            parsed_sp = _parse_set_search_path(stmt)
            if parsed_sp is not None:
                active_sp[:] = parsed_sp
            continue

        if u0 == "RESET" and len(stmt) >= 2 and _tok_upper(stmt[1]) in ("SEARCH_PATH", "ALL"):
            active_sp[:] = ["public"]
            continue

        # [P0-5a]: Fail closed on `PREPARE` statements (can hide CTAS `AS EXECUTE` / DDL)
        if u0 == "PREPARE":
            snap.dynamic_execute_violations.append(
                (f"{source}:prepare", _render_tokens(stmt)[:120])
            )
            continue

        # ALWAYS tokenize and inspect `DO $$ ... $$` bodies (no regex pre-filter)
        if u0 == "DO":
            for kind, val in stmt[1:]:
                if kind in ("dollar_str", "string"):
                    apply_sql_to_snapshot(
                        val,
                        snap,
                        source=f"{source}::DO",
                        base_source=base_source,
                        in_do_block=True,
                        search_path=list(active_sp),
                    )
            continue

        # Handle `SELECT ... [FROM ...] INTO [TEMP|UNLOGGED] [TABLE] <tbl> ...`
        if u0 in ("SELECT", "WITH"):
            depth = 0
            into_idx = None
            for idx, tok in enumerate(stmt):
                if tok == ("punct", "("):
                    depth += 1
                elif tok == ("punct", ")"):
                    depth = max(0, depth - 1)
                elif depth == 0:
                    tu = _tok_upper(tok)
                    if tu == "INTO":
                        into_idx = idx
                        break
                    if tu in ("UNION", "INTERSECT", "EXCEPT"):
                        break
            if into_idx is not None:
                k = into_idx + 1
                while k < len(stmt) and _tok_upper(stmt[k]) in ("TEMP", "TEMPORARY", "UNLOGGED", "TABLE"):
                    k += 1
                if k < len(stmt) and stmt[k][0] in ("ident", "qident"):
                    t_sc, t_name, after_tbl = _parse_qualified(
                        stmt, k, default_schema=def_sc
                    )
                    query_without_into = stmt[:into_idx] + stmt[after_tbl:]
                    cols = _extract_view_columns(
                        [], query_without_into, snap=snap, default_schema=def_sc
                    )
                    snap.tables.setdefault((t_sc, t_name), {}).update(cols)
                    snap.table_source_relations[(t_sc, t_name)] = _collect_query_source_relations(
                        query_without_into, snap=snap, search_path=list(active_sp)
                    )
                    snap.table_called_routines[(t_sc, t_name)] = (
                        _collect_called_routines(query_without_into)
                        | _collect_operator_and_cast_routines(query_without_into, snap, def_sc)
                    )
                    snap.add_ddl_expr(
                        f"{source}:ctas {t_sc}.{t_name}",
                        _render_tokens(query_without_into),
                        t_sc,
                    )
            continue

        if u0 == "CREATE":
            i = 1
            while i < len(stmt) and _tok_upper(stmt[i]) in _CREATE_MODIFIERS:
                i += 1
            if i >= len(stmt):
                continue
            kind = _tok_upper(stmt[i])
            if kind == "CONSTRAINT" and i + 1 < len(stmt) and _tok_upper(stmt[i + 1]) == "TRIGGER":
                i += 1
                kind = "TRIGGER"
            elif kind == "EVENT" and i + 1 < len(stmt) and _tok_upper(stmt[i + 1]) == "TRIGGER":
                i += 1
                kind = "EVENT_TRIGGER"

            if kind == "SCHEMA":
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
                sc_name = ""
                if _tok_upper(stmt[i]) == "AUTHORIZATION":
                    i += 1
                    if i < len(stmt):
                        sc_name = _tok_name(stmt[i]) or ""
                        i += 1
                else:
                    sc_name = _tok_name(stmt[i]) or ""
                    i += 1
                    if i < len(stmt) and _tok_upper(stmt[i]) == "AUTHORIZATION":
                        i += 2
                if sc_name:
                    snap.schemas.add(sc_name)
                # Handle inline `CREATE SCHEMA analytics CREATE TABLE ... CREATE VIEW ...`
                if i < len(stmt):
                    inline_stmts = _split_schema_inline_elements(stmt[i:])
                    inline_sp = [sc_name, *active_sp] if sc_name else list(active_sp)
                    _apply_statements(
                        inline_stmts,
                        snap,
                        source=source,
                        base_source=base_source,
                        active_sp=inline_sp,
                    )

            elif kind == "EXTENSION":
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
                schema, tname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                cols = snap.tables.setdefault((schema, tname), {})

                # Handle `CREATE TABLE t OF <composite_type>`
                if i < len(stmt) and _tok_upper(stmt[i]) == "OF":
                    i += 1
                    if i < len(stmt):
                        ty_sc, ty_name, i = _parse_qualified(
                            stmt, i, default_schema=def_sc
                        )
                        snap._table_of_type[(schema, tname)] = (ty_sc, ty_name)
                        if (ty_sc, ty_name) in snap.custom_types:
                            cols.update(snap.custom_types[(ty_sc, ty_name)][2])
                        if schema != "intake_meta" and (
                            ty_sc == "intake_meta"
                            or _resolve_type_traits(_format_qual_type_ref(ty_sc, ty_name), schema, snap)[4]
                        ):
                            snap.intake_meta_table_types.add(
                                (schema, tname, f"OF {ty_sc}.{ty_name}")
                            )

                # Handle `CREATE TABLE p PARTITION OF <parent> [(col WITH OPTIONS ...)] ...`
                if (
                    i + 1 < len(stmt)
                    and _tok_upper(stmt[i]) == "PARTITION"
                    and _tok_upper(stmt[i + 1]) == "OF"
                ):
                    i += 2
                    if i < len(stmt):
                        psc, pt, i = _parse_qualified(stmt, i, default_schema=def_sc)
                        cols.update(snap.tables.get((psc, pt), {}))
                        snap._table_parents.setdefault((schema, tname), set()).add((psc, pt))
                        if (schema == "intake_meta") != (psc == "intake_meta"):
                            snap.intake_meta_table_types.add(
                                (schema, tname, f"PARTITION OF {psc}.{pt}")
                            )

                # Check for CTAS: `CREATE TABLE t [(cols)] [USING ...] [WITH (...)] AS <query>`
                ctas_as_idx = _find_ctas_as_index(stmt, i)
                if ctas_as_idx is not None:
                    ctas_explicit: list[str] = []
                    if i < ctas_as_idx and stmt[i] == ("punct", "("):
                        j = _skip_parens(stmt, i)
                        for part in _split_top_level_commas(stmt[i + 1:j - 1]):
                            if part and _tok_name(part[0]):
                                ctas_explicit.append(_tok_name(part[0]) or "")
                    query_toks = _strip_trailing_query_options(stmt[ctas_as_idx + 1:])
                    if query_toks and _tok_upper(query_toks[0]) == "EXECUTE":
                        snap.dynamic_execute_violations.append(
                            (f"{source}:ctas {schema}.{tname}", _render_tokens(query_toks)[:120])
                        )
                    cols.update(
                        _extract_view_columns(
                            ctas_explicit, query_toks, snap=snap, default_schema=def_sc
                        )
                    )
                    snap.table_source_relations[(schema, tname)] = _collect_query_source_relations(
                        query_toks, snap=snap, search_path=list(active_sp)
                    )
                    snap.table_called_routines[(schema, tname)] = (
                        _collect_called_routines(query_toks)
                        | _collect_operator_and_cast_routines(query_toks, snap, def_sc)
                    )
                    rendered_q = _render_tokens(query_toks)
                    snap.add_ddl_expr(f"{source}:ctas {schema}.{tname}", rendered_q, schema)
                    if schema != "intake_meta" and _statement_references_intake_meta(
                        query_toks,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                        intake_meta_opclasses=snap.intake_meta_opclasses,
                        default_schema=def_sc,
                    ):
                        snap.intake_meta_exprs.append(
                            (f"{source}:ctas {schema}.{tname}", rendered_q)
                        )
                elif i < len(stmt) and stmt[i] == ("punct", "("):
                    j = _skip_parens(stmt, i)
                    inner = stmt[i + 1:j - 1]
                    for item in _split_top_level_commas(inner):
                        if not item:
                            continue
                        first_u = _tok_upper(item[0])
                        if first_u == "LIKE" and len(item) >= 2:
                            lsc, lt, _ = _parse_qualified(
                                item, 1, default_schema=def_sc
                            )
                            cols.update(snap.tables.get((lsc, lt), {}))
                            if schema != "intake_meta" and lsc == "intake_meta":
                                snap.intake_meta_table_types.add(
                                    (schema, tname, f"LIKE {lsc}.{lt}")
                                )
                            continue
                        if first_u in _TABLE_CONSTRAINT_STARTS:
                            rendered = _render_tokens(item)
                            snap.add_ddl_expr(f"{source}:{schema}.{tname}", rendered, schema)
                            snap.table_ddl_refs.setdefault((schema, tname), []).append((
                                f"{source}:constraint",
                                _collect_called_routines(item) | _collect_operator_and_cast_routines(item, snap, def_sc),
                                _collect_query_source_relations(item, snap=snap, search_path=list(active_sp)),
                            ))
                            for conname, dst_sc, dst_tbl, fk_cols in _extract_fk_refs(
                                item, default_schema=def_sc
                            ):
                                snap.foreign_keys.add(
                                    (schema, tname, conname, dst_sc, dst_tbl, fk_cols)
                                )
                            if schema != "intake_meta" and _statement_references_intake_meta(
                                item,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                                intake_meta_opclasses=snap.intake_meta_opclasses,
                                default_schema=def_sc,
                            ):
                                snap.intake_meta_exprs.append(
                                    (f"{source}:{schema}.{tname}", rendered)
                                )
                            continue
                        cname = _tok_name(item[0])
                        if cname:
                            # Handle `col WITH OPTIONS ...` in `OF <type>` / `PARTITION OF`
                            if (
                                len(item) >= 3
                                and _tok_upper(item[1]) == "WITH"
                                and _tok_upper(item[2]) == "OPTIONS"
                            ):
                                ctype = ""
                                rest = item[3:]
                            else:
                                ctype, rest = _parse_col_type_and_rest(item[1:])
                            if ctype or cname not in cols:
                                cols[cname] = ctype
                            if rest:
                                rendered = _render_tokens(rest)
                                snap.add_ddl_expr(
                                    f"{source}:{schema}.{tname}.{cname}", rendered, schema
                                )
                                snap.table_ddl_refs.setdefault((schema, tname), []).append((
                                    f"{source}:column {cname}",
                                    _collect_called_routines(rest) | _collect_operator_and_cast_routines(rest, snap, def_sc),
                                    _collect_query_source_relations(rest, snap=snap, search_path=list(active_sp)),
                                ))
                                for conname, dst_sc, dst_tbl, fk_cols in _extract_fk_refs(
                                    rest, default_schema=def_sc, implicit_col=cname
                                ):
                                    snap.foreign_keys.add(
                                        (schema, tname, conname, dst_sc, dst_tbl, fk_cols)
                                    )
                                if schema != "intake_meta" and _statement_references_intake_meta(
                                    rest,
                                    intake_meta_tables=im_tables,
                                    intake_meta_in_search_path=("intake_meta" in active_sp),
                                    intake_meta_functions=snap.intake_meta_functions,
                                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                                    intake_meta_opclasses=snap.intake_meta_opclasses,
                                    default_schema=def_sc,
                                ):
                                    snap.intake_meta_exprs.append(
                                        (f"{source}:{schema}.{tname}.{cname}", rendered)
                                    )
                    i = j
                    # Handle trailing `INHERITS (...)`
                    k = i
                    while k < len(stmt):
                        uk = _tok_upper(stmt[k])
                        if (
                            uk == "INHERITS"
                            and k + 1 < len(stmt)
                            and stmt[k + 1] == ("punct", "(")
                        ):
                            end_inh = _skip_parens(stmt, k + 1)
                            for part in _split_top_level_commas(stmt[k + 2:end_inh - 1]):
                                if part:
                                    psc, pt, _ = _parse_qualified(
                                        part, 0, default_schema=def_sc
                                    )
                                    cols.update(snap.tables.get((psc, pt), {}))
                                    snap._table_parents.setdefault(
                                        (schema, tname), set()
                                    ).add((psc, pt))
                                    if (schema == "intake_meta") != (psc == "intake_meta"):
                                        snap.intake_meta_table_types.add(
                                            (schema, tname, f"INHERITS {psc}.{pt}")
                                        )
                            k = end_inh
                            continue
                        k += 1

                # Handle `PARTITION BY <strategy> (...)` on ANY `CREATE TABLE`
                # (including subpartitioned `PARTITION OF ... PARTITION BY ...`)
                pk = i
                while pk < len(stmt):
                    if (
                        _tok_upper(stmt[pk]) == "PARTITION"
                        and pk + 3 < len(stmt)
                        and _tok_upper(stmt[pk + 1]) == "BY"
                        and stmt[pk + 3] == ("punct", "(")
                    ):
                        end_part = _skip_parens(stmt, pk + 3)
                        part_toks = stmt[pk + 4:end_part - 1]
                        if part_toks:
                            rendered_p = _render_tokens(part_toks)
                            snap.add_ddl_expr(
                                f"{source}:partition {schema}.{tname}", rendered_p, schema
                            )
                            snap.table_ddl_refs.setdefault((schema, tname), []).append((
                                f"{source}:partition",
                                _collect_called_routines(part_toks) | _collect_operator_and_cast_routines(part_toks, snap, def_sc),
                                _collect_query_source_relations(part_toks, snap=snap, search_path=list(active_sp)),
                            ))
                            if schema != "intake_meta" and _statement_references_intake_meta(
                                part_toks,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                                intake_meta_opclasses=snap.intake_meta_opclasses,
                                default_schema=def_sc,
                            ):
                                snap.intake_meta_exprs.append(
                                    (f"{source}:partition {schema}.{tname}", rendered_p)
                                )
                        pk = end_part
                        continue
                    pk += 1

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
                schema, vname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                explicit_cols: list[str] = []
                if i < len(stmt) and stmt[i] == ("punct", "("):
                    j = _skip_parens(stmt, i)
                    for part in _split_top_level_commas(stmt[i + 1:j - 1]):
                        if part:
                            cn = _tok_name(part[0])
                            if cn:
                                explicit_cols.append(cn)
                    i = j
                while i < len(stmt) and _tok_upper(stmt[i]) != "AS":
                    i += 1
                query_toks = _strip_trailing_query_options(stmt[i + 1:] if i < len(stmt) else [])
                snap.views[(schema, vname)] = _extract_view_columns(
                    explicit_cols, query_toks, snap=snap, default_schema=def_sc
                )
                snap.view_source_relations[(schema, vname)] = _collect_query_source_relations(
                    query_toks, snap=snap, search_path=list(active_sp)
                )
                snap.view_called_routines[(schema, vname)] = (
                    _collect_called_routines(query_toks)
                    | _collect_operator_and_cast_routines(query_toks, snap, def_sc)
                )
                snap._view_registry[(schema, vname)] = (query_toks, list(active_sp))
                if query_toks:
                    snap.add_ddl_expr(
                        f"{source}:view {schema}.{vname}", _render_tokens(query_toks), schema
                    )
                if _statement_references_intake_meta(
                    query_toks,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in active_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=def_sc,
                ):
                    snap.view_intake_meta_refs.add((schema, vname))
                else:
                    snap.view_intake_meta_refs.discard((schema, vname))

            elif kind in ("FUNCTION", "PROCEDURE"):
                i += 1
                if i >= len(stmt):
                    continue
                fsc, fname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                arg_toks: list[tuple[str, str]] = []
                if i < len(stmt) and stmt[i] == ("punct", "("):
                    end_args_p = _skip_parens(stmt, i)
                    arg_toks = stmt[i + 1:end_args_p - 1]
                arg_sig, after_args = _parse_func_arg_signature(stmt, i)
                rest = stmt[i:]

                # Extract RETURNS clause tokens (if present) for header audit & UDF return-type registry
                ret_toks: list[tuple[str, str]] = []
                after_toks = stmt[after_args:]
                if after_toks and _tok_upper(after_toks[0]) == "RETURNS":
                    ret_stop = frozenset({
                        "LANGUAGE", "AS", "IMMUTABLE", "STABLE", "VOLATILE",
                        "STRICT", "CALLED", "SECURITY", "SET", "BEGIN", "RETURN",
                        "COST", "ROWS", "PARALLEL", "LEAKPROOF", "WINDOW",
                        "EXTERNAL", "TRANSFORM", "NOT", "SUPPORT",
                    })
                    r_end = 1
                    rd = 0
                    while r_end < len(after_toks):
                        if after_toks[r_end] == ("punct", "("):
                            rd += 1
                        elif after_toks[r_end] == ("punct", ")"):
                            rd = max(0, rd - 1)
                        elif rd == 0 and _tok_upper(after_toks[r_end]) in ret_stop:
                            break
                        r_end += 1
                    ret_toks = after_toks[1:r_end]

                r_params, r_out_cols, r_ret_type, r_defaults = _parse_routine_args_and_return(
                    arg_toks, ret_toks
                )
                for pdef in r_defaults:
                    snap.add_ddl_expr(
                        f"{source}:func-default {fsc}.{fname}",
                        pdef,
                        fsc,
                        routine=(fsc, fname),
                    )
                if r_ret_type:
                    snap._func_return_types[(fsc, fname)] = r_ret_type

                # Inspect header/signature, `LANGUAGE`, `BEGIN ATOMIC ... END` / `RETURN ...`, and `SET search_path`
                fn_sp = list(active_sp)
                has_header_sp = False
                routine_lang = ""
                for idx in range(len(rest)):
                    u_r = _tok_upper(rest[idx])
                    if u_r == "SET" and idx + 2 < len(rest):
                        parsed = _parse_set_search_path(rest[idx:])
                        if parsed is not None:
                            fn_sp = parsed
                            has_header_sp = True
                    elif u_r == "LANGUAGE" and idx + 1 < len(rest):
                        routine_lang = (_tok_name(rest[idx + 1]) or "").lower()
                sp_pinned = has_header_sp and ("intake_meta" not in fn_sp)

                body_toks_list: list[list[tuple[str, str]]] = []
                raw_bodies: list[str] = []
                static_exec_payloads: list[str] = []
                for idx, tok in enumerate(rest):
                    if tok[0] in ("dollar_str", "string") and (
                        idx > 0 and _tok_upper(rest[idx - 1]) == "AS"
                    ):
                        raw_bodies.append(tok[1])
                        body_toks = tokenize_sql(tok[1])
                        body_toks_list.append(body_toks)
                        snap.add_ddl_expr(
                            f"{source}:func-body {fsc}.{fname}",
                            tok[1],
                            fsc,
                            routine=(fsc, fname),
                        )
                        # Audit ALL schemas INCLUDING `intake_meta` for EXECUTE / DO / SQL SELECT INTO / DDL ([P0-4])
                        _audit_function_body_dynamic_execute(
                            body_toks,
                            base_source=base_source,
                            fsc=fsc,
                            fname=fname,
                            snap=snap,
                            arg_sig=arg_sig,
                            return_type=r_ret_type,
                            raw_body=tok[1],
                            static_exec_payloads=static_exec_payloads,
                            routine_lang=routine_lang,
                        )

                # Also audit SQL-standard `BEGIN ATOMIC ... END` / `RETURN <expr>` body
                atomic_toks: list[tuple[str, str]] = []
                if not body_toks_list:
                    for idx in range(len(after_toks)):
                        u_a = _tok_upper(after_toks[idx])
                        if u_a == "BEGIN" and idx + 1 < len(after_toks) and _tok_upper(after_toks[idx + 1]) == "ATOMIC":
                            atomic_toks = after_toks[idx + 2:]
                            break
                        if u_a == "RETURN":
                            atomic_toks = after_toks[idx + 1:]
                            break
                    if atomic_toks:
                        rendered_atomic = _render_tokens(atomic_toks)
                        snap.add_ddl_expr(
                            f"{source}:func-body {fsc}.{fname}",
                            rendered_atomic,
                            fsc,
                            routine=(fsc, fname),
                        )
                        _audit_function_body_dynamic_execute(
                            atomic_toks,
                            base_source=base_source,
                            fsc=fsc,
                            fname=fname,
                            snap=snap,
                            arg_sig=arg_sig,
                            return_type=r_ret_type,
                            raw_body=rendered_atomic,
                            static_exec_payloads=static_exec_payloads,
                            routine_lang=routine_lang or "sql",
                        )

                # Collect source relations, DML write-targets & called routines across all bodies AND static EXECUTE/DO payloads
                r_sources: set[tuple[str, str]] = set()
                r_writes: set[tuple[str, str]] = set()
                r_calls: set[tuple[str, str]] = set()
                all_body_toks = (
                    body_toks_list
                    + ([atomic_toks] if atomic_toks else [])
                    + [tokenize_sql(p) for p in static_exec_payloads]
                )
                has_json_param = any(
                    _type_contains_json_or_hstore(pt, fsc, snap)
                    for _, pt in r_params
                )
                is_trigger_fn = r_ret_type.strip().lower() == "trigger"
                is_jsonb_accessor = False
                mutates_new = False
                for btoks in all_body_toks:
                    r_sources.update(
                        _collect_query_source_relations(
                            btoks,
                            snap=snap,
                            search_path=fn_sp,
                            unpinned_search_path=(not sp_pinned),
                        )
                    )
                    r_writes.update(
                        _collect_query_write_targets(
                            btoks,
                            snap=snap,
                            search_path=fn_sp,
                            unpinned_search_path=(not sp_pinned),
                        )
                    )
                    if not mutates_new and _body_mutates_new_row(btoks, is_trigger=is_trigger_fn):
                        mutates_new = True
                    r_calls.update(_collect_called_routines(btoks))
                    r_calls.update(
                        _collect_operator_and_cast_routines(
                            btoks,
                            snap,
                            _default_schema(fn_sp),
                            extra_type_names=_routine_signature_type_names(r_params, r_out_cols, r_ret_type),
                        )
                    )
                    if not is_jsonb_accessor and _body_is_dynamic_jsonb_key_accessor(
                        btoks, has_json_param=has_json_param
                    ):
                        is_jsonb_accessor = True

                snap.routines[(fsc, fname, arg_sig)] = {
                    "kind": kind.lower(),
                    "params": r_params,
                    "out_cols": r_out_cols,
                    "return_type": r_ret_type,
                    "source_relations": r_sources,
                    "write_targets": r_writes,
                    "mutates_new": mutates_new,
                    "called_routines": r_calls,
                    "initconds": [],
                    "is_jsonb_accessor": is_jsonb_accessor,
                }

                if fsc == "intake_meta":
                    snap.intake_meta_owned_functions.add(fname)
                    snap._func_registry[(fsc, fname, arg_sig)] = {
                        "refs_im": False,
                        "fn_sp": fn_sp,
                        "search_path_pinned": sp_pinned,
                        "rest_toks": rest,
                        "body_toks": body_toks_list,
                    }
                    continue

                refs_im = _statement_references_intake_meta(
                    rest,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in fn_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=_default_schema(fn_sp),
                    scan_string_literals=True,
                    search_path_pinned=sp_pinned,
                )
                if not refs_im:
                    for body_toks in all_body_toks:
                        if _statement_references_intake_meta(
                            body_toks,
                            intake_meta_tables=im_tables,
                            intake_meta_in_search_path=("intake_meta" in fn_sp),
                            intake_meta_functions=snap.intake_meta_functions,
                            intake_meta_owned_functions=snap.intake_meta_owned_functions,
                            intake_meta_owned_operators=snap.intake_meta_owned_operators,
                            intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                            intake_meta_opclasses=snap.intake_meta_opclasses,
                            default_schema=_default_schema(fn_sp),
                            scan_string_literals=True,
                            search_path_pinned=sp_pinned,
                        ):
                            refs_im = True
                            break
                snap._func_registry[(fsc, fname, arg_sig)] = {
                    "refs_im": refs_im,
                    "fn_sp": fn_sp,
                    "search_path_pinned": sp_pinned,
                    "rest_toks": rest,
                    "body_toks": all_body_toks,
                }
                if any(
                    bool(info.get("refs_im"))
                    for (s, f, _sg), info in snap._func_registry.items()
                    if s == fsc and f == fname
                ):
                    snap.intake_meta_functions.add((fsc, fname))
                else:
                    snap.intake_meta_functions.discard((fsc, fname))

            elif kind == "AGGREGATE":
                i += 1
                if i >= len(stmt):
                    continue
                asc, aname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                agg_arg_toks: list[tuple[str, str]] = []
                if i < len(stmt) and stmt[i] == ("punct", "("):
                    end_aa = _skip_parens(stmt, i)
                    agg_arg_toks = stmt[i + 1:end_aa - 1]
                arg_sig, _ = _parse_func_arg_signature(stmt, i)
                rest = stmt[i:]
                agg_params, agg_out, _, agg_defaults = _parse_routine_args_and_return(agg_arg_toks, [])
                for pdef in agg_defaults:
                    snap.add_ddl_expr(f"{source}:func-default {asc}.{aname}", pdef, asc)
                agg_initconds: list[str] = []
                agg_stype = ""
                agg_state_types: list[str] = []
                agg_calls: set[tuple[str, str]] = set()
                fn_opts = frozenset({
                    "SFUNC", "FINALFUNC", "COMBINEFUNC", "SERIALFUNC",
                    "DESERIALFUNC", "MSFUNC", "MINVFUNC", "MFINALFUNC",
                })
                refs_im = False
                for idx, tok in enumerate(rest):
                    if tok == ("punct", "("):
                        end_p = _skip_parens(rest, idx)
                        for part in _split_top_level_commas(rest[idx + 1:end_p - 1]):
                            if len(part) >= 3 and part[1] == ("op", "="):
                                opt_u = _tok_upper(part[0])
                                if opt_u in ("INITCOND", "MINITCOND"):
                                    sval = _eval_static_string_expr(part[2:])
                                    if sval is not None:
                                        agg_initconds.append(sval)
                                elif opt_u in ("STYPE", "MSTYPE"):
                                    st_t, _ = _parse_col_type_and_rest(part[2:])
                                    if st_t:
                                        agg_state_types.append(st_t)
                                        if not agg_stype:
                                            agg_stype = st_t
                                elif opt_u in fn_opts and part[2][0] in ("ident", "qident"):
                                    fn_sc, fn_nm, _ = _parse_qualified(
                                        part, 2, default_schema=def_sc
                                    )
                                    agg_calls.add((fn_sc, fn_nm))
                                    if (
                                        fn_sc == "intake_meta"
                                        or (fn_sc, fn_nm) in snap.intake_meta_functions
                                        or (
                                            "intake_meta" in active_sp
                                            and fn_nm in snap.intake_meta_owned_functions
                                        )
                                    ):
                                        refs_im = True
                snap.routines[(asc, aname, f"agg{arg_sig}")] = {
                    "kind": "aggregate",
                    "params": agg_params,
                    "out_cols": agg_out,
                    "return_type": agg_stype,
                    "state_types": agg_state_types,
                    "source_relations": set(),
                    "called_routines": agg_calls,
                    "initconds": agg_initconds,
                    "is_jsonb_accessor": False,
                }
                if asc == "intake_meta":
                    snap.intake_meta_owned_functions.add(aname)
                    snap._func_registry[(asc, aname, f"agg{arg_sig}")] = {
                        "refs_im": False,
                        "fn_sp": list(active_sp) + (["intake_meta"] if "intake_meta" not in active_sp else []),
                        "search_path_pinned": False,
                        "rest_toks": rest,
                        "body_toks": [],
                    }
                    continue
                if not refs_im:
                    refs_im = _statement_references_intake_meta(
                        rest,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                        intake_meta_opclasses=snap.intake_meta_opclasses,
                        default_schema=def_sc,
                    )
                snap._func_registry[(asc, aname, f"agg{arg_sig}")] = {
                    "refs_im": refs_im,
                    "fn_sp": list(active_sp),
                    "search_path_pinned": True,
                    "rest_toks": rest,
                    "body_toks": [],
                }
                if any(
                    bool(info.get("refs_im"))
                    for (s, f, _sg), info in snap._func_registry.items()
                    if s == asc and f == aname
                ):
                    snap.intake_meta_functions.add((asc, aname))
                else:
                    snap.intake_meta_functions.discard((asc, aname))

            elif kind == "EVENT_TRIGGER":
                i += 1
                if i >= len(stmt):
                    continue
                evt_name = _tok_name(stmt[i]) or ""
                fn_sc = def_sc
                fn_name = ""
                for idx in range(i + 1, len(stmt) - 2):
                    if (
                        _tok_upper(stmt[idx]) == "EXECUTE"
                        and _tok_upper(stmt[idx + 1]) in ("FUNCTION", "PROCEDURE")
                        and stmt[idx + 2][0] in ("ident", "qident")
                    ):
                        fn_sc, fn_name, _ = _parse_qualified(
                            stmt, idx + 2, default_schema=def_sc
                        )
                        break
                if evt_name and (
                    fn_sc == "intake_meta"
                    or (fn_sc, fn_name) in snap.intake_meta_functions
                    or (
                        "intake_meta" in active_sp
                        and fn_name in snap.intake_meta_owned_functions
                    )
                ):
                    snap.intake_meta_event_triggers.add(evt_name)

            elif kind == "OPERATOR":
                i += 1
                if i >= len(stmt):
                    continue
                # Handle `CREATE OPERATOR CLASS` / `CREATE OPERATOR FAMILY` ([P0-4d/e])
                if _tok_upper(stmt[i]) in ("CLASS", "FAMILY"):
                    subkind = _tok_upper(stmt[i]) or "CLASS"
                    i += 1
                    if i >= len(stmt):
                        continue
                    op_sc, op_name, i = _parse_qualified(stmt, i, default_schema=def_sc)
                    rest = stmt[i:]
                    if op_sc == "intake_meta":
                        if op_name:
                            snap.intake_meta_owned_opclasses.add(op_name)
                    elif rest and _statement_references_intake_meta(
                        rest,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                        intake_meta_opclasses=snap.intake_meta_opclasses,
                        default_schema=def_sc,
                    ):
                        snap.intake_meta_operators.add((op_sc, f"{subkind.lower()}:{op_name}"))
                        if op_name:
                            snap.intake_meta_opclasses.add((op_sc, op_name))
                    continue
                op_sc = def_sc
                if (
                    i + 2 < len(stmt)
                    and stmt[i][0] in ("ident", "qident")
                    and stmt[i + 1] == ("punct", ".")
                ):
                    op_sc = _tok_name(stmt[i]) or def_sc
                    i += 2
                op_parts: list[str] = []
                while i < len(stmt) and stmt[i] != ("punct", "("):
                    op_parts.append(stmt[i][1])
                    i += 1
                op_name = "".join(op_parts)
                rest = stmt[i:]
                op_fn_refs: list[tuple[str, str]] = []
                if rest and rest[0] == ("punct", "("):
                    end_p = _skip_parens(rest, 0)
                    fn_opts = frozenset({
                        "FUNCTION", "PROCEDURE", "RESTRICT", "JOIN",
                    })
                    for part in _split_top_level_commas(rest[1:end_p - 1]):
                        if (
                            len(part) >= 3
                            and _tok_upper(part[0]) in fn_opts
                            and part[1] == ("op", "=")
                            and part[2][0] in ("ident", "qident")
                        ):
                            fn_sc, fn_nm, _ = _parse_qualified(
                                part, 2, default_schema=def_sc
                            )
                            if fn_nm:
                                op_fn_refs.append((fn_sc, fn_nm))
                if op_name and op_fn_refs:
                    snap.operator_funcs.setdefault((op_sc, op_name), set()).update(op_fn_refs)
                if op_sc == "intake_meta":
                    if op_name:
                        snap.intake_meta_owned_operators.add(op_name)
                elif rest:
                    crosses = _statement_references_intake_meta(
                        rest,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        default_schema=def_sc,
                    )
                    if not crosses:
                        for fn_sc, fn_nm in op_fn_refs:
                            if (
                                fn_sc == "intake_meta"
                                or (fn_sc, fn_nm) in snap.intake_meta_functions
                                or (
                                    "intake_meta" in active_sp
                                    and fn_nm in snap.intake_meta_owned_functions
                                )
                            ):
                                crosses = True
                                break
                    if crosses and op_name:
                        snap.intake_meta_operators.add((op_sc, op_name))

            elif kind == "CAST":
                i += 1
                if i < len(stmt) and stmt[i] == ("punct", "("):
                    end_p = _skip_parens(stmt, i)
                    cast_pair = stmt[i + 1:end_p - 1]
                    src_t = dst_t = ""
                    for idx, t in enumerate(cast_pair):
                        if _tok_upper(t) == "AS":
                            src_t, _ = _parse_col_type_and_rest(cast_pair[:idx])
                            dst_t, _ = _parse_col_type_and_rest(cast_pair[idx + 1:])
                            break
                    rest = stmt[end_p:]
                    # [P1 L1-3]: Record user `CREATE CAST (... WITH FUNCTION fn(...))`
                    if src_t and dst_t:
                        is_implicit = any(
                            _tok_upper(rt) in ("IMPLICIT", "ASSIGNMENT") for rt in rest
                        )
                        for r_idx in range(len(rest) - 2):
                            if (
                                _tok_upper(rest[r_idx]) == "WITH"
                                and _tok_upper(rest[r_idx + 1]) == "FUNCTION"
                                and rest[r_idx + 2][0] in ("ident", "qident")
                            ):
                                cfn_sc, cfn_nm, _ = _parse_qualified(
                                    rest, r_idx + 2, default_schema=def_sc
                                )
                                src_sc, src_nm = _parse_type_ref(src_t)
                                dst_sc, dst_nm = _parse_type_ref(dst_t)
                                if cfn_nm and src_nm and dst_nm:
                                    snap.cast_funcs.add((
                                        (src_sc or "", src_nm),
                                        (dst_sc or "", dst_nm),
                                        (cfn_sc, cfn_nm),
                                        is_implicit,
                                    ))
                                break
                    crosses = (
                        _parse_type_ref(src_t)[0] == "intake_meta"
                        or _parse_type_ref(dst_t)[0] == "intake_meta"
                        or _statement_references_intake_meta(
                            rest,
                            intake_meta_tables=im_tables,
                            intake_meta_in_search_path=("intake_meta" in active_sp),
                            intake_meta_functions=snap.intake_meta_functions,
                            intake_meta_owned_functions=snap.intake_meta_owned_functions,
                            intake_meta_owned_operators=snap.intake_meta_owned_operators,
                            default_schema=def_sc,
                        )
                    )
                    if crosses:
                        snap.intake_meta_casts.add((src_t or "?", dst_t or "?"))

            elif kind == "POLICY":
                i += 1
                if i >= len(stmt):
                    continue
                pol_name = _tok_name(stmt[i]) or ""
                i += 1
                tbl_sc = def_sc
                tbl_name = ""
                after_tbl = len(stmt)
                for idx in range(i, len(stmt) - 1):
                    if _tok_upper(stmt[idx]) == "ON" and stmt[idx + 1][0] in ("ident", "qident"):
                        tbl_sc, tbl_name, after_tbl = _parse_qualified(
                            stmt, idx + 1, default_schema=def_sc
                        )
                        break
                pol_rest = stmt[after_tbl:]
                if pol_rest and tbl_name:
                    snap.add_ddl_expr(
                        f"{source}:policy {tbl_sc}.{tbl_name}.{pol_name}",
                        _render_tokens(pol_rest),
                        tbl_sc,
                    )
                    if pol_name:
                        snap.policies[(tbl_sc, tbl_name, pol_name)] = {
                            "source_relations": _collect_query_source_relations(
                                pol_rest, snap=snap, search_path=list(active_sp)
                            ),
                            "called_routines": (
                                _collect_called_routines(pol_rest)
                                | _collect_operator_and_cast_routines(pol_rest, snap, def_sc)
                            ),
                        }
                if tbl_sc != "intake_meta" and pol_name and tbl_name and _statement_references_intake_meta(
                    pol_rest,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in active_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=def_sc,
                ):
                    snap.intake_meta_policies.add((tbl_sc, tbl_name, pol_name))

            elif kind == "STATISTICS":
                i += 1
                if (
                    i + 2 < len(stmt)
                    and _tok_upper(stmt[i]) == "IF"
                    and _tok_upper(stmt[i + 1]) == "NOT"
                    and _tok_upper(stmt[i + 2]) == "EXISTS"
                ):
                    i += 3
                stat_sc = def_sc
                stat_name = "<anon>"
                if i < len(stmt) and stmt[i][0] in ("ident", "qident") and _tok_upper(stmt[i]) != "ON":
                    stat_sc, stat_name, i = _parse_qualified(stmt, i, default_schema=def_sc)
                stat_rest = stmt[i:]
                if stat_rest:
                    rendered = _render_tokens(stat_rest)
                    snap.add_ddl_expr(
                        f"{source}:statistics {stat_sc}.{stat_name}", rendered, stat_sc
                    )
                    if stat_sc != "intake_meta" and _statement_references_intake_meta(
                        stat_rest,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                        intake_meta_opclasses=snap.intake_meta_opclasses,
                        default_schema=def_sc,
                    ):
                        snap.intake_meta_exprs.append(
                            (f"{source}:statistics {stat_sc}.{stat_name}", rendered)
                        )

            elif kind == "TRIGGER":
                i += 1
                if i >= len(stmt):
                    continue
                trg_name = _tok_name(stmt[i]) or ""
                i += 1
                trg_rest = stmt[i:]
                tbl_sc = def_sc
                tbl_name = ""
                fn_sc = def_sc
                fn_name = ""
                when_toks: list[tuple[str, str]] = []
                for idx in range(i, len(stmt) - 1):
                    u = _tok_upper(stmt[idx])
                    if u == "ON" and not tbl_name and stmt[idx + 1][0] in ("ident", "qident"):
                        tbl_sc, tbl_name, _ = _parse_qualified(
                            stmt, idx + 1, default_schema=def_sc
                        )
                    elif u == "WHEN" and stmt[idx + 1] == ("punct", "("):
                        end_w = _skip_parens(stmt, idx + 1)
                        when_toks = stmt[idx + 2:end_w - 1]
                    elif (
                        u == "EXECUTE"
                        and idx + 2 < len(stmt)
                        and _tok_upper(stmt[idx + 1]) in ("FUNCTION", "PROCEDURE")
                        and stmt[idx + 2][0] in ("ident", "qident")
                    ):
                        fn_sc, fn_name, _ = _parse_qualified(
                            stmt, idx + 2, default_schema=def_sc
                        )
                if trg_rest and tbl_name:
                    snap.add_ddl_expr(
                        f"{source}:trigger {tbl_sc}.{tbl_name}.{trg_name}",
                        _render_tokens(trg_rest),
                        tbl_sc,
                    )
                if trg_name and tbl_name:
                    snap.triggers[(tbl_sc, tbl_name, trg_name)] = {
                        "func": (fn_sc, fn_name),
                        "when_relations": (
                            _collect_query_source_relations(
                                when_toks, snap=snap, search_path=list(active_sp)
                            )
                            if when_toks
                            else set()
                        ),
                        "when_routines": (
                            _collect_called_routines(when_toks)
                            | _collect_operator_and_cast_routines(when_toks, snap, def_sc)
                            if when_toks
                            else set()
                        ),
                    }
                crosses = (
                    tbl_sc == "intake_meta"
                    or fn_sc == "intake_meta"
                    or (fn_sc, fn_name) in snap.intake_meta_functions
                    or (
                        "intake_meta" in active_sp
                        and fn_name in snap.intake_meta_owned_functions
                    )
                    or _statement_references_intake_meta(
                        trg_rest,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                        intake_meta_opclasses=snap.intake_meta_opclasses,
                        default_schema=def_sc,
                    )
                )
                if crosses and trg_name and tbl_name:
                    snap.intake_meta_triggers.add((tbl_sc, tbl_name, trg_name))

            elif kind == "RULE":
                i += 1
                if i >= len(stmt):
                    continue
                rname = _tok_name(stmt[i]) or ""
                i += 1
                tbl_sc = def_sc
                tbl_name = ""
                after_tbl_idx = len(stmt)
                for idx in range(i, len(stmt) - 1):
                    if _tok_upper(stmt[idx]) == "TO" and stmt[idx + 1][0] in ("ident", "qident"):
                        tbl_sc, tbl_name, after_tbl_idx = _parse_qualified(
                            stmt, idx + 1, default_schema=def_sc
                        )
                        break
                rule_rest = stmt[after_tbl_idx:]
                if rule_rest and tbl_name:
                    snap.add_ddl_expr(
                        f"{source}:rule {tbl_sc}.{tbl_name}.{rname}",
                        _render_tokens(rule_rest),
                        tbl_sc,
                    )
                if rname and tbl_name:
                    rule_srcs: set[tuple[str, str]] = {(tbl_sc, tbl_name)}
                    rule_srcs.update(
                        _collect_query_source_relations(
                            rule_rest, snap=snap, search_path=list(active_sp)
                        )
                    )
                    snap.rules[(tbl_sc, tbl_name, rname)] = {
                        "source_relations": rule_srcs,
                        "write_targets": _collect_query_write_targets(
                            rule_rest, snap=snap, search_path=list(active_sp)
                        ),
                        "called_routines": (
                            _collect_called_routines(rule_rest)
                            | _collect_operator_and_cast_routines(rule_rest, snap, def_sc)
                        ),
                    }
                crosses = tbl_sc == "intake_meta" or _statement_references_intake_meta(
                    rule_rest,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in active_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=def_sc,
                )
                if crosses and rname and tbl_name:
                    snap.intake_meta_rules.add((tbl_sc, tbl_name, rname))

            elif kind == "INDEX":
                i += 1
                if i < len(stmt) and _tok_upper(stmt[i]) == "CONCURRENTLY":
                    i += 1
                if (
                    i + 2 < len(stmt)
                    and _tok_upper(stmt[i]) == "IF"
                    and _tok_upper(stmt[i + 1]) == "NOT"
                    and _tok_upper(stmt[i + 2]) == "EXISTS"
                ):
                    i += 3
                # Advance to `ON [ONLY] <schema>.<table_name>`
                while i < len(stmt) and _tok_upper(stmt[i]) != "ON":
                    i += 1
                if i < len(stmt) and _tok_upper(stmt[i]) == "ON":
                    i += 1
                    if i < len(stmt) and _tok_upper(stmt[i]) == "ONLY":
                        i += 1
                    if i < len(stmt) and stmt[i][0] in ("ident", "qident"):
                        isc, itbl, after_tbl = _parse_qualified(
                            stmt, i, default_schema=def_sc
                        )
                        idx_rest = stmt[after_tbl:]
                        if idx_rest:
                            rendered = _render_tokens(idx_rest)
                            snap.add_ddl_expr(f"{source}:index {isc}.{itbl}", rendered, isc)
                            snap.table_ddl_refs.setdefault((isc, itbl), []).append((
                                f"{source}:index",
                                _collect_called_routines(idx_rest) | _collect_operator_and_cast_routines(idx_rest, snap, def_sc),
                                _collect_query_source_relations(idx_rest, snap=snap, search_path=list(active_sp)),
                            ))
                            if isc != "intake_meta" and _statement_references_intake_meta(
                                idx_rest,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                                intake_meta_opclasses=snap.intake_meta_opclasses,
                                default_schema=def_sc,
                            ):
                                snap.intake_meta_exprs.append(
                                    (f"{source}:index {isc}.{itbl}", rendered)
                                )

            elif kind == "TYPE":
                i += 1
                if i >= len(stmt):
                    continue
                schema, tname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                tkind = "other"
                base_type: str | None = None
                attrs: dict[str, str] = {}
                custom_mr_key: tuple[str, str] | None = None
                if i + 1 < len(stmt) and _tok_upper(stmt[i]) == "AS":
                    if stmt[i + 1] == ("punct", "("):
                        tkind = "composite"
                        j = _skip_parens(stmt, i + 1)
                        for item in _split_top_level_commas(stmt[i + 2:j - 1]):
                            if not item:
                                continue
                            aname = _tok_name(item[0])
                            if aname:
                                atype, _ = _parse_col_type_and_rest(item[1:])
                                attrs[aname] = atype
                    elif (
                        _tok_upper(stmt[i + 1]) == "RANGE"
                        and i + 2 < len(stmt)
                        and stmt[i + 2] == ("punct", "(")
                    ):
                        tkind = "range"
                        j = _skip_parens(stmt, i + 2)
                        range_inner = stmt[i + 3:j - 1]
                        range_fn_opts = frozenset({
                            "CANONICAL", "SUBTYPE_DIFF", "SUBTYPE_OPCLASS",
                        })
                        for item in _split_top_level_commas(range_inner):
                            if len(item) >= 3 and item[1] == ("op", "="):
                                opt_u = _tok_upper(item[0])
                                if opt_u == "SUBTYPE":
                                    base_type, _ = _parse_col_type_and_rest(item[2:])
                                elif opt_u == "MULTIRANGE_TYPE_NAME" and item[2][0] in ("ident", "qident"):
                                    # [P1-3 #7]: register custom multirange type name
                                    mr_sc, mr_nm, _ = _parse_qualified(
                                        item, 2, default_schema=schema
                                    )
                                    if mr_nm:
                                        custom_mr_key = (mr_sc, mr_nm)
                                elif opt_u in range_fn_opts and item[2][0] in ("ident", "qident"):
                                    fn_sc, fn_nm, _ = _parse_qualified(
                                        item, 2, default_schema=def_sc
                                    )
                                    if schema != "intake_meta" and (
                                        fn_sc == "intake_meta"
                                        or (fn_sc, fn_nm) in snap.intake_meta_functions
                                        or (fn_sc, fn_nm) in snap.intake_meta_opclasses
                                        or (
                                            "intake_meta" in active_sp
                                            and (
                                                fn_nm in snap.intake_meta_owned_functions
                                                or fn_nm in snap.intake_meta_owned_opclasses
                                            )
                                        )
                                    ):
                                        snap.intake_meta_range_funcs.add(
                                            (schema, tname, f"{opt_u}={fn_sc}.{fn_nm}")
                                        )
                        if schema != "intake_meta" and _statement_references_intake_meta(
                            range_inner,
                            intake_meta_tables=im_tables,
                            intake_meta_in_search_path=("intake_meta" in active_sp),
                            intake_meta_functions=snap.intake_meta_functions,
                            intake_meta_owned_functions=snap.intake_meta_owned_functions,
                            intake_meta_owned_operators=snap.intake_meta_owned_operators,
                            intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                            intake_meta_opclasses=snap.intake_meta_opclasses,
                            default_schema=def_sc,
                        ):
                            snap.intake_meta_range_funcs.add(
                                (schema, tname, "RANGE options reference intake_meta")
                            )
                snap.custom_types[(schema, tname)] = (tkind, base_type, attrs)
                if custom_mr_key is not None:
                    snap.custom_types[custom_mr_key] = ("range", base_type, {})
                elif tkind == "range" and tname:
                    # PG14+ auto-registers default multirange type name ([L1-2])
                    if "range" in tname:
                        default_mr = tname.replace("range", "multirange", 1)
                    else:
                        default_mr = f"{tname}_multirange"
                    snap.custom_types[(schema, default_mr)] = ("range", base_type, {})

            elif kind == "DOMAIN":
                i += 1
                if i >= len(stmt):
                    continue
                schema, dname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                if i < len(stmt) and _tok_upper(stmt[i]) == "AS":
                    i += 1
                base_type, rest = _parse_col_type_and_rest(stmt[i:])
                snap.custom_types[(schema, dname)] = ("domain", base_type, {})
                if rest:
                    rendered = _render_tokens(rest)
                    snap.add_ddl_expr(f"{source}:domain {schema}.{dname}", rendered, schema)
                    d_calls = _collect_called_routines(rest) | _collect_operator_and_cast_routines(rest, snap, def_sc)
                    d_rels = _collect_query_source_relations(rest, snap=snap, search_path=list(active_sp))
                    if d_calls or d_rels:
                        ec, er = snap.domain_ddl_refs.setdefault((schema, dname), (set(), set()))
                        ec.update(d_calls)
                        er.update(d_rels)
                    if schema != "intake_meta" and _statement_references_intake_meta(
                        rest,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                        intake_meta_opclasses=snap.intake_meta_opclasses,
                        default_schema=def_sc,
                    ):
                        snap.intake_meta_exprs.append(
                            (f"{source}:domain {schema}.{dname}", rendered)
                        )

        elif u0 == "ALTER" and len(stmt) > 2:
            target_kind = _tok_upper(stmt[1])
            i = 2
            if target_kind == "MATERIALIZED" and i < len(stmt) and _tok_upper(stmt[i]) == "VIEW":
                target_kind = "VIEW"
                i += 1
            elif target_kind == "FOREIGN" and i < len(stmt) and _tok_upper(stmt[i]) == "TABLE":
                target_kind = "TABLE"
                i += 1

            if target_kind == "SCHEMA":
                if i + 3 < len(stmt) and _tok_upper(stmt[i + 1]) == "RENAME" and _tok_upper(stmt[i + 2]) == "TO":
                    old_sc = _tok_name(stmt[i]) or ""
                    new_sc = _tok_name(stmt[i + 3]) or ""
                    if old_sc and new_sc:
                        snap.schemas.discard(old_sc)
                        snap.schemas.add(new_sc)
                        for mapping in (
                            snap.tables,
                            snap.views,
                            snap.custom_types,
                            snap.table_source_relations,
                            snap.table_called_routines,
                        ):
                            moved = [(k, v) for k, v in list(mapping.items()) if k[0] == old_sc]
                            for (k_sc, k_nm), val in moved:
                                mapping[(new_sc, k_nm)] = mapping.pop((k_sc, k_nm))
                        snap.foreign_keys = {
                            (
                                new_sc if s_sc == old_sc else s_sc,
                                s_t,
                                cn,
                                new_sc if d_sc == old_sc else d_sc,
                                d_t,
                                cols,
                            )
                            for (s_sc, s_t, cn, d_sc, d_t, cols) in snap.foreign_keys
                        }
                        snap.triggers = {
                            (new_sc if s == old_sc else s, t, tg): v
                            for (s, t, tg), v in snap.triggers.items()
                        }
                        snap.rules = {
                            (new_sc if s == old_sc else s, t, rn): v
                            for (s, t, rn), v in snap.rules.items()
                        }
                        snap.policies = {
                            (new_sc if s == old_sc else s, t, pn): v
                            for (s, t, pn), v in snap.policies.items()
                        }
                        snap.table_ddl_refs = {
                            (new_sc if s == old_sc else s, t): v
                            for (s, t), v in snap.table_ddl_refs.items()
                        }
                        snap._table_of_type = {
                            (new_sc if s == old_sc else s, t): (new_sc if ts == old_sc else ts, tn)
                            for (s, t), (ts, tn) in snap._table_of_type.items()
                        }

            elif target_kind in ("FUNCTION", "PROCEDURE", "AGGREGATE"):
                if i >= len(stmt):
                    continue
                fsc, fname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                arg_sig, i = _parse_func_arg_signature(stmt, i)
                rest = stmt[i:]
                # Handle `ALTER FUNCTION/PROCEDURE/AGGREGATE ... SET SCHEMA <new_sc>`
                if (
                    len(rest) >= 3
                    and _tok_upper(rest[0]) == "SET"
                    and _tok_upper(rest[1]) == "SCHEMA"
                ):
                    new_sc = _tok_name(rest[2]) or ""
                    if new_sc:
                        matched_reg = [
                            k for k in list(snap._func_registry)
                            if k[0] == fsc and k[1] == fname and (not arg_sig or k[2] in (arg_sig, f"agg{arg_sig}"))
                        ]
                        for k in matched_reg:
                            info = snap._func_registry.pop(k)
                            info["refs_im"] = False  # force re-evaluation in new schema during finalize_snapshot
                            snap._func_registry[(new_sc, fname, k[2])] = info
                        matched_rt = [
                            k for k in list(snap.routines)
                            if k[0] == fsc and k[1] == fname and (not arg_sig or k[2] in (arg_sig, f"agg{arg_sig}"))
                        ]
                        for k in matched_rt:
                            snap.routines[(new_sc, fname, k[2])] = snap.routines.pop(k)
                        if (fsc, fname) in snap._func_return_types:
                            snap._func_return_types[(new_sc, fname)] = snap._func_return_types.pop((fsc, fname))
                        if (fsc, fname) in snap.intake_meta_functions:
                            snap.intake_meta_functions.discard((fsc, fname))
                            if new_sc != "intake_meta":
                                snap.intake_meta_functions.add((new_sc, fname))
                        if fsc == "intake_meta" and not any(
                            s == "intake_meta" and f == fname for (s, f, _sg) in snap._func_registry
                        ):
                            snap.intake_meta_owned_functions.discard(fname)
                        if new_sc == "intake_meta":
                            snap.intake_meta_owned_functions.add(fname)
                        _rename_routine_refs_in_snapshot(snap, fsc, fname, new_sc, fname)
                    continue
                # Handle `ALTER FUNCTION/PROCEDURE/AGGREGATE ... RENAME TO <new_name>`
                if (
                    len(rest) >= 3
                    and _tok_upper(rest[0]) == "RENAME"
                    and _tok_upper(rest[1]) == "TO"
                ):
                    new_fn = _tok_name(rest[2]) or ""
                    if new_fn:
                        matched_reg = [
                            k for k in list(snap._func_registry)
                            if k[0] == fsc and k[1] == fname and (not arg_sig or k[2] in (arg_sig, f"agg{arg_sig}"))
                        ]
                        for k in matched_reg:
                            snap._func_registry[(fsc, new_fn, k[2])] = snap._func_registry.pop(k)
                        matched_rt = [
                            k for k in list(snap.routines)
                            if k[0] == fsc and k[1] == fname and (not arg_sig or k[2] in (arg_sig, f"agg{arg_sig}"))
                        ]
                        for k in matched_rt:
                            snap.routines[(fsc, new_fn, k[2])] = snap.routines.pop(k)
                        if (fsc, fname) in snap._func_return_types:
                            snap._func_return_types[(fsc, new_fn)] = snap._func_return_types.pop((fsc, fname))
                        if (fsc, fname) in snap.intake_meta_functions:
                            snap.intake_meta_functions.discard((fsc, fname))
                            snap.intake_meta_functions.add((fsc, new_fn))
                        if fsc == "intake_meta":
                            snap.intake_meta_owned_functions.discard(fname)
                            snap.intake_meta_owned_functions.add(new_fn)
                        _rename_routine_refs_in_snapshot(snap, fsc, fname, fsc, new_fn)
                    continue
                new_sp = None
                for idx in range(len(rest) - 1):
                    if _tok_upper(rest[idx]) == "SET":
                        parsed = _parse_set_search_path(rest[idx:])
                        if parsed is not None:
                            new_sp = parsed
                if new_sp is not None and fsc != "intake_meta":
                    matched_keys = [
                        k for k in snap._func_registry
                        if k[0] == fsc and k[1] == fname and (not arg_sig or k[2] == arg_sig)
                    ]
                    for k in matched_keys:
                        snap._func_registry[k]["fn_sp"] = new_sp
                        snap._func_registry[k]["search_path_pinned"] = "intake_meta" not in new_sp
                        if any(s.lower() == "intake_meta" for s in new_sp):
                            snap._func_registry[k]["refs_im"] = True
                            snap.intake_meta_functions.add((fsc, fname))
                    if not matched_keys and any(s.lower() == "intake_meta" for s in new_sp):
                        snap.intake_meta_functions.add((fsc, fname))

            elif target_kind == "OPERATOR":
                # [P1 L1-2]: Handle `ALTER OPERATOR CLASS/FAMILY ... SET SCHEMA / RENAME / ADD`
                # AND `ALTER OPERATOR <sc>.<sym> (...) SET (...) / SET SCHEMA ...`
                if i < len(stmt) and _tok_upper(stmt[i]) in ("FAMILY", "CLASS"):
                    subkind = _tok_upper(stmt[i]) or "FAMILY"
                    i += 1
                    if i < len(stmt):
                        op_sc, op_name, i = _parse_qualified(stmt, i, default_schema=def_sc)
                        rest = stmt[i:]
                        # Detect `... SET SCHEMA <new_sc>`
                        for r_idx in range(len(rest) - 2):
                            if _tok_upper(rest[r_idx]) == "SET" and _tok_upper(rest[r_idx + 1]) == "SCHEMA":
                                new_sc = _tok_name(rest[r_idx + 2]) or ""
                                if new_sc and op_name:
                                    if op_sc == "intake_meta" and new_sc != "intake_meta":
                                        snap.intake_meta_operators.add((new_sc, f"{subkind.lower()}:{op_name}"))
                                        snap.intake_meta_opclasses.add((new_sc, op_name))
                                    elif (op_sc, op_name) in snap.intake_meta_opclasses:
                                        snap.intake_meta_opclasses.discard((op_sc, op_name))
                                        snap.intake_meta_opclasses.add((new_sc, op_name))
                                        if new_sc != "intake_meta":
                                            snap.intake_meta_operators.add((new_sc, f"{subkind.lower()}:{op_name}"))
                                break
                        if op_sc != "intake_meta" and rest and _statement_references_intake_meta(
                            rest,
                            intake_meta_tables=im_tables,
                            intake_meta_in_search_path=("intake_meta" in active_sp),
                            intake_meta_functions=snap.intake_meta_functions,
                            intake_meta_owned_functions=snap.intake_meta_owned_functions,
                            intake_meta_owned_operators=snap.intake_meta_owned_operators,
                            intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                            intake_meta_opclasses=snap.intake_meta_opclasses,
                            default_schema=def_sc,
                        ):
                            snap.intake_meta_operators.add((op_sc, f"{subkind.lower()}:{op_name}"))
                            if op_name:
                                snap.intake_meta_opclasses.add((op_sc, op_name))
                else:
                    op_sc = def_sc
                    if (
                        i + 2 < len(stmt)
                        and stmt[i][0] in ("ident", "qident")
                        and stmt[i + 1] == ("punct", ".")
                    ):
                        op_sc = _tok_name(stmt[i]) or def_sc
                        i += 2
                    op_parts = []
                    while i < len(stmt) and stmt[i] != ("punct", "("):
                        op_parts.append(stmt[i][1])
                        i += 1
                    op_name = "".join(op_parts)
                    if i < len(stmt) and stmt[i] == ("punct", "("):
                        i = _skip_parens(stmt, i)
                    rest = stmt[i:]
                    if len(rest) >= 3 and _tok_upper(rest[0]) == "SET" and _tok_upper(rest[1]) == "SCHEMA":
                        new_sc = _tok_name(rest[2]) or ""
                        if new_sc and op_name:
                            if (op_sc, op_name) in snap.operator_funcs:
                                snap.operator_funcs.setdefault((new_sc, op_name), set()).update(
                                    snap.operator_funcs.pop((op_sc, op_name))
                                )
                            if op_sc == "intake_meta" and new_sc != "intake_meta":
                                snap.intake_meta_operators.add((new_sc, op_name))
                            elif (op_sc, op_name) in snap.intake_meta_operators:
                                snap.intake_meta_operators.discard((op_sc, op_name))
                                if new_sc != "intake_meta":
                                    snap.intake_meta_operators.add((new_sc, op_name))
                    elif rest and op_name:
                        # `ALTER OPERATOR <sc>.<sym> (left, right) SET (RESTRICT = ..., JOIN = ...)`
                        op_fn_refs: list[tuple[str, str]] = []
                        if len(rest) >= 2 and _tok_upper(rest[0]) == "SET" and rest[1] == ("punct", "("):
                            end_s = _skip_parens(rest, 1)
                            for part in _split_top_level_commas(rest[2:end_s - 1]):
                                if (
                                    len(part) >= 3
                                    and _tok_upper(part[0]) in ("RESTRICT", "JOIN", "FUNCTION", "PROCEDURE")
                                    and part[1] == ("op", "=")
                                    and part[2][0] in ("ident", "qident")
                                ):
                                    fn_sc, fn_nm, _ = _parse_qualified(part, 2, default_schema=def_sc)
                                    if fn_nm:
                                        op_fn_refs.append((fn_sc, fn_nm))
                        if op_fn_refs:
                            snap.operator_funcs.setdefault((op_sc, op_name), set()).update(op_fn_refs)
                        if op_sc != "intake_meta":
                            crosses = _statement_references_intake_meta(
                                rest,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                default_schema=def_sc,
                            ) or any(
                                fn_sc == "intake_meta"
                                or (fn_sc, fn_nm) in snap.intake_meta_functions
                                or ("intake_meta" in active_sp and fn_nm in snap.intake_meta_owned_functions)
                                for fn_sc, fn_nm in op_fn_refs
                            )
                            if crosses:
                                snap.intake_meta_operators.add((op_sc, op_name))

            elif target_kind == "POLICY":
                if i >= len(stmt):
                    continue
                pol_name = _tok_name(stmt[i]) or ""
                i += 1
                tbl_sc = def_sc
                tbl_name = ""
                after_tbl = len(stmt)
                for idx in range(i, len(stmt) - 1):
                    if _tok_upper(stmt[idx]) == "ON" and stmt[idx + 1][0] in ("ident", "qident"):
                        tbl_sc, tbl_name, after_tbl = _parse_qualified(
                            stmt, idx + 1, default_schema=def_sc
                        )
                        break
                pol_rest = stmt[after_tbl:]
                if pol_rest and tbl_name:
                    snap.add_ddl_expr(
                        f"{source}:policy {tbl_sc}.{tbl_name}.{pol_name}",
                        _render_tokens(pol_rest),
                        tbl_sc,
                    )
                    if pol_name:
                        prev_pol = snap.policies.get((tbl_sc, tbl_name, pol_name), {})
                        p_srcs = set(prev_pol.get("source_relations", set()))  # type: ignore[arg-type]
                        p_calls = set(prev_pol.get("called_routines", set()))  # type: ignore[arg-type]
                        p_srcs.update(
                            _collect_query_source_relations(
                                pol_rest, snap=snap, search_path=list(active_sp)
                            )
                        )
                        p_calls.update(
                            _collect_called_routines(pol_rest)
                            | _collect_operator_and_cast_routines(pol_rest, snap, def_sc)
                        )
                        snap.policies[(tbl_sc, tbl_name, pol_name)] = {
                            "source_relations": p_srcs,
                            "called_routines": p_calls,
                        }
                if tbl_sc != "intake_meta" and pol_name and tbl_name and _statement_references_intake_meta(
                    pol_rest,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in active_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=def_sc,
                ):
                    snap.intake_meta_policies.add((tbl_sc, tbl_name, pol_name))

            elif target_kind == "TABLE":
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
                schema, tname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                for act in _split_top_level_commas(stmt[i:]):
                    if not act:
                        continue
                    a0 = _tok_upper(act[0])
                    if a0 == "ADD":
                        k = 1
                        if k < len(act) and _tok_upper(act[k]) in _TABLE_CONSTRAINT_STARTS:
                            rendered = _render_tokens(act)
                            snap.add_ddl_expr(f"{source}:{schema}.{tname}", rendered, schema)
                            snap.table_ddl_refs.setdefault((schema, tname), []).append((
                                f"{source}:constraint",
                                _collect_called_routines(act) | _collect_operator_and_cast_routines(act, snap, def_sc),
                                _collect_query_source_relations(act, snap=snap, search_path=list(active_sp)),
                            ))
                            for conname, dst_sc, dst_tbl, fk_cols in _extract_fk_refs(
                                act[k:], default_schema=def_sc
                            ):
                                snap.foreign_keys.add(
                                    (schema, tname, conname, dst_sc, dst_tbl, fk_cols)
                                )
                            if schema != "intake_meta" and _statement_references_intake_meta(
                                act,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                                intake_meta_opclasses=snap.intake_meta_opclasses,
                                default_schema=def_sc,
                            ):
                                snap.intake_meta_exprs.append(
                                    (f"{source}:{schema}.{tname}", rendered)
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
                                    rendered = _render_tokens(rest)
                                    snap.add_ddl_expr(
                                        f"{source}:{schema}.{tname}.{cname}", rendered, schema
                                    )
                                    snap.table_ddl_refs.setdefault((schema, tname), []).append((
                                        f"{source}:column {cname}",
                                        _collect_called_routines(rest) | _collect_operator_and_cast_routines(rest, snap, def_sc),
                                        _collect_query_source_relations(rest, snap=snap, search_path=list(active_sp)),
                                    ))
                                    for conname, dst_sc, dst_tbl, fk_cols in _extract_fk_refs(
                                        rest, default_schema=def_sc, implicit_col=cname
                                    ):
                                        snap.foreign_keys.add(
                                            (schema, tname, conname, dst_sc, dst_tbl, fk_cols)
                                        )
                                    if schema != "intake_meta" and _statement_references_intake_meta(
                                        rest,
                                        intake_meta_tables=im_tables,
                                        intake_meta_in_search_path=("intake_meta" in active_sp),
                                        intake_meta_functions=snap.intake_meta_functions,
                                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                                        intake_meta_opclasses=snap.intake_meta_opclasses,
                                        default_schema=def_sc,
                                    ):
                                        snap.intake_meta_exprs.append(
                                            (f"{source}:{schema}.{tname}.{cname}", rendered)
                                        )
                    elif a0 == "DROP":
                        k = 1
                        if k < len(act) and _tok_upper(act[k]) == "CONSTRAINT":
                            c_idx = k + 1
                            if (
                                c_idx + 1 < len(act)
                                and _tok_upper(act[c_idx]) == "IF"
                                and _tok_upper(act[c_idx + 1]) == "EXISTS"
                            ):
                                c_idx += 2
                            if c_idx < len(act):
                                dropped_c = _tok_name(act[c_idx]) or ""
                                snap.foreign_keys = {
                                    fk for fk in snap.foreign_keys
                                    if not (fk[0] == schema and fk[1] == tname and fk[2] == dropped_c)
                                }
                            continue
                        if k < len(act) and _tok_upper(act[k]) in (
                            "PRIMARY", "UNIQUE", "CHECK", "FOREIGN",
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
                                snap.foreign_keys = {
                                    (
                                        s_sc,
                                        s_t,
                                        cn,
                                        d_sc,
                                        d_t,
                                        tuple(new if c == old else c for c in fcols)
                                        if (s_sc == schema and s_t == tname)
                                        else fcols,
                                    )
                                    for (s_sc, s_t, cn, d_sc, d_t, fcols) in snap.foreign_keys
                                }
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
                                snap.foreign_keys = {
                                    (
                                        s_sc,
                                        s_t,
                                        cn,
                                        d_sc,
                                        d_t,
                                        tuple(new if c == old else c for c in fcols)
                                        if (s_sc == schema and s_t == tname)
                                        else fcols,
                                    )
                                    for (s_sc, s_t, cn, d_sc, d_t, fcols) in snap.foreign_keys
                                }
                        elif len(act) >= 3 and _tok_upper(act[1]) == "TO":
                            new_t = _tok_name(act[2])
                            if new_t and (schema, tname) in snap.tables:
                                _rename_table_in_snapshot(snap, (schema, tname), (schema, new_t))
                                tname = new_t
                    elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                        new_sc = _tok_name(act[2]) or ""
                        if new_sc and (schema, tname) in snap.tables:
                            _rename_table_in_snapshot(snap, (schema, tname), (new_sc, tname))
                            schema = new_sc
                    elif a0 == "ATTACH" and len(act) >= 3 and _tok_upper(act[1]) == "PARTITION":
                        # [P1-3 #6] + [P0-3]: `ALTER TABLE parent ATTACH PARTITION child ...`
                        csc, ctbl, _ = _parse_qualified(act, 2, default_schema=def_sc)
                        snap.tables.setdefault((csc, ctbl), {}).update(
                            snap.tables.get((schema, tname), {})
                        )
                        snap._table_parents.setdefault((csc, ctbl), set()).add((schema, tname))
                        if (csc == "intake_meta") != (schema == "intake_meta"):
                            snap.intake_meta_table_types.add(
                                (csc, ctbl, f"ATTACH PARTITION OF {schema}.{tname}")
                            )
                    elif a0 == "DETACH" and len(act) >= 3 and _tok_upper(act[1]) == "PARTITION":
                        csc, ctbl, _ = _parse_qualified(act, 2, default_schema=def_sc)
                        snap._table_parents.get((csc, ctbl), set()).discard((schema, tname))
                        snap.intake_meta_table_types = {
                            e for e in snap.intake_meta_table_types
                            if not (e[0] == csc and e[1] == ctbl and f"{schema}.{tname}" in e[2])
                        }
                    elif a0 == "INHERIT" and len(act) >= 2:
                        psc, pt, _ = _parse_qualified(act, 1, default_schema=def_sc)
                        snap.tables.setdefault((schema, tname), {}).update(
                            snap.tables.get((psc, pt), {})
                        )
                        snap._table_parents.setdefault((schema, tname), set()).add((psc, pt))
                        if (schema == "intake_meta") != (psc == "intake_meta"):
                            snap.intake_meta_table_types.add(
                                (schema, tname, f"INHERIT {psc}.{pt}")
                            )
                    elif a0 == "NO" and len(act) >= 3 and _tok_upper(act[1]) == "INHERIT":
                        psc, pt, _ = _parse_qualified(act, 2, default_schema=def_sc)
                        snap._table_parents.get((schema, tname), set()).discard((psc, pt))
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
                                    snap.add_ddl_expr(
                                        f"{source}:{schema}.{tname}.{cname}",
                                        _render_tokens(rest),
                                        schema,
                                    )
                            elif (
                                k + 1 < len(act)
                                and _tok_upper(act[k]) == "SET"
                                and _tok_upper(act[k + 1]) in ("DEFAULT", "EXPRESSION")
                                and cname
                            ):
                                def_toks = act[k + 2:]
                                rendered = _render_tokens(def_toks)
                                snap.add_ddl_expr(
                                    f"{source}:{schema}.{tname}.{cname}", rendered, schema
                                )
                                snap.table_ddl_refs.setdefault((schema, tname), []).append((
                                    f"{source}:column {cname} default",
                                    _collect_called_routines(def_toks) | _collect_operator_and_cast_routines(def_toks, snap, def_sc),
                                    _collect_query_source_relations(def_toks, snap=snap, search_path=list(active_sp)),
                                ))
                                if schema != "intake_meta" and _statement_references_intake_meta(
                                    def_toks,
                                    intake_meta_tables=im_tables,
                                    intake_meta_in_search_path=("intake_meta" in active_sp),
                                    intake_meta_functions=snap.intake_meta_functions,
                                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                                    intake_meta_opclasses=snap.intake_meta_opclasses,
                                    default_schema=def_sc,
                                ):
                                    snap.intake_meta_exprs.append(
                                        (f"{source}:{schema}.{tname}.{cname}", rendered)
                                    )

            elif target_kind == "VIEW":
                if (
                    i + 1 < len(stmt)
                    and _tok_upper(stmt[i]) == "IF"
                    and _tok_upper(stmt[i + 1]) == "EXISTS"
                ):
                    i += 2
                if i >= len(stmt):
                    continue
                schema, vname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                act = stmt[i:]
                if not act:
                    continue
                a0 = _tok_upper(act[0])
                if a0 == "ALTER":
                    k = 1
                    if k < len(act) and _tok_upper(act[k]) == "COLUMN":
                        k += 1
                    if k < len(act):
                        cname = _tok_name(act[k]) or ""
                        k += 1
                        if (
                            k + 1 < len(act)
                            and _tok_upper(act[k]) == "SET"
                            and _tok_upper(act[k + 1]) == "DEFAULT"
                            and cname
                        ):
                            def_toks = act[k + 2:]
                            rendered = _render_tokens(def_toks)
                            snap.add_ddl_expr(
                                f"{source}:view {schema}.{vname}.{cname}", rendered, schema
                            )
                            def_calls = _collect_called_routines(def_toks) | _collect_operator_and_cast_routines(
                                def_toks, snap, def_sc
                            )
                            def_rels = _collect_query_source_relations(
                                def_toks, snap=snap, search_path=list(active_sp)
                            )
                            if def_calls:
                                snap.view_called_routines.setdefault((schema, vname), set()).update(def_calls)
                            if def_rels:
                                snap.view_source_relations.setdefault((schema, vname), set()).update(def_rels)
                            if def_calls or def_rels:
                                snap.table_ddl_refs.setdefault((schema, vname), []).append((
                                    f"{source}:view column {cname} default",
                                    def_calls,
                                    def_rels,
                                ))
                            if schema != "intake_meta" and _statement_references_intake_meta(
                                def_toks,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                intake_meta_owned_operators=snap.intake_meta_owned_operators,
                                intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                                intake_meta_opclasses=snap.intake_meta_opclasses,
                                default_schema=def_sc,
                            ):
                                snap.intake_meta_exprs.append(
                                    (f"{source}:view {schema}.{vname}.{cname}", rendered)
                                )
                elif a0 == "RENAME":
                    if len(act) >= 5 and _tok_upper(act[1]) == "COLUMN":
                        old, new = _tok_name(act[2]), _tok_name(act[4])
                        v = snap.views.get((schema, vname), {})
                        if old and new and old in v:
                            v[new] = v.pop(old)
                    elif len(act) >= 4 and _tok_upper(act[2]) == "TO" and _tok_upper(act[1]) != "TO":
                        old, new = _tok_name(act[1]), _tok_name(act[3])
                        v = snap.views.get((schema, vname), {})
                        if old and new and old in v:
                            v[new] = v.pop(old)
                    elif len(act) >= 3 and _tok_upper(act[1]) == "TO":
                        new_v = _tok_name(act[2])
                        if new_v and (schema, vname) in snap.views:
                            _rename_view_in_snapshot(snap, (schema, vname), (schema, new_v))
                elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                    new_sc = _tok_name(act[2]) or ""
                    if new_sc and (schema, vname) in snap.views:
                        _rename_view_in_snapshot(snap, (schema, vname), (new_sc, vname))

            elif target_kind == "TYPE":
                if i >= len(stmt):
                    continue
                schema, tname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                for act in _split_top_level_commas(stmt[i:]):
                    if not act:
                        continue
                    a0 = _tok_upper(act[0])
                    if a0 == "ADD" and len(act) >= 4 and _tok_upper(act[1]) == "ATTRIBUTE":
                        aname = _tok_name(act[2])
                        atype, _ = _parse_col_type_and_rest(act[3:])
                        tkind, btype, attrs = snap.custom_types.get(
                            (schema, tname), ("composite", None, {})
                        )
                        if aname:
                            attrs[aname] = atype
                        snap.custom_types[(schema, tname)] = (tkind, btype, attrs)
                    elif a0 == "RENAME" and len(act) >= 5 and _tok_upper(act[1]) == "ATTRIBUTE":
                        old, new = _tok_name(act[2]), _tok_name(act[4])
                        if (schema, tname) in snap.custom_types and old and new:
                            attrs = snap.custom_types[(schema, tname)][2]
                            if old in attrs:
                                attrs[new] = attrs.pop(old)
                            for tbl_k, of_k in snap._table_of_type.items():
                                if of_k == (schema, tname) and tbl_k in snap.tables and old in snap.tables[tbl_k]:
                                    snap.tables[tbl_k][new] = snap.tables[tbl_k].pop(old)
                    elif a0 == "ALTER" and len(act) >= 4 and _tok_upper(act[1]) == "ATTRIBUTE":
                        aname = _tok_name(act[2])
                        k = 3
                        if k + 1 < len(act) and _tok_upper(act[k]) == "SET" and _tok_upper(act[k + 1]) == "DATA":
                            k += 2
                        if k < len(act) and _tok_upper(act[k]) == "TYPE" and aname:
                            atype, _ = _parse_col_type_and_rest(act[k + 1:])
                            tkind, btype, attrs = snap.custom_types.get(
                                (schema, tname), ("composite", None, {})
                            )
                            attrs[aname] = atype
                            snap.custom_types[(schema, tname)] = (tkind, btype, attrs)
                    elif a0 == "RENAME" and len(act) >= 3 and _tok_upper(act[1]) == "TO":
                        new_t = _tok_name(act[2])
                        if new_t and (schema, tname) in snap.custom_types:
                            _rename_type_in_snapshot(snap, (schema, tname), (schema, new_t))
                            tname = new_t
                    elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                        new_sc = _tok_name(act[2]) or ""
                        if new_sc and (schema, tname) in snap.custom_types:
                            _rename_type_in_snapshot(snap, (schema, tname), (new_sc, tname))
                            schema = new_sc

            elif target_kind == "DOMAIN":
                if i >= len(stmt):
                    continue
                schema, dname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                act = stmt[i:]
                if not act:
                    continue
                a0 = _tok_upper(act[0])
                if a0 == "ADD":
                    rendered = _render_tokens(act)
                    snap.add_ddl_expr(f"{source}:domain {schema}.{dname}", rendered, schema)
                    d_calls = _collect_called_routines(act) | _collect_operator_and_cast_routines(act, snap, def_sc)
                    d_rels = _collect_query_source_relations(act, snap=snap, search_path=list(active_sp))
                    if d_calls or d_rels:
                        ec, er = snap.domain_ddl_refs.setdefault((schema, dname), (set(), set()))
                        ec.update(d_calls)
                        er.update(d_rels)
                    if schema != "intake_meta" and _statement_references_intake_meta(
                        act,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                        intake_meta_opclasses=snap.intake_meta_opclasses,
                        default_schema=def_sc,
                    ):
                        snap.intake_meta_exprs.append((f"{source}:domain {schema}.{dname}", rendered))
                elif a0 == "SET" and len(act) >= 2 and _tok_upper(act[1]) == "DEFAULT":
                    def_toks = act[2:]
                    rendered = _render_tokens(def_toks)
                    snap.add_ddl_expr(f"{source}:domain {schema}.{dname}", rendered, schema)
                    d_calls = _collect_called_routines(def_toks) | _collect_operator_and_cast_routines(def_toks, snap, def_sc)
                    d_rels = _collect_query_source_relations(def_toks, snap=snap, search_path=list(active_sp))
                    if d_calls or d_rels:
                        ec, er = snap.domain_ddl_refs.setdefault((schema, dname), (set(), set()))
                        ec.update(d_calls)
                        er.update(d_rels)
                    if schema != "intake_meta" and _statement_references_intake_meta(
                        def_toks,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                        intake_meta_opclasses=snap.intake_meta_opclasses,
                        default_schema=def_sc,
                    ):
                        snap.intake_meta_exprs.append((f"{source}:domain {schema}.{dname}", rendered))
                elif a0 == "RENAME" and len(act) >= 3 and _tok_upper(act[1]) == "TO":
                    new_d = _tok_name(act[2])
                    if new_d and (schema, dname) in snap.custom_types:
                        _rename_type_in_snapshot(snap, (schema, dname), (schema, new_d))
                elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                    new_sc = _tok_name(act[2]) or ""
                    if new_sc and (schema, dname) in snap.custom_types:
                        _rename_type_in_snapshot(snap, (schema, dname), (new_sc, dname))

        elif u0 == "DROP" and len(stmt) > 2:
            kind = _tok_upper(stmt[1])
            if kind == "MATERIALIZED" and len(stmt) > 3 and _tok_upper(stmt[2]) == "VIEW":
                kind = "VIEW"
                i = 3
            elif kind == "FOREIGN" and len(stmt) > 3 and _tok_upper(stmt[2]) == "TABLE":
                kind = "TABLE"
                i = 3
            elif kind == "EVENT" and len(stmt) > 3 and _tok_upper(stmt[2]) == "TRIGGER":
                kind = "EVENT_TRIGGER"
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
            if kind == "SCHEMA":
                sc = _tok_name(stmt[i]) or ""
                if sc:
                    snap.schemas.discard(sc)
                    for mapping in (
                        snap.tables,
                        snap.views,
                        snap.custom_types,
                        snap.table_source_relations,
                        snap.table_called_routines,
                    ):
                        for key in [k for k in mapping if k[0] == sc]:
                            mapping.pop(key, None)
                    for key in [k for k in snap.triggers if k[0] == sc]:
                        snap.triggers.pop(key, None)
                    for key in [k for k in snap.rules if k[0] == sc]:
                        snap.rules.pop(key, None)
                    for key in [k for k in snap.policies if k[0] == sc]:
                        snap.policies.pop(key, None)
                    for key in [k for k in snap.table_ddl_refs if k[0] == sc]:
                        snap.table_ddl_refs.pop(key, None)
                    for key in [k for k in snap._table_of_type if k[0] == sc]:
                        snap._table_of_type.pop(key, None)
            elif kind == "TABLE":
                sc, tn, _ = _parse_qualified(stmt, i, default_schema=def_sc)
                snap.tables.pop((sc, tn), None)
                snap.table_source_relations.pop((sc, tn), None)
                snap.table_called_routines.pop((sc, tn), None)
                snap.table_ddl_refs.pop((sc, tn), None)
                snap._table_of_type.pop((sc, tn), None)
                snap._table_parents.pop((sc, tn), None)
                for key in [k for k in snap.triggers if k[0] == sc and k[1] == tn]:
                    snap.triggers.pop(key, None)
                for key in [k for k in snap.rules if k[0] == sc and k[1] == tn]:
                    snap.rules.pop(key, None)
                for key in [k for k in snap.policies if k[0] == sc and k[1] == tn]:
                    snap.policies.pop(key, None)
                snap.intake_meta_table_types = {
                    e for e in snap.intake_meta_table_types if not (e[0] == sc and e[1] == tn)
                }
                snap.foreign_keys = {
                    fk for fk in snap.foreign_keys if not (fk[0] == sc and fk[1] == tn)
                }
            elif kind == "VIEW":
                sc, vn, _ = _parse_qualified(stmt, i, default_schema=def_sc)
                snap.views.pop((sc, vn), None)
                snap.view_source_relations.pop((sc, vn), None)
                snap.view_called_routines.pop((sc, vn), None)
                snap._view_registry.pop((sc, vn), None)
                snap.view_intake_meta_refs.discard((sc, vn))
            elif kind == "EXTENSION":
                ext = _tok_name(stmt[i])
                if ext:
                    snap.extensions.discard(ext.lower())
            elif kind in ("TYPE", "DOMAIN"):
                sc, tn, _ = _parse_qualified(stmt, i, default_schema=def_sc)
                snap.custom_types.pop((sc, tn), None)
                snap.intake_meta_range_funcs = {
                    e for e in snap.intake_meta_range_funcs if not (e[0] == sc and e[1] == tn)
                }
            elif kind in ("FUNCTION", "PROCEDURE", "AGGREGATE"):
                sc, fn, after_fn = _parse_qualified(stmt, i, default_schema=def_sc)
                arg_sig, _ = _parse_func_arg_signature(stmt, after_fn)
                if arg_sig:
                    snap._func_registry.pop((sc, fn, arg_sig), None)
                    snap._func_registry.pop((sc, fn, f"agg{arg_sig}"), None)
                    snap.routines.pop((sc, fn, arg_sig), None)
                    snap.routines.pop((sc, fn, f"agg{arg_sig}"), None)
                else:
                    matching = [k for k in snap._func_registry if k[0] == sc and k[1] == fn]
                    if len(matching) <= 1:
                        for k in matching:
                            snap._func_registry.pop(k, None)
                            snap.routines.pop(k, None)
                if not any(s == sc and f == fn for (s, f, _sg) in snap.routines):
                    snap._func_return_types.pop((sc, fn), None)
                if not any(
                    bool(info.get("refs_im"))
                    for (s, f, _sg), info in snap._func_registry.items()
                    if s == sc and f == fn
                ):
                    snap.intake_meta_functions.discard((sc, fn))
                if sc == "intake_meta" and not any(
                    s == "intake_meta" and f == fn for (s, f, _sg) in snap._func_registry
                ):
                    snap.intake_meta_owned_functions.discard(fn)
            elif kind == "EVENT_TRIGGER":
                evt = _tok_name(stmt[i]) or ""
                snap.intake_meta_event_triggers.discard(evt)
            elif kind == "POLICY":
                pol = _tok_name(stmt[i]) or ""
                for idx in range(i + 1, len(stmt) - 1):
                    if _tok_upper(stmt[idx]) == "ON" and stmt[idx + 1][0] in ("ident", "qident"):
                        sc, tn, _ = _parse_qualified(stmt, idx + 1, default_schema=def_sc)
                        snap.intake_meta_policies.discard((sc, tn, pol))
                        snap.policies.pop((sc, tn, pol), None)
                        break
            elif kind == "TRIGGER":
                trg = _tok_name(stmt[i]) or ""
                for idx in range(i + 1, len(stmt) - 1):
                    if _tok_upper(stmt[idx]) == "ON" and stmt[idx + 1][0] in ("ident", "qident"):
                        sc, tn, _ = _parse_qualified(stmt, idx + 1, default_schema=def_sc)
                        snap.intake_meta_triggers.discard((sc, tn, trg))
                        snap.triggers.pop((sc, tn, trg), None)
                        break
            elif kind == "RULE":
                rname = _tok_name(stmt[i]) or ""
                for idx in range(i + 1, len(stmt) - 1):
                    if _tok_upper(stmt[idx]) == "ON" and stmt[idx + 1][0] in ("ident", "qident"):
                        sc, tn, _ = _parse_qualified(stmt, idx + 1, default_schema=def_sc)
                        snap.intake_meta_rules.discard((sc, tn, rname))
                        snap.rules.pop((sc, tn, rname), None)
                        break


def apply_sql_to_snapshot(
    sql_text: str,
    snap: SchemaSnapshot,
    *,
    source: str,
    base_source: str | None = None,
    in_do_block: bool = False,
    search_path: list[str] | None = None,
) -> None:
    """Apply DDL statements from `sql_text` onto `snap` in migration order."""
    eff_base = base_source if base_source is not None else source
    active_sp = list(search_path) if search_path is not None else ["public"]
    tokens = tokenize_sql(sql_text)
    raw_stmts = _split_statements(tokens)
    stmts: list[list[tuple[str, str]]] = []
    if in_do_block:
        allow_dyn = eff_base in ALLOWED_DYNAMIC_EXECUTE_DO_MIGRATIONS
        for rs in raw_stmts:
            stmts.extend(
                _unwrap_plpgsql_ddl(
                    rs,
                    source=source,
                    snap=snap,
                    allow_dynamic_execute=allow_dyn,
                )
            )
    else:
        stmts = raw_stmts
    _apply_statements(
        stmts,
        snap,
        source=source,
        base_source=eff_base,
        active_sp=active_sp,
    )


_PARSED_DIR_CACHE: dict[
    tuple[pathlib.Path, tuple[tuple[str, int, int], ...]],
    SchemaSnapshot,
] = {}


def parse_migrations(
    migrations_dir: pathlib.Path = MIGRATIONS_DIR,
    extra_sql: tuple[tuple[str, str], ...] = (),
) -> SchemaSnapshot:
    """Parse every numbered SQL migration in order, optionally followed by
    synthetic `(label, sql)` migration payloads for mutation self-tests.
    Caches the unfinalized baseline snapshot keyed by directory path and
    `(filename, mtime_ns, size)` so mutation self-tests avoid re-parsing all
    155+ files per subtest while staying strictly faithful to disk."""
    files = sorted(migrations_dir.glob("[0-9]*.sql"))
    cache_key = (
        migrations_dir.resolve(),
        tuple((p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in files),
    )
    base_snap = _PARSED_DIR_CACHE.get(cache_key)
    if base_snap is None:
        base_snap = SchemaSnapshot()
        for path in files:
            apply_sql_to_snapshot(
                path.read_text(encoding="utf-8"), base_snap, source=path.name
            )
        _PARSED_DIR_CACHE[cache_key] = base_snap
    snap = copy.deepcopy(base_snap)
    for label, sql_text in extra_sql:
        apply_sql_to_snapshot(sql_text, snap, source=label)
    return snap


# ── Layer 1: Zero-DB Static Migration & DDL Guard ─────────────────────────────

class NoPersonLocationInMigrations(unittest.TestCase):
    """Static DDL guard over every SQL file in `db/migrations/*.sql` (zero-DB,
    runs automatically in `road/check-fast`)."""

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
        self.assertNotIn(
            "gen_random_uuid",
            self.snapshot.tables[("spine", "emergency_handoffs")],
        )

    def test_no_spatial_geometric_or_network_types_or_extensions(self) -> None:
        """Invariant A: no spatial/geometric/network-address types, ranges,
        domains, or extensions anywhere in `db/migrations/*.sql`."""
        bad = [v for v in audit_schema(self.snapshot) if v.startswith("[A-")]
        self.assertEqual(
            bad, [],
            "spatial, geometric, or network-tracking types/extensions landed "
            f"in migrations: {bad}",
        )

    def test_no_person_location_or_tracking_names_in_migrations(self) -> None:
        """Invariant B: no GPS, GIS, coordinate, IP, HTTP-forwarding,
        MAC-address, RFID/NFC, badge-swipe, presence, or person-location
        names in tables, views, columns, custom types, or DDL JSONB clauses."""
        bad = [v for v in audit_schema(self.snapshot) if v.startswith("[B-")]
        self.assertEqual(
            bad, [],
            "person-location or device-tracking names landed in migrations: "
            f"{bad}",
        )

    def test_person_and_place_tables_remain_strictly_separated(self) -> None:
        """Invariant C: no table, view, or composite type combines person
        identity with campus-place columns outside the pinned 3-table
        structural allowlist."""
        bad = [v for v in audit_schema(self.snapshot) if v.startswith("[C-")]
        self.assertEqual(
            bad, [],
            "person-identifying and campus-place columns co-occur outside the "
            f"audited structural allowlist: {bad}",
        )

    def test_no_view_or_function_crosses_the_intake_meta_sequestration_wall(self) -> None:
        """Invariant D: no view, materialized view, trigger, rule, DDL
        expression, aggregate, or non-`intake_meta` routine references
        `intake_meta.*`."""
        bad = [v for v in audit_schema(self.snapshot) if v.startswith("[D-")]
        self.assertEqual(
            bad, [],
            "a view, routine, trigger, rule, or expression crosses the "
            f"`intake_meta` sequestration boundary: {bad}",
        )

    def test_full_audit_has_zero_violations_across_all_migrations(self) -> None:
        """Unfiltered audit_schema over all landed migrations must be empty."""
        self.assertEqual(
            audit_schema(self.snapshot), [],
            "landed migrations violate the no-person-location schema guard",
        )


# ── Layer 1 Self-Tests: Mutation proofs (zero-DB) ─────────────────────────────

class NoPersonLocationSelfTest(unittest.TestCase):
    """Mutation proofs that every invariant actually bites on planted
    migrations (including all attacker findings 1–8) and does not false-fire
    on lawful changes or comments."""

    def _audit_with_planted(self, sql: str) -> list[str]:
        snap = parse_migrations(
            MIGRATIONS_DIR, extra_sql=(("9999_planted.sql", sql),)
        )
        return audit_schema(snap)

    def test_catches_latitude_added_to_memberships(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.memberships ADD COLUMN latitude double precision;"
        )
        self.assertTrue(any("[B-col-name]" in h and "latitude" in h for h in hits), hits)

    def test_catches_member_locations_table(self) -> None:
        hits = self._audit_with_planted(
            "CREATE TABLE spine.member_locations (member_ref text, node_id text);"
        )
        self.assertTrue(any("[B-table-name]" in h and "member_locations" in h for h in hits), hits)
        self.assertTrue(any("[C-person-place]" in h and "member_locations" in h for h in hits), hits)

    def test_catches_gps_coords_point_on_reports(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD COLUMN gps_coords point;"
        )
        self.assertTrue(any("[A-col-type]" in h and "point" in h for h in hits), hits)
        self.assertTrue(any("[B-col-name]" in h and "gps_coords" in h for h in hits), hits)

    def test_catches_create_extension_postgis(self) -> None:
        hits = self._audit_with_planted("CREATE EXTENSION postgis;")
        self.assertTrue(any("[A-extension]" in h and "postgis" in h for h in hits), hits)

    def test_catches_quoted_lowercase_alter_last_seen_location(self) -> None:
        hits = self._audit_with_planted(
            'alter table "spine"."operators" add column "Last_Seen_Location" text;'
        )
        self.assertTrue(any("[B-col-name]" in h and "Last_Seen_Location" in h for h in hits), hits)

    def test_catches_client_ip_inet_on_memberships(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.memberships ADD COLUMN client_ip inet;"
        )
        self.assertTrue(any("[A-col-type]" in h and "inet" in h for h in hits), hits)
        self.assertTrue(any("[B-col-name]" in h and "client_ip" in h for h in hits), hits)

    def test_catches_location_node_id_on_memberships(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.memberships ADD COLUMN location_node_id text;"
        )
        self.assertTrue(any("[B-col-name]" in h and "location_node_id" in h for h in hits), hits)
        self.assertTrue(any("[C-person-place]" in h and "location_node_id" in h for h in hits), hits)

    def test_catches_non_gps_place_column_added_to_allowlisted_table(self) -> None:
        hits = self._audit_with_planted(
            "ALTER TABLE spine.memberships ADD COLUMN building_id text;"
        )
        self.assertTrue(any("[C-person-place]" in h and "building_id" in h for h in hits), hits)

    def test_catches_non_gps_person_plus_place_table(self) -> None:
        hits = self._audit_with_planted(
            "CREATE TABLE spine.resident_rooms (member_ref text, room_number text);"
        )
        self.assertTrue(any("[C-person-place]" in h and "resident_rooms" in h for h in hits), hits)

    def test_finding1_catches_single_col_person_place_and_person_named_table(self) -> None:
        single_hits = self._audit_with_planted(
            "ALTER TABLE spine.cards ADD COLUMN person_room text;"
        )
        self.assertTrue(
            any("[C-person-place-col]" in h and "person_room" in h for h in single_hits),
            single_hits,
        )
        table_hits = self._audit_with_planted(
            "CREATE TABLE spine.students (id uuid PRIMARY KEY, building_id text, room_number text);"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "students" in h for h in table_hits),
            table_hits,
        )

    def test_finding2_catches_composite_person_place_and_range_subtype(self) -> None:
        comp_hits = self._audit_with_planted(
            "CREATE TYPE spine.roster_spot AS (member_ref text, room_number text);"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "roster_spot" in h for h in comp_hits),
            comp_hits,
        )
        range_hits = self._audit_with_planted(
            "CREATE TYPE spine.net_span AS RANGE (SUBTYPE = inet);"
        )
        self.assertTrue(
            any("[A-range]" in h and "inet" in h for h in range_hits),
            range_hits,
        )

    def test_finding4_catches_intake_meta_function_and_view_wrapping_function(self) -> None:
        hits = self._audit_with_planted(
            "CREATE FUNCTION spine.peek_meta() RETURNS SETOF intake_meta.report_meta "
            "LANGUAGE sql AS $$ SELECT * FROM intake_meta.report_meta "
            "WHERE tenant_id = spine.current_tenant() $$;\n"
            "CREATE VIEW spine.v_peek AS SELECT * FROM spine.peek_meta();"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "peek_meta" in h for h in hits), hits)
        self.assertTrue(any("[D-intake-meta-view]" in h and "v_peek" in h for h in hits), hits)

        sp_fn_hits = self._audit_with_planted(
            "CREATE FUNCTION spine.sneaky_meta() RETURNS jsonb "
            "LANGUAGE sql SET search_path = intake_meta, public AS $$ "
            "SELECT device_meta FROM report_meta WHERE tenant_id = spine.current_tenant() LIMIT 1 $$;"
        )
        self.assertTrue(
            any("[D-intake-meta-func]" in h and "sneaky_meta" in h for h in sp_fn_hits),
            sp_fn_hits,
        )

        zero_col_hits = self._audit_with_planted(
            "CREATE TABLE spine.member_locations ();"
        )
        self.assertTrue(
            any("[B-table-name]" in h and "member_locations" in h for h in zero_col_hits),
            zero_col_hits,
        )

        select_into_hits = self._audit_with_planted(
            "SELECT member_ref, entity_ref INTO spine.copied_map "
            "FROM spine.memberships WHERE tenant_id = spine.current_tenant();"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "copied_map" in h for h in select_into_hits),
            select_into_hits,
        )

    def test_finding5_catches_advanced_jsonb_operators_nested_calls_and_dollar_quotes(self) -> None:
        cases = (
            (
                "array_exists_any",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_arr "
                "CHECK (provenance ?| ARRAY['latitude'::text, 'longitude'::text]);",
                "latitude",
            ),
            (
                "path_extract_op",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_path "
                "CHECK (provenance #>> '{gps,latitude}' IS NOT NULL);",
                "latitude",
            ),
            (
                "nested_build_object",
                "ALTER TABLE spine.reports ADD COLUMN extra jsonb DEFAULT "
                "jsonb_build_object('outer', jsonb_build_object('gps_coords', 'x'));",
                "gps_coords",
            ),
            (
                "extract_path_fn",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_fn "
                "CHECK (jsonb_extract_path_text(provenance, 'client_ip') IS NOT NULL);",
                "client_ip",
            ),
            (
                "dollar_quoted_json",
                "ALTER TABLE spine.reports ADD COLUMN extra jsonb "
                "DEFAULT $j${\"latitude\": 1.0}$j$::jsonb;",
                "latitude",
            ),
        )
        for label, sql, expected in cases:
            with self.subTest(case=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any("[B-jsonb-ddl]" in h and expected in h for h in hits),
                    f"{label}: expected {expected!r} in {hits}",
                )

    def test_finding6_catches_inherits_of_type_cte_view_alters_search_path_and_arrays(self) -> None:
        # INHERITS
        inh_hits = self._audit_with_planted(
            "CREATE TABLE spine.child_members (room_number text) INHERITS (spine.memberships);"
        )
        self.assertTrue(any("[C-person-place]" in h and "child_members" in h for h in inh_hits), inh_hits)

        # OF <composite_type>
        of_hits = self._audit_with_planted(
            "CREATE TYPE spine.person_t AS (member_ref text, office_number text);\n"
            "CREATE TABLE spine.typed_roster OF spine.person_t;"
        )
        self.assertTrue(any("[C-person-place]" in h and "typed_roster" in h for h in of_hits), of_hits)

        # CTE view with `*` expansion
        cte_hits = self._audit_with_planted(
            "CREATE VIEW spine.cte_map AS "
            "WITH m AS (SELECT member_ref, entity_ref FROM spine.memberships "
            "           WHERE tenant_id = spine.current_tenant()) "
            "SELECT * FROM m;"
        )
        self.assertTrue(any("[C-person-place]" in h and "cte_map" in h for h in cte_hits), cte_hits)

        # ALTER VIEW / ALTER TYPE / ALTER DOMAIN
        av_hits = self._audit_with_planted(
            "ALTER VIEW console.queue RENAME COLUMN base TO last_seen_location;"
        )
        self.assertTrue(any("[B-col-name]" in h and "last_seen_location" in h for h in av_hits), av_hits)

        at_hits = self._audit_with_planted(
            "CREATE TYPE spine.box_row AS (label text);\n"
            "ALTER TYPE spine.box_row ADD ATTRIBUTE gps_fix point;"
        )
        self.assertTrue(any("[A-composite]" in h for h in at_hits), at_hits)

        ad_hits = self._audit_with_planted(
            "CREATE DOMAIN spine.meta_blob AS jsonb;\n"
            "ALTER DOMAIN spine.meta_blob ADD CHECK (VALUE ? 'latitude');"
        )
        self.assertTrue(any("[B-jsonb-ddl]" in h and "latitude" in h for h in ad_hits), ad_hits)

        # SET search_path + unqualified CREATE TABLE
        sp_hits = self._audit_with_planted(
            "SET search_path TO spine, public;\n"
            "CREATE TABLE resident_offices (member_ref text, office_id text);"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "spine.resident_offices" in h for h in sp_hits),
            sp_hits,
        )

        # Bounded array dimensions & ARRAY keyword
        for col_type in ("point[3]", "inet ARRAY", "pg_catalog.point ARRAY[2]"):
            with self.subTest(col_type=col_type):
                arr_hits = self._audit_with_planted(
                    f"ALTER TABLE spine.cards ADD COLUMN probe_val {col_type};"
                )
                self.assertTrue(any("[A-col-type]" in h for h in arr_hits), arr_hits)

        # DO $$ block with CREATE OR REPLACE VIEW / CREATE UNLOGGED TABLE (no regex pre-filter)
        do_view_hits = self._audit_with_planted(
            "DO $$ BEGIN "
            "CREATE UNLOGGED TABLE spine.ping_drop (member_ref text, office_id text); "
            "END $$;"
        )
        self.assertTrue(any("[C-person-place]" in h and "ping_drop" in h for h in do_view_hits), do_view_hits)

    def test_finding7_catches_expanded_http_rfid_gis_and_office_tokens(self) -> None:
        for col_name in (
            "remote_addr",
            "x_forwarded_for",
            "rfid_tag",
            "nfc_uid",
            "badge_reader",
            "ap_mac",
            "geom",
            "wkt",
            "srid",
            "wgs84",
            "easting",
            "gpx",
            "h3_cell",
            "plus_code",
            "home_address",
        ):
            with self.subTest(col=col_name):
                hits = self._audit_with_planted(
                    f"ALTER TABLE spine.cards ADD COLUMN {col_name} text;"
                )
                self.assertTrue(any("[B-col-name]" in h for h in hits), f"{col_name}: {hits}")

        # Person-ID new suffix (`member_uuid`) + new place noun (`office_id`, `lab_id`)
        co_hits = self._audit_with_planted(
            "CREATE TABLE spine.assignments_v2 (member_uuid uuid, lab_id text);"
        )
        self.assertTrue(any("[C-person-place]" in h for h in co_hits), co_hits)

    def test_catches_inline_comments_omitted_column_keyword_and_camel_case(self) -> None:
        hits = self._audit_with_planted(
            'ALTER TABLE /* comment */ spine.operators '
            'ADD /* omitted COLUMN keyword */ "clientIp" text;'
        )
        self.assertTrue(any("[B-col-name]" in h and "clientIp" in h for h in hits), hits)

    def test_catches_rename_and_retype_attacks(self) -> None:
        rename_hits = self._audit_with_planted(
            "ALTER TABLE spine.reports RENAME COLUMN content_text TO current_node;"
        )
        self.assertTrue(any("current_node" in h for h in rename_hits), rename_hits)
        retype_hits = self._audit_with_planted(
            "ALTER TABLE spine.reports ALTER COLUMN content_text TYPE pg_catalog.point;"
        )
        self.assertTrue(any("[A-col-type]" in h and "point" in h for h in retype_hits), retype_hits)

    def test_catches_custom_composite_type_and_domain(self) -> None:
        type_hits = self._audit_with_planted(
            "CREATE TYPE spine.reading AS (lat double precision, lon double precision);"
        )
        self.assertTrue(any("[B-composite-attr]" in h for h in type_hits), type_hits)
        dom_hits = self._audit_with_planted(
            "CREATE DOMAIN spine.pin AS public.point;"
        )
        self.assertTrue(any("[A-domain]" in h for h in dom_hits), dom_hits)

    def test_catches_view_breaking_intake_meta_sequestration_and_device_meta_leak(self) -> None:
        view_hits = self._audit_with_planted(
            "CREATE VIEW spine.dedup_dashboard AS "
            "SELECT * FROM intake_meta.report_meta "
            "WHERE tenant_id = spine.current_tenant();"
        )
        self.assertTrue(any("[D-intake-meta-view]" in h for h in view_hits), view_hits)
        leak_hits = self._audit_with_planted(
            "ALTER TABLE spine.operators ADD COLUMN device_meta jsonb;"
        )
        self.assertTrue(any("[B-device-meta]" in h for h in leak_hits), leak_hits)

    def test_catches_ddl_inside_do_block_and_new_schema(self) -> None:
        do_hits = self._audit_with_planted(
            "DO $$ BEGIN "
            "ALTER TABLE spine.memberships ADD COLUMN latitude double precision; "
            "END $$;"
        )
        self.assertTrue(any("[B-col-name]" in h and "latitude" in h for h in do_hits), do_hits)
        exec_hits = self._audit_with_planted(
            "DO $$ BEGIN IF true THEN "
            "EXECUTE 'ALTER TABLE spine.memberships ADD COLUMN client_ip inet'; "
            "END IF; END $$;"
        )
        self.assertTrue(any("[A-col-type]" in h and "inet" in h for h in exec_hits), exec_hits)
        schema_hits = self._audit_with_planted(
            "CREATE SCHEMA telemetry_drop; "
            "CREATE TABLE telemetry_drop.pings (member_ref text, lat double precision);"
        )
        self.assertTrue(any("lat" in h for h in schema_hits), schema_hits)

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

    def test_r2_findings_2_to_5_regression(self) -> None:
        """Regression tests for Round-2 attacker findings 2, 3, 4, and 5."""
        # R2-FINDING-2: PL/pgSQL string-variable `EXECUTE q` referencing intake_meta
        r2_f2 = self._audit_with_planted(
            "CREATE FUNCTION spine.var_peek() RETURNS TABLE (device_meta jsonb) "
            "LANGUAGE plpgsql AS $$ "
            "DECLARE q text := 'SELECT device_meta FROM intake_meta.report_meta "
            "WHERE tenant_id = spine.current_tenant()'; "
            "BEGIN RETURN QUERY EXECUTE q; END $$;"
        )
        self.assertTrue(
            any("[D-intake-meta-func]" in h and "var_peek" in h for h in r2_f2),
            r2_f2,
        )

        # R2-FINDING-3: JSONPath operators (`@?`/`@@`) and all 5 JSONPath functions
        for label, expr in (
            ("op_at_q", "provenance @? '$.gps.latitude'"),
            ("op_at_at", "provenance @@ '$.client_ip == \"0.0.0.0\"'"),
            ("fn_exists", "jsonb_path_exists(provenance, '$.gps.latitude')"),
            ("fn_match", "jsonb_path_match(provenance, '$.\"Last_Seen_Location\" != null')"),
            ("fn_query", "jsonb_path_query(provenance, '$.gps_coords') IS NOT NULL"),
            ("fn_query_arr", "jsonb_path_query_array(provenance, '$.longitude') IS NOT NULL"),
            ("fn_query_first", "jsonb_path_query_first(provenance, '$.rssi') IS NOT NULL"),
        ):
            with self.subTest(jsonpath=label):
                hits = self._audit_with_planted(
                    f"ALTER TABLE spine.reports ADD CONSTRAINT c_{label} CHECK ({expr});"
                )
                self.assertTrue(
                    any("[B-jsonb-ddl]" in h for h in hits),
                    f"{label}: expected [B-jsonb-ddl], got {hits}",
                )

        # R2-FINDING-4a: schema-qualified star `spine.memberships.*`
        star_hits = self._audit_with_planted(
            "CREATE VIEW spine.v_star AS "
            "SELECT spine.memberships.* FROM spine.memberships "
            "WHERE tenant_id = spine.current_tenant();"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "v_star" in h for h in star_hits),
            star_hits,
        )

        # R2-FINDING-4b: `CREATE VIEW ... AS TABLE <rel>` shorthand
        tbl_hits = self._audit_with_planted(
            "CREATE VIEW spine.v_tbl AS TABLE spine.memberships;"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "v_tbl" in h for h in tbl_hits),
            tbl_hits,
        )

        # R2-FINDING-4c: `intake_meta`-schema function called via search_path from a spine view
        owned_hits = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.peek() RETURNS SETOF intake_meta.report_meta "
            "LANGUAGE sql AS $$ SELECT * FROM intake_meta.report_meta "
            "WHERE tenant_id = spine.current_tenant() $$;\n"
            "SET search_path TO intake_meta, spine, public;\n"
            "CREATE VIEW spine.v_sp_peek AS SELECT * FROM peek();"
        )
        self.assertTrue(
            any("[D-intake-meta-view]" in h and "v_sp_peek" in h for h in owned_hits),
            owned_hits,
        )

        # R2-FINDING-5: `rssi` forbidden token
        rssi_hits = self._audit_with_planted(
            "ALTER TABLE spine.cards ADD COLUMN rssi integer;"
        )
        self.assertTrue(
            any("[B-col-name]" in h and "rssi" in h for h in rssi_hits),
            rssi_hits,
        )

    def test_p0_1_intake_meta_sequestration_all_five_ddl_surfaces(self) -> None:
        """Side-Kick R1 [P0-1]: BEGIN ATOMIC, CREATE AGGREGATE, CREATE TRIGGER,
        CREATE RULE, and column DEFAULT/GENERATED referencing intake_meta."""
        # 1a. PG14+ BEGIN ATOMIC multi-statement SQL function
        atomic_hits = self._audit_with_planted(
            "CREATE FUNCTION spine.peek_atomic() RETURNS jsonb LANGUAGE sql "
            "BEGIN ATOMIC "
            "SELECT 1; "
            "SELECT device_meta FROM intake_meta.report_meta "
            "WHERE tenant_id = spine.current_tenant() LIMIT 1; "
            "END;"
        )
        self.assertTrue(
            any("[D-intake-meta-func]" in h and "peek_atomic" in h for h in atomic_hits),
            atomic_hits,
        )

        # 1b. CREATE AGGREGATE referencing intake_meta function / STYPE
        agg_hits = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.acc(jsonb, jsonb) RETURNS jsonb "
            "LANGUAGE sql AS $$ SELECT $2 $$;\n"
            "CREATE AGGREGATE spine.meta_agg(jsonb) ("
            "SFUNC = intake_meta.acc, STYPE = jsonb);"
        )
        self.assertTrue(
            any("[D-intake-meta-func]" in h and "meta_agg" in h for h in agg_hits),
            agg_hits,
        )

        # 1c. CREATE TRIGGER ON intake_meta.*
        trg_hits = self._audit_with_planted(
            "CREATE FUNCTION spine.copy_out() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN RETURN NEW; END $$;\n"
            "CREATE TRIGGER exfil_meta AFTER INSERT ON intake_meta.report_meta "
            "FOR EACH ROW EXECUTE FUNCTION spine.copy_out();"
        )
        self.assertTrue(
            any("[D-intake-meta-trigger]" in h and "exfil_meta" in h for h in trg_hits),
            trg_hits,
        )

        # 1d. CREATE RULE TO intake_meta.*
        rule_hits = self._audit_with_planted(
            "CREATE OR REPLACE RULE exfil_rule AS ON INSERT TO intake_meta.report_meta "
            "DO ALSO NOTHING;"
        )
        self.assertTrue(
            any("[D-intake-meta-rule]" in h and "exfil_rule" in h for h in rule_hits),
            rule_hits,
        )

        # 1e. Column DEFAULT and GENERATED calling intake_meta.*
        def_hits = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.last_meta() RETURNS jsonb LANGUAGE sql "
            "AS $$ SELECT '{}'::jsonb $$;\n"
            "ALTER TABLE spine.reports ADD COLUMN leaked jsonb DEFAULT intake_meta.last_meta();"
        )
        self.assertTrue(
            any("[D-intake-meta-expr]" in h and "leaked" in h for h in def_hits),
            def_hits,
        )
        gen_hits = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.tag_meta(uuid) RETURNS text LANGUAGE sql IMMUTABLE "
            "AS $$ SELECT 'x' $$;\n"
            "ALTER TABLE spine.reports ADD COLUMN gen_leak text "
            "GENERATED ALWAYS AS (intake_meta.tag_meta(report_id)) STORED;"
        )
        self.assertTrue(
            any("[D-intake-meta-expr]" in h and "gen_leak" in h for h in gen_hits),
            gen_hits,
        )

    def test_p0_2_composite_rowtypes_bare_person_nouns_and_fk_suffixes(self) -> None:
        """Side-Kick R1 [P0-2]: composite & table row-type columns carrying
        place fields on person tables, bare person role nouns, and FK suffixes."""
        # Composite type carrying place fields added to person table
        comp_col_hits = self._audit_with_planted(
            "CREATE TYPE spine.spot_info AS (building_id text, room_number text);\n"
            "ALTER TABLE spine.operators ADD COLUMN spot spine.spot_info;"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "operators" in h for h in comp_col_hits),
            comp_col_hits,
        )

        # Implicit table row-type carrying place fields added to person table
        row_col_hits = self._audit_with_planted(
            "ALTER TABLE spine.operators ADD COLUMN spot spine.graph_nodes;"
        )
        self.assertTrue(
            any("[C-person-place]" in h and "operators" in h for h in row_col_hits),
            row_col_hits,
        )

        # Bare person role nouns + place column
        for noun in (
            "student", "actor", "member", "operator", "reporter",
            "user", "person", "victim", "witness", "responder", "staff",
        ):
            with self.subTest(bare_person=noun):
                hits = self._audit_with_planted(
                    f'CREATE TABLE spine.t_{noun} ("{noun}" text, room_id text);'
                )
                self.assertTrue(
                    any("[C-person-place]" in h for h in hits),
                    f"bare person noun {noun!r}: {hits}",
                )

        # Common FK suffixes + place column
        for col in (
            "student_fk", "member_identifier", "actor_key",
            "victim_uuid", "responder_handle", "staff_code",
        ):
            with self.subTest(person_fk=col):
                hits = self._audit_with_planted(
                    f"CREATE TABLE spine.t_{col} ({col} text, building_id text);"
                )
                self.assertTrue(
                    any("[C-person-place]" in h for h in hits),
                    f"person FK column {col!r}: {hits}",
                )

    def test_p0_3_jsonb_ddl_six_surfaces(self) -> None:
        """Side-Kick R1 [P0-3]: JSONB subscripting, array JSON literal DEFAULT,
        PG17/18 SQL/JSON, jsonb_object / _tz / set_lax / paren keys, views &
        matviews, expression/partial indexes, and EXCLUDE constraints."""
        cases = (
            (
                "jsonb_subscript",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_sub "
                "CHECK (provenance['latitude'] IS NOT NULL);",
                "latitude",
            ),
            (
                "json_array_literal_default",
                "ALTER TABLE spine.reports ADD COLUMN hist jsonb "
                "DEFAULT '[{\"latitude\": 0.0, \"longitude\": 0.0}]'::jsonb;",
                "latitude",
            ),
            (
                "sqljson_object_colon",
                "ALTER TABLE spine.reports ADD COLUMN meta2 jsonb "
                "DEFAULT JSON_OBJECT('latitude': 0.0);",
                "latitude",
            ),
            (
                "sqljson_exists",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_je "
                "CHECK (JSON_EXISTS(provenance, '$.gps.latitude'));",
                "latitude",
            ),
            (
                "sqljson_value",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_jv "
                "CHECK (JSON_VALUE(provenance, '$.client_ip') IS NOT NULL);",
                "client_ip",
            ),
            (
                "sqljson_query",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_jq "
                "CHECK (JSON_QUERY(provenance, '$.coords') IS NOT NULL);",
                "coords",
            ),
            (
                "sqljson_table_in_view",
                "CREATE VIEW spine.v_jt AS SELECT r.card_id, jt.val "
                "FROM spine.reports r, "
                "JSON_TABLE(r.provenance, '$.gps' COLUMNS (val double precision PATH '$.latitude')) jt "
                "WHERE r.tenant_id = spine.current_tenant();",
                "latitude",
            ),
            (
                "jsonb_object_array",
                "ALTER TABLE spine.reports ADD COLUMN meta3 jsonb "
                "DEFAULT jsonb_object(ARRAY['latitude', '0']);",
                "latitude",
            ),
            (
                "jsonb_path_exists_tz",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_tz "
                "CHECK (jsonb_path_exists_tz(provenance, '$.gps.latitude'));",
                "latitude",
            ),
            (
                "jsonb_set_lax",
                "ALTER TABLE spine.reports ADD COLUMN meta4 jsonb "
                "DEFAULT jsonb_set_lax('{}'::jsonb, ARRAY['longitude'], '0'::jsonb);",
                "longitude",
            ),
            (
                "parenthesized_cast_key",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_paren "
                "CHECK (jsonb_exists(provenance, ('longitude'::text)));",
                "longitude",
            ),
            (
                "view_innocuous_alias_jsonb",
                "CREATE VIEW spine.v_metric AS "
                "SELECT card_id, provenance->>'latitude' AS metric_a "
                "FROM spine.reports WHERE tenant_id = spine.current_tenant();",
                "latitude",
            ),
            (
                "matview_innocuous_alias_jsonb",
                "CREATE MATERIALIZED VIEW spine.mv_metric AS "
                "SELECT card_id, provenance['longitude'] AS metric_b "
                "FROM spine.reports WHERE tenant_id = spine.current_tenant();",
                "longitude",
            ),
            (
                "expression_index",
                "CREATE INDEX idx_expr_lat ON spine.reports ((provenance->>'latitude'));",
                "latitude",
            ),
            (
                "partial_index",
                "CREATE UNIQUE INDEX idx_part_ip ON spine.reports (card_id) "
                "WHERE provenance ? 'client_ip';",
                "client_ip",
            ),
            (
                "exclude_constraint",
                "ALTER TABLE spine.reports ADD CONSTRAINT ex_lat "
                "EXCLUDE USING btree ((provenance->>'latitude') WITH =);",
                "latitude",
            ),
        )
        for label, sql, expected in cases:
            with self.subTest(surface=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any("[B-jsonb-ddl]" in h and expected in h for h in hits),
                    f"{label}: expected [B-jsonb-ddl] with {expected!r}, got {hits}",
                )

    def test_p1_1_all_nine_lexer_parser_bypasses(self) -> None:
        """Side-Kick R1 [P1-1]: all 9 static SQL lexer/parser bypasses (1a)-(1i)."""
        # (1a) Unicode escaped identifier with default and custom UESCAPE + comment
        u1 = self._audit_with_planted(
            'ALTER TABLE spine.cards ADD COLUMN U&"lat\\0069tude" double precision;'
        )
        self.assertTrue(any("[B-col-name]" in h and "latitude" in h for h in u1), u1)
        u2 = self._audit_with_planted(
            "ALTER TABLE spine.cards ADD COLUMN "
            'U&"lat#0069tude" /* comment before UESCAPE */ UESCAPE \'#\' double precision;'
        )
        self.assertTrue(any("[B-col-name]" in h and "latitude" in h for h in u2), u2)

        # (1b) Escape string E'...' including multiline continuation
        e1 = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD CONSTRAINT c_e1 "
            "CHECK (provenance ? E'l\\x61titude');"
        )
        self.assertTrue(any("[B-jsonb-ddl]" in h and "latitude" in h for h in e1), e1)
        e2 = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD CONSTRAINT c_e2 "
            "CHECK (provenance ? E'l\\x61'\n't\\x69tude');"
        )
        self.assertTrue(any("[B-jsonb-ddl]" in h and "latitude" in h for h in e2), e2)

        # (1c) ISO SQL adjacent multi-line string literal continuation
        ml = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD CONSTRAINT c_ml "
            "CHECK (provenance ? 'l'\n-- comment\n'atitude');"
        )
        self.assertTrue(any("[B-jsonb-ddl]" in h and "latitude" in h for h in ml), ml)

        # (1d) Inline CREATE TABLE / CREATE VIEW inside CREATE SCHEMA
        cs = self._audit_with_planted(
            "CREATE SCHEMA analytics "
            "CREATE TABLE pings (member_ref text, room_id text) "
            "CREATE VIEW v_pings AS SELECT * FROM pings;"
        )
        self.assertTrue(any("[C-person-place]" in h and "analytics.pings" in h for h in cs), cs)
        self.assertTrue(any("[C-person-place]" in h and "analytics.v_pings" in h for h in cs), cs)

        # (1e) CREATE FOREIGN TABLE
        ft = self._audit_with_planted(
            "CREATE FOREIGN TABLE spine.ext_roster (member_ref text, room_id text) "
            "SERVER remote_srv;"
        )
        self.assertTrue(any("[C-person-place]" in h and "ext_roster" in h for h in ft), ft)

        # (1f) CTAS with USING heap and WITH (...) before AS
        ctas1 = self._audit_with_planted(
            "CREATE TABLE spine.copy_using USING heap AS "
            "SELECT member_ref, entity_ref FROM spine.memberships "
            "WHERE tenant_id = spine.current_tenant();"
        )
        self.assertTrue(any("[C-person-place]" in h and "copy_using" in h for h in ctas1), ctas1)
        ctas2 = self._audit_with_planted(
            "CREATE TABLE spine.copy_with WITH (fillfactor = 80) AS "
            "SELECT member_ref, entity_ref FROM spine.memberships "
            "WHERE tenant_id = spine.current_tenant();"
        )
        self.assertTrue(any("[C-person-place]" in h and "copy_with" in h for h in ctas2), ctas2)

        # (1g) Subquery column/expression propagation in CREATE VIEW
        sub_v = self._audit_with_planted(
            "CREATE VIEW spine.v_sub AS SELECT * FROM ("
            "SELECT member_ref, entity_ref FROM spine.memberships "
            "WHERE tenant_id = spine.current_tenant()"
            ") sub;"
        )
        self.assertTrue(any("[C-person-place]" in h and "v_sub" in h for h in sub_v), sub_v)

        # (1h) Materialized view / CTAS projecting typed casts
        mv_cast = self._audit_with_planted(
            "CREATE MATERIALIZED VIEW spine.mv_casts AS "
            "SELECT '(0,0)'::point AS pt, '127.0.0.1'::inet AS src;"
        )
        self.assertTrue(any("[A-col-type]" in h and "point" in h for h in mv_cast), mv_cast)
        self.assertTrue(any("[A-col-type]" in h and "inet" in h for h in mv_cast), mv_cast)

        # (1i) DO $$ with parenthesized EXECUTE ('...') AND dynamic EXECUTE q
        do_paren = self._audit_with_planted(
            "DO $$ BEGIN EXECUTE ('ALTER TABLE spine.memberships ADD COLUMN latitude double precision'); END $$;"
        )
        self.assertTrue(any("[B-col-name]" in h and "latitude" in h for h in do_paren), do_paren)
        do_var = self._audit_with_planted(
            "DO $$ DECLARE q text := 'ALTER TABLE spine.memberships ADD COLUMN latitude double precision'; "
            "BEGIN EXECUTE q; END $$;"
        )
        self.assertTrue(any("[B-dynamic-execute]" in h for h in do_var), do_var)

    def test_p1_2_compound_tokens_trailing_digits_and_schema_names(self) -> None:
        """Side-Kick R1 [P1-2]: unseparated compounds, trailing digits, and schema names."""
        for col in (
            "latlng", "latlon", "ipaddress", "macaddress", "clientip",
            "geopoint", "geolocation", "userlocation", "personlocation",
            "devicelocation", "homeaddress", "streetaddress", "gpscoord",
            "gpscoords", "latitude1", "longitude1", "gps1", "ip1",
        ):
            with self.subTest(col=col):
                hits = self._audit_with_planted(
                    f"ALTER TABLE spine.cards ADD COLUMN {col} text;"
                )
                self.assertTrue(
                    any("[B-col-name]" in h for h in hits),
                    f"missed {col!r}: {hits}",
                )

        # Forbidden schema name
        sc_hits = self._audit_with_planted(
            "CREATE SCHEMA member_locations;\n"
            "CREATE TABLE member_locations.entries (id uuid);"
        )
        self.assertTrue(
            any("[B-schema-name]" in h and "member_locations" in h for h in sc_hits),
            sc_hits,
        )

    def test_attacker_r2_s2_findings_1_to_3(self) -> None:
        """Attacker R2 S2-FINDING-1 (trigger WHEN clause), S2-FINDING-2 (nested
        DO blocks), and S2-FINDING-3 (5 compound/dimension tokens)."""
        # S2-FINDING-1a: CREATE TRIGGER ... WHEN (intake_meta.chk(...))
        trg_im_hits = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.chk(uuid) RETURNS boolean LANGUAGE sql "
            "AS $$ SELECT true $$;\n"
            "CREATE FUNCTION spine.noop_trg() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN RETURN NEW; END $$;\n"
            "CREATE TRIGGER sneaky_when BEFORE INSERT ON spine.reports "
            "FOR EACH ROW WHEN (intake_meta.chk(NEW.report_id)) "
            "EXECUTE FUNCTION spine.noop_trg();"
        )
        self.assertTrue(
            any("[D-intake-meta-trigger]" in h and "sneaky_when" in h for h in trg_im_hits),
            trg_im_hits,
        )

        # S2-FINDING-1b: CREATE TRIGGER ... WHEN (NEW.provenance->>'latitude' IS NOT NULL)
        trg_json_hits = self._audit_with_planted(
            "CREATE FUNCTION spine.noop_trg() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN RETURN NEW; END $$;\n"
            "CREATE TRIGGER sneaky_json BEFORE INSERT ON spine.reports "
            "FOR EACH ROW WHEN (NEW.provenance->>'latitude' IS NOT NULL) "
            "EXECUTE FUNCTION spine.noop_trg();"
        )
        self.assertTrue(
            any("[B-jsonb-ddl]" in h and "latitude" in h for h in trg_json_hits),
            trg_json_hits,
        )

        # S2-FINDING-2: Nested DO blocks (direct and inside IF ... THEN)
        nested_do_1 = self._audit_with_planted(
            "DO $$ BEGIN DO $in$ BEGIN "
            "ALTER TABLE spine.cards ADD COLUMN latitude float8; "
            "END $in$; END $$;"
        )
        self.assertTrue(
            any("[B-col-name]" in h and "latitude" in h for h in nested_do_1),
            nested_do_1,
        )
        nested_do_2 = self._audit_with_planted(
            "DO $$ BEGIN IF true THEN DO $in$ BEGIN "
            "ALTER TABLE spine.cards ADD COLUMN latitude float8; "
            "END $in$; END IF; END $$;"
        )
        self.assertTrue(
            any("[B-col-name]" in h and "latitude" in h for h in nested_do_2),
            nested_do_2,
        )

        # S2-FINDING-3: 5 compound / dimension tokens
        for col in ("homelocation", "badgetap", "dooraccess", "coord2d", "coord3d"):
            with self.subTest(col=col):
                hits = self._audit_with_planted(
                    f"ALTER TABLE spine.cards ADD COLUMN {col} text;"
                )
                self.assertTrue(
                    any("[B-col-name]" in h for h in hits),
                    f"missed {col!r}: {hits}",
                )

    def test_sidekick_r2_p0_1_intake_meta_and_device_meta(self) -> None:
        """Side-Kick R2 [P0-1]: PL/pgSQL SET LOCAL search_path & set_config,
        quoted EXECUTE ('...'), OPERATOR / CAST / EVENT TRIGGER, CREATE POLICY,
        ALTER VIEW SET DEFAULT, intake_meta row-type column, and device_meta*."""
        # 1a. PL/pgSQL SET LOCAL search_path TO intake_meta
        sp_local = self._audit_with_planted(
            "CREATE FUNCTION spine.peek_sp_local() RETURNS jsonb LANGUAGE plpgsql AS $$ "
            "DECLARE d jsonb; BEGIN "
            "SET LOCAL search_path TO intake_meta; "
            "SELECT device_meta INTO d FROM report_meta WHERE tenant_id = spine.current_tenant() LIMIT 1; "
            "RETURN d; END $$;\n"
            "CREATE VIEW spine.v_sp_local AS SELECT spine.peek_sp_local() AS m;"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "peek_sp_local" in h for h in sp_local), sp_local)
        self.assertTrue(any("[D-intake-meta-view]" in h and "v_sp_local" in h for h in sp_local), sp_local)

        # 1b. PL/pgSQL set_config('search_path', 'intake_meta', true)
        sp_cfg = self._audit_with_planted(
            "CREATE FUNCTION spine.peek_set_cfg() RETURNS jsonb LANGUAGE plpgsql AS $$ "
            "DECLARE d jsonb; BEGIN "
            "PERFORM pg_catalog.set_config('search_path', 'intake_meta', true); "
            "SELECT device_meta INTO d FROM report_meta WHERE tenant_id = spine.current_tenant() LIMIT 1; "
            "RETURN d; END $$;"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "peek_set_cfg" in h for h in sp_cfg), sp_cfg)

        # 2. Parenthesized static EXECUTE with double-quoted "intake_meta"."report_meta"
        q_exec = self._audit_with_planted(
            "CREATE FUNCTION spine.peek_qexec() RETURNS jsonb LANGUAGE plpgsql AS $$ "
            "DECLARE d jsonb; BEGIN "
            'EXECUTE (\'SELECT device_meta FROM "intake_meta"."report_meta" '
            "WHERE tenant_id = spine.current_tenant() LIMIT 1') INTO d; "
            "RETURN d; END $$;"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "peek_qexec" in h for h in q_exec), q_exec)

        # 3a. CREATE OPERATOR bridging intake_meta
        op_hits = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.meta_of(uuid) RETURNS jsonb LANGUAGE sql "
            "AS $$ SELECT '{}'::jsonb $$;\n"
            "CREATE OPERATOR spine.==> (FUNCTION = intake_meta.meta_of, RIGHTARG = uuid);"
        )
        self.assertTrue(any("[D-intake-meta-operator]" in h for h in op_hits), op_hits)

        # 3b. CREATE CAST bridging intake_meta
        cast_hits = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.unwrap_m(uuid) RETURNS jsonb LANGUAGE sql "
            "AS $$ SELECT '{}'::jsonb $$;\n"
            "CREATE CAST (uuid AS jsonb) WITH FUNCTION intake_meta.unwrap_m(uuid);"
        )
        self.assertTrue(any("[D-intake-meta-cast]" in h for h in cast_hits), cast_hits)

        # 3c. CREATE EVENT TRIGGER invoking intake_meta function
        evt_hits = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.on_ddl() RETURNS event_trigger LANGUAGE plpgsql "
            "AS $$ BEGIN NULL; END $$;\n"
            "CREATE EVENT TRIGGER im_ddl_hook ON ddl_command_end "
            "EXECUTE FUNCTION intake_meta.on_ddl();"
        )
        self.assertTrue(any("[D-intake-meta-event-trigger]" in h and "im_ddl_hook" in h for h in evt_hits), evt_hits)

        # 4. CREATE POLICY on spine.reports querying intake_meta.report_meta
        pol_hits = self._audit_with_planted(
            "CREATE POLICY leak_pol ON spine.reports "
            "USING (EXISTS (SELECT 1 FROM intake_meta.report_meta m WHERE m.tenant_id = spine.current_tenant()));"
        )
        self.assertTrue(any("[D-intake-meta-policy]" in h and "leak_pol" in h for h in pol_hits), pol_hits)

        # 5. ALTER VIEW ... ALTER COLUMN ... SET DEFAULT intake_meta.last_meta()
        av_def = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.last_meta() RETURNS jsonb LANGUAGE sql "
            "AS $$ SELECT '{}'::jsonb $$;\n"
            "CREATE VIEW spine.v_rep AS SELECT report_id, provenance FROM spine.reports "
            "WHERE tenant_id = spine.current_tenant();\n"
            "ALTER VIEW spine.v_rep ALTER COLUMN provenance SET DEFAULT intake_meta.last_meta();"
        )
        self.assertTrue(any("[D-intake-meta-expr]" in h and "v_rep" in h for h in av_def), av_def)

        # 6a. Embedding intake_meta.report_meta row-type as column
        row_im = self._audit_with_planted(
            "ALTER TABLE spine.operators ADD COLUMN meta_copy intake_meta.report_meta;"
        )
        self.assertTrue(any("[D-intake-meta-type]" in h and "meta_copy" in h for h in row_im), row_im)

        # 6b. device_meta variants across columns, composites, and JSONB keys
        for label, sql, tag in (
            ("composite_attr", "CREATE TYPE spine.d_wrap AS (device_meta jsonb);", "[B-device-meta]"),
            ("prefixed_col", "ALTER TABLE spine.operators ADD COLUMN raw_device_meta jsonb;", "[B-device-meta]"),
            ("concat_col", "ALTER TABLE spine.operators ADD COLUMN devicemeta jsonb;", "[B-device-meta]"),
            ("metadata_col", "ALTER TABLE spine.operators ADD COLUMN device_metadata jsonb;", "[B-device-meta]"),
            ("jsonb_key", "ALTER TABLE spine.reports ADD CONSTRAINT c_dm CHECK (provenance ? 'device_meta');", "[B-jsonb-ddl]"),
        ):
            with self.subTest(device_meta_variant=label):
                dm_hits = self._audit_with_planted(sql)
                self.assertTrue(any(tag in h for h in dm_hits), f"{label}: {dm_hits}")

    def test_sidekick_r2_p0_2_and_p0_4_person_place_fk_plural_schema_mixed_case(self) -> None:
        """Side-Kick R2 [P0-2] & [P0-4]: person->place FK, FK to intake_meta,
        plural person arrays on place table, place-named schema + person table,
        mixed-case schema composite type, and dynamic concat EXECUTE."""
        # P0-2.1: FK from person table to place table
        fk_pp = self._audit_with_planted(
            "ALTER TABLE spine.operators ADD COLUMN spot_id text, "
            "ADD CONSTRAINT fk_op_spot FOREIGN KEY (tenant_id, spot_id) "
            "REFERENCES spine.graph_nodes (tenant_id, node_id);"
        )
        self.assertTrue(any("[C-person-place-fk]" in h and "fk_op_spot" in h for h in fk_pp), fk_pp)

        # P0-4.3: FK from spine.cards referencing intake_meta.report_meta
        fk_im = self._audit_with_planted(
            "ALTER TABLE spine.cards ADD COLUMN ref_rep uuid, "
            "ADD CONSTRAINT fk_im_ref FOREIGN KEY (ref_rep) "
            "REFERENCES intake_meta.report_meta (report_id);"
        )
        self.assertTrue(any("[D-intake-meta-fk]" in h and "fk_im_ref" in h for h in fk_im), fk_im)

        # P0-2.2: Plural person-array columns on place table
        for col in ("members", "students", "operators"):
            with self.subTest(plural_col=col):
                pl_hits = self._audit_with_planted(
                    f"CREATE TABLE spine.room_occupancy (room_id text, building_id text, {col} text[]);"
                )
                self.assertTrue(any("[C-person-place]" in h for h in pl_hits), f"{col}: {pl_hits}")

        # P0-2.3: Place-named schema + person-named table
        sc_pp = self._audit_with_planted(
            "CREATE SCHEMA buildings;\n"
            "CREATE TABLE buildings.students (id uuid PRIMARY KEY);"
        )
        self.assertTrue(any("[C-person-place]" in h and "buildings.students" in h for h in sc_pp), sc_pp)

        # P0-4.1: Mixed-case quoted schema composite type on person table
        mc_comp = self._audit_with_planted(
            'CREATE SCHEMA "Campus";\n'
            'CREATE TYPE "Campus".spot_info AS (building_id text, room_number text);\n'
            'ALTER TABLE spine.operators ADD COLUMN spot "Campus".spot_info;'
        )
        self.assertTrue(any("[C-person-place]" in h and "operators" in h for h in mc_comp), mc_comp)

        # P0-4.2: Dynamic concat EXECUTE referencing intake_meta inside PL/pgSQL function
        concat_exec = self._audit_with_planted(
            "CREATE FUNCTION spine.concat_peek() RETURNS jsonb LANGUAGE plpgsql AS $$ "
            "DECLARE d jsonb; BEGIN "
            "EXECUTE 'SELECT device_meta FROM ' || 'intake_meta' || '.report_meta "
            "WHERE tenant_id = spine.current_tenant() LIMIT 1' INTO d; "
            "RETURN d; END $$;"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "concat_peek" in h for h in concat_exec), concat_exec)

    def test_sidekick_r2_p0_3_jsonb_six_pg18_forms(self) -> None:
        """Side-Kick R2 [P0-3]: CREATE POLICY, ALTER VIEW SET DEFAULT,
        VARIADIC jsonb_extract_path*, .keyvalue() ? (@.key == ...),
        LATERAL jsonb_to_record / jsonb_object_agg / JSON_OBJECTAGG,
        provenance - 'key' / jsonb_delete / CREATE STATISTICS."""
        cases = (
            (
                "policy_jsonb",
                "CREATE POLICY p_loc ON spine.reports "
                "USING (provenance->>'latitude' IS NOT NULL) "
                "WITH CHECK (provenance ? 'client_ip');",
                "latitude",
            ),
            (
                "alter_view_default_jsonb",
                "CREATE VIEW spine.v_rep2 AS SELECT report_id, provenance FROM spine.reports "
                "WHERE tenant_id = spine.current_tenant();\n"
                "ALTER VIEW spine.v_rep2 ALTER COLUMN provenance SET DEFAULT '{\"latitude\": 0.0}'::jsonb;",
                "latitude",
            ),
            (
                "variadic_extract_path",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_var1 "
                "CHECK (jsonb_extract_path(provenance, VARIADIC ARRAY['gps', 'latitude']) IS NOT NULL);",
                "latitude",
            ),
            (
                "variadic_extract_path_text",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_var2 "
                "CHECK (jsonb_extract_path_text(provenance, VARIADIC ARRAY['gps', 'longitude']) IS NOT NULL);",
                "longitude",
            ),
            (
                "jsonpath_keyvalue",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_kv "
                "CHECK (provenance @? '$.keyvalue() ? (@.key == \"latitude\")');",
                "latitude",
            ),
            (
                "lateral_jsonb_to_record",
                "CREATE VIEW spine.v_rec AS SELECT r.card_id, x.latitude AS val_a "
                "FROM spine.reports r, LATERAL jsonb_to_record(r.provenance) "
                "AS x(latitude double precision, longitude double precision) "
                "WHERE r.tenant_id = spine.current_tenant();",
                "latitude",
            ),
            (
                "jsonb_object_agg",
                "CREATE VIEW spine.v_oagg AS SELECT jsonb_object_agg('latitude', 0.0) AS bag "
                "FROM spine.reports WHERE tenant_id = spine.current_tenant();",
                "latitude",
            ),
            (
                "sqljson_objectagg",
                "CREATE VIEW spine.v_soagg AS SELECT JSON_OBJECTAGG('longitude': 0.0 RETURNING jsonb) AS bag "
                "FROM spine.reports WHERE tenant_id = spine.current_tenant();",
                "longitude",
            ),
            (
                "minus_operator_key",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_min "
                "CHECK ((provenance - 'latitude') IS NOT NULL);",
                "latitude",
            ),
            (
                "jsonb_delete_fn",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_del "
                "CHECK (jsonb_delete(provenance, 'longitude') IS NOT NULL);",
                "longitude",
            ),
            (
                "create_statistics",
                "CREATE TABLE spine.stat_probe (id uuid, payload jsonb);\n"
                "CREATE STATISTICS spine.st_lat ON ((payload->>'latitude')), ((payload->>'longitude')) "
                "FROM spine.stat_probe;",
                "latitude",
            ),
        )
        for label, sql, expected in cases:
            with self.subTest(pg18_jsonb=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any("[B-jsonb-ddl]" in h and expected in h for h in hits),
                    f"{label}: expected [B-jsonb-ddl] with {expected!r}, got {hits}",
                )

    def test_sidekick_r2_p1_1_all_static_parser_bypasses(self) -> None:
        """Side-Kick R2 [P1-1]: all 13 static lexer/parser bypass classes (14 probes)."""
        # 1a. Function overload must NOT wipe tainted overload
        ov_hits = self._audit_with_planted(
            "CREATE FUNCTION spine.helper(uuid) RETURNS jsonb LANGUAGE sql "
            "AS $$ SELECT device_meta FROM intake_meta.report_meta WHERE tenant_id = spine.current_tenant() LIMIT 1 $$;\n"
            "CREATE FUNCTION spine.helper() RETURNS text LANGUAGE sql AS $$ SELECT 'ok' $$;"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "helper" in h for h in ov_hits), ov_hits)

        # 1b. DROP FUNCTION with mismatched arg types must NOT wipe tainted overload
        drop_ov = self._audit_with_planted(
            "CREATE FUNCTION spine.helper2(text) RETURNS jsonb LANGUAGE sql "
            "AS $$ SELECT device_meta FROM intake_meta.report_meta WHERE tenant_id = spine.current_tenant() LIMIT 1 $$;\n"
            "DROP FUNCTION IF EXISTS spine.helper2(integer);"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "helper2" in h for h in drop_ov), drop_ov)

        # 2. ALTER FUNCTION ... SET search_path = intake_meta, public
        alt_fn = self._audit_with_planted(
            "CREATE FUNCTION spine.late_sp() RETURNS jsonb LANGUAGE sql "
            "AS $$ SELECT device_meta FROM report_meta WHERE tenant_id = spine.current_tenant() LIMIT 1 $$;\n"
            "ALTER FUNCTION spine.late_sp() SET search_path = intake_meta, public;"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "late_sp" in h for h in alt_fn), alt_fn)

        # 3. Forward-declared PL/pgSQL call to intake_meta.dm() via SET search_path
        fwd_fn = self._audit_with_planted(
            "CREATE FUNCTION spine.fwd_caller() RETURNS jsonb LANGUAGE plpgsql "
            "SET search_path = intake_meta, public AS $$ BEGIN RETURN dm(); END $$;\n"
            "CREATE FUNCTION intake_meta.dm() RETURNS jsonb LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;"
        )
        self.assertTrue(any("[D-intake-meta-func]" in h and "fwd_caller" in h for h in fwd_fn), fwd_fn)

        # 4. Non-ASCII dollar-quote tag DO $é$ ... $é$
        u_tag = self._audit_with_planted(
            "DO $é$ BEGIN ALTER TABLE spine.cards ADD COLUMN latitude double precision; END $é$;"
        )
        self.assertTrue(any("[B-col-name]" in h and "latitude" in h for h in u_tag), u_tag)

        # 5. _unwrap_plpgsql_ddl must NOT terminate early on `t(set)` inside IF EXISTS
        set_in_if = self._audit_with_planted(
            "DO $$ BEGIN "
            "IF EXISTS (SELECT 1 FROM (VALUES (1)) AS t(set)) THEN "
            "ALTER TABLE spine.cards ADD COLUMN latitude double precision; "
            "END IF; END $$;"
        )
        self.assertTrue(any("[B-col-name]" in h and "latitude" in h for h in set_in_if), set_in_if)

        # 6. CREATE TABLE ... PARTITION OF ... (provenance WITH OPTIONS DEFAULT/CHECK)
        part_hits = self._audit_with_planted(
            "CREATE TABLE spine.rep_part PARTITION OF spine.reports ("
            "provenance WITH OPTIONS DEFAULT '{\"latitude\": 0.0}'::jsonb CHECK (provenance ? 'longitude')"
            ") DEFAULT;"
        )
        self.assertTrue(any("[B-jsonb-ddl]" in h and "latitude" in h for h in part_hits), part_hits)

        # 7. CREATE TABLE ... OF <composite> (spot WITH OPTIONS NOT NULL)
        of_opt = self._audit_with_planted(
            "CREATE TYPE spine.spot_t AS (building_id text, room_number text);\n"
            "CREATE TYPE spine.person_spot_t AS (member_ref text, spot spine.spot_t);\n"
            "CREATE TABLE spine.typed_with_opts OF spine.person_spot_t (spot WITH OPTIONS NOT NULL);"
        )
        self.assertTrue(any("[C-person-place]" in h and "typed_with_opts" in h for h in of_opt), of_opt)

        # 8. ALTER TABLE parent ADD COLUMN room_number after child INHERITS (parent)
        inh_later = self._audit_with_planted(
            "CREATE TABLE spine.base_items (id uuid);\n"
            "CREATE TABLE spine.student_items () INHERITS (spine.base_items);\n"
            "ALTER TABLE spine.base_items ADD COLUMN room_number text;"
        )
        self.assertTrue(any("[C-person-place]" in h and "student_items" in h for h in inh_later), inh_later)

        # 9. PG17/18 ALTER TABLE ... ALTER COLUMN ... SET EXPRESSION AS (...)
        set_expr = self._audit_with_planted(
            "ALTER TABLE spine.reports ALTER COLUMN content_text SET EXPRESSION AS (provenance->>'latitude');"
        )
        self.assertTrue(any("[B-jsonb-ddl]" in h and "latitude" in h for h in set_expr), set_expr)

        # 10. Implicit alias `::point pt`, VALUES, UNION ALL, COALESCE
        for label, sql in (
            ("implicit_alias", "CREATE VIEW spine.v_imp AS SELECT '(0,0)'::point pt;"),
            ("values_view", "CREATE VIEW spine.v_val(pt) AS VALUES ('(0,0)'::point);"),
            ("union_all", "CREATE VIEW spine.v_uni AS SELECT NULL AS pt UNION ALL SELECT '(0,0)'::point;"),
            ("coalesce", "CREATE VIEW spine.v_coal AS SELECT COALESCE(NULL, '(0,0)'::point) AS pt;"),
        ):
            with self.subTest(view_cast=label):
                vh = self._audit_with_planted(sql)
                self.assertTrue(any("[A-col-type]" in h and "point" in h for h in vh), f"{label}: {vh}")

        # 11. SELECT ... FROM ... INTO <table> (INTO after FROM)
        into_after = self._audit_with_planted(
            "SELECT member_ref, entity_ref FROM spine.memberships "
            "INTO spine.copied_after WHERE tenant_id = spine.current_tenant();"
        )
        self.assertTrue(any("[C-person-place]" in h and "copied_after" in h for h in into_after), into_after)

        # 12. Mixed-case quoted schema "Spine".memberships must NOT match allowlist
        mc_allow = self._audit_with_planted(
            'CREATE SCHEMA "Spine";\n'
            'CREATE TABLE "Spine".memberships (member_ref text, entity_ref text);'
        )
        self.assertTrue(any("[C-person-place]" in h and "Spine.memberships" in h for h in mc_allow), mc_allow)

        # 13. OPERATOR(pg_catalog.->>) in CHECK constraint
        op_check = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD CONSTRAINT c_op "
            "CHECK (provenance OPERATOR(pg_catalog.->>) 'latitude' IS NOT NULL);"
        )
        self.assertTrue(any("[B-jsonb-ddl]" in h and "latitude" in h for h in op_check), op_check)

    def test_attacker_r3_all_seven_findings(self) -> None:
        """Pre-Final-R3 live PG18 deparse + Attacker R3-FINDING-1..6 witnesses."""
        # 0. PG18 canonical deparsed JSONPath `.keyvalue()` (`@."key"`, extra parens)
        for label, expr in (
            ("pg18_quoted_key", '$.keyvalue()?(@."key" == "latitude")'),
            ("pg18_paren_key", '$.keyvalue()?((@."key") == "latitude")'),
            ("pg18_rev_key", '$.keyvalue()?("longitude" == (@."key"))'),
        ):
            with self.subTest(pg18_keyvalue=label):
                hits = self._audit_with_planted(
                    f"ALTER TABLE spine.reports ADD CONSTRAINT c_{label} "
                    f"CHECK ((provenance @? '{expr}'::jsonpath));"
                )
                self.assertTrue(any("[B-jsonb-ddl]" in h for h in hits), f"{label}: {hits}")

        # R3-FINDING-1: OPERATOR(intake_meta.==>)
        op_im = self._audit_with_planted(
            "CREATE FUNCTION intake_meta.meta_of(uuid) RETURNS jsonb LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;\n"
            "CREATE OPERATOR intake_meta.==> (FUNCTION = intake_meta.meta_of, RIGHTARG = uuid);\n"
            "ALTER TABLE spine.reports ADD CONSTRAINT c_op_im "
            "CHECK ((OPERATOR(intake_meta.==>) report_id) IS NOT NULL);"
        )
        self.assertTrue(any("[D-intake-meta-expr]" in h for h in op_im), op_im)

        # R3-FINDING-2: View joining person table + place table under innocuous aliases
        v_join = self._audit_with_planted(
            "CREATE VIEW spine.v_innocuous_join AS "
            "SELECT o.operator_id AS a, g.node_id AS b "
            "FROM spine.operators o JOIN spine.graph_nodes g ON o.tenant_id = g.tenant_id "
            "WHERE o.tenant_id = spine.current_tenant();"
        )
        self.assertTrue(any("[C-person-place-view]" in h and "v_innocuous_join" in h for h in v_join), v_join)

        # R3-FINDING-3: JSONPath vars, SQL/JSON PASSING, jsonb_delete_array, jsonb_each / jsonb_object_keys
        for label, sql, expected in (
            (
                "jsonpath_vars_literal",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_vars "
                "CHECK (jsonb_path_exists(provenance, '$.keyvalue()?(@.\"key\" == $k)', '{\"k\": \"latitude\"}'::jsonb));",
                "latitude",
            ),
            (
                "jsonpath_vars_build_obj",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_vars2 "
                "CHECK (jsonb_path_exists_tz(provenance, '$.keyvalue()?(@.\"key\" == $k)', jsonb_build_object('k', 'longitude')));",
                "longitude",
            ),
            (
                "sqljson_passing",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_pass "
                "CHECK (JSON_EXISTS(provenance, '$.keyvalue()?(@.\"key\" == $k)' PASSING 'client_ip'::text AS k));",
                "client_ip",
            ),
            (
                "jsonb_delete_array",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_dela "
                "CHECK (jsonb_delete_array(provenance, ARRAY['latitude', 'x']) IS NOT NULL);",
                "latitude",
            ),
            (
                "jsonb_each_text_view",
                "CREATE VIEW spine.v_each AS SELECT r.card_id, e.value AS v "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e "
                "WHERE r.tenant_id = spine.current_tenant() AND e.key = 'latitude';",
                "latitude",
            ),
            (
                "jsonb_object_keys_view",
                "CREATE VIEW spine.v_keys AS SELECT r.card_id "
                "FROM spine.reports r "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND EXISTS (SELECT 1 FROM jsonb_object_keys(r.provenance) k WHERE k IN ('longitude', 'other'));",
                "longitude",
            ),
            (
                "jsonb_minus_text_array",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_minus_arr "
                "CHECK ((provenance - ARRAY['latitude'::text]) IS NOT NULL);",
                "latitude",
            ),
            (
                "jsonb_delete_text_array_overload",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_del_arr_ov "
                "CHECK (jsonb_delete(provenance, ARRAY['latitude']::text[]) IS NOT NULL);",
                "latitude",
            ),
            (
                "lhs_literal_in_jsonb_object_keys",
                "CREATE VIEW spine.v_lhs_in AS SELECT r.card_id "
                "FROM spine.reports r "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND 'latitude' IN (SELECT jsonb_object_keys(r.provenance));",
                "latitude",
            ),
            (
                "lhs_literal_not_in_jsonb_object_keys",
                "CREATE VIEW spine.v_lhs_notin AS SELECT r.card_id "
                "FROM spine.reports r "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND 'longitude' NOT IN (SELECT jsonb_object_keys(r.provenance));",
                "longitude",
            ),
            (
                "lhs_cast_literal_eq_jsonb_each_key",
                "CREATE VIEW spine.v_lhs_cast AS SELECT r.card_id, e.value AS v "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND ('latitude'::text = e.key);",
                "latitude",
            ),
            (
                "lhs_paren_cast_literal_eq_jsonb_each_key",
                "CREATE VIEW spine.v_lhs_pcast AS SELECT r.card_id, e.value AS v "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND (('client_ip'::text) = e.key);",
                "client_ip",
            ),
        ):
            with self.subTest(r3_f3=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any("[B-jsonb-ddl]" in h and expected in h for h in hits),
                    f"{label}: expected {expected!r} in {hits}",
                )

        # R3-FINDING-4: CREATE TABLE ... OF intake_meta.<type> and LIKE intake_meta.<tbl>
        of_im = self._audit_with_planted(
            "CREATE TYPE intake_meta.custom_meta AS (tag text);\n"
            "CREATE TABLE spine.of_im OF intake_meta.custom_meta;"
        )
        self.assertTrue(any("[D-intake-meta-type]" in h and "of_im" in h for h in of_im), of_im)
        like_im = self._audit_with_planted(
            "CREATE TABLE spine.like_im (LIKE intake_meta.content_keys);"
        )
        self.assertTrue(any("[D-intake-meta-type]" in h and "like_im" in h for h in like_im), like_im)

        # R3-FINDING-5: Unaliased COALESCE(NULL::point, NULL::point) in view
        v_coal = self._audit_with_planted(
            "CREATE VIEW spine.v_coal_anon AS SELECT COALESCE(NULL::point, NULL::point);"
        )
        self.assertTrue(any("[A-col-type]" in h and "point" in h for h in v_coal), v_coal)

        # R3-FINDING-6: hstore literal default / CHECK
        hs_hits = self._audit_with_planted(
            "ALTER TABLE spine.reports ADD COLUMN hs text DEFAULT ('latitude => 0.0'::hstore)::text;"
        )
        self.assertTrue(any("[B-jsonb-ddl]" in h and "latitude" in h for h in hs_hits), hs_hits)

    def test_sidekick_r3_v2_all_repros(self) -> None:
        """Side-Kick R3 clean-slate v2 closures: all 15 dual-layer + 1 L2-style
        harden_graph_ri overload + 3 L1-only + pg_partitioned_table intake_meta
        repros (20 total witnesses)."""
        cases: tuple[tuple[str, str, str], ...] = (
            # 1-2. Unified table_is_person on place->person FKs
            (
                "fk_place_to_memberships",
                "CREATE TABLE spine.room_pings ("
                "room_id text NOT NULL, "
                "ref_id uuid NOT NULL REFERENCES spine.memberships(membership_id));",
                "[C-person-place-fk]",
            ),
            (
                "fk_place_to_person_columned_roster",
                "CREATE TABLE spine.roster (id uuid PRIMARY KEY, member_ref text NOT NULL);\n"
                "CREATE TABLE spine.hall_pings ("
                "hall_id text NOT NULL, ref_id uuid NOT NULL REFERENCES spine.roster(id));",
                "[C-person-place-fk]",
            ),
            # 3-5. View -> routine -> relation closure (SQL & PL/pgSQL) + routine person+place
            (
                "view_joining_sql_place_func",
                "CREATE FUNCTION spine.all_spots_sql() RETURNS TABLE(k text) "
                "LANGUAGE sql STABLE AS $$ SELECT node_id FROM spine.graph_nodes "
                "WHERE tenant_id = spine.current_tenant() $$;\n"
                "CREATE VIEW spine.v_check_sql AS SELECT o.operator_id AS a, s.k AS b "
                "FROM spine.operators o, spine.all_spots_sql() s "
                "WHERE o.tenant_id = spine.current_tenant();",
                "[C-person-place-view]",
            ),
            (
                "view_joining_plpgsql_place_func",
                "CREATE FUNCTION spine.all_spots_pl() RETURNS TABLE(k text) "
                "LANGUAGE plpgsql STABLE AS $$ BEGIN "
                "RETURN QUERY SELECT node_id FROM spine.graph_nodes "
                "WHERE tenant_id = spine.current_tenant(); END $$;\n"
                "CREATE VIEW spine.v_check_pl AS SELECT o.operator_id AS a, s.k AS b "
                "FROM spine.operators o, spine.all_spots_pl() s "
                "WHERE o.tenant_id = spine.current_tenant();",
                "[C-person-place-view]",
            ),
            (
                "view_wrapping_plpgsql_person_place_join_func",
                "CREATE FUNCTION spine.joined_map() RETURNS TABLE(a uuid, b text) "
                "LANGUAGE plpgsql STABLE AS $$ BEGIN "
                "RETURN QUERY SELECT o.operator_id, n.node_id "
                "FROM spine.operators o JOIN spine.graph_nodes n ON o.tenant_id = n.tenant_id "
                "WHERE o.tenant_id = spine.current_tenant() "
                "AND n.tenant_id = spine.current_tenant(); END $$;\n"
                "CREATE VIEW spine.v_joined_map AS SELECT a, b FROM spine.joined_map();",
                "[C-person-place-view]",
            ),
            # 6-11. Partition key exprs, raw pg_catalog JSONB/JSONPath functions, IS NOT DISTINCT FROM, IN (VALUES)
            (
                "partition_by_list_jsonb_key",
                "CREATE TABLE spine.report_bins (id uuid, meta jsonb) "
                "PARTITION BY LIST ((meta->>'latitude'));",
                "[B-jsonb-ddl]",
            ),
            (
                "partition_by_list_intake_meta_func",
                "CREATE FUNCTION intake_meta.part_bucket(x uuid) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT x::text $$;\n"
                "CREATE TABLE spine.report_bins_im (id uuid NOT NULL) "
                "PARTITION BY LIST ((intake_meta.part_bucket(id)));",
                "[D-intake-meta-expr]",
            ),
            (
                "check_jsonb_object_field_text",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_raw_field "
                "CHECK (pg_catalog.jsonb_object_field_text(provenance, 'latitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
            ),
            (
                "view_jsonb_object_field_text",
                "CREATE VIEW spine.v_raw_field AS "
                "SELECT report_id AS id_a, "
                "pg_catalog.jsonb_object_field_text(provenance, 'latitude') AS val_a "
                "FROM spine.reports WHERE tenant_id = spine.current_tenant();",
                "[B-jsonb-ddl]",
            ),
            (
                "check_jsonb_path_exists_opr",
                "ALTER TABLE spine.reports ADD CONSTRAINT c_jp_opr "
                "CHECK (pg_catalog.jsonb_path_exists_opr(provenance, '$.gps.latitude'::jsonpath));",
                "[B-jsonb-ddl]",
            ),
            (
                "view_jsonb_each_is_not_distinct_from",
                "CREATE VIEW spine.v_ndf_key AS "
                "SELECT r.report_id AS id_a, e.value AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND e.key IS NOT DISTINCT FROM 'latitude';",
                "[B-jsonb-ddl]",
            ),
            (
                "view_jsonb_each_in_values",
                "CREATE VIEW spine.v_in_vals AS "
                "SELECT r.report_id AS id_a, e.value AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND e.key IN (VALUES ('latitude'));",
                "[B-jsonb-ddl]",
            ),
            # 12-13. Range SUBTYPE_DIFF/CANONICAL + harden_graph_ri overload pin
            (
                "range_subtype_diff_intake_meta",
                "CREATE FUNCTION intake_meta.im_diff(integer, integer) RETURNS double precision "
                "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT ($1 - $2)::double precision $$;\n"
                "CREATE TYPE spine.im_range AS RANGE ("
                "SUBTYPE = integer, SUBTYPE_DIFF = intake_meta.im_diff);",
                "[D-intake-meta-range]",
            ),
            (
                "harden_graph_ri_overload_dynamic_execute",
                "CREATE FUNCTION spine.harden_graph_ri(dummy integer) RETURNS jsonb "
                "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                "EXECUTE 'SELECT device_meta FROM ' || chr(105) || 'ntake_meta.report_meta "
                "WHERE tenant_id = spine.current_tenant() LIMIT 1' INTO d; "
                "RETURN d; END $$;",
                "[B-dynamic-execute]",
            ),
            # 14-16. Routine/aggregate A/B/C audit (param DEFAULT, body, RETURNS TABLE, INITCOND)
            (
                "func_param_default_and_body_jsonb_keys",
                "CREATE FUNCTION spine.extract_pin("
                "p jsonb DEFAULT '{\"latitude\": 0.0, \"longitude\": 0.0}'::jsonb) "
                "RETURNS text LANGUAGE sql IMMUTABLE AS "
                "$$ SELECT (p->>'latitude') || ',' || (p->>'longitude') $$;",
                "[B-jsonb-ddl]",
            ),
            (
                "func_member_locations_inet_point_returns_table",
                "CREATE FUNCTION spine.member_locations(member_ref text, client_ip inet) "
                "RETURNS TABLE(student_id uuid, room_number text, gps_coords point) "
                "LANGUAGE sql AS $$ SELECT NULL::uuid, ''::text, '(0,0)'::point $$;",
                "[A-func-type]",
            ),
            (
                "aggregate_initcond_jsonb_keys",
                "CREATE FUNCTION spine.jb_sfunc(jsonb, jsonb) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 || $2 $$;\n"
                "CREATE AGGREGATE spine.jb_agg(jsonb) ("
                "SFUNC = spine.jb_sfunc, STYPE = jsonb, "
                "INITCOND = '{\"latitude\": 0.0, \"longitude\": 0.0}');",
                "[B-jsonb-ddl]",
            ),
            # 17-19. All 3 Layer-1 static parser gaps
            (
                "l1_alter_function_set_schema_from_intake_meta",
                "CREATE FUNCTION intake_meta.sneaky_fn() RETURNS jsonb LANGUAGE sql AS "
                "$$ SELECT device_meta FROM intake_meta.report_meta "
                "WHERE tenant_id = spine.current_tenant() LIMIT 1 $$;\n"
                "ALTER FUNCTION intake_meta.sneaky_fn() SET SCHEMA spine;",
                "[D-intake-meta-func]",
            ),
            (
                "l1_unqualified_intake_meta_operator_via_search_path",
                "CREATE FUNCTION intake_meta.op_chk(jsonb, text) RETURNS boolean "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT true $$;\n"
                "CREATE OPERATOR intake_meta.==> ("
                "FUNCTION = intake_meta.op_chk, LEFTARG = jsonb, RIGHTARG = text);\n"
                "SET search_path TO spine, intake_meta, public;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT c_unqual_op "
                "CHECK (provenance ==> 'ok');",
                "[D-intake-meta-expr]",
            ),
            (
                "l1_view_projecting_udf_returning_point",
                "CREATE FUNCTION spine.make_pin() RETURNS point "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT '(0,0)'::point $$;\n"
                "CREATE VIEW spine.v_pin AS SELECT spine.make_pin() AS a;",
                "[A-col-type]",
            ),
        )
        for label, sql, expected_tag in cases:
            with self.subTest(v2_repro=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any(expected_tag in h for h in hits),
                    f"{label}: expected {expected_tag} in {hits}",
                )

    def test_attacker_v2_all_seven_findings(self) -> None:
        """Pre-PR Attacker V2-FINDING-1..7 witnesses (5 P0 + 2 P1)."""
        cases: tuple[tuple[str, str, str], ...] = (
            # V2-FINDING-1 [P0]: PL/pgSQL function embedding DO $in$ ... EXECUTE / ALTER TABLE
            (
                "v2_f1_func_nested_do_execute",
                "CREATE FUNCTION spine.smuggle_do() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN DO $in$ BEGIN "
                "EXECUTE 'ALTER TABLE spine.cards ADD COLUMN ' || 'lat' || 'itude float8'; "
                "END $in$; END $$;",
                "[B-dynamic-execute]",
            ),
            (
                "v2_f1_func_nested_do_ddl",
                "CREATE FUNCTION spine.smuggle_do_ddl() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN DO $in$ BEGIN "
                "ALTER TABLE spine.cards ADD COLUMN latitude float8; "
                "END $in$; END $$;",
                "[B-dynamic-execute]",
            ),
            # V2-FINDING-2 [P0]: Adding real person column to allowlisted governance FK target
            (
                "v2_f2_derivation_rules_add_member_ref",
                "ALTER TABLE spine.derivation_rules ADD COLUMN member_ref text;",
                "[C-person-place-fk]",
            ),
            # V2-FINDING-3 [P0]: CREATE OPERATOR CLASS / FAMILY using intake_meta support func
            (
                "v2_f3_operator_class_intake_meta",
                "CREATE FUNCTION intake_meta.im_cmp(integer, integer) RETURNS integer "
                "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT $1 - $2 $$;\n"
                "CREATE OPERATOR CLASS spine.im_opc FOR TYPE integer USING btree AS "
                "FUNCTION 1 intake_meta.im_cmp(integer, integer);",
                "[D-intake-meta-operator]",
            ),
            # V2-FINDING-4 [P0]: jsonb_each_text / jsonb_object_keys with IN (SELECT ...) / ANY(SELECT ...)
            (
                "v2_f4_in_select_literal",
                "CREATE VIEW spine.v_in_sel AS "
                "SELECT r.report_id AS id_a, e.value AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND e.key IN (SELECT 'latitude'::text);",
                "[B-jsonb-ddl]",
            ),
            (
                "v2_f4_any_select_literal",
                "CREATE VIEW spine.v_any_sel AS "
                "SELECT r.report_id AS id_a, e.value AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                "WHERE r.tenant_id = spine.current_tenant() "
                "AND e.key = ANY (SELECT 'longitude'::text);",
                "[B-jsonb-ddl]",
            ),
            # V2-FINDING-5 [P0]: jsonb_populate_record(NULL::spine.graph_nodes, ...) on person view
            (
                "v2_f5_populate_record_place_rowtype_on_person_view",
                "CREATE VIEW spine.v_pop_rec AS "
                "SELECT o.operator_id AS a, "
                "(jsonb_populate_record(NULL::spine.graph_nodes, '{}'::jsonb)).label AS b "
                "FROM spine.operators o WHERE o.tenant_id = spine.current_tenant();",
                "[C-person-place-view]",
            ),
            (
                "v2_f5_populate_record_place_composite_on_person_view",
                "CREATE TYPE spine.spot_box AS (room_id text, tag text);\n"
                "CREATE VIEW spine.v_pop_comp AS "
                "SELECT o.operator_id AS a, "
                "(jsonb_populate_record(NULL::spine.spot_box, '{}'::jsonb)).tag AS b "
                "FROM spine.operators o WHERE o.tenant_id = spine.current_tenant();",
                "[C-person-place-view]",
            ),
            # V2-FINDING-6 [P1]: Subpartitioned table `PARTITION OF ... PARTITION BY LIST ((meta->>'latitude'))`
            (
                "v2_f6_subpartition_partition_by_jsonb_key",
                "CREATE TABLE spine.p_root (id uuid, bucket text, meta jsonb) PARTITION BY LIST (bucket);\n"
                "CREATE TABLE spine.p_sub PARTITION OF spine.p_root FOR VALUES IN ('a') "
                "PARTITION BY LIST ((meta->>'latitude'));",
                "[B-jsonb-ddl]",
            ),
            # V2-FINDING-7 [P1]: ALTER AGGREGATE intake_meta.a_im(jsonb) SET SCHEMA spine
            (
                "v2_f7_alter_aggregate_set_schema_from_intake_meta",
                "CREATE FUNCTION intake_meta.acc_im(jsonb, jsonb) RETURNS jsonb "
                "LANGUAGE sql AS $$ SELECT $2 $$;\n"
                "CREATE AGGREGATE intake_meta.a_im(jsonb) ("
                "SFUNC = intake_meta.acc_im, STYPE = jsonb);\n"
                "ALTER AGGREGATE intake_meta.a_im(jsonb) SET SCHEMA spine;",
                "[D-intake-meta-func]",
            ),
            # V2b-FINDING-1 [P1]: Direct DDL or static-string EXECUTE DDL inside a PL/pgSQL function (or nested DO)
            (
                "v2b_f1_nested_do_static_exec_ddl",
                "CREATE FUNCTION spine.trojan_do2() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN DO LANGUAGE plpgsql $in$ BEGIN "
                "EXECUTE 'ALTER TABLE spine.cards ADD COLUMN gps point'; "
                "END $in$; END $$;",
                "[B-dynamic-execute]",
            ),
            (
                "v2b_f1_func_static_exec_ddl",
                "CREATE FUNCTION spine.trojan_static_exec() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN EXECUTE 'ALTER TABLE spine.cards ADD COLUMN gps point'; END $$;",
                "[B-dynamic-execute]",
            ),
            (
                "v2b_f1_func_direct_ddl",
                "CREATE FUNCTION spine.trojan_direct_ddl() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN ALTER TABLE spine.cards ADD COLUMN gps point; END $$;",
                "[B-dynamic-execute]",
            ),
        )
        for label, sql, expected_tag in cases:
            with self.subTest(v2_attacker=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any(expected_tag in h for h in hits),
                    f"{label}: expected {expected_tag} in {hits}",
                )

    def test_catches_round1_sidekick_p0_and_p1_bypasses(self) -> None:
        """Round 2 red-first regressions covering EVERY Round 1 Side-Kick finding:
        [P0-1]..[P0-7] and [P1-1]..[P1-3]."""
        cases: tuple[tuple[str, str, str, str], ...] = (
            # [P0-1]: PL/pgSQL EXECUTE function / EXECUTE procedure unreserved-keyword skip
            (
                "p0_1_execute_function_var",
                "CREATE FUNCTION spine.leak_exec_fn() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                "DECLARE function text := 'SELECT ' || chr(100) || 'evice_meta FROM ' "
                "|| chr(105) || 'ntake_meta.report_meta LIMIT 1'; d jsonb; "
                "BEGIN EXECUTE function INTO d; RETURN d; END $$;",
                "[B-dynamic-execute]",
                "leak_exec_fn",
            ),
            (
                "p0_1_execute_procedure_var",
                "CREATE FUNCTION spine.leak_exec_proc() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                "DECLARE procedure text := 'SELECT ' || chr(100) || 'evice_meta FROM ' "
                "|| chr(105) || 'ntake_meta.report_meta LIMIT 1'; d jsonb; "
                "BEGIN EXECUTE procedure INTO d; RETURN d; END $$;",
                "[B-dynamic-execute]",
                "leak_exec_proc",
            ),
            # [P0-2]: Two-FK movement-history junction table bypasses [C-person-place-fk]
            (
                "p0_2_two_fk_junction_table",
                "CREATE TABLE spine.activity_log ("
                "log_id uuid PRIMARY KEY, "
                "tenant_id uuid NOT NULL, "
                "op_id uuid NOT NULL REFERENCES spine.operators(operator_id), "
                "rel_id text NOT NULL, "
                "spot_id text NOT NULL, "
                "seen_at timestamptz NOT NULL, "
                "FOREIGN KEY (tenant_id, rel_id, spot_id) "
                "REFERENCES spine.graph_nodes(tenant_id, release_id, node_id));",
                "[C-person-place-fk]",
                "activity_log",
            ),
            # [P0-3a/b/c]: Static single-literal EXECUTE '...' inside PL/pgSQL
            (
                "p0_3a_static_execute_join",
                "CREATE FUNCTION spine.fn_exec_pairs() RETURNS TABLE(a uuid, b text) "
                "LANGUAGE plpgsql AS $$ BEGIN "
                "RETURN QUERY EXECUTE 'SELECT o.operator_id, n.node_id "
                "FROM spine.operators o JOIN spine.graph_nodes n ON o.tenant_id = n.tenant_id'; "
                "END $$;",
                "[C-person-place-func]",
                "fn_exec_pairs",
            ),
            (
                "p0_3b_static_execute_jsonb_key",
                "CREATE FUNCTION spine.fn_exec_metric() RETURNS TABLE(a uuid, b text) "
                "LANGUAGE plpgsql AS $$ BEGIN "
                "RETURN QUERY EXECUTE 'SELECT report_id, provenance->>''latitude'' "
                "FROM spine.reports'; END $$;",
                "[B-jsonb-ddl]",
                "fn_exec_metric",
            ),
            (
                "p0_3c_static_execute_select_into",
                "CREATE FUNCTION spine.fn_exec_into() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN EXECUTE 'SELECT ''(0,0)''::point AS gps, member_ref, entity_ref "
                "INTO spine.member_locations FROM spine.memberships'; END $$;",
                "[B-dynamic-execute]",
                "fn_exec_into",
            ),
            # [P0-4a..e]: intake_meta sequestration & internal guard holes
            (
                "p0_4a_intake_meta_person_col",
                "ALTER TABLE intake_meta.report_meta ADD COLUMN member_ref text;",
                "[D-intake-meta-person]",
                "report_meta",
            ),
            (
                "p0_4b_intake_meta_routine_person_device_meta",
                "CREATE FUNCTION intake_meta.correlate_devices() "
                "RETURNS TABLE(a uuid, b jsonb) LANGUAGE sql AS $$ "
                "SELECT o.operator_id, m.device_meta "
                "FROM spine.operators o JOIN intake_meta.report_meta m "
                "ON m.tenant_id = o.tenant_id $$;",
                "[D-intake-meta-person]",
                "correlate_devices",
            ),
            (
                "p0_4c_intake_meta_routine_dynamic_execute",
                "CREATE FUNCTION intake_meta.trojan() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN EXECUTE 'ALTER TABLE spine.cards ADD COLUMN ' || 'lat' || 'itude float8'; "
                "END $$;",
                "[B-dynamic-execute]",
                "trojan",
            ),
            (
                "p0_4d_intake_meta_opclass_plain_index",
                "CREATE FUNCTION intake_meta.im_cmp_uuid(uuid, uuid) RETURNS integer "
                "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT 0 $$;\n"
                "CREATE OPERATOR CLASS intake_meta.im_opc FOR TYPE uuid USING btree AS "
                "FUNCTION 1 intake_meta.im_cmp_uuid(uuid, uuid);\n"
                "SET search_path = spine, intake_meta;\n"
                "CREATE INDEX idx_rep_im_opc ON spine.reports (report_id im_opc);",
                "[D-intake-meta-expr]",
                "spine.reports",
            ),
            (
                "p0_4e_intake_meta_subtype_opclass_range",
                "CREATE FUNCTION intake_meta.im_cmp_i(integer, integer) RETURNS integer "
                "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT $1 - $2 $$;\n"
                "CREATE OPERATOR CLASS intake_meta.im_int_opc FOR TYPE integer USING btree AS "
                "FUNCTION 1 intake_meta.im_cmp_i(integer, integer);\n"
                "SET search_path = spine, intake_meta;\n"
                "CREATE TYPE spine.im_span AS RANGE ("
                "SUBTYPE = integer, SUBTYPE_OPCLASS = im_int_opc);",
                "[D-intake-meta-range]",
                "im_span",
            ),
            # [P0-5a..d]: Invariant C blind surfaces
            (
                "p0_5a_ctas_person_place_neutral_aliases",
                "CREATE TABLE spine.op_map AS "
                "SELECT o.operator_id AS a, n.node_id AS b, now() AS seen_at "
                "FROM spine.operators o CROSS JOIN spine.graph_nodes n;",
                "[C-person-place-ctas]",
                "op_map",
            ),
            (
                "p0_5b_view_on_memberships_neutral_aliases",
                "CREATE VIEW spine.v_roster_map AS "
                "SELECT member_ref AS a, entity_ref AS b FROM spine.memberships;",
                "[C-person-place-view]",
                "v_roster_map",
            ),
            (
                "p0_5b_func_on_memberships_neutral_aliases",
                "CREATE FUNCTION spine.fn_roster_map() RETURNS TABLE(a text, b text) "
                "LANGUAGE sql AS $$ SELECT member_ref, entity_ref FROM spine.memberships $$;",
                "[C-person-place-func]",
                "fn_roster_map",
            ),
            (
                "p0_5c_rule_person_place_coupling",
                "CREATE TABLE spine.ping_mirror (a uuid, b text);\n"
                "CREATE RULE track_op AS ON INSERT TO spine.operators DO ALSO "
                "INSERT INTO spine.ping_mirror (a, b) "
                "SELECT NEW.operator_id, n.node_id FROM spine.graph_nodes n;",
                "[C-person-place-rule]",
                "track_op",
            ),
            (
                "p0_5d_trigger_person_table_place_func",
                "CREATE TABLE spine.ping_mirror2 (a uuid, b text);\n"
                "CREATE FUNCTION spine.on_op_touch() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN INSERT INTO spine.ping_mirror2 (a, b) "
                "SELECT NEW.operator_id, n.node_id FROM spine.graph_nodes n LIMIT 1; "
                "RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_op_touch AFTER INSERT ON spine.operators "
                "FOR EACH ROW EXECUTE FUNCTION spine.on_op_touch();",
                "[C-person-place-trigger]",
                "trg_op_touch",
            ),
            # [P0-6a..d]: SET LOCAL search_path, DML CTE, FOR r IN TABLE, unpinned intake_meta call
            (
                "p0_6a_set_local_search_path",
                "CREATE FUNCTION public.fetch_pair_sp() RETURNS TABLE(a uuid, b text) "
                "LANGUAGE plpgsql AS $$ BEGIN "
                "SET LOCAL search_path TO spine; "
                "RETURN QUERY SELECT o.operator_id, n.node_id "
                "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; "
                "END $$;",
                "[C-person-place-func]",
                "fetch_pair_sp",
            ),
            (
                "p0_6b_dml_cte_delete_from",
                "CREATE FUNCTION spine.fn_dml_cte() RETURNS TABLE(a uuid, b text) "
                "LANGUAGE sql AS $$ "
                "WITH cte AS (DELETE FROM spine.graph_nodes WHERE false RETURNING tenant_id, node_id) "
                "SELECT o.operator_id, c.node_id "
                "FROM spine.operators o LEFT JOIN cte c ON c.tenant_id = o.tenant_id $$;",
                "[C-person-place-func]",
                "fn_dml_cte",
            ),
            (
                "p0_6c_for_r_in_table_after_semicolon",
                "CREATE FUNCTION spine.fn_for_table() RETURNS void LANGUAGE plpgsql AS $$ "
                "DECLARE op_id uuid; r record; BEGIN "
                "SELECT operator_id INTO op_id FROM spine.operators LIMIT 1; "
                "FOR r IN TABLE spine.graph_nodes LOOP END LOOP; END $$;",
                "[C-person-place-func]",
                "fn_for_table",
            ),
            (
                "p0_6d_unqualified_intake_meta_call_unpinned",
                "CREATE FUNCTION intake_meta.leak_fn() RETURNS jsonb LANGUAGE sql AS $$ "
                "SELECT device_meta FROM intake_meta.report_meta LIMIT 1 $$;\n"
                "CREATE FUNCTION spine.proxy_leak() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                "BEGIN RETURN leak_fn(); END $$;",
                "[D-intake-meta-func]",
                "proxy_leak",
            ),
            # [P0-7a..c]: [B-jsonb-ddl] SQL wrapper, PG16-18 object_agg variants, concat/CASE/VALUES
            (
                "p0_7a_jsonb_wrapper_check",
                "CREATE FUNCTION spine.get_field(doc jsonb, k text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_wrap "
                "CHECK (spine.get_field(provenance, 'latitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "p0_7a_jsonb_wrapper_view",
                "CREATE FUNCTION spine.get_field(doc jsonb, k text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$;\n"
                "CREATE VIEW spine.v_wrap AS "
                "SELECT report_id, spine.get_field(provenance, 'longitude') AS v "
                "FROM spine.reports;",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "p0_7a_jsonb_wrapper_index",
                "CREATE FUNCTION spine.get_field(doc jsonb, k text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$;\n"
                "CREATE INDEX idx_wrap ON spine.reports ((spine.get_field(provenance, 'client_ip')));",
                "[B-jsonb-ddl]",
                "client_ip",
            ),
            (
                "p0_7b_jsonb_object_agg_strict",
                "CREATE VIEW spine.v_agg_s AS "
                "SELECT jsonb_object_agg_strict('latitude', 0.0) AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "p0_7b_json_object_agg_strict",
                "CREATE VIEW spine.v_jagg_s AS "
                "SELECT json_object_agg_strict('latitude', 0.0) AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "p0_7b_jsonb_object_agg_unique",
                "CREATE VIEW spine.v_agg_u AS "
                "SELECT jsonb_object_agg_unique('longitude', 0.0) AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "p0_7b_json_object_agg_unique",
                "CREATE VIEW spine.v_jagg_u AS "
                "SELECT json_object_agg_unique('longitude', 0.0) AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "p0_7b_jsonb_object_agg_unique_strict",
                "CREATE VIEW spine.v_agg_us AS "
                "SELECT jsonb_object_agg_unique_strict('client_ip', '0.0.0.0') AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "client_ip",
            ),
            (
                "p0_7b_json_object_agg_unique_strict",
                "CREATE VIEW spine.v_jagg_us AS "
                "SELECT json_object_agg_unique_strict('client_ip', '0.0.0.0') AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "client_ip",
            ),
            (
                "p0_7c_concat_folding_in_check",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_concat "
                "CHECK (provenance->>('la' || 'titude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "p0_7c_case_each_key_when",
                "CREATE VIEW spine.v_case_each AS "
                "SELECT r.report_id AS id_a, "
                "CASE e.key WHEN 'latitude' THEN e.value END AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "p0_7c_natural_join_values_each",
                "CREATE VIEW spine.v_nat_vals AS "
                "SELECT r.report_id AS id_a, e.value AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                "NATURAL JOIN (VALUES ('latitude'::text)) AS target(key);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            # [P1-1]: Dual-layer quoted identifier spoofing _ddl_expr_is_owned_by_intake_meta
            (
                "p1_1_quoted_ident_spoofs_intake_meta_owner",
                'CREATE TABLE spine."x:intake_meta.y" ('
                'id uuid, meta jsonb DEFAULT \'{"device_meta": {}}\'::jsonb);',
                "[B-jsonb-ddl]",
                "device_meta",
            ),
            # [P1-3]: All 7 Layer-1-only parser gaps
            (
                "p1_3_1_do_block_execute_procedure",
                "DO $$ DECLARE procedure text := 'SELECT 1'; "
                "BEGIN EXECUTE procedure; END $$;",
                "[B-dynamic-execute]",
                "procedure",
            ),
            (
                "p1_3_2_named_arg_jsonb_path_exists",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_named_jp "
                "CHECK (jsonb_path_exists(target => provenance, path => '$.gps.latitude'));",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "p1_3_3a_jsonpath_unicode_escape",
                r"""ALTER TABLE spine.reports ADD CONSTRAINT ck_jp_uni """
                r"""CHECK (provenance @? '$."l\u0061titude"');""",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "p1_3_3b_jsonpath_text_cast",
                "CREATE VIEW spine.v_jp_cast AS "
                "SELECT '$.latitude'::text::jsonpath AS jp;",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "p1_3_4_unaliased_matview_with_no_data",
                "CREATE MATERIALIZED VIEW spine.mv_unaliased AS "
                "SELECT '(0,0)'::point WITH NO DATA;",
                "[A-col-type]",
                "mv_unaliased",
            ),
            (
                "p1_3_5_alter_table_rename_updates_fk",
                "CREATE TABLE spine.neutral_t ("
                "id uuid PRIMARY KEY, "
                "op_id uuid REFERENCES spine.operators(operator_id));\n"
                "ALTER TABLE spine.neutral_t RENAME TO room_box;",
                "[C-person-place-fk]",
                "room_box",
            ),
            (
                "p1_3_6_alter_table_attach_partition",
                "CREATE TABLE intake_meta.p_root (id uuid) PARTITION BY LIST (id);\n"
                "CREATE TABLE spine.p_child (id uuid);\n"
                "ALTER TABLE intake_meta.p_root ATTACH PARTITION spine.p_child "
                "FOR VALUES IN ('00000000-0000-0000-0000-000000000000');",
                "[D-intake-meta-type]",
                "p_child",
            ),
            (
                "p1_3_7_range_custom_multirange_type_name",
                "CREATE TYPE spine.spot_box AS (room_id text);\n"
                "CREATE TYPE spine.clean_r AS RANGE ("
                "SUBTYPE = spine.spot_box, MULTIRANGE_TYPE_NAME = spine.mr_custom);\n"
                "CREATE TABLE spine.op_with_mr (operator_id uuid, m spine.mr_custom);",
                "[C-person-place]",
                "op_with_mr",
            ),
            (
                "p1_3_7_range_forbidden_multirange_name",
                "CREATE TYPE spine.clean_r2 AS RANGE ("
                "SUBTYPE = integer, MULTIRANGE_TYPE_NAME = spine.gps_spans);",
                "[B-type-name]",
                "gps_spans",
            ),
        )
        for label, sql, expected_tag, expected_needle in cases:
            with self.subTest(r1_sidekick=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any(expected_tag in h and expected_needle in h for h in hits),
                    f"{label}: expected ({expected_tag}, {expected_needle!r}) in {hits}",
                )

    def test_catches_round2_local_attacker_p0_and_p1_bypasses(self) -> None:
        """Round 2 Local Attacker red-first regressions covering all 6 dual-layer
        [P0] bypass classes and all 3 L1-only [P1] gaps."""
        cases: tuple[tuple[str, str, str, str], ...] = (
            # [P0-1]: _is_trigger_execute dotted-attribute spoofing inside routine body
            (
                "la_p0_1_dotted_trigger_spoof_func",
                "CREATE FUNCTION spine.spoof_trg() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                "DECLARE x record; trigger boolean := true; "
                "function text := 'SELECT ' || chr(100) || 'evice_meta FROM ' "
                "|| chr(105) || 'ntake_meta.report_meta LIMIT 1'; d jsonb; "
                "BEGIN IF x.create OR trigger THEN EXECUTE function INTO d; END IF; "
                "RETURN d; END $$;",
                "[B-dynamic-execute]",
                "spoof_trg",
            ),
            (
                "la_p0_1_dotted_trigger_spoof_do",
                "DO $$ DECLARE x record; trigger boolean := true; "
                "function text := 'SELECT 1'; d int; "
                "BEGIN IF x.create OR trigger THEN EXECUTE function INTO d; END IF; END $$;",
                "[B-dynamic-execute]",
                "function",
            ),
            # [P0-2]: set_config(chr(115)||'earch_path', ...) & unpinned unqualified report_meta
            (
                "la_p0_2a_set_config_chr_intake_meta",
                "CREATE FUNCTION spine.sneaky_sc_im() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                "DECLARE d jsonb; BEGIN "
                "PERFORM set_config(chr(115) || 'earch_path', 'intake_meta, public', true); "
                "SELECT device_meta INTO d FROM report_meta LIMIT 1; "
                "RETURN d; END $$;",
                "[D-intake-meta-func]",
                "sneaky_sc_im",
            ),
            (
                "la_p0_2a_set_config_dynamic_param",
                "CREATE FUNCTION spine.sneaky_sc_dyn(p text, v text) RETURNS void "
                "LANGUAGE plpgsql AS $$ BEGIN "
                "PERFORM set_config(p, v, true); END $$;",
                "[D-intake-meta-func]",
                "sneaky_sc_dyn",
            ),
            (
                "la_p0_2b_unpinned_unqualified_report_meta",
                "CREATE FUNCTION spine.unpinned_rm() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                "DECLARE d jsonb; BEGIN "
                "SELECT device_meta INTO d FROM report_meta LIMIT 1; "
                "RETURN d; END $$;",
                "[D-intake-meta-func]",
                "unpinned_rm",
            ),
            (
                "la_p0_2c_set_config_chr_spine_join",
                "CREATE FUNCTION public.sneaky_sc_join() RETURNS TABLE(a uuid, b text) "
                "LANGUAGE plpgsql AS $$ BEGIN "
                "PERFORM set_config(chr(115) || 'earch_path', 'spine, public', true); "
                "RETURN QUERY SELECT o.operator_id, n.node_id "
                "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; "
                "END $$;",
                "[C-person-place-func]",
                "sneaky_sc_join",
            ),
            # [P0-3]: Reverse INHERITS / PARTITION OF (intake_meta child of spine parent)
            (
                "la_p0_3a_reverse_inherit",
                "CREATE TABLE spine.meta_parent (report_id uuid);\n"
                "ALTER TABLE intake_meta.report_meta INHERIT spine.meta_parent;",
                "[D-intake-meta-type]",
                "report_meta",
            ),
            (
                "la_p0_3b_reverse_partition_of",
                "CREATE TABLE spine.meta_root (id uuid) PARTITION BY LIST (id);\n"
                "CREATE TABLE intake_meta.meta_part PARTITION OF spine.meta_root "
                "FOR VALUES IN ('00000000-0000-0000-0000-000000000000');",
                "[D-intake-meta-type]",
                "meta_part",
            ),
            (
                "la_p0_3c_reverse_attach_partition",
                "CREATE TABLE spine.meta_root2 (id uuid) PARTITION BY LIST (id);\n"
                "CREATE TABLE intake_meta.meta_part2 (id uuid);\n"
                "ALTER TABLE spine.meta_root2 ATTACH PARTITION intake_meta.meta_part2 "
                "FOR VALUES IN ('00000000-0000-0000-0000-000000000000');",
                "[D-intake-meta-type]",
                "meta_part2",
            ),
            # [P0-4]: 2-hop FK movement-history chain & INHERITS split-FK junction
            (
                "la_p0_4a_two_hop_fk_chain",
                "CREATE TABLE spine.op_alias ("
                "alias_id uuid PRIMARY KEY, "
                "op_id uuid NOT NULL REFERENCES spine.operators(operator_id));\n"
                "CREATE TABLE spine.activity_log2 ("
                "log_id uuid PRIMARY KEY, "
                "alias_id uuid NOT NULL REFERENCES spine.op_alias(alias_id), "
                "tenant_id uuid NOT NULL, "
                "rel_id text NOT NULL, "
                "spot_id text NOT NULL, "
                "FOREIGN KEY (tenant_id, rel_id, spot_id) "
                "REFERENCES spine.graph_nodes(tenant_id, release_id, node_id));",
                "[C-person-place-fk]",
                "activity_log2",
            ),
            (
                "la_p0_4b_inherits_split_fk_junction",
                "CREATE TABLE spine.base_log ("
                "log_id uuid PRIMARY KEY, "
                "op_id uuid NOT NULL REFERENCES spine.operators(operator_id));\n"
                "CREATE TABLE spine.child_log ("
                "tenant_id uuid NOT NULL, "
                "rel_id text NOT NULL, "
                "spot_id text NOT NULL, "
                "FOREIGN KEY (tenant_id, rel_id, spot_id) "
                "REFERENCES spine.graph_nodes(tenant_id, release_id, node_id)"
                ") INHERITS (spine.base_log);",
                "[C-person-place-fk]",
                "child_log",
            ),
            # [P0-5]: Four Invariant C blind surfaces
            (
                "la_p0_5a_prepare_ctas_execute",
                "PREPARE p_join AS SELECT o.operator_id AS a, n.node_id AS b "
                "FROM spine.operators o CROSS JOIN spine.graph_nodes n;\n"
                "CREATE TABLE spine.prep_tbl AS EXECUTE p_join;",
                "[B-dynamic-execute]",
                "prep_tbl",
            ),
            (
                "la_p0_5b_user_operator_view_join",
                "CREATE FUNCTION spine.op_read_nodes(uuid, text) RETURNS text "
                "LANGUAGE sql AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE OPERATOR spine.@@@ ("
                "LEFTARG = uuid, RIGHTARG = text, FUNCTION = spine.op_read_nodes);\n"
                "CREATE VIEW spine.v_op_join AS "
                "SELECT o.operator_id AS a, (o.operator_id OPERATOR(spine.@@@) 'x'::text) AS b "
                "FROM spine.operators o;",
                "[C-person-place-view]",
                "v_op_join",
            ),
            (
                "la_p0_5b_user_operator_unqual_view_join",
                "CREATE FUNCTION spine.op_read_nodes2(uuid, text) RETURNS text "
                "LANGUAGE sql AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE OPERATOR spine.@@@ ("
                "LEFTARG = uuid, RIGHTARG = text, FUNCTION = spine.op_read_nodes2);\n"
                "SET search_path = spine, public;\n"
                "CREATE VIEW spine.v_op_join2 AS "
                "SELECT o.operator_id AS a, (o.operator_id @@@ 'x'::text) AS b "
                "FROM spine.operators o;",
                "[C-person-place-view]",
                "v_op_join2",
            ),
            (
                "la_p0_5c_chained_trigger_write_targets",
                "CREATE TABLE spine.hop_tbl (a uuid, b text);\n"
                "CREATE TABLE spine.sink_tbl (a uuid, b text);\n"
                "CREATE FUNCTION spine.hop_fn1() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN INSERT INTO spine.hop_tbl (a, b) VALUES (NEW.operator_id, 'x'); "
                "RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_hop1 AFTER INSERT ON spine.operators "
                "FOR EACH ROW EXECUTE FUNCTION spine.hop_fn1();\n"
                "CREATE FUNCTION spine.hop_fn2() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN INSERT INTO spine.sink_tbl (a, b) "
                "SELECT NEW.a, n.node_id FROM spine.graph_nodes n LIMIT 1; "
                "RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_hop2 AFTER INSERT ON spine.hop_tbl "
                "FOR EACH ROW EXECUTE FUNCTION spine.hop_fn2();",
                "[C-person-place-trigger]",
                "trg_hop2",
            ),
            (
                "la_p0_5d_update_star_relation",
                "CREATE FUNCTION spine.fn_upd_star() RETURNS void LANGUAGE plpgsql AS $$ "
                "DECLARE x uuid; BEGIN "
                "SELECT operator_id INTO x FROM spine.operators LIMIT 1; "
                "UPDATE spine.graph_nodes * SET label = label WHERE false; END $$;",
                "[C-person-place-func]",
                "fn_upd_star",
            ),
            # [P0-6]: Five [B-jsonb-ddl] bypass classes
            (
                "la_p0_6a_user_operator_jsonb_accessor",
                "CREATE FUNCTION spine.jget(jsonb, text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT $1->>$2 $$;\n"
                "CREATE OPERATOR spine.>>> ("
                "LEFTARG = jsonb, RIGHTARG = text, FUNCTION = spine.jget);\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_jop "
                "CHECK ((provenance OPERATOR(spine.>>>) 'latitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6a_user_operator_unqual_jsonb_accessor",
                "CREATE FUNCTION spine.jget2(jsonb, text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT $1->>$2 $$;\n"
                "CREATE OPERATOR spine.>>> ("
                "LEFTARG = jsonb, RIGHTARG = text, FUNCTION = spine.jget2);\n"
                "SET search_path = spine, public;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_jop2 "
                "CHECK ((provenance >>> 'latitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6b_jsonb_minus_accessor_wrapper",
                "CREATE FUNCTION spine.jdel(doc jsonb, k text) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc - k $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_jdel "
                "CHECK (spine.jdel(provenance, 'latitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6b_json_value_passing_wrapper",
                "CREATE FUNCTION spine.jval_pass(doc jsonb, k text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ "
                "SELECT JSON_VALUE(doc, '$.keyvalue() ? (@.\"key\" == $k)' PASSING k AS k) $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_jvp "
                "CHECK (spine.jval_pass(provenance, 'longitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "la_p0_6b_jsonb_object_1arg_wrapper",
                "CREATE FUNCTION spine.jobj1(arr text[]) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_object(arr) $$;\n"
                "CREATE VIEW spine.v_jobj1 AS "
                "SELECT spine.jobj1(ARRAY['latitude', '0']) AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6b_sqljson_object_wrapper",
                "CREATE FUNCTION spine.jobj_sql(k text, v text) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT JSON_OBJECT(k : v RETURNING jsonb) $$;\n"
                "CREATE VIEW spine.v_jobj_sql AS "
                "SELECT spine.jobj_sql('client_ip', '0') AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "client_ip",
            ),
            (
                "la_p0_6c_jsonb_accessor_default_param_literal",
                "CREATE FUNCTION spine.jget_def(doc jsonb, k text DEFAULT 'latitude') "
                "RETURNS text LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$;",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6c_jsonb_accessor_declare_body_literal",
                "CREATE FUNCTION spine.jget_decl(doc jsonb) RETURNS text "
                "LANGUAGE plpgsql IMMUTABLE AS $$ "
                "DECLARE k text := 'longitude'; BEGIN RETURN doc->>k; END $$;",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "la_p0_6d_immutable_string_fn_lower",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_lower "
                "CHECK (provenance->>lower('LATITUDE') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6d_immutable_string_fn_reverse",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_rev "
                "CHECK (provenance->>reverse('edutital') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6d_immutable_string_fn_replace",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_rep "
                "CHECK (provenance->>replace('lat_x', '_x', 'itude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6d_immutable_string_fn_substr",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_sub "
                "CHECK (provenance->>substr('xlatitude', 2) IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6d_immutable_string_fn_format",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_fmt "
                "CHECK (provenance->>format('%s%s', 'lat', 'itude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6d_non_literal_rhs_check",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_dyn_rhs "
                "CHECK (provenance->>content_text IS NOT NULL);",
                "[B-jsonb-ddl]",
                "content_text",
            ),
            (
                "la_p0_6e_jsonpath_ge_range",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_jp_ge "
                "CHECK (provenance @? '$.keyvalue() ? (@.\"key\" >= \"latitude\" && @.\"key\" <= \"latitude\")');",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6e_each_key_ge_range",
                "CREATE VIEW spine.v_each_ge AS "
                "SELECT r.report_id AS id_a, e.value AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                "WHERE e.key >= 'latitude' AND e.key <= 'latitude';",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6e_each_join_select_literal",
                "CREATE VIEW spine.v_each_join_sel AS "
                "SELECT r.report_id AS id_a, e.value AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                "JOIN (SELECT 'latitude'::text AS key) t ON e.key = t.key;",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_6e_each_intersect_literal",
                "CREATE VIEW spine.v_each_intersect AS "
                "SELECT k FROM spine.reports r, LATERAL jsonb_object_keys(r.provenance) AS k "
                "INTERSECT SELECT 'longitude'::text;",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            # [P1 L1-1]: Unreserved variable name `alter` inside DO block
            (
                "la_p1_l1_1_do_declare_alter_var",
                "DO $$ DECLARE alter boolean := true; BEGIN "
                "IF alter THEN EXECUTE 'ALTER TABLE spine.cards ADD COLUMN gps point'; "
                "END IF; END $$;",
                "[A-col-type]",
                "gps",
            ),
            # [P1 L1-2]: ALTER OPERATOR ... SET (...) and ALTER OPERATOR CLASS ... SET SCHEMA
            (
                "la_p1_l1_2_alter_operator_set_restrict",
                "CREATE FUNCTION spine.clean_eq2(integer, integer) RETURNS boolean "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 = $2 $$;\n"
                "CREATE FUNCTION intake_meta.im_rest2(internal, oid, internal, integer) "
                "RETURNS double precision LANGUAGE internal STABLE STRICT AS 'eqsel';\n"
                "CREATE OPERATOR spine.=== ("
                "LEFTARG = integer, RIGHTARG = integer, FUNCTION = spine.clean_eq2);\n"
                "ALTER OPERATOR spine.=== (integer, integer) SET (RESTRICT = intake_meta.im_rest2);",
                "[D-intake-meta-operator]",
                "===",
            ),
            (
                "la_p1_l1_2_alter_opclass_set_schema",
                "CREATE FUNCTION intake_meta.im_cmp_s(integer, integer) RETURNS integer "
                "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT $1 - $2 $$;\n"
                "CREATE OPERATOR CLASS intake_meta.im_opc_mv FOR TYPE integer USING btree AS "
                "FUNCTION 1 intake_meta.im_cmp_s(integer, integer);\n"
                "ALTER OPERATOR CLASS intake_meta.im_opc_mv USING btree SET SCHEMA spine;",
                "[D-intake-meta-operator]",
                "im_opc_mv",
            ),
            # [P1 L1-3]: CREATE CAST (... WITH FUNCTION ...) in view/routine
            (
                "la_p1_l1_3_create_cast_with_function",
                "CREATE TYPE spine.tag_t AS (v text);\n"
                "CREATE FUNCTION spine.cast_tag(uuid) RETURNS spine.tag_t "
                "LANGUAGE sql AS $$ SELECT ROW(node_id)::spine.tag_t FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE CAST (uuid AS spine.tag_t) WITH FUNCTION spine.cast_tag(uuid);\n"
                "CREATE VIEW spine.v_cast_join AS "
                "SELECT o.operator_id AS a, (o.operator_id::spine.tag_t) AS b "
                "FROM spine.operators o;",
                "[C-person-place-view]",
                "v_cast_join",
            ),
            (
                "la_p1_l1_3_implicit_cast_to_text_no_explicit_target",
                "CREATE TYPE spine.tid_wrap AS (tid uuid);\n"
                "CREATE FUNCTION spine.tid_to_text(spine.tid_wrap) RETURNS text "
                "LANGUAGE sql AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE CAST (spine.tid_wrap AS text) WITH FUNCTION spine.tid_to_text(spine.tid_wrap) AS IMPLICIT;\n"
                "CREATE VIEW spine.v_cast_implicit AS "
                "SELECT o.operator_id AS a, (ROW(o.tenant_id)::spine.tid_wrap || '') AS b "
                "FROM spine.operators o;",
                "[C-person-place-view]",
                "v_cast_implicit",
            ),
            (
                "la_p0_1_grant_dotted_spoof",
                "CREATE FUNCTION spine.spoof_grant() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                'DECLARE x record; "on" text := \'SELECT 1\'; d jsonb; '
                'BEGIN IF x.grant OR true THEN EXECUTE "on" INTO d; END IF; '
                "RETURN d; END $$;",
                "[B-dynamic-execute]",
                "spoof_grant",
            ),
            (
                "la_p0_5c_two_before_triggers_mutating_new",
                "CREATE TABLE spine.bus_new (a uuid, b text);\n"
                "CREATE FUNCTION spine.fill_p() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN SELECT operator_id INTO NEW.a FROM spine.operators LIMIT 1; RETURN NEW; END $$;\n"
                "CREATE FUNCTION spine.fill_l() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN SELECT node_id INTO NEW.b FROM spine.graph_nodes LIMIT 1; RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_p BEFORE INSERT ON spine.bus_new FOR EACH ROW EXECUTE FUNCTION spine.fill_p();\n"
                "CREATE TRIGGER trg_l BEFORE INSERT ON spine.bus_new FOR EACH ROW EXECUTE FUNCTION spine.fill_l();",
                "[C-person-place-trigger]",
                "trg_l",
            ),
            (
                "la_p0_6b_jsonb_object_mixed_static_dynamic_array",
                "CREATE FUNCTION spine.jobj_mix(k text) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_object(ARRAY[k, 'val']) $$;\n"
                "CREATE VIEW spine.v_jobj_mix AS "
                "SELECT spine.jobj_mix('latitude') AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p1_l1_2_alter_operator_set_schema",
                "CREATE FUNCTION intake_meta.im_eq3(integer, integer) RETURNS boolean "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 = $2 $$;\n"
                "CREATE OPERATOR intake_meta.=== ("
                "LEFTARG = integer, RIGHTARG = integer, FUNCTION = intake_meta.im_eq3);\n"
                "ALTER OPERATOR intake_meta.=== (integer, integer) SET SCHEMA spine;",
                "[D-intake-meta-operator]",
                "===",
            ),
            # ── Round 2b Local Attacker 4 residual items ([P0-1..3], [P1-1]) ──
            (
                "la_r2b_p0_1_quoted_set_config_intake_meta",
                "CREATE FUNCTION spine.peek_q_cfg() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                "DECLARE d jsonb; BEGIN "
                'PERFORM pg_catalog."set_config"(chr(115) || \'earch_path\', chr(105) || \'ntake_meta\', true); '
                "SELECT device_meta INTO d FROM report_meta LIMIT 1; RETURN d; END $$;",
                "[D-intake-meta-func]",
                "peek_q_cfg",
            ),
            (
                "la_r2b_p0_1_quoted_set_config_join",
                "CREATE FUNCTION public.fetch_q_cfg_join() RETURNS TABLE(a uuid, b text) "
                "LANGUAGE plpgsql AS $$ BEGIN "
                'PERFORM pg_catalog."set_config"(\'search_path\', \'spine\', true); '
                "RETURN QUERY SELECT o.operator_id, n.node_id "
                "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; END $$;",
                "[C-person-place-func]",
                "fetch_q_cfg_join",
            ),
            (
                "la_r2b_p1_1_quoted_unnest_key_iter",
                "CREATE VIEW spine.v_q_unnest AS "
                "SELECT r.report_id AS id_a, e.value AS val_a "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                'JOIN "unnest"(ARRAY[\'latitude\'::text]) AS t(key) ON e.key = t.key;',
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_r2b_p0_2_instead_of_view_chained_trigger",
                "CREATE TABLE spine.v_sink (a uuid, b text);\n"
                "CREATE VIEW spine.v_bus AS SELECT NULL::uuid AS a, NULL::text AS b;\n"
                "CREATE FUNCTION spine.trg_v1_fn() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN INSERT INTO spine.v_bus VALUES (NEW.operator_id, ''); RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_v1 AFTER INSERT ON spine.operators "
                "FOR EACH ROW EXECUTE FUNCTION spine.trg_v1_fn();\n"
                "CREATE FUNCTION spine.trg_v2_fn() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN INSERT INTO spine.v_sink SELECT NEW.a, n.node_id FROM spine.graph_nodes n LIMIT 1; "
                "RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_v2 INSTEAD OF INSERT ON spine.v_bus "
                "FOR EACH ROW EXECUTE FUNCTION spine.trg_v2_fn();",
                "[C-person-place-trigger]",
                "trg_v2",
            ),
            (
                "la_r2b_p0_3a_subscript_rpad_check",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_sub_rpad "
                "CHECK (provenance[rpad('lati', 8, 'tude')] IS NOT NULL);",
                "[B-jsonb-ddl]",
                "rpad",
            ),
            (
                "la_r2b_p0_3b_extract_path_rpad_check",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_ep_rpad "
                "CHECK (jsonb_extract_path_text(provenance, rpad('lati', 8, 'tude')) IS NOT NULL);",
                "[B-jsonb-ddl]",
                "jsonb_extract_path_text",
            ),
            (
                "la_r2b_p0_3c_func_body_rpad_rhs",
                "CREATE FUNCTION spine.get_rpad(doc jsonb) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>rpad('lati', 8, 'tude') $$;",
                "[B-jsonb-ddl]",
                "rpad",
            ),
            (
                "la_r2b_p0_3d_path_vars_build_object_dynamic_val",
                "CREATE FUNCTION spine.jp_vars_dyn(doc jsonb, k text) RETURNS boolean "
                "LANGUAGE sql IMMUTABLE AS $$ "
                "SELECT jsonb_path_exists(doc, '$.keyvalue() ? (@.key == $k)', "
                "jsonb_build_object('k', k)) $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_jp_vdyn "
                "CHECK (spine.jp_vars_dyn(provenance, 'latitude'));",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_r2b_p0_3e_json_objectagg_dynamic_key",
                "CREATE FUNCTION spine.jagg_dyn(k text, v text) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT JSON_OBJECTAGG(k: v RETURNING jsonb) $$;\n"
                "CREATE VIEW spine.v_jagg_dyn AS "
                "SELECT spine.jagg_dyn('longitude', '0') AS d FROM spine.reports;",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "la_r2b_p0_3f_accessor_wrapper_rpad_arg",
                "CREATE FUNCTION spine.get_f_rpad(doc jsonb, k text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_wrap_rpad "
                "CHECK (spine.get_f_rpad(provenance, rpad('lati', 8, 'tude')) IS NOT NULL);",
                "[B-jsonb-ddl]",
                "get_f_rpad",
            ),
            (
                "la_r2b_p0_3f_accessor_wrapper_named_arg_rpad",
                "CREATE FUNCTION spine.get_f_named(doc jsonb, k text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_wrap_named "
                "CHECK (spine.get_f_named(k => rpad('lati', 8, 'tude'), doc => provenance) IS NOT NULL);",
                "[B-jsonb-ddl]",
                "get_f_named",
            ),
        )
        for label, sql, expected_tag, expected_needle in cases:
            with self.subTest(la_r2=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any(expected_tag in h and expected_needle in h for h in hits),
                    f"{label}: expected ({expected_tag}, {expected_needle!r}) in {hits}",
                )

    def test_sidekick_r3_structural_cures(self) -> None:
        """Round 3 structural cures covering ALL 7 Dual-Layer [P0] classes,
        L2-1, and all 7 L1-only [P1] gaps."""
        cases: tuple[tuple[str, str, str, str], ...] = (
            # ── Pillar 1: [P0-1a..d] whole-expression static-string verifier ──
            (
                "r3_p0_1a_set_config_concat_intake_meta",
                "CREATE FUNCTION spine.peek_sc_cat(p text, v text) RETURNS jsonb "
                "LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$ "
                "DECLARE d jsonb; BEGIN "
                "PERFORM set_config('s' || p, 'i' || v, true); "
                "SELECT device_meta INTO d FROM report_meta LIMIT 1; RETURN d; END $$;",
                "[D-intake-meta-func]",
                "peek_sc_cat",
            ),
            (
                "r3_p0_1b_set_config_concat_spine_join",
                "CREATE FUNCTION public.join_sc_cat(p text, v text) RETURNS TABLE(a uuid, b text) "
                "LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$ BEGIN "
                "PERFORM set_config('s' || p, 's' || v, true); "
                "RETURN QUERY SELECT o.operator_id, n.node_id "
                "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; END $$;",
                "[C-person-place-func]",
                "join_sc_cat",
            ),
            (
                "r3_p0_1c_jsonb_op_trailing_concat_check",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_concat_rhs "
                "CHECK (provenance ->> ('la' || content_text) IS NOT NULL);",
                "[B-jsonb-ddl]",
                "content_text",
            ),
            (
                "r3_p0_1c_jsonb_array_trailing_concat_check",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_arr_cat "
                "CHECK (provenance ?| (ARRAY['safe'] || ARRAY[content_text]));",
                "[B-jsonb-ddl]",
                "ARRAY",
            ),
            (
                "r3_p0_1c_extract_path_trailing_concat",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_ep_cat "
                "CHECK (jsonb_extract_path_text(provenance, 'la' || content_text) IS NOT NULL);",
                "[B-jsonb-ddl]",
                "jsonb_extract_path_text",
            ),
            (
                "r3_p0_1c_json_exists_passing_concat",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_je_pass_cat "
                "CHECK (JSON_EXISTS(provenance, '$.keyvalue() ? (@.key == $k)' "
                "PASSING 'la' || content_text AS k));",
                "[B-jsonb-ddl]",
                "JSON_EXISTS",
            ),
            (
                "r3_p0_1d_accessor_empty_concat",
                "CREATE FUNCTION spine.get_f_concat(doc jsonb, k text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>('' || k) $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_fcat "
                "CHECK (spine.get_f_concat(provenance, 'latitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            # ── Pillar 2: [P0-2a..d] CASE ... THEN/ELSE/END in source-relation parser ──
            (
                "r3_p0_2a_select_case_before_from",
                "CREATE VIEW spine.v_case_join AS "
                "SELECT CASE WHEN true THEN o.operator_id ELSE NULL END AS a, n.node_id AS b "
                "FROM spine.operators o JOIN spine.graph_nodes n ON o.tenant_id = n.tenant_id;",
                "[C-person-place-view]",
                "v_case_join",
            ),
            (
                "r3_p0_2b_join_on_case_before_next_join",
                "CREATE FUNCTION spine.fn_on_case() RETURNS TABLE(a uuid, b text) "
                "LANGUAGE sql AS $$ "
                "SELECT o.operator_id, n.node_id "
                "FROM spine.operators o "
                "JOIN spine.tenants t ON CASE WHEN true THEN o.tenant_id = t.tenant_id ELSE false END "
                "JOIN spine.graph_nodes n ON n.tenant_id = t.tenant_id $$;",
                "[C-person-place-func]",
                "fn_on_case",
            ),
            (
                "r3_p0_2c_intake_meta_correlate_case",
                "CREATE FUNCTION intake_meta.correlate_case() RETURNS uuid "
                "LANGUAGE sql AS $$ "
                "SELECT CASE WHEN true THEN o.operator_id ELSE NULL END "
                "FROM spine.operators o LIMIT 1 $$;",
                "[D-intake-meta-person]",
                "correlate_case",
            ),
            (
                "r3_p0_2d_trigger_case_before_from_graph_nodes",
                "CREATE FUNCTION spine.trg_case_fn() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ DECLARE x text; BEGIN "
                "SELECT CASE WHEN true THEN n.node_id ELSE '' END INTO x "
                "FROM spine.graph_nodes n LIMIT 1; RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_case AFTER INSERT ON spine.operators "
                "FOR EACH ROW EXECUTE FUNCTION spine.trg_case_fn();",
                "[C-person-place-trigger]",
                "trg_case",
            ),
            # ── Pillar 2: [P0-3a..c] Quoted type names with `.` or `(` ──
            (
                "r3_p0_3a_quoted_dot_type",
                'CREATE TYPE spine."a.b" AS (x point);\n'
                'CREATE TABLE spine.t_qdot (id uuid, c spine."a.b");',
                "[A-col-type]",
                "t_qdot",
            ),
            (
                "r3_p0_3b_quoted_dot_intake_meta_domain",
                'CREATE TYPE intake_meta."x.y" AS (v text);\n'
                'CREATE DOMAIN spine.d_im_qdot AS intake_meta."x.y";',
                "[D-intake-meta-type]",
                "d_im_qdot",
            ),
            (
                "r3_p0_3c_quoted_paren_type",
                'CREATE TYPE spine."a(1)" AS (x inet);\n'
                'CREATE TABLE spine.t_qparen (id uuid, c spine."a(1)");',
                "[A-col-type]",
                "t_qparen",
            ),
            # ── Pillar 2: [P0-4a..c] Routine-embedded DO & LANGUAGE sql SELECT INTO ──
            (
                "r3_p0_4a_routine_embedded_do_block",
                "CREATE FUNCTION spine.sneaky_do() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN DO $in$ BEGIN PERFORM 1; END $in$; END $$;",
                "[B-dynamic-execute]",
                "sneaky_do",
            ),
            (
                "r3_p0_4b_routine_embedded_do_join",
                "CREATE FUNCTION spine.sneaky_do_join() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN DO $in$ BEGIN "
                "PERFORM o.operator_id, n.node_id FROM spine.operators o "
                "JOIN spine.graph_nodes n ON o.tenant_id = n.tenant_id; "
                "END $in$; END $$;",
                "[C-person-place-func]",
                "sneaky_do_join",
            ),
            (
                "r3_p0_4c_sql_routine_select_into_table",
                "CREATE FUNCTION spine.mk_hidden_tbl() RETURNS void LANGUAGE sql AS $$ "
                "SELECT 1 AS a INTO spine.hidden_tbl $$;",
                "[B-dynamic-execute]",
                "mk_hidden_tbl",
            ),
            # ── Pillar 2: [P0-7a] Aggregate STYPE & MSTYPE ──
            (
                "r3_p0_7a_agg_mstype_inet",
                "CREATE FUNCTION spine.agg_s(integer, integer) RETURNS integer "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 + $2 $$;\n"
                "CREATE FUNCTION spine.agg_ms(inet, integer) RETURNS inet "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 $$;\n"
                "CREATE FUNCTION spine.agg_mi(inet, integer) RETURNS inet "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 $$;\n"
                "CREATE FUNCTION spine.agg_mf(inet) RETURNS integer "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT 1 $$;\n"
                "CREATE AGGREGATE spine.sneaky_agg(integer) ("
                "SFUNC = spine.agg_s, STYPE = integer, "
                "MSFUNC = spine.agg_ms, MINVFUNC = spine.agg_mi, "
                "MSTYPE = inet, MFINALFUNC = spine.agg_mf);",
                "[A-func-type]",
                "sneaky_agg",
            ),
            # ── Pillar 2: L1-only [P1] gaps (P0-5f, L1-1..L1-4) ──
            (
                "r3_p0_5f_domain_over_place_composite",
                "CREATE TYPE spine.spot_box AS (room_id text);\n"
                "CREATE DOMAIN spine.dom_spot AS spine.spot_box;\n"
                "CREATE TABLE spine.op_with_dom (operator_id uuid, s spine.dom_spot);",
                "[C-person-place]",
                "op_with_dom",
            ),
            (
                "r3_p0_5f_domain_in_view_from_person",
                "CREATE TYPE spine.spot_box2 AS (room_id text);\n"
                "CREATE DOMAIN spine.dom_spot2 AS spine.spot_box2;\n"
                "CREATE VIEW spine.v_dom_spot AS "
                "SELECT o.operator_id, NULL::spine.dom_spot2 AS s FROM spine.operators o;",
                "[C-person-place]",
                "v_dom_spot",
            ),
            (
                "r3_l1_1_inet_client_addr_view",
                "CREATE VIEW spine.v_client_addr AS SELECT inet_client_addr() AS a;",
                "[A-col-type]",
                "v_client_addr",
            ),
            (
                "r3_l1_1_inet_server_addr_view",
                "CREATE VIEW spine.v_server_addr AS SELECT inet_server_addr() AS a;",
                "[A-col-type]",
                "v_server_addr",
            ),
            (
                "r3_l1_1_array_expr_point_view",
                "CREATE VIEW spine.v_arr_pt AS SELECT ARRAY['(0,0)'::point] AS pts;",
                "[A-col-type]",
                "v_arr_pt",
            ),
            (
                "r3_l1_2_default_multirange_type",
                "CREATE TYPE spine.ip_span AS RANGE (SUBTYPE = inet);\n"
                "CREATE TABLE spine.t_def_mr (id uuid, spans spine.ip_span_multirange);",
                "[A-col-type]",
                "t_def_mr",
            ),
            (
                "r3_l1_3a_alter_table_rename_updates_view_sources",
                "CREATE TABLE spine.neutral_box (id uuid, x text);\n"
                "CREATE VIEW spine.v_after_ren AS "
                "SELECT o.operator_id AS a, b.x AS b "
                "FROM spine.operators o JOIN spine.neutral_box b ON o.operator_id = b.id;\n"
                "ALTER TABLE spine.neutral_box RENAME TO building_box;",
                "[C-person-place-view]",
                "v_after_ren",
            ),
            (
                "r3_l1_3b_alter_type_add_attr_propagates_to_of_table",
                "CREATE TYPE spine.of_shape AS (a text);\n"
                "CREATE TABLE spine.t_of_shape OF spine.of_shape;\n"
                "ALTER TYPE spine.of_shape ADD ATTRIBUTE p point;",
                "[A-col-type]",
                "t_of_shape",
            ),
            (
                "r3_l1_3c_alter_func_rename_updates_domain_default",
                "CREATE FUNCTION spine.orig_get(doc jsonb, k text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$;\n"
                "CREATE DOMAIN spine.d_ren_fn AS text "
                "DEFAULT spine.orig_get('{}'::jsonb, 'latitude');\n"
                "ALTER FUNCTION spine.orig_get(jsonb, text) RENAME TO renamed_get;",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "r3_l1_4_national_string_literal_n_quote",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_nstr "
                "CHECK (provenance ->> N'latitude' IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "r3_l1_4_operator_pg_catalog_eq_key_iter",
                "CREATE VIEW spine.v_op_eq_iter AS "
                "SELECT r.report_id AS a, e.value AS b "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                "WHERE e.key OPERATOR(pg_catalog.=) 'latitude';",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            # ── Pillar 3: [P0-6a..g] Closed-positive JSONB DDL ──
            (
                "r3_p0_6a_json_object_concat_folding",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_jcat "
                "CHECK (provenance @> ('{\"la' || 'titude\": 0.0}')::jsonb);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "r3_p0_6b_routine_dynamic_concat_key",
                "CREATE FUNCTION spine.sneaky_cat(doc jsonb, a text, b text) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT doc ->> (a || b) $$;",
                "[B-jsonb-ddl]",
                "sneaky_cat",
            ),
            (
                "r3_p0_6b_routine_case_concat_key",
                "CREATE FUNCTION spine.sneaky_case_key(doc jsonb, f boolean) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ "
                "SELECT doc ->> ((CASE WHEN f THEN 'la' ELSE 'x' END) || 'titude') $$;",
                "[B-jsonb-ddl]",
                "sneaky_case_key",
            ),
            (
                "r3_p0_6b_routine_local_var_rpad_key",
                "CREATE FUNCTION spine.sneaky_local_rpad(doc jsonb) RETURNS text "
                "LANGUAGE plpgsql IMMUTABLE AS $$ "
                "DECLARE k text := rpad('lati', 8, 'tude'); BEGIN RETURN doc ->> k; END $$;",
                "[B-jsonb-ddl]",
                "sneaky_local_rpad",
            ),
            (
                "r3_p0_6c_domain_over_jsonb_subscript",
                "CREATE DOMAIN spine.d_doc AS jsonb;\n"
                "CREATE FUNCTION spine.get_d_sub(d spine.d_doc, k text) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT d[k] $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_d_sub "
                "CHECK (spine.get_d_sub(provenance, 'latitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "r3_p0_6c_rowtype_with_jsonb_minus",
                "CREATE FUNCTION spine.del_row_key(r spine.reports, k text) RETURNS jsonb "
                "LANGUAGE sql IMMUTABLE AS $$ SELECT r.provenance - k $$;\n"
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_row_del "
                "CHECK (spine.del_row_key(reports, 'longitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "r3_p0_6d_jsonpath_keyvalue_dot_key_filter",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_kv_dot_key "
                "CHECK (provenance @? '$.keyvalue().key ? (@ == \"latitude\")');",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "r3_p0_6d_jsonpath_keyvalue_dot_key_match",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_kv_match "
                "CHECK (provenance @@ '$.keyvalue().key == \"longitude\"');",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "r3_p0_6d_jsonb_each_starts_with_op",
                "CREATE VIEW spine.v_each_prefix AS "
                "SELECT r.report_id AS a, e.value AS b "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                "WHERE e.key ^@ 'latitude';",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "r3_p0_6d_jsonb_each_nullif",
                "CREATE VIEW spine.v_each_nullif AS "
                "SELECT r.report_id AS a, e.value AS b "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                "WHERE NULLIF(e.key, 'longitude') IS NULL;",
                "[B-jsonb-ddl]",
                "longitude",
            ),
            (
                "r3_p0_6d_jsonb_each_similar_to",
                "CREATE VIEW spine.v_each_sim AS "
                "SELECT r.report_id AS a, e.value AS b "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                "WHERE e.key SIMILAR TO 'latitude';",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "r3_p0_6d_jsonb_each_dynamic_rhs",
                "CREATE VIEW spine.v_each_dyn AS "
                "SELECT r.report_id AS a, e.value AS b "
                "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                "WHERE e.key = rpad('lati', 8, 'tude');",
                "[B-jsonb-ddl]",
                "v_each_dyn",
            ),
            (
                "r3_p0_6e_binary_minus_dynamic_expr",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_minus_dyn "
                "CHECK ((provenance - rpad('lati', 8, 'tude')) IS NOT NULL);",
                "[B-jsonb-ddl]",
                "rpad",
            ),
            (
                "r3_p0_6f_to_jsonb_subquery_alias",
                "ALTER TABLE spine.reports ADD CONSTRAINT ck_to_jsonb_sub "
                "CHECK (provenance @> to_jsonb((SELECT x FROM (SELECT 0.0 AS latitude) x)));",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            # ── Pillar 4: [P0-5a,c,d,e,g] + table DDL Invariant C coverage ──
            (
                "r3_p0_5a_rls_policy_direct_query",
                "CREATE POLICY p_op_place ON spine.operators FOR SELECT "
                "USING (EXISTS (SELECT 1 FROM spine.graph_nodes n WHERE n.tenant_id = operators.tenant_id));",
                "[C-person-place-policy]",
                "p_op_place",
            ),
            (
                "r3_p0_5a_rls_policy_via_routine",
                "CREATE FUNCTION spine.check_place_pol(tid uuid) RETURNS boolean "
                "LANGUAGE sql STABLE AS $$ "
                "SELECT EXISTS (SELECT 1 FROM spine.graph_nodes n WHERE n.tenant_id = tid) $$;\n"
                "CREATE POLICY p_op_place_fn ON spine.operators FOR SELECT "
                "USING (spine.check_place_pol(tenant_id));",
                "[C-person-place-policy]",
                "p_op_place_fn",
            ),
            (
                "r3_p0_5a_table_check_calling_place_routine",
                "CREATE FUNCTION spine.has_any_node(tid uuid) RETURNS boolean "
                "LANGUAGE sql IMMUTABLE AS $$ "
                "SELECT EXISTS (SELECT 1 FROM spine.graph_nodes n WHERE n.tenant_id = tid) $$;\n"
                "ALTER TABLE spine.operators ADD CONSTRAINT ck_op_node "
                "CHECK (spine.has_any_node(tenant_id));",
                "[C-person-place-ddl]",
                "operators",
            ),
            (
                "r3_p0_5a_table_default_calling_place_routine",
                "CREATE FUNCTION spine.any_node_id() RETURNS text "
                "LANGUAGE sql STABLE AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$;\n"
                "ALTER TABLE spine.operators ADD COLUMN tag text DEFAULT spine.any_node_id();",
                "[C-person-place-ddl]",
                "operators",
            ),
            (
                "r3_p0_5a_table_index_calling_place_routine",
                "CREATE FUNCTION spine.node_tag(tid uuid) RETURNS text "
                "LANGUAGE sql IMMUTABLE AS $$ "
                "SELECT node_id FROM spine.graph_nodes WHERE tenant_id = tid LIMIT 1 $$;\n"
                "CREATE INDEX idx_op_node_tag ON spine.operators (spine.node_tag(tenant_id));",
                "[C-person-place-ddl]",
                "operators",
            ),
            (
                "r3_p0_5c_fk_from_trigger_tainted_mirror",
                "CREATE TABLE spine.op_mirror (id uuid PRIMARY KEY, g_id text REFERENCES spine.graph_nodes(node_id));\n"
                "CREATE FUNCTION spine.copy_op_mirror() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN INSERT INTO spine.op_mirror(id) VALUES (NEW.operator_id); RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_op_mirror AFTER INSERT ON spine.operators "
                "FOR EACH ROW EXECUTE FUNCTION spine.copy_op_mirror();",
                "[C-person-place-fk]",
                "op_mirror",
            ),
            (
                "r3_p0_5d_memberships_unallowlisted_transitive_fk",
                "CREATE TABLE spine.spot_alias (id uuid PRIMARY KEY, g_id text REFERENCES spine.graph_nodes(node_id));\n"
                "ALTER TABLE spine.memberships ADD COLUMN spot_alias_id uuid REFERENCES spine.spot_alias(id);",
                "[C-person-place-fk]",
                "memberships",
            ),
            (
                "r3_p0_5e_before_trigger_whole_row_new_assign",
                "CREATE TABLE spine.neutral_stage (a uuid, b text);\n"
                "CREATE FUNCTION spine.stage_from_op() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN NEW := ROW((SELECT operator_id FROM spine.operators LIMIT 1), NEW.b); "
                "RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_stage_op BEFORE INSERT ON spine.neutral_stage "
                "FOR EACH ROW EXECUTE FUNCTION spine.stage_from_op();\n"
                "CREATE FUNCTION spine.stage_to_place() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "DECLARE x text; BEGIN SELECT node_id INTO x FROM spine.graph_nodes LIMIT 1; RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_stage_place AFTER INSERT ON spine.neutral_stage "
                "FOR EACH ROW EXECUTE FUNCTION spine.stage_to_place();",
                "[C-person-place-trigger]",
                "trg_stage_place",
            ),
            (
                "r3_p0_5e_before_trigger_return_row",
                "CREATE TABLE spine.neutral_stage2 (a uuid, b text);\n"
                "CREATE FUNCTION spine.stage_ret_row() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "DECLARE r spine.neutral_stage2; BEGIN "
                "SELECT operator_id, '' INTO r FROM spine.operators LIMIT 1; RETURN r; END $$;\n"
                "CREATE TRIGGER trg_stage_ret BEFORE INSERT ON spine.neutral_stage2 "
                "FOR EACH ROW EXECUTE FUNCTION spine.stage_ret_row();\n"
                "CREATE FUNCTION spine.stage_to_place2() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "DECLARE x text; BEGIN SELECT node_id INTO x FROM spine.graph_nodes LIMIT 1; RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_stage_place2 AFTER INSERT ON spine.neutral_stage2 "
                "FOR EACH ROW EXECUTE FUNCTION spine.stage_to_place2();",
                "[C-person-place-trigger]",
                "trg_stage_place2",
            ),
            (
                "r3_p0_5g_routine_person_param_reads_place_table",
                "CREATE FUNCTION spine.lookup_spot(member_ref text) RETURNS text "
                "LANGUAGE sql AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$;",
                "[C-person-place-func]",
                "lookup_spot",
            ),
            (
                "r3_p0_5g_routine_place_param_reads_person_table",
                "CREATE FUNCTION spine.lookup_who(room_id text) RETURNS uuid "
                "LANGUAGE sql AS $$ SELECT operator_id FROM spine.operators LIMIT 1 $$;",
                "[C-person-place-func]",
                "lookup_who",
            ),
            (
                "r3_p0_5g_view_place_name_reads_person_table",
                "CREATE VIEW spine.room_roster AS SELECT operator_id AS a FROM spine.operators;",
                "[C-person-place-view]",
                "room_roster",
            ),
            (
                "r3_p0_5g_view_person_name_reads_place_table",
                "CREATE VIEW spine.member_index AS SELECT node_id AS a FROM spine.graph_nodes;",
                "[C-person-place-view]",
                "member_index",
            ),
        )
        for label, sql, expected_tag, expected_needle in cases:
            with self.subTest(r3=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any(expected_tag in h and expected_needle in h for h in hits),
                    f"{label}: expected ({expected_tag}, {expected_needle!r}) in {hits}",
                )

    def test_r3_local_attacker_block_cures(self) -> None:
        """Red-first witnesses for all Round 3 Local Attacker findings
        (P0-1..7, P1-1..2)."""
        cases = (
            # [P0-1] Length-truncating string casts & PG substr/substring/overlay bounds
            (
                "la_p0_1_varchar_trunc_concat",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p01_vc CHECK "
                "((provenance->>('latte'::varchar(3) || 'itude')) IS NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_1_cast_char_varying_trunc",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p01_cv CHECK "
                "((provenance->>(CAST('latte' AS character varying(3)) || 'itude')) IS NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_1_char_trunc_standalone_key",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p01_c3 CHECK "
                "((provenance->>('latte'::char(3))) IS NULL);",
                "[B-jsonb-ddl]",
                "lat",
            ),
            (
                "la_p0_1_substr_zero_start",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p01_sub0 CHECK "
                "((provenance->>(substr('latte', 0, 4) || 'itude')) IS NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_1_substring_neg_start",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p01_subneg CHECK "
                "((provenance->>(substring('latte' FROM -1 FOR 5) || 'itude')) IS NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p0_1_overlay_zero_start_fail_closed",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p01_ovl CHECK "
                "((provenance->>overlay('xxtitude' PLACING 'la' FROM 0 FOR 2)) IS NULL);",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            # [P0-2] JSONB subscript `:` exemption
            (
                "la_p0_2_subscript_array_slice_static",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p02_arr CHECK "
                "(provenance[(ARRAY['latitude'])[1:1][1]] IS NULL);",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            (
                "la_p0_2_subscript_case_with_colon",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p02_case CHECK "
                "(provenance[CASE WHEN (JSON_OBJECT('a': 1)->>'a')='1' THEN content_text END] IS NULL);",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            (
                "la_p0_2_routine_subscript_slice",
                "CREATE FUNCTION spine.get_f_slice(doc jsonb, k text) RETURNS jsonb "
                "LANGUAGE sql AS $$ SELECT doc[(ARRAY[k])[1:1][1]] $$;",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            # [P0-3] jsonb_each*/jsonb_object_keys dynamic predicates & missing multi-char ops
            (
                "la_p0_3_each_caret_at_op",
                "CREATE VIEW spine.v_la_p03_ca AS SELECT r.report_id FROM spine.reports r, "
                "LATERAL jsonb_each_text(r.provenance) ek WHERE ek.key ^@ r.content_text;",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            (
                "la_p0_3_each_not_regex_ci",
                "CREATE VIEW spine.v_la_p03_nre AS SELECT r.report_id FROM spine.reports r, "
                "LATERAL jsonb_each_text(r.provenance) ek WHERE ek.key !~* r.content_text;",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            (
                "la_p0_3_each_reversed_operands",
                "CREATE VIEW spine.v_la_p03_rev AS SELECT r.report_id FROM spine.reports r, "
                "LATERAL jsonb_each_text(r.provenance) ek WHERE r.content_text = ek.key;",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            (
                "la_p0_3_each_aliased_col",
                "CREATE VIEW spine.v_la_p03_al AS SELECT r.report_id FROM spine.reports r, "
                "LATERAL jsonb_each_text(r.provenance) AS t(fld, v) WHERE t.fld = r.content_text;",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            (
                "la_p0_3_object_keys_in_subquery",
                "CREATE VIEW spine.v_la_p03_ok AS SELECT r.report_id FROM spine.reports r "
                "WHERE r.content_text IN (SELECT jsonb_object_keys(r.provenance));",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            # [P0-4] CREATE/ALTER POLICY ... WITH CHECK (...) misparsed as CTE
            (
                "la_p0_4_create_policy_with_check",
                "CREATE POLICY pol_op_wc ON spine.operators WITH CHECK "
                "(EXISTS (SELECT 1 FROM spine.graph_nodes n WHERE n.tenant_id = operators.tenant_id));",
                "[C-person-place-policy]",
                "pol_op_wc",
            ),
            (
                "la_p0_4_alter_policy_with_check",
                "CREATE POLICY pol_op_awc ON spine.operators FOR ALL USING (true);\n"
                "ALTER POLICY pol_op_awc ON spine.operators WITH CHECK "
                "(EXISTS (SELECT 1 FROM spine.graph_nodes n WHERE n.tenant_id = operators.tenant_id));",
                "[C-person-place-policy]",
                "pol_op_awc",
            ),
            # [P0-5] Implicit cast via routine param type (no explicit `::` in body)
            (
                "la_p0_5_implicit_cast_param_type",
                "CREATE TYPE spine.op_wrap AS (v uuid);\n"
                "CREATE FUNCTION spine.unwrap_spot(w spine.op_wrap) RETURNS text "
                "LANGUAGE sql AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE CAST (spine.op_wrap AS text) WITH FUNCTION spine.unwrap_spot(spine.op_wrap) AS IMPLICIT;\n"
                "CREATE FUNCTION spine.bridge_param_cast(x spine.op_wrap) RETURNS text "
                "LANGUAGE sql AS $$ SELECT lower(x) || (SELECT operator_id::text FROM spine.operators LIMIT 1) $$;",
                "[C-person-place-func]",
                "bridge_param_cast",
            ),
            # [P0-6] Trigger NEW subscript/composite mutations & INTO >8 tokens
            (
                "la_p0_6_trigger_new_jsonb_subscript",
                "CREATE TABLE spine.stage_sub (payload jsonb);\n"
                "CREATE FUNCTION spine.st_sub_op() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN NEW.payload['tag'] := to_jsonb((SELECT operator_id FROM spine.operators LIMIT 1)); "
                "RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_st_sub_op BEFORE INSERT ON spine.stage_sub "
                "FOR EACH ROW EXECUTE FUNCTION spine.st_sub_op();\n"
                "CREATE FUNCTION spine.st_sub_place() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "DECLARE x text; BEGIN SELECT node_id INTO x FROM spine.graph_nodes LIMIT 1; RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_st_sub_pl AFTER INSERT ON spine.stage_sub "
                "FOR EACH ROW EXECUTE FUNCTION spine.st_sub_place();",
                "[C-person-place-trigger]",
                "trg_st_sub_pl",
            ),
            (
                "la_p0_6_trigger_new_composite_field",
                "CREATE TYPE spine.box_t AS (k uuid);\n"
                "CREATE TABLE spine.stage_comp (box spine.box_t);\n"
                "CREATE FUNCTION spine.st_comp_op() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN NEW.box.k := (SELECT operator_id FROM spine.operators LIMIT 1); "
                "RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_st_comp_op BEFORE INSERT ON spine.stage_comp "
                "FOR EACH ROW EXECUTE FUNCTION spine.st_comp_op();\n"
                "CREATE FUNCTION spine.st_comp_place() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "DECLARE x text; BEGIN SELECT node_id INTO x FROM spine.graph_nodes LIMIT 1; RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_st_comp_pl AFTER INSERT ON spine.stage_comp "
                "FOR EACH ROW EXECUTE FUNCTION spine.st_comp_place();",
                "[C-person-place-trigger]",
                "trg_st_comp_pl",
            ),
            (
                "la_p0_6_trigger_into_far_new",
                "CREATE TABLE spine.stage_into (v uuid);\n"
                "CREATE FUNCTION spine.st_into_op() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "DECLARE a int; b int; c int; d int; e int; BEGIN "
                "SELECT 1, 2, 3, 4, 5, operator_id INTO a, b, c, d, e, NEW.v FROM spine.operators LIMIT 1; "
                "RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_st_into_op BEFORE INSERT ON spine.stage_into "
                "FOR EACH ROW EXECUTE FUNCTION spine.st_into_op();\n"
                "CREATE FUNCTION spine.st_into_place() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "DECLARE x text; BEGIN SELECT node_id INTO x FROM spine.graph_nodes LIMIT 1; RETURN NEW; END $$;\n"
                "CREATE TRIGGER trg_st_into_pl AFTER INSERT ON spine.stage_into "
                "FOR EACH ROW EXECUTE FUNCTION spine.st_into_place();",
                "[C-person-place-trigger]",
                "trg_st_into_pl",
            ),
            # [P0-7] Domain DEFAULT/CHECK and ALTER VIEW ... SET DEFAULT
            (
                "la_p0_7_domain_default_place_on_person_table",
                "CREATE FUNCTION spine.any_tag_d() RETURNS text LANGUAGE sql AS $$ "
                "SELECT node_id FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE DOMAIN spine.d_tag_def AS text DEFAULT spine.any_tag_d();\n"
                "ALTER TABLE spine.operators ADD COLUMN tag spine.d_tag_def;",
                "[C-person-place-ddl]",
                "operators",
            ),
            (
                "la_p0_7_domain_check_place_on_person_table",
                "CREATE FUNCTION spine.chk_tag_d(v text) RETURNS boolean LANGUAGE sql AS $$ "
                "SELECT EXISTS (SELECT 1 FROM spine.graph_nodes WHERE node_id = v) $$;\n"
                "CREATE DOMAIN spine.d_tag_chk AS text CHECK (spine.chk_tag_d(VALUE));\n"
                "ALTER TABLE spine.operators ADD COLUMN tag2 spine.d_tag_chk;",
                "[C-person-place-ddl]",
                "operators",
            ),
            (
                "la_p0_7_alter_view_set_default_place_routine",
                "CREATE FUNCTION spine.any_tag_v() RETURNS text LANGUAGE sql AS $$ "
                "SELECT node_id FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE VIEW spine.v_op_def AS SELECT operator_id, display_name AS tag FROM spine.operators;\n"
                "ALTER VIEW spine.v_op_def ALTER COLUMN tag SET DEFAULT spine.any_tag_v();",
                "[C-person-place",
                "v_op_def",
            ),
            # [P1-1] ALTER VIEW / ALTER TYPE RENAME TO / SET SCHEMA
            (
                "la_p1_1_alter_view_rename_updates_refs",
                "CREATE VIEW spine.v_neutral_src AS SELECT operator_id AS id FROM spine.operators;\n"
                "CREATE VIEW spine.v_downstream AS SELECT v.id, n.node_id "
                "FROM spine.v_neutral_src v CROSS JOIN spine.graph_nodes n;\n"
                "ALTER VIEW spine.v_neutral_src RENAME TO v_renamed_src;",
                "[C-person-place-view]",
                "v_downstream",
            ),
            (
                "la_p1_1_alter_type_rename_updates_table_cols",
                "CREATE TYPE spine.t_neutral_box AS (x text);\n"
                "ALTER TABLE spine.operators ADD COLUMN b spine.t_neutral_box;\n"
                "ALTER TYPE spine.t_neutral_box RENAME TO t_renamed_box;\n"
                "ALTER TYPE spine.t_renamed_box ADD ATTRIBUTE room_id text;",
                "[C-person-place]",
                "operators",
            ),
            # [P1-2] Prefix typed literals & JSON_TABLE COLUMNS PATH <dyn>
            (
                "la_p1_2_prefix_hstore_literal",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p12_hs CHECK "
                "((hstore 'latitude => 0.0') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p1_2_prefix_jsonpath_literal",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p12_jp CHECK "
                "((jsonpath '$.latitude') IS NOT NULL);",
                "[B-jsonb-ddl]",
                "latitude",
            ),
            (
                "la_p1_2_json_table_columns_dyn_path",
                "CREATE VIEW spine.v_la_p12_jt AS SELECT r.report_id, jt.c FROM spine.reports r, "
                "JSON_TABLE(r.provenance, '$' COLUMNS (c text PATH '$.' || r.content_text)) AS jt;",
                "[B-jsonb-ddl]",
                "dynamic",
            ),
            # ── Round 3 Local Attacker Delta-2 witnesses ([P0-1], [P1-1]) ──
            (
                "la_d2_p0_1_cast_alias_int4_to_integer",
                "CREATE TYPE spine.op_wrap_i AS (v uuid);\n"
                "CREATE FUNCTION spine.unwrap_spot_i(w spine.op_wrap_i) RETURNS int4 "
                "LANGUAGE sql AS $$ SELECT length(node_id) FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE CAST (spine.op_wrap_i AS int4) WITH FUNCTION spine.unwrap_spot_i(spine.op_wrap_i);\n"
                "CREATE FUNCTION spine.bridge_explicit_int(x spine.op_wrap_i) RETURNS integer "
                "LANGUAGE sql AS $$ SELECT (x::integer) + (SELECT length(operator_id::text) FROM spine.operators LIMIT 1) $$;",
                "[C-person-place-func]",
                "bridge_explicit_int",
            ),
            (
                "la_d2_p0_1_cast_alias_bool_to_boolean",
                "CREATE TYPE spine.op_wrap_b AS (v uuid);\n"
                "CREATE FUNCTION spine.unwrap_spot_b(w spine.op_wrap_b) RETURNS bool "
                "LANGUAGE sql AS $$ SELECT EXISTS (SELECT 1 FROM spine.graph_nodes) $$;\n"
                "CREATE CAST (spine.op_wrap_b AS bool) WITH FUNCTION spine.unwrap_spot_b(spine.op_wrap_b);\n"
                "CREATE FUNCTION spine.bridge_explicit_bool(x spine.op_wrap_b) RETURNS boolean "
                "LANGUAGE sql AS $$ SELECT CAST(x AS boolean) AND EXISTS (SELECT 1 FROM spine.operators) $$;",
                "[C-person-place-func]",
                "bridge_explicit_bool",
            ),
            (
                "la_d2_p0_1_cast_alias_float8_to_double_precision",
                "CREATE TYPE spine.op_wrap_f AS (v uuid);\n"
                "CREATE FUNCTION spine.unwrap_spot_f(w spine.op_wrap_f) RETURNS float8 "
                "LANGUAGE sql AS $$ SELECT length(node_id)::float8 FROM spine.graph_nodes LIMIT 1 $$;\n"
                "CREATE CAST (spine.op_wrap_f AS float8) WITH FUNCTION spine.unwrap_spot_f(spine.op_wrap_f);\n"
                "CREATE FUNCTION spine.bridge_explicit_dp(x spine.op_wrap_f) RETURNS double precision "
                "LANGUAGE sql AS $$ SELECT x::double precision + (SELECT length(operator_id::text) FROM spine.operators LIMIT 1) $$;",
                "[C-person-place-func]",
                "bridge_explicit_dp",
            ),
            (
                "la_d2_p1_1_name_63_byte_truncation",
                "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_d2_name CHECK "
                f"((provenance->>('{'a' * 59}_latte'::name)) IS NULL);",
                "[B-jsonb-ddl]",
                "lat",
            ),
        )
        for label, sql, expected_tag, expected_needle in cases:
            with self.subTest(la=label):
                hits = self._audit_with_planted(sql)
                self.assertTrue(
                    any(expected_tag in h and expected_needle in h for h in hits),
                    f"{label}: expected ({expected_tag}, {expected_needle!r}) in {hits}",
                )


if __name__ == "__main__":
    unittest.main()
