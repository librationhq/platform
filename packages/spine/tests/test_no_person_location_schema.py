"""NO PERSON-LOCATION SCHEMA — ZERO-DB STATIC MIGRATION GUARD (#2214).

Closed-positive zero-DB static SQL guard over ``db/migrations/*.sql`` (``TEST 1``).
Audits top-level SQL and recursively lexed string bodies (``DO``, ``CREATE FUNCTION``,
``EXECUTE``, up to bounded depth ``_depth < 2``) under three invariants:

1. Single-pass PostgreSQL ``scan.l`` tokenizer: ``--`` comments ending on ``\\n`` or
   ``\\r``, nested ``/* ... */`` comments, ``'...'`` / ``E'...'`` / ``U&'...'`` with
   ``\\n``/``\\r`` continuations, ``"..."`` / ``U&"..."`` with ``UESCAPE``, and full
   UTF-8 dollar-quoted strings ``$tag$...$tag$``.
2. Closed-positive indirection, extension, catalog, and replication DDL ban (operators,
   casts, rules, aggregates, unallowlisted event triggers, FDW/foreign tables, servers,
   user mappings, access methods, languages, transforms, conversions, text search,
   collations, publications, subscriptions, statistics, ``ALTER EXTENSION ... ADD``,
   non-sql/plpgsql ``LANGUAGE``, ``pg_catalog``/``information_schema`` DDL, and
   unallowlisted schemas, extensions, or dynamic ``EXECUTE``).
3. Closed-positive spatial/network type ban, location-term scan (identifiers, decoded
   quoted phrases, and decoded strings), and exact pin on ``json``/``jsonb`` columns.
"""

from __future__ import annotations

import pathlib
import re
from typing import Iterator, NamedTuple
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = ROOT / "db" / "migrations"

# Closed-positive allowlists pinned from db/migrations/0001..0155 (unchanged by 0156).
ALLOWED_SCHEMAS: frozenset[str] = frozenset({"console", "graph", "intake_meta", "spine"})
ALLOWED_EXTENSIONS: frozenset[str] = frozenset({"pgcrypto"})
ALLOWED_EVENT_TRIGGERS: frozenset[tuple[str, str]] = frozenset({
    ("0035_the_ri_hardening_becomes_a_law.sql", "graph_ri_stays_always"),
})
ALLOWED_FUNCTION_LANGUAGES: frozenset[str] = frozenset({"plpgsql", "sql"})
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
FORBIDDEN_SPATIAL_TYPES: frozenset[str] = frozenset({
    "box", "cidr", "circle", "cube", "earth", "geography", "geometry", "inet",
    "line", "lseg", "macaddr", "macaddr8", "path", "point", "polygon", "postgis",
})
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
    r"(?<![a-z0-9])(?:"
    r"(?:client|source|src|remote|user|peer|caller|reporter|member|person|device|host|origin|sender|visitor)[\s_\-./]+ip"
    r"|ip[\s_\-./]+(?:addr|address|v4|v6)|x[\s_\-./]+forwarded[\s_\-./]+for"
    r"|(?:street|home|mailing|physical|residential|billing|shipping|work)[\s_\-./]+(?:addr|address)"
    r"|(?:postal|zip)[\s_\-./]+code|(?:device|client|ap|host|station|interface|hardware|hw)[\s_\-./]+mac"
    r"|mac[\s_\-./]+(?:addr|address)|wi[\s_\-./]+fi"
    r"|(?:person|user|member|device|caller|reporter|current|last|live|exact|precise|gps|geo)[\s_\-./]+(?:position|location|loc|coords?|coordinates?)"
    r"|geo[\s_\-./]+(?:hash|fence|point|coord|coords|json|loc|location|position|pos)"
    r"|gps[\s_\-./]+(?:coord|coords|fix|track|pos|position|loc|location|data|point)"
    r"|cell[\s_\-./]+(?:tower|id|site)|base[\s_\-./]+station|access[\s_\-./]+point|tower[\s_\-./]+id"
    r")(?![a-z0-9])",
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
_CAMEL_BOUNDARY_RE = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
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
    """Raised when top-level SQL contains an unterminated comment or literal."""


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


