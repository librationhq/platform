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
}


#: Exact landed migrations permitted to use dynamic `EXECUTE` inside a `DO`
#: block (all other dynamic `EXECUTE` statements fail closed in static analysis
#: so dynamically assembled DDL cannot slip past Layer 1).
ALLOWED_DYNAMIC_EXECUTE_DO_MIGRATIONS: frozenset[str] = frozenset({
    "0034_the_type_gate_survives_replica_mode.sql",
    "0109_a_stated_line_may_not_reverse_itself.sql",
})

#: Exact landed `(migration_filename, schema, func_name)` triples permitted to
#: use dynamic `EXECUTE` inside a PL/pgSQL function body (`spine.harden_graph_ri`).
ALLOWED_DYNAMIC_EXECUTE_FUNCTIONS: frozenset[tuple[str, str, str]] = frozenset({
    ("0035_the_ri_hardening_becomes_a_law.sql", "spine", "harden_graph_ri"),
    ("0046_the_hardening_stops_naming_its_tables.sql", "spine", "harden_graph_ri"),
    ("0047_the_hardening_stops_naming_its_schema.sql", "spine", "harden_graph_ri"),
    ("0129_the_hardener_names_its_catalogs.sql", "spine", "harden_graph_ri"),
    ("0135_the_hardener_rechecks_each_pending_trigger.sql", "spine", "harden_graph_ri"),
})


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
    4326)`, `pg_catalog.point[3]`, `inet ARRAY`, `point ARRAY[2]`, `_inet`) to
    its lowercase base type name."""
    s = raw_type.strip().lower()
    # Strip trailing bounded/unbounded array dimensions and `ARRAY` keyword
    while True:
        nxt = re.sub(
            r"(?:\s*\[\s*[0-9\s]*\s*\]|\s+\barray\b(?:\s*\[\s*[0-9\s]*\s*\])?)\s*$",
            "",
            s,
        ).strip()
        if nxt == s:
            break
        s = nxt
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


def is_person_column(name: str) -> bool:
    """True when a column carries a person, member, reporter, operator, seat,
    or contact endpoint identity (excludes aggregate counts and slot indices)."""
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
        # Bare or adjective-prefixed person role nouns (`student`, `actor`,
        # `victim`, `responder`, `staff`, `primary_operator`, ...)
        if toks[-1] in _PERSON_ROLE_NOUNS:
            return True
        if toks[-1] in _PERSON_ID_SUFFIXES and any(t in _PERSON_ROLE_NOUNS for t in toks[:-1]):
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


def _leading_string_at(
    toks: list[tuple[str, str]], start_idx: int
) -> tuple[str | None, int]:
    """Extract a leading string/dollar-quoted literal at `start_idx`, unwrapping
    parentheses and `CAST(<str> AS ...)` wrappers."""
    idx = start_idx
    n = len(toks)
    while idx < n:
        if toks[idx] == ("punct", "("):
            idx += 1
        elif (
            _tok_upper(toks[idx]) == "CAST"
            and idx + 1 < n
            and toks[idx + 1] == ("punct", "(")
        ):
            idx += 2
        else:
            break
    if idx < n and toks[idx][0] in ("string", "dollar_str"):
        return toks[idx][1], idx + 1
    return None, start_idx


def _leading_string(toks: list[tuple[str, str]]) -> str | None:
    val, _ = _leading_string_at(toks, 0)
    return val


def _collect_array_string_elements(
    toks: list[tuple[str, str]], start_idx: int
) -> tuple[list[str], int]:
    """Extract string elements from `ARRAY[...]` (including nested `ARRAY[...]`
    and parenthesized/`CAST(...)` items) or a text-array literal starting at
    `start_idx`. Returns `(elements, next_index)`."""
    n = len(toks)
    while start_idx < n:
        if toks[start_idx] == ("punct", "("):
            start_idx += 1
        elif (
            _tok_upper(toks[start_idx]) == "CAST"
            and start_idx + 1 < n
            and toks[start_idx + 1] == ("punct", "(")
        ):
            start_idx += 2
        else:
            break
    if start_idx >= n:
        return [], start_idx
    if toks[start_idx][0] in ("string", "dollar_str"):
        return _parse_pg_text_array_literal(toks[start_idx][1]), start_idx + 1
    if (
        _tok_upper(toks[start_idx]) == "ARRAY"
        and start_idx + 1 < n
        and toks[start_idx + 1] == ("punct", "[")
    ):
        depth = 1
        j = start_idx + 2
        while j < n and depth > 0:
            if toks[j] == ("punct", "["):
                depth += 1
            elif toks[j] == ("punct", "]"):
                depth -= 1
            j += 1
        inner = toks[start_idx + 2:j - 1]
        elems: list[str] = []
        for part in _split_top_level_commas(inner):
            if not part:
                continue
            sval = _leading_string(part)
            if sval is not None:
                elems.append(sval)
            else:
                nested, _ = _collect_array_string_elements(part, 0)
                elems.extend(nested)
        return elems, j
    return [], start_idx


def _extract_jsonpath_keys(path_str: str) -> list[str]:
    """Extract object member keys from a PostgreSQL SQL/JSON path expression
    (e.g. `$.gps.latitude`, `$."Last_Seen_Location"`, `$.** ? (@.client_ip != null)`)."""
    keys: list[str] = []
    # `.ident` or `."quoted_ident"` (ignoring method calls followed by `(`)
    for m in re.finditer(
        r'\.\s*(?:"([^"\\]*(?:\\.[^"\\]*)*)"|([A-Za-z_][A-Za-z0-9_$]*))(?!\s*\()',
        path_str,
    ):
        key = m.group(1) if m.group(1) is not None else m.group(2)
        if key:
            keys.append(key.replace('\\"', '"'))
    # Bracketed string keys `['key']` / `["key"]`
    for m in re.finditer(r"""\[\s*(?:'([^']+)'|"([^"]+)")\s*\]""", path_str):
        key = m.group(1) if m.group(1) is not None else m.group(2)
        if key:
            keys.append(key)
    return keys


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
            path_s, nxt = _leading_string_at(part, k)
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
                p_str, _ = _leading_string_at(part, idx + 1)
                if p_str:
                    keys.extend(_extract_jsonpath_keys(p_str))
    return keys


def _extract_keys_from_tokens(toks: list[tuple[str, str]]) -> list[str]:
    """Token-based JSONB key extractor covering JSON object & array literals
    (single-quoted and dollar-quoted), `->`/`->>`/`?`/`?|`/`?&`/`#>`/`#>>`/
    `#-`/`@?`/`@@`, PG14+ JSONB subscripting `col['key']`, `ARRAY[...]`,
    `jsonb_build_object`/`json_build_object`, `jsonb_object`/`json_object`,
    PG17/18 SQL/JSON (`JSON_OBJECT`, `JSON_EXISTS`, `JSON_VALUE`, `JSON_QUERY`,
    `JSON_TABLE`), `jsonb_extract_path*`, `jsonb_exists*`, `jsonb_set*`/
    `jsonb_insert`/`jsonb_delete_path`, and SQL/JSON path functions
    (`jsonb_path_exists[_tz]`, `jsonb_path_match[_tz]`, `jsonb_path_query*`)
    recursively."""
    found: list[str] = []
    i = 0
    n = len(toks)
    while i < n:
        kind, val = toks[i]

        # 1. Any JSON object OR array string literal (single-quoted or dollar-quoted)
        if kind in ("string", "dollar_str"):
            stripped = val.lstrip()
            if stripped.startswith(("{", "[")):
                try:
                    parsed = json.loads(val)
                except ValueError:
                    pass
                else:
                    found.extend(_walk_json_keys(parsed))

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
            sub_key = _leading_string(sub_inner)
            if sub_key is not None:
                found.append(sub_key)
            found.extend(_extract_keys_from_tokens(sub_inner))
            i = j
            continue

        # 2. Single-key operators: ->, ->>, ?
        if kind == "op" and val in ("->", "->>", "?") and i + 1 < n:
            sval, _ = _leading_string_at(toks, i + 1)
            if sval is not None:
                found.append(sval)

        # 2b. JSONPath operators: @?, @@
        if kind == "op" and val in ("@?", "@@") and i + 1 < n:
            sval, _ = _leading_string_at(toks, i + 1)
            if sval is not None:
                found.extend(_extract_jsonpath_keys(sval))

        # 3. Array/path operators: ?|, ?&, #>, #>>, #-
        if kind == "op" and val in ("?|", "?&", "#>", "#>>", "#-") and i + 1 < n:
            elems, _ = _collect_array_string_elements(toks, i + 1)
            found.extend(elems)

        # 4. Balanced-parenthesis JSONB / SQL-JSON functions (handles nesting)
        if kind in ("ident", "qident") and i + 1 < n and toks[i + 1] == ("punct", "("):
            fn = val.lower()
            if fn in (
                "jsonb_build_object",
                "json_build_object",
                "jsonb_object",
                "json_object",
                "jsonb_extract_path",
                "jsonb_extract_path_text",
                "json_extract_path",
                "json_extract_path_text",
                "jsonb_exists",
                "jsonb_exists_any",
                "jsonb_exists_all",
                "jsonb_set",
                "jsonb_set_lax",
                "jsonb_insert",
                "jsonb_delete_path",
                "jsonb_path_exists",
                "jsonb_path_exists_tz",
                "jsonb_path_match",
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
            ):
                j = _skip_parens(toks, i + 1)
                inner = toks[i + 2:j - 1]
                args = _split_top_level_commas(inner)
                if fn in ("jsonb_build_object", "json_build_object"):
                    for k_arg in args[0::2]:
                        sval = _leading_string(k_arg)
                        if sval is not None:
                            found.append(sval)
                elif fn in ("jsonb_object", "json_object"):
                    is_sql_json_obj = any(
                        any(
                            t == ("op", ":") or _tok_upper(t) in ("VALUE", "KEY")
                            for t in arg
                        )
                        for arg in args
                    )
                    if is_sql_json_obj:
                        for arg in args:
                            if not arg:
                                continue
                            k_idx = 1 if _tok_upper(arg[0]) == "KEY" else 0
                            sval, _ = _leading_string_at(arg, k_idx)
                            if sval is not None:
                                found.append(sval)
                    elif len(args) >= 2:
                        elems, _ = _collect_array_string_elements(args[0], 0)
                        found.extend(elems)
                    elif len(args) == 1:
                        elems, _ = _collect_array_string_elements(args[0], 0)
                        found.extend(elems[0::2])
                elif fn in (
                    "jsonb_extract_path",
                    "jsonb_extract_path_text",
                    "json_extract_path",
                    "json_extract_path_text",
                ):
                    for p_arg in args[1:]:
                        sval = _leading_string(p_arg)
                        if sval is not None:
                            found.append(sval)
                elif fn == "jsonb_exists" and len(args) >= 2:
                    sval = _leading_string(args[1])
                    if sval is not None:
                        found.append(sval)
                elif fn in (
                    "jsonb_exists_any",
                    "jsonb_exists_all",
                    "jsonb_set",
                    "jsonb_set_lax",
                    "jsonb_insert",
                    "jsonb_delete_path",
                ) and len(args) >= 2:
                    elems, _ = _collect_array_string_elements(args[1], 0)
                    found.extend(elems)
                elif fn in (
                    "jsonb_path_exists",
                    "jsonb_path_exists_tz",
                    "jsonb_path_match",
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
                ) and len(args) >= 2:
                    sval = _leading_string(args[1])
                    if sval is not None:
                        found.extend(_extract_jsonpath_keys(sval))
                elif fn == "json_table":
                    if len(args) >= 2:
                        sval = _leading_string(args[1])
                        if sval is not None:
                            found.extend(_extract_jsonpath_keys(sval))
                    # Scan `COLUMNS (...)` and explicit `PATH '...'` clauses
                    k = 0
                    while k < len(inner):
                        if (
                            _tok_upper(inner[k]) == "COLUMNS"
                            and k + 1 < len(inner)
                            and inner[k + 1] == ("punct", "(")
                        ):
                            end_c = _skip_parens(inner, k + 1)
                            found.extend(
                                _extract_json_table_columns_keys(inner[k + 2:end_c - 1])
                            )
                            k = end_c
                            continue
                        if _tok_upper(inner[k]) == "PATH" and k + 1 < len(inner):
                            p_str, nxt = _leading_string_at(inner, k + 1)
                            if p_str:
                                found.extend(_extract_jsonpath_keys(p_str))
                                k = nxt
                                continue
                        k += 1
                # Recurse into all arguments so nested calls are inspected too
                for arg in args:
                    found.extend(_extract_keys_from_tokens(arg))
                i = j
                continue

        i += 1
    return found


def extract_jsonb_keys_from_expr(expr: str) -> list[str]:
    """Extract JSON object keys from SQL JSONB literals, operators, and
    function calls inside DDL DEFAULT and CHECK clauses."""
    return _extract_keys_from_tokens(tokenize_sql(expr))


# ── Schema Snapshot representation (shared by static & live layers) ───────────

@dataclass
class SchemaSnapshot:
    """Normalized snapshot of every non-system schema object inspected by
    `audit_schema`."""

    # explicit / observed non-system schema names (lowercase)
    schemas: set[str] = field(default_factory=set)
    # (schema, table) -> {col_name: normalized_or_raw_type}
    tables: dict[tuple[str, str], dict[str, str]] = field(default_factory=dict)
    # (schema, view) -> {col_name: type_or_empty}
    views: dict[tuple[str, str], dict[str, str]] = field(default_factory=dict)
    # (schema, view) referencing sequestered `intake_meta` (directly or via func)
    view_intake_meta_refs: set[tuple[str, str]] = field(default_factory=set)
    # (schema, func_name) outside `intake_meta` referencing `intake_meta`
    # (includes functions, procedures, aggregates, and window functions)
    intake_meta_functions: set[tuple[str, str]] = field(default_factory=set)
    # function/procedure/aggregate names defined INSIDE `intake_meta`
    intake_meta_owned_functions: set[str] = field(default_factory=set)
    # (schema, table, trigger_name) crossing the `intake_meta` wall
    intake_meta_triggers: set[tuple[str, str, str]] = field(default_factory=set)
    # (schema, table, rule_name) crossing the `intake_meta` wall
    intake_meta_rules: set[tuple[str, str, str]] = field(default_factory=set)
    # (where_label, expr_text) column defaults / generated / CHECK / index exprs
    # outside `intake_meta` referencing `intake_meta`
    intake_meta_exprs: list[tuple[str, str]] = field(default_factory=list)
    # (where_label, exec_expr) non-allowlisted dynamic EXECUTE in static SQL
    dynamic_execute_violations: list[tuple[str, str]] = field(default_factory=list)
    # installed / created extension names (lowercase)
    extensions: set[str] = field(default_factory=set)
    # custom types, domains & ranges: (schema, type_name) -> (kind, base_type, attrs)
    # where kind in ('domain', 'range', 'composite', 'other')
    custom_types: dict[tuple[str, str], tuple[str, str | None, dict[str, str]]] = field(
        default_factory=dict
    )
    # DDL JSONB defaults, CHECK/EXCLUDE constraints, views, & index expressions
    ddl_exprs: list[tuple[str, str]] = field(default_factory=list)


def _parse_type_ref(raw_type: str) -> tuple[str | None, str]:
    """Extract optional schema qualifier and base type name from a SQL or
    PostgreSQL catalog type spelling, stripping array dimensions and modifiers."""
    s = raw_type.strip()
    while True:
        nxt = re.sub(
            r"(?:\s*\[\s*[0-9\s]*\s*\]|\s+\barray\b(?:\s*\[\s*[0-9\s]*\s*\])?)\s*$",
            "",
            s,
            flags=re.IGNORECASE,
        ).strip()
        if nxt == s:
            break
        s = nxt
    if "(" in s:
        s = s.split("(", 1)[0].strip()
    if "." in s:
        sc, nm = s.rsplit(".", 1)
        return sc.strip().strip('"').lower(), nm.strip().strip('"')
    return None, s.strip().strip('"')


def _lookup_schema_obj(
    mapping: dict[tuple[str, str], object],
    sc: str | None,
    name: str,
    cur_schema: str,
) -> tuple[tuple[str, str], object] | None:
    """Resolve `(sc, name)` against `mapping` (handling exact, lowercase,
    current-schema, `public`, and unique unqualified matches)."""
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
) -> tuple[bool, bool, bool, list[str]]:
    """Recursively resolve composite types, domains, ranges, and implicit
    table/view row-types. Returns `(has_person, has_place, has_person_place_col,
    forbidden_base_types)`."""
    if not raw_type:
        return False, False, False, []
    if visited is None:
        visited = set()

    sc, name = _parse_type_ref(raw_type)
    if sc == "pg_catalog" or not name:
        return False, False, False, []

    has_person = False
    has_place = False
    has_pp_col = False
    forbidden_types: list[str] = []

    # 1. Custom types (composite, domain, range)
    ct_hit = _lookup_schema_obj(snap.custom_types, sc, name, cur_schema)
    if ct_hit is not None:
        (tsc, tname), entry = ct_hit
        key = ("type", tsc, tname)
        if key not in visited:
            visited.add(key)
            tkind, base_type, attrs = entry  # type: ignore[misc]
            if is_person_named_relation(tname):
                has_person = True
            if is_single_column_person_and_place(tname):
                has_pp_col = True
            if base_type:
                if normalize_type_name(base_type) in FORBIDDEN_TYPES:
                    forbidden_types.append(base_type)
                bp, bl, bpp, bft = _resolve_type_traits(base_type, tsc, snap, visited)
                has_person = has_person or bp
                has_place = has_place or bl
                has_pp_col = has_pp_col or bpp
                forbidden_types.extend(bft)
            for aname, atype in attrs.items():
                if is_person_column(aname):
                    has_person = True
                if is_place_column(aname):
                    has_place = True
                if is_single_column_person_and_place(aname):
                    has_pp_col = True
                if atype and normalize_type_name(atype) in FORBIDDEN_TYPES:
                    forbidden_types.append(atype)
                ap, al, app, aft = _resolve_type_traits(atype, tsc, snap, visited)
                has_person = has_person or ap
                has_place = has_place or al
                has_pp_col = has_pp_col or app
                forbidden_types.extend(aft)
        return has_person, has_place, has_pp_col, forbidden_types

    # 2. Implicit table or view row-type (e.g. `spine.graph_nodes`, `spine.operators`)
    for rel_kind, mapping in (("table", snap.tables), ("view", snap.views)):
        rel_hit = _lookup_schema_obj(mapping, sc, name, cur_schema)
        if rel_hit is not None:
            (rsc, rname), cols = rel_hit
            key = (rel_kind, rsc, rname)
            if key not in visited:
                visited.add(key)
                if is_person_named_relation(rname):
                    has_person = True
                if is_place_column(rname):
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
                    cp, cl, cpp, cft = _resolve_type_traits(ctype, rsc, snap, visited)
                    has_person = has_person or cp
                    has_place = has_place or cl
                    has_pp_col = has_pp_col or cpp
                    forbidden_types.extend(cft)
            return has_person, has_place, has_pp_col, forbidden_types

    return has_person, has_place, has_pp_col, forbidden_types


def _ddl_expr_is_owned_by_intake_meta(where: str) -> bool:
    """True when a `ddl_exprs` label belongs to an object inside `intake_meta`."""
    low = where.lower()
    return (
        ":intake_meta." in low
        or ":domain intake_meta." in low
        or ":view intake_meta." in low
        or ":ctas intake_meta." in low
        or ":index intake_meta." in low
        or ":rule intake_meta." in low
        or ":trigger intake_meta." in low
    )


def audit_schema(
    snap: SchemaSnapshot,
    *,
    require_allowlist_present: bool = True,
) -> list[str]:
    """Run ALL four no-person-location invariants over `snap`.
    Returns a sorted list of violation messages (empty == clean)."""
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

    for (sc, tname), (tkind, base_type, attrs) in sorted(snap.custom_types.items()):
        if normalize_type_name(tname) in FORBIDDEN_TYPES:
            violations.append(
                f"[A-type] forbidden spatial/location custom type {sc}.{tname}"
            )
        if reason := check_forbidden_name(tname):
            violations.append(
                f"[B-type-name] custom type {sc}.{tname}: {reason}"
            )
        if base_type and normalize_type_name(base_type) in FORBIDDEN_TYPES:
            tag = "[A-range]" if tkind == "range" else "[A-domain]"
            violations.append(
                f"{tag} {tkind} {sc}.{tname} wraps forbidden type {base_type!r}"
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
            if is_single_column_person_and_place(attr_name):
                violations.append(
                    f"[C-person-place-col] composite type {sc}.{tname}.{attr_name} "
                    "encodes both person and place in one attribute"
                )
            a_person = is_person_column(attr_name)
            a_place = is_place_column(attr_name)
            if attr_type:
                tp, tl, tpp, tft = _resolve_type_traits(attr_type, sc, snap)
                if tft:
                    violations.append(
                        f"[A-composite] {sc}.{tname}.{attr_name} transitively wraps "
                        f"forbidden type {tft[0]!r}"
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
        if (
            comp_person_attrs
            or is_person_named_relation(tname)
            or is_person_named_relation(sc)
        ) and comp_place_attrs:
            who = comp_person_attrs or [f"<type:{sc}.{tname}>"]
            violations.append(
                f"[C-person-place] composite type {sc}.{tname} combines person "
                f"{who} with place/location attributes {comp_place_attrs}"
            )

    def _audit_relation(kind: str, sc: str, rname: str, cols: dict[str, str]) -> None:
        if reason := check_forbidden_name(rname):
            violations.append(f"[B-{kind}-name] {sc}.{rname}: {reason}")

        person_cols: list[str] = []
        place_cols: list[str] = []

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
            # Sequestration of `device_meta` to `intake_meta.report_meta` only
            raw_t, stripped_t = _token_variants(cname)
            if (("device", "meta") in (raw_t, stripped_t)) and (
                kind != "table" or (sc, rname) != SEQUESTERED_DEVICE_META_TABLE
            ):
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
                tp, tl, tpp, tft = _resolve_type_traits(ctype, sc, snap)
                if tft:
                    violations.append(
                        f"[A-col-type] {kind} {sc}.{rname}.{cname} uses type {ctype!r} "
                        f"wrapping forbidden type {tft[0]!r}"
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

        # Invariant C: person-identifying (by column, relation, OR schema name) + place co-occurrence
        rel_is_person = is_person_named_relation(rname) or is_person_named_relation(sc)
        rel_is_place = is_place_column(rname)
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

    # ── Invariant B (JSONB defaults, CHECK/EXCLUDE, views, & indexes) + Invariant D exprs ──
    for where, expr in snap.ddl_exprs:
        expr_toks = tokenize_sql(expr)
        for key in _extract_keys_from_tokens(expr_toks):
            if reason := check_forbidden_name(key):
                violations.append(f"[B-jsonb-ddl] {where}: JSONB key {key!r}: {reason}")
        if not _ddl_expr_is_owned_by_intake_meta(where) and _statement_references_intake_meta(
            expr_toks,
            intake_meta_functions=snap.intake_meta_functions,
            intake_meta_owned_functions=snap.intake_meta_owned_functions,
        ):
            violations.append(
                f"[D-intake-meta-expr] {where}: DDL expression references "
                "sequestered schema `intake_meta`"
            )

    # ── Static fail-closed dynamic EXECUTE audit ([P1-1 (1i)]) ───────────────
    for where, exec_expr in snap.dynamic_execute_violations:
        violations.append(
            f"[B-dynamic-execute] {where}: unallowlisted dynamic EXECUTE "
            f"({exec_expr!r}) bypasses static DDL inspection"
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
    for where, _expr in snap.intake_meta_exprs:
        violations.append(
            f"[D-intake-meta-expr] {where}: DDL expression references "
            "sequestered schema `intake_meta`"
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


def tokenize_sql(text: str) -> list[tuple[str, str]]:
    """PostgreSQL-aware lexer yielding `(kind, value)` tokens.
    Strips `--` line comments and nested `/* /* */ */` block comments while
    honouring double-quoted and `U&"..."` Unicode-escaped identifiers (with
    optional `UESCAPE`), single-quoted / `E'...'` C-escaped / `U&'...'`
    Unicode-escaped strings (with ISO multi-line continuation), and
    `$tag$...$tag$` dollar-quoted blocks."""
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
        elif c == "'" or (c in ("E", "e") and i + 1 < n and text[i + 1] == "'"):
            escaped = c in ("E", "e")
            qpos = i + 1 if escaped else i
            val, j = _read_pg_string(text, qpos, escaped=escaped)
            tokens.append(("string", val))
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
            if text[i:i + 3] in ("->>", "#>>"):
                tokens.append(("op", text[i:i + 3]))
                i += 3
            elif text[i:i + 2] in (
                "->", "#>", "#-", "?|", "?&", "@?", "@@", "::", ":=", "<>", "!=", "<=", ">=",
            ):
                tokens.append(("op", text[i:i + 2]))
                i += 2
            else:
                tokens.append(("op", c))
                i += 1
    return tokens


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
        low = entry.strip().lower()
        if low and low != "$user":
            return low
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
        return first.lower(), second, idx + 3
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
            out.append(t[1].lower() if t[0] == "ident" else t[1])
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

    # 4. Constructor / PostGIS function call: `[schema.]fn(...)`
    fn_idx = None
    if len(toks) >= 3 and toks[0][0] in ("ident", "qident") and toks[1] == ("punct", "("):
        if _skip_parens(toks, 1) == len(toks):
            fn_idx = 0
    elif (
        len(toks) >= 5
        and toks[0][0] in ("ident", "qident")
        and toks[1] == ("punct", ".")
        and toks[2][0] in ("ident", "qident")
        and toks[3] == ("punct", "(")
        and _skip_parens(toks, 3) == len(toks)
    ):
        fn_idx = 2
    if fn_idx is not None:
        fn = (_tok_name(toks[fn_idx]) or "").lower()
        if fn in FORBIDDEN_TYPES:
            return fn
        if fn.startswith("st_"):
            return "geometry"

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
        sc = (_tok_name(toks[0]) or "").lower()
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
                if first_u in ("SELECT", "WITH", "TABLE"):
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
            # Skip ON condition until next JOIN / comma / stop word at depth 0
            i += 1
            while i < n:
                if toks[i] == ("punct", "("):
                    i = _skip_parens(toks, i)
                    continue
                if _tok_upper(toks[i]) in ("JOIN", "INNER", "LEFT", "RIGHT", "FULL", "CROSS", "NATURAL") or _tok_upper(toks[i]) in stop_words or toks[i] == ("punct", ","):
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


def _extract_view_columns(
    explicit_cols: list[str],
    query_toks: list[tuple[str, str]],
    snap: SchemaSnapshot | None = None,
    default_schema: str = "public",
    parent_ctes: dict[str, dict[str, str]] | None = None,
) -> dict[str, str]:
    """Extract exposed column names and inferred types from a CREATE VIEW (or
    SELECT INTO / CTAS / subquery) statement, skipping leading `WITH [RECURSIVE]`
    CTEs, expanding `*` / `alias.*` against CTEs/subqueries/tables/views, and
    preserving inferred cast/column types even when `explicit_cols` renames them."""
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

    # 2. Handle `TABLE [ONLY] <rel>` shorthand (e.g. `CREATE VIEW v AS TABLE spine.memberships`)
    if i < n and _tok_upper(query_toks[i]) == "TABLE" and snap is not None:
        t_idx = i + 1
        if t_idx < n and _tok_upper(query_toks[t_idx]) == "ONLY":
            t_idx += 1
        if t_idx < n and query_toks[t_idx][0] in ("ident", "qident"):
            sc, rel, _ = _parse_qualified(
                query_toks, t_idx, default_schema=default_schema
            )
            src_cols = snap.tables.get((sc, rel)) or snap.views.get((sc, rel)) or {}
            if explicit_cols:
                src_types = list(src_cols.values())
                return {
                    c: (src_types[idx] if idx < len(src_types) else "")
                    for idx, c in enumerate(explicit_cols)
                }
            return dict(src_cols)

    # 2b. Locate the outer SELECT
    sel_idx = None
    for idx in range(i, n):
        if _tok_upper(query_toks[idx]) == "SELECT":
            sel_idx = idx + 1
            break
    if sel_idx is None:
        return {c: "" for c in explicit_cols} if explicit_cols else {}

    # Skip DISTINCT [ON (...)]
    if sel_idx < n and _tok_upper(query_toks[sel_idx]) == "DISTINCT":
        sel_idx += 1
        if sel_idx < n and _tok_upper(query_toks[sel_idx]) == "ON":
            sel_idx += 1
            if sel_idx < n and query_toks[sel_idx] == ("punct", "("):
                sel_idx = _skip_parens(query_toks, sel_idx)

    # 3. Collect projection list up to top-level FROM / WHERE / UNION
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

    aliases = (
        _parse_from_aliases(query_toks[sel_idx:], snap, cte_cols, default_schema)
        if snap is not None
        else {}
    )

    ordered_cols: list[tuple[str, str]] = []
    for item in _split_top_level_commas(proj):
        if not item:
            continue
        # Handle bare `*`
        if len(item) == 1 and item[0] == ("op", "*"):
            seen_rel_objs: list[dict[str, str]] = []
            for rel_cols in aliases.values():
                if not any(rel_cols is prev for prev in seen_rel_objs):
                    seen_rel_objs.append(rel_cols)
                    for k, v in rel_cols.items():
                        ordered_cols.append((k, v))
            continue
        # Handle `alias.*` and schema-qualified `schema.table.*`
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
                sc = (_tok_name(item[-5]) or "").lower()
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
        expr_slice = item[:as_pos] if as_pos != -1 else item
        inferred_type = _infer_expr_type(expr_slice, aliases, snap, default_schema)
        if alias:
            ordered_cols.append((alias, inferred_type))
        elif item[-1][0] in ("ident", "qident"):
            cname = _tok_name(item[-1])
            if cname:
                ordered_cols.append((cname, inferred_type))
        else:
            ordered_cols.append(("", inferred_type))

    if explicit_cols:
        return {
            c: (ordered_cols[idx][1] if idx < len(ordered_cols) else "")
            for idx, c in enumerate(explicit_cols)
        }
    return {cname: ctype for cname, ctype in ordered_cols if cname}


def _statement_references_intake_meta(
    toks: list[tuple[str, str]],
    *,
    intake_meta_tables: set[str] | None = None,
    intake_meta_in_search_path: bool = False,
    intake_meta_functions: set[tuple[str, str]] | None = None,
    intake_meta_owned_functions: set[str] | None = None,
    default_schema: str = "public",
    scan_string_literals: bool = False,
) -> bool:
    """True when `toks` references `intake_meta.<obj>`, or references an
    unqualified `intake_meta` table/function while `intake_meta` is on
    `search_path`, or calls a function known to read `intake_meta`."""
    n = len(toks)
    for idx in range(n):
        # 1. Qualified `intake_meta.<obj>`
        if (
            idx + 2 < n
            and (_tok_name(toks[idx]) or "").lower() == "intake_meta"
            and toks[idx + 1] == ("punct", ".")
            and toks[idx + 2][0] in ("ident", "qident")
        ):
            return True
        # 2. Unqualified `intake_meta` table name when `intake_meta` is in search_path
        if (
            intake_meta_in_search_path
            and intake_meta_tables
            and toks[idx][0] in ("ident", "qident")
            and (_tok_name(toks[idx]) or "") in intake_meta_tables
        ):
            return True
        # 2b. Unqualified call to a function owned by `intake_meta` when on search_path
        if (
            intake_meta_in_search_path
            and intake_meta_owned_functions
            and toks[idx][0] in ("ident", "qident")
            and idx + 1 < n
            and toks[idx + 1] == ("punct", "(")
            and (_tok_name(toks[idx]) or "") in intake_meta_owned_functions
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
                sc = (_tok_name(toks[idx]) or "").lower()
                fn = _tok_name(toks[idx + 2]) or ""
                if (sc, fn) in intake_meta_functions:
                    return True
            elif idx + 1 < n and toks[idx + 1] == ("punct", "("):
                fn = _tok_name(toks[idx]) or ""
                if (default_schema, fn) in intake_meta_functions or any(
                    f == fn for _s, f in intake_meta_functions
                ):
                    return True
        # 4. String literals inside PL/pgSQL functions (e.g. `q := 'SELECT ... FROM intake_meta.report_meta'; EXECUTE q;`)
        if (
            scan_string_literals
            and toks[idx][0] in ("string", "dollar_str")
        ):
            low = toks[idx][1].lower()
            should_scan = "intake_meta." in low or (
                intake_meta_in_search_path
                and bool(intake_meta_tables)
                and any(t in low for t in intake_meta_tables)
            )
            if should_scan and _statement_references_intake_meta(
                tokenize_sql(toks[idx][1]),
                intake_meta_tables=intake_meta_tables,
                intake_meta_in_search_path=intake_meta_in_search_path,
                intake_meta_functions=intake_meta_functions,
                intake_meta_owned_functions=intake_meta_owned_functions,
                default_schema=default_schema,
                scan_string_literals=False,
            ):
                return True
        # 5. Direct `EXECUTE '...'`
        if (
            _tok_upper(toks[idx]) == "EXECUTE"
            and idx + 1 < n
            and toks[idx + 1][0] in ("string", "dollar_str")
        ):
            if _statement_references_intake_meta(
                tokenize_sql(toks[idx + 1][1]),
                intake_meta_tables=intake_meta_tables,
                intake_meta_in_search_path=intake_meta_in_search_path,
                intake_meta_functions=intake_meta_functions,
                intake_meta_owned_functions=intake_meta_owned_functions,
                default_schema=default_schema,
                scan_string_literals=False,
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
    Returns the new schema list, or None if not a search_path/schema SET."""
    i = 1
    if i < len(stmt) and _tok_upper(stmt[i]) in ("SESSION", "LOCAL"):
        i += 1
    if i >= len(stmt):
        return None
    u = _tok_upper(stmt[i])
    if u == "SCHEMA":
        i += 1
        if i < len(stmt) and stmt[i][0] in ("string", "ident", "qident"):
            return [stmt[i][1].lower()]
        return None
    if u != "SEARCH_PATH":
        return None
    i += 1
    if i < len(stmt) and (_tok_upper(stmt[i]) == "TO" or stmt[i] == ("op", "=")):
        i += 1
    if i < len(stmt) and _tok_upper(stmt[i]) == "DEFAULT":
        return ["public"]
    # Stop before function-option keywords (`AS`, `BEGIN`, `LANGUAGE`, etc.)
    end = i
    while end < len(stmt):
        if _tok_upper(stmt[end]) in _SEARCH_PATH_STOP_WORDS:
            break
        end += 1
    schemas: list[str] = []
    for part in _split_top_level_commas(stmt[i:end]):
        if not part:
            continue
        if part[0][0] in ("ident", "qident", "string"):
            schemas.append(part[0][1].lower())
    return schemas or ["public"]


def _extract_static_string_expr(expr_toks: list[tuple[str, str]]) -> str | None:
    """If `expr_toks` is a static SQL string literal (optionally wrapped in
    parentheses, `CAST(... AS text)`, or `::text`/`::varchar` cast), return the
    string value; otherwise return None (dynamic expression)."""
    toks = list(expr_toks)
    while toks:
        # Unwrap enclosing `(...)`
        if len(toks) >= 2 and toks[0] == ("punct", "(") and _skip_parens(toks, 0) == len(toks):
            toks = toks[1:-1]
            continue
        # Unwrap `CAST(<inner> AS <type>)`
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
        # Strip trailing `::type` cast on a single string/parenthesized expr
        d = 0
        cast_pos = -1
        for j, t in enumerate(toks):
            if t == ("punct", "("):
                d += 1
            elif t == ("punct", ")"):
                d = max(0, d - 1)
            elif d == 0 and t == ("op", "::"):
                cast_pos = j
        if cast_pos > 0:
            after = toks[cast_pos + 1:]
            if after and all(t[0] in ("ident", "qident") or t == ("punct", ".") for t in after):
                toks = toks[:cast_pos]
                continue
        break
    if len(toks) == 1 and toks[0][0] in ("string", "dollar_str"):
        return toks[0][1]
    return None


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


def _unwrap_plpgsql_ddl(
    stmt: list[tuple[str, str]],
    *,
    source: str,
    snap: SchemaSnapshot,
    allow_dynamic_execute: bool = False,
) -> list[list[tuple[str, str]]]:
    """Unwrap PL/pgSQL block wrappers (`BEGIN`, `IF ... THEN`, `ELSE`, `LOOP`,
    `SET search_path`, and static `EXECUTE ('...')`) inside a `DO $$ ... $$`
    body so embedded DDL statements reach the normal SQL parser. Fails closed
    on any non-allowlisted dynamic `EXECUTE` (variable, `format(...)`, `||`)."""
    if not stmt:
        return []
    u0 = _tok_upper(stmt[0])
    if u0 in ("CREATE", "ALTER", "DROP", "DO", "SET", "RESET"):
        return [stmt]
    out: list[list[tuple[str, str]]] = []
    i = 0
    n = len(stmt)
    while i < n:
        ui = _tok_upper(stmt[i])
        if ui in ("CREATE", "ALTER", "DROP", "DO", "SET", "RESET"):
            if ui == "DO" and not (
                i + 1 < n
                and (
                    stmt[i + 1][0] in ("dollar_str", "string")
                    or _tok_upper(stmt[i + 1]) == "LANGUAGE"
                )
            ):
                i += 1
                continue
            out.append(stmt[i:])
            return out
        if ui == "EXECUTE":
            prev_u = _tok_upper(stmt[i - 1]) if i > 0 else None
            next_u = _tok_upper(stmt[i + 1]) if i + 1 < n else None
            if prev_u in ("GRANT", "REVOKE") or next_u in ("FUNCTION", "PROCEDURE", "ON"):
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
) -> None:
    """Fail closed on any non-allowlisted dynamic `EXECUTE` inside a PL/pgSQL
    function body."""
    if (base_source, fsc, fname) in ALLOWED_DYNAMIC_EXECUTE_FUNCTIONS:
        return
    for stmt in _split_statements(body_toks):
        n = len(stmt)
        for idx, tok in enumerate(stmt):
            if _tok_upper(tok) != "EXECUTE":
                continue
            prev_u = _tok_upper(stmt[idx - 1]) if idx > 0 else None
            next_u = _tok_upper(stmt[idx + 1]) if idx + 1 < n else None
            if prev_u in ("GRANT", "REVOKE") or next_u in ("FUNCTION", "PROCEDURE", "ON"):
                continue
            exec_expr = _extract_execute_expr(stmt, idx)
            if exec_expr and _extract_static_string_expr(exec_expr) is None:
                snap.dynamic_execute_violations.append(
                    (f"{base_source}:func {fsc}.{fname}", _render_tokens(exec_expr))
                )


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

        # Handle `SELECT ... INTO [TEMP|UNLOGGED] [TABLE] <tbl> FROM ...`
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
                    if tu == "FROM":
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
                    snap.ddl_exprs.append(
                        (f"{source}:ctas {t_sc}.{t_name}", _render_tokens(query_without_into))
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
                        sc_name = (_tok_name(stmt[i]) or "").lower()
                        i += 1
                else:
                    sc_name = (_tok_name(stmt[i]) or "").lower()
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
                        if (ty_sc, ty_name) in snap.custom_types:
                            cols.update(snap.custom_types[(ty_sc, ty_name)][2])

                # Check for CTAS: `CREATE TABLE t [(cols)] [USING ...] [WITH (...)] AS <query>`
                ctas_as_idx = _find_ctas_as_index(stmt, i)
                if ctas_as_idx is not None:
                    ctas_explicit: list[str] = []
                    if i < ctas_as_idx and stmt[i] == ("punct", "("):
                        j = _skip_parens(stmt, i)
                        for part in _split_top_level_commas(stmt[i + 1:j - 1]):
                            if part and _tok_name(part[0]):
                                ctas_explicit.append(_tok_name(part[0]) or "")
                    query_toks = stmt[ctas_as_idx + 1:]
                    cols.update(
                        _extract_view_columns(
                            ctas_explicit, query_toks, snap=snap, default_schema=def_sc
                        )
                    )
                    rendered_q = _render_tokens(query_toks)
                    snap.ddl_exprs.append((f"{source}:ctas {schema}.{tname}", rendered_q))
                    if schema != "intake_meta" and _statement_references_intake_meta(
                        query_toks,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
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
                            continue
                        if first_u in _TABLE_CONSTRAINT_STARTS:
                            rendered = _render_tokens(item)
                            snap.ddl_exprs.append((f"{source}:{schema}.{tname}", rendered))
                            if schema != "intake_meta" and _statement_references_intake_meta(
                                item,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                default_schema=def_sc,
                            ):
                                snap.intake_meta_exprs.append(
                                    (f"{source}:{schema}.{tname}", rendered)
                                )
                            continue
                        cname = _tok_name(item[0])
                        if cname:
                            ctype, rest = _parse_col_type_and_rest(item[1:])
                            cols[cname] = ctype
                            if rest:
                                rendered = _render_tokens(rest)
                                snap.ddl_exprs.append(
                                    (f"{source}:{schema}.{tname}.{cname}", rendered)
                                )
                                if schema != "intake_meta" and _statement_references_intake_meta(
                                    rest,
                                    intake_meta_tables=im_tables,
                                    intake_meta_in_search_path=("intake_meta" in active_sp),
                                    intake_meta_functions=snap.intake_meta_functions,
                                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                    default_schema=def_sc,
                                ):
                                    snap.intake_meta_exprs.append(
                                        (f"{source}:{schema}.{tname}.{cname}", rendered)
                                    )
                    i = j
                    # Handle trailing `INHERITS (parent1, parent2, ...)`
                    for k in range(i, len(stmt)):
                        if (
                            _tok_upper(stmt[k]) == "INHERITS"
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
                            break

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
                query_toks = stmt[i + 1:] if i < len(stmt) else []
                snap.views[(schema, vname)] = _extract_view_columns(
                    explicit_cols, query_toks, snap=snap, default_schema=def_sc
                )
                if query_toks:
                    snap.ddl_exprs.append(
                        (f"{source}:view {schema}.{vname}", _render_tokens(query_toks))
                    )
                if _statement_references_intake_meta(
                    query_toks,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in active_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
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
                rest = stmt[i:]
                if fsc == "intake_meta":
                    snap.intake_meta_owned_functions.add(fname)
                    continue
                # Inspect header/signature, `BEGIN ATOMIC ... END` / `RETURN ...`, and `SET search_path`
                fn_sp = list(active_sp)
                for idx in range(len(rest) - 2):
                    if _tok_upper(rest[idx]) == "SET":
                        parsed = _parse_set_search_path(rest[idx:])
                        if parsed is not None:
                            fn_sp = parsed
                refs_im = _statement_references_intake_meta(
                    rest,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in fn_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    default_schema=_default_schema(fn_sp),
                    scan_string_literals=True,
                )
                # Also tokenize any dollar-quoted or single-quoted body string
                for idx, tok in enumerate(rest):
                    if tok[0] in ("dollar_str", "string") and (
                        idx > 0 and _tok_upper(rest[idx - 1]) == "AS"
                    ):
                        body_toks = tokenize_sql(tok[1])
                        _audit_function_body_dynamic_execute(
                            body_toks,
                            base_source=base_source,
                            fsc=fsc,
                            fname=fname,
                            snap=snap,
                        )
                        if not refs_im and _statement_references_intake_meta(
                            body_toks,
                            intake_meta_tables=im_tables,
                            intake_meta_in_search_path=("intake_meta" in fn_sp),
                            intake_meta_functions=snap.intake_meta_functions,
                            intake_meta_owned_functions=snap.intake_meta_owned_functions,
                            default_schema=_default_schema(fn_sp),
                            scan_string_literals=True,
                        ):
                            refs_im = True
                if refs_im:
                    snap.intake_meta_functions.add((fsc, fname))
                else:
                    snap.intake_meta_functions.discard((fsc, fname))

            elif kind == "AGGREGATE":
                i += 1
                if i >= len(stmt):
                    continue
                asc, aname, i = _parse_qualified(stmt, i, default_schema=def_sc)
                rest = stmt[i:]
                if asc == "intake_meta":
                    snap.intake_meta_owned_functions.add(aname)
                    continue
                refs_im = _statement_references_intake_meta(
                    rest,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in active_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    default_schema=def_sc,
                )
                # Also check support function names in `SFUNC = fn`, `FINALFUNC = fn`, etc.
                if not refs_im:
                    fn_opts = frozenset({
                        "SFUNC", "FINALFUNC", "COMBINEFUNC", "SERIALFUNC",
                        "DESERIALFUNC", "MSFUNC", "MINVFUNC", "MFINALFUNC",
                    })
                    for idx, tok in enumerate(rest):
                        if tok == ("punct", "("):
                            end_p = _skip_parens(rest, idx)
                            for part in _split_top_level_commas(rest[idx + 1:end_p - 1]):
                                if (
                                    len(part) >= 3
                                    and _tok_upper(part[0]) in fn_opts
                                    and part[1] == ("op", "=")
                                    and part[2][0] in ("ident", "qident")
                                ):
                                    fn_sc, fn_nm, _ = _parse_qualified(
                                        part, 2, default_schema=def_sc
                                    )
                                    if (
                                        fn_sc == "intake_meta"
                                        or (fn_sc, fn_nm) in snap.intake_meta_functions
                                        or (
                                            "intake_meta" in active_sp
                                            and fn_nm in snap.intake_meta_owned_functions
                                        )
                                    ):
                                        refs_im = True
                                        break
                if refs_im:
                    snap.intake_meta_functions.add((asc, aname))
                else:
                    snap.intake_meta_functions.discard((asc, aname))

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
                for idx in range(i, len(stmt) - 1):
                    u = _tok_upper(stmt[idx])
                    if u == "ON" and not tbl_name and stmt[idx + 1][0] in ("ident", "qident"):
                        tbl_sc, tbl_name, _ = _parse_qualified(
                            stmt, idx + 1, default_schema=def_sc
                        )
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
                    snap.ddl_exprs.append(
                        (f"{source}:trigger {tbl_sc}.{tbl_name}.{trg_name}", _render_tokens(trg_rest))
                    )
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
                    snap.ddl_exprs.append(
                        (f"{source}:rule {tbl_sc}.{tbl_name}.{rname}", _render_tokens(rule_rest))
                    )
                crosses = tbl_sc == "intake_meta" or _statement_references_intake_meta(
                    rule_rest,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=("intake_meta" in active_sp),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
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
                            snap.ddl_exprs.append(
                                (f"{source}:index {isc}.{itbl}", rendered)
                            )
                            if isc != "intake_meta" and _statement_references_intake_meta(
                                idx_rest,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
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
                        for item in _split_top_level_commas(stmt[i + 3:j - 1]):
                            if (
                                len(item) >= 3
                                and _tok_upper(item[0]) == "SUBTYPE"
                                and item[1] == ("op", "=")
                            ):
                                base_type, _ = _parse_col_type_and_rest(item[2:])
                snap.custom_types[(schema, tname)] = (tkind, base_type, attrs)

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
                    snap.ddl_exprs.append(
                        (f"{source}:domain {schema}.{dname}", rendered)
                    )
                    if schema != "intake_meta" and _statement_references_intake_meta(
                        rest,
                        intake_meta_tables=im_tables,
                        intake_meta_in_search_path=("intake_meta" in active_sp),
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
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
                    old_sc = (_tok_name(stmt[i]) or "").lower()
                    new_sc = (_tok_name(stmt[i + 3]) or "").lower()
                    if old_sc and new_sc:
                        snap.schemas.discard(old_sc)
                        snap.schemas.add(new_sc)
                        for mapping in (snap.tables, snap.views, snap.custom_types):
                            moved = [(k, v) for k, v in list(mapping.items()) if k[0] == old_sc]
                            for (k_sc, k_nm), val in moved:
                                mapping[(new_sc, k_nm)] = mapping.pop((k_sc, k_nm))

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
                            snap.ddl_exprs.append((f"{source}:{schema}.{tname}", rendered))
                            if schema != "intake_meta" and _statement_references_intake_meta(
                                act,
                                intake_meta_tables=im_tables,
                                intake_meta_in_search_path=("intake_meta" in active_sp),
                                intake_meta_functions=snap.intake_meta_functions,
                                intake_meta_owned_functions=snap.intake_meta_owned_functions,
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
                                    snap.ddl_exprs.append(
                                        (f"{source}:{schema}.{tname}.{cname}", rendered)
                                    )
                                    if schema != "intake_meta" and _statement_references_intake_meta(
                                        rest,
                                        intake_meta_tables=im_tables,
                                        intake_meta_in_search_path=("intake_meta" in active_sp),
                                        intake_meta_functions=snap.intake_meta_functions,
                                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                                        default_schema=def_sc,
                                    ):
                                        snap.intake_meta_exprs.append(
                                            (f"{source}:{schema}.{tname}.{cname}", rendered)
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
                                tname = new_t
                    elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                        new_sc = (_tok_name(act[2]) or "").lower()
                        if new_sc and (schema, tname) in snap.tables:
                            snap.tables[(new_sc, tname)] = snap.tables.pop((schema, tname))
                            schema = new_sc
                    elif a0 == "INHERIT" and len(act) >= 2:
                        psc, pt, _ = _parse_qualified(act, 1, default_schema=def_sc)
                        snap.tables.setdefault((schema, tname), {}).update(
                            snap.tables.get((psc, pt), {})
                        )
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
                                def_toks = act[k + 2:]
                                rendered = _render_tokens(def_toks)
                                snap.ddl_exprs.append(
                                    (f"{source}:{schema}.{tname}.{cname}", rendered)
                                )
                                if schema != "intake_meta" and _statement_references_intake_meta(
                                    def_toks,
                                    intake_meta_tables=im_tables,
                                    intake_meta_in_search_path=("intake_meta" in active_sp),
                                    intake_meta_functions=snap.intake_meta_functions,
                                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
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
                if a0 == "RENAME":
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
                            snap.views[(schema, new_v)] = snap.views.pop((schema, vname))
                            if (schema, vname) in snap.view_intake_meta_refs:
                                snap.view_intake_meta_refs.discard((schema, vname))
                                snap.view_intake_meta_refs.add((schema, new_v))
                elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                    new_sc = (_tok_name(act[2]) or "").lower()
                    if new_sc and (schema, vname) in snap.views:
                        snap.views[(new_sc, vname)] = snap.views.pop((schema, vname))
                        if (schema, vname) in snap.view_intake_meta_refs:
                            snap.view_intake_meta_refs.discard((schema, vname))
                            snap.view_intake_meta_refs.add((new_sc, vname))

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
                            snap.custom_types[(schema, new_t)] = snap.custom_types.pop((schema, tname))
                            tname = new_t
                    elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                        new_sc = (_tok_name(act[2]) or "").lower()
                        if new_sc and (schema, tname) in snap.custom_types:
                            snap.custom_types[(new_sc, tname)] = snap.custom_types.pop((schema, tname))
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
                    snap.ddl_exprs.append(
                        (f"{source}:domain {schema}.{dname}", _render_tokens(act))
                    )
                elif a0 == "SET" and len(act) >= 2 and _tok_upper(act[1]) == "DEFAULT":
                    snap.ddl_exprs.append(
                        (f"{source}:domain {schema}.{dname}", _render_tokens(act[2:]))
                    )
                elif a0 == "RENAME" and len(act) >= 3 and _tok_upper(act[1]) == "TO":
                    new_d = _tok_name(act[2])
                    if new_d and (schema, dname) in snap.custom_types:
                        snap.custom_types[(schema, new_d)] = snap.custom_types.pop((schema, dname))
                elif a0 == "SET" and len(act) >= 3 and _tok_upper(act[1]) == "SCHEMA":
                    new_sc = (_tok_name(act[2]) or "").lower()
                    if new_sc and (schema, dname) in snap.custom_types:
                        snap.custom_types[(new_sc, dname)] = snap.custom_types.pop((schema, dname))

        elif u0 == "DROP" and len(stmt) > 2:
            kind = _tok_upper(stmt[1])
            if kind == "MATERIALIZED" and len(stmt) > 3 and _tok_upper(stmt[2]) == "VIEW":
                kind = "VIEW"
                i = 3
            elif kind == "FOREIGN" and len(stmt) > 3 and _tok_upper(stmt[2]) == "TABLE":
                kind = "TABLE"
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
                sc = (_tok_name(stmt[i]) or "").lower()
                if sc:
                    snap.schemas.discard(sc)
                    for mapping in (snap.tables, snap.views, snap.custom_types):
                        for key in [k for k in mapping if k[0] == sc]:
                            mapping.pop(key, None)
            elif kind == "TABLE":
                sc, tn, _ = _parse_qualified(stmt, i, default_schema=def_sc)
                snap.tables.pop((sc, tn), None)
            elif kind == "VIEW":
                sc, vn, _ = _parse_qualified(stmt, i, default_schema=def_sc)
                snap.views.pop((sc, vn), None)
                snap.view_intake_meta_refs.discard((sc, vn))
            elif kind == "EXTENSION":
                ext = _tok_name(stmt[i])
                if ext:
                    snap.extensions.discard(ext.lower())
            elif kind in ("TYPE", "DOMAIN"):
                sc, tn, _ = _parse_qualified(stmt, i, default_schema=def_sc)
                snap.custom_types.pop((sc, tn), None)
            elif kind in ("FUNCTION", "PROCEDURE", "AGGREGATE"):
                sc, fn, _ = _parse_qualified(stmt, i, default_schema=def_sc)
                snap.intake_meta_functions.discard((sc, fn))
                if sc == "intake_meta":
                    snap.intake_meta_owned_functions.discard(fn)
            elif kind == "TRIGGER":
                trg = _tok_name(stmt[i]) or ""
                for idx in range(i + 1, len(stmt) - 1):
                    if _tok_upper(stmt[idx]) == "ON" and stmt[idx + 1][0] in ("ident", "qident"):
                        sc, tn, _ = _parse_qualified(stmt, idx + 1, default_schema=def_sc)
                        snap.intake_meta_triggers.discard((sc, tn, trg))
                        break
            elif kind == "RULE":
                rname = _tok_name(stmt[i]) or ""
                for idx in range(i + 1, len(stmt) - 1):
                    if _tok_upper(stmt[idx]) == "ON" and stmt[idx + 1][0] in ("ident", "qident"):
                        sc, tn, _ = _parse_qualified(stmt, idx + 1, default_schema=def_sc)
                        snap.intake_meta_rules.discard((sc, tn, rname))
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


if __name__ == "__main__":
    unittest.main()
