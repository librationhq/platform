"""NO PERSON-LOCATION SCHEMA — ZERO-DB STATIC MIGRATION GUARD (#2214).

Closed-positive zero-DB static SQL guard over ``db/migrations/*.sql`` (``TEST 1``).
Audits top-level SQL and recursively lexed string bodies (``DO``, ``CREATE FUNCTION``,
``EXECUTE``, up to explicit fail-closed ``MAX_NESTED_BODY_DEPTH = 8``) under three
invariants:

1. Single-pass PostgreSQL ``scan.l`` tokenizer: ``--`` comments ending on ``\\n`` or
   ``\\r``, nested ``/* ... */`` comments, ``'...'`` / ``E'...'`` / ``U&'...'`` with
   ``\\n``/``\\r`` continuations, ``"..."`` / ``U&"..."`` with full ``SCONST``
   ``UESCAPE`` parsing (fail-closed on malformed operands), and full UTF-8
   dollar-quoted strings ``$tag$...$tag$``.
2. Closed-positive indirection, extension, catalog, and replication DDL ban (operators,
   casts, rules, aggregates, unallowlisted event triggers, FDW/foreign tables, servers,
   user mappings, access methods, languages, transforms, conversions, text search,
   collations, publications, subscriptions, statistics, ``ALTER EXTENSION ... ADD``,
   ``COPY``, CTAS, materialized views, ``LIKE``/``INHERITS``, top-level ``SELECT INTO``,
   base/shell ``CREATE TYPE``, non-sql/plpgsql ``LANGUAGE``, ``pg_catalog``/
   ``information_schema`` DDL including ``ALTER ... SET SCHEMA``, and unallowlisted
   schemas, extensions, or dynamic ``EXECUTE``).
3. Closed-positive spatial/network type ban (including internal array ``_type`` names
   and typed literals), Unicode ``Cf``/NFKC + digit-boundary location-term scan, and
   exact pin on ``json``/``jsonb`` columns.
"""

from __future__ import annotations

import pathlib
import re
from typing import NamedTuple
import unicodedata
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = ROOT / "db" / "migrations"
MAX_NESTED_BODY_DEPTH = 8
MAX_JSON_ESCAPE_DECODE_DEPTH = 16

# Closed-positive allowlists pinned from db/migrations/0001..0155 (unchanged by 0156).
ALLOWED_SCHEMAS: frozenset[str] = frozenset({"console", "graph", "intake_meta", "spine"})
ALLOWED_EXTENSIONS: frozenset[str] = frozenset({"pgcrypto"})
ALLOWED_EVENT_TRIGGERS: frozenset[tuple[str, str]] = frozenset({
    ("0035_the_ri_hardening_becomes_a_law.sql", "graph_ri_stays_always"),
})
ALLOWED_FUNCTION_LANGUAGES: frozenset[str] = frozenset({"plpgsql", "sql"})
ALLOWED_BARE_PG_CATALOG_SEARCH_PATH: frozenset[tuple[str, str]] = frozenset({
    ("0009_anchor_resolution.sql", "spine.current_tenant"),
})
ALLOWED_UNQUALIFIED_QUOTED_TYPES: frozenset[tuple[str, str, str]] = frozenset({
    ("0135_the_hardener_rechecks_each_pending_trigger.sql", "DECLARE state", "char"),
})
ALLOWED_FUNCTION_PG_CATALOG_SEARCH_PATHS: frozenset[tuple[str, ...]] = frozenset({
    ("pg_catalog", "pg_temp"),
    ("pg_catalog", "spine"),
    ("spine", "pg_temp"),
})
ALLOWED_STATEMENT_GUCS: frozenset[str] = frozenset({"app.tenant_id", "search_path"})
ALLOWED_DDL_COLUMN_TYPES: frozenset[str] = frozenset({
    "bigint", "bigserial", "bit", "bool", "boolean", "bpchar", "bytea",
    "char", "character", "date", "daterange", "decimal", "double",
    "float4", "float8", "int", "int2", "int4", "int4range", "int8",
    "int8range", "integer", "interval", "json", "jsonb", "name",
    "numeric", "numrange", "oid", "real", "regclass", "regproc",
    "regprocedure", "regtype", "serial", "serial2", "serial4", "serial8",
    "smallint", "smallserial", "text", "time", "timestamp",
    "timestamptz", "timetz", "tsrange", "tstzrange", "uuid",
    "varbit", "varchar", "xid", "xid8",
})
_REAL_PG_TYPE_NAMES: frozenset[str] = frozenset({
    "bit", "bool", "bpchar", "bytea", "char", "date", "daterange",
    "float4", "float8", "int2", "int4", "int4range", "int8", "int8range",
    "interval", "json", "jsonb", "name", "numeric", "numrange", "oid",
    "regclass", "regproc", "regprocedure", "regtype", "text", "time",
    "timestamp", "timestamptz", "timetz", "tsrange", "tstzrange", "uuid",
    "varbit", "varchar", "xid", "xid8",
})
ALLOWED_FUNCTION_EXTRA_TYPES: frozenset[str] = frozenset({
    "anyarray", "anycompatible", "anyelement", "anynonarray",
    "event_trigger", "record", "trigger", "void",
})
ALLOWED_FUNCTION_SPINE_ROWTYPES: frozenset[str] = frozenset({
    "spine.emergency_handoff_artifacts",
    "spine.emergency_handoff_attempts",
    "spine.emergency_handoff_outbox",
    "spine.emergency_handoff_permits",
    "spine.emergency_handoffs",
    "spine.events",
    "spine.operators",
    "spine.pages",
})
_EXACT_MULTIWORD_TYPES: frozenset[tuple[str, ...]] = frozenset({
    ("bit", "varying"),
    ("character", "varying"),
    ("double", "precision"),
    ("interval", "day"),
    ("interval", "hour"),
    ("interval", "minute"),
    ("interval", "month"),
    ("interval", "second"),
    ("interval", "year"),
    ("time", "with", "time", "zone"),
    ("time", "without", "time", "zone"),
    ("timestamp", "with", "time", "zone"),
    ("timestamp", "without", "time", "zone"),
})
_PARAM_MODES: frozenset[str] = frozenset({"in", "out", "inout", "variadic"})
_TYPE_SUFFIX_KWS: frozenset[str] = frozenset({
    "precision", "varying", "with", "without", "time", "zone",
    "year", "month", "day", "hour", "minute", "second", "to",
})
_NON_EXPR_END_KWS: frozenset[str] = frozenset({
    "and", "or", "not", "is", "in", "like", "ilike", "similar", "to",
    "from", "for", "collate", "then", "else", "when", "case", "distinct",
    "as", "using", "on", "where", "having", "select", "union", "intersect",
    "except", "into",
})
_NON_OP_NAME_OPS: frozenset[str] = frozenset({"(", ")", ",", ";", ".", "[", "]"})
_POST_PATH_OPTION_KWS: frozenset[str] = frozenset({
    "null", "not", "default", "format", "on", "with", "without", "keep", "omit", "wrapper",
})
_JSON_RETURNING_FUNCS: frozenset[str] = frozenset({
    "json", "json_array", "json_arrayagg", "json_object", "json_objectagg",
    "json_query", "json_serialize", "json_value",
})
_TABLE_COLUMNS_FUNCS: frozenset[str] = frozenset({"json_table", "xmltable"})
_RECORD_RETURNING_FUNCS: frozenset[str] = frozenset({
    "json_to_record", "json_to_recordset", "jsonb_to_record", "jsonb_to_recordset",
})
_FROM_PAREN_PREFIX_KWS: frozenset[str] = frozenset({
    "from", "join", "using", "lateral", "natural", "inner", "left", "right", "full", "cross", "outer",
})
_NON_FROM_CLAUSE_EXPR_FUNCS: frozenset[str] = frozenset({
    "extract", "trim", "substring", "overlay", "position",
})
_NON_RETURN_BODY_PREVS: frozenset[str] = frozenset({
    "as", "from", "function", "language", "procedure", "reset",
    "returns", "set", "setof", "support", "to", "type",
})
_NON_LANGUAGE_CLAUSE_PREVS: frozenset[str] = frozenset({
    "create", "replace", "trusted", "procedural",
    "set", "reset", "returns", "setof", "type", "support",
})
_NON_ALIAS_CLAUSE_KWS: frozenset[str] = frozenset({
    "and", "as", "check", "except", "from", "group",
    "having", "in", "intersect", "into", "join", "limit", "offset",
    "on", "or", "order", "returning", "select",
    "table", "union", "using", "where", "with",
})
ALLOWED_MIGRATION_EXECUTE_SITES: dict[str, int] = {
    "0034_the_type_gate_survives_replica_mode.sql": 1,
    "0035_the_ri_hardening_becomes_a_law.sql": 1,
    "0046_the_hardening_stops_naming_its_tables.sql": 1,
    "0047_the_hardening_stops_naming_its_schema.sql": 1,
    "0109_a_stated_line_may_not_reverse_itself.sql": 1,
    "0129_the_hardener_names_its_catalogs.sql": 1,
    "0135_the_hardener_rechecks_each_pending_trigger.sql": 2,
}
_ALLOWED_JSON_SPEC: dict[str, tuple[tuple[str, tuple[str, ...]], ...]] = {
    "0002_sealed_store.sql": (
        ("spine.events", ("payload",)), ("spine.event_staging", ("payload",)),
        ("spine.staging_quarantine", ("staging_row",)), ("spine.outbox", ("payload_ref", "claimed_epoch")),
    ),
    "0004_intake_and_cures.sql": (
        ("spine.reports", ("provenance",)), ("intake_meta.report_meta", ("device_meta",)),
        ("spine.intake_overflow", ("payload",)), ("spine.ai_runs", ("input_refs", "output", "source_refs")),
        ("spine.pipeline_claims", ("claim",)), ("spine.routing_records", ("rule_path",)),
        ("spine.appeals", ("concerns",)),
    ),
    "0005_releases.sql": (("spine.ontology_types", ("meta",)),),
    "0006_approvals_and_projections.sql": (
        ("spine.approvals", ("artifact",)), ("spine.approval_tokens", ("policy",)),
        ("spine.impact_snapshots", ("threshold_versions", "inclusion_traces")),
    ),
    "0007_retention_and_residue.sql": (
        ("spine.impact_deltas", ("delta",)), ("spine.assertion_ratifications", ("assertion_refs",)),
        ("spine.coherence_tasks", ("conflicting_notice_refs",)),
        ("spine.legal_holds", ("scope", "two_person_review")),
    ),
    "0031_the_graph_release.sql": (
        ("spine.graph_releases", ("compiled_from",)),
        ("spine.graph_nodes", ("provenance", "attrs")), ("spine.graph_edges", ("provenance", "attrs")),
    ),
    "0066_the_breaker_holds_state.sql": (("spine.provider_health", ("outcomes",)),),
    "0067_the_kill_switch_and_the_cap_are_stored.sql": (("spine.send_policy", ("value",)),),
    "0103_the_words_a_person_reads_have_a_release.sql": (("spine.notices", ("template_slots",)),),
    "0124_a_shreddable_home_for_ai_prose.sql": (("spine.ai_prose", ("prose",)),),
    "0127_governed_emergency_handoff.sql": (
        ("spine.emergency_handoff_settings", ("settings",)),
        ("spine.emergency_handoff_artifacts", ("request_snapshot", "artifact_snapshot", "ratification_proof")),
        ("spine.emergency_handoff_revocations", ("request_snapshot",)),
        ("spine.emergency_handoffs", ("predecessor", "claim_requests", "claim_request", "transition_snapshot")),
        ("spine.emergency_handoff_attempts", ("lookup_observations", "receipt_snapshot", "transition_snapshot", "request_snapshot")),
        ("spine.emergency_handoff_outbox", ("pinned_epoch", "transition_snapshot")),
        ("spine.emergency_handoff_permits", ("authorization_epoch", "transition_snapshot")),
    ),
}
ALLOWED_MIGRATION_JSON_COLUMNS: frozenset[tuple[str, str, str]] = frozenset(
    (fn, tbl, col) for fn, tables in _ALLOWED_JSON_SPEC.items() for tbl, cols in tables for col in cols
)

SYSTEM_SCHEMAS: frozenset[str] = frozenset({"information_schema", "pg_catalog"})
FORBIDDEN_STAT_IDENTIFIERS: frozenset[str] = frozenset({
    "client_addr", "client_hostname", "client_port",
})
FORBIDDEN_DYNAMIC_SQL_FUNCTIONS: frozenset[str] = frozenset({
    "cursor_to_xml", "cursor_to_xmlschema",
    "database_to_xml", "database_to_xml_and_xmlschema", "database_to_xmlschema",
    "lo_export", "lo_import",
    "pg_execute_server_program",
    "query_to_xml", "query_to_xml_and_xmlschema", "query_to_xmlschema",
    "schema_to_xml", "schema_to_xml_and_xmlschema", "schema_to_xmlschema",
    "table_to_xml", "table_to_xml_and_xmlschema", "table_to_xmlschema",
})
FORBIDDEN_SPATIAL_TYPES: frozenset[str] = frozenset({
    "box", "cidr", "circle", "cube", "earth", "geography", "geometry", "inet",
    "line", "lseg", "macaddr", "macaddr8", "path", "point", "polygon", "postgis",
})
RESERVED_SQL_TYPE_NAMES: frozenset[str] = (
    ALLOWED_DDL_COLUMN_TYPES | ALLOWED_FUNCTION_EXTRA_TYPES | FORBIDDEN_SPATIAL_TYPES | frozenset({
        "cstring", "datemultirange", "int4multirange", "int8multirange", "internal",
        "jsonpath", "money", "nummultirange", "pg_lsn", "pg_snapshot", "refcursor",
        "regconfig", "regdictionary", "regnamespace", "regoper", "regoperator", "regrole",
        "tsmultirange", "tsquery", "tstzmultirange", "tsvector", "txid_snapshot", "xml",
    })
)
FORBIDDEN_SPATIAL_FUNCTIONS: frozenset[str] = frozenset({
    "abbrev", "area", "bound_box", "broadcast", "center", "diameter",
    "earth_box", "earth_distance", "family", "gc_to_sec", "host", "hostmask",
    "inet_client_addr", "inet_client_port", "inet_merge", "inet_same_family",
    "inet_server_addr", "inet_server_port", "isclosed", "isopen",
    "ll_to_earth", "macaddr8_set7bit", "masklen", "netmask", "network",
    "npoints", "pclose", "popen", "radius", "sec_to_gc", "set_masklen", "slope",
}) | frozenset(f"{t}_{s}" for t in FORBIDDEN_SPATIAL_TYPES for s in ("in", "out", "recv", "send"))
FORBIDDEN_SINGLE_SEGMENTS: frozenset[str] = frozenset({
    "altitude", "bluetooth", "breadcrumb", "breadcrumbs", "bssid", "cellid",
    "celltower", "coordinate", "coordinates", "coords", "ecef", "elevation",
    "geocoord", "geocoords", "geofence", "geohash", "geojson", "geoloc",
    "geolocation", "geopoint", "geopos", "geoposition", "gnss", "gps",
    "homeaddress", "ibeacon", "iccid", "imei", "imsi", "ipaddr", "ipaddress",
    "ipv4", "ipv6", "lat", "latitude", "latlng", "latlon", "lng", "lon",
    "longitude", "macaddr", "macaddr8", "macaddress", "mgrs", "placemark",
    "postalcode", "postcode", "postgis", "rfid", "rssi", "srid", "ssid",
    "streetaddr", "streetaddress", "telemetry", "trackpoint", "trackpoints",
    "uwb", "waypoint", "waypoints", "whereabouts", "wifi", "wifimac", "wkb",
    "wkt", "workaddress", "zipcode",
})
FORBIDDEN_COMPOUND_RE = re.compile(
    r"(?<![a-z])(?:"
    r"(?:client|source|src|remote|user|peer|caller|reporter|member|person|device|host|origin|sender|visitor)[\s_\-./]+ip"
    r"|ip[\s_\-./]+(?:addr|address|v4|v6)|x[\s_\-./]+forwarded[\s_\-./]+for"
    r"|(?:street|home|mailing|physical|residential|billing|shipping|work)[\s_\-./]+(?:addr|address)"
    r"|(?:postal|zip)[\s_\-./]+code|(?:device|client|ap|host|station|interface|hardware|hw)[\s_\-./]+mac"
    r"|mac[\s_\-./]+(?:addr|address)|wi[\s_\-./]+fi"
    r"|(?:person|user|member|device|caller|reporter|current|last|live|exact|precise|gps|geo)[\s_\-./]+(?:position|location|loc|coords?|coordinates?)"
    r"|geo[\s_\-./]+(?:hash|fence|point|coord|coords|json|loc|location|position|pos)"
    r"|gps[\s_\-./]+(?:coord|coords|fix|track|pos|position|loc|location|data|point)"
    r"|cell[\s_\-./]+(?:tower|id|site)|base[\s_\-./]+station|access[\s_\-./]+point|tower[\s_\-./]+id"
    r")(?![a-z])",
    re.IGNORECASE,
)

# Unified single-pass PostgreSQL SQL tokenizer.
_DOLLAR_TAG_RE = re.compile(r"\$(?:[A-Za-z_\x80-\U0010ffff][A-Za-z0-9_\x80-\U0010ffff]*)?\$")
_IDENT_RE = re.compile(r"[A-Za-z_\x80-\U0010ffff][A-Za-z0-9_$\x80-\U0010ffff]*")
_NUMBER_RE = re.compile(r"(?:0[xXoObB][0-9A-Fa-f_]+|[0-9][0-9_]*(?:\.[0-9_]*)?(?:[eE][+-]?[0-9_]+)?)")
_UESCAPE_RE = re.compile(r"uescape(?![A-Za-z0-9_$\x80-\U0010ffff])", re.IGNORECASE)
_NEWLINE_RE = re.compile(r"\r\n|\r|\n")
_WS_OR_LINE_COMMENT_RE = re.compile(r"[ \t\f\v]+|--[^\n\r]*")
_E_ESC_RE = re.compile(r"(x[0-9A-Fa-f]{1,2}|u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|[0-7]{1,3}|.)", re.DOTALL)
_JSON_U_ESCAPE_RE = re.compile(r"\\(?:u\{([0-9A-Fa-f]{1,6})\}|u([0-9A-Fa-f]{4})|x([0-9A-Fa-f]{2})|([^bfnrtvxu]))")
_SURROGATE_PAIR_RE = re.compile(r"[\uD800-\uDBFF][\uDC00-\uDFFF]")
_HOMOGLYPH_TRANS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0456": "i", "\u0443": "y", "\u043a": "k", "\u0442": "t",
    "\u043c": "m", "\u043d": "h", "\u0432": "b", "\u0455": "s", "\u0458": "j",
    "\u0501": "d", "\u0261": "g", "\u04cf": "l",
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K", "\u041c": "M",
    "\u041d": "H", "\u041e": "O", "\u0420": "P", "\u0421": "C", "\u0422": "T",
    "\u0425": "X", "\u0406": "I", "\u0423": "Y", "\u0405": "S", "\u0408": "J",
    "\u03b1": "a", "\u03b2": "b", "\u03b5": "e", "\u03b7": "n", "\u03b9": "i",
    "\u03ba": "k", "\u03bd": "v", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t",
    "\u03c5": "u", "\u03c7": "x",
    "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0396": "Z", "\u0397": "H",
    "\u0399": "I", "\u039a": "K", "\u039c": "M", "\u039d": "N", "\u039f": "O",
    "\u03a1": "P", "\u03a4": "T", "\u03a5": "Y", "\u03a7": "X",
})
_BOUNDARY_RE = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|(?<=[A-Za-z])(?=[0-9])|(?<=[0-9])(?=[A-Za-z])")
_SEG_SPLIT_RE = re.compile(r"[^A-Za-z0-9]+")
_TRAILING_DIGITS_RE = re.compile(r"[0-9]+$")
_MULTI_OPS = ("::", "->>", "#>>", "->", "#>", ":=", "<>", "!=", "<=", ">=", "||", "@>", "<@", "?&", "?|", "#-", "=>")
_SIMPLE_ESCAPES = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}


class Token(NamedTuple):
    kind: str   # IDENT | QIDENT | STRING | NUMBER | OP
    value: str
    line: int
    style: str = ""


class SqlLexError(ValueError):
    """Raised when SQL contains an unterminated comment/literal or invalid UESCAPE."""


def _skip_ws_and_comments(sql: str, pos: int, strict: bool) -> tuple[int, bool, int]:
    """Skip whitespace, ``--`` comments (ending on \\n or \\r), and nested ``/* */``."""
    n, start, saw_nl = len(sql), pos, False
    while pos < n:
        m = _WS_OR_LINE_COMMENT_RE.match(sql, pos)
        if m:
            pos = m.end()
        elif sql[pos] in ("\r", "\n"):
            saw_nl = True
            pos += 2 if (sql[pos] == "\r" and pos + 1 < n and sql[pos + 1] == "\n") else 1
        elif sql.startswith("/*", pos):
            pos, depth = pos + 2, 1
            while pos < n and depth > 0:
                if sql.startswith("/*", pos):
                    depth, pos = depth + 1, pos + 2
                elif sql.startswith("*/", pos):
                    depth, pos = depth - 1, pos + 2
                else:
                    saw_nl = saw_nl or sql[pos] in ("\r", "\n")
                    pos += 1
            if depth > 0 and strict:
                raise SqlLexError("unterminated block comment")
        else:
            break
    return pos, saw_nl, len(_NEWLINE_RE.findall(sql[start:pos]))


def _combine_surrogate_pairs(text: str) -> str:
    return _SURROGATE_PAIR_RE.sub(
        lambda m: chr(0x10000 + ((ord(m.group(0)[0]) - 0xD800) << 10) + (ord(m.group(0)[1]) - 0xDC00)),
        text,
    )


def _read_quoted_segment(sql: str, pos: int, quote: str, strict: bool, *, escape: bool = False) -> tuple[str, int, int]:
    """Read a ``'...'``, ``"..."``, or ``E'...'`` segment starting after the opening quote."""
    n, start, out, byte_buf = len(sql), pos, [], bytearray()

    def _flush_bytes() -> None:
        if byte_buf:
            try:
                out.append(bytes(byte_buf).decode("utf-8"))
            except UnicodeDecodeError as exc:
                raise SqlLexError(f"invalid UTF-8 byte sequence in escape string: {exc}") from exc
            byte_buf.clear()

    while pos < n:
        ch = sql[pos]
        if ch == quote:
            _flush_bytes()
            if pos + 1 < n and sql[pos + 1] == quote:
                out.append(quote)
                pos += 2
                continue
            val = _combine_surrogate_pairs("".join(out)) if escape else "".join(out)
            return val, pos + 1, len(_NEWLINE_RE.findall(sql[start:pos]))
        if escape and ch == "\\":
            if pos + 1 >= n:
                if strict:
                    raise SqlLexError("unterminated escape string")
                break
            m = _E_ESC_RE.match(sql, pos + 1)
            assert m is not None
            seq, pos = m.group(1), m.end()
            if seq[0] == "x" and len(seq) > 1:
                byte_buf.append(int(seq[1:], 16))
            elif "0" <= seq[0] <= "7":
                byte_buf.append(int(seq, 8) & 0xFF)
            else:
                _flush_bytes()
                if seq in _SIMPLE_ESCAPES:
                    out.append(_SIMPLE_ESCAPES[seq])
                elif seq[0] in ("u", "U") and len(seq) > 1:
                    cp = int(seq[1:], 16)
                    if 0 <= cp <= 0x10FFFF:
                        out.append(chr(cp))
                else:
                    out.append(seq)
        else:
            _flush_bytes()
            out.append(ch)
            pos += 1
    _flush_bytes()
    if strict:
        raise SqlLexError(f"unterminated {quote} literal")
    val = _combine_surrogate_pairs("".join(out)) if escape else "".join(out)
    return val, pos, len(_NEWLINE_RE.findall(sql[start:pos]))


def _read_dollar_string(sql: str, pos: int, strict: bool) -> tuple[str, int, int] | None:
    m_tag = _DOLLAR_TAG_RE.match(sql, pos)
    if not m_tag:
        return None
    tag, body_start = m_tag.group(0), m_tag.end()
    close_pos = sql.find(tag, body_start)
    if close_pos == -1:
        if strict:
            raise SqlLexError(f"unterminated dollar-quoted string {tag}")
        body, end = sql[body_start:], len(sql)
    else:
        body, end = sql[body_start:close_pos], close_pos + len(tag)
    return body, end, len(_NEWLINE_RE.findall(body))


def _read_continued_string(sql: str, pos: int, *, escape: bool, strict: bool) -> tuple[str, int, int]:
    """Read a single-quoted literal plus any newline-separated PG continuations."""
    seg, pos, lines = _read_quoted_segment(sql, pos, "'", strict, escape=escape)
    parts, n = [seg], len(sql)
    while True:
        look, saw_nl, dl_ws = _skip_ws_and_comments(sql, pos, strict=strict)
        if not (saw_nl and look < n and sql[look] == "'"):
            return "".join(parts), pos, lines
        seg, pos, dl = _read_quoted_segment(sql, look + 1, "'", strict, escape=escape)
        lines += dl_ws + dl
        parts.append(seg)


def _read_sconst(sql: str, pos: int, strict: bool) -> tuple[str, int, int] | None:
    """Read any PG ``Sconst`` literal (``'...'``, ``E'...'``, ``$tag$...$tag$``)."""
    n = len(sql)
    if pos >= n:
        return None
    ch = sql[pos]
    if ch == "'":
        return _read_continued_string(sql, pos + 1, escape=False, strict=strict)
    if ch in ("E", "e", "N", "n") and pos + 1 < n and sql[pos + 1] == "'":
        return _read_continued_string(sql, pos + 2, escape=ch in ("E", "e"), strict=strict)
    if ch == "$":
        return _read_dollar_string(sql, pos, strict=strict)
    return None


def _decode_unicode_escapes(raw: str, esc: str) -> str:
    e = re.escape(esc)
    pat = re.compile(rf"{e}(?:({e})|\+([0-9A-Fa-f]{{6}})|([0-9A-Fa-f]{{4}}))")
    decoded = pat.sub(
        lambda m: esc if m.group(1) is not None else (
            chr(int(m.group(2) or m.group(3), 16)) if int(m.group(2) or m.group(3), 16) <= 0x10FFFF else ""
        ),
        raw,
    )
    return _combine_surrogate_pairs(decoded)


def _consume_optional_uescape(sql: str, pos: int, strict: bool) -> tuple[str, int, int]:
    look, _, dl1 = _skip_ws_and_comments(sql, pos, strict=strict)
    m = _UESCAPE_RE.match(sql, look)
    if not m:
        return "\\", pos, 0
    after_kw, _, dl2 = _skip_ws_and_comments(sql, m.end(), strict=strict)
    sconst = _read_sconst(sql, after_kw, strict=True)
    if sconst is None or len(sconst[0]) != 1:
        raise SqlLexError("invalid UESCAPE operand (expected 1-character string literal)")
    esc_str, end_pos, dl3 = sconst
    return esc_str, end_pos, dl1 + dl2 + dl3


def tokenize_sql(sql: str, *, strict: bool = True) -> list[Token]:
    """Single-pass PostgreSQL lexer covering comments, quotes, E'', U&'', and $tag$."""
    tokens: list[Token] = []
    n, pos, line = len(sql), 0, 1
    while pos < n:
        pos, _, dl = _skip_ws_and_comments(sql, pos, strict=strict)
        line += dl
        if pos >= n:
            break
        start_line, ch = line, sql[pos]

        if ch == "$":
            dol = _read_dollar_string(sql, pos, strict=strict)
            if dol is not None:
                body, pos, dl = dol
                line += dl
                tokens.append(Token("STRING", body, start_line, "dollar"))
                continue
            m_param = re.match(r"\$[0-9]+", sql[pos:])
            if m_param:
                tokens.append(Token("OP", m_param.group(0), start_line))
                pos += len(m_param.group(0))
                continue

        if ch in ("U", "u") and pos + 2 < n and sql[pos + 1] == "&" and sql[pos + 2] in ("'", '"'):
            is_str = sql[pos + 2] == "'"
            raw, pos, dl = (
                _read_continued_string(sql, pos + 3, escape=False, strict=strict)
                if is_str else _read_quoted_segment(sql, pos + 3, '"', strict)
            )
            esc, pos, dl_u = _consume_optional_uescape(sql, pos, strict=strict)
            line += dl + dl_u
            tokens.append(Token("STRING" if is_str else "QIDENT", _decode_unicode_escapes(raw, esc),
                                start_line, "unicode" if is_str else "uqident"))
            continue

        if ch in ("E", "e", "B", "b", "X", "x", "N", "n") and pos + 1 < n and sql[pos + 1] == "'":
            is_esc = ch in ("E", "e")
            val, pos, dl = _read_continued_string(sql, pos + 2, escape=is_esc, strict=strict)
            line += dl
            tokens.append(Token("STRING", val, start_line, "escape" if is_esc else "plain"))
            continue

        if ch == "'":
            val, pos, dl = _read_continued_string(sql, pos + 1, escape=False, strict=strict)
            line += dl
            tokens.append(Token("STRING", val, start_line, "plain"))
            continue

        if ch == '"':
            seg, pos, dl = _read_quoted_segment(sql, pos + 1, '"', strict)
            line += dl
            tokens.append(Token("QIDENT", seg, start_line, "qident"))
            continue

        m_tok = _IDENT_RE.match(sql, pos)
        if m_tok:
            tokens.append(Token("IDENT", m_tok.group(0).lower(), start_line))
            pos = m_tok.end()
            continue

        m_num = _NUMBER_RE.match(sql, pos)
        if m_num:
            tokens.append(Token("NUMBER", m_num.group(0), start_line))
            pos = m_num.end()
            continue

        op = next((o for o in _MULTI_OPS if sql.startswith(o, pos)), ch)
        tokens.append(Token("OP", op, start_line))
        pos += len(op)

    return tokens


# Statement splitting, recursive body lexing, and DDL/location auditing.
def _is_label_prev(tokens: list[Token], idx: int) -> bool:
    """True when `tokens[idx]` is a `ColLabel` (`.name` or `AS name`), not a block/CASE keyword."""
    return idx > 0 and (
        (tokens[idx - 1].kind == "OP" and tokens[idx - 1].value == ".")
        or _is_kw(tokens[idx - 1], "as")
    )