def _read_quoted_segment(sql: str, pos: int, quote: str, strict: bool, *, escape: bool = False) -> tuple[str, int, int]:
    """Read a ``'...'``, ``"..."``, or ``E'...'`` segment starting after the opening quote."""
    n, start, out = len(sql), pos, []
    while pos < n:
        ch = sql[pos]
        if ch == quote:
            if pos + 1 < n and sql[pos + 1] == quote:
                out.append(quote)
                pos += 2
                continue
            return "".join(out), pos + 1, len(_NEWLINE_RE.findall(sql[start:pos]))
        if escape and ch == "\\":
            if pos + 1 >= n:
                if strict:
                    raise SqlLexError("unterminated escape string")
                break
            m = _E_ESC_RE.match(sql, pos + 1)
            assert m is not None
            seq, pos = m.group(1), m.end()
            if seq in _SIMPLE_ESCAPES:
                out.append(_SIMPLE_ESCAPES[seq])
            elif seq[0] in ("x", "u", "U") and len(seq) > 1:
                cp = int(seq[1:], 16)
                if 0 <= cp <= 0x10FFFF:
                    out.append(chr(cp))
            elif "0" <= seq[0] <= "7":
                out.append(chr(int(seq, 8) & 0xFF))
            else:
                out.append(seq)
        else:
            out.append(ch)
            pos += 1
    if strict:
        raise SqlLexError(f"unterminated {quote} literal")
    return "".join(out), pos, len(_NEWLINE_RE.findall(sql[start:pos]))


def _decode_unicode_escapes(raw: str, esc: str) -> str:
    e = re.escape(esc)
    pat = re.compile(rf"{e}(?:({e})|\+([0-9A-Fa-f]{{6}})|([0-9A-Fa-f]{{4}}))")
    return pat.sub(
        lambda m: esc if m.group(1) is not None else (
            chr(int(m.group(2) or m.group(3), 16)) if int(m.group(2) or m.group(3), 16) <= 0x10FFFF else ""
        ),
        raw,
    )


def _consume_optional_uescape(sql: str, pos: int, strict: bool) -> tuple[str, int, int]:
    look, _, dl1 = _skip_ws_and_comments(sql, pos, strict=strict)
    m = _UESCAPE_RE.match(sql, look)
    if not m:
        return "\\", pos, 0
    after_kw, _, dl2 = _skip_ws_and_comments(sql, m.end(), strict=strict)
    if after_kw < len(sql) and sql[after_kw] == "'":
        esc_str, end_pos, dl3 = _read_quoted_segment(sql, after_kw + 1, "'", strict)
        if len(esc_str) == 1:
            return esc_str, end_pos, dl1 + dl2 + dl3
    return "\\", pos, 0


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
            m_tag = _DOLLAR_TAG_RE.match(sql, pos)
            if m_tag:
                tag, body_start = m_tag.group(0), m_tag.end()
                close_pos = sql.find(tag, body_start)
                if close_pos == -1:
                    if strict:
                        raise SqlLexError(f"unterminated dollar-quoted string {tag} at line {start_line}")
                    body, pos = sql[body_start:], n
                else:
                    body, pos = sql[body_start:close_pos], close_pos + len(tag)
                line += len(_NEWLINE_RE.findall(body))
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
                if is_str else _read_quoted_segment(sql, pos + 3, '"', strict=strict)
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
            seg, pos, dl = _read_quoted_segment(sql, pos + 1, '"', strict=strict)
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
def _split_statements(tokens: list[Token]) -> list[list[Token]]:
    stmts, cur, depth = [], [], 0
    for tok in tokens:
        if tok.kind == "OP" and tok.value in ("(", ")"):
            depth = depth + 1 if tok.value == "(" else max(0, depth - 1)
            cur.append(tok)
        elif tok.kind == "OP" and tok.value == ";" and depth == 0:
            if cur:
                stmts.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        stmts.append(cur)
    return stmts