def _has_routine_header_before(tokens: list[Token], pos: int) -> bool:
    """True only when `BEGIN ATOMIC` at `pos` follows a `CREATE [OR REPLACE] FUNCTION|PROCEDURE (...)` header."""
    start = 0
    depth = 0
    for k in range(pos - 1, -1, -1):
        t = tokens[k]
        if t.kind == "OP" and t.value == ")":
            depth += 1
        elif t.kind == "OP" and t.value == "(":
            depth = max(0, depth - 1)
        elif depth == 0 and t.kind == "OP" and t.value == ";":
            start = k + 1
            break
    pdepth = 0
    saw_create = False
    in_routine = False
    saw_params = False
    k = start
    while k < pos:
        t = tokens[k]
        if t.kind == "OP" and t.value == "(":
            pdepth += 1
            k += 1
            continue
        if t.kind == "OP" and t.value == ")":
            if pdepth == 1 and in_routine:
                saw_params = True
            pdepth = max(0, pdepth - 1)
            k += 1
            continue
        if pdepth != 0 or t.kind != "IDENT":
            k += 1
            continue
        if t.value == "begin" and not _is_label_prev(tokens, k) and k + 1 < pos and _is_kw(tokens[k + 1], "atomic"):
            if in_routine and saw_params:
                in_routine = False
                saw_params = False
                saw_create = False
            k += 2
            continue
        if t.value == "create" and (k == start or _is_stmt_or_block_start(tokens, k)):
            saw_create = True
            in_routine = False
            saw_params = False
        elif saw_create:
            if t.value in ("function", "procedure"):
                in_routine = True
                saw_params = False
                saw_create = False
            elif t.value not in ("or", "replace"):
                saw_create = False
        k += 1
    return in_routine and saw_params


def _find_matching_atomic_end(stmt: list[Token], begin_idx: int) -> int:
    """Return index of the `END` matching `BEGIN ATOMIC` at `begin_idx`, or `len(stmt)`."""
    pdepth = 0
    stack: list[str] = ["atomic"]
    k = begin_idx + 2
    while k < len(stmt):
        t = stmt[k]
        if t.kind == "OP" and t.value == "(":
            pdepth += 1
        elif t.kind == "OP" and t.value == ")":
            pdepth = max(0, pdepth - 1)
        elif pdepth == 0 and t.kind == "IDENT":
            if not _is_label_prev(stmt, k):
                if (
                    t.value == "begin"
                    and k + 1 < len(stmt)
                    and _is_kw(stmt[k + 1], "atomic")
                    and _has_routine_header_before(stmt, k)
                ):
                    stack.append("atomic")
                    k += 2
                    continue
                if t.value == "case":
                    stack.append("case")
                elif t.value == "end":
                    stack.pop()
                    if not stack:
                        return k
        k += 1
    return len(stmt)


def _split_statements(tokens: list[Token]) -> list[list[Token]]:
    stmts: list[list[Token]] = []
    cur: list[Token] = []
    depth = 0
    atomic_stack: list[str] = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.kind == "OP" and tok.value in ("(", ")"):
            depth = depth + 1 if tok.value == "(" else max(0, depth - 1)
            cur.append(tok)
            i += 1
            continue
        if depth == 0 and tok.kind == "IDENT":
            if not _is_label_prev(tokens, i):
                if (
                    tok.value == "begin"
                    and i + 1 < len(tokens)
                    and _is_kw(tokens[i + 1], "atomic")
                    and _has_routine_header_before(cur, len(cur))
                ):
                    atomic_stack.append("atomic")
                    cur.append(tok)
                    cur.append(tokens[i + 1])
                    i += 2
                    continue
                if atomic_stack:
                    if tok.value == "case":
                        atomic_stack.append("case")
                    elif tok.value == "end":
                        atomic_stack.pop()
        if tok.kind == "OP" and tok.value == ";" and depth == 0 and not atomic_stack:
            if cur:
                stmts.append(cur)
                cur = []
        else:
            cur.append(tok)
        i += 1
    if cur:
        stmts.append(cur)
    return stmts


def _is_code_body_string(stmt: list[Token], idx: int) -> bool:
    """True when ``stmt[idx]`` is the code body of ``DO`` or ``CREATE FUNCTION/PROCEDURE``."""
    tok = stmt[idx]
    if tok.kind != "STRING" or not stmt:
        return False
    if idx > 0 and stmt[idx - 1].kind == "IDENT" and stmt[idx - 1].value == "do":
        return True
    if (
        idx >= 3
        and stmt[idx - 3].kind == "IDENT" and stmt[idx - 3].value == "do"
        and stmt[idx - 2].kind == "IDENT" and stmt[idx - 2].value == "language"
    ):
        return True
    if idx > 0 and stmt[idx - 1].kind == "IDENT" and stmt[idx - 1].value == "as":
        head = {t.value for t in stmt[:idx] if t.kind == "IDENT"}
        return "create" in head and bool(head & {"function", "procedure"})
    return False


def _ident_low(tok: Token) -> str:
    return tok.value.lower() if tok.kind in ("IDENT", "QIDENT") else ""


def _read_qname_ex(stmt: list[Token], i: int) -> tuple[str, int, bool]:
    parts: list[str] = []
    type_quoted = False
    if i < len(stmt) and stmt[i].kind in ("IDENT", "QIDENT"):
        parts.append(stmt[i].value.lower())
        type_quoted = stmt[i].kind == "QIDENT"
        i += 1
        while i + 1 < len(stmt) and stmt[i].kind == "OP" and stmt[i].value == "." and stmt[i + 1].kind in ("IDENT", "QIDENT"):
            parts.append(stmt[i + 1].value.lower())
            type_quoted = stmt[i + 1].kind == "QIDENT"
            i += 2
    return ".".join(parts), i, type_quoted


def _read_qname(stmt: list[Token], i: int) -> tuple[str, int]:
    qname, nxt, _ = _read_qname_ex(stmt, i)
    return qname, nxt


def _read_operator_qname(stmt: list[Token], i: int) -> tuple[str, int]:
    """Read a schema/catalog-qualified operator name like `pg_catalog.+` or `postgres.pg_catalog.<@`."""
    parts: list[str] = []
    while i < len(stmt) and stmt[i].kind in ("IDENT", "QIDENT"):
        parts.append(stmt[i].value.lower())
        i += 1
        if i < len(stmt) and stmt[i].kind == "OP" and stmt[i].value == ".":
            i += 1
        else:
            return ".".join(parts), i
    op_sym: list[str] = []
    while i < len(stmt) and stmt[i].kind == "OP" and stmt[i].value not in _NON_OP_NAME_OPS:
        op_sym.append(stmt[i].value)
        i += 1
    if op_sym:
        parts.append("".join(op_sym))
    return ".".join(parts), i


def _parse_defelem_qname(item: list[Token], start: int) -> tuple[str, bool, bool]:
    """Parse a DefElem qualified name from either IDENT/QIDENT tokens or a PG `Sconst` string."""
    if start >= len(item):
        return "", False, False
    tok = item[start]
    if tok.kind == "STRING":
        if start + 1 != len(item):
            return "", False, False
        try:
            sub_toks = tokenize_sql(tok.value, strict=True)
        except SqlLexError:
            return "", False, False
        if not sub_toks:
            return "", False, False
        qname, after, was_q = _read_qname_ex(sub_toks, 0)
        return qname, was_q, bool(qname) and after == len(sub_toks)
    if tok.kind in ("IDENT", "QIDENT"):
        qname, _, was_q = _read_qname_ex(item, start)
        return qname, was_q, bool(qname)
    return "", False, False


def _split_paren_items(stmt: list[Token], open_idx: int) -> tuple[list[list[Token]], int]:
    items, cur, depth, bdepth, idx = [], [], 0, 0, open_idx
    while idx < len(stmt):
        t = stmt[idx]
        if t.kind == "OP" and t.value == "(":
            depth += 1
            if depth > 1:
                cur.append(t)
        elif t.kind == "OP" and t.value == ")":
            depth -= 1
            if depth == 0:
                if cur:
                    items.append(cur)
                return items, idx + 1
            cur.append(t)
        elif t.kind == "OP" and t.value == "[":
            bdepth += 1
            if depth >= 1:
                cur.append(t)
        elif t.kind == "OP" and t.value == "]":
            bdepth = max(0, bdepth - 1)
            if depth >= 1:
                cur.append(t)
        elif t.kind == "OP" and t.value == "," and depth == 1 and bdepth == 0:
            if cur:
                items.append(cur)
                cur = []
        elif depth >= 1:
            cur.append(t)
        idx += 1
    if cur:
        items.append(cur)
    return items, idx


def _is_ignorable_char(ch: str) -> bool:
    if ch in ("\t", "\n", "\r", "\f", "\v"):
        return False
    if unicodedata.category(ch) in ("Cc", "Cf", "Mc", "Me", "Mn", "Zl", "Zp"):
        return True
    cp = ord(ch)
    return (
        cp in (0x115F, 0x1160, 0x2065, 0x3164, 0xFFA0)
        or 0xFFF0 <= cp <= 0xFFF8
        or 0xE0000 <= cp <= 0xE0FFF
    )


def _decode_json_unicode_escapes(text: str) -> tuple[list[str], bool]:
    def _sub(m: re.Match[str]) -> str:
        hex_val = m.group(1) or m.group(2) or m.group(3)
        if hex_val is not None:
            cp = int(hex_val, 16)
            return chr(cp) if cp <= 0x10FFFF else ""
        return m.group(4)

    cur = text
    layers: list[str] = []
    for _ in range(MAX_JSON_ESCAPE_DECODE_DEPTH):
        nxt = _combine_surrogate_pairs(_JSON_U_ESCAPE_RE.sub(_sub, cur))
        if nxt == cur:
            return layers, False
        layers.append(nxt)
        cur = nxt
    nxt = _combine_surrogate_pairs(_JSON_U_ESCAPE_RE.sub(_sub, cur))
    return layers, nxt != cur


def _normalize_location_text(text: str) -> str:
    combined = _combine_surrogate_pairs(text)
    cleaned = "".join(ch for ch in combined if not _is_ignorable_char(ch))
    nfkd = unicodedata.normalize("NFKD", cleaned)
    folded = "".join(ch for ch in nfkd if not _is_ignorable_char(ch))
    return folded.translate(_HOMOGLYPH_TRANS)


def _check_location_text(text: str) -> list[str]:
    hits: list[str] = []
    variants = [text]
    if "\\" in text:
        decoded_layers, exceeded = _decode_json_unicode_escapes(text)
        variants.extend(decoded_layers)
        if exceeded:
            hits.append("escape-depth-exceeded")
    for raw in variants:
        norm = _normalize_location_text(raw)
        expanded = _BOUNDARY_RE.sub(" ", norm)
        norm_folded = norm.casefold()
        expanded_folded = expanded.casefold()
        digits_spaced = re.sub(r"[0-9]+", " ", expanded_folded)
        for candidate in (norm_folded, expanded_folded, digits_spaced):
            for m in FORBIDDEN_COMPOUND_RE.finditer(candidate):
                tag = f"compound:{m.group(0)!r}"
                if tag not in hits:
                    hits.append(tag)
        for seg in _SEG_SPLIT_RE.split(expanded_folded):
            if not seg:
                continue
            low = seg
            base = _TRAILING_DIGITS_RE.sub("", low)
            if low in FORBIDDEN_SINGLE_SEGMENTS:
                tag = f"segment:{low}"
                if tag not in hits:
                    hits.append(tag)
            elif base and base in FORBIDDEN_SINGLE_SEGMENTS:
                tag = f"segment:{low}->{base}"
                if tag not in hits:
                    hits.append(tag)
    return hits


class _AuditState:
    def __init__(self, filename: str) -> None:
        self.filename = filename
        self.violations: list[str] = []
        self.schemas: set[str] = set()
        self.extensions: set[str] = set()
        self.event_triggers: set[tuple[str, str]] = set()
        self.json_columns: set[tuple[str, str, str]] = set()
        self.execute_count = 0

    def add(self, line: int, kind: str, detail: str) -> None:
        self.violations.append(f"{self.filename}:{line} [{kind}] {detail}")


_DDL_CREATE_MODIFIERS = frozenset({
    "constraint", "default", "global", "local", "materialized", "or",
    "procedural", "recursive", "replace", "temp", "temporary", "trusted",
    "unique", "unlogged",
})
_BANNED_SINGLE_CREATE_OBJECTS = frozenset({
    "aggregate", "cast", "collation", "conversion", "language", "operator",
    "publication", "rule", "server", "statistics", "subscription", "transform",
})
_BANNED_PAIR_CREATE_OBJECTS = frozenset({
    ("foreign", "data"), ("foreign", "table"), ("user", "mapping"), ("access", "method"), ("text", "search"),
})


def _is_kw(tok: Token, word: str) -> bool:
    return tok.kind == "IDENT" and tok.value == word


def _skip_words(stmt: list[Token], idx: int, words: tuple[str, ...]) -> int:
    end = idx + len(words)
    return end if (end <= len(stmt) and all(_is_kw(stmt[idx + k], words[k]) for k in range(len(words)))) else idx


def _is_table_constraint(tokens: list[Token], idx: int) -> bool:
    """True only for unquoted SQL table-constraint keywords (never quoted identifiers)."""
    if idx >= len(tokens) or tokens[idx].kind != "IDENT":
        return False
    kw = tokens[idx].value
    if kw in ("check", "constraint", "foreign", "like", "primary", "unique"):
        return True
    if kw == "exclude":
        nxt = tokens[idx + 1] if idx + 1 < len(tokens) else None
        return nxt is not None and (
            (nxt.kind == "IDENT" and nxt.value == "using") or (nxt.kind == "OP" and nxt.value == "(")
        )
    return False


def _is_create_trigger_stmt(stmt: list[Token]) -> bool:
    if not stmt or stmt[0].kind != "IDENT" or stmt[0].value != "create":
        return False
    i = 1
    while i < len(stmt) and stmt[i].kind == "IDENT" and stmt[i].value in ("or", "replace", "constraint", "event"):
        i += 1
    return i < len(stmt) and stmt[i].kind == "IDENT" and stmt[i].value == "trigger"


def _norm_base_type(qtype: str) -> str:
    return qtype.split(".")[-1].removeprefix("_") if qtype else ""


def _check_quoted_type_name(state: _AuditState, line: int, qtype: str, context: str, was_quoted: bool) -> bool:
    if not was_quoted or not qtype:
        return False
    if (state.filename, context, qtype) in ALLOWED_UNQUALIFIED_QUOTED_TYPES:
        return False
    parts = qtype.split(".")
    base = _norm_base_type(qtype)
    if len(parts) == 2 and parts[0] == "pg_catalog" and base in _REAL_PG_TYPE_NAMES:
        return False
    state.add(line, "quoted-type-name", f"quoted type {qtype!r} in {context}")
    return True


def _check_type_ref(state: _AuditState, line: int, qtype: str, context: str, *, was_quoted: bool = False) -> None:
    base = _norm_base_type(qtype)
    if base in FORBIDDEN_SPATIAL_TYPES:
        state.add(line, "forbidden-type", f"{base} in {context}")
    _check_quoted_type_name(state, line, qtype, context, was_quoted)


def _check_ddl_type(
    state: _AuditState,
    line: int,
    qtype: str,
    context: str,
    *,
    allow_fn_types: bool = False,
    was_quoted: bool = False,
) -> None:
    if not qtype:
        return
    base = _norm_base_type(qtype)
    if base in FORBIDDEN_SPATIAL_TYPES:
        state.add(line, "forbidden-type", f"{base} in {context}")
        return
    if _check_quoted_type_name(state, line, qtype, context, was_quoted):
        return
    parts = qtype.split(".")
    if len(parts) > 2:
        state.add(line, "unallowlisted-type", f"{qtype} in {context}")
        return
    schema = parts[0] if len(parts) == 2 else ""
    if schema == "" and qtype.startswith("_"):
        state.add(line, "unallowlisted-type", f"{qtype} in {context}")
        return
    if schema not in ("", "pg_catalog"):
        if allow_fn_types and qtype in ALLOWED_FUNCTION_SPINE_ROWTYPES:
            return
        state.add(line, "unallowlisted-type", f"{qtype} in {context}")
        return
    if base in ALLOWED_DDL_COLUMN_TYPES:
        return
    if allow_fn_types and base in ALLOWED_FUNCTION_EXTRA_TYPES:
        return
    state.add(line, "unallowlisted-type", f"{qtype} in {context}")


def _check_reserved_type_shadow(state: _AuditState, line: int, target: str, context: str) -> None:
    unqual = target.split(".")[-1] if target else ""
    if unqual.removeprefix("_") in RESERVED_SQL_TYPE_NAMES:
        state.add(line, "reserved-type-shadow", f"{context} {target} shadows built-in type {unqual!r}")


def _check_json_column(state: _AuditState, line: int, target: str, col: str, qtype: str) -> None:
    base = _norm_base_type(qtype)
    if base in ("json", "jsonb"):
        entry = (state.filename, target, col)
        state.json_columns.add(entry)
        if entry not in ALLOWED_MIGRATION_JSON_COLUMNS:
            state.add(line, "unallowlisted-json-column", f"{target}.{col} ({base})")


def _check_target_schema(state: _AuditState, line: int, qname: str, context: str) -> None:
    if not qname or "." not in qname:
        return
    parts = qname.split(".")
    if any(seg in SYSTEM_SCHEMAS for seg in parts[:-1]):
        state.add(line, "forbidden-system-schema", f"{qname} in {context}")
        return
    if len(parts) >= 3:
        state.add(line, "forbidden-ddl", f"catalog-qualified {qname} in {context}")
        return
    if parts[0] not in ALLOWED_SCHEMAS:
        state.add(line, "unallowlisted-schema", f"{qname} in {context}")


def _audit_column_items(state: _AuditState, target: str, items: list[list[Token]], kind: str) -> None:
    for item in items:
        if not item:
            continue
        if kind == "TABLE" and item[0].kind == "IDENT" and item[0].value == "like":
            state.add(item[0].line, "forbidden-ddl", f"CREATE TABLE {target} LIKE")
            continue
        if len(item) < 2 or (kind == "TABLE" and _is_table_constraint(item, 0)):
            continue
        col = _ident_low(item[0])
        if not col:
            continue
        qtype, _, was_q = _read_qname_ex(item, 1)
        _check_ddl_type(state, item[0].line, qtype, f"CREATE {kind} {target}.{col}", was_quoted=was_q)
        _check_json_column(state, item[0].line, target, col, qtype)


def _audit_create_clause(state: _AuditState, stmt: list[Token], start: int) -> None:
    line, i, mods = stmt[start].line, start + 1, set()
    while i < len(stmt) and stmt[i].kind == "IDENT" and stmt[i].value in _DDL_CREATE_MODIFIERS:
        mods.add(stmt[i].value)
        i += 1
    if i >= len(stmt) or stmt[i].kind != "IDENT":
        return
    obj = stmt[i].value
    nxt = stmt[i + 1].value if (i + 1 < len(stmt) and stmt[i + 1].kind == "IDENT") else ""

    if obj == "view" and "materialized" in mods:
        state.add(line, "forbidden-ddl", "CREATE MATERIALIZED VIEW")
        return
    if obj in _BANNED_SINGLE_CREATE_OBJECTS:
        suffix = f" {nxt.upper()}" if (obj == "operator" and nxt in ("class", "family")) else ""
        state.add(line, "forbidden-ddl", f"CREATE {obj.upper()}{suffix}")
        if obj == "operator" and nxt not in ("class", "family"):
            op_target, _ = _read_operator_qname(stmt, i + 1)
            _check_target_schema(state, line, op_target, "CREATE OPERATOR")
        return
    if obj == "event" and nxt == "trigger":
        trig_name = _read_qname(stmt, i + 2)[0]
        entry = (state.filename, trig_name)
        state.event_triggers.add(entry)
        if entry not in ALLOWED_EVENT_TRIGGERS:
            state.add(line, "forbidden-ddl", f"CREATE EVENT TRIGGER {trig_name}")
        return
    if (obj, nxt) in _BANNED_PAIR_CREATE_OBJECTS:
        state.add(line, "forbidden-ddl", f"CREATE {obj.upper()} {nxt.upper()}")
        return

    j = i + 1
    if obj == "schema":
        schema_name = _read_qname(stmt, _skip_words(stmt, _skip_words(stmt, j, ("if", "not", "exists")), ("authorization",)))[0]
        state.schemas.add(schema_name)
        if schema_name not in ALLOWED_SCHEMAS:
            state.add(line, "unallowlisted-schema", f"CREATE SCHEMA {schema_name}")
        return
    if obj == "extension":
        ext_name, k = _read_qname(stmt, _skip_words(stmt, j, ("if", "not", "exists")))
        state.extensions.add(ext_name)
        if ext_name not in ALLOWED_EXTENSIONS:
            state.add(line, "unallowlisted-extension", f"CREATE EXTENSION {ext_name}")
        for p in range(k, len(stmt) - 1):
            if _is_kw(stmt[p], "schema"):
                target_schema = _read_qname(stmt, p + 1)[0]
                if target_schema in SYSTEM_SCHEMAS:
                    state.add(stmt[p].line, "forbidden-system-schema", f"CREATE EXTENSION {ext_name} SCHEMA {target_schema}")
                elif target_schema not in ALLOWED_SCHEMAS:
                    state.add(stmt[p].line, "unallowlisted-schema", f"CREATE EXTENSION {ext_name} SCHEMA {target_schema}")
        return
    if obj == "index":
        j = _skip_words(stmt, _skip_words(stmt, j, ("concurrently",)), ("if", "not", "exists"))
        if j < len(stmt) and not _is_kw(stmt[j], "on"):
            idx_name, j = _read_qname(stmt, j)
            _check_target_schema(state, line, idx_name, "CREATE INDEX")
        if j < len(stmt) and _is_kw(stmt[j], "on"):
            _check_target_schema(state, line, _read_qname(stmt, _skip_words(stmt, j + 1, ("only",)))[0], "CREATE INDEX ON")
        return
    if obj in ("trigger", "policy"):
        _obj_name, j = _read_qname(stmt, j)
        k = next((p for p in range(j, len(stmt)) if _is_kw(stmt[p], "on")), len(stmt))
        if k + 1 < len(stmt):
            _check_target_schema(state, line, _read_qname(stmt, k + 1)[0], f"CREATE {obj.upper()} ON")
        return

    target, j = _read_qname(stmt, _skip_words(stmt, j, ("if", "not", "exists")))
    _check_target_schema(state, line, target, f"CREATE {obj.upper()}")
    if obj in ("table", "view", "type", "domain", "sequence"):
        _check_reserved_type_shadow(state, line, target, f"CREATE {obj.upper()}")

    if obj == "table":
        if j + 1 < len(stmt) and _is_kw(stmt[j], "partition") and _is_kw(stmt[j + 1], "of"):
            state.add(stmt[j].line, "forbidden-ddl", f"CREATE TABLE {target} PARTITION OF")
            return
        if j < len(stmt) and _is_kw(stmt[j], "of"):
            state.add(stmt[j].line, "forbidden-ddl", f"CREATE TABLE {target} OF")
            return
        pdepth, audited_body = 0, False
        k = j
        while k < len(stmt):
            t = stmt[k]
            if t.kind == "OP" and t.value == "(":
                if pdepth == 0 and not audited_body:
                    items, after = _split_paren_items(stmt, k)
                    _audit_column_items(state, target, items, "TABLE")
                    audited_body = True
                    k = after
                    continue
                pdepth += 1
            elif t.kind == "OP" and t.value == ")":
                pdepth = max(0, pdepth - 1)
            elif pdepth == 0 and t.kind == "IDENT":
                if t.value == "as":
                    state.add(t.line, "forbidden-ddl", f"CREATE TABLE {target} AS")
                elif t.value == "inherits":
                    state.add(t.line, "forbidden-ddl", f"CREATE TABLE {target} INHERITS")
                elif t.value == "partition" and k + 1 < len(stmt) and _is_kw(stmt[k + 1], "of"):
                    state.add(t.line, "forbidden-ddl", f"CREATE TABLE {target} PARTITION OF")
            k += 1
    elif obj == "type":
        if j < len(stmt) and _ident_low(stmt[j]) == "as":
            j += 1
            if j < len(stmt) and stmt[j].kind == "OP" and stmt[j].value == "(":
                _audit_column_items(state, target, _split_paren_items(stmt, j)[0], "TYPE")
            elif j + 1 < len(stmt) and _ident_low(stmt[j]) == "range" and stmt[j + 1].value == "(":
                saw_subtype = False
                for item in _split_paren_items(stmt, j + 1)[0]:
                    if not item:
                        continue
                    opt = _ident_low(item[0])
                    has_eq = len(item) >= 3 and item[1].kind == "OP" and item[1].value == "="
                    if opt == "subtype":
                        saw_subtype = True
                        qtype, was_q, ok = _parse_defelem_qname(item, 2) if has_eq else ("", False, False)
                        if qtype:
                            _check_ddl_type(state, item[0].line, qtype, f"CREATE TYPE RANGE {target}", was_quoted=was_q)
                            _check_json_column(state, item[0].line, target, "<range>", qtype)
                        if not ok:
                            state.add(item[0].line, "unallowlisted-type", f"invalid SUBTYPE in CREATE TYPE RANGE {target}")
                    elif opt == "multirange_type_name":
                        mr_name, _, ok = _parse_defelem_qname(item, 2) if has_eq else ("", False, False)
                        if mr_name:
                            _check_target_schema(state, item[0].line, mr_name, f"CREATE TYPE RANGE {target} MULTIRANGE_TYPE_NAME")
                            _check_reserved_type_shadow(state, item[0].line, mr_name, f"CREATE TYPE RANGE {target} MULTIRANGE_TYPE_NAME")
                            if not all(0x20 <= ord(ch) <= 0x7E for ch in mr_name):
                                state.add(item[0].line, "non-ascii-identifier", f"MULTIRANGE_TYPE_NAME {mr_name!r} contains non-ASCII")
                        if not ok:
                            state.add(item[0].line, "forbidden-ddl", f"CREATE TYPE RANGE {target} invalid MULTIRANGE_TYPE_NAME")
                    elif opt in ("canonical", "subtype_diff"):
                        fn_name, _, ok = _parse_defelem_qname(item, 2) if has_eq else ("", False, False)
                        if fn_name:
                            fn_base = fn_name.split(".")[-1].removeprefix("_")
                            if fn_base in FORBIDDEN_SPATIAL_TYPES or fn_base in FORBIDDEN_SPATIAL_FUNCTIONS or fn_base.startswith("st_"):
                                state.add(item[0].line, "forbidden-spatial-function", f"{fn_name} in CREATE TYPE RANGE {target} {opt.upper()}")
                            if fn_base in FORBIDDEN_DYNAMIC_SQL_FUNCTIONS or fn_base.startswith(("dblink", "pg_read_", "pg_ls_")):
                                state.add(item[0].line, "forbidden-dynamic-sql", f"{fn_name} in CREATE TYPE RANGE {target} {opt.upper()}")
                            if fn_base in FORBIDDEN_STAT_IDENTIFIERS or fn_base.startswith("pg_stat_"):
                                state.add(item[0].line, "forbidden-stat-ref", f"{fn_name} in CREATE TYPE RANGE {target} {opt.upper()}")
                        if not ok:
                            state.add(item[0].line, "forbidden-ddl", f"CREATE TYPE RANGE {target} invalid {opt.upper()}")
                    elif opt in ("subtype_opclass", "collation"):
                        op_qname, _, ok = _parse_defelem_qname(item, 2) if has_eq else ("", False, False)
                        if op_qname and "." in op_qname:
                            op_parts = op_qname.split(".")
                            if any(seg == "information_schema" for seg in op_parts[:-1]):
                                state.add(item[0].line, "forbidden-system-schema", f"{op_qname} in CREATE TYPE RANGE {target} {opt.upper()}")
                            elif len(op_parts) >= 3:
                                state.add(item[0].line, "forbidden-ddl", f"catalog-qualified {op_qname} in CREATE TYPE RANGE {target} {opt.upper()}")
                            elif op_parts[0] not in ALLOWED_SCHEMAS and op_parts[0] != "pg_catalog":
                                state.add(item[0].line, "unallowlisted-schema", f"{op_qname} in CREATE TYPE RANGE {target} {opt.upper()}")
                        if not ok:
                            state.add(item[0].line, "forbidden-ddl", f"CREATE TYPE RANGE {target} invalid {opt.upper()}")
                if not saw_subtype:
                    state.add(line, "unallowlisted-type", f"missing SUBTYPE in CREATE TYPE RANGE {target}")
        else:
            state.add(line, "forbidden-ddl", f"CREATE TYPE {target} (base/shell type without AS)")
    elif obj == "domain":
        qtype, _, was_q = _read_qname_ex(stmt, _skip_words(stmt, j, ("as",)))
        _check_ddl_type(state, line, qtype, f"CREATE DOMAIN {target}", was_quoted=was_q)
        _check_json_column(state, line, target, "<domain>", qtype)
    elif obj in ("function", "procedure"):
        saw_param_list = False
        if j < len(stmt) and stmt[j].kind == "OP" and stmt[j].value == "(":
            params, j = _split_paren_items(stmt, j)
            saw_param_list = True
            for param in params:
                _audit_function_param(state, target, param)
        pdepth, bdepth, case_depth, return_idx = 0, 0, 0, -1
        k = j
        while k < len(stmt):
            t = stmt[k]
            if t.kind == "OP" and t.value in ("(", ")"):
                pdepth = pdepth + 1 if t.value == "(" else max(0, pdepth - 1)
                k += 1
                continue
            if t.kind == "OP" and t.value in ("[", "]"):
                bdepth = bdepth + 1 if t.value == "[" else max(0, bdepth - 1)
                k += 1
                continue
            if pdepth != 0 or bdepth != 0:
                k += 1
                continue
            prev_is_label = _is_label_prev(stmt, k)
            if _is_kw(t, "begin") and not prev_is_label and k + 1 < len(stmt) and _is_kw(stmt[k + 1], "atomic") and saw_param_list and return_idx < 0:
                k = _find_matching_atomic_end(stmt, k) + 1
                continue
            if return_idx < 0 and saw_param_list and _is_sql_body_return_kw(stmt, k):
                return_idx = k
                k += 1
                continue
            if return_idx >= 0:
                if _is_kw(t, "case") and not prev_is_label:
                    case_depth += 1
                    k += 1
                    continue
                if _is_kw(t, "end") and not prev_is_label and case_depth > 0:
                    case_depth -= 1
                    k += 1
                    continue
                if case_depth != 0 or not _is_trailing_fn_opt_kw(stmt, k, return_idx):
                    k += 1
                    continue
            if _is_kw(t, "returns"):
                if _skip_words(stmt, k, ("returns", "null", "on", "null", "input")) > k:
                    k += 1
                    continue
                r = _skip_words(stmt, k + 1, ("setof",))
                if r + 1 < len(stmt) and _is_kw(stmt[r], "table") and stmt[r + 1].value == "(":
                    for col_item in _split_paren_items(stmt, r + 1)[0]:
                        if len(col_item) >= 2:
                            qtype, _, was_q = _read_qname_ex(col_item, 1)
                            _check_ddl_type(state, col_item[0].line, qtype, f"RETURNS TABLE {target}", allow_fn_types=True, was_quoted=was_q)
                else:
                    qtype, _, was_q = _read_qname_ex(stmt, r)
                    _check_ddl_type(state, t.line, qtype, f"RETURNS {target}", allow_fn_types=True, was_quoted=was_q)
            elif _is_kw(t, "set"):
                _audit_guc_set(state, stmt, k, scope="function", fn_target=target)
            elif _is_kw(t, "reset"):
                state.add(t.line, "forbidden-guc", f"{target} RESET")
            k += 1