def _is_code_body_string(stmt: list[Token], idx: int) -> bool:
    """True when ``stmt[idx]`` is the code body of ``DO`` or ``CREATE FUNCTION/PROCEDURE``."""
    tok = stmt[idx]
    if tok.kind != "STRING" or not stmt:
        return False
    if stmt[0].kind == "IDENT" and stmt[0].value == "do" and (tok.style == "dollar" or idx > 0):
        return True
    if idx > 0 and stmt[idx - 1].kind == "IDENT" and stmt[idx - 1].value == "as":
        head = {t.value for t in stmt[:idx] if t.kind == "IDENT"}
        return "create" in head and bool(head & {"function", "procedure"})
    return False


def _iter_token_streams(sql: str, _depth: int = 0) -> Iterator[tuple[int, list[Token]]]:
    """Yield ``(depth, tokens)`` for top-level SQL and recursively lexed string bodies."""
    toks = tokenize_sql(sql, strict=(_depth == 0))
    yield _depth, toks
    if _depth >= 2:
        return
    for stmt in _split_statements(toks):
        has_execute = any(t.kind == "IDENT" and t.value == "execute" for t in stmt)
        for idx, tok in enumerate(stmt):
            if tok.kind == "STRING" and (
                _is_code_body_string(stmt, idx)
                or tok.style == "dollar"
                or has_execute
                or any(ch in tok.value for ch in ("'", '"', "$", "\\"))
            ):
                yield from _iter_token_streams(tok.value, _depth=_depth + 1)


def _ident_low(tok: Token) -> str:
    return tok.value.lower() if tok.kind in ("IDENT", "QIDENT") else ""


def _read_qname(stmt: list[Token], i: int) -> tuple[str, int]:
    parts: list[str] = []
    if i < len(stmt) and stmt[i].kind in ("IDENT", "QIDENT"):
        parts.append(stmt[i].value.lower())
        i += 1
        while i + 1 < len(stmt) and stmt[i].kind == "OP" and stmt[i].value == "." and stmt[i + 1].kind in ("IDENT", "QIDENT"):
            parts.append(stmt[i + 1].value.lower())
            i += 2
    return ".".join(parts), i


def _split_paren_items(stmt: list[Token], open_idx: int) -> tuple[list[list[Token]], int]:
    items, cur, depth, idx = [], [], 0, open_idx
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
        elif t.kind == "OP" and t.value == "," and depth == 1:
            if cur:
                items.append(cur)
                cur = []
        elif depth >= 1:
            cur.append(t)
        idx += 1
    if cur:
        items.append(cur)
    return items, idx


def _check_location_text(text: str) -> list[str]:
    hits: list[str] = []
    expanded = _CAMEL_BOUNDARY_RE.sub(" ", text)
    for candidate in (text, expanded):
        for m in FORBIDDEN_COMPOUND_RE.finditer(candidate):
            tag = f"compound:{m.group(0)!r}"
            if tag not in hits:
                hits.append(tag)
    for seg in _SEG_SPLIT_RE.split(expanded):
        if not seg:
            continue
        low = seg.lower()
        base = _TRAILING_DIGITS_RE.sub("", low)
        if low in FORBIDDEN_SINGLE_SEGMENTS:
            hits.append(f"segment:{low}")
        elif base and base in FORBIDDEN_SINGLE_SEGMENTS:
            hits.append(f"segment:{low}->{base}")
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


_TABLE_CONSTRAINT_STARTERS = frozenset({"check", "constraint", "exclude", "foreign", "like", "primary", "unique"})
_DDL_CREATE_MODIFIERS = frozenset({
    "default", "global", "local", "materialized", "or", "procedural",
    "replace", "temp", "temporary", "trusted", "unique", "unlogged",
})
_BANNED_SINGLE_CREATE_OBJECTS = frozenset({
    "aggregate", "cast", "collation", "conversion", "language", "operator",
    "publication", "rule", "server", "statistics", "subscription", "transform",
})
_BANNED_PAIR_CREATE_OBJECTS = frozenset({
    ("foreign", "data"), ("foreign", "table"), ("user", "mapping"), ("access", "method"), ("text", "search"),
})


def _skip_words(stmt: list[Token], idx: int, words: tuple[str, ...]) -> int:
    end = idx + len(words)
    return end if (end <= len(stmt) and tuple(_ident_low(t) for t in stmt[idx:end]) == words) else idx


def _check_type_ref(state: _AuditState, line: int, qtype: str, context: str) -> None:
    base = qtype.split(".")[-1] if qtype else ""
    if base in FORBIDDEN_SPATIAL_TYPES:
        state.add(line, "forbidden-type", f"{base} in {context}")


def _check_json_column(state: _AuditState, line: int, target: str, col: str, qtype: str) -> None:
    base = qtype.split(".")[-1] if qtype else ""
    if base in ("json", "jsonb"):
        entry = (state.filename, target, col)
        state.json_columns.add(entry)
        if entry not in ALLOWED_MIGRATION_JSON_COLUMNS:
            state.add(line, "unallowlisted-json-column", f"{target}.{col} ({base})")


def _check_target_schema(state: _AuditState, line: int, qname: str, context: str) -> None:
    if "." in qname and qname.split(".", 1)[0] in SYSTEM_SCHEMAS:
        state.add(line, "forbidden-system-schema", f"{qname} in {context}")


def _audit_column_items(state: _AuditState, target: str, items: list[list[Token]], kind: str) -> None:
    for item in items:
        col = _ident_low(item[0]) if len(item) >= 2 else ""
        if not col or (kind == "TABLE" and col in _TABLE_CONSTRAINT_STARTERS):
            continue
        qtype = _read_qname(item, 1)[0]
        _check_type_ref(state, item[0].line, qtype, f"CREATE {kind} {target}.{col}")
        _check_json_column(state, item[0].line, target, col, qtype)