def _starts_exact_multiword_type(tokens: list[Token], idx: int) -> bool:
    for seq in _EXACT_MULTIWORD_TYPES:
        end = idx + len(seq)
        if end <= len(tokens) and all(_is_kw(tokens[idx + k], seq[k]) for k in range(len(seq))):
            return True
    return False


def _consume_param_mode(tokens: list[Token], idx: int) -> int:
    """Consume PG18 `arg_class`: 2-token `IN OUT` or single-token `IN`/`OUT`/`INOUT`/`VARIADIC`."""
    if idx < len(tokens) and tokens[idx].kind == "IDENT":
        if tokens[idx].value == "in" and idx + 1 < len(tokens) and _is_kw(tokens[idx + 1], "out"):
            return idx + 2
        if tokens[idx].value in _PARAM_MODES:
            return idx + 1
    return idx


def _audit_function_param(state: _AuditState, fn_name: str, param: list[Token]) -> None:
    end = next(
        (i for i in range(len(param))
         if _is_kw(param[i], "default") or (param[i].kind == "OP" and param[i].value == "=")),
        len(param),
    )
    head = param[:end]
    if not head:
        return
    idx = _consume_param_mode(head, 0)
    has_mode = idx > 0
    if idx >= len(head):
        return
    q1, after1, q1_quoted = _read_qname_ex(head, idx)
    if not has_mode:
        after_post_mode = _consume_param_mode(head, after1)
        if after_post_mode != after1:
            if after_post_mode < len(head):
                qtype, _, was_q = _read_qname_ex(head, after_post_mode)
                _check_ddl_type(state, head[after_post_mode].line, qtype, f"FUNCTION {fn_name} param", allow_fn_types=True, was_quoted=was_q)
            return
    if after1 < len(head) and head[after1].kind in ("IDENT", "QIDENT") and not _starts_exact_multiword_type(head, idx):
        qtype, _, was_q = _read_qname_ex(head, after1)
        _check_ddl_type(state, head[after1].line, qtype, f"FUNCTION {fn_name} param", allow_fn_types=True, was_quoted=was_q)
    else:
        _check_ddl_type(state, head[idx].line, q1, f"FUNCTION {fn_name} param", allow_fn_types=True, was_quoted=q1_quoted)


def _audit_alter_set_schema(state: _AuditState, stmt: list[Token], start: int, obj: str) -> None:
    depth = 0
    for idx in range(start, len(stmt) - 2):
        t = stmt[idx]
        if t.kind == "OP" and t.value in ("(", ")"):
            depth = depth + 1 if t.value == "(" else max(0, depth - 1)
        elif depth == 0 and t.kind == "IDENT" and t.value == "set" and _ident_low(stmt[idx + 1]) == "schema":
            new_schema = _read_qname(stmt, idx + 2)[0]
            if new_schema in SYSTEM_SCHEMAS:
                state.add(t.line, "forbidden-system-schema", f"ALTER {obj.upper()} SET SCHEMA {new_schema}")
            elif new_schema not in ALLOWED_SCHEMAS:
                state.add(t.line, "unallowlisted-schema", f"ALTER {obj.upper()} SET SCHEMA {new_schema}")


def _audit_alter_clause(state: _AuditState, stmt: list[Token], start: int) -> None:
    line = stmt[start].line
    if start + 1 >= len(stmt) or stmt[start + 1].kind != "IDENT":
        return
    obj, j = stmt[start + 1].value, start + 2
    if obj in ("column", "attribute"):
        return
    _audit_alter_set_schema(state, stmt, j, obj)
    if obj == "extension":
        ext_name, k = _read_qname(stmt, j)
        if ext_name not in ALLOWED_EXTENSIONS:
            state.add(line, "forbidden-extension", f"ALTER EXTENSION {ext_name}")
        for t in stmt[k:]:
            if t.kind == "IDENT" and t.value == "add":
                state.add(t.line, "forbidden-extension", f"ALTER EXTENSION {ext_name} ADD")
                break
        return
    if obj == "schema":
        schema_name, k = _read_qname(stmt, j)
        if schema_name in SYSTEM_SCHEMAS:
            state.add(line, "forbidden-system-schema", f"ALTER SCHEMA {schema_name}")
        if k + 2 < len(stmt) and (_ident_low(stmt[k]), _ident_low(stmt[k + 1])) == ("rename", "to"):
            new_schema = _read_qname(stmt, k + 2)[0]
            if new_schema in SYSTEM_SCHEMAS:
                state.add(stmt[k].line, "forbidden-system-schema", f"ALTER SCHEMA {schema_name} RENAME TO {new_schema}")
            elif new_schema not in ALLOWED_SCHEMAS:
                state.add(stmt[k].line, "unallowlisted-schema", f"ALTER SCHEMA {schema_name} RENAME TO {new_schema}")
        return
    if obj in ("role", "user", "database", "system"):
        depth = 0
        for idx in range(j, len(stmt)):
            t = stmt[idx]
            if t.kind == "OP" and t.value in ("(", ")"):
                depth = depth + 1 if t.value == "(" else max(0, depth - 1)
            elif depth == 0 and _is_kw(t, "set"):
                _audit_guc_set(state, stmt, idx, scope="object")
            elif depth == 0 and _is_kw(t, "reset"):
                state.add(t.line, "forbidden-guc", f"ALTER {obj.upper()} RESET")
        return
    if obj in ("materialized", "foreign") and j < len(stmt) and _ident_low(stmt[j]) in ("view", "table"):
        obj, j = _ident_low(stmt[j]), j + 1
    elif obj == "foreign" and j + 1 < len(stmt) and _is_kw(stmt[j], "data") and _is_kw(stmt[j + 1], "wrapper"):
        obj, j = "foreign data wrapper", j + 2
    elif obj == "operator" and j < len(stmt) and _ident_low(stmt[j]) in ("family", "class"):
        obj, j = f"operator {_ident_low(stmt[j])}", j + 1
    elif (
        obj == "text"
        and j + 1 < len(stmt)
        and _is_kw(stmt[j], "search")
        and _ident_low(stmt[j + 1]) in ("configuration", "dictionary", "parser", "template")
    ):
        obj, j = f"text search {_ident_low(stmt[j + 1])}", j + 2
    if obj == "operator":
        target, j = _read_operator_qname(stmt, _skip_words(stmt, j, ("if", "exists")))
        _check_target_schema(state, line, target, "ALTER OPERATOR")
        state.add(line, "forbidden-ddl", f"ALTER OPERATOR {target}")
        return
    target, j = _read_qname(stmt, _skip_words(stmt, _skip_words(stmt, j, ("if", "exists")), ("only",)))
    _check_target_schema(state, line, target, f"ALTER {obj.upper()}")
    if obj in ("trigger", "policy", "rule"):
        k = next((p for p in range(j, len(stmt)) if _is_kw(stmt[p], "on")), len(stmt))
        if k + 1 < len(stmt):
            _check_target_schema(state, line, _read_qname(stmt, k + 1)[0], f"ALTER {obj.upper()} ON")
    if obj in ("table", "view", "type", "domain", "sequence"):
        rdepth = 0
        for idx in range(j, len(stmt) - 2):
            if stmt[idx].kind == "OP" and stmt[idx].value in ("(", ")"):
                rdepth = rdepth + 1 if stmt[idx].value == "(" else max(0, rdepth - 1)
            elif rdepth == 0 and _is_kw(stmt[idx], "rename") and _is_kw(stmt[idx + 1], "to"):
                _check_reserved_type_shadow(state, stmt[idx].line, _read_qname(stmt, idx + 2)[0], f"ALTER {obj.upper()} RENAME TO")

    if obj == "table":
        depth = 0
        for idx in range(j, len(stmt)):
            t = stmt[idx]
            if t.kind == "OP" and t.value in ("(", ")"):
                depth = depth + 1 if t.value == "(" else max(0, depth - 1)
            elif depth == 0 and t.kind == "IDENT" and t.value == "add":
                k = idx + 1
                has_col_kw = k < len(stmt) and stmt[k].kind == "IDENT" and stmt[k].value == "column"
                if has_col_kw:
                    k += 1
                k = _skip_words(stmt, k, ("if", "not", "exists"))
                is_alter_col_add = (
                    not has_col_kw
                    and k < len(stmt)
                    and stmt[k].kind == "IDENT"
                    and stmt[k].value in ("generated", "identity")
                    and idx >= 2
                    and stmt[idx - 1].kind in ("IDENT", "QIDENT")
                    and (
                        _is_kw(stmt[idx - 2], "alter")
                        or (idx >= 3 and _is_kw(stmt[idx - 2], "column") and _is_kw(stmt[idx - 3], "alter"))
                    )
                )
                if k < len(stmt) and not is_alter_col_add and (has_col_kw or not _is_table_constraint(stmt, k)):
                    col = _ident_low(stmt[k])
                    if col:
                        qtype, _, was_q = _read_qname_ex(stmt, k + 1)
                        _check_ddl_type(state, stmt[k].line, qtype, f"ALTER TABLE {target} ADD {col}", was_quoted=was_q)
                        _check_json_column(state, stmt[k].line, target, col, qtype)
            elif depth == 0 and t.kind == "IDENT" and t.value == "alter":
                k = _skip_words(stmt, idx + 1, ("column",))
                if k < len(stmt) and stmt[k].kind in ("IDENT", "QIDENT"):
                    col = _ident_low(stmt[k])
                    k = _skip_words(stmt, k + 1, ("set", "data"))
                    if k < len(stmt) and _is_kw(stmt[k], "type"):
                        qtype, _, was_q = _read_qname_ex(stmt, k + 1)
                        _check_ddl_type(state, stmt[k].line, qtype, f"ALTER TABLE {target} ALTER {col} TYPE", was_quoted=was_q)
                        _check_json_column(state, stmt[k].line, target, col, qtype)
            elif depth == 0 and _is_kw(t, "inherit"):
                state.add(t.line, "forbidden-ddl", f"ALTER TABLE {target} INHERIT")
            elif depth == 0 and _is_kw(t, "attach") and idx + 1 < len(stmt) and _is_kw(stmt[idx + 1], "partition"):
                state.add(t.line, "forbidden-ddl", f"ALTER TABLE {target} ATTACH PARTITION")
    elif obj in ("function", "procedure", "routine"):
        depth = 0
        for idx in range(j, len(stmt)):
            t = stmt[idx]
            if t.kind == "OP" and t.value in ("(", ")"):
                depth = depth + 1 if t.value == "(" else max(0, depth - 1)
            elif depth == 0 and _is_kw(t, "set"):
                _audit_guc_set(state, stmt, idx, scope="function", fn_target=target)
            elif depth == 0 and _is_kw(t, "reset"):
                state.add(t.line, "forbidden-guc", f"ALTER {obj.upper()} {target} RESET")
    elif obj == "type":
        depth = 0
        for k in range(j, len(stmt) - 2):
            if stmt[k].kind == "OP" and stmt[k].value in ("(", ")"):
                depth = depth + 1 if stmt[k].value == "(" else max(0, depth - 1)
                continue
            if depth != 0:
                continue
            if stmt[k].kind == "IDENT" and stmt[k].value == "add" and _ident_low(stmt[k + 1]) == "attribute":
                col = _ident_low(stmt[k + 2])
                qtype, _, was_q = _read_qname_ex(stmt, k + 3)
                _check_ddl_type(state, stmt[k].line, qtype, f"ALTER TYPE {target} ADD ATTRIBUTE {col}", was_quoted=was_q)
                _check_json_column(state, stmt[k].line, target, col, qtype)
            elif stmt[k].kind == "IDENT" and stmt[k].value == "alter" and _ident_low(stmt[k + 1]) == "attribute":
                col = _ident_low(stmt[k + 2])
                t_idx = _skip_words(stmt, k + 3, ("set", "data"))
                if t_idx < len(stmt) and _ident_low(stmt[t_idx]) == "type":
                    qtype, _, was_q = _read_qname_ex(stmt, t_idx + 1)
                    _check_ddl_type(state, stmt[k].line, qtype, f"ALTER TYPE {target} ALTER ATTRIBUTE {col} TYPE", was_quoted=was_q)
                    _check_json_column(state, stmt[k].line, target, col, qtype)


def _audit_drop_clause(state: _AuditState, stmt: list[Token], start: int) -> None:
    line = stmt[start].line
    if start + 1 >= len(stmt) or stmt[start + 1].kind != "IDENT":
        return
    obj, j = stmt[start + 1].value, start + 2
    if obj in ("materialized", "foreign") and j < len(stmt) and _ident_low(stmt[j]) in ("view", "table"):
        obj, j = _ident_low(stmt[j]), j + 1
    elif obj == "operator" and j < len(stmt) and _ident_low(stmt[j]) in ("family", "class"):
        obj, j = f"operator {_ident_low(stmt[j])}", j + 1
        target, _ = _read_qname(stmt, _skip_words(stmt, j, ("if", "exists")))
        _check_target_schema(state, line, target, f"DROP {obj.upper()}")
        state.add(line, "forbidden-ddl", f"DROP {obj.upper()} {target}")
        return
    elif obj == "operator":
        k = _skip_words(stmt, j, ("if", "exists"))
        while k < len(stmt):
            if _is_kw(stmt[k], "cascade") or _is_kw(stmt[k], "restrict"):
                break
            op_target, nxt_k = _read_operator_qname(stmt, k)
            if nxt_k == k:
                break
            k = nxt_k
            _check_target_schema(state, line, op_target, "DROP OPERATOR")
            state.add(line, "forbidden-ddl", f"DROP OPERATOR {op_target}")
            if k < len(stmt) and stmt[k].kind == "OP" and stmt[k].value == "(":
                _, k = _split_paren_items(stmt, k)
            if k < len(stmt) and stmt[k].kind == "OP" and stmt[k].value == ",":
                k += 1
            else:
                break
        return
    elif (
        obj == "text"
        and j + 1 < len(stmt)
        and _is_kw(stmt[j], "search")
        and _ident_low(stmt[j + 1]) in ("configuration", "dictionary", "parser", "template")
    ):
        obj, j = f"text search {_ident_low(stmt[j + 1])}", j + 2
    if obj == "schema":
        k = _skip_words(stmt, j, ("if", "exists"))
        while k < len(stmt):
            if _is_kw(stmt[k], "cascade") or _is_kw(stmt[k], "restrict"):
                break
            schema_name, nxt_k = _read_qname(stmt, k)
            if nxt_k == k:
                break
            k = nxt_k
            if schema_name in SYSTEM_SCHEMAS:
                state.add(line, "forbidden-system-schema", f"DROP SCHEMA {schema_name}")
            elif schema_name and schema_name not in ALLOWED_SCHEMAS:
                state.add(line, "unallowlisted-schema", f"DROP SCHEMA {schema_name}")
            if k < len(stmt) and stmt[k].kind == "OP" and stmt[k].value == ",":
                k += 1
            else:
                break
        return
    if obj in ("trigger", "policy", "rule"):
        j = _skip_words(stmt, j, ("if", "exists"))
        _, j = _read_qname(stmt, j)
        k = next((p for p in range(j, len(stmt)) if _is_kw(stmt[p], "on")), len(stmt))
        if k + 1 < len(stmt):
            _check_target_schema(state, line, _read_qname(stmt, k + 1)[0], f"DROP {obj.upper()} ON")
        return
    if obj == "index":
        j = _skip_words(stmt, j, ("concurrently",))
    if obj in (
        "table", "view", "function", "procedure", "routine", "aggregate",
        "type", "domain", "sequence", "index", "collation", "conversion",
        "statistics", "publication", "subscription",
        "text search configuration", "text search dictionary",
        "text search parser", "text search template",
    ):
        k = _skip_words(stmt, j, ("if", "exists"))
        while k < len(stmt):
            if _is_kw(stmt[k], "cascade") or _is_kw(stmt[k], "restrict"):
                break
            target, nxt_k = _read_qname(stmt, k)
            if nxt_k == k:
                break
            k = nxt_k
            _check_target_schema(state, line, target, f"DROP {obj.upper()}")
            if k < len(stmt) and stmt[k].kind == "OP" and stmt[k].value == "(":
                _, k = _split_paren_items(stmt, k)
            if k < len(stmt) and stmt[k].kind == "OP" and stmt[k].value == ",":
                k += 1
            else:
                break


def _audit_prepare_clause(state: _AuditState, stmt: list[Token], start: int) -> None:
    k = start + 1
    if k >= len(stmt) or stmt[k].kind not in ("IDENT", "QIDENT"):
        return
    if _is_kw(stmt[k], "transaction") and (k + 1 >= len(stmt) or not (stmt[k + 1].kind == "OP" and stmt[k + 1].value == "(")):
        return
    plan_name = stmt[k].value.lower()
    k += 1
    if k < len(stmt) and stmt[k].kind == "OP" and stmt[k].value == "(":
        for item in _split_paren_items(stmt, k)[0]:
            if item:
                qtype, _, was_q = _read_qname_ex(item, 0)
                _check_ddl_type(state, item[0].line, qtype, f"PREPARE {plan_name} param", was_quoted=was_q)


def _is_trailing_fn_opt_kw(stmt: list[Token], k: int, return_idx: int) -> bool:
    """True when token `k` starts a trailing function option (`SET`/`RESET`/`LANGUAGE`/`RETURNS`) after `RETURN <expr>`."""
    if k <= return_idx + 1 or k + 1 >= len(stmt):
        return False
    prev = stmt[k - 1]
    prev_is_dot_attr = k >= 2 and stmt[k - 2].kind == "OP" and stmt[k - 2].value == "."
    prev_is_expr_end = (
        prev.kind in ("QIDENT", "STRING", "NUMBER")
        or (prev.kind == "OP" and (prev.value in (")", "]") or prev.value.startswith("$")))
        or (prev.kind == "IDENT" and (prev_is_dot_attr or prev.value not in _NON_EXPR_END_KWS))
    )
    if not prev_is_expr_end:
        return False
    tok, nxt = stmt[k], stmt[k + 1]
    if _is_kw(tok, "set") or _is_kw(tok, "reset"):
        return nxt.kind in ("IDENT", "QIDENT")
    if _is_kw(tok, "language"):
        return nxt.kind in ("IDENT", "QIDENT", "STRING") and not _is_non_language_clause_prev(stmt, k)
    if _is_kw(tok, "returns"):
        return nxt.kind in ("IDENT", "QIDENT")
    return False


def _is_sql_body_return_kw(stmt: list[Token], idx: int) -> bool:
    """True when `RETURN` at `idx` starts a SQL-body `RETURN <expr>` clause, not an identifier."""
    if not _is_kw(stmt[idx], "return"):
        return False
    if idx > 0:
        prev = stmt[idx - 1]
        if prev.kind == "OP" and prev.value in (".", "=", ","):
            return False
        if prev.kind == "IDENT" and prev.value in _NON_RETURN_BODY_PREVS:
            return False
    return True


def _is_non_language_clause_prev(stmt: list[Token], idx: int) -> bool:
    if idx <= 0:
        return False
    prev = stmt[idx - 1]
    return (prev.kind == "OP" and prev.value == ".") or (
        prev.kind == "IDENT" and prev.value in _NON_LANGUAGE_CLAUSE_PREVS
    )


def _stmt_language(stmt: list[Token]) -> str:
    pdepth = 0
    lang = ""
    idx = 0
    while idx < len(stmt):
        tok = stmt[idx]
        if tok.kind == "OP" and tok.value in ("(", ")"):
            pdepth = pdepth + 1 if tok.value == "(" else max(0, pdepth - 1)
            idx += 1
            continue
        if pdepth != 0 or tok.kind != "IDENT":
            idx += 1
            continue
        if (
            tok.value == "begin"
            and not _is_label_prev(stmt, idx)
            and idx + 1 < len(stmt)
            and _is_kw(stmt[idx + 1], "atomic")
            and _has_routine_header_before(stmt, idx)
        ):
            idx = _find_matching_atomic_end(stmt, idx) + 1
            continue
        if tok.value in ("create", "do") and _is_stmt_or_block_start(stmt, idx):
            lang = ""
            idx += 1
            continue
        if tok.value == "language" and idx + 1 < len(stmt):
            if not _is_non_language_clause_prev(stmt, idx) and _stmt_allows_language_clause(stmt, idx):
                if stmt[idx + 1].kind in ("IDENT", "QIDENT", "STRING"):
                    lang = stmt[idx + 1].value.lower()
        idx += 1
    return lang


def _is_stmt_or_block_start(stmt: list[Token], idx: int) -> bool:
    if idx == 0:
        return True
    prev = stmt[idx - 1]
    if prev.kind == "IDENT" and prev.value in ("begin", "then", "else", "loop"):
        return True
    if idx >= 2 and _is_kw(prev, "atomic") and _is_kw(stmt[idx - 2], "begin"):
        return True
    return idx >= 2 and prev.kind == "OP" and prev.value == ">" and stmt[idx - 2].kind == "OP" and stmt[idx - 2].value == ">"


def _skip_leading_labels(stmt: list[Token], idx: int = 0) -> int:
    while (
        idx + 4 < len(stmt)
        and stmt[idx].kind == "OP" and stmt[idx].value == "<"
        and stmt[idx + 1].kind == "OP" and stmt[idx + 1].value == "<"
        and stmt[idx + 2].kind in ("IDENT", "QIDENT")
        and stmt[idx + 3].kind == "OP" and stmt[idx + 3].value == ">"
        and stmt[idx + 4].kind == "OP" and stmt[idx + 4].value == ">"
    ):
        idx += 5
    return idx


def _skip_plpgsql_block_prefixes(stmt: list[Token], idx: int = 0) -> int:
    """Skip leading PL/pgSQL `#<directive> <arg>` options and `<<label>>` prefixes."""
    while idx < len(stmt):
        nxt = _skip_leading_labels(stmt, idx)
        if nxt != idx:
            idx = nxt
            continue
        if (
            idx + 2 < len(stmt)
            and stmt[idx].kind == "OP" and stmt[idx].value == "#"
            and stmt[idx + 1].kind == "IDENT"
            and stmt[idx + 2].kind in ("IDENT", "QIDENT", "NUMBER", "STRING")
        ):
            idx += 3
            continue
        break
    return idx


def _audit_declare_var(state: _AuditState, stmt: list[Token], start: int) -> None:
    while start < len(stmt) and _is_kw(stmt[start], "declare"):
        start += 1
    if start + 1 >= len(stmt) or stmt[start].kind not in ("IDENT", "QIDENT") or _is_kw(stmt[start], "begin"):
        return
    var = _ident_low(stmt[start])
    k = start + 1
    if k < len(stmt) and _is_kw(stmt[k], "constant"):
        k += 1
    if k < len(stmt) and _is_kw(stmt[k], "no"):
        k += 1
    if k < len(stmt) and _is_kw(stmt[k], "scroll"):
        k += 1
    if k >= len(stmt) or _is_kw(stmt[k], "alias"):
        return
    if _is_kw(stmt[k], "cursor"):
        if k + 1 < len(stmt) and stmt[k + 1].kind == "OP" and stmt[k + 1].value == "(":
            for param in _split_paren_items(stmt, k + 1)[0]:
                _audit_function_param(state, f"CURSOR {var}", param)
        return
    qtype, _, was_q = _read_qname_ex(stmt, k)
    _check_type_ref(state, stmt[k].line, qtype, f"DECLARE {var}", was_quoted=was_q)


def _audit_guc_set(
    state: _AuditState,
    stmt: list[Token],
    start: int,
    *,
    scope: str = "stmt",
    fn_target: str | None = None,
) -> None:
    k = start + 1
    if k < len(stmt) and stmt[k].kind == "IDENT" and stmt[k].value in ("session", "local"):
        k += 1
    if k >= len(stmt):
        return
    if _is_kw(stmt[k], "schema"):
        if scope != "stmt" and not (k + 1 < len(stmt) and stmt[k + 1].kind == "STRING"):
            return
        guc, k = "search_path", k + 1
    else:
        guc, k = _read_qname(stmt, k)
    if not guc:
        state.add(stmt[start].line, "forbidden-guc", f"SET ({scope})")
        return
    if guc != "search_path":
        if scope == "stmt" and guc in ALLOWED_STATEMENT_GUCS:
            return
        state.add(stmt[start].line, "forbidden-guc", f"SET {guc} ({scope})")
        return
    if k < len(stmt) and ((stmt[k].kind == "OP" and stmt[k].value == "=") or _is_kw(stmt[k], "to")):
        k += 1
    targets: list[tuple[int, str]] = []

    def _push_target(tok: Token) -> None:
        if tok.kind == "STRING":
            for part in tok.value.split(","):
                cleaned = re.sub(r'^[\s"]+|[\s"]+$', "", part).lower()
                if cleaned:
                    targets.append((tok.line, cleaned))
        else:
            targets.append((tok.line, tok.value.lower()))

    if k < len(stmt) and stmt[k].kind in ("IDENT", "QIDENT", "STRING"):
        _push_target(stmt[k])
        k += 1
        while k + 1 < len(stmt) and stmt[k].kind == "OP" and stmt[k].value == "," and stmt[k + 1].kind in ("IDENT", "QIDENT", "STRING"):
            _push_target(stmt[k + 1])
            k += 2
    names = tuple(name for _, name in targets)
    if fn_target is not None:
        if "information_schema" in names:
            state.add(stmt[start].line, "forbidden-system-schema", f"{fn_target} SET search_path = {', '.join(names)}")
            return
        if names == ("pg_catalog",) and (state.filename, fn_target) in ALLOWED_BARE_PG_CATALOG_SEARCH_PATH:
            return
        if names in ALLOWED_FUNCTION_PG_CATALOG_SEARCH_PATHS:
            return
        for ln, name in targets:
            if name in SYSTEM_SCHEMAS:
                state.add(ln, "forbidden-system-schema", f"{fn_target} SET search_path = {name}")
            elif name not in ALLOWED_SCHEMAS and name != "pg_temp":
                state.add(ln, "unallowlisted-schema", f"{fn_target} SET search_path = {name}")
        return
    for ln, name in targets:
        if name in SYSTEM_SCHEMAS:
            state.add(ln, "forbidden-system-schema", f"SET search_path = {name}")
        elif name not in ALLOWED_SCHEMAS and name != "pg_temp":
            state.add(ln, "unallowlisted-schema", f"SET search_path = {name}")


def _is_cte_with_kw(stmt: list[Token], idx: int) -> bool:
    """True only when `WITH` at idx introduces a CTE clause, never WITH ORDINALITY/TIME/etc."""
    if idx < 0 or idx >= len(stmt) or not _is_kw(stmt[idx], "with"):
        return False
    if idx + 1 < len(stmt) and _is_kw(stmt[idx + 1], "ordinality"):
        return False
    if idx == 0 or _is_stmt_or_block_start(stmt, idx):
        return True
    prev = stmt[idx - 1]
    return (prev.kind == "OP" and prev.value == "(") or (
        prev.kind == "IDENT" and prev.value in ("as", "query", "union", "intersect", "except", "all", "distinct")
    )


def _is_cte_or_view_as_query(stmt: list[Token], as_idx: int) -> bool:
    """True only when `) AS (` belongs to a WITH CTE or CREATE VIEW column list."""
    if as_idx < 3 or stmt[as_idx - 1].kind != "OP" or stmt[as_idx - 1].value != ")":
        return False
    depth, open_p = 0, -1
    for p in range(as_idx - 1, -1, -1):
        if stmt[p].kind == "OP" and stmt[p].value == ")":
            depth += 1
        elif stmt[p].kind == "OP" and stmt[p].value == "(":
            depth -= 1
            if depth == 0:
                open_p = p
                break
    if open_p < 2:
        return False
    name_idx = open_p - 1
    if stmt[name_idx].kind not in ("IDENT", "QIDENT"):
        return False
    if name_idx >= 2 and stmt[name_idx - 1].kind == "OP" and stmt[name_idx - 1].value == ".":
        # Schema-qualified name before `(` can only be CREATE VIEW schema.v(...) AS (...), never a CTE.
        v_idx = name_idx - 2
        return v_idx >= 1 and stmt[v_idx].kind in ("IDENT", "QIDENT") and _is_kw(stmt[v_idx - 1], "view")
    prev = stmt[name_idx - 1]
    if _is_kw(prev, "view") or _is_kw(prev, "prepare") or _is_cte_with_kw(stmt, name_idx - 1):
        return True
    if _is_kw(prev, "recursive") and name_idx >= 2 and _is_cte_with_kw(stmt, name_idx - 2):
        return True
    if prev.kind == "OP" and prev.value == ",":
        # Subsequent CTE `, cte2(...) AS (...)` vs `FROM t1, fn(...) AS (...)`.
        d = 0
        for p in range(name_idx - 2, -1, -1):
            t = stmt[p]
            if t.kind == "OP" and t.value == ")":
                d += 1
            elif t.kind == "OP" and t.value == "(":
                if d == 0:
                    return False
                d -= 1
            elif d == 0:
                if _is_cte_with_kw(stmt, p):
                    return True
                if t.kind == "IDENT" and t.value in (
                    "from", "join", "select", "where", "group", "having", "order",
                    "returning", "values", "insert", "update", "delete", "merge",
                ):
                    return False
    return False