def _audit_create_clause(state: _AuditState, stmt: list[Token], start: int) -> None:
    line, i = stmt[start].line, start + 1
    while i < len(stmt) and stmt[i].kind == "IDENT" and stmt[i].value in _DDL_CREATE_MODIFIERS:
        i += 1
    if i >= len(stmt) or stmt[i].kind != "IDENT":
        return
    obj = stmt[i].value
    nxt = stmt[i + 1].value if (i + 1 < len(stmt) and stmt[i + 1].kind == "IDENT") else ""

    if obj in _BANNED_SINGLE_CREATE_OBJECTS:
        suffix = f" {nxt.upper()}" if (obj == "operator" and nxt in ("class", "family")) else ""
        state.add(line, "forbidden-ddl", f"CREATE {obj.upper()}{suffix}")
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
        ext_name = _read_qname(stmt, _skip_words(stmt, j, ("if", "not", "exists")))[0]
        state.extensions.add(ext_name)
        if ext_name not in ALLOWED_EXTENSIONS:
            state.add(line, "unallowlisted-extension", f"CREATE EXTENSION {ext_name}")
        return
    if obj == "index":
        j = _skip_words(stmt, _skip_words(stmt, j, ("concurrently",)), ("if", "not", "exists"))
        if j < len(stmt) and _ident_low(stmt[j]) != "on":
            idx_name, j = _read_qname(stmt, j)
            _check_target_schema(state, line, idx_name, "CREATE INDEX")
        if j < len(stmt) and _ident_low(stmt[j]) == "on":
            _check_target_schema(state, line, _read_qname(stmt, _skip_words(stmt, j + 1, ("only",)))[0], "CREATE INDEX ON")
        return
    if obj in ("trigger", "policy"):
        k = next((p for p in range(j, len(stmt)) if _ident_low(stmt[p]) == "on"), len(stmt))
        if k + 1 < len(stmt):
            _check_target_schema(state, line, _read_qname(stmt, k + 1)[0], f"CREATE {obj.upper()} ON")
        return

    target, j = _read_qname(stmt, _skip_words(stmt, j, ("if", "not", "exists")))
    _check_target_schema(state, line, target, f"CREATE {obj.upper()}")

    if obj == "table":
        while j < len(stmt) and not (stmt[j].kind == "OP" and stmt[j].value == "("):
            if stmt[j].kind == "IDENT" and stmt[j].value == "as":
                return
            j += 1
        if j < len(stmt):
            _audit_column_items(state, target, _split_paren_items(stmt, j)[0], "TABLE")
    elif obj == "type" and j < len(stmt) and _ident_low(stmt[j]) == "as":
        j += 1
        if j < len(stmt) and stmt[j].kind == "OP" and stmt[j].value == "(":
            _audit_column_items(state, target, _split_paren_items(stmt, j)[0], "TYPE")
        elif j + 1 < len(stmt) and _ident_low(stmt[j]) == "range" and stmt[j + 1].value == "(":
            for item in _split_paren_items(stmt, j + 1)[0]:
                if len(item) >= 3 and _ident_low(item[0]) == "subtype" and item[1].value == "=":
                    _check_type_ref(state, item[0].line, _read_qname(item, 2)[0], f"CREATE TYPE RANGE {target}")
    elif obj == "domain":
        qtype = _read_qname(stmt, _skip_words(stmt, j, ("as",)))[0]
        _check_type_ref(state, line, qtype, f"CREATE DOMAIN {target}")
        _check_json_column(state, line, target, "<domain>", qtype)
    elif obj in ("function", "procedure"):
        if j < len(stmt) and stmt[j].kind == "OP" and stmt[j].value == "(":
            params, j = _split_paren_items(stmt, j)
            for param in params:
                _audit_function_param(state, target, param)
        for k in range(j, len(stmt)):
            if stmt[k].kind == "IDENT" and stmt[k].value == "returns":
                r = _skip_words(stmt, k + 1, ("setof",))
                if r + 1 < len(stmt) and _ident_low(stmt[r]) == "table" and stmt[r + 1].value == "(":
                    for col_item in _split_paren_items(stmt, r + 1)[0]:
                        if len(col_item) >= 2:
                            _check_type_ref(state, col_item[0].line, _read_qname(col_item, 1)[0], f"RETURNS TABLE {target}")
                else:
                    _check_type_ref(state, stmt[k].line, _read_qname(stmt, r)[0], f"RETURNS {target}")
                break


def _audit_function_param(state: _AuditState, fn_name: str, param: list[Token]) -> None:
    p = 1 if (param and _ident_low(param[0]) in ("in", "out", "inout", "variadic")) else 0
    end = next(
        (i for i in range(p, len(param))
         if (param[i].kind == "IDENT" and param[i].value == "default") or (param[i].kind == "OP" and param[i].value == "=")),
        len(param),
    )
    head = param[p:end]
    if not head:
        return
    q1, after1 = _read_qname(head, 0)
    if after1 < len(head) and head[after1].kind in ("IDENT", "QIDENT"):
        _check_type_ref(state, head[after1].line, _read_qname(head, after1)[0], f"FUNCTION {fn_name} param")
    else:
        _check_type_ref(state, head[0].line, q1, f"FUNCTION {fn_name} param")


def _audit_alter_clause(state: _AuditState, stmt: list[Token], start: int) -> None:
    line = stmt[start].line
    if start + 1 >= len(stmt) or stmt[start + 1].kind != "IDENT":
        return
    obj, j = stmt[start + 1].value, start + 2
    if obj == "column":
        return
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
        schema_name = _read_qname(stmt, j)[0]
        if schema_name in SYSTEM_SCHEMAS:
            state.add(line, "forbidden-system-schema", f"ALTER SCHEMA {schema_name}")
        return
    if obj in ("materialized", "foreign") and j < len(stmt) and _ident_low(stmt[j]) in ("view", "table"):
        obj, j = _ident_low(stmt[j]), j + 1
    target, j = _read_qname(stmt, _skip_words(stmt, _skip_words(stmt, j, ("if", "exists")), ("only",)))
    _check_target_schema(state, line, target, f"ALTER {obj.upper()}")

    if obj == "table":
        depth = 0
        for idx in range(j, len(stmt)):
            t = stmt[idx]
            if t.kind == "OP" and t.value in ("(", ")"):
                depth = depth + 1 if t.value == "(" else max(0, depth - 1)
            elif depth == 0 and t.kind == "IDENT" and t.value == "add":
                k = _skip_words(stmt, _skip_words(stmt, idx + 1, ("column",)), ("if", "not", "exists"))
                col = _ident_low(stmt[k]) if k < len(stmt) else ""
                if col and col not in _TABLE_CONSTRAINT_STARTERS:
                    qtype = _read_qname(stmt, k + 1)[0]
                    _check_type_ref(state, stmt[k].line, qtype, f"ALTER TABLE {target} ADD {col}")
                    _check_json_column(state, stmt[k].line, target, col, qtype)
            elif depth == 0 and t.kind == "IDENT" and t.value == "alter":
                k = _skip_words(stmt, idx + 1, ("column",))
                if k < len(stmt) and stmt[k].kind in ("IDENT", "QIDENT"):
                    col = _ident_low(stmt[k])
                    k = _skip_words(stmt, k + 1, ("set", "data"))
                    if k < len(stmt) and _ident_low(stmt[k]) == "type":
                        qtype = _read_qname(stmt, k + 1)[0]
                        _check_type_ref(state, stmt[k].line, qtype, f"ALTER TABLE {target} ALTER {col} TYPE")
                        _check_json_column(state, stmt[k].line, target, col, qtype)
    elif obj == "type":
        for k in range(j, len(stmt) - 2):
            if _ident_low(stmt[k]) == "add" and _ident_low(stmt[k + 1]) == "attribute":
                col, qtype = _ident_low(stmt[k + 2]), _read_qname(stmt, k + 3)[0]
                _check_type_ref(state, stmt[k].line, qtype, f"ALTER TYPE {target} ADD ATTRIBUTE {col}")
                _check_json_column(state, stmt[k].line, target, col, qtype)