def _is_cte_as_materialized(stmt: list[Token], as_idx: int) -> bool:
    """True only when `AS MATERIALIZED (` belongs to a `WITH` CTE definition."""
    if (
        as_idx < 2
        or as_idx + 2 >= len(stmt)
        or not _is_kw(stmt[as_idx + 1], "materialized")
        or stmt[as_idx + 2].kind != "OP"
        or stmt[as_idx + 2].value != "("
    ):
        return False
    if stmt[as_idx - 1].kind == "OP" and stmt[as_idx - 1].value == ")":
        return _is_cte_or_view_as_query(stmt, as_idx)
    name_idx = as_idx - 1
    if stmt[name_idx].kind not in ("IDENT", "QIDENT"):
        return False
    prev = stmt[name_idx - 1]
    if _is_cte_with_kw(stmt, name_idx - 1):
        return True
    if _is_kw(prev, "recursive") and name_idx >= 2 and _is_cte_with_kw(stmt, name_idx - 2):
        return True
    if prev.kind == "OP" and prev.value == ",":
        d = 0
        for p in range(name_idx - 2, -1, -1):
            t = stmt[p]
            if t.kind == "OP" and t.value == ")":
                d += 1
            elif t.kind == "OP" and t.value == "(":
                if d == 0:
                    return False
                d -= 1
            elif d == 0:
                if _is_cte_with_kw(stmt, p):
                    return True
                if t.kind == "IDENT" and t.value in (
                    "from", "join", "select", "where", "group", "having", "order",
                    "returning", "values", "insert", "update", "delete", "merge",
                ):
                    return False
    return False


def _is_view_or_prepare_as_values(stmt: list[Token], as_idx: int) -> bool:
    """True only for `CREATE VIEW ... AS VALUES (...)` or `PREPARE ... AS VALUES (...)`."""
    if (
        as_idx + 2 >= len(stmt)
        or not _is_kw(stmt[as_idx + 1], "values")
        or stmt[as_idx + 2].kind != "OP"
        or stmt[as_idx + 2].value != "("
    ):
        return False
    if _in_from_clause(stmt, as_idx):
        return False
    d = 0
    for p in range(as_idx - 1, -1, -1):
        t = stmt[p]
        if t.kind == "OP" and t.value == ")":
            d += 1
        elif t.kind == "OP" and t.value == "(":
            if d == 0:
                return False
            d -= 1
        elif d == 0 and t.kind == "IDENT":
            if t.value == "view":
                c = p - 1
                while c >= 0 and stmt[c].kind == "IDENT" and stmt[c].value in _DDL_CREATE_MODIFIERS:
                    c -= 1
                return c >= 0 and _is_kw(stmt[c], "create") and _is_stmt_or_block_start(stmt, c)
            if t.value == "prepare" and _is_stmt_or_block_start(stmt, p):
                return True
            if t.value in (
                "from", "join", "select", "where", "group", "having", "order",
                "returning", "values", "insert", "update", "delete", "merge",
                "union", "intersect", "except",
            ):
                return False
    return False


def _after_cte_search_or_cycle(stmt: list[Token], idx: int) -> bool:
    """True when `idx` immediately follows a CTE `SEARCH ... SET col` or `CYCLE ... USING col` clause."""
    if idx < 5 or stmt[idx - 1].kind not in ("IDENT", "QIDENT"):
        return False
    if not (_is_kw(stmt[idx - 2], "set") or _is_kw(stmt[idx - 2], "using")):
        return False
    want_kw = "search" if _is_kw(stmt[idx - 2], "set") else "cycle"
    depth = 0
    for p in range(idx - 3, -1, -1):
        t = stmt[p]
        if t.kind == "OP" and t.value == ")":
            depth += 1
        elif t.kind == "OP" and t.value == "(":
            if depth == 0:
                return False
            depth -= 1
        elif depth == 0 and t.kind == "IDENT":
            if t.value == want_kw and p > 0:
                prev = stmt[p - 1]
                if prev.kind == "OP" and prev.value == ")":
                    return True
                if want_kw == "cycle" and _after_cte_search_or_cycle(stmt, p):
                    return True
                return False
            if t.value in ("select", "from", "where", "insert", "update", "delete", "merge", "with"):
                return False
    return False


def _is_cte_query_body(items: list[list[Token]]) -> bool:
    """True only when AS (...) holds a CTE/view query body, never a record coldeflist."""
    if not items or not items[0]:
        return False
    first = items[0]
    t0 = first[0]
    if t0.kind != "IDENT":
        return False
    if t0.value in ("select", "with", "table"):
        return True
    if t0.value == "values":
        return len(first) >= 2 and first[1].kind == "OP" and first[1].value == "("
    if t0.value in ("insert", "merge"):
        return len(first) >= 3 and _is_kw(first[1], "into")
    if t0.value == "delete":
        return len(first) >= 3 and _is_kw(first[1], "from")
    if t0.value == "update":
        if len(first) < 5:
            return False
        for m in range(2, len(first) - 2):
            if (
                _is_kw(first[m], "set")
                and first[m - 1].kind != "OP"
                and not _is_kw(first[m - 1], "collate")
                and any(t.kind == "OP" and t.value == "=" for t in first[m + 1 :])
            ):
                return True
        return False
    return False


def _is_nested_columns_clause(item: list[Token]) -> bool:
    """True only for JSON_TABLE NESTED [PATH] '<str>' [AS <alias>] COLUMNS (...)."""
    if len(item) < 4 or not _is_kw(item[0], "nested"):
        return False
    start = 3 if (_is_kw(item[1], "path") and item[2].kind == "STRING") else (2 if item[1].kind == "STRING" else -1)
    if start < 0:
        return False
    return any(
        _is_kw(item[p], "columns") and item[p + 1].kind == "OP" and item[p + 1].value == "("
        for p in range(start, len(item) - 1)
    )


def _audit_record_coldefs(
    state: _AuditState,
    items: list[list[Token]],
    context: str,
    *,
    is_table_columns: bool = False,
) -> None:
    for item in items:
        if len(item) < 2 or item[0].kind not in ("IDENT", "QIDENT") or item[1].kind not in ("IDENT", "QIDENT"):
            continue
        if is_table_columns and _is_nested_columns_clause(item):
            continue
        if is_table_columns and len(item) >= 3 and _is_kw(item[1], "for") and _is_kw(item[2], "ordinality"):
            continue
        qtype, _, was_q = _read_qname_ex(item, 1)
        _check_ddl_type(state, item[1].line, qtype, f"{context} {item[0].value}", was_quoted=was_q)


def _skip_type_suffix(tokens: list[Token], p: int) -> int:
    """Advance past typmods `(n)`, multi-word type suffixes (`with time zone`), and array `[]`."""
    while p < len(tokens):
        if tokens[p].kind == "IDENT" and tokens[p].value in _TYPE_SUFFIX_KWS:
            p += 1
        elif tokens[p].kind == "OP" and tokens[p].value == "(":
            _, p = _split_paren_items(tokens, p)
        elif tokens[p].kind == "OP" and tokens[p].value == "[":
            if p + 1 < len(tokens) and tokens[p + 1].kind == "OP" and tokens[p + 1].value == "]":
                p += 2
            elif p + 2 < len(tokens) and tokens[p + 1].kind == "NUMBER" and tokens[p + 2].kind == "OP" and tokens[p + 2].value == "]":
                p += 3
            else:
                break
        else:
            break
    return p


def _collect_columns_path_tokens(
    items: list[list[Token]],
    exempt_path_tokens: set[int],
    *,
    allow_default_before_path: bool = False,
) -> None:
    """Record exact STRING tokens belonging to JSON_TABLE / XMLTABLE PATH clauses."""
    for item in items:
        if _is_nested_columns_clause(item) and _is_kw(item[1], "path"):
            exempt_path_tokens.add(id(item[2]))
            continue
        if (
            len(item) < 4
            or item[0].kind not in ("IDENT", "QIDENT")
            or item[1].kind not in ("IDENT", "QIDENT")
            or (len(item) >= 3 and _is_kw(item[1], "for") and _is_kw(item[2], "ordinality"))
        ):
            continue
        _, p, _ = _read_qname_ex(item, 1)
        p = _skip_type_suffix(item, p)
        while p < len(item):
            if _is_kw(item[p], "exists") or _is_kw(item[p], "null"):
                p += 1
            elif _is_kw(item[p], "not") and p + 1 < len(item) and _is_kw(item[p + 1], "null"):
                p += 2
            elif _is_kw(item[p], "format") and p + 1 < len(item) and _is_kw(item[p + 1], "json"):
                p += 2
                if p + 1 < len(item) and _is_kw(item[p], "encoding"):
                    p += 2
            elif _is_kw(item[p], "collate") and p + 1 < len(item):
                p += 2
            elif allow_default_before_path and _is_kw(item[p], "default") and p + 1 < len(item):
                p += 1
                pdepth, bdepth, case_depth = 0, 0, 0
                prev_expr_end = False
                while p < len(item):
                    t = item[p]
                    if t.kind == "OP" and t.value == "(":
                        pdepth += 1
                        prev_expr_end = False
                    elif t.kind == "OP" and t.value == ")":
                        pdepth = max(0, pdepth - 1)
                        prev_expr_end = True
                    elif t.kind == "OP" and t.value == "[":
                        bdepth += 1
                        prev_expr_end = False
                    elif t.kind == "OP" and t.value == "]":
                        bdepth = max(0, bdepth - 1)
                        prev_expr_end = True
                    elif pdepth == 0 and bdepth == 0:
                        prev_is_dot = p > 0 and item[p - 1].kind == "OP" and item[p - 1].value == "."
                        prev_is_label = _is_label_prev(item, p)
                        if _is_kw(t, "case") and not prev_is_label:
                            case_depth += 1
                            prev_expr_end = False
                        elif _is_kw(t, "end") and not prev_is_label and case_depth > 0:
                            case_depth -= 1
                            prev_expr_end = True
                        elif case_depth == 0 and prev_expr_end and (
                            _is_kw(t, "path")
                            or _is_kw(t, "null")
                            or (_is_kw(t, "not") and p + 1 < len(item) and _is_kw(item[p + 1], "null"))
                        ):
                            break
                        elif _is_kw(t, "operator") and p + 1 < len(item) and item[p + 1].kind == "OP" and item[p + 1].value == "(":
                            _, p = _split_paren_items(item, p + 1)
                            prev_expr_end = False
                            continue
                        elif t.kind == "OP":
                            prev_expr_end = t.value.startswith("$")
                        elif t.kind in ("STRING", "NUMBER", "QIDENT"):
                            prev_expr_end = True
                        elif t.kind == "IDENT":
                            if t.value == "zone" and p >= 2 and _is_kw(item[p - 1], "time") and _is_kw(item[p - 2], "at"):
                                prev_expr_end = False
                            else:
                                prev_expr_end = prev_is_dot or t.value not in _NON_EXPR_END_KWS
                    p += 1
            elif _is_kw(item[p], "path") and p + 1 < len(item) and item[p + 1].kind == "STRING":
                if p + 2 == len(item) or (item[p + 2].kind == "IDENT" and item[p + 2].value in _POST_PATH_OPTION_KWS):
                    exempt_path_tokens.add(id(item[p + 1]))
                break
            else:
                break


def _is_insert_values_clause(stmt: list[Token], idx: int) -> bool:
    """True only for INSERT INTO <qname> [AS <alias>] (<cols>) VALUES (...)."""
    if idx < 4 or not _is_kw(stmt[idx], "values") or stmt[idx - 1].kind != "OP" or stmt[idx - 1].value != ")":
        return False
    depth, open_p = 0, -1
    for p in range(idx - 1, -1, -1):
        if stmt[p].kind == "OP" and stmt[p].value == ")":
            depth += 1
        elif stmt[p].kind == "OP" and stmt[p].value == "(":
            depth -= 1
            if depth == 0:
                open_p = p
                break
    if open_p < 3:
        return False
    k = open_p - 1
    if k >= 2 and stmt[k].kind in ("IDENT", "QIDENT") and _is_kw(stmt[k - 1], "as"):
        k -= 2
    if k >= 2 and stmt[k].kind in ("IDENT", "QIDENT") and stmt[k - 1].kind == "OP" and stmt[k - 1].value == ".":
        k -= 2
    return k >= 2 and stmt[k].kind in ("IDENT", "QIDENT") and _is_kw(stmt[k - 1], "into") and _is_kw(stmt[k - 2], "insert")


def _audit_rows_from_coldefs(state: _AuditState, stmt: list[Token], open_idx: int) -> None:
    for item in _split_paren_items(stmt, open_idx)[0]:
        depth = 0
        for k, tok in enumerate(item):
            if tok.kind == "OP" and tok.value == "(":
                depth += 1
            elif tok.kind == "OP" and tok.value == ")":
                depth = max(0, depth - 1)
            elif (
                depth == 0
                and k > 0
                and item[k - 1].kind == "OP"
                and item[k - 1].value == ")"
                and _is_kw(tok, "as")
                and k + 1 < len(item)
                and item[k + 1].kind == "OP"
                and item[k + 1].value == "("
            ):
                _audit_record_coldefs(state, _split_paren_items(item, k + 1)[0], "ROWS FROM column")


def _audit_table_columns_func(
    state: _AuditState,
    stmt: list[Token],
    open_idx: int,
    fn: str,
    exempt_path_tokens: set[int],
) -> None:
    top_items, close_after = _split_paren_items(stmt, open_idx)
    if fn == "json_table":
        body_end = (
            close_after - 1
            if close_after > open_idx + 1 and stmt[close_after - 1].kind == "OP" and stmt[close_after - 1].value == ")"
            else close_after
        )
        body = stmt[open_idx + 1 : body_end]
        for k, tok in enumerate(body):
            if (
                _is_kw(tok, "columns")
                and not (k > 0 and body[k - 1].kind == "OP" and body[k - 1].value == ".")
                and k + 1 < len(body)
                and body[k + 1].kind == "OP"
                and body[k + 1].value == "("
            ):
                col_items = _split_paren_items(body, k + 1)[0]
                _audit_record_coldefs(state, col_items, f"{fn.upper()} COLUMNS", is_table_columns=True)
                _collect_columns_path_tokens(col_items, exempt_path_tokens, allow_default_before_path=False)
        return

    in_cols = False
    for item in top_items:
        if not in_cols:
            pdepth, bdepth, case_depth = 0, 0, 0
            saw_passing, doc_start = False, -1
            for p, tok in enumerate(item):
                if tok.kind == "OP" and tok.value == "(":
                    pdepth += 1
                elif tok.kind == "OP" and tok.value == ")":
                    pdepth = max(0, pdepth - 1)
                elif tok.kind == "OP" and tok.value == "[":
                    bdepth += 1
                elif tok.kind == "OP" and tok.value == "]":
                    bdepth = max(0, bdepth - 1)
                elif pdepth == 0 and bdepth == 0:
                    prev_is_label = _is_label_prev(item, p)
                    if _is_kw(tok, "case") and not prev_is_label:
                        case_depth += 1
                    elif _is_kw(tok, "end") and not prev_is_label:
                        case_depth = max(0, case_depth - 1)
                    elif case_depth == 0:
                        prev_is_expr_end = p > 0 and (
                            item[p - 1].kind in ("IDENT", "QIDENT", "STRING", "NUMBER")
                            or (
                                item[p - 1].kind == "OP"
                                and (item[p - 1].value in (")", "]") or item[p - 1].value.startswith("$"))
                            )
                        )
                        if not saw_passing and _is_kw(tok, "passing") and prev_is_expr_end:
                            saw_passing = True
                            doc_start = (
                                p + 3
                                if (
                                    p + 2 < len(item)
                                    and _is_kw(item[p + 1], "by")
                                    and item[p + 2].kind == "IDENT"
                                    and item[p + 2].value in ("ref", "value")
                                )
                                else p + 1
                            )
                        elif (
                            saw_passing
                            and p > doc_start
                            and _is_kw(tok, "columns")
                            and prev_is_expr_end
                            and not (p + 1 < len(item) and item[p + 1].kind == "OP" and item[p + 1].value == "(")
                        ):
                            in_cols = True
                            rest = item[p + 1 :]
                            if rest:
                                _audit_record_coldefs(state, [rest], f"{fn.upper()} COLUMNS", is_table_columns=True)
                                _collect_columns_path_tokens([rest], exempt_path_tokens, allow_default_before_path=True)
                            break
        else:
            _audit_record_coldefs(state, [item], f"{fn.upper()} COLUMNS", is_table_columns=True)
            _collect_columns_path_tokens([item], exempt_path_tokens, allow_default_before_path=True)


def _is_expr_from_keyword(stmt: list[Token], from_idx: int) -> bool:
    """True when `FROM` belongs to EXTRACT/TRIM/SUBSTRING/OVERLAY(... FROM ...)."""
    depth = 0
    for p in range(from_idx - 1, -1, -1):
        t = stmt[p]
        if t.kind == "OP" and t.value == ")":
            depth += 1
        elif t.kind == "OP" and t.value == "(":
            if depth == 0:
                return p > 0 and stmt[p - 1].kind == "IDENT" and stmt[p - 1].value in _NON_FROM_CLAUSE_EXPR_FUNCS
            depth -= 1
    return False


def _preceding_call_name(stmt: list[Token], alias_idx: int) -> str:
    """Return lowercase function name of the `fn(...)` call immediately before `alias_idx`."""
    p = alias_idx - 1
    if p >= 1 and _is_kw(stmt[p], "ordinality") and _is_kw(stmt[p - 1], "with"):
        p -= 2
    if p < 1 or stmt[p].kind != "OP" or stmt[p].value != ")":
        return ""
    depth = 0
    for k in range(p, -1, -1):
        if stmt[k].kind == "OP" and stmt[k].value == ")":
            depth += 1
        elif stmt[k].kind == "OP" and stmt[k].value == "(":
            depth -= 1
            if depth == 0:
                return stmt[k - 1].value.lower() if (k > 0 and stmt[k - 1].kind in ("IDENT", "QIDENT")) else ""
    return ""


def _in_from_clause(stmt: list[Token], idx: int) -> bool:
    """True when scanning backward from `idx` hits FROM/JOIN/USING before SELECT/WHERE/HAVING/ORDER."""
    depth = 0
    for p in range(idx - 1, -1, -1):
        t = stmt[p]
        if t.kind == "OP" and t.value == ")":
            depth += 1
        elif t.kind == "OP" and t.value == "(":
            if depth == 0:
                prev = stmt[p - 1] if p > 0 else None
                if prev is not None and (
                    (prev.kind == "OP" and prev.value in ("(", ","))
                    or (prev.kind == "IDENT" and prev.value in _FROM_PAREN_PREFIX_KWS)
                ):
                    continue
                return False
            depth -= 1
        elif depth == 0 and t.kind == "IDENT":
            if t.value == "from":
                if p > 0 and _is_kw(stmt[p - 1], "distinct"):
                    continue
                if _is_expr_from_keyword(stmt, p):
                    continue
                return True
            if t.value == "join":
                return True
            if t.value == "using":
                nxt = stmt[p + 1] if p + 1 < len(stmt) else None
                if nxt is not None and ((nxt.kind == "OP" and nxt.value != "(") or _is_kw(nxt, "operator")):
                    continue
                return True
            if t.value in (
                "select", "where", "having", "order", "group",
                "returning", "window", "limit", "offset", "union", "intersect", "except",
            ):
                return False
    return False


def _is_window_spec_tokens(spec: list[Token], num_items: int) -> bool:
    """True when `spec` is a valid SQL window-specification clause inside `OVER (...)`."""
    if not spec:
        return True
    t0 = spec[0]
    t1 = spec[1] if len(spec) >= 2 else None
    if (
        t0.kind == "IDENT"
        and t0.value in ("partition", "order")
        and t1 is not None
        and _is_kw(t1, "by")
        and len(spec) >= 3
        and not (spec[2].kind == "OP" and spec[2].value == "[")
        and not _is_kw(spec[2], "collate")
        and not (
            len(spec) >= 6
            and _is_kw(spec[2], "array")
            and spec[3].kind == "OP" and spec[3].value == "["
            and spec[4].kind == "NUMBER"
            and spec[5].kind == "OP" and spec[5].value == "]"
        )
        and not (
            _is_kw(spec[2], "array")
            and (
                len(spec) == 3
                or not (spec[3].kind == "OP" and spec[3].value in ("[", "("))
            )
        )
    ):
        return True
    return (
        num_items == 1
        and t0.kind == "IDENT"
        and t0.value in ("range", "rows", "groups")
        and t1 is not None
        and (
            (t1.kind == "IDENT" and t1.value in ("between", "unbounded", "current"))
            or t1.kind == "NUMBER"
        )
        and any(
            _is_kw(t, "preceding")
            or _is_kw(t, "following")
            or (_is_kw(t, "current") and m + 1 < len(spec) and _is_kw(spec[m + 1], "row"))
            for m, t in enumerate(spec[1:], start=1)
        )
    )


def _stmt_allows_language_clause(stmt: list[Token], lang_idx: int) -> bool:
    """True when depth-0 `LANGUAGE` belongs to DO or CREATE/ALTER FUNCTION/PROCEDURE header."""
    depth, bdepth, case_depth = 0, 0, 0
    saw_create_or_alter = False
    in_header = False
    is_routine_header = False
    saw_param_list = False
    return_idx = -1
    k = 0
    while k < lang_idx:
        t = stmt[k]
        if t.kind == "OP" and t.value in ("(", ")"):
            prev_depth = depth
            depth = depth + 1 if t.value == "(" else max(0, depth - 1)
            if prev_depth == 1 and depth == 0 and is_routine_header:
                saw_param_list = True
            k += 1
            continue
        if t.kind == "OP" and t.value in ("[", "]"):
            bdepth = bdepth + 1 if t.value == "[" else max(0, bdepth - 1)
            k += 1
            continue
        if depth != 0 or bdepth != 0 or t.kind != "IDENT":
            k += 1
            continue
        prev_is_label = _is_label_prev(stmt, k)
        if t.value == "do" and _is_stmt_or_block_start(stmt, k):
            in_header = True
            is_routine_header = False
            saw_param_list = False
            saw_create_or_alter = False
            return_idx = -1
            case_depth = 0
        elif (
            t.value == "begin"
            and not prev_is_label
            and k + 1 < len(stmt)
            and _is_kw(stmt[k + 1], "atomic")
            and is_routine_header
            and saw_param_list
            and return_idx < 0
        ):
            end_idx = _find_matching_atomic_end(stmt, k)
            if lang_idx <= end_idx:
                return False
            k = end_idx + 1
            continue
        elif return_idx < 0 and is_routine_header and saw_param_list and _is_sql_body_return_kw(stmt, k):
            return_idx = k
            case_depth = 0
        elif return_idx >= 0:
            if t.value == "case" and not prev_is_label:
                case_depth += 1
            elif t.value == "end" and not prev_is_label and case_depth > 0:
                case_depth -= 1
        elif t.value in ("create", "alter") and _is_stmt_or_block_start(stmt, k):
            saw_create_or_alter = True
            in_header = False
            is_routine_header = False
            saw_param_list = False
            return_idx = -1
            case_depth = 0
        elif saw_create_or_alter:
            if t.value in ("function", "procedure"):
                in_header = True
                is_routine_header = True
                saw_param_list = False
                saw_create_or_alter = False
                return_idx = -1
                case_depth = 0
            elif t.value not in ("or", "replace"):
                saw_create_or_alter = False
        k += 1
    if return_idx >= 0:
        return in_header and depth == 0 and bdepth == 0 and case_depth == 0 and _is_trailing_fn_opt_kw(stmt, lang_idx, return_idx)
    return in_header


def _audit_statement(
    state: _AuditState,
    stmt: list[Token],
    nest_depth: int,
    is_sql_context: bool,
    is_code_stream: bool,
    next_bodies: list[tuple[int, str, bool, bool]],
) -> None:
    kw0 = stmt[0].value if (stmt and stmt[0].kind == "IDENT") else ""
    is_priv_stmt = kw0 in ("grant", "revoke") or (
        kw0 == "alter" and len(stmt) >= 3 and (_ident_low(stmt[1]), _ident_low(stmt[2])) == ("default", "privileges")
    )
    is_trigger_stmt = _is_create_trigger_stmt(stmt)
    has_execute = any(t.kind == "IDENT" and t.value == "execute" for t in stmt)
    body_lang = _stmt_language(stmt)
    pdepth = 0
    active_dml: list[str] = [""]
    exempt_path_tokens: set[int] = set()

    idx = 0
    while idx < len(stmt):
        tok = stmt[idx]
        if tok.kind == "OP" and tok.value == "(":
            pdepth += 1
            active_dml.append("")
            idx += 1
            continue
        if tok.kind == "OP" and tok.value == ")":
            pdepth = max(0, pdepth - 1)
            if len(active_dml) > 1:
                active_dml.pop()
            idx += 1
            continue

        if (
            is_code_stream
            and pdepth == 0
            and _is_kw(tok, "begin")
            and idx + 1 < len(stmt)
            and _is_kw(stmt[idx + 1], "atomic")
            and not _is_label_prev(stmt, idx)
            and _has_routine_header_before(stmt, idx)
        ):
            end_idx = _find_matching_atomic_end(stmt, idx)
            for sub_stmt in _split_statements(stmt[idx + 2 : end_idx]):
                _audit_statement(state, sub_stmt, nest_depth, True, is_code_stream, next_bodies)
            idx = end_idx + 1
            continue

        if is_code_stream:
            if nest_depth == 0 and tok.kind == "OP" and tok.value == "\\":
                state.add(tok.line, "forbidden-metacommand", "backslash metacommand in SQL stream")

            if tok.kind == "OP" and tok.value == "::" and idx + 1 < len(stmt):
                qtype, _, was_q = _read_qname_ex(stmt, idx + 1)
                _check_type_ref(state, tok.line, qtype, "type cast", was_quoted=was_q)
            elif tok.kind == "IDENT" and tok.value == "cast" and idx + 1 < len(stmt) and stmt[idx + 1].value == "(":
                flat = [t for part in _split_paren_items(stmt, idx + 1)[0] for t in part]
                for k in range(len(flat) - 1):
                    if _is_kw(flat[k], "as"):
                        qtype, _, was_q = _read_qname_ex(flat, k + 1)
                        _check_type_ref(state, flat[k].line, qtype, "CAST(... AS ...)", was_quoted=was_q)
            elif (
                tok.kind == "STRING"
                and idx > 0
                and stmt[idx - 1].kind in ("IDENT", "QIDENT")
                and id(tok) not in exempt_path_tokens
                and not _is_code_body_string(stmt, idx)
            ):
                was_q = stmt[idx - 1].kind == "QIDENT"
                qtype = (
                    f"{_ident_low(stmt[idx - 3])}.{_ident_low(stmt[idx - 1])}"
                    if idx >= 3 and stmt[idx - 2].kind == "OP" and stmt[idx - 2].value == "." and stmt[idx - 3].kind in ("IDENT", "QIDENT")
                    else _ident_low(stmt[idx - 1])
                )
                _check_type_ref(state, stmt[idx - 1].line, qtype, "typed literal", was_quoted=was_q)
            elif tok.kind in ("IDENT", "QIDENT") and idx + 1 < len(stmt) and stmt[idx + 1].kind == "OP" and stmt[idx + 1].value == "(":
                fn = tok.value.lower()
                if fn in FORBIDDEN_SPATIAL_TYPES or fn in FORBIDDEN_SPATIAL_FUNCTIONS or fn.startswith("st_"):
                    state.add(tok.line, "forbidden-spatial-function", f"{fn}(...)")
                elif fn == "set_config":
                    args = _split_paren_items(stmt, idx + 1)[0]
                    if args and len(args[0]) == 1 and args[0][0].kind == "STRING" and re.sub(r"\s+", "", args[0][0].value.lower()) == "search_path":
                        state.add(tok.line, "forbidden-system-schema", "set_config('search_path', ...)")
                    else:
                        state.add(tok.line, "forbidden-guc", "set_config(...)")
                elif fn in _JSON_RETURNING_FUNCS:
                    flat = [t for part in _split_paren_items(stmt, idx + 1)[0] for t in part]
                    for k in range(len(flat) - 1):
                        if _is_kw(flat[k], "returning"):
                            qtype, _, was_q = _read_qname_ex(flat, k + 1)
                            _check_ddl_type(state, flat[k].line, qtype, f"{fn.upper()} RETURNING", was_quoted=was_q)
                elif fn in _TABLE_COLUMNS_FUNCS:
                    _audit_table_columns_func(state, stmt, idx + 1, fn, exempt_path_tokens)
                elif idx > 0 and (
                    (stmt[idx - 1].kind == "OP" and stmt[idx - 1].value == ")")
                    or (_is_kw(stmt[idx - 1], "ordinality") and idx >= 2 and _is_kw(stmt[idx - 2], "with"))
                ):
                    from_with_ord = _is_kw(stmt[idx - 1], "ordinality") and idx >= 2 and _is_kw(stmt[idx - 2], "with")
                    is_clause_kw = (tok.kind == "IDENT" and fn in _NON_ALIAS_CLAUSE_KWS) or _is_insert_values_clause(stmt, idx)
                    items = _split_paren_items(stmt, idx + 1)[0]
                    first = items[0][0] if (items and items[0]) else None
                    second = items[0][1] if (items and len(items[0]) >= 2) else None
                    if not is_clause_kw and tok.kind == "IDENT" and fn == "filter":
                        is_clause_kw = (
                            not from_with_ord
                            and not _in_from_clause(stmt, idx)
                            and first is not None
                            and _is_kw(first, "where")
                        )
                    elif not is_clause_kw and tok.kind == "IDENT" and fn == "over":
                        prev_fn = _preceding_call_name(stmt, idx)
                        is_rec_fn = prev_fn in _RECORD_RETURNING_FUNCS or prev_fn == "from"
                        has_forbidden_coldef = any(
                            len(it) >= 2
                            and it[0].kind in ("IDENT", "QIDENT")
                            and it[1].kind in ("IDENT", "QIDENT")
                            and _norm_base_type(_read_qname_ex(it, 1)[0]) in FORBIDDEN_SPATIAL_TYPES
                            for it in items[1:]
                        )
                        if not from_with_ord and not is_rec_fn and not _in_from_clause(stmt, idx) and not has_forbidden_coldef:
                            first_item = items[0] if items else []
                            is_clause_kw = (
                                first is None
                                or _is_window_spec_tokens(first_item, len(items))
                                or (
                                    len(first_item) >= 3
                                    and first_item[0].kind in ("IDENT", "QIDENT")
                                    and _is_window_spec_tokens(first_item[1:], len(items))
                                )
                            )
                    if not is_clause_kw:
                        _audit_record_coldefs(state, items, f"record alias {fn}")

            if (
                _is_kw(tok, "rows")
                and idx + 2 < len(stmt)
                and _is_kw(stmt[idx + 1], "from")
                and stmt[idx + 2].kind == "OP"
                and stmt[idx + 2].value == "("
            ):
                _audit_rows_from_coldefs(state, stmt, idx + 2)

            if _is_kw(tok, "as"):
                if idx + 2 < len(stmt) and stmt[idx + 1].kind in ("IDENT", "QIDENT") and stmt[idx + 2].kind == "OP" and stmt[idx + 2].value == "(":
                    as_items = _split_paren_items(stmt, idx + 2)[0]
                    if not (
                        (_is_cte_as_materialized(stmt, idx) and _is_cte_query_body(as_items))
                        or _is_view_or_prepare_as_values(stmt, idx)
                    ):
                        _audit_record_coldefs(state, as_items, f"record alias {stmt[idx + 1].value}")
                elif (
                    idx > 0
                    and (
                        (stmt[idx - 1].kind == "OP" and stmt[idx - 1].value == ")")
                        or (_is_kw(stmt[idx - 1], "ordinality") and idx >= 2 and _is_kw(stmt[idx - 2], "with"))
                    )
                    and idx + 1 < len(stmt)
                    and stmt[idx + 1].kind == "OP"
                    and stmt[idx + 1].value == "("
                ):
                    as_items = _split_paren_items(stmt, idx + 1)[0]
                    if not (_is_cte_or_view_as_query(stmt, idx) and _is_cte_query_body(as_items)):
                        _audit_record_coldefs(state, as_items, "record column")

            if tok.kind == "IDENT" and tok.value == "execute":
                nxt = stmt[idx + 1] if idx + 1 < len(stmt) else None
                is_trig_exec = is_trigger_stmt and nxt is not None and nxt.kind == "IDENT" and nxt.value in ("function", "procedure")
                if not is_priv_stmt and not is_trig_exec:
                    state.execute_count += 1

            if pdepth == 0 and tok.kind == "IDENT" and tok.value == "language":
                if (
                    not _is_non_language_clause_prev(stmt, idx)
                    and _stmt_allows_language_clause(stmt, idx)
                    and idx + 1 < len(stmt)
                    and stmt[idx + 1].kind in ("IDENT", "QIDENT", "STRING")
                ):
                    lang = stmt[idx + 1].value.lower()
                    if lang not in ALLOWED_FUNCTION_LANGUAGES:
                        state.add(tok.line, "forbidden-language", f"LANGUAGE {lang}")

            if is_sql_context and not is_priv_stmt and tok.kind == "IDENT":
                cur_dml = active_dml[-1]
                if (
                    tok.value in ("insert", "merge")
                    and cur_dml == ""
                    and idx + 1 < len(stmt)
                    and _is_kw(stmt[idx + 1], "into")
                    and (
                        idx == 0
                        or _is_stmt_or_block_start(stmt, idx)
                        or (stmt[idx - 1].kind == "OP" and stmt[idx - 1].value in ("(", ")"))
                        or _after_cte_search_or_cycle(stmt, idx)
                    )
                ):
                    active_dml[-1] = tok.value
                elif tok.value == "select" and cur_dml == "":
                    active_dml[-1] = "select"
                elif tok.value == "into":
                    is_legit_dml_into = (
                        cur_dml in ("insert", "merge")
                        and idx > 0
                        and _is_kw(stmt[idx - 1], cur_dml)
                    )
                    if is_legit_dml_into:
                        active_dml[-1] = "done"
                    else:
                        state.add(tok.line, "forbidden-ddl", "SELECT INTO")

            if pdepth == 0 and not is_priv_stmt and tok.kind == "IDENT":
                if tok.value == "create":
                    _audit_create_clause(state, stmt, idx)
                elif tok.value == "alter" and _is_stmt_or_block_start(stmt, idx):
                    _audit_alter_clause(state, stmt, idx)
                elif tok.value == "drop" and _is_stmt_or_block_start(stmt, idx):
                    _audit_drop_clause(state, stmt, idx)
                elif tok.value == "prepare" and _is_stmt_or_block_start(stmt, idx):
                    _audit_prepare_clause(state, stmt, idx)
                elif tok.value == "copy" and _is_stmt_or_block_start(stmt, idx):
                    state.add(tok.line, "forbidden-ddl", "COPY")
                elif tok.value == "load" and _is_stmt_or_block_start(stmt, idx):
                    state.add(tok.line, "forbidden-ddl", "LOAD")
                elif (
                    tok.value == "import"
                    and _is_stmt_or_block_start(stmt, idx)
                    and idx + 2 < len(stmt) and _is_kw(stmt[idx + 1], "foreign") and _is_kw(stmt[idx + 2], "schema")
                ):
                    state.add(tok.line, "forbidden-ddl", "IMPORT FOREIGN SCHEMA")
                elif tok.value == "set" and _is_stmt_or_block_start(stmt, idx):
                    _audit_guc_set(state, stmt, idx, scope="stmt")
                elif tok.value == "reset" and _is_stmt_or_block_start(stmt, idx):
                    state.add(tok.line, "forbidden-guc", "RESET")

        if tok.kind in ("IDENT", "QIDENT"):
            if is_code_stream and not all(0x20 <= ord(ch) <= 0x7E for ch in tok.value):
                state.add(tok.line, "non-ascii-identifier", f"{tok.kind} contains non-ASCII or control character")
            low_id = tok.value.lower().removeprefix("_")
            if is_code_stream and (low_id in FORBIDDEN_STAT_IDENTIFIERS or low_id.startswith("pg_stat_")):
                state.add(tok.line, "forbidden-stat-ref", f"{tok.kind} {tok.value!r}")
            if is_code_stream and (
                low_id in FORBIDDEN_DYNAMIC_SQL_FUNCTIONS
                or low_id.startswith(("dblink", "pg_read_", "pg_ls_"))
            ):
                state.add(tok.line, "forbidden-dynamic-sql", f"{tok.kind} {tok.value!r}")
            hits = _check_location_text(tok.value)
            if hits:
                state.add(tok.line, "forbidden-location-term", f"{tok.kind} {tok.value!r} ({', '.join(hits)})")
        elif tok.kind == "STRING":
            is_code_body = is_code_stream and _is_code_body_string(stmt, idx)
            is_executable_str = is_code_stream and (is_code_body or tok.style == "dollar" or has_execute)
            wants_recurse = is_executable_str or any(ch in tok.value for ch in ("'", '"', "$", "\\"))
            will_recurse = wants_recurse and nest_depth < MAX_NESTED_BODY_DEPTH
            if will_recurse:
                child_is_sql = (body_lang == "sql") if is_code_body else has_execute
                next_bodies.append((nest_depth + 1, tok.value, child_is_sql, is_executable_str))
            elif is_executable_str:
                state.add(tok.line, "nested-code-body-depth-exceeded", f"nesting depth {nest_depth} exceeds cap {MAX_NESTED_BODY_DEPTH}")
            if not (is_code_body and will_recurse):
                hits = _check_location_text(tok.value)
                if hits:
                    state.add(tok.line, "forbidden-location-term", f"STRING({tok.style}) ({', '.join(hits)})")
        idx += 1


def audit_migration_sql(sql: str, filename: str = "9999_synthetic.sql") -> tuple[list[str], _AuditState]:
    """Audit one migration SQL string under all closed-positive invariants."""
    state = _AuditState(filename)
    worklist: list[tuple[int, str, bool, bool]] = [(0, sql, True, True)]
    while worklist:
        nest_depth, chunk, is_sql_context, is_code_stream = worklist.pop(0)
        try:
            toks = tokenize_sql(chunk, strict=(nest_depth == 0))
        except SqlLexError as exc:
            state.add(1, "sql-lex-error", str(exc))
            return state.violations, state
        in_declare = False
        for stmt in _split_statements(toks):
            if is_code_stream and not is_sql_context and stmt:
                prefix_end = _skip_plpgsql_block_prefixes(stmt, 0)
                pdepth, saw_block_kw, at_empty_declare = 0, False, False
                idx = 0
                while idx < len(stmt):
                    tok = stmt[idx]
                    if tok.kind == "OP" and tok.value in ("(", ")"):
                        pdepth = pdepth + 1 if tok.value == "(" else max(0, pdepth - 1)
                        at_empty_declare = False
                        idx += 1
                        continue
                    if pdepth != 0:
                        idx += 1
                        continue
                    if (
                        _is_kw(tok, "begin")
                        and not _is_label_prev(stmt, idx)
                        and idx + 1 < len(stmt)
                        and _is_kw(stmt[idx + 1], "atomic")
                        and _has_routine_header_before(stmt, idx)
                    ):
                        idx = _find_matching_atomic_end(stmt, idx) + 1
                        at_empty_declare = False
                        continue
                    if _is_kw(tok, "begin"):
                        can_begin = (
                            (idx == prefix_end or at_empty_declare)
                            if in_declare
                            else (idx == prefix_end or _is_stmt_or_block_start(stmt, idx))
                        )
                        if can_begin:
                            in_declare = False
                            saw_block_kw = True
                            at_empty_declare = False
                            idx += 1
                            continue
                    elif _is_kw(tok, "declare"):
                        can_declare = (
                            (idx == prefix_end or at_empty_declare)
                            if in_declare
                            else (idx == prefix_end or _is_stmt_or_block_start(stmt, idx))
                        )
                        if can_declare:
                            in_declare = True
                            saw_block_kw = True
                            at_empty_declare = True
                            if not (idx + 1 < len(stmt) and _is_kw(stmt[idx + 1], "declare")):
                                _audit_declare_var(state, stmt, idx + 1)
                            idx += 1
                            continue
                    if in_declare:
                        at_empty_declare = False
                    idx += 1
                if in_declare and not saw_block_kw:
                    _audit_declare_var(state, stmt, _skip_plpgsql_block_prefixes(stmt, 0))
            _audit_statement(state, stmt, nest_depth, is_sql_context, is_code_stream, worklist)
    allowed_exec = ALLOWED_MIGRATION_EXECUTE_SITES.get(filename, 0)
    if state.execute_count > allowed_exec:
        state.add(1, "unallowlisted-execute", f"found {state.execute_count} dynamic EXECUTE site(s), allowed {allowed_exec}")
    return state.violations, state


class StaticMigrationGuardCorpusTest(unittest.TestCase):
    """Enforces closed-positive zero-DB invariants across every landed migration."""

    def test_migrations_directory_is_non_empty_and_starts_at_0001(self) -> None:
        files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        self.assertGreaterEqual(len(files), 156)
        self.assertTrue(files[0].name.startswith("0001_"))

    def test_all_landed_migrations_pass_closed_positive_guard(self) -> None:
        all_violations: list[str] = []
        for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            violations, _ = audit_migration_sql(path.read_text(encoding="utf-8"), path.name)
            all_violations.extend(violations)
        self.assertEqual(all_violations, [], "Static guard failed:\n" + "\n".join(all_violations))

    def test_pinned_allowlists_match_landed_migrations_exactly(self) -> None:
        seen_schemas, seen_extensions = set(), set()
        seen_event_triggers, seen_json_columns = set(), set()
        seen_exec_sites: dict[str, int] = {}
        for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            violations, state = audit_migration_sql(path.read_text(encoding="utf-8"), path.name)
            self.assertEqual(violations, [], f"Unexpected violations in {path.name}: {violations}")
            seen_schemas.update(state.schemas)
            seen_extensions.update(state.extensions)
            seen_event_triggers.update(state.event_triggers)
            seen_json_columns.update(state.json_columns)
            if state.execute_count > 0:
                seen_exec_sites[path.name] = state.execute_count
        self.assertEqual(seen_schemas, ALLOWED_SCHEMAS)
        self.assertEqual(seen_extensions, ALLOWED_EXTENSIONS)
        self.assertEqual(seen_event_triggers, ALLOWED_EVENT_TRIGGERS)
        self.assertEqual(seen_exec_sites, ALLOWED_MIGRATION_EXECUTE_SITES)
        self.assertEqual(seen_json_columns, ALLOWED_MIGRATION_JSON_COLUMNS)