def _audit_statement(state: _AuditState, stmt: list[Token]) -> None:
    kw0 = stmt[0].value if (stmt and stmt[0].kind == "IDENT") else ""
    is_priv_stmt = kw0 in ("grant", "revoke") or (
        kw0 == "alter" and len(stmt) >= 3 and (_ident_low(stmt[1]), _ident_low(stmt[2])) == ("default", "privileges")
    )
    depth = 0
    for idx, tok in enumerate(stmt):
        if tok.kind == "OP" and tok.value in ("(", ")"):
            depth = depth + 1 if tok.value == "(" else max(0, depth - 1)
            continue

        if tok.kind == "OP" and tok.value == "::" and idx + 1 < len(stmt):
            _check_type_ref(state, tok.line, _read_qname(stmt, idx + 1)[0], "type cast")
        elif tok.kind == "IDENT" and tok.value == "cast" and idx + 1 < len(stmt) and stmt[idx + 1].value == "(":
            inner = _split_paren_items(stmt, idx + 1)[0]
            if inner:
                for k in range(len(inner[0]) - 1):
                    if inner[0][k].kind == "IDENT" and inner[0][k].value == "as":
                        _check_type_ref(state, inner[0][k].line, _read_qname(inner[0], k + 1)[0], "CAST(... AS ...)")

        if tok.kind == "IDENT" and tok.value == "execute":
            nxt = stmt[idx + 1] if idx + 1 < len(stmt) else None
            if not is_priv_stmt and not (nxt and nxt.kind == "IDENT" and nxt.value in ("function", "procedure", "on")):
                state.execute_count += 1

        if tok.kind == "IDENT" and tok.value == "language":
            prev = stmt[idx - 1] if idx > 0 else None
            is_create_lang = prev and prev.kind == "IDENT" and prev.value in ("create", "replace", "trusted", "procedural")
            if not is_create_lang and idx + 1 < len(stmt) and stmt[idx + 1].kind in ("IDENT", "QIDENT", "STRING"):
                lang = stmt[idx + 1].value.lower()
                if lang not in ALLOWED_FUNCTION_LANGUAGES:
                    state.add(tok.line, "forbidden-language", f"LANGUAGE {lang}")

        if depth == 0 and not is_priv_stmt and tok.kind == "IDENT":
            if tok.value == "create":
                _audit_create_clause(state, stmt, idx)
            elif tok.value == "alter":
                _audit_alter_clause(state, stmt, idx)

        if tok.kind in ("IDENT", "QIDENT"):
            hits = _check_location_text(tok.value)
            if hits:
                state.add(tok.line, "forbidden-location-term", f"{tok.kind} {tok.value!r} ({', '.join(hits)})")
        elif tok.kind == "STRING" and not _is_code_body_string(stmt, idx):
            hits = _check_location_text(tok.value)
            if hits:
                state.add(tok.line, "forbidden-location-term", f"STRING({tok.style}) ({', '.join(hits)})")


def audit_migration_sql(sql: str, filename: str = "9999_synthetic.sql") -> tuple[list[str], _AuditState]:
    """Audit one migration SQL string under all closed-positive invariants."""
    state = _AuditState(filename)
    try:
        streams = list(_iter_token_streams(sql, _depth=0))
    except SqlLexError as exc:
        state.add(1, "sql-lex-error", str(exc))
        return state.violations, state
    for _depth, toks in streams:
        for stmt in _split_statements(toks):
            _audit_statement(state, stmt)
    allowed_exec = ALLOWED_MIGRATION_EXECUTE_SITES.get(filename, 0)
    if state.execute_count > allowed_exec:
        state.add(1, "unallowlisted-execute", f"found {state.execute_count} dynamic EXECUTE site(s), allowed {allowed_exec}")
    return state.violations, state


class StaticMigrationGuardCorpusTest(unittest.TestCase):
    """Enforces closed-positive zero-DB invariants across every landed migration."""

    def test_migrations_directory_is_non_empty_and_starts_at_0001(self) -> None:
        files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        self.assertGreaterEqual(len(files), 155)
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
        ]
        for sql, expected in mutants:
            with self.subTest(expected=expected):
                self._assert_caught(sql, "forbidden-ddl", expected)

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

    def test_catches_system_catalog_ddl(self) -> None:
        for sql, target in [
            ("CREATE TABLE information_schema.x (id text);", "information_schema.x"),
            ("CREATE TABLE pg_catalog.x (id text);", "pg_catalog.x"),
            ('CREATE TABLE "information_schema".x (id text);', "information_schema.x"),
            ("ALTER TABLE pg_catalog.pg_class ADD COLUMN note text;", "pg_catalog.pg_class"),
            ("CREATE FUNCTION pg_catalog.helper() RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "pg_catalog.helper"),
        ]:
            with self.subTest(target=target):
                self._assert_caught(sql, "forbidden-system-schema", target)

    def test_catches_spatial_and_network_types_in_ddl(self) -> None:
        for sql, bad_type in [
            ("CREATE TABLE spine.t (p point);", "point"),
            ("CREATE TABLE spine.t (g public.geometry);", "geometry"),
            ("ALTER TABLE spine.cards ADD COLUMN net inet;", "inet"),
            ("ALTER TABLE spine.cards ADD COLUMN addr macaddr8;", "macaddr8"),
            ("CREATE DOMAIN spine.d AS polygon;", "polygon"),
            ("CREATE TYPE spine.rec AS (c circle);", "circle"),
            ("CREATE FUNCTION spine.f(p geography) RETURNS void LANGUAGE sql AS $$ SELECT 1 $$;", "geography"),
            ("CREATE FUNCTION spine.f() RETURNS cidr LANGUAGE sql AS $$ SELECT '10.0.0.0/8'::cidr $$;", "cidr"),
        ]:
            with self.subTest(bad_type=bad_type):
                self._assert_caught(sql, "forbidden-type", bad_type)

    def test_catches_compound_phrases_and_digit_suffixed_location_identifiers(self) -> None:
        for phrase in ["client ip", "street address", "device mac", "person position", "wi fi", "geo hash", "gps_coords"]:
            with self.subTest(phrase=phrase):
                self._assert_caught(f'ALTER TABLE spine.cards ADD COLUMN "{phrase}" text;', "forbidden-location-term")
        self._assert_caught('ALTER TABLE spine.cards ADD COLUMN U&"cl!0069ent ip" UESCAPE \'!\' text;', "forbidden-location-term", "client ip")
        for ident in ["lat1", "lon1", "gps1", "latitude1", "geohash1"]:
            with self.subTest(ident=ident):
                self._assert_caught(f"ALTER TABLE spine.cards ADD COLUMN {ident} double precision;", "forbidden-location-term", ident)

    def test_catches_pg_lexer_evasions(self) -> None:
        self._assert_caught("SELECT $é$--$é$; ALTER TABLE spine.cards ADD COLUMN latitude double precision;", "forbidden-location-term", "latitude")
        self._assert_caught("SELECT $a$/*$a$; ALTER TABLE spine.cards ADD COLUMN latitude double precision; /* */", "forbidden-location-term", "latitude")
        self._assert_caught("-- benign\rSELECT j ->> 'latitude' FROM spine.events;", "forbidden-location-term", "latitude")
        self._assert_caught("SELECT j ->> 'la'\r'titude' FROM spine.events;", "forbidden-location-term", "latitude")
        for lit in [r"E'l\x61titude'", r"E'l\141titude'", r"E'l\u0061titude'", r"E'l\U00000061titude'"]:
            with self.subTest(lit=lit):
                self._assert_caught(f"SELECT j ->> {lit} FROM spine.events;", "forbidden-location-term", "latitude")

        direct_exec = "EXECUTE 'SELECT j ->> U&''l!0061titude'' UESCAPE ''!'' FROM spine.events';"
        self._assert_caught(direct_exec, "unallowlisted-execute")
        self._assert_caught(direct_exec, "forbidden-location-term", "latitude")

        nested_exec = "DO $$ BEGIN EXECUTE 'SELECT j ->> U&''l!0061titude'' UESCAPE ''!'' FROM spine.events'; END $$;"
        self._assert_caught(nested_exec, "unallowlisted-execute")
        self._assert_caught(nested_exec, "forbidden-location-term", "latitude")

    def test_catches_unallowlisted_json_and_jsonb_columns(self) -> None:
        self._assert_caught("ALTER TABLE spine.cards ADD COLUMN extra_meta jsonb NOT NULL DEFAULT '{}'::jsonb;", "unallowlisted-json-column", "spine.cards.extra_meta")
        self._assert_caught("CREATE TABLE spine.extra_store (id uuid PRIMARY KEY, blob json);", "unallowlisted-json-column", "spine.extra_store.blob")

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