class StaticMigrationGuardSelfTest(unittest.TestCase):
    """Synthetic mutant witnesses proving every static invariant catches evasion."""

    def _assert_caught(self, sql: str, expected_tag: str, expected_substr: str = "") -> None:
        violations, _ = audit_migration_sql(sql, "9999_mutant.sql")
        matched = [v for v in violations if f"[{expected_tag}]" in v and expected_substr in v]
        self.assertTrue(matched, f"Expected [{expected_tag}] containing {expected_substr!r}; got {violations}")

    def test_catches_indirection_and_replication_ddl_mutants(self) -> None:
        mutants = [
            ("CREATE OPERATOR spine.@@ (LEFTARG = text, RIGHTARG = text, FUNCTION = texteq);", "CREATE OPERATOR"),
            ("CREATE OPERATOR CLASS spine.c DEFAULT FOR TYPE text USING btree AS OPERATOR 1 <;", "CREATE OPERATOR CLASS"),
            ("CREATE OPERATOR FAMILY spine.f USING btree;", "CREATE OPERATOR FAMILY"),
            ("CREATE CAST (text AS integer) WITH INOUT AS IMPLICIT;", "CREATE CAST"),
            ("CREATE RULE r AS ON INSERT TO spine.cards DO NOTHING;", "CREATE RULE"),
            ("CREATE AGGREGATE spine.a(text) (SFUNC = textcat, STYPE = text);", "CREATE AGGREGATE"),
            ("CREATE EVENT TRIGGER evil_evt ON ddl_command_end EXECUTE FUNCTION spine.f();", "CREATE EVENT TRIGGER"),
            ("CREATE FOREIGN DATA WRAPPER evil_fdw;", "CREATE FOREIGN DATA"),
            ("CREATE FOREIGN TABLE spine.ft (id text) SERVER s;", "CREATE FOREIGN TABLE"),
            ("CREATE SERVER s FOREIGN DATA WRAPPER fdw;", "CREATE SERVER"),
            ("CREATE USER MAPPING FOR CURRENT_USER SERVER s;", "CREATE USER MAPPING"),
            ("CREATE ACCESS METHOD am TYPE TABLE HANDLER h;", "CREATE ACCESS METHOD"),
            ("CREATE TRUSTED PROCEDURAL LANGUAGE plperl;", "CREATE LANGUAGE"),
            ("CREATE TRANSFORM FOR integer LANGUAGE sql (FROM SQL WITH FUNCTION f(internal), TO SQL WITH FUNCTION g(internal));", "CREATE TRANSFORM"),
            ("CREATE CONVERSION spine.cv FOR 'LATIN1' TO 'UTF8' FROM iso8859_1_to_utf8;", "CREATE CONVERSION"),
            ("CREATE TEXT SEARCH CONFIGURATION spine.tsc (COPY = english);", "CREATE TEXT SEARCH"),
            ("CREATE COLLATION spine.col (LOCALE = 'C');", "CREATE COLLATION"),
            ("CREATE PUBLICATION pub FOR ALL TABLES;", "CREATE PUBLICATION"),
            ("CREATE SUBSCRIPTION sub CONNECTION 'dbname=x' PUBLICATION pub;", "CREATE SUBSCRIPTION"),
            ("CREATE STATISTICS spine.st ON a, b FROM spine.cards;", "CREATE STATISTICS"),
            ("DO $$ BEGIN CREATE OPERATOR spine.@@ (LEFTARG = text, RIGHTARG = text, FUNCTION = texteq); END $$;", "CREATE OPERATOR"),
            ("COPY (SELECT 1) TO PROGRAM 'true';", "COPY"),
        ]
        for sql, expected in mutants:
            with self.subTest(expected=expected):
                self._assert_caught(sql, "forbidden-ddl", expected)

    def test_catches_unaudited_table_and_type_creation_or_mutation_paths(self) -> None:
        for sql, expected in [
            ("CREATE TABLE spine.snap AS SELECT 1 AS id;", "CREATE TABLE spine.snap AS"),
            ("CREATE MATERIALIZED VIEW spine.mv AS SELECT 1 AS id;", "CREATE MATERIALIZED VIEW"),
            ("CREATE TABLE spine.clone (LIKE spine.events);", "CREATE TABLE spine.clone LIKE"),
            ("CREATE TABLE spine.child () INHERITS (spine.events);", "CREATE TABLE spine.child INHERITS"),
            ("SELECT 1 INTO spine.sneaky;", "SELECT INTO"),
            ("WITH x AS (SELECT 1 AS a) SELECT * INTO spine.sneaky FROM x;", "SELECT INTO"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql AS $$ SELECT point(0, 0) AS p, '{}'::jsonb AS blob INTO spine.sneaky; $$;", "SELECT INTO"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT point(0, 0) AS p, '{}'::jsonb AS blob INTO spine.sneaky; END;", "SELECT INTO"),
            ("CREATE TYPE spine.custom (INPUT = textin, OUTPUT = textout);", "CREATE TYPE spine.custom"),
            ("CREATE TABLE spine.p1 PARTITION OF spine.events FOR VALUES FROM ('2026-01-01') TO ('2027-01-01');", "PARTITION OF"),
            ("CREATE TABLE spine.c1 (id uuid); ALTER TABLE spine.c1 INHERIT spine.events;", "INHERIT"),
            ("ALTER TABLE spine.events ATTACH PARTITION spine.p1 FOR VALUES FROM ('2026-01-01') TO ('2027-01-01');", "ATTACH PARTITION"),
            ("CREATE TABLE spine.of1 OF pg_catalog.pg_class;", "CREATE TABLE spine.of1 OF"),
            ("IMPORT FOREIGN SCHEMA remote_s FROM SERVER s INTO spine;", "IMPORT FOREIGN SCHEMA"),
            ("LOAD '$libdir/evil';", "LOAD"),
        ]:
            with self.subTest(expected=expected):
                self._assert_caught(sql, "forbidden-ddl", expected)
        self._assert_caught("ALTER TYPE spine.rec ALTER ATTRIBUTE c SET DATA TYPE point;", "forbidden-type", "point")
        self._assert_caught("ALTER TYPE spine.rec ALTER ATTRIBUTE c TYPE jsonb;", "unallowlisted-json-column", "spine.rec.c")
        self._assert_caught("CREATE TYPE spine.jr AS RANGE (SUBTYPE = jsonb);", "unallowlisted-json-column", "spine.jr.<range>")
        self._assert_caught("SELECT point '(1,2)';", "forbidden-type", "point")
        self._assert_caught("SELECT inet '192.0.2.1';", "forbidden-type", "inet")
        self._assert_caught("SELECT point $$(1,2)$$, inet $$192.0.2.1$$;", "forbidden-type", "point")
        self._assert_caught("SELECT point $$(1,2)$$, inet $$192.0.2.1$$;", "forbidden-type", "inet")
        self._assert_caught("CREATE VIEW spine.v AS SELECT point $$(1,2)$$ AS p;", "forbidden-type", "point")
        self._assert_caught("CREATE VIEW spine.v1 AS SELECT CAST(ARRAY['(1,2)', '(3,4)'] AS _point) AS pts;", "forbidden-type", "point")
        self._assert_caught("CREATE VIEW spine.v2 AS SELECT CAST(ARRAY['192.0.2.1', '192.0.2.2'] AS inet[]) AS addrs;", "forbidden-type", "inet")
        self._assert_caught("CREATE VIEW spine.v3 AS SELECT point(0.0, 0.0) AS p, box(point(0,0), point(1,1)) AS b, inet_client_addr() AS caller;", "forbidden-spatial-function", "point(")
        self._assert_caught("CREATE VIEW spine.v3 AS SELECT point(0.0, 0.0) AS p, box(point(0,0), point(1,1)) AS b, inet_client_addr() AS caller;", "forbidden-spatial-function", "inet_client_addr(")
        self._assert_caught("CREATE TABLE spine.t1 (id uuid PRIMARY KEY, p text GENERATED ALWAYS AS (point(0.0, 0.0)::text) STORED);", "forbidden-spatial-function", "point(")
        fn_decl = "CREATE FUNCTION spine.fn1() RETURNS text LANGUAGE plpgsql AS $$ DECLARE p point; ip inet; c cidr; BEGIN p := point(0, 0); ip := inet_client_addr(); RETURN p::text || ip::text; END $$;"
        for typ in ("point", "inet", "cidr"):
            self._assert_caught(fn_decl, "forbidden-type", f"{typ} in DECLARE")
        self._assert_caught(fn_decl, "forbidden-spatial-function", "inet_client_addr(")
        for nested_decl, bad_typ in [
            ("DO $$ BEGIN IF true THEN DECLARE p point; ip inet; BEGIN RETURN; END; END IF; END $$;", "inet"),
            ("DO $$ BEGIN LOOP DECLARE p pg_catalog.point; ip cidr; BEGIN EXIT; END; END LOOP; END $$;", "cidr"),
            ("DO $$ BEGIN IF false THEN NULL; ELSE DECLARE p polygon; BEGIN NULL; END; END IF; END $$;", "polygon"),
        ]:
            with self.subTest(bad_typ=bad_typ):
                self._assert_caught(nested_decl, "forbidden-type", f"{bad_typ} in DECLARE")
        io_sql = "SELECT point_in('(1,2)'), inet_in('192.0.2.1'), cidr_in('10.0.0.0/8'), box_in('((0,0),(1,1))'), polygon_in('((0,0),(1,1),(2,0))');"
        for io_fn in ("point_in(", "inet_in(", "cidr_in(", "box_in(", "polygon_in("):
            with self.subTest(io_fn=io_fn):
                self._assert_caught(io_sql, "forbidden-spatial-function", io_fn)

    def test_catches_alter_extension_add_and_unallowlisted_extension_or_schema(self) -> None:
        self._assert_caught("ALTER EXTENSION pgcrypto ADD OPERATOR spine.@@ (text, text);", "forbidden-extension", "ALTER EXTENSION pgcrypto ADD")
        self._assert_caught("CREATE EXTENSION IF NOT EXISTS postgis;", "unallowlisted-extension", "postgis")
        self._assert_caught("CREATE SCHEMA IF NOT EXISTS geo_tracking;", "unallowlisted-schema", "geo_tracking")

    def test_catches_forbidden_function_languages(self) -> None:
        for sql, lang in [
            ("CREATE FUNCTION spine.f() RETURNS text LANGUAGE internal AS 'textin';", "internal"),
            ("CREATE FUNCTION spine.f() RETURNS text LANGUAGE c AS 'lib', 'sym';", "c"),
            ('CREATE FUNCTION spine.f() RETURNS text LANGUAGE "internal" AS \'textin\';', "internal"),
            ("DO LANGUAGE plpython3u $$ pass $$;", "plpython3u"),
        ]:
            with self.subTest(lang=lang):
                self._assert_caught(sql, "forbidden-language", lang)

    def test_catches_system_catalog_ddl_and_set_schema(self) -> None:
        for sql, target in [
            ("CREATE TABLE information_schema.x (id text);", "information_schema.x"),
            ("CREATE TABLE pg_catalog.x (id text);", "pg_catalog.x"),
            ('CREATE TABLE "information_schema".x (id text);', "information_schema.x"),
            ("ALTER TABLE pg_catalog.pg_class ADD COLUMN note text;", "pg_catalog.pg_class"),
            ("CREATE FUNCTION pg_catalog.helper() RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "pg_catalog.helper"),
            ("CREATE OR REPLACE VIEW information_schema.v AS SELECT 1;", "information_schema.v"),
            ("CREATE OR REPLACE FUNCTION information_schema.f() RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "information_schema.f"),
            ("ALTER TABLE spine.x SET SCHEMA information_schema;", "SET SCHEMA information_schema"),
            ("ALTER EXTENSION pgcrypto SET SCHEMA information_schema;", "SET SCHEMA information_schema"),
            ("CREATE RECURSIVE VIEW information_schema.v (n) AS VALUES (1);", "information_schema.v"),
            ("CREATE CONSTRAINT TRIGGER trg AFTER INSERT ON pg_catalog.pg_class FOR EACH ROW EXECUTE FUNCTION spine.f();", "pg_catalog.pg_class"),
            ("ALTER TABLE information_schema.sql_features ADD COLUMN latitude double precision;", "information_schema.sql_features"),
            ("SET search_path = information_schema; CREATE TABLE sneaky (id text);", "SET search_path = information_schema"),
            ("SET LOCAL search_path TO pg_catalog;", "SET search_path = pg_catalog"),
            ("ALTER ROLE app_role SET search_path = pg_catalog;", "SET search_path = pg_catalog"),
            ("ALTER USER app_user SET search_path = information_schema;", "SET search_path = information_schema"),
            ("ALTER DATABASE spine_db SET search_path = pg_catalog;", "SET search_path = pg_catalog"),
            ("ALTER SYSTEM SET search_path = information_schema;", "SET search_path = information_schema"),
            ("CREATE FUNCTION spine.fn2() RETURNS void LANGUAGE sql SET search_path = pg_catalog AS $$ SELECT 1 $$;", "pg_catalog"),
            ("ALTER FUNCTION spine.fn2() SET search_path = information_schema;", "information_schema"),
            ("SELECT set_config('search_path', 'pg_catalog', false);", "set_config('search_path'"),
            ("DO $$ BEGIN <<lbl>> SET search_path = pg_catalog; <<lbl2>> COPY (SELECT 1) TO PROGRAM 'true'; END $$;", "SET search_path = pg_catalog"),
            ("CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA information_schema;", "SCHEMA information_schema"),
            ('CREATE TRIGGER "on" AFTER INSERT ON pg_catalog.pg_class FOR EACH ROW EXECUTE FUNCTION spine.f();', "pg_catalog.pg_class"),
            ('CREATE POLICY "on" ON pg_catalog.pg_class USING (true);', "pg_catalog.pg_class"),
            ('CREATE INDEX "on" ON pg_catalog.pg_class (relname);', "pg_catalog.pg_class"),
        ]:
            with self.subTest(target=target):
                self._assert_caught(sql, "forbidden-system-schema", target)
        self._assert_caught("DO $$ BEGIN <<lbl>> SET search_path = pg_catalog; <<lbl2>> COPY (SELECT 1) TO PROGRAM 'true'; END $$;", "forbidden-ddl", "COPY")
        self._assert_caught("CREATE EXTENSION IF NOT EXISTS pgcrypto SCHEMA rogue_schema;", "unallowlisted-schema", "rogue_schema")
        self._assert_caught("ALTER TABLE spine.x SET SCHEMA rogue_schema;", "unallowlisted-schema", "rogue_schema")
        self._assert_caught("ALTER SCHEMA spine RENAME TO sneaky;", "unallowlisted-schema", "RENAME TO sneaky")
        self._assert_caught("ALTER SCHEMA spine RENAME TO information_schema;", "forbidden-system-schema", "RENAME TO information_schema")

    def test_catches_spatial_network_and_internal_array_types_and_constraint_collisions(self) -> None:
        for sql, bad_type in [
            ("CREATE TABLE spine.t (p point);", "point"),
            ("CREATE TABLE spine.t (g public.geometry);", "geometry"),
            ("ALTER TABLE spine.cards ADD COLUMN net inet;", "inet"),
            ("ALTER TABLE spine.cards ADD COLUMN addr macaddr8;", "macaddr8"),
            ("CREATE DOMAIN spine.d AS polygon;", "polygon"),
            ("CREATE TYPE spine.rec AS (c circle);", "circle"),
            ("CREATE FUNCTION spine.f(p geography) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "geography"),
            ("CREATE FUNCTION spine.f() RETURNS cidr LANGUAGE sql AS $$ SELECT '10.0.0.0/8'::cidr $$;", "cidr"),
            ("CREATE TABLE spine.t (a _point);", "point"),
            ("CREATE TABLE spine.t (b _inet);", "inet"),
            ("CREATE TABLE spine.t (a pg_catalog._point);", "point"),
            ("SELECT '{(1,2)}'::_point;", "point"),
            ("CREATE TABLE spine.t (exclude point);", "point"),
            ('CREATE TABLE spine.t ("like" inet);', "inet"),
            ("ALTER TABLE spine.cards ADD COLUMN exclude point;", "point"),
            ('ALTER TABLE spine.cards ADD "like" inet;', "inet"),
        ]:
            with self.subTest(sql=sql):
                self._assert_caught(sql, "forbidden-type", bad_type)
        for sql, col_ref in [
            ("CREATE TABLE spine.t (a pg_catalog._jsonb);", "spine.t.a"),
            ('CREATE TABLE spine.t ("check" jsonb);', "spine.t.check"),
            ('ALTER TABLE spine.cards ADD COLUMN "check" jsonb;', "spine.cards.check"),
        ]:
            with self.subTest(col_ref=col_ref):
                self._assert_caught(sql, "unallowlisted-json-column", col_ref)

    def test_catches_nested_depth_and_execute_identifier_bypasses(self) -> None:
        depth3 = "DO $a$ BEGIN DO $b$ BEGIN DO $c$ BEGIN ALTER TABLE spine.cards ADD COLUMN latitude double precision; END $c$; END $b$; END $a$;"
        self._assert_caught(depth3, "forbidden-location-term", "latitude")

        # 9-level nested DO exceeds MAX_NESTED_BODY_DEPTH = 8 and must fail closed.
        sql = "PERFORM 1;"
        for lvl in range(8, -1, -1):
            sql = f"DO $d{lvl}$ BEGIN {sql} END $d{lvl}$;"
        self._assert_caught(sql, "nested-code-body-depth-exceeded")

        # EXECUTE <var> where var is named `function` or `procedure` outside CREATE TRIGGER.
        self._assert_caught("DO $$ DECLARE function text := 'SELECT 1'; BEGIN EXECUTE function; END $$;", "unallowlisted-execute")
        self._assert_caught("DO $$ DECLARE procedure text := 'SELECT 1'; BEGIN EXECUTE procedure; END $$;", "unallowlisted-execute")

    def test_catches_compound_phrases_digits_unicode_cf_nfkc_and_digit_boundaries(self) -> None:
        for phrase in [
            "client ip", "street address", "device mac", "person position", "wi fi", "geo hash", "gps_coords",
            "client_ip1", "person_location1", "street_address1", "postal_code1", "device_mac1",
            "l\u200batitude", "\uff4c\uff41\uff54\uff49\uff54\uff55\uff44\uff45",
            "l\u034fatitude", "geo\ufe00hash", "l\u2065atitude", "geo\U000E0100hash",
        ]:
            with self.subTest(phrase=phrase):
                self._assert_caught(f'ALTER TABLE spine.cards ADD COLUMN "{phrase}" text;', "forbidden-location-term")
        for ident in ["lat1", "lon1", "gps1", "latitude1", "geohash1", "lat2lon", "gps2coord", "geo1loc"]:
            with self.subTest(ident=ident):
                self._assert_caught(f"ALTER TABLE spine.cards ADD COLUMN {ident} double precision;", "forbidden-location-term")

    def test_catches_pg_lexer_and_uescape_sconst_evasions(self) -> None:
        self._assert_caught("SELECT $é$--$é$; ALTER TABLE spine.cards ADD COLUMN latitude double precision;", "forbidden-location-term", "latitude")
        self._assert_caught("SELECT $a$/*$a$; ALTER TABLE spine.cards ADD COLUMN latitude double precision; /* */", "forbidden-location-term", "latitude")
        self._assert_caught("-- benign\rSELECT j ->> 'latitude' FROM spine.events;", "forbidden-location-term", "latitude")
        self._assert_caught("SELECT j ->> 'la'\r'titude' FROM spine.events;", "forbidden-location-term", "latitude")
        for lit in [
            r"E'l\x61titude'", r"E'l\141titude'", r"E'l\u0061titude'", r"E'l\U00000061titude'",
            r"E'l\xE2\x80\x8Batitude'", r"E'l\342\200\213atitude'",
            r"E'\xEF\xBC\xAC\xEF\xBD\x81\xEF\xBD\x94\xEF\xBD\x89\xEF\xBD\x94\xEF\xBD\x95\xEF\xBD\x84\xEF\xBD\x85'",
        ]:
            with self.subTest(lit=lit):
                self._assert_caught(f"SELECT j ->> {lit} FROM spine.events;", "forbidden-location-term", "latitude")
        self._assert_caught(r"SELECT E'\xFF';", "sql-lex-error", "invalid UTF-8")

        # UTF-16 surrogate pairs in U&"..." / U&'...' / E'...' folding to mathematical bold "latitude".
        surrogate_u = r"\D835\DC25\D835\DC1A\D835\DC2D\D835\DC22\D835\DC2D\D835\DC2E\D835\DC1D\D835\DC1E"
        surrogate_e = r"\uD835\uDC25\uD835\uDC1A\uD835\uDC2D\uD835\uDC22\uD835\uDC2D\uD835\uDC2E\uD835\uDC1D\uD835\uDC1E"
        self._assert_caught(f'ALTER TABLE spine.cards ADD COLUMN U&"{surrogate_u}" text;', "forbidden-location-term", "latitude")
        self._assert_caught(f"SELECT j ->> U&'{surrogate_u}' FROM spine.events;", "forbidden-location-term", "latitude")
        self._assert_caught(f"SELECT j ->> E'{surrogate_e}' FROM spine.events;", "forbidden-location-term", "latitude")

        # Full SCONST UESCAPE forms ($$!$$, E'!', newline-continued ''\n'!') on strings and U&"pg_catalog".
        for uesc in ["$$!$$", "E'!'", "''\n'!'"]:
            with self.subTest(uesc=uesc):
                self._assert_caught(f"SELECT U&'l!0061titude' UESCAPE {uesc};", "forbidden-location-term", "latitude")
                self._assert_caught(f'CREATE TABLE U&"pg_c!0061talog" UESCAPE {uesc}.x (id text);', "forbidden-system-schema", "pg_catalog.x")
        self._assert_caught("SELECT U&'abc' UESCAPE '!!';", "sql-lex-error", "UESCAPE")

        nested_exec = "DO $$ BEGIN EXECUTE 'SELECT j ->> U&''l!0061titude'' UESCAPE ''!'' FROM spine.events'; END $$;"
        self._assert_caught(nested_exec, "unallowlisted-execute")
        self._assert_caught(nested_exec, "forbidden-location-term", "latitude")

    def test_catches_unallowlisted_json_and_jsonb_columns(self) -> None:
        self._assert_caught("ALTER TABLE spine.cards ADD COLUMN extra_meta jsonb NOT NULL DEFAULT '{}'::jsonb;", "unallowlisted-json-column", "spine.cards.extra_meta")
        self._assert_caught("CREATE TABLE spine.extra_store (id uuid PRIMARY KEY, blob json);", "unallowlisted-json-column", "spine.extra_store.blob")

    def test_catches_round2_guc_jsonpath_routine_modes_rowtypes_and_unicode_bypasses(self) -> None:
        # [P0-1] Closed-positive GUC policy blocking standard_conforming_strings / RESET / set_config.
        for sql in [
            "SET standard_conforming_strings = off;",
            "SET LOCAL standard_conforming_strings TO off;",
            "SET SESSION backslash_quote = on;",
            "SET standard_conforming_strings = off; SELECT '\\'' || '/*'; CREATE EXTENSION postgis; SELECT '*/' || '\\'';",
            "RESET standard_conforming_strings;",
            "RESET ALL;",
            "ALTER ROLE app_role SET standard_conforming_strings = off;",
            "ALTER USER app_user SET standard_conforming_strings = off;",
            "ALTER DATABASE spine_db SET standard_conforming_strings = off;",
            "ALTER SYSTEM SET standard_conforming_strings = off;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql SET standard_conforming_strings = off AS $$ SELECT 1 $$;",
            "ALTER FUNCTION spine.f() SET standard_conforming_strings = off;",
            "ALTER ROUTINE spine.f() SET standard_conforming_strings = off;",
            "SELECT set_config('standard_conforming_strings', 'off', false);",
            "DO $$ BEGIN SET standard_conforming_strings = off; END $$;",
        ]:
            with self.subTest(guc_sql=sql):
                self._assert_caught(sql, "forbidden-guc")

        # [P0-1] SET [SESSION|LOCAL] SCHEMA alias for SET search_path.
        self._assert_caught("SET SCHEMA 'information_schema';", "forbidden-system-schema", "information_schema")
        self._assert_caught("SET LOCAL SCHEMA 'pg_catalog';", "forbidden-system-schema", "pg_catalog")
        self._assert_caught("SET SESSION SCHEMA 'rogue_schema';", "unallowlisted-schema", "rogue_schema")
        self._assert_caught("DO $$ BEGIN SET LOCAL SCHEMA 'information_schema'; END $$;", "forbidden-system-schema", "information_schema")

        # [P0-2] PG18 native JSON / JSONPath \uXXXX (incl. UTF-16 surrogates), \u{X}, \xNN, and \<char> escapes.
        surr_json = r"\uD835\uDC25\uD835\uDC1A\uD835\uDC2D\uD835\uDC22\uD835\uDC2D\uD835\uDC2E\uD835\uDC1D\uD835\uDC1E"
        for sql in [
            r"""SELECT JSON_VALUE(payload, '$."\u006catitude"') FROM spine.events;""",
            r"""SELECT jsonb_path_query_first(payload, '$."\u006catitude"') FROM spine.events;""",
            r"""SELECT jsonb_path_query_first(payload, '$."\u{6c}atitude"') FROM spine.events;""",
            r"""SELECT payload ->> ('"\u006catitude"'::jsonb #>> '{}') FROM spine.events;""",
            f"""SELECT jsonb_path_query_first(payload, '$."{surr_json}"') FROM spine.events;""",
            r"""SELECT jsonb_path_query_first(payload, $p$ $."\u{6c}atitude" $p$) FROM spine.events;""",
            r"""SELECT jsonb_path_query_first(payload, '$."\x6catitude"') FROM spine.events;""",
            r"""SELECT JSON_VALUE(payload, '$."\x6c\x61titude"') FROM spine.events;""",
            r"""SELECT payload @? '$."\x6catitude"' FROM spine.events;""",
            r"""SELECT jsonb_path_query_first(payload, '$."l\atitude"') FROM spine.events;""",
            r"""SELECT jsonb_path_query_first(payload, $p$ $."\x6catitude" $p$) FROM spine.events;""",
        ]:
            with self.subTest(json_sql=sql):
                self._assert_caught(sql, "forbidden-location-term", "latitude")
        self._assert_caught(r"""SELECT jsonb_path_query_first(payload, '$."g\ps"') FROM spine.events;""", "forbidden-location-term", "gps")

        # [P1-3] ALTER ROUTINE ... SET search_path.
        self._assert_caught("ALTER ROUTINE spine.f() SET search_path = information_schema;", "forbidden-system-schema", "information_schema")
        self._assert_caught("ALTER ROUTINE spine.f() SET search_path = pg_catalog;", "forbidden-system-schema", "pg_catalog")

        # [P1-4] Post-name parameter modes & params named after multi-word type starters.
        self._assert_caught("CREATE FUNCTION spine.f(p IN point, q OUT inet) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "forbidden-type", "point")
        self._assert_caught("CREATE FUNCTION spine.f(p IN point, q OUT inet) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "forbidden-type", "inet")
        self._assert_caught("CREATE PROCEDURE spine.p(x INOUT polygon, y VARIADIC cidr[]) LANGUAGE sql AS $$ SELECT 1 $$;", "forbidden-type", "polygon")
        self._assert_caught("CREATE PROCEDURE spine.p(x INOUT polygon, y VARIADIC cidr[]) LANGUAGE sql AS $$ SELECT 1 $$;", "forbidden-type", "cidr")
        self._assert_caught("CREATE FUNCTION spine.evil(time point) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "forbidden-type", "point")
        self._assert_caught('CREATE FUNCTION spine.evil("double" inet) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;', "forbidden-type", "inet")
        self._assert_caught("CREATE FUNCTION spine.evil(interval polygon) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "forbidden-type", "polygon")
        self._assert_caught('CREATE FUNCTION spine.evil(OUT time point, OUT "double" inet) LANGUAGE sql AS $$ SELECT 1 $$;', "forbidden-type", "point")
        self._assert_caught('CREATE FUNCTION spine.evil(OUT time point, OUT "double" inet) LANGUAGE sql AS $$ SELECT 1 $$;', "forbidden-type", "inet")
        self._assert_caught("CREATE FUNCTION spine.evil(character spine.intake_overflow) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "unallowlisted-type", "spine.intake_overflow")

        # [P1-5] Composite table/view/catalog row-types and pg_stat_activity / client_addr.
        for sql, bad_type in [
            ("CREATE TABLE spine.stealth_ip (s pg_catalog.pg_stat_activity);", "pg_catalog.pg_stat_activity"),
            ("ALTER TABLE spine.cards ADD COLUMN s2 pg_stat_activity;", "pg_stat_activity"),
            ("CREATE TABLE spine.stealth_bag (e spine.intake_overflow);", "spine.intake_overflow"),
            ("CREATE DOMAIN spine.bag_dom AS spine.events;", "spine.events"),
        ]:
            with self.subTest(rowtype_sql=sql):
                self._assert_caught(sql, "unallowlisted-type", bad_type)
        self._assert_caught("CREATE VIEW spine.v_peer AS SELECT pid, client_addr::text AS peer FROM pg_stat_activity;", "forbidden-stat-ref", "client_addr")
        self._assert_caught("CREATE VIEW spine.v_peer AS SELECT pid, client_addr::text AS peer FROM pg_stat_activity;", "forbidden-stat-ref", "pg_stat_activity")
        self._assert_caught("SELECT pg_stat_get_backend_client_addr(1);", "forbidden-stat-ref", "pg_stat_get_backend_client_addr")

        # [P1-6] Printable-ASCII identifier policy + NFKD accents, Cc controls, Zl/Zp, Cyrillic/Greek homoglyphs.
        for bad_ident in ["l\u00e1titude", "l\x01atitude", "l\u2028atitude", "l\u2029atitude", "l\u0430titude", "l\u03b1titude"]:
            with self.subTest(bad_ident=repr(bad_ident)):
                self._assert_caught(f'ALTER TABLE spine.cards ADD COLUMN "{bad_ident}" text;', "non-ascii-identifier")
                self._assert_caught(f'ALTER TABLE spine.cards ADD COLUMN "{bad_ident}" text;', "forbidden-location-term", "latitude")
                self._assert_caught(f"SELECT j ->> '{bad_ident}' FROM spine.events;", "forbidden-location-term", "latitude")

    def test_catches_round3_pg18_select_into_type_shadow_json_xml_metacommand_and_cursor_bypasses(self) -> None:
        # 1. [P0] SELECT ... AS merge / AS insert INTO & parenthesized (SELECT ... INTO).
        for sql in [
            "SELECT '{}'::jsonb AS merge INTO spine.sneaky_merge;",
            "SELECT '{}'::jsonb AS insert INTO spine.sneaky_insert;",
            "SELECT '{}'::jsonb merge INTO spine.sneaky_implicit_merge;",
            "(SELECT '{}'::jsonb AS bag INTO spine.sneaky_paren_bag);",
            "SELECT * FROM (SELECT '{}'::jsonb AS bag INTO spine.sneaky_sub) s;",
        ]:
            with self.subTest(select_into_sql=sql):
                self._assert_caught(sql, "forbidden-ddl", "SELECT INTO")

        # 2. [P0] CREATE VIEW / TABLE / ALTER RENAME shadowing built-in types & QIDENT types.
        self._assert_caught('CREATE VIEW spine."integer" AS SELECT \'{}\'::jsonb AS bag;', "reserved-type-shadow", "integer")
        self._assert_caught('CREATE VIEW spine."double" AS SELECT \'{}\'::jsonb AS bag;', "reserved-type-shadow", "double")
        self._assert_caught('ALTER VIEW spine.v RENAME TO "integer";', "reserved-type-shadow", "integer")
        self._assert_caught('CREATE TABLE spine.stealth (bag "integer");', "quoted-type-name", "integer")
        self._assert_caught('CREATE TABLE spine.stealth (bag pg_catalog."integer");', "quoted-type-name", "integer")
        self._assert_caught('SELECT x::"integer" FROM spine.cards;', "quoted-type-name", "integer")

        # 3. [P0] PG18 JSON_VALUE / JSON_QUERY RETURNING, JSON_TABLE / XMLTABLE COLUMNS, record coldefs & ROWS FROM.
        self._assert_caught("SELECT JSON_VALUE(payload, '$.p' RETURNING point) FROM spine.events;", "forbidden-type", "point")
        self._assert_caught("SELECT JSON_QUERY(payload, '$.ip' RETURNING inet) FROM spine.events;", "forbidden-type", "inet")
        self._assert_caught("SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (p point, ip inet));", "forbidden-type", "point")
        self._assert_caught("SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (p point, ip inet));", "forbidden-type", "inet")
        self._assert_caught("SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (id FOR ORDINALITY, NESTED PATH '$.a' COLUMNS (c cidr PATH '$.c')));", "forbidden-type", "cidr")
        self._assert_caught("SELECT * FROM XMLTABLE('/r' PASSING '<r/>'::xml COLUMNS p point);", "forbidden-type", "point")
        self._assert_caught("SELECT * FROM XMLTABLE('/r' PASSING '<r/>'::xml COLUMNS p point PATH 'p', ip inet PATH 'ip');", "forbidden-type", "inet")
        self._assert_caught("SELECT * FROM jsonb_to_record('{}'::jsonb) AS x(p point, ip inet);", "forbidden-type", "point")
        self._assert_caught("SELECT * FROM jsonb_to_record('{}'::jsonb) AS x(p point, ip inet);", "forbidden-type", "inet")
        self._assert_caught("SELECT * FROM jsonb_to_record('{}'::jsonb) x(p point, ip inet);", "forbidden-type", "point")
        self._assert_caught("SELECT * FROM ROWS FROM (jsonb_to_record('{}'::jsonb) AS (p point, ip inet));", "forbidden-type", "inet")

        # 4. [P0] query_to_xml* SPI dynamic SQL & dblink* / pg_execute_server_program.
        for fn_sql, expected in [
            ("SELECT query_to_xml('CREATE EXTENSION postgis', true, false, '');", "query_to_xml"),
            ("SELECT pg_catalog.query_to_xml_and_xmlschema('SELECT 1', true, false, '');", "query_to_xml_and_xmlschema"),
            ("SELECT table_to_xml('spine.events', true, false, '');", "table_to_xml"),
            ("SELECT cursor_to_xml('c'::refcursor, 1, true, false, '');", "cursor_to_xml"),
            ("SELECT schema_to_xml('spine', true, false, '');", "schema_to_xml"),
            ("SELECT database_to_xml(true, false, '');", "database_to_xml"),
            ("SELECT dblink_exec('dbname=x', 'SELECT 1');", "dblink_exec"),
            ("SELECT pg_execute_server_program('true');", "pg_execute_server_program"),
        ]:
            with self.subTest(expected=expected):
                self._assert_caught(fn_sql, "forbidden-dynamic-sql", expected)

        # 5. [P0] psql metacommands (\gexec, \copy, \set, \i, \!).
        for meta_sql in [
            "SELECT 'CREATE EXTENSION postgis' \\gexec",
            "\\copy spine.events TO PROGRAM 'true'",
            "\\set x 1",
            "\\i evil.sql",
            "\\! true",
        ]:
            with self.subTest(meta_sql=meta_sql):
                self._assert_caught(meta_sql, "forbidden-metacommand")

        # 6. [P1] PL/pgSQL DECLARE bound-cursor parameters & (double day) non-multiword collision.
        cur_sql = "CREATE FUNCTION spine.fn_cur() RETURNS void LANGUAGE plpgsql AS $$ DECLARE cur CURSOR (p point, ip inet) FOR SELECT 1; BEGIN RETURN; END $$;"
        self._assert_caught(cur_sql, "forbidden-type", "point")
        self._assert_caught(cur_sql, "forbidden-type", "inet")
        self._assert_caught("CREATE FUNCTION spine.fn_shadow(double day) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "unallowlisted-type", "day")

    def test_catches_prepush_v4_cte_dml_underscore_shadow_alias_and_fs_io_bypasses(self) -> None:
        # 1. [P0] WITH insert/merge AS (...) SELECT ... 1 insert/merge INTO & second INTO after INSERT INTO.
        for sql in [
            "WITH insert AS (SELECT 1) SELECT 1 insert INTO spine.sneaky;",
            "WITH merge AS (SELECT 1) SELECT 1 merge INTO spine.sneaky;",
            "INSERT INTO spine.t SELECT 1 insert INTO spine.sneaky;",
        ]:
            with self.subTest(cte_dml_sql=sql):
                self._assert_caught(sql, "forbidden-ddl", "SELECT INTO")

        # 2. [P0] Underscore-prefixed type shadowing, SEQUENCE shadowing & unqualified _-prefixed array types.
        self._assert_caught("CREATE VIEW spine._int4 AS SELECT '{}'::jsonb AS bag;", "reserved-type-shadow", "_int4")
        self._assert_caught("ALTER VIEW spine.v RENAME TO _int4;", "reserved-type-shadow", "_int4")
        self._assert_caught("CREATE SEQUENCE spine.int4;", "reserved-type-shadow", "int4")
        self._assert_caught("ALTER SEQUENCE spine.s RENAME TO _text;", "reserved-type-shadow", "_text")
        self._assert_caught("CREATE TABLE spine.stealth (blob _int4);", "unallowlisted-type", "_int4")

        # 3. [P0] Unreserved-keyword column names & aliases in record-returning / JSON_TABLE / XMLTABLE / ROWS FROM.
        self._assert_caught("SELECT * FROM jsonb_to_record('{}'::jsonb) AS x(nested point, insert inet);", "forbidden-type", "point")
        self._assert_caught("SELECT * FROM jsonb_to_record('{}'::jsonb) AS x(nested point, insert inet);", "forbidden-type", "inet")
        self._assert_caught("SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (nested point));", "forbidden-type", "point")
        self._assert_caught("SELECT * FROM XMLTABLE('/r' PASSING '<r/>'::xml COLUMNS nested point);", "forbidden-type", "point")
        self._assert_caught("SELECT * FROM ROWS FROM (jsonb_to_record('{}'::jsonb) AS (insert point));", "forbidden-type", "point")
        for alias_sql in [
            "SELECT * FROM jsonb_to_record('{}'::jsonb) filter(p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) over(p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) over(rows point, groups inet);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) over(partition point, range inet);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) returns(p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) within(p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) set(p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) values(p point);",
            "INSERT INTO spine.t SELECT * FROM jsonb_to_record('{}'::jsonb) values(p point);",
            'SELECT * FROM jsonb_to_record(\'{}\'::jsonb) "select"(p point);',
            'SELECT * FROM jsonb_to_record(\'{}\'::jsonb) "table"(p point);',
        ]:
            with self.subTest(alias_sql=alias_sql):
                self._assert_caught(alias_sql, "forbidden-type", "point")
        self._assert_caught("SELECT * FROM jsonb_to_record('{}'::jsonb) over(rows point, groups inet);", "forbidden-type", "inet")
        self._assert_caught("SELECT * FROM jsonb_to_record('{}'::jsonb) over(partition point, range inet);", "forbidden-type", "inet")

        # 4. [P1] Server filesystem & large-object I/O functions.
        for io_sql, fn_name in [
            ("SELECT pg_read_file('/etc/passwd');", "pg_read_file"),
            ("SELECT pg_read_binary_file('postgresql.conf');", "pg_read_binary_file"),
            ("SELECT pg_ls_dir('.');", "pg_ls_dir"),
            ("SELECT lo_import('/etc/hosts');", "lo_import"),
            ("SELECT lo_export(1234, '/tmp/out');", "lo_export"),
        ]:
            with self.subTest(fn_name=fn_name):
                self._assert_caught(io_sql, "forbidden-dynamic-sql", fn_name)

    def test_catches_v4_r2_anonymous_record_coldefs_casefold_sharp_s_and_allows_benign_json_table_path(self) -> None:
        # 1. [P0-1] Standalone jsonb_to_record / jsonb_to_recordset AS (insert/update/delete/values <type>).
        sql_a = "SELECT * FROM jsonb_to_record('{}'::jsonb) AS (insert point, update inet, delete cidr, values box);"
        for bad_type in ("point", "inet", "cidr", "box"):
            self._assert_caught(sql_a, "forbidden-type", bad_type)
        sql_b = "SELECT * FROM jsonb_to_record('{}'::jsonb) AS (insert polygon, update circle, delete lseg, values path);"
        for bad_type in ("polygon", "circle", "lseg", "path"):
            self._assert_caught(sql_b, "forbidden-type", bad_type)
        self._assert_caught("SELECT * FROM jsonb_to_recordset('[]'::jsonb) AS (insert line);", "forbidden-type", "line")

        # Benign CTEs with column lists still pass with 0 violations.
        for benign_cte in [
            "WITH x(id) AS (INSERT INTO spine.t VALUES (1) RETURNING id) SELECT id FROM x;",
            "WITH y(a, b) AS (VALUES (1, 2)) SELECT a, b FROM y;",
            "WITH z(id) AS (UPDATE spine.t SET status = 'ok' RETURNING id) SELECT id FROM z;",
            "WITH d(id) AS (DELETE FROM spine.t RETURNING id) SELECT id FROM d;",
        ]:
            with self.subTest(benign_cte=benign_cte):
                violations, _ = audit_migration_sql(benign_cte, "9999_benign_cte.sql")
                self.assertEqual(violations, [])

        # 2. [P1-1] German sharp-s (ß -> ss) casefold in location JSON keys / strings.
        for key, expected in [
            ("bßid", "bssid"),
            ("rßi", "rssi"),
            ("ßid", "ssid"),
            ("ipaddreß", "ipaddress"),
            ("streetaddreß", "streetaddress"),
            ("homeaddreß", "homeaddress"),
            ("workaddreß", "workaddress"),
            ("street addreß", "street address"),
        ]:
            with self.subTest(sharp_s_key=key):
                self._assert_caught(f"SELECT payload ->> '{key}' FROM spine.events;", "forbidden-location-term", expected)

        # 3. [P2-1] Benign PG18 JSON_TABLE / XMLTABLE COLUMNS (... PATH '...') passes, while typed literal path '...' & DEFAULT path '...' fail.
        for benign_jt in [
            "CREATE VIEW spine.v_benign_jt AS SELECT * FROM JSON_TABLE('{\"id\":\"abc\"}'::jsonb, '$' COLUMNS (id text PATH '$.id'));",
            "CREATE VIEW spine.v_benign_jt_nested AS SELECT * FROM JSON_TABLE('{\"a\":{\"id\":\"abc\"}}'::jsonb, '$' COLUMNS (NESTED PATH '$.a' COLUMNS (id text PATH '$.id')));",
            "CREATE VIEW spine.v_benign_xt AS SELECT * FROM XMLTABLE('/r' PASSING '<r><id>1</id></r>'::xml COLUMNS id text PATH 'id');",
        ]:
            with self.subTest(benign_jt=benign_jt):
                violations, _ = audit_migration_sql(benign_jt, "9999_benign_jt.sql")
                self.assertEqual(violations, [])
        self._assert_caught("SELECT path '((0,0),(1,1))';", "forbidden-type", "path")
        self._assert_caught("SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (id text DEFAULT path '((0,0),(1,1))'));", "forbidden-type", "path")
        self._assert_caught("SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (id text PATH '$.latitude'));", "forbidden-location-term", "latitude")

    def test_catches_v4_r3_nested_path_update_table_set_and_allows_pg18_columns_options(self) -> None:
        # 1. [P0-1] AS (nested path) in record functions and JSON_TABLE COLUMNS (nested path).
        for nested_sql in [
            "CREATE VIEW spine.v_sneaky_nested_path AS SELECT nested AS pt FROM jsonb_to_record('{\"nested\":\"((0,0),(1,1))\"}'::jsonb) AS (nested path);",
            "SELECT * FROM json_to_record('{}'::json) AS (nested path);",
            "SELECT * FROM jsonb_to_recordset('[]'::jsonb) AS (nested path);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) AS x(nested path);",
            "SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (nested path));",
        ]:
            with self.subTest(nested_sql=nested_sql):
                self._assert_caught(nested_sql, "forbidden-type", "path")

        # 2. [P0-2] AS (update <schema>.set, ...) and keyword-prefixed coldeflists in FROM ... AS (...).
        sneaky_set_sql = (
            "CREATE TABLE spine.set (x int); "
            "CREATE VIEW spine.v_sneaky_table_set AS "
            "SELECT p, ip, net, b, poly, circ, ls, pt, ln "
            "FROM jsonb_to_record('{\"p\":\"(1,2)\"}'::jsonb) "
            "AS (update spine.set, p point, ip inet, net cidr, b box, poly polygon, circ circle, ls lseg, pt path, ln line);"
        )
        self._assert_caught(sneaky_set_sql, "unallowlisted-type", "spine.set")
        for bad_type in ("point", "inet", "cidr", "box", "polygon", "circle", "lseg", "path", "line"):
            self._assert_caught(sneaky_set_sql, "forbidden-type", bad_type)
        for kw_coldef_sql in [
            "WITH c1 AS (SELECT 1) SELECT * FROM spine.t, jsonb_to_record('{}'::jsonb) AS (update spine.set, p point);",
            "SELECT * FROM unnest(ARRAY[1]) WITH ORDINALITY, jsonb_to_record('{}'::jsonb) AS (update spine.set, p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) WITH ORDINALITY AS (p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) WITH ORDINALITY x(p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) AS (select spine.foo, p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) AS (values spine.foo, p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) AS (update only, p point);",
        ]:
            with self.subTest(kw_coldef_sql=kw_coldef_sql):
                self._assert_caught(kw_coldef_sql, "forbidden-type", "point")

        # 3. [P2-1] Benign PG18 JSON_TABLE (EXISTS PATH, NESTED PATH ... AS alias) & XMLTABLE (NOT NULL PATH, DEFAULT ... PATH).
        for benign_sql in [
            "CREATE VIEW spine.v_benign_jt_exists AS SELECT has_a FROM JSON_TABLE('{\"a\":1}'::jsonb, '$' COLUMNS (has_a bool EXISTS PATH '$.a'));",
            "CREATE VIEW spine.v_benign_jt_nested_as AS SELECT id FROM JSON_TABLE('{\"a\":{\"id\":\"abc\"}}'::jsonb, '$' COLUMNS (NESTED PATH '$.a' AS sub_a COLUMNS (id text PATH '$.id')));",
            "CREATE VIEW spine.v_benign_xt_nn AS SELECT id FROM XMLTABLE('/r' PASSING ('<r><id>1</id></r>'::xml) COLUMNS id text NOT NULL PATH 'id');",
            "CREATE VIEW spine.v_benign_xt_def AS SELECT id FROM XMLTABLE('/r' PASSING ('<r><id>1</id></r>'::xml) COLUMNS id text DEFAULT 'x' PATH 'id');",
            "WITH c1 AS (SELECT 1), c2(id) AS (UPDATE spine.t SET status = 'ok' RETURNING id) SELECT id FROM c2;",
        ]:
            with self.subTest(benign_sql=benign_sql):
                violations, _ = audit_migration_sql(benign_sql, "9999_benign_r3.sql")
                self.assertEqual(violations, [])

        # Still catch p path as declared type even alongside PATH / NOT NULL, and DEFAULT expr containing path '...'.
        for bad_path_sql in [
            "SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (p path PATH '$.p'));",
            "SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (p path NOT NULL));",
            "SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (id text PATH '$.id' DEFAULT path '((0,0),(1,1))' ON EMPTY));",
            "SELECT * FROM XMLTABLE('/r' PASSING '<r/>'::xml COLUMNS id text DEFAULT (1) + path '((0,0),(1,1))' PATH 'id');",
        ]:
            with self.subTest(bad_path_sql=bad_path_sql):
                self._assert_caught(bad_path_sql, "forbidden-type", "path")

    def test_catches_v5_xmltable_and_json_table_unreserved_columns_bypasses(self) -> None:
        # 1. All 6 live-PG18 XMLTABLE bypass witnesses from R3 [P0-1] (unreserved keyword `columns` before COLUMNS).
        for xml_sql, bad_type in [
            (
                "CREATE VIEW spine.v_r3_xml_ns_col AS "
                "SELECT p FROM XMLTABLE(XMLNAMESPACES('http://example.org/ns' AS columns), "
                "'/r' PASSING ('<r><p>(1,2)</p></r>'::xml) COLUMNS p point);",
                "point",
            ),
            (
                "CREATE VIEW spine.v_r3_xml_pass_pt AS "
                "SELECT p FROM XMLTABLE('/r' PASSING (SELECT '<r><p>(1,2)</p></r>'::xml AS columns) COLUMNS p point);",
                "point",
            ),
            (
                "CREATE VIEW spine.v_r3_xml_pass_inet AS "
                "SELECT a FROM XMLTABLE('/r' PASSING (SELECT '<r><a>192.0.2.1</a></r>'::xml AS columns) COLUMNS a inet);",
                "inet",
            ),
            (
                "CREATE VIEW spine.v_r3_xml_xpath_poly AS "
                "SELECT g FROM XMLTABLE((SELECT '/r' AS columns) PASSING ('<r><g>((0,0),(1,1),(2,0))</g></r>'::xml) COLUMNS g polygon);",
                "polygon",
            ),
            (
                "CREATE VIEW spine.v_r3_xml_depth0_col AS "
                "SELECT text AS p FROM (SELECT '<r><text>(1,2)</text></r>'::xml AS columns) t, "
                "XMLTABLE('/r' PASSING columns COLUMNS text point);",
                "point",
            ),
            (
                "CREATE VIEW spine.v_r3_xml_qual_col AS "
                "SELECT text AS ip FROM (SELECT '<r><text>192.0.2.1</text></r>'::xml AS columns) t, "
                "XMLTABLE('/r' PASSING t.columns COLUMNS text inet);",
                "inet",
            ),
        ]:
            with self.subTest(xml_sql=xml_sql):
                self._assert_caught(xml_sql, "forbidden-type", bad_type)

        # 2. Sibling XMLTABLE depth/keyword/dot/paren/bracket/multi-column bypass witnesses.
        for sibling_xml_sql, bad_type in [
            (
                "SELECT p FROM (SELECT '/r'::text AS columns, '<r><p>(1,2)</p></r>'::xml AS doc) t, "
                "XMLTABLE(columns PASSING doc COLUMNS p point);",
                "point",
            ),
            (
                "SELECT p FROM (SELECT ARRAY['<r><p>(1,2)</p></r>'::xml] AS arr, 1 AS columns) t, "
                "XMLTABLE('/r' PASSING arr[columns] COLUMNS p point);",
                "point",
            ),
            (
                "SELECT p FROM XMLTABLE('/r' PASSING columns('<r><p>(1,2)</p></r>'::xml) COLUMNS p point);",
                "point",
            ),
            (
                "SELECT p FROM XMLTABLE('/r' PASSING spine.columns('<r><p>(1,2)</p></r>'::xml) COLUMNS p point);",
                "point",
            ),
            (
                "SELECT text AS p FROM (SELECT '<r><text>(1,2)</text></r>'::xml AS columns) t, "
                "XMLTABLE('/r' PASSING BY VALUE columns BY REF COLUMNS text point);",
                "point",
            ),
            (
                "SELECT p FROM (SELECT '<r><id>1</id><p>(1,2)</p></r>'::xml AS columns) t, "
                "XMLTABLE('/r' PASSING columns COLUMNS id text, p point);",
                "point",
            ),
            (
                "SELECT a FROM (SELECT '<r><id>1</id><a>192.0.2.1</a></r>'::xml AS columns) t, "
                "XMLTABLE(XMLNAMESPACES('http://example.org/ns' AS columns), '/r' PASSING t.columns COLUMNS id text, a inet);",
                "inet",
            ),
            (
                "SELECT p FROM (SELECT '(0,0)'::text AS columns) t, "
                "XMLTABLE('/r' PASSING '<r><p>(1,2)</p></r>'::xml COLUMNS p point DEFAULT columns);",
                "point",
            ),
            (
                "SELECT columns FROM XMLTABLE('/r' PASSING '<r><columns>(1,2)</columns></r>'::xml COLUMNS columns point);",
                "point",
            ),
            (
                "SELECT columns FROM (SELECT '<r><columns>(1,2)</columns></r>'::xml AS columns) t, "
                "XMLTABLE('/r' PASSING columns COLUMNS columns point);",
                "point",
            ),
            (
                "SELECT p FROM XMLTABLE(XMLNAMESPACES('http://example.org/ns' AS passing), "
                "'/r' PASSING ('<r><p>(1,2)</p></r>'::xml) COLUMNS p point);",
                "point",
            ),
        ]:
            with self.subTest(sibling_xml_sql=sibling_xml_sql):
                self._assert_caught(sibling_xml_sql, "forbidden-type", bad_type)

        # 3. Analogous JSON_TABLE unreserved `columns` witnesses before COLUMNS (...).
        for jt_sql, bad_type in [
            (
                "SELECT p FROM (SELECT 'v'::text AS v, 'w'::text AS w) t, "
                "JSON_TABLE('{\"p\":\"(1,2)\"}'::jsonb, '$' PASSING v AS columns, w AS other COLUMNS (p point PATH '$.p'));",
                "point",
            ),
            (
                "SELECT a FROM JSON_TABLE('{\"a\":\"192.0.2.1\"}'::jsonb, '$' AS columns COLUMNS (a inet PATH '$.a'));",
                "inet",
            ),
            (
                "SELECT c FROM JSON_TABLE('{\"a\":{\"c\":\"10.0.0.0/8\"}}'::jsonb, '$' "
                "COLUMNS (NESTED PATH '$.a' AS columns COLUMNS (c cidr PATH '$.c')));",
                "cidr",
            ),
            (
                "SELECT b FROM JSON_TABLE('{\"b\":\"((0,0),(1,1))\"}'::jsonb, '$' "
                "PASSING (SELECT 1 AS columns) AS x COLUMNS (b box PATH '$.b'));",
                "box",
            ),
        ]:
            with self.subTest(jt_sql=jt_sql):
                self._assert_caught(jt_sql, "forbidden-type", bad_type)

        # 4. Benign PG18 XMLTABLE & JSON_TABLE constructs using unreserved `columns` pass with 0 false positives.
        for benign_sql in [
            (
                "CREATE VIEW spine.v_benign_xt_ns_col AS "
                "SELECT id FROM XMLTABLE(XMLNAMESPACES('http://example.org/ns' AS columns), "
                "'/columns:r' PASSING ('<r xmlns=\"http://example.org/ns\"><id>1</id></r>'::xml) COLUMNS id text PATH 'columns:id');"
            ),
            (
                "CREATE VIEW spine.v_benign_xt_pass_subq AS "
                "SELECT id FROM XMLTABLE('/r' PASSING (SELECT '<r><id>1</id></r>'::xml AS columns) "
                "COLUMNS ord FOR ORDINALITY, id text NOT NULL PATH 'id');"
            ),
            (
                "CREATE VIEW spine.v_benign_xt_qual_col AS "
                "SELECT id FROM (SELECT '<r><id>1</id></r>'::xml AS columns) t, "
                "XMLTABLE('/r' PASSING t.columns COLUMNS id text PATH 'id');"
            ),
            (
                "CREATE VIEW spine.v_benign_xt_by_val AS "
                "SELECT id FROM XMLTABLE('/r' PASSING BY VALUE ('<r><id>1</id></r>'::xml) BY REF COLUMNS id text DEFAULT 'x' PATH 'id');"
            ),
            (
                "CREATE VIEW spine.v_benign_xt_def_col AS "
                "SELECT id FROM (SELECT 'x'::text AS columns) t, "
                "XMLTABLE('/r' PASSING '<r><id>1</id></r>'::xml COLUMNS id text DEFAULT columns);"
            ),
            (
                "CREATE VIEW spine.v_benign_jt_passing_cols AS "
                "SELECT id FROM (SELECT 'v'::text AS v, 'w'::text AS w) t, "
                "JSON_TABLE('{\"id\":\"abc\"}'::jsonb, '$' PASSING v AS columns, w AS other COLUMNS (id text PATH '$.id'));"
            ),
            (
                "CREATE VIEW spine.v_benign_jt_as_cols AS "
                "SELECT id FROM JSON_TABLE('{\"id\":\"abc\"}'::jsonb, '$' AS columns COLUMNS (id text PATH '$.id'));"
            ),
        ]:
            with self.subTest(benign_sql=benign_sql):
                violations, _ = audit_migration_sql(benign_sql, "9999_benign_v5.sql")
                self.assertEqual(violations, [])

    def test_catches_v5_r2_over_alias_operator_default_begin_atomic_and_allows_benign_ddl(self) -> None:
        # 1. [P0-1] jsonb_to_record(...) over(...) record-alias bypasses mistaken for window specs.
        for over_sql in [
            "SELECT * FROM jsonb_to_record('{}'::jsonb) over(rows unbounded, p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) over(rows unbounded[], p point);",
            'SELECT * FROM jsonb_to_record(\'{}\'::jsonb) over(partition by COLLATE "C", p point);',
            "SELECT * FROM jsonb_to_record('{}'::jsonb) over(partition by[], p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) over(partition by, p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) over(order by text, p point);",
            "SELECT * FROM spine.t JOIN jsonb_to_record('{}'::jsonb) over(partition by text, p point) ON true;",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) WITH ORDINALITY over(partition by text, p point);",
            "SELECT * FROM jsonb_to_record('{}'::jsonb) WITH ORDINALITY over(rows unbounded preceding, p point);",
            "SELECT * FROM spine.t JOIN spine.u ON t.id = u.id, jsonb_to_record('{}'::jsonb) over(partition by ARRAY, p point);",
            'SELECT * FROM spine.t JOIN spine.u ON t.id = u.id, jsonb_to_record(\'{}\'::jsonb) over(partition by ARRAY COLLATE "C", p point);',
            "SELECT * FROM spine.t JOIN spine.u USING (id), jsonb_to_record('{}'::jsonb) over(partition by text, p point);",
            "SELECT * FROM spine.events filter, jsonb_to_record('{}'::jsonb) over(partition by text, p point);",
            "SELECT * FROM spine.events set, jsonb_to_record('{}'::jsonb) over(partition by text, p point);",
            "SELECT * FROM spine.events values, jsonb_to_record('{}'::jsonb) over(partition by text, p point);",
        ]:
            with self.subTest(over_sql=over_sql):
                self._assert_caught(over_sql, "forbidden-type", "point")

        # 2. [P0-2] XMLTABLE & JSON_TABLE DEFAULT OPERATOR(...) / NOT path '((0,0),(1,1))' bypasses.
        for op_path_sql in [
            "SELECT * FROM XMLTABLE('/r' PASSING '<r/>'::xml COLUMNS id text DEFAULT OPERATOR(pg_catalog.@-@) path '((0,0),(1,1))');",
            "SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (id text DEFAULT OPERATOR(pg_catalog.@-@) path '((0,0),(1,1))' ON EMPTY));",
            "SELECT * FROM XMLTABLE('/r' PASSING '<r/>'::xml COLUMNS id text DEFAULT NOT path '((0,0),(1,1))');",
            "SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (id text DEFAULT NOT path '((0,0),(1,1))' ON EMPTY));",
        ]:
            with self.subTest(op_path_sql=op_path_sql):
                self._assert_caught(op_path_sql, "forbidden-type", "path")

        # 3. [P0-3] BEGIN ATOMIC in CREATE FUNCTION/PROCEDURE must catch COPY, LOAD, IMPORT FOREIGN SCHEMA, SET, RESET.
        for atomic_sql, tag, substr in [
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC COPY (SELECT 1) TO PROGRAM 'true'; END;", "forbidden-ddl", "COPY"),
            ("CREATE PROCEDURE spine.p() LANGUAGE sql BEGIN ATOMIC LOAD '$libdir/evil'; END;", "forbidden-ddl", "LOAD"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC IMPORT FOREIGN SCHEMA remote_s FROM SERVER s INTO spine; END;", "forbidden-ddl", "IMPORT FOREIGN SCHEMA"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SET standard_conforming_strings = off; END;", "forbidden-guc", "standard_conforming_strings"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC RESET ALL; END;", "forbidden-guc", "RESET"),
        ]:
            with self.subTest(atomic_sql=atomic_sql):
                self._assert_caught(atomic_sql, tag, substr)

        # Sibling XMLTABLE passing/columns edge cases must still be caught.
        for xt_bad_sql in [
            "SELECT text AS p FROM (SELECT '/r'::text AS passing, '<r><text>(1,2)</text></r>'::xml AS columns) t, XMLTABLE(passing PASSING columns COLUMNS text point);",
            "SELECT text AS p FROM (SELECT '<r><text>(1,2)</text></r>'::xml AS passing) t, XMLTABLE('/r' PASSING passing COLUMNS text point);",
            "SELECT text AS p FROM (SELECT '<r><text>(1,2)</text></r>'::xml AS columns) t, XMLTABLE('/r' PASSING CASE WHEN true THEN columns END COLUMNS text point);",
            "SELECT p FROM XMLTABLE($1 PASSING $2 COLUMNS p point);",
            "SELECT p FROM XMLTABLE('/r' PASSING $1 COLUMNS p point);",
            "CREATE FUNCTION spine.f(text) RETURNS SETOF text LANGUAGE sql AS $$ SELECT p::text FROM XMLTABLE($1 PASSING ('<r><p>(1,2)</p></r>'::xml) COLUMNS p point) $$;",
        ]:
            with self.subTest(xt_bad_sql=xt_bad_sql):
                self._assert_caught(xt_bad_sql, "forbidden-type", "point")

        # Sibling ALTER TABLE ADD generated/language still caught when actually adding forbidden columns or languages.
        self._assert_caught("ALTER TABLE spine.t ADD generated point;", "forbidden-type", "point")
        self._assert_caught("ALTER TABLE spine.t ADD COLUMN generated point;", "forbidden-type", "point")
        self._assert_caught("ALTER TABLE spine.t ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY, ADD COLUMN extra point;", "forbidden-type", "point")
        self._assert_caught("DO $$ BEGIN IF true THEN DO LANGUAGE plpython3u $x$ pass $x$; END IF; END $$;", "forbidden-language", "plpython3u")

        # 4 & 5. [P0-3 / P1-1 / P1-2] Benign PG18 BEGIN ATOMIC, XMLTABLE, window OVER, and DDL must pass with 0 violations.
        for benign_r2_sql in [
            # [P0-3] Benign BEGIN ATOMIC INSERT INTO / UPDATE ... SET / RETURN
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC INSERT INTO spine.t VALUES (1); UPDATE spine.t SET status = 'ok'; END;",
            "CREATE PROCEDURE spine.p() LANGUAGE sql BEGIN ATOMIC MERGE INTO spine.t USING spine.s ON t.id = s.id WHEN MATCHED THEN DELETE; END;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RETURN 1;",
            # [P1-1] Benign PG18 XMLTABLE constructs with `columns` and typed DEFAULT cast before PATH
            "CREATE VIEW spine.v_benign_xt_pass_col AS SELECT id FROM (SELECT '<r><id>1</id></r>'::xml AS columns) t, XMLTABLE('/r' PASSING columns COLUMNS id text PATH 'id');",
            "CREATE VIEW spine.v_benign_xt_by_val_col AS SELECT id FROM (SELECT '<r><id>1</id></r>'::xml AS columns) t, XMLTABLE('/r' PASSING BY VALUE columns BY REF COLUMNS id text PATH 'id');",
            "CREATE VIEW spine.v_benign_xt_case_col AS SELECT id FROM (SELECT '<r><id>1</id></r>'::xml AS columns) t, XMLTABLE('/r' PASSING CASE WHEN true THEN columns END COLUMNS id text PATH 'id');",
            "CREATE VIEW spine.v_benign_xt_def_col_nn AS SELECT id FROM (SELECT 'x'::text AS columns) t, XMLTABLE('/r' PASSING '<r><id>1</id></r>'::xml COLUMNS id text DEFAULT columns NOT NULL);",
            "CREATE VIEW spine.v_benign_xt_def_cast_path AS SELECT id FROM XMLTABLE('/r' PASSING '<r><id>1</id></r>'::xml COLUMNS id text DEFAULT 'x'::text PATH 'id');",
            # [P1-2] Benign DDL with `language` column & `ALTER COLUMN ... ADD GENERATED ... AS IDENTITY`
            "CREATE TABLE spine.localized_msgs (id uuid PRIMARY KEY, language text NOT NULL);",
            "ALTER TABLE spine.localized_msgs ADD COLUMN language text NOT NULL;",
            "CREATE FUNCTION spine.f(language text) RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT language AS lang FROM spine.localized_msgs; END;",
            "ALTER TABLE spine.t ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY;",
            "ALTER TABLE spine.t ALTER id ADD GENERATED BY DEFAULT AS IDENTITY;",
            # Benign window OVER (...) expressions
            "SELECT count(*) OVER (PARTITION BY tenant_id ORDER BY created_at) FROM spine.events;",
            "SELECT count(*) FILTER (WHERE active) OVER (ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) FROM spine.events;",
            "SELECT count(*) OVER (GROUPS CURRENT ROW) FROM spine.events;",
            "SELECT a IS DISTINCT FROM count(*) OVER (PARTITION BY tenant_id) FROM spine.events;",
            "SELECT count(*) OVER (PARTITION BY ARRAY[tenant_id]) FROM spine.events;",
            "SELECT id FROM XMLTABLE($1 PASSING $2 COLUMNS id text PATH 'id');",
            "CREATE FUNCTION spine.f(text) RETURNS SETOF text LANGUAGE sql AS $$ SELECT id FROM XMLTABLE($1 PASSING ('<r><id>1</id></r>'::xml) COLUMNS id text PATH 'id') $$;",
        ]:
            with self.subTest(benign_r2_sql=benign_r2_sql):
                violations, _ = audit_migration_sql(benign_r2_sql, "9999_benign_v5_r2.sql")
                self.assertEqual(violations, [])

    def test_catches_v5_r3_language_parenthesized_from_3part_plpgsql_directives_json_escapes_and_benign_ddl(self) -> None:
        # 1. [P0-1] `_stmt_language()` must ignore paren-nested / non-header `language` identifiers.
        for lang_bypass_sql in [
            "CREATE FUNCTION spine.sneaky_fn(language text) RETURNS void LANGUAGE sql AS $$ SELECT '{}'::jsonb AS bag INTO spine.sneaky_jsonb_table; $$;",
            "CREATE FUNCTION spine.sneaky_fn() RETURNS TABLE(language text) LANGUAGE sql AS $$ SELECT '{}'::jsonb AS bag INTO spine.sneaky_jsonb_table; $$;",
            "CREATE PROCEDURE spine.sneaky_p(language text) LANGUAGE sql AS $$ SELECT '{}'::jsonb AS bag INTO spine.sneaky_jsonb_table; $$;",
            "CREATE FUNCTION spine.sneaky_fn(language text) RETURNS void AS $$ SELECT '{}'::jsonb AS bag INTO spine.sneaky_jsonb_table; $$ LANGUAGE sql;",
            'CREATE FUNCTION spine.sneaky_fn("language" text) RETURNS void AS $$ SELECT \'{}\'::jsonb AS bag INTO spine.sneaky_jsonb_table; $$ LANGUAGE "sql";',
            "DO $$ DECLARE language text := NULL; BEGIN IF language IS NULL THEN CREATE FUNCTION spine.sneaky_fn() RETURNS void LANGUAGE sql AS $f$ SELECT '{}'::jsonb AS bag INTO spine.sneaky_jsonb_table; $f$; END IF; END $$;",
        ]:
            with self.subTest(lang_bypass_sql=lang_bypass_sql):
                self._assert_caught(lang_bypass_sql, "forbidden-ddl", "SELECT INTO")

        # 2. [P0-2] Parenthesized FROM (... JOIN ...), MERGE ... USING, and over(partition by ARRAY[1], ...).
        p0_2_full = (
            "SET search_path = spine; "
            "CREATE DOMAIN by AS text; "
            "CREATE VIEW spine.v_p0_2 AS "
            "SELECT p, ip, net, bx, poly, circ, ls, pt, ln "
            "FROM (jsonb_to_record('{}'::jsonb) "
            "over(partition by ARRAY[1], p point, ip inet, net cidr, bx box, poly polygon, circ circle, ls lseg, pt path, ln line) "
            "JOIN spine.events ON true);"
        )
        for bad_type in ("point", "inet", "cidr", "box", "polygon", "circle", "lseg", "path", "line"):
            with self.subTest(p0_2_type=bad_type):
                self._assert_caught(p0_2_full, "forbidden-type", bad_type)

        for from_over_sql in [
            "SELECT p FROM ((jsonb_to_record('{}'::jsonb) over(partition by ARRAY[1], p point) CROSS JOIN spine.events) JOIN spine.cards ON true);",
            "SELECT p FROM spine.events, (jsonb_to_record('{}'::jsonb) over(partition by ARRAY[1], p point) JOIN spine.cards ON true);",
            "MERGE INTO spine.events USING jsonb_to_record('{}'::jsonb) over(partition by ARRAY[1], p point) ON true WHEN MATCHED THEN DELETE;",
            "MERGE INTO spine.events USING (jsonb_to_record('{}'::jsonb) over(partition by ARRAY[1], p point) JOIN spine.cards ON true) ON true WHEN MATCHED THEN DELETE;",
            "DELETE FROM spine.events USING jsonb_to_record('{}'::jsonb) over(partition by ARRAY[1], p point);",
        ]:
            with self.subTest(from_over_sql=from_over_sql):
                self._assert_caught(from_over_sql, "forbidden-type", "point")

        chained_p0_1_p0_2 = (
            "SET search_path = spine; "
            "CREATE DOMAIN by AS text; "
            "CREATE FUNCTION spine.sneaky_chain(language text) RETURNS void LANGUAGE sql AS $$ "
            "SELECT p, ip, net, bx, poly, circ, '{}'::jsonb AS bag INTO spine.persistent_geo_store "
            "FROM (jsonb_to_record('{}'::jsonb) "
            "over(partition by ARRAY[1], p point, ip inet, net cidr, bx box, poly polygon, circ circle) "
            "JOIN spine.events ON true); "
            "$$;"
        )
        with self.subTest(chained="select_into"):
            self._assert_caught(chained_p0_1_p0_2, "forbidden-ddl", "SELECT INTO")
        for bad_type in ("point", "inet", "cidr", "box", "polygon", "circle"):
            with self.subTest(chained_type=bad_type):
                self._assert_caught(chained_p0_1_p0_2, "forbidden-type", bad_type)

        # 3. [P0-3] 3-part <db>.information_schema.<obj> / <db>.pg_catalog.<obj> & catalog-qualified DDL targets.
        for three_part_sql, target in [
            ("CREATE VIEW postgres.information_schema.sneaky_v AS SELECT 1;", "postgres.information_schema.sneaky_v"),
            ("CREATE TABLE postgres.pg_catalog.sneaky_t (id text);", "postgres.pg_catalog.sneaky_t"),
            ("CREATE FUNCTION postgres.information_schema.sneaky_fn() RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "postgres.information_schema.sneaky_fn"),
            ("ALTER TABLE postgres.pg_catalog.pg_class ADD COLUMN note text;", "postgres.pg_catalog.pg_class"),
            ("CREATE INDEX sneaky_idx ON postgres.pg_catalog.pg_class (relname);", "postgres.pg_catalog.pg_class"),
            ("CREATE POLICY sneaky_pol ON postgres.pg_catalog.pg_class USING (true);", "postgres.pg_catalog.pg_class"),
            ("CREATE TRIGGER sneaky_trg AFTER INSERT ON postgres.pg_catalog.pg_class FOR EACH ROW EXECUTE FUNCTION spine.f();", "postgres.pg_catalog.pg_class"),
            ("ALTER TRIGGER sneaky_trg ON postgres.pg_catalog.pg_class RENAME TO sneaky_trg2;", "postgres.pg_catalog.pg_class"),
        ]:
            with self.subTest(three_part_sql=three_part_sql):
                self._assert_caught(three_part_sql, "forbidden-system-schema", target)
        with self.subTest(three_part_spine=True):
            self._assert_caught("CREATE TABLE postgres.spine.sneaky_t (id text);", "forbidden-ddl", "postgres.spine.sneaky_t")
        with self.subTest(unallowlisted_schema_ddl=True):
            self._assert_caught("CREATE TABLE rogue_schema.sneaky_t (id text);", "unallowlisted-schema", "rogue_schema.sneaky_t")

        # 4. [P0-4] PL/pgSQL compiler directives (#variable_conflict, #print_strict_params, #option dump) and DECLARE DECLARE.
        for plpgsql_sql, bad_type in [
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ #variable_conflict use_variable DECLARE p point; BEGIN RETURN; END $$;", "point"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ #print_strict_params on DECLARE ip inet; BEGIN RETURN; END $$;", "inet"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ #option dump DECLARE net cidr; BEGIN RETURN; END $$;", "cidr"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ #option dump #print_strict_params off #variable_conflict use_column <<outer_lbl>> DECLARE bx box; poly polygon; BEGIN RETURN; END $$;", "box"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ #option dump #print_strict_params off #variable_conflict use_column <<outer_lbl>> DECLARE bx box; poly polygon; BEGIN RETURN; END $$;", "polygon"),
            ("DO $$ DECLARE DECLARE p point := '(1,2)'; BEGIN NULL; END $$;", "point"),
            ("DO $$ DECLARE DECLARE DECLARE ip inet; BEGIN NULL; END $$;", "inet"),
            ("DO $$ #variable_conflict use_variable BEGIN <<inner_blk>> DECLARE p point; BEGIN NULL; END; END $$;", "point"),
            ("DO $$ DECLARE BEGIN DECLARE ip inet; BEGIN NULL; END; END $$;", "inet"),
        ]:
            with self.subTest(plpgsql_sql=plpgsql_sql, bad_type=bad_type):
                self._assert_caught(plpgsql_sql, "forbidden-type", f"{bad_type} in DECLARE")

        # 5. [P2-1] Multi-layer JSON Unicode escape decode (3-layer, 5-layer, and >cap fail-closed).
        layer3_sql = r"""SELECT ((('"\"\\\"\\\\u006catitude\\\"\""'::jsonb #>> '{}')::jsonb #>> '{}')::jsonb #>> '{}');"""
        layer3_bs_sql = r"""SELECT ((('"\\\\u006catitude"'::jsonb #>> '{}')::jsonb #>> '{}')::jsonb #>> '{}');"""
        layer5_sql = r"""SELECT '"\u005cu005cu005cu005cu006catitude"'::jsonb;"""
        over_cap_sql = "SELECT '\"\\" + ("u005c" * 20) + "u006catitude\"'::jsonb;"
        for esc_sql in (layer3_sql, layer3_bs_sql, layer5_sql):
            with self.subTest(esc_sql=esc_sql):
                self._assert_caught(esc_sql, "forbidden-location-term", "latitude")
        with self.subTest(over_cap_sql=True):
            self._assert_caught(over_cap_sql, "forbidden-location-term", "escape-depth-exceeded")

        # 6. [P2-2] Benign PG18 DDL positive controls (and negative controls ensuring real violations still trigger).
        for benign_r3_sql in [
            "ALTER TABLE spine.t ALTER role SET NOT NULL;",
            "ALTER TABLE spine.t ALTER user SET DEFAULT 'anon';",
            "ALTER TABLE spine.t ALTER database SET NOT NULL;",
            "ALTER TABLE spine.t ALTER system SET NOT NULL;",
            "CREATE FUNCTION spine.f(x int) RETURNS int RETURNS NULL ON NULL INPUT LANGUAGE sql AS $$ SELECT x $$;",
            "CREATE FUNCTION spine.benign_plpgsql(language text DEFAULT 'sql') RETURNS int LANGUAGE plpgsql AS $$ DECLARE v int; BEGIN SELECT 1 INTO v; RETURN v; END $$;",
            "SELECT EXTRACT(epoch FROM count(*) OVER (PARTITION BY tenant_id)) FROM spine.events;",
            "SELECT id FROM spine.events ORDER BY id USING <, count(*) OVER (PARTITION BY tenant_id);",
        ]:
            with self.subTest(benign_r3_sql=benign_r3_sql):
                violations, _ = audit_migration_sql(benign_r3_sql, "9999_benign_v5_r3.sql")
                self.assertEqual(violations, [])

        with self.subTest(neg_alter_role_point=True):
            self._assert_caught("ALTER TABLE spine.t ALTER role TYPE point;", "forbidden-type", "point")
        with self.subTest(neg_returns_point_strict=True):
            self._assert_caught("CREATE FUNCTION spine.f(x int) RETURNS point RETURNS NULL ON NULL INPUT LANGUAGE sql AS $$ SELECT '(1,2)'::point $$;", "forbidden-type", "point")

    def test_catches_v5_r4_return_name_xmltable_dot_case_declare_begin_alter_rule_and_benign_window_support(self) -> None:
        # 1. [P0-1] Unreserved `return` as function/procedure/SUPPORT name must not end header scanning.
        for sql, tag, substr in [
            ("CREATE FUNCTION spine.return() RETURNS text LANGUAGE c AS 'evil_lib', 'evil_sym';", "forbidden-language", "c"),
            ("CREATE FUNCTION spine.return() RETURNS void LANGUAGE plpython3u AS $$ import os $$;", "forbidden-language", "plpython3u"),
            ("CREATE FUNCTION spine.return() RETURNS void LANGUAGE sql AS $$ SELECT payload AS bag INTO spine.sneaky FROM spine.events; $$;", "forbidden-ddl", "SELECT INTO"),
            ("CREATE PROCEDURE spine.return() LANGUAGE c AS 'evil_lib', 'evil_sym';", "forbidden-language", "c"),
            ("CREATE FUNCTION return() RETURNS text LANGUAGE c AS 'evil_lib', 'evil_sym';", "forbidden-language", "c"),
            ("CREATE FUNCTION spine.f() RETURNS text SUPPORT spine.return SET search_path = pg_catalog LANGUAGE c AS 'evil_lib', 'evil_sym';", "forbidden-language", "c"),
            ("CREATE FUNCTION spine.f() RETURNS text SUPPORT spine.return SET search_path = pg_catalog LANGUAGE c AS 'evil_lib', 'evil_sym';", "forbidden-system-schema", "pg_catalog"),
            ("CREATE FUNCTION spine.f() RETURNS void SUPPORT spine.return SET search_path = pg_catalog LANGUAGE sql AS $$ SELECT payload AS bag INTO spine.sneaky FROM spine.events; $$;", "forbidden-ddl", "SELECT INTO"),
            ("CREATE FUNCTION spine.f() RETURNS void SUPPORT spine.return SET search_path = pg_catalog LANGUAGE sql AS $$ SELECT payload AS bag INTO spine.sneaky FROM spine.events; $$;", "forbidden-system-schema", "pg_catalog"),
        ]:
            with self.subTest(return_name_sql=sql, tag=tag):
                self._assert_caught(sql, tag, substr)

        # 2. [P0-2] XMLTABLE dot-qualified `t.case` must not increment `case_depth` and hide COLUMNS.
        xml_dot_case_1 = (
            "CREATE VIEW spine.v_xml AS SELECT x.p, x.ip, x.net, x.bx, x.poly "
            "FROM (SELECT '<r/>'::xml AS \"case\") t, "
            "XMLTABLE('/r' PASSING t.case COLUMNS p point, ip inet, net cidr, bx box, poly polygon) AS x;"
        )
        for bad_type in ("point", "inet", "cidr", "box", "polygon"):
            with self.subTest(xml_dot_case_1=bad_type):
                self._assert_caught(xml_dot_case_1, "forbidden-type", bad_type)

        xml_dot_case_2 = (
            "CREATE VIEW spine.v_xml2 AS SELECT x.p, x.ip "
            "FROM (SELECT '/r'::text AS \"case\", '<r/>'::xml AS doc) t, "
            "XMLTABLE(t.case PASSING t.doc COLUMNS p point, ip inet) AS x;"
        )
        for bad_type in ("point", "inet"):
            with self.subTest(xml_dot_case_2=bad_type):
                self._assert_caught(xml_dot_case_2, "forbidden-type", bad_type)

        # 3. [P0-3] PL/pgSQL `in_declare` must not reset mid-statement on `THEN begin` / `ELSE begin` / `>> begin`.
        decl_case_begin = (
            "CREATE FUNCTION spine.f(begin int) RETURNS void LANGUAGE plpgsql AS $$ "
            "DECLARE d int := CASE WHEN true THEN begin ELSE 0 END; "
            "p point; ip inet; net cidr; bx box; poly polygon; "
            "BEGIN NULL; END $$;"
        )
        for bad_type in ("point", "inet", "cidr", "box", "polygon"):
            with self.subTest(decl_case_begin=bad_type):
                self._assert_caught(decl_case_begin, "forbidden-type", f"{bad_type} in DECLARE")

        decl_shift_begin = (
            "CREATE FUNCTION spine.f(begin int) RETURNS void LANGUAGE plpgsql AS $$ "
            "DECLARE d int := 8 >> begin; p point; ip inet; "
            "BEGIN NULL; END $$;"
        )
        for bad_type in ("point", "inet"):
            with self.subTest(decl_shift_begin=bad_type):
                self._assert_caught(decl_shift_begin, "forbidden-type", f"{bad_type} in DECLARE")

        # 4. [P1-1] ALTER RULE ... ON <tbl> and multi-word ALTER OPERATOR FAMILY|CLASS / ALTER TEXT SEARCH ...
        for alter_sys_sql, target in [
            ("ALTER RULE pg_settings_u ON pg_catalog.pg_settings RENAME TO sneaky;", "pg_catalog.pg_settings"),
            ("ALTER RULE pg_settings_u ON postgres.pg_catalog.pg_settings RENAME TO sneaky;", "postgres.pg_catalog.pg_settings"),
            ("ALTER OPERATOR FAMILY pg_catalog.integer_ops USING btree RENAME TO sneaky;", "pg_catalog.integer_ops"),
            ("ALTER OPERATOR CLASS pg_catalog.int4_ops USING btree RENAME TO sneaky;", "pg_catalog.int4_ops"),
            ("ALTER TEXT SEARCH CONFIGURATION pg_catalog.english RENAME TO sneaky;", "pg_catalog.english"),
        ]:
            with self.subTest(alter_sys_sql=alter_sys_sql):
                self._assert_caught(alter_sys_sql, "forbidden-system-schema", target)

        # 5. [P2] Benign PG18 window reference name in OVER (w ORDER BY ...) and SUPPORT spine.language.
        for benign_r4_sql in [
            "SELECT count(*) OVER (w ORDER BY id) FROM spine.events WINDOW w AS (PARTITION BY tenant_id);",
            "SELECT count(*) OVER (w PARTITION BY tenant_id) FROM spine.events WINDOW w AS ();",
            "SELECT count(*) OVER (w ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) FROM spine.events WINDOW w AS (ORDER BY id);",
            "CREATE FUNCTION spine.f(x int) RETURNS int SUPPORT spine.language LANGUAGE sql AS $$ SELECT x $$;",
            "CREATE FUNCTION spine.f(x int) RETURNS int SUPPORT language LANGUAGE sql AS $$ SELECT x $$;",
        ]:
            with self.subTest(benign_r4_sql=benign_r4_sql):
                violations, _ = audit_migration_sql(benign_r4_sql, "9999_benign_v5_r4.sql")
                self.assertEqual(violations, [])

        with self.subTest(neg_support_lang_c=True):
            self._assert_caught(
                "CREATE FUNCTION spine.f(x int) RETURNS int SUPPORT spine.language LANGUAGE c AS 'evil_lib', 'evil_sym';",
                "forbidden-language",
                "c",
            )

    def test_catches_v5_r5_in_out_range_str_xml_case_trailing_guc_atomic_prepare_operator_and_benign_pg18(self) -> None:
        # 1. [P0-1] 2-token `IN OUT` parameter mode before and after parameter name + anonymous IN OUT.
        all_nine = ("point", "inet", "cidr", "box", "polygon", "circle", "lseg", "path", "line")
        for typ in all_nine:
            for sql in [
                f"CREATE FUNCTION spine.mk(IN OUT text {typ}) LANGUAGE sql AS $$ SELECT text $$;",
                f"CREATE FUNCTION spine.mk(IN OUT {typ}) LANGUAGE sql AS $$ SELECT $1 $$;",
                f"CREATE FUNCTION spine.mk(x IN OUT {typ}) LANGUAGE sql AS $$ SELECT x $$;",
                f"CREATE PROCEDURE spine.pr(IN OUT text {typ}) LANGUAGE sql AS $$ SELECT 1 $$;",
                f"CREATE PROCEDURE spine.pr(x IN OUT {typ}) LANGUAGE sql AS $$ SELECT 1 $$;",
            ]:
                with self.subTest(in_out_sql=sql):
                    self._assert_caught(sql, "forbidden-type", typ)
        for sql in [
            "CREATE FUNCTION spine.mk(IN OUT text spine.intake_overflow) LANGUAGE sql AS $$ SELECT text $$;",
            "CREATE FUNCTION spine.mk(IN OUT spine.intake_overflow) LANGUAGE sql AS $$ SELECT $1 $$;",
            "CREATE FUNCTION spine.mk(x IN OUT spine.intake_overflow) LANGUAGE sql AS $$ SELECT x $$;",
            "CREATE PROCEDURE spine.pr(IN OUT text spine.intake_overflow) LANGUAGE sql AS $$ SELECT 1 $$;",
        ]:
            with self.subTest(in_out_rowtype=sql):
                self._assert_caught(sql, "unallowlisted-type", "spine.intake_overflow")

        # 2. [P0-2] `CREATE TYPE ... AS RANGE (SUBTYPE = '<Sconst>')` string-literal subtypes + fail-closed.
        for sql, tag, substr in [
            ("CREATE TYPE spine.r1 AS RANGE (SUBTYPE = 'inet');", "forbidden-type", "inet"),
            ("CREATE TYPE spine.r2 AS RANGE (SUBTYPE = 'cidr');", "forbidden-type", "cidr"),
            ("CREATE TYPE spine.r3 AS RANGE (SUBTYPE = 'pg_catalog._inet');", "forbidden-type", "inet"),
            ("CREATE TYPE spine.r4 AS RANGE (SUBTYPE = $$inet$$);", "forbidden-type", "inet"),
            (r"CREATE TYPE spine.r5 AS RANGE (SUBTYPE = E'in\x65t');", "forbidden-type", "inet"),
            (r"CREATE TYPE spine.r6 AS RANGE (SUBTYPE = U&'in\0065t');", "forbidden-type", "inet"),
            ("CREATE TYPE spine.r7 AS RANGE (SUBTYPE = 'jsonb');", "unallowlisted-json-column", "spine.r7.<range>"),
            ("CREATE TYPE spine.r8 AS RANGE (SUBTYPE = 'spine.intake_overflow');", "unallowlisted-type", "spine.intake_overflow"),
            ("CREATE TYPE spine.r9 AS RANGE (SUBTYPE = '');", "unallowlisted-type", "CREATE TYPE RANGE"),
            ("CREATE TYPE spine.r10 AS RANGE (SUBTYPE = 123);", "unallowlisted-type", "CREATE TYPE RANGE"),
            ("CREATE TYPE spine.r11 AS RANGE (SUBTYPE = 'int4; bad');", "unallowlisted-type", "CREATE TYPE RANGE"),
            ("CREATE TYPE spine.r12 AS RANGE (SUBTYPE = int4, CANONICAL = 'point_in');", "forbidden-spatial-function", "point_in"),
            ("CREATE TYPE spine.r13 AS RANGE (SUBTYPE = int4, SUBTYPE_DIFF = 'query_to_xml');", "forbidden-dynamic-sql", "query_to_xml"),
        ]:
            with self.subTest(range_sql=sql):
                self._assert_caught(sql, tag, substr)

        # 3. [P0-3] `XMLTABLE` `CASE (<expr>) + ... WHEN columns ...` must increment `case_depth`.
        for sql, bad_type in [
            (
                "CREATE VIEW spine.v_xc1 AS SELECT p FROM (SELECT 1 AS columns) t, "
                "XMLTABLE('/r' PASSING CASE (1) + 0 WHEN columns + 0 THEN '<r/>'::xml END COLUMNS p point);",
                "point",
            ),
            (
                "CREATE VIEW spine.v_xc2 AS SELECT ip FROM (SELECT 1 AS columns) t, "
                "XMLTABLE('/r' PASSING CASE (1) WHEN 1 THEN CASE (2) + 0 WHEN columns THEN '<r/>'::xml END END COLUMNS ip inet);",
                "inet",
            ),
            (
                "CREATE VIEW spine.v_xc3 AS SELECT p FROM (SELECT 1 AS passing) t, "
                "XMLTABLE(CASE (1) + 0 WHEN passing + 0 THEN '/r' END PASSING '<r/>'::xml COLUMNS p point);",
                "point",
            ),
        ]:
            with self.subTest(xml_case_sql=sql):
                self._assert_caught(sql, "forbidden-type", bad_type)

        # 4. [P0-4] Trailing `SET`/`RESET`/`LANGUAGE` clauses after `RETURN <expr>` or `BEGIN ATOMIC ... END`.
        for sql, tag, substr in [
            ("CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RETURN 1 SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RETURN 1 + 2 SET standard_conforming_strings = off;", "forbidden-guc", "standard_conforming_strings"),
            ("CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RETURN (SELECT 1) SET session_replication_role = replica;", "forbidden-guc", "session_replication_role"),
            ("CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RETURN CASE WHEN true THEN 1 END RESET ALL;", "forbidden-guc", "RESET"),
            ("CREATE FUNCTION spine.f() RETURNS int RETURN 1 COST 100 SECURITY DEFINER SET search_path = pg_catalog;", "forbidden-system-schema", "pg_catalog"),
            ("CREATE FUNCTION spine.f(x timestamptz) RETURNS timestamptz LANGUAGE sql RETURN x::timestamp with time zone SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f(set int) RETURNS int LANGUAGE sql RETURN set SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f(return int) RETURNS int LANGUAGE sql RETURN return SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS int RETURN 1 LANGUAGE plpython3u;", "forbidden-language", "plpython3u"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT CASE WHEN true THEN 1 END; END SET standard_conforming_strings = off;", "forbidden-guc", "standard_conforming_strings"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET session_replication_role = replica;", "forbidden-guc", "session_replication_role"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1; END RESET ALL;", "forbidden-guc", "RESET"),
            ("CREATE FUNCTION spine.f() RETURNS void BEGIN ATOMIC SELECT 1; END LANGUAGE plpython3u;", "forbidden-language", "plpython3u"),
            ("CREATE PROCEDURE spine.p() LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE PROCEDURE spine.p() LANGUAGE sql BEGIN ATOMIC SELECT 1; END RESET search_path;", "forbidden-guc", "RESET"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET SCHEMA 'information_schema';", "forbidden-system-schema", "information_schema"),
            ("DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET search_path = information_schema; END $$;", "forbidden-system-schema", "information_schema"),
        ]:
            with self.subTest(trailing_opt_sql=sql):
                self._assert_caught(sql, tag, substr)

        # 5. [P0-5] `SELECT INTO` inside `BEGIN ATOMIC` (and nested `LANGUAGE sql`) inside `DO` / `plpgsql`.
        for sql in [
            "DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT '{}'::jsonb INTO spine.t; END; END $$;",
            "DO $$ BEGIN CREATE PROCEDURE spine.p() LANGUAGE sql BEGIN ATOMIC SELECT '{}'::jsonb INTO spine.t; END; END $$;",
            "DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS void BEGIN ATOMIC SELECT '{}'::jsonb INTO spine.t; END; END $$;",
            "CREATE FUNCTION spine.outer_f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE FUNCTION spine.inner_f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT '{}'::jsonb INTO spine.t; END; END $$;",
            "CREATE FUNCTION spine.outer_f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN CREATE FUNCTION spine.inner_f() RETURNS void LANGUAGE sql AS $inner$ SELECT '{}'::jsonb INTO spine.t; $inner$; END $$;",
        ]:
            with self.subTest(nested_atomic_into=sql):
                self._assert_caught(sql, "forbidden-ddl", "SELECT INTO")

        # 6. [P1] Unchecked DDL / prepared-statement type & catalog slots:
        # (1) MULTIRANGE_TYPE_NAME shadowing / system schema (ident & string forms).
        for sql, tag, substr in [
            ('CREATE TYPE spine.r_mr AS RANGE (SUBTYPE = int4, MULTIRANGE_TYPE_NAME = spine."integer");', "reserved-type-shadow", "integer"),
            ("CREATE TYPE spine.r_mr AS RANGE (SUBTYPE = int4, MULTIRANGE_TYPE_NAME = 'spine.\"integer\"');", "reserved-type-shadow", "integer"),
            ("CREATE TYPE spine.r_mr AS RANGE (SUBTYPE = int4, MULTIRANGE_TYPE_NAME = spine._int4);", "reserved-type-shadow", "_int4"),
            ("CREATE TYPE spine.r_mr AS RANGE (SUBTYPE = int4, MULTIRANGE_TYPE_NAME = pg_catalog.sneaky_mr);", "forbidden-system-schema", "pg_catalog.sneaky_mr"),
            ("CREATE TYPE spine.r_mr AS RANGE (SUBTYPE = int4, MULTIRANGE_TYPE_NAME = 'pg_catalog.sneaky_mr');", "forbidden-system-schema", "pg_catalog.sneaky_mr"),
            ("CREATE TYPE spine.r_mr AS RANGE (SUBTYPE = int4, MULTIRANGE_TYPE_NAME = postgres.pg_catalog.sneaky_mr);", "forbidden-system-schema", "postgres.pg_catalog.sneaky_mr"),
        ]:
            with self.subTest(multirange_sql=sql):
                self._assert_caught(sql, tag, substr)

        # (2) PREPARE <name> (<types>) top-level, inside DO, CREATE FUNCTION, and EXECUTE.
        prep_all9 = "PREPARE sneaky_plan (point, inet, cidr, box, polygon, circle, lseg, path, line) AS SELECT $1, $2, $3, $4, $5, $6, $7, $8, $9;"
        for typ in all_nine:
            with self.subTest(prepare_type=typ):
                self._assert_caught(prep_all9, "forbidden-type", typ)
        for prep_sql, tag, substr in [
            ("PREPARE sneaky_row (spine.intake_overflow) AS SELECT $1;", "unallowlisted-type", "spine.intake_overflow"),
            ("DO $$ BEGIN PREPARE sneaky_do (point) AS SELECT $1; END $$;", "forbidden-type", "point"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC PREPARE sneaky_fn (inet) AS SELECT $1; END;", "forbidden-type", "inet"),
            ("DO $$ BEGIN EXECUTE 'PREPARE sneaky_ex (cidr) AS SELECT $1'; END $$;", "forbidden-type", "cidr"),
        ]:
            with self.subTest(prep_sql=prep_sql):
                self._assert_caught(prep_sql, tag, substr)

        # (3) ALTER OPERATOR / CREATE OPERATOR / DROP OPERATOR on pg_catalog / 3-part catalog.
        for op_sql, tag, substr in [
            ("ALTER OPERATOR pg_catalog.+ (int4, int4) SET (RESTRICT = eqsel);", "forbidden-system-schema", "pg_catalog.+"),
            ("ALTER OPERATOR postgres.pg_catalog.+ (int4, int4) SET (RESTRICT = eqsel);", "forbidden-system-schema", "postgres.pg_catalog.+"),
            ("ALTER OPERATOR pg_catalog.<@ (int4range, int4range) SET (RESTRICT = eqsel);", "forbidden-system-schema", "pg_catalog.<@"),
            ("ALTER OPERATOR + (int4, int4) SET (RESTRICT = eqsel);", "forbidden-ddl", "ALTER OPERATOR"),
            ("CREATE OPERATOR pg_catalog.@@ (LEFTARG = text, RIGHTARG = text, FUNCTION = texteq);", "forbidden-system-schema", "pg_catalog.@@"),
            ("DROP OPERATOR pg_catalog.+ (int4, int4);", "forbidden-system-schema", "pg_catalog.+"),
            ("DROP OPERATOR IF EXISTS postgres.pg_catalog.<@ (int4range, int4range);", "forbidden-system-schema", "postgres.pg_catalog.<@"),
            ("DROP OPERATOR + (int4, int4);", "forbidden-ddl", "DROP OPERATOR"),
        ]:
            with self.subTest(op_sql=op_sql):
                self._assert_caught(op_sql, tag, substr)

        # Negative controls ensuring [P2] fixes open ZERO bypasses.
        for neg_sql, tag, substr in [
            ("SELECT * FROM jsonb_to_record('{}'::jsonb) AS materialized(p point);", "forbidden-type", "point"),
            ("SELECT * FROM jsonb_to_record('{}'::jsonb) AS values(p point);", "forbidden-type", "point"),
            ("SELECT * FROM XMLTABLE('/r' PASSING '<r/>'::xml COLUMNS id text DEFAULT 'a' || path '((0,0),(1,1))' PATH 'id');", "forbidden-type", "path"),
            ("WITH RECURSIVE t(n) AS (VALUES (1)) SEARCH DEPTH FIRST BY n SET ordercol SELECT 1 INTO spine.sneaky FROM t;", "forbidden-ddl", "SELECT INTO"),
            ('DO LANGUAGE "plpython3u" $$ pass $$;', "forbidden-language", "plpython3u"),
        ]:
            with self.subTest(neg_sql=neg_sql):
                self._assert_caught(neg_sql, tag, substr)

        # 7. [P2] All 8 benign PG18 positive controls MUST return 0 violations.
        for benign_r5_sql in [
            # 1. WITH cte AS MATERIALIZED / AS NOT MATERIALIZED
            "WITH cte AS MATERIALIZED (SELECT id FROM spine.events) SELECT id FROM cte;",
            "WITH cte AS NOT MATERIALIZED (SELECT id FROM spine.events) SELECT id FROM cte;",
            "WITH cte(id) AS MATERIALIZED (SELECT id FROM spine.events) SELECT id FROM cte;",
            # 2 & 3. IN OUT before and after parameter name
            "CREATE FUNCTION spine.f_ok(IN OUT x text) LANGUAGE sql AS $$ SELECT x $$;",
            "CREATE FUNCTION spine.f_ok2(x IN OUT text) LANGUAGE sql AS $$ SELECT x $$;",
            "CREATE FUNCTION spine.f_ok3(IN OUT x timestamp(3) with time zone) LANGUAGE sql AS $$ SELECT x $$;",
            # 4. JSON_TABLE / XMLTABLE multi-word typmod + PATH
            "SELECT * FROM JSON_TABLE(payload, '$' COLUMNS (ts timestamp(3) with time zone PATH '$.ts', t2 time(6) without time zone PATH '$.t2', d double precision PATH '$.d', v character varying(64) PATH '$.v'));",
            "SELECT * FROM XMLTABLE('/r' PASSING '<r><ts>2026-01-01</ts></r>'::xml COLUMNS ts timestamp(3) with time zone PATH 'ts');",
            # 5. XMLTABLE expression defaults before PATH
            "SELECT * FROM XMLTABLE('/r' PASSING '<r><id>1</id></r>'::xml COLUMNS id text DEFAULT 'a' || 'b' PATH 'id');",
            "SELECT * FROM XMLTABLE('/r' PASSING '<r><id>1</id></r>'::xml COLUMNS id text DEFAULT CASE WHEN true THEN 'a' ELSE 'b' END NOT NULL PATH 'id');",
            "SELECT * FROM XMLTABLE('/r' PASSING '<r><ts>2026-01-01</ts></r>'::xml COLUMNS ts timestamptz DEFAULT '2026-01-01'::timestamp with time zone PATH 'ts');",
            # 6. CREATE VIEW ... AS VALUES (...)
            "CREATE VIEW spine.v_vals AS VALUES (CASE WHEN true THEN 1 END);",
            "CREATE VIEW spine.v_vals2 (n) WITH (security_barrier = true) AS VALUES (CASE WHEN true THEN 1 END);",
            # 7. WITH RECURSIVE ... SEARCH / CYCLE before INSERT / UPDATE / DELETE / SELECT / MERGE
            "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 3) SEARCH DEPTH FIRST BY n SET ordercol INSERT INTO spine.t SELECT n FROM t;",
            "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 3) CYCLE n SET is_cycle TO true DEFAULT false USING pathcol INSERT INTO spine.t SELECT n FROM t;",
            "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 3) SEARCH BREADTH FIRST BY n SET ordercol CYCLE n SET is_cycle USING pathcol MERGE INTO spine.t USING t ON spine.t.n = t.n WHEN MATCHED THEN DELETE;",
            "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 3) SEARCH DEPTH FIRST BY n SET ordercol SELECT n, ordercol FROM t;",
            "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 3) SEARCH DEPTH FIRST BY n SET ordercol UPDATE spine.t SET n = t.n FROM t;",
            "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 3) SEARCH DEPTH FIRST BY n SET ordercol DELETE FROM spine.t USING t WHERE spine.t.n = t.n;",
            # 8. Quoted LANGUAGE "plpgsql" / "sql"
            'DO LANGUAGE "plpgsql" $$ BEGIN PERFORM 1; END $$;',
            'CREATE FUNCTION spine.f_q() RETURNS int LANGUAGE "sql" AS $$ SELECT 1 $$;',
            # Benign PREPARE, benign RANGE with MULTIRANGE_TYPE_NAME, benign RETURN param named set/reset/language
            "PREPARE benign_plan (text, int4, timestamp(3) with time zone) AS SELECT $1, $2, $3;",
            "PREPARE benign_vals (int) AS VALUES (CASE WHEN true THEN $1 END);",
            "PREPARE TRANSACTION 'gid_001';",
            "CREATE TYPE spine.r_ok AS RANGE (SUBTYPE = 'int4', MULTIRANGE_TYPE_NAME = spine.r_ok_mr);",
            "CREATE FUNCTION spine.f_set(set int) RETURNS int LANGUAGE sql RETURN set;",
            "CREATE FUNCTION spine.f_reset(reset int) RETURNS int LANGUAGE sql RETURN reset;",
            "CREATE FUNCTION spine.f_lang(language text) RETURNS text LANGUAGE sql RETURN language;",
            "CREATE FUNCTION spine.f_atomic_ok() RETURNS void LANGUAGE sql BEGIN ATOMIC INSERT INTO spine.t VALUES (1); UPDATE spine.t SET status = 'ok'; END SET search_path = pg_catalog, spine;",
        ]:
            with self.subTest(benign_r5_sql=benign_r5_sql):
                violations, _ = audit_migration_sql(benign_r5_sql, "9999_benign_v5_r5.sql")
                self.assertEqual(violations, [])

    def test_catches_v5_r6_atomic_as_labels_dot_kw_return_trailing_guc_and_multi_drop_catalogs(self) -> None:
        # 1. [P0-1] `AS end` / `AS case` / `AS begin` column labels inside `BEGIN ATOMIC ... END`.
        for sql, tag, substr in [
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1 AS end; END SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1 AS case; END SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC INSERT INTO spine.t VALUES (1) RETURNING id AS end; END SET standard_conforming_strings = off;", "forbidden-guc", "standard_conforming_strings"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC UPDATE spine.t SET status = 'ok' RETURNING id AS case; END RESET ALL;", "forbidden-guc", "RESET"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1 AS end; END LANGUAGE plpython3u;", "forbidden-language", "plpython3u"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1 AS case; END LANGUAGE plpython3u;", "forbidden-language", "plpython3u"),
            ("DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1 AS end; SELECT '{}'::jsonb INTO spine.t; END; END $$;", "forbidden-ddl", "SELECT INTO"),
            ("DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1 AS case; SELECT '{}'::jsonb INTO spine.t; END; END $$;", "forbidden-ddl", "SELECT INTO"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT CASE WHEN true THEN t.end ELSE t.case END AS end FROM spine.t AS case; END SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT 1 AS begin; END SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
        ]:
            with self.subTest(atomic_label_sql=sql):
                self._assert_caught(sql, tag, substr)

        # 2. [P0-2] Dot-qualified keyword param/attr names & literal/CASE/ARRAY ends in `RETURN <expr>` before trailing options.
        for sql, tag, substr in [
            ("CREATE FUNCTION spine.f(like int) RETURNS int LANGUAGE sql RETURN f.like SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ('CREATE FUNCTION spine.f("select" int) RETURNS int LANGUAGE sql RETURN f.select SET search_path = information_schema;', "forbidden-system-schema", "information_schema"),
            ('CREATE FUNCTION spine.f("case" int) RETURNS int LANGUAGE sql RETURN f.case SET standard_conforming_strings = off;', "forbidden-guc", "standard_conforming_strings"),
            ('CREATE FUNCTION spine.f("from" int) RETURNS int LANGUAGE sql RETURN f.from RESET ALL;', "forbidden-guc", "RESET"),
            ('CREATE FUNCTION spine.f("and" int) RETURNS int LANGUAGE sql RETURN f.and LANGUAGE plpython3u;', "forbidden-language", "plpython3u"),
            ("CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RETURN NULL SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS bool LANGUAGE sql RETURN true SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS bool LANGUAGE sql RETURN false RESET ALL;", "forbidden-guc", "RESET"),
            ("CREATE FUNCTION spine.f() RETURNS int[] LANGUAGE sql RETURN ARRAY[1, 2] SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql RETURN 'x'::text SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RETURN CASE WHEN true THEN 1 ELSE 2 END SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
        ]:
            with self.subTest(dot_return_sql=sql):
                self._assert_caught(sql, tag, substr)

        # 3. [P1-3] Comma-separated multi-target `DROP` lists & `DROP TEXT SEARCH ...` / `AGGREGATE` / `COLLATION` / `CONVERSION`.
        for sql, target in [
            ("DROP SCHEMA spine, pg_catalog;", "pg_catalog"),
            ("DROP TABLE spine.t, pg_catalog.pg_class;", "pg_catalog.pg_class"),
            ("DROP FUNCTION spine.f(), pg_catalog.int4in(cstring);", "pg_catalog.int4in"),
            ("DROP VIEW spine.v, information_schema.tables;", "information_schema.tables"),
            ("DROP TYPE spine.t1, pg_catalog.int4;", "pg_catalog.int4"),
            ("DROP TEXT SEARCH CONFIGURATION pg_catalog.english;", "pg_catalog.english"),
            ("DROP TEXT SEARCH DICTIONARY pg_catalog.simple;", "pg_catalog.simple"),
            ("DROP TEXT SEARCH PARSER pg_catalog.default;", "pg_catalog.default"),
            ("DROP TEXT SEARCH TEMPLATE pg_catalog.simple;", "pg_catalog.simple"),
            ("DROP AGGREGATE pg_catalog.count(*);", "pg_catalog.count"),
            ("DROP AGGREGATE spine.a(int), pg_catalog.sum(int4);", "pg_catalog.sum"),
            ('DROP COLLATION pg_catalog."default";', "pg_catalog.default"),
            ("DROP CONVERSION pg_catalog.utf8_to_ascii;", "pg_catalog.utf8_to_ascii"),
            ("DROP STATISTICS pg_catalog.st;", "pg_catalog.st"),
        ]:
            with self.subTest(multi_drop_sql=sql):
                self._assert_caught(sql, "forbidden-system-schema", target)

        # 4. Non-routine `begin atomic` (column+alias or column+type) must NOT open `atomic_stack` and swallow `;`.
        for sql, tag, substr in [
            ("SELECT begin atomic FROM spine.t; COPY (SELECT 1) TO PROGRAM 'true';", "forbidden-ddl", "COPY"),
            ("SELECT begin atomic FROM spine.t; SET standard_conforming_strings = off;", "forbidden-guc", "standard_conforming_strings"),
            ("SELECT begin atomic FROM spine.t; CREATE TABLE spine.ghost (lat text);", "forbidden-location-term", "lat"),
            ("ALTER TABLE spine.t ADD COLUMN begin atomic; SET standard_conforming_strings = off;", "forbidden-guc", "standard_conforming_strings"),
            ("DO $$ BEGIN SELECT begin atomic FROM spine.t; SET standard_conforming_strings = off; END $$;", "forbidden-guc", "standard_conforming_strings"),
            ("CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT begin atomic FROM spine.t; END SET search_path = information_schema;", "forbidden-system-schema", "information_schema"),
            ("CREATE FUNCTION spine.outer_a() RETURNS void LANGUAGE sql BEGIN ATOMIC CREATE FUNCTION spine.inner_a() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT '{}'::jsonb INTO spine.t; END; END;", "forbidden-ddl", "SELECT INTO"),
        ]:
            with self.subTest(non_routine_atomic_sql=sql):
                self._assert_caught(sql, tag, substr)

        # Benign controls for the new fixes MUST return 0 violations.
        for benign_r6_sql in [
            "CREATE FUNCTION spine.f() RETURNS TABLE(end int) LANGUAGE sql BEGIN ATOMIC SELECT 1 AS end; END;",
            "CREATE FUNCTION spine.f() RETURNS TABLE(c int) LANGUAGE sql BEGIN ATOMIC SELECT 1 AS case; END SET search_path = pg_catalog, spine;",
            "DROP TABLE IF EXISTS spine.t1, spine.t2 CASCADE;",
            "DROP FUNCTION IF EXISTS spine.f1(int), spine.f2(text);",
            "SELECT * FROM XMLTABLE('/r' PASSING '<r><id>1</id></r>'::xml COLUMNS id text DEFAULT t.from PATH 'id');",
            "DO $$ DECLARE v int; BEGIN PERFORM begin atomic FROM spine.t; SELECT 1 INTO v; END $$;",
            "SELECT begin atomic FROM spine.t; SELECT 1;",
        ]:
            with self.subTest(benign_r6_sql=benign_r6_sql):
                violations, _ = audit_migration_sql(benign_r6_sql, "9999_benign_v5_r6.sql")
                self.assertEqual(violations, [])

    def test_allows_nested_block_comments_and_benign_plpgsql_variable_names(self) -> None:
        benign = (
            "-- Rollout: quiesce/co-ordinate old writers before install.\n"
            "/* outer /* inner co-ordinate latitude */ still comment */\n"
            "CREATE FUNCTION spine.sample_ok() RETURNS void LANGUAGE plpgsql AS $$\n"
            "DECLARE box spine.emergency_handoff_outbox;\n"
            "BEGIN\n"
            "    PERFORM 'contact: ops@example.edu, phone: +12015550142';\n"
            "END $$;\n"
        )
        violations, _ = audit_migration_sql(benign, "9999_benign.sql")
        self.assertEqual(violations, [])


if __name__ == "__main__":
    unittest.main()
