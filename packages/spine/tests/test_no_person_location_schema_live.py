"""Live PostgreSQL 18 catalog & fail-closed dynamic-SQL guard for #2214:
NO PERSON-LOCATION SCHEMA, TYPES, FUNCTIONS, OR DYNAMIC SQL SMUGGLING.

Architecture (Layer 1 Live PG18 Catalog Guard + Fail-Closed SQL Invariants):

Layer 1 — Live PostgreSQL 18 Structural Catalog Audit (``audit_live_catalog``):
  Queries live PG18 system catalogs (``pg_namespace``, ``pg_class``,
  ``pg_attribute``, ``pg_type``, ``pg_range``, ``pg_enum``, ``pg_extension``,
  ``pg_proc``, ``pg_aggregate``, ``pg_trigger``, ``pg_rewrite``,
  ``pg_constraint``, ``pg_attrdef``, ``pg_index``, ``pg_operator``, ``pg_cast``,
  ``pg_transform``, ``pg_am``, ``pg_opclass``, ``pg_opfamily``,
  ``pg_conversion``, ``pg_ts_*``, ``pg_subscription``, ``pg_publication``,
  ``pg_partitioned_table``, ``pg_statistic_ext``, ``pg_largeobject_metadata``,
  ``pg_seclabel``, ``pg_shseclabel``, ``pg_foreign_data_wrapper``,
  ``pg_foreign_server``, ``pg_foreign_table``, ``pg_event_trigger``,
  ``pg_language``, ``pg_policy``, ``pg_description``, ``pg_shdescription``,
  ``pg_db_role_setting``, ``pg_depend``) across all user schemas and
  ``pg_temp_*`` schemas, plus full anti-pollution and in-place mutation audits
  on ``pg_catalog``, ``information_schema``, ``pg_toast``, and ``pg_toast_temp_%``:
  1. Extensions: only ``plpgsql`` and ``pgcrypto`` are permitted.
  2. Recursive type unwrapping: unwraps arrays, domains, ranges, multiranges,
     and composite types in ``pg_type`` to forbid all geometric, spatial, and
     network base types everywhere (tables, views, matviews, foreign tables,
     composites, domains, ranges, function/procedure signatures, operators,
     casts, transforms, and opclasses), and forbids all non-auto-array user
     base types (including ``ELEMENT = ...`` base types).
  3. Identifier & comment audit: audits every schema, relation, column,
     composite attribute, domain, enum value, index, constraint, policy,
     trigger, rule, function/procedure name & parameter name, and SQL comment
     (normalized for case, Unicode NFKD, homoglyphs, zero-width chars,
     camelCase, and compound phrases).
  4. JSON/JSONB column ratchet: enforces the exact allowlist of 51 landed
     base-table + 7 landed view ``jsonb`` columns across migrations 0001..0157
     (including arrays, domains, ranges, and composites wrapping json/jsonb).
  5. Languages & extensibility: forbids user-schema functions outside
     ``('sql', 'plpgsql')`` (except ``pgcrypto``'s verified ``$libdir/pgcrypto``
     C functions), forbids custom aggregates/window functions, forbids FDWs,
     foreign servers, foreign tables, custom rules, custom operators/casts/
     transforms/access methods/opclasses/opfamilies/conversions/text-search
     objects/publications/subscriptions/large objects/security labels, and
     unexpected event triggers.
  6. System-schema anti-pollution & in-place posture: audits ``pg_catalog``,
     ``information_schema``, ``pg_toast``, and ``pg_toast_temp_%`` against
     user objects AND in-place mutations preserving ``oid < 16384``.

Layer 2 — Three Unconditional SQL-Definition Invariants (``audit_sql_definition``):
  Applied to every live catalog SQL definition (``pg_proc.prosrc``,
  ``pg_get_functiondef`` for ``prosqlbody`` SQL-standard functions,
  ``pg_get_expr(proargdefaults, 0)``, ``pg_get_viewdef``, ``pg_get_ruledef``,
  ``pg_get_triggerdef``, ``pg_get_constraintdef``, ``pg_get_expr(adbin, ...)``,
  ``pg_get_indexdef``, ``pg_policy`` quals, partition & statistics expressions):
  - Invariant A: Unconditionally forbid every spatial/network/location
    identifier token (quoted, unquoted, ``U&"..."``, array ``_type``, NFKD /
    homoglyph / zero-width normalized), all PG18 spatial/network-only SQL
    operators, ``family(...)`` calls, and live-derived ``pg_catalog.pg_proc``
    spatial/network functions anywhere in any SQL definition. Only the 4 landed
    0127/0146 ``spine.eh_*`` functions are pinned by exact
    ``(schema, name, identity_args, prosecdef, sha256(prosrc))`` for ``box``.
  - Invariant B: Exact PG18 lexical literal decoding ONLY (``'...'``,
    byte-level ``<xe>`` ``E'...'``, ``U&'...' [UESCAPE ...]``, ``$tag$...$tag$``,
    ``X'...'``, ``B'...'``, newline continuations, bytea hex/octal, JSON
    ``\\uXXXX``, XML numeric entities) with NFKD / homoglyph / zero-width /
    camelCase normalization, unconditionally forbidding spatial/network/
    location/dynamic-SQL words. Intentionally performs ZERO Python SQL
    constant-folding emulation: dynamic SQL execution and dynamic type/routine/
    operator lookup are unconditionally prohibited fail-closed by Invariant C.
    Only 0106 ``spine.forbid_notice_content_change_after_approval`` is pinned
    by exact ``(schema, name, identity_args, prosecdef, sha256(prosrc))`` for
    ``path``.
  - Invariant C: Unconditionally forbid fail-closed dynamic SQL / out-of-band
    execution / dynamic type-or-routine resolution (``EXECUTE``, ``PREPARE``,
    ``DEALLOCATE``, anonymous ``DO``, ``COPY``, ``dblink*``, ``*_to_xml*``,
    ``lo_*``, ``pg_read_file``, ``pg_read_binary_file``, ``pg_ls_dir``,
    ``pg_stat_file``, ``pg_execute_server_program``, ``regtype*``/
    ``to_regtype``/``to_regtypemod``/``regproc*``/``regprocedure*``/
    ``regoper*``/``regoperator*`` including ``in``/``out``/``recv``/``send``,
    ``pg_input_is_valid``/``pg_input_error_info``, ``set_config``, ``DISCARD``,
    ``RESET``, ``SET ROLE``, ``SET SESSION AUTHORIZATION``, library preload
    GUCs, and unsafe ``search_path`` mutations parsed with PG18
    ``SplitIdentifierString()`` double-quote-only semantics). Only 0135
    ``spine.harden_graph_ri`` is pinned by exact
    ``(schema, name, identity_args, prosecdef, sha256(prosrc))`` for ``execute``.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``, RFC 5737
TEST-NET ``192.0.2.x`` / ``203.0.113.x``).
"""
from __future__ import annotations

from dataclasses import dataclass
import functools
import hashlib
import html
import pathlib
import re
import sys
import tempfile
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO / "db" / "migrations"


# ── Layer 1 Structural Catalog Allowlists & Forbidden Sets ───────────────────

ALLOWED_EXTENSIONS = frozenset({"plpgsql", "pgcrypto"})
ALLOWED_USER_LANGUAGES = frozenset({"sql", "plpgsql"})
ALLOWED_SYSTEM_LANGUAGES = frozenset({"internal", "c", "sql", "plpgsql"})
ALLOWED_SEARCH_PATH_SCHEMAS = frozenset({
    "pg_catalog",
    "pg_temp",
    "spine",
    "console",
    "graph",
    "intake_meta",
    "public",
})
ALLOWED_EVENT_TRIGGERS = frozenset({
    ("graph_ri_stays_always", "ddl_command_end", "spine", "harden_graph_ri_on_ddl"),
})
ALLOWED_INFORMATION_SCHEMA_TABLES: dict[str, frozenset[str]] = {
    "sql_features": frozenset({
        "feature_id",
        "feature_name",
        "sub_feature_id",
        "sub_feature_name",
        "is_supported",
        "is_verified_by",
        "comments",
    }),
    "sql_implementation_info": frozenset({
        "implementation_info_id",
        "implementation_info_name",
        "integer_value",
        "character_value",
        "comments",
    }),
    "sql_parts": frozenset({
        "feature_id",
        "feature_name",
        "is_supported",
        "is_verified_by",
        "comments",
    }),
    "sql_sizing": frozenset({
        "sizing_id",
        "sizing_name",
        "supported_value",
        "comments",
    }),
}

# Exact PG18 shipped pgcrypto C functions (`contrib/pgcrypto/pgcrypto--1.3.sql` +
# PG18 `pgcrypto--1.3--1.4.sql`). Keyed by `(nspname, proname, identity_args, prosrc)`.
# Never short-circuit Section 11 checks on pgcrypto functions: every pgcrypto entry
# must still pass prokind=='f', prosecdef==False, proargdefaults IS NULL,
# proconfig IS NULL, clean proargnames, and clean return/arg types.
ALLOWED_PGCRYPTO_FUNCTIONS: frozenset[tuple[str, str, str, str]] = frozenset({
    ("public", "armor", "bytea", "pg_armor"),
    ("public", "armor", "bytea, text[], text[]", "pg_armor"),
    ("public", "crypt", "text, text", "pg_crypt"),
    ("public", "dearmor", "text", "pg_dearmor"),
    ("public", "decrypt", "bytea, bytea, text", "pg_decrypt"),
    ("public", "decrypt_iv", "bytea, bytea, bytea, text", "pg_decrypt_iv"),
    ("public", "digest", "bytea, text", "pg_digest"),
    ("public", "digest", "text, text", "pg_digest"),
    ("public", "encrypt", "bytea, bytea, text", "pg_encrypt"),
    ("public", "encrypt_iv", "bytea, bytea, bytea, text", "pg_encrypt_iv"),
    ("public", "fips_mode", "", "pg_check_fipsmode"),
    ("public", "gen_random_bytes", "integer", "pg_random_bytes"),
    ("public", "gen_random_uuid", "", "pg_random_uuid"),
    ("public", "gen_salt", "text", "pg_gen_salt"),
    ("public", "gen_salt", "text, integer", "pg_gen_salt_rounds"),
    ("public", "hmac", "bytea, bytea, text", "pg_hmac"),
    ("public", "hmac", "text, text, text", "pg_hmac"),
    ("public", "pgp_armor_headers", "text, OUT key text, OUT value text", "pgp_armor_headers"),
    ("public", "pgp_key_id", "bytea", "pgp_key_id_w"),
    ("public", "pgp_pub_decrypt", "bytea, bytea", "pgp_pub_decrypt_text"),
    ("public", "pgp_pub_decrypt", "bytea, bytea, text", "pgp_pub_decrypt_text"),
    ("public", "pgp_pub_decrypt", "bytea, bytea, text, text", "pgp_pub_decrypt_text"),
    ("public", "pgp_pub_decrypt_bytea", "bytea, bytea", "pgp_pub_decrypt_bytea"),
    ("public", "pgp_pub_decrypt_bytea", "bytea, bytea, text", "pgp_pub_decrypt_bytea"),
    ("public", "pgp_pub_decrypt_bytea", "bytea, bytea, text, text", "pgp_pub_decrypt_bytea"),
    ("public", "pgp_pub_encrypt", "text, bytea", "pgp_pub_encrypt_text"),
    ("public", "pgp_pub_encrypt", "text, bytea, text", "pgp_pub_encrypt_text"),
    ("public", "pgp_pub_encrypt_bytea", "bytea, bytea", "pgp_pub_encrypt_bytea"),
    ("public", "pgp_pub_encrypt_bytea", "bytea, bytea, text", "pgp_pub_encrypt_bytea"),
    ("public", "pgp_sym_decrypt", "bytea, text", "pgp_sym_decrypt_text"),
    ("public", "pgp_sym_decrypt", "bytea, text, text", "pgp_sym_decrypt_text"),
    ("public", "pgp_sym_decrypt_bytea", "bytea, text", "pgp_sym_decrypt_bytea"),
    ("public", "pgp_sym_decrypt_bytea", "bytea, text, text", "pgp_sym_decrypt_bytea"),
    ("public", "pgp_sym_encrypt", "text, text", "pgp_sym_encrypt_text"),
    ("public", "pgp_sym_encrypt", "text, text, text", "pgp_sym_encrypt_text"),
    ("public", "pgp_sym_encrypt_bytea", "bytea, text", "pgp_sym_encrypt_bytea"),
    ("public", "pgp_sym_encrypt_bytea", "bytea, text, text", "pgp_sym_encrypt_bytea"),
})

# Exact PG18 initdb-installed plpgsql extension C handlers in pg_catalog
# (oid < 16384, owned by pg_extension.extname = 'plpgsql', probin = '$libdir/plpgsql').
ALLOWED_PLPGSQL_PG_CATALOG_FUNCTIONS: frozenset[tuple[str, str]] = frozenset({
    ("plpgsql_call_handler", "plpgsql_call_handler"),
    ("plpgsql_inline_handler", "plpgsql_inline_handler"),
    ("plpgsql_validator", "plpgsql_validator"),
})

# Exact PG18 initdb-installed Snowball stemmer C handlers in pg_catalog
# (oid < 16384, probin = '$libdir/dict_snowball').
ALLOWED_SNOWBALL_PG_CATALOG_FUNCTIONS: frozenset[tuple[str, str]] = frozenset({
    ("dsnowball_init", "dsnowball_init"),
    ("dsnowball_lexize", "dsnowball_lexize"),
})

# Exact closed set of 84 PG18 initdb-installed encoding conversion C handlers in
# pg_catalog (oid < 16384, referenced by pg_catalog.pg_conversion.conproc),
# pinned by (proname, prosrc, probin) ([P1-1]).
ALLOWED_PG_CONVERSION_HANDLERS: frozenset[tuple[str, str, str]] = frozenset({
    ('big5_to_euc_tw', 'big5_to_euc_tw', '$libdir/euc_tw_and_big5'),
    ('big5_to_mic', 'big5_to_mic', '$libdir/euc_tw_and_big5'),
    ('big5_to_utf8', 'big5_to_utf8', '$libdir/utf8_and_big5'),
    ('euc_cn_to_mic', 'euc_cn_to_mic', '$libdir/euc_cn_and_mic'),
    ('euc_cn_to_utf8', 'euc_cn_to_utf8', '$libdir/utf8_and_euc_cn'),
    ('euc_jis_2004_to_shift_jis_2004', 'euc_jis_2004_to_shift_jis_2004', '$libdir/euc2004_sjis2004'),
    ('euc_jis_2004_to_utf8', 'euc_jis_2004_to_utf8', '$libdir/utf8_and_euc2004'),
    ('euc_jp_to_mic', 'euc_jp_to_mic', '$libdir/euc_jp_and_sjis'),
    ('euc_jp_to_sjis', 'euc_jp_to_sjis', '$libdir/euc_jp_and_sjis'),
    ('euc_jp_to_utf8', 'euc_jp_to_utf8', '$libdir/utf8_and_euc_jp'),
    ('euc_kr_to_mic', 'euc_kr_to_mic', '$libdir/euc_kr_and_mic'),
    ('euc_kr_to_utf8', 'euc_kr_to_utf8', '$libdir/utf8_and_euc_kr'),
    ('euc_tw_to_big5', 'euc_tw_to_big5', '$libdir/euc_tw_and_big5'),
    ('euc_tw_to_mic', 'euc_tw_to_mic', '$libdir/euc_tw_and_big5'),
    ('euc_tw_to_utf8', 'euc_tw_to_utf8', '$libdir/utf8_and_euc_tw'),
    ('gb18030_to_utf8', 'gb18030_to_utf8', '$libdir/utf8_and_gb18030'),
    ('gbk_to_utf8', 'gbk_to_utf8', '$libdir/utf8_and_gbk'),
    ('iso8859_1_to_utf8', 'iso8859_1_to_utf8', '$libdir/utf8_and_iso8859_1'),
    ('iso8859_to_utf8', 'iso8859_to_utf8', '$libdir/utf8_and_iso8859'),
    ('iso_to_koi8r', 'iso_to_koi8r', '$libdir/cyrillic_and_mic'),
    ('iso_to_mic', 'iso_to_mic', '$libdir/cyrillic_and_mic'),
    ('iso_to_win1251', 'iso_to_win1251', '$libdir/cyrillic_and_mic'),
    ('iso_to_win866', 'iso_to_win866', '$libdir/cyrillic_and_mic'),
    ('johab_to_utf8', 'johab_to_utf8', '$libdir/utf8_and_johab'),
    ('koi8r_to_iso', 'koi8r_to_iso', '$libdir/cyrillic_and_mic'),
    ('koi8r_to_mic', 'koi8r_to_mic', '$libdir/cyrillic_and_mic'),
    ('koi8r_to_utf8', 'koi8r_to_utf8', '$libdir/utf8_and_cyrillic'),
    ('koi8r_to_win1251', 'koi8r_to_win1251', '$libdir/cyrillic_and_mic'),
    ('koi8r_to_win866', 'koi8r_to_win866', '$libdir/cyrillic_and_mic'),
    ('koi8u_to_utf8', 'koi8u_to_utf8', '$libdir/utf8_and_cyrillic'),
    ('latin1_to_mic', 'latin1_to_mic', '$libdir/latin_and_mic'),
    ('latin2_to_mic', 'latin2_to_mic', '$libdir/latin2_and_win1250'),
    ('latin2_to_win1250', 'latin2_to_win1250', '$libdir/latin2_and_win1250'),
    ('latin3_to_mic', 'latin3_to_mic', '$libdir/latin_and_mic'),
    ('latin4_to_mic', 'latin4_to_mic', '$libdir/latin_and_mic'),
    ('mic_to_big5', 'mic_to_big5', '$libdir/euc_tw_and_big5'),
    ('mic_to_euc_cn', 'mic_to_euc_cn', '$libdir/euc_cn_and_mic'),
    ('mic_to_euc_jp', 'mic_to_euc_jp', '$libdir/euc_jp_and_sjis'),
    ('mic_to_euc_kr', 'mic_to_euc_kr', '$libdir/euc_kr_and_mic'),
    ('mic_to_euc_tw', 'mic_to_euc_tw', '$libdir/euc_tw_and_big5'),
    ('mic_to_iso', 'mic_to_iso', '$libdir/cyrillic_and_mic'),
    ('mic_to_koi8r', 'mic_to_koi8r', '$libdir/cyrillic_and_mic'),
    ('mic_to_latin1', 'mic_to_latin1', '$libdir/latin_and_mic'),
    ('mic_to_latin2', 'mic_to_latin2', '$libdir/latin2_and_win1250'),
    ('mic_to_latin3', 'mic_to_latin3', '$libdir/latin_and_mic'),
    ('mic_to_latin4', 'mic_to_latin4', '$libdir/latin_and_mic'),
    ('mic_to_sjis', 'mic_to_sjis', '$libdir/euc_jp_and_sjis'),
    ('mic_to_win1250', 'mic_to_win1250', '$libdir/latin2_and_win1250'),
    ('mic_to_win1251', 'mic_to_win1251', '$libdir/cyrillic_and_mic'),
    ('mic_to_win866', 'mic_to_win866', '$libdir/cyrillic_and_mic'),
    ('shift_jis_2004_to_euc_jis_2004', 'shift_jis_2004_to_euc_jis_2004', '$libdir/euc2004_sjis2004'),
    ('shift_jis_2004_to_utf8', 'shift_jis_2004_to_utf8', '$libdir/utf8_and_sjis2004'),
    ('sjis_to_euc_jp', 'sjis_to_euc_jp', '$libdir/euc_jp_and_sjis'),
    ('sjis_to_mic', 'sjis_to_mic', '$libdir/euc_jp_and_sjis'),
    ('sjis_to_utf8', 'sjis_to_utf8', '$libdir/utf8_and_sjis'),
    ('uhc_to_utf8', 'uhc_to_utf8', '$libdir/utf8_and_uhc'),
    ('utf8_to_big5', 'utf8_to_big5', '$libdir/utf8_and_big5'),
    ('utf8_to_euc_cn', 'utf8_to_euc_cn', '$libdir/utf8_and_euc_cn'),
    ('utf8_to_euc_jis_2004', 'utf8_to_euc_jis_2004', '$libdir/utf8_and_euc2004'),
    ('utf8_to_euc_jp', 'utf8_to_euc_jp', '$libdir/utf8_and_euc_jp'),
    ('utf8_to_euc_kr', 'utf8_to_euc_kr', '$libdir/utf8_and_euc_kr'),
    ('utf8_to_euc_tw', 'utf8_to_euc_tw', '$libdir/utf8_and_euc_tw'),
    ('utf8_to_gb18030', 'utf8_to_gb18030', '$libdir/utf8_and_gb18030'),
    ('utf8_to_gbk', 'utf8_to_gbk', '$libdir/utf8_and_gbk'),
    ('utf8_to_iso8859', 'utf8_to_iso8859', '$libdir/utf8_and_iso8859'),
    ('utf8_to_iso8859_1', 'utf8_to_iso8859_1', '$libdir/utf8_and_iso8859_1'),
    ('utf8_to_johab', 'utf8_to_johab', '$libdir/utf8_and_johab'),
    ('utf8_to_koi8r', 'utf8_to_koi8r', '$libdir/utf8_and_cyrillic'),
    ('utf8_to_koi8u', 'utf8_to_koi8u', '$libdir/utf8_and_cyrillic'),
    ('utf8_to_shift_jis_2004', 'utf8_to_shift_jis_2004', '$libdir/utf8_and_sjis2004'),
    ('utf8_to_sjis', 'utf8_to_sjis', '$libdir/utf8_and_sjis'),
    ('utf8_to_uhc', 'utf8_to_uhc', '$libdir/utf8_and_uhc'),
    ('utf8_to_win', 'utf8_to_win', '$libdir/utf8_and_win'),
    ('win1250_to_latin2', 'win1250_to_latin2', '$libdir/latin2_and_win1250'),
    ('win1250_to_mic', 'win1250_to_mic', '$libdir/latin2_and_win1250'),
    ('win1251_to_iso', 'win1251_to_iso', '$libdir/cyrillic_and_mic'),
    ('win1251_to_koi8r', 'win1251_to_koi8r', '$libdir/cyrillic_and_mic'),
    ('win1251_to_mic', 'win1251_to_mic', '$libdir/cyrillic_and_mic'),
    ('win1251_to_win866', 'win1251_to_win866', '$libdir/cyrillic_and_mic'),
    ('win866_to_iso', 'win866_to_iso', '$libdir/cyrillic_and_mic'),
    ('win866_to_koi8r', 'win866_to_koi8r', '$libdir/cyrillic_and_mic'),
    ('win866_to_mic', 'win866_to_mic', '$libdir/cyrillic_and_mic'),
    ('win866_to_win1251', 'win866_to_win1251', '$libdir/cyrillic_and_mic'),
    ('win_to_utf8', 'win_to_utf8', '$libdir/utf8_and_win'),
})

# Exact 5 stock PG18 pg_catalog oid < 16384 pronames that legitimately have
# BOTH spatial/network AND non-spatial overloads, their exact 7 spatial rows
# `(proname, prokind, lanname, prosrc, arg_typnames)`, and the exact stock
# non-spatial 1-arg blocker overloads required to prevent untyped (`unknown`)
# string literals from resolving to any spatial/network overload ([P0-1]).
ALLOWED_STOCK_MIXED_SPATIAL_PRONAMES: frozenset[str] = frozenset({
    "length",
    "max",
    "min",
    "text",
    "trunc",
})

ALLOWED_STOCK_MIXED_SPATIAL_ROWS: frozenset[
    tuple[str, str, str, str, tuple[str, ...]]
] = frozenset({
    ("length", "f", "internal", "lseg_length", ("lseg",)),
    ("length", "f", "internal", "path_length", ("path",)),
    ("max", "a", "internal", "aggregate_dummy", ("inet",)),
    ("min", "a", "internal", "aggregate_dummy", ("inet",)),
    ("text", "f", "internal", "network_show", ("inet",)),
    ("trunc", "f", "internal", "macaddr8_trunc", ("macaddr8",)),
    ("trunc", "f", "internal", "macaddr_trunc", ("macaddr",)),
})

# Exact stock PG18 non-spatial 1-arg blocker overloads required whenever any
# spatial overload exists under one of ALLOWED_STOCK_MIXED_SPATIAL_PRONAMES.
# Tuple shape: `(prokind, lanname, prosrc_or_None_for_sql, arg_typnames)`.
# Pruning these non-spatial blockers (even while keeping a 2-arg overload like
# `length(bytea, name)`) would let PostgreSQL's `func_select_candidate()`
# resolve an `unknown` string literal directly to the remaining 1-arg spatial
# overload (`length(path)`, `text(inet)`, `min(inet)`, `max(inet)`,
# `trunc(macaddr)`).
REQUIRED_STOCK_MIXED_NONSPATIAL_BLOCKERS: dict[
    str, tuple[tuple[str, str, str | None, tuple[str, ...]], ...]
] = {
    "length": (
        ("f", "internal", "textlen", ("text",)),
        ("f", "internal", "bpcharlen", ("bpchar",)),
        ("f", "internal", "byteaoctetlen", ("bytea",)),
        ("f", "internal", "bitlength", ("bit",)),
        ("f", "internal", "tsvector_length", ("tsvector",)),
    ),
    "max": (
        ("a", "internal", "aggregate_dummy", ("text",)),
    ),
    "min": (
        ("a", "internal", "aggregate_dummy", ("text",)),
    ),
    "text": (
        ("f", "internal", "booltext", ("bool",)),
        ("f", "internal", "rtrim1", ("bpchar",)),
        ("f", "internal", "char_text", ("char",)),
        ("f", "internal", "name_text", ("name",)),
    ),
    "trunc": (
        ("f", "internal", "dtrunc", ("float8",)),
        ("f", "sql", None, ("numeric",)),
    ),
}

# Exact stock PG18 pg_catalog oid < 16384 LANGUAGE internal (proname, prosrc)
# entries whose built-in names legitimately contain location/address/network
# words (including non-touching GiST/SP-GiST/SortSupport hooks pinned by exact
# `(proname, prosrc)` rather than prefix or name-only exemptions [P2-1]).
ALLOWED_PG_CATALOG_LOC_PRONAMES: frozenset[tuple[str, str]] = frozenset({
    ("pg_tablespace_location", "pg_tablespace_location"),
    ("pg_get_object_address", "pg_get_object_address"),
    ("pg_identify_object_as_address", "pg_identify_object_as_address"),
    ("pg_stat_get_backend_client_addr", "pg_stat_get_backend_client_addr"),
    ("pg_stat_get_backend_client_port", "pg_stat_get_backend_client_port"),
    ("inet_client_addr", "inet_client_addr"),
    ("inet_client_port", "inet_client_port"),
    ("inet_server_addr", "inet_server_addr"),
    ("inet_server_port", "inet_server_port"),
    ("inet_gist_consistent", "inet_gist_consistent"),
    ("inet_gist_union", "inet_gist_union"),
    ("inet_gist_compress", "inet_gist_compress"),
    ("inet_gist_fetch", "inet_gist_fetch"),
    ("inet_gist_penalty", "inet_gist_penalty"),
    ("inet_gist_picksplit", "inet_gist_picksplit"),
    ("inet_gist_same", "inet_gist_same"),
    ("inet_spg_config", "inet_spg_config"),
    ("inet_spg_choose", "inet_spg_choose"),
    ("inet_spg_picksplit", "inet_spg_picksplit"),
    ("inet_spg_inner_consistent", "inet_spg_inner_consistent"),
    ("inet_spg_leaf_consistent", "inet_spg_leaf_consistent"),
    ("macaddr_sortsupport", "macaddr_sortsupport"),
    ("brin_minmax_multi_distance_macaddr", "brin_minmax_multi_distance_macaddr"),
    ("brin_minmax_multi_distance_macaddr8", "brin_minmax_multi_distance_macaddr8"),
    ("brin_minmax_multi_distance_inet", "brin_minmax_multi_distance_inet"),
})

# Exact stock PG18 pg_catalog oid < 16384 (proname, prosrc, argname) entries
# whose built-in OUT parameter names legitimately contain address/client_* words.
ALLOWED_PG_CATALOG_LOC_PROARGNAMES: frozenset[tuple[str, str, str]] = frozenset({
    ("pg_stat_get_activity", "pg_stat_get_activity", "client_addr"),
    ("pg_stat_get_activity", "pg_stat_get_activity", "client_hostname"),
    ("pg_stat_get_activity", "pg_stat_get_activity", "client_port"),
    ("pg_stat_get_wal_senders", "pg_stat_get_wal_senders", "client_addr"),
    ("pg_stat_get_wal_senders", "pg_stat_get_wal_senders", "client_hostname"),
    ("pg_stat_get_wal_senders", "pg_stat_get_wal_senders", "client_port"),
    ("pg_hba_file_rules", "pg_hba_file_rules", "address"),
    ("pg_event_trigger_dropped_objects", "pg_event_trigger_dropped_objects", "address_names"),
    ("pg_event_trigger_dropped_objects", "pg_event_trigger_dropped_objects", "address_args"),
})

# Exact closed set of 50 PG18 initdb-installed LANGUAGE sql functions in pg_catalog
# (oid < 16384), keyed by (proname, pg_get_function_arguments(oid)).
ALLOWED_PG_CATALOG_SQL_FUNCTIONS: frozenset[tuple[str, str]] = frozenset({
    ("age", "timestamp with time zone"),
    ("age", "timestamp without time zone"),
    ("anytextcat", "anynonarray, text"),
    ("bit_length", "bytea"),
    ("bit_length", "text"),
    ("bit_length", "bit"),
    ("col_description", "oid, integer"),
    ("date_part", "text, date"),
    ("int8pl_inet", "bigint, inet"),
    ("integer_pl_date", "integer, date"),
    ("interval_pl_date", "interval, date"),
    ("interval_pl_time", "interval, time without time zone"),
    ("interval_pl_timestamp", "interval, timestamp without time zone"),
    ("interval_pl_timestamptz", "interval, timestamp with time zone"),
    ("interval_pl_timetz", "interval, time with time zone"),
    ("log", "numeric"),
    ("log10", "numeric"),
    ("lpad", "text, integer"),
    ("numeric_pl_pg_lsn", "numeric, pg_lsn"),
    ("obj_description", "oid, name"),
    ("obj_description", "oid"),
    ("overlaps", "timestamp with time zone, interval, timestamp with time zone, interval"),
    ("overlaps", "timestamp with time zone, timestamp with time zone, timestamp with time zone, interval"),
    ("overlaps", "timestamp with time zone, interval, timestamp with time zone, timestamp with time zone"),
    ("overlaps", "time without time zone, interval, time without time zone, interval"),
    ("overlaps", "time without time zone, time without time zone, time without time zone, interval"),
    ("overlaps", "time without time zone, interval, time without time zone, time without time zone"),
    ("overlaps", "timestamp without time zone, interval, timestamp without time zone, interval"),
    ("overlaps", "timestamp without time zone, timestamp without time zone, timestamp without time zone, interval"),
    ("overlaps", "timestamp without time zone, interval, timestamp without time zone, timestamp without time zone"),
    ("path_contain_pt", "path, point"),
    ("pg_relation_size", "regclass"),
    ("pg_sleep_for", "interval"),
    ("pg_sleep_until", "timestamp with time zone"),
    ("polygon", "circle"),
    ("quote_literal", "anyelement"),
    ("quote_nullable", "anyelement"),
    ("round", "numeric"),
    ("rpad", "text, integer"),
    ("shobj_description", "oid, name"),
    ("substring", "text, text, text"),
    ("textanycat", "text, anynonarray"),
    ("timedate_pl", "time without time zone, date"),
    ("timestamptz", "date, time without time zone"),
    ("timetzdate_pl", "time with time zone, date"),
    ("trunc", "numeric"),
    ("ts_debug", "config regconfig, document text, OUT alias text, OUT description text, OUT token text, OUT dictionaries regdictionary[], OUT dictionary regdictionary, OUT lexemes text[]"),
    ("ts_debug", "document text, OUT alias text, OUT description text, OUT token text, OUT dictionaries regdictionary[], OUT dictionary regdictionary, OUT lexemes text[]"),
    ("xpath", "text, xml"),
    ("xpath_exists", "text, xml"),
})

# Exact 3 stock PG18 pg_catalog LANGUAGE sql prosqlbody wrappers whose signatures
# legitimately name geometric/network base types. Only these exact Invariant A
# tokens are permitted when prosrc == '' and prosqlbody IS NOT NULL; any tamper
# (inet_client_addr, query_to_xml, set_config, AS $$...$$, etc.) fails closed!
PG_CATALOG_STOCK_SPATIAL_SQL_WRAPPERS: dict[tuple[str, str], frozenset[str]] = {
    ("int8pl_inet", "bigint, inet"): frozenset({"int8pl_inet", "inet"}),
    ("path_contain_pt", "path, point"): frozenset({"path_contain_pt", "path", "point", "on_ppath"}),
    ("polygon", "circle"): frozenset({"polygon", "circle"}),
}

# Built-in PG18 ISO SQL information_schema views whose standard view definitions
# legitimately contain exact privilege/trigger string literals (`EXECUTE`,
# `EXECUTE FUNCTION`, `EXECUTE PROCEDURE`). Any other string literal containing
# `execute` (e.g. `'EXECUTE SELECT 1'`) is STILL unconditionally rejected!
INFORMATION_SCHEMA_EXECUTE_LITERAL_VIEWS = frozenset({
    "parameters",
    "role_routine_grants",
    "routine_privileges",
    "routines",
    "triggers",
})

INFORMATION_SCHEMA_ALLOWED_EXECUTE_STRINGS = frozenset({
    "EXECUTE",
    "EXECUTE FUNCTION",
    "EXECUTE PROCEDURE",
    r".{35,} WHEN \((.+)\) EXECUTE FUNCTION",
})

# Exact ISO SQL default for PostgreSQL 18's built-in `information_schema.time_stamp` domain.
INFORMATION_SCHEMA_TIMESTAMP_DEFAULTS = frozenset({
    "CURRENT_TIMESTAMP(2)",
})

# Exact single exclusion for live dynamic pg_catalog.pg_proc derivation:
# `family(inet)` is the sole overload of `family` in PG18 pg_catalog, while
# `spine.taxonomy_leaves` (0005_releases.sql) has a benign `family` text column
# whose CHECK constraint references `family`. Because `family(inet)` can only
# consume an already-banned `inet` value (never construct one), excluding ONLY
# `family` from the dynamic pg_catalog.pg_proc set preserves 0 FPs.
DYNAMIC_PG_CATALOG_EXCLUDED = frozenset({"family"})
ALLOWED_DYNAMIC_EXCLUDED_ROWS: frozenset[
    tuple[str, str, str, str, tuple[str, ...]]
] = frozenset({
    ("family", "f", "internal", "network_family", ("inet",)),
})

# Exact ratchet of landed json/jsonb columns across migrations 0001..0172:
# 53 active base-table columns + 7 active view columns = 60 entries.
ALLOWED_JSON_COLUMNS: frozenset[tuple[str, str, str]] = frozenset({
    # Base tables (53)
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
    ("spine", "dual_control_requests", "action_payload"),          # 0157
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
    ("spine", "harm_risk_episodes", "metrics"),                      # 0172
    ("spine", "impact_deltas", "delta"),                           # 0007
    ("spine", "impact_snapshots", "inclusion_traces"),             # 0006
    ("spine", "impact_snapshots", "threshold_versions"),           # 0006
    ("spine", "intake_overflow", "payload"),                       # 0004
    ("spine", "legal_holds", "scope"),                             # 0007
    ("spine", "legal_holds", "two_person_review"),                 # 0007
    ("spine", "notices", "template_slots"),                        # 0103
    ("spine", "ontology_types", "meta"),                           # 0005
    ("spine", "operator_commands", "response_body"),               # 0165
    ("spine", "outbox", "claimed_epoch"),                          # 0002
    ("spine", "outbox", "payload_ref"),                            # 0002
    ("spine", "pipeline_claims", "claim"),                         # 0004
    ("spine", "provider_health", "outcomes"),                      # 0066
    ("spine", "reports", "provenance"),                            # 0004
    ("spine", "routing_records", "rule_path"),                     # 0004
    ("spine", "send_policy", "value"),                             # 0067
    ("spine", "staging_quarantine", "staging_row"),                # 0002
    # Views (7)
    ("console", "card_evidence", "claim"),                         # 0124
    ("graph", "edge_expansion", "rule"),                           # 0052
    ("graph", "edges", "attrs"),                                   # 0033
    ("graph", "edges", "provenance"),                              # 0033
    ("graph", "nodes", "attrs"),                                   # 0031
    ("graph", "nodes", "provenance"),                              # 0031
    ("graph", "releases", "compiled_from"),                        # 0039
})

FORBIDDEN_BASE_TYPES = frozenset({
    # PostgreSQL built-in geometric types
    "point",
    "line",
    "lseg",
    "box",
    "path",
    "polygon",
    "circle",
    # PostgreSQL built-in network address types
    "inet",
    "cidr",
    "macaddr",
    "macaddr8",
    # Spatial / GIS / earthdistance / PostGIS types
    "geometry",
    "geography",
    "box2d",
    "box3d",
    "spheroid",
    "cube",
    "earth",
    "topogeometry",
    "raster",
})

JSON_BASE_TYPES = frozenset({"json", "jsonb"})

# Layer 1 identifier audit (matched on normalized words & compounds after
# camelCase splitting, NFKD, homoglyph folding, and zero-width removal).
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
    "spatial",
    "coordinates",
    "whereabouts",
    "client_addr",
    "client_hostname",
    "inet_client_addr",
    "inet_server_addr",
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


# ── Layer 2 Unconditional Invariants A, B, C + Exact SHA-256 Legacy Pins ─────

INVARIANT_A_FORBIDDEN_EXACT = frozenset({
    # PG geometric & network types (leading `_` stripped before check)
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
    # PostGIS / earthdistance / cube / spatial types & extensions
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
    "pgrouting",
    "address_standardizer",
    "topogeometry",
    "raster",
    "ll_to_earth",
    "earth_distance",
    "earth_box",
    "gc_dist",
    "geo_distance",
    # PG geometric/network I/O, distance, containment, and stat backend functions
    # (static baseline; live PG18 audit ALSO dynamically bans EVERY pg_catalog.pg_proc
    # whose overloads all touch FORBIDDEN_BASE_TYPES!)
    "point_in",
    "point_out",
    "point_recv",
    "point_send",
    "point_add",
    "point_sub",
    "point_mul",
    "point_div",
    "point_distance",
    "point_horiz",
    "point_vert",
    "point_above",
    "point_below",
    "point_left",
    "point_right",
    "point_eq",
    "point_ne",
    "poly_in",
    "poly_out",
    "poly_recv",
    "poly_send",
    "poly_contain_pt",
    "poly_contained",
    "poly_contains",
    "poly_distance",
    "poly_npoints",
    "poly_center",
    "box_in",
    "box_out",
    "box_recv",
    "box_send",
    "box_area",
    "box_center",
    "box_diagonal",
    "box_distance",
    "box_intersect",
    "box_overlap",
    "box_contain",
    "box_contain_pt",
    "circle_in",
    "circle_out",
    "circle_recv",
    "circle_send",
    "circle_center",
    "circle_distance",
    "pt_contained_circle",
    "pt_contained_poly",
    "path_in",
    "path_out",
    "path_recv",
    "path_send",
    "path_npoints",
    "path_length",
    "path_distance",
    "path_inter",
    "lseg_in",
    "lseg_out",
    "lseg_recv",
    "lseg_send",
    "lseg_distance",
    "lseg_length",
    "lseg_center",
    "lseg_interpt",
    "lseg_intersect",
    "line_in",
    "line_out",
    "line_recv",
    "line_send",
    "line_distance",
    "line_interpt",
    "line_intersect",
    "dist_pp",
    "dist_pl",
    "dist_ps",
    "dist_pb",
    "dist_pc",
    "dist_ppoly",
    "dist_ppath",
    "dist_sl",
    "dist_sb",
    "dist_cpoly",
    "dist_polyp",
    "close_ps",
    "close_pl",
    "close_pb",
    "close_ls",
    "close_lseg",
    "close_sb",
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
    "inet_in",
    "inet_out",
    "inet_recv",
    "inet_send",
    "cidr_in",
    "cidr_out",
    "cidr_recv",
    "cidr_send",
    "macaddr_in",
    "macaddr_out",
    "macaddr_recv",
    "macaddr_send",
    "macaddr8_in",
    "macaddr8_out",
    "macaddr8_recv",
    "macaddr8_send",
    "inet_same_family",
    "inet_merge",
    "inetmi",
    "inetmi_int8",
    "inetpl",
    "network_eq",
    "network_ne",
    "network_lt",
    "network_le",
    "network_gt",
    "network_ge",
    "network_sub",
    "network_subeq",
    "network_sup",
    "network_supeq",
    "network_overlap",
    "network_show",
    "macaddr_trunc",
    "macaddr8_trunc",
    "pg_stat_get_activity",
    "pg_stat_get_wal_senders",
    "pg_stat_get_backend_client_addr",
    "pg_stat_get_backend_client_port",
    # PG network / client-IP catalog views, columns, and functions
    "client_addr",
    "client_hostname",
    "client_port",
    "inet_client_addr",
    "inet_client_port",
    "inet_server_addr",
    "inet_server_port",
    "host",
    "hostmask",
    "netmask",
    "network",
    "broadcast",
    "abbrev",
    "set_masklen",
    "masklen",
    "macaddr8_set7bit",
    "pg_stat_activity",
    "pg_stat_replication",
    "pg_stat_wal_receiver",
    "pg_stat_get_wal_receiver",
    "pg_stat_ssl",
    "pg_stat_get_ssl",
    "pg_stat_gssapi",
    "pg_stat_get_gssapi",
    "pg_hba_file_rules",
    "pg_ident_file_mappings",
    # Additional PG18 geometric & network builtins (0 hits in 0001..0156)
    "center",
    "slope",
    "hashinet",
    "hashmacaddr",
    "hashmacaddr8",
    "hashinetextended",
    "hashmacaddrextended",
    "hashmacaddr8extended",
    "macaddr_sortsupport",
    # Explicit location/geo/tracking identifiers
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
    "gist_point_",
    "gist_box_",
    "gist_poly_",
    "gist_circle_",
    "spg_box_quad_",
    "spg_poly_quad_",
    "spg_inet_",
    "inet_gist_",
)

# PG18 built-in spatial/network-only SQL operators ([P0-2], R2 [P1-5]).
# Unconditionally forbidden anywhere in any SQL definition (0 occurrences in 0001..0156).
INVARIANT_A_FORBIDDEN_OPS = frozenset({
    "<<=",
    ">>=",
    "<^",
    ">^",
    "?-",
    "?|",
    "?-|",
    "?||",
    "?#",
    "@-@",
    "@@",
    "##",
    "<<|",
    "|>>",
    "&<",
    "&>",
    "&<|",
    "|&>",
    "<->",
    "~=",
})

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
    "pg_stat_get_ssl",
    "pg_stat_gssapi",
    "pg_stat_get_gssapi",
    "pg_stat_get_activity",
    "pg_stat_get_wal_senders",
    "pg_stat_get_backend_client_addr",
    "pg_stat_get_backend_client_port",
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
    "lo_get",
    "lo_put",
    "lo_from_bytea",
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
    "set_config",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_",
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
    "gist_point_",
    "gist_box_",
    "gist_poly_",
    "gist_circle_",
    "spg_box_quad_",
    "spg_poly_quad_",
    "spg_inet_",
    "inet_gist_",
    "pg_ls_",
)

INVARIANT_C_FORBIDDEN_KEYWORDS = frozenset({
    "execute",
    "prepare",
    "deallocate",
    "copy",
    "dblink",
    "dblink_exec",
    "dblink_connect",
    "dblink_connect_u",
    "dblink_send_query",
    "dblink_open",
    "query_to_xml",
    "query_to_xml_and_xmlschema",
    "query_to_xmlschema",
    "table_to_xml",
    "table_to_xml_and_xmlschema",
    "table_to_xmlschema",
    "database_to_xml",
    "database_to_xml_and_xmlschema",
    "database_to_xmlschema",
    "schema_to_xml",
    "schema_to_xml_and_xmlschema",
    "schema_to_xmlschema",
    "cursor_to_xml",
    "cursor_to_xmlschema",
    "lo_import",
    "lo_export",
    "lo_get",
    "lo_put",
    "lo_from_bytea",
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
    "pg_ls_",
    "pg_stat_file",
    "pg_execute_server_program",
    "regtype",
    "to_regtype",
    "to_regtypemod",
    "regtypein",
    "regtypeout",
    "regtyperecv",
    "regtypesend",
    "regproc",
    "to_regproc",
    "regprocin",
    "regprocout",
    "regprocrecv",
    "regprocsend",
    "regprocedure",
    "to_regprocedure",
    "regprocedurein",
    "regprocedureout",
    "regprocedurerecv",
    "regproceduresend",
    "regoper",
    "to_regoper",
    "regoperin",
    "regoperout",
    "regoperrecv",
    "regopersend",
    "regoperator",
    "to_regoperator",
    "regoperatorin",
    "regoperatorout",
    "regoperatorrecv",
    "regoperatorsend",
    "pg_input_is_valid",
    "pg_input_error_info",
    "set_config",
    "discard",
    "standard_conforming_strings",
    "session_authorization",
    "dynamic_library_path",
    "local_preload_libraries",
    "session_preload_libraries",
    "shared_preload_libraries",
})

INVARIANT_C_FORBIDDEN_PREFIXES = ("lo_", "pg_ls_")

FORBIDDEN_GUC_NAMES = frozenset({
    "standard_conforming_strings",
    "dynamic_library_path",
    "local_preload_libraries",
    "session_preload_libraries",
    "shared_preload_libraries",
    "role",
    "session_authorization",
})

# PG18 internal C symbols (`pg_proc.prosrc` for `LANGUAGE internal` in `pg_catalog`,
# `oid < 16384`) backing Invariant A/C banned dynamic-SQL, filesystem, large-object,
# GUC-mutation, dynamic-type/routine/operator, client-IP/stat, and geometric/network
# I/O routines. Any `pg_catalog` `LANGUAGE internal` function exposing one of these
# C symbols under a non-Layer-2-banned `proname` (via `ALTER FUNCTION ... RENAME TO`
# or `CREATE OR REPLACE FUNCTION ... LANGUAGE internal AS '<symbol>'`) fails closed!
FORBIDDEN_PG_CATALOG_INTERNAL_PROSRC_EXACT = frozenset({
    "set_config_by_name",
    "pg_input_is_valid",
    "pg_input_error_info",
    "to_regtype",
    "to_regtypemod",
    "regtypein",
    "regtypeout",
    "regtyperecv",
    "regtypesend",
    "to_regproc",
    "regprocin",
    "regprocout",
    "regprocrecv",
    "regprocsend",
    "to_regprocedure",
    "regprocedurein",
    "regprocedureout",
    "regprocedurerecv",
    "regproceduresend",
    "to_regoper",
    "regoperin",
    "regoperout",
    "regoperrecv",
    "regopersend",
    "to_regoperator",
    "regoperatorin",
    "regoperatorout",
    "regoperatorrecv",
    "regoperatorsend",
    "be_loread",
    "be_lowrite",
    "pg_stat_get_activity",
    "pg_stat_get_wal_senders",
    "pg_stat_get_wal_receiver",
    "pg_hba_file_rules",
    "pg_ident_file_mappings",
    "pg_stat_get_ssl",
    "pg_stat_get_gssapi",
    # Geometric / network type I/O C symbols
    "point_in", "point_out", "point_recv", "point_send",
    "poly_in", "poly_out", "poly_recv", "poly_send",
    "box_in", "box_out", "box_recv", "box_send",
    "circle_in", "circle_out", "circle_recv", "circle_send",
    "path_in", "path_out", "path_recv", "path_send",
    "lseg_in", "lseg_out", "lseg_recv", "lseg_send",
    "line_in", "line_out", "line_recv", "line_send",
    "inet_in", "inet_out", "inet_recv", "inet_send",
    "cidr_in", "cidr_out", "cidr_recv", "cidr_send",
    "macaddr_in", "macaddr_out", "macaddr_recv", "macaddr_send",
    "macaddr8_in", "macaddr8_out", "macaddr8_recv", "macaddr8_send",
})

FORBIDDEN_PG_CATALOG_INTERNAL_PROSRC_PREFIXES = (
    "query_to_xml",
    "table_to_xml",
    "database_to_xml",
    "schema_to_xml",
    "cursor_to_xml",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_",
    "pg_stat_file",
    "be_lo_",
    "lo_",
    "inet_client_",
    "inet_server_",
    "pg_stat_get_backend_client_",
)


def _is_forbidden_internal_prosrc(prosrc: str) -> bool:
    """True when ``prosrc`` matches a forbidden PG18 internal C symbol."""
    sym = prosrc.strip()
    if not sym:
        return False
    return sym in FORBIDDEN_PG_CATALOG_INTERNAL_PROSRC_EXACT or any(
        sym.startswith(pfx) for pfx in FORBIDDEN_PG_CATALOG_INTERNAL_PROSRC_PREFIXES
    )


def _is_static_layer2_banned_name(proname: str) -> bool:
    """True when ``proname`` is ALREADY unconditionally blocked by static
    Layer 2 Invariant A or Invariant C rules."""
    stripped = normalize_ident(proname).lstrip("_")
    if stripped in INVARIANT_A_FORBIDDEN_EXACT or stripped in INVARIANT_C_FORBIDDEN_KEYWORDS:
        return True
    if any(stripped.startswith(pfx) for pfx in INVARIANT_A_FORBIDDEN_PREFIXES):
        return True
    if any(stripped.startswith(pfx) for pfx in INVARIANT_C_FORBIDDEN_PREFIXES):
        return True
    return bool(find_forbidden_location_identifier(proname))

# Exact SHA-256 legacy pins:
# Key = (nspname, proname, pg_get_function_identity_arguments(oid), prosecdef, sha256(prosrc))
# Value = frozenset of the SINGLE legacy token permitted ONLY for that exact byte-pinned body
# AND exact security-invoker (`prosecdef=False`) privilege posture.
LEGACY_INVARIANT_A_PINS: dict[tuple[str, str, str, bool, str], frozenset[str]] = {
    (
        "spine",
        "eh_attempt_guard",
        "",
        False,
        "a2faa2847211b673899817d2d34292c3929eaed579c0d9a87e85c836768e7fe3",
    ): frozenset({"box"}),
    (
        "spine",
        "eh_episode_guard",
        "",
        False,
        "b192ea6bad56584394e4bf84c639b4abea32e25e45c52999f454695cf9d72516",
    ): frozenset({"box"}),
    (
        "spine",
        "eh_episode_mirrors",
        "",
        False,
        "e255afd6a297266551d4ef0c8aa1173b2658d533a744b0cb7493d82255057d4e",
    ): frozenset({"box"}),
    (
        "spine",
        "eh_existing_fact_mirror",
        "",
        False,
        "deb2325a40fe76bd99cbdf39bdbb489274cfb32e0836908b2e1b6ac55b82e2ed",
    ): frozenset({"box"}),
}

LEGACY_INVARIANT_B_PINS: dict[tuple[str, str, str, bool, str], frozenset[str]] = {
    (
        "spine",
        "forbid_notice_content_change_after_approval",
        "",
        False,
        "44ea777e6e1e7b930700ee4cee125be589eb915ee0ca3b347758c7143797e777",
    ): frozenset({"path"}),
}

LEGACY_INVARIANT_C_PINS: dict[tuple[str, str, str, bool, str], frozenset[str]] = {
    (
        "spine",
        "harden_graph_ri",
        "",
        False,
        "27cc28afa28b5a97b831e2da8d50077bc693c227ea67967330c6ab5c003d0653",
    ): frozenset({"execute"}),
}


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
    "\u04c0": "l", "\u04cf": "l",  # Cyrillic palochka Ӏ / ӏ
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
    "\u03f2": "c", "\u03f9": "C",  # Greek lunate sigma ϲ / Ϲ
    # Armenian & Latin script lookalikes
    "\u0585": "o", "\u0555": "O",  # Armenian օ / Օ
    "\u0261": "g",                 # Latin script ɡ
    "\u0131": "i",                 # Latin dotless ı
    # All Unicode Latin small capitals (ᴀ..ᴢ; Unicode unifies small-cap X with x)
    "\u1d00": "a", "\u0299": "b", "\u1d04": "c", "\u1d05": "d", "\u1d07": "e",
    "\ua730": "f", "\u0262": "g", "\u029c": "h", "\u026a": "i", "\u1d0a": "j",
    "\u1d0b": "k", "\u029f": "l", "\u1d0d": "m", "\u0274": "n", "\u1d0f": "o",
    "\u1d18": "p", "\ua7af": "q", "\u0280": "r", "\ua731": "s", "\u1d1b": "t",
    "\u1d1c": "u", "\u1d20": "v", "\u1d21": "w", "\u028f": "y", "\u1d22": "z",
    # Common dashes / underscores
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-",
    "\u2212": "-",
})

_CAMEL_1 = re.compile(r"([a-z0-9])([A-Z])")
_CAMEL_2 = re.compile(r"([A-Z]+)([A-Z][a-z])")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")
_ASCII_DIGITS_RE = re.compile(r"[0-9]+")


def _kept(fn):
    """The findings of a function of ONE text, kept by that text: the live
    audits below read one catalogue 137 times, and between two of them only
    the planted DDL differs. Every audit still runs all its queries and gives
    its whole verdict. `audit_sql_definition` is not kept: its answer also
    hangs on the names the live catalogue forbids. Each caller gets its own
    list."""
    kept = functools.lru_cache(maxsize=None)(lambda text: tuple(fn(text)))
    return functools.wraps(fn)(lambda text: list(kept(text)))


def normalize_text(text: str) -> str:
    """Fold pre-NFKD homoglyphs (e.g. Greek lunate sigma U+03F2/U+03F9),
    NFKD-decompose, strip invisible/combining chars (Cf/Mn), fold post-NFKD
    homoglyphs, and casefold."""
    decomposed = unicodedata.normalize("NFKD", text.translate(_HOMOGLYPHS))
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
        or ch in ("\n", "\r", "\t")
    )
    return cleaned.translate(_HOMOGLYPHS).casefold()


@functools.lru_cache(maxsize=None)
def normalize_ident(name: str) -> str:
    """Normalize a single SQL identifier (pre/post-NFKD homoglyphs, no Cf/Mn, casefold)."""
    decomposed = unicodedata.normalize("NFKD", name.translate(_HOMOGLYPHS))
    cleaned = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) not in ("Cf", "Mn", "Cc")
    )
    return cleaned.translate(_HOMOGLYPHS).casefold()


def _ident_words_and_compounds(name: str) -> tuple[list[str], set[str]]:
    """Split an identifier into normalized words (preserving camelCase boundaries)
    plus digit-stripped variants and adjacent bigram compounds."""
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
    # Adjacent bigrams & trigrams from raw_words (and digit-stripped counterparts)
    base = [_ASCII_DIGITS_RE.sub("", w) or w for w in raw_words]
    for i in range(len(base) - 1):
        compounds.add(f"{base[i]}_{base[i + 1]}")
        compounds.add(f"{base[i]}{base[i + 1]}")
    for i in range(len(base) - 2):
        compounds.add(f"{base[i]}_{base[i + 1]}_{base[i + 2]}")
    # Full collapsed identifier (catches `homeaddress`, `clientip`, `gpslat`)
    collapsed = "".join(base)
    if collapsed:
        compounds.add(collapsed)
    return words, compounds


@_kept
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
    # Also check exact stripped-leading-underscore base type names (e.g. `_inet`, `macaddr8`)
    norm = normalize_ident(name).lstrip("_")
    if norm in FORBIDDEN_LOCATION_IDENT_WORDS or norm in FORBIDDEN_LOCATION_IDENT_COMPOUNDS:
        hits.add(norm)
    return sorted(hits)


@_kept
def find_forbidden_comment_terms(comment: str) -> list[str]:
    """Return sorted forbidden location/geo/IP/MAC/tracking hits in a SQL comment."""
    norm = normalize_text(comment)
    words = [w for w in re.findall(r"[a-z0-9_]+", norm) if w]
    subwords = [w for w in _NON_ALNUM_RE.split(norm) if w]
    candidates: set[str] = set(words) | set(subwords)
    for i in range(len(subwords) - 1):
        candidates.add(f"{subwords[i]}_{subwords[i + 1]}")
    return sorted(c for c in candidates if c in FORBIDDEN_COMMENT_WORDS)


# ── Rock-Solid PostgreSQL 18 Lexer (scan.l semantics, zero gram.y guessing) ─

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
    "<^", ">^", "?-", "?|", "?#", "@@", "##", "~=", "<<", ">>", "&<", "&>",
})
_THREE_CHAR_OPS = frozenset({
    "->>", "#>>", "<<=", ">>=", "?-|", "?||", "@-@", "<<|", "|>>", "&<|", "|&>", "<->",
})
_HEX_CHARS = frozenset("0123456789abcdefABCDEF")
_OCT_CHARS = frozenset("01234567")


@dataclass(frozen=True)
class Token:
    kind: str       # IDENT, STR, HEXSTR, BITSTR, NUM, OP, PARAM, ERROR
    value: str      # decoded value
    quoted: bool = False


def _skip_ws_and_comments(
    sql: str, i: int, n: int
) -> tuple[int, bool, str | None]:
    """Advance past PG18 ASCII whitespace and `--` / nested `/* */` comments.
    Returns ``(new_index, saw_newline, error_message_or_none)``."""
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
                return i, saw_nl, "unterminated block comment"
        else:
            break
    return i, saw_nl, None


def _decode_unicode_escapes(raw: str, esc: str) -> tuple[str, str | None]:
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
            return "", "dangling Unicode escape"
        nxt = raw[i + 1]
        if nxt == esc:
            out.append(esc)
            i += 2
        elif nxt == "+":
            hex_part = raw[i + 2 : i + 8]
            if len(hex_part) != 6 or not all(c in _HEX_CHARS for c in hex_part):
                return "", "invalid 6-digit Unicode escape"
            cp = int(hex_part, 16)
            if cp == 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                return "", f"invalid Unicode code point U+{cp:06X}"
            out.append(chr(cp))
            i += 8
        else:
            hex_part = raw[i + 1 : i + 5]
            if len(hex_part) != 4 or not all(c in _HEX_CHARS for c in hex_part):
                return "", "invalid 4-digit Unicode escape"
            cp = int(hex_part, 16)
            i += 5
            if 0xD800 <= cp <= 0xDBFF:
                # Expect low surrogate immediately following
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
                return "", "unpaired high surrogate in Unicode escape"
            if 0xDC00 <= cp <= 0xDFFF or cp == 0:
                return "", f"invalid Unicode code point U+{cp:04X}"
            out.append(chr(cp))
    return "".join(out), None


def _decode_c_escape_segments(parts: list[str]) -> str:
    """Decode PostgreSQL ``<xe>`` C-style escape string segments (``E'...'``
    with optional newline continuations).

    Matches PG18 ``scan.l`` ``<xe>{xequotecontinue}``: each segment is scanned
    independently for escape boundaries (so ``\\xa`` at the end of a segment
    cannot swallow a hex digit from the next segment), while raw bytes append
    into ONE shared buffer and ``utf16_first_part`` carries across segments,
    UTF-8 decoding ONCE at the end.
    """
    raw_bytes = bytearray()
    utf16_first: int | None = None

    for seg in parts:
        i, n = 0, len(seg)
        while i < n:
            ch = seg[i]
            if ch != "\\":
                utf16_first = None
                raw_bytes.extend(ch.encode("utf-8"))
                i += 1
                continue
            if i + 1 >= n:
                utf16_first = None
                raw_bytes.append(0x5C)
                break
            nxt = seg[i + 1]
            if nxt == "b":
                utf16_first = None; raw_bytes.append(0x08); i += 2
            elif nxt == "f":
                utf16_first = None; raw_bytes.append(0x0C); i += 2
            elif nxt == "n":
                utf16_first = None; raw_bytes.append(0x0A); i += 2
            elif nxt == "r":
                utf16_first = None; raw_bytes.append(0x0D); i += 2
            elif nxt == "t":
                utf16_first = None; raw_bytes.append(0x09); i += 2
            elif nxt == "x":
                utf16_first = None
                j = i + 2
                while j < n and j < i + 4 and seg[j] in _HEX_CHARS:
                    j += 1
                if j > i + 2:
                    raw_bytes.append(int(seg[i + 2 : j], 16))
                    i = j
                else:
                    raw_bytes.append(ord("x"))
                    i += 2
            elif nxt in _OCT_CHARS:
                utf16_first = None
                j = i + 1
                while j < n and j < i + 4 and seg[j] in _OCT_CHARS:
                    j += 1
                raw_bytes.append(int(seg[i + 1 : j], 8) & 0xFF)
                i = j
            elif nxt == "u" and i + 6 <= n and all(c in _HEX_CHARS for c in seg[i + 2 : i + 6]):
                cp = int(seg[i + 2 : i + 6], 16)
                i += 6
                if 0xD800 <= cp <= 0xDBFF:
                    utf16_first = cp
                elif 0xDC00 <= cp <= 0xDFFF:
                    if utf16_first is not None:
                        combined = 0x10000 + ((utf16_first - 0xD800) << 10) + (cp - 0xDC00)
                        utf16_first = None
                        raw_bytes.extend(chr(combined).encode("utf-8"))
                    else:
                        utf16_first = None
                else:
                    utf16_first = None
                    if 0 < cp <= 0x10FFFF:
                        raw_bytes.extend(chr(cp).encode("utf-8"))
            elif nxt == "U" and i + 10 <= n and all(c in _HEX_CHARS for c in seg[i + 2 : i + 10]):
                utf16_first = None
                cp = int(seg[i + 2 : i + 10], 16)
                i += 10
                if 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                    raw_bytes.extend(chr(cp).encode("utf-8"))
            else:
                utf16_first = None
                raw_bytes.extend(nxt.encode("utf-8"))
                i += 2

    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return raw_bytes.decode("latin-1")


def _decode_c_escape_string(raw: str) -> str:
    """Decode a single PostgreSQL ``<xe>`` C-style escape string body (``E'...'``)."""
    return _decode_c_escape_segments([raw])


def _scan_quoted_segment(
    sql: str, start: int, n: int, quote: str, c_escapes: bool
) -> tuple[str, int, bool]:
    """Scan one quoted segment beginning at ``start`` (after the opening quote).
    Returns ``(segment_body, next_index_after_closing_quote, closed)``."""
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


def _maybe_read_uescape(sql: str, i: int, n: int) -> tuple[str, int, str | None]:
    """Read optional ``UESCAPE 'x'`` after a ``U&'...'`` or ``U&"..."`` literal."""
    j, _, err = _skip_ws_and_comments(sql, i, n)
    if err is not None:
        return "\\", i, err
    m = _IDENT_RE.match(sql, j)
    if not m or m.group(0).casefold() != "uescape":
        return "\\", i, None
    k, _, err = _skip_ws_and_comments(sql, m.end(), n)
    if err is not None:
        return "\\", i, err
    if k >= n or sql[k] != "'":
        return "\\", k, "UESCAPE must be followed by a single-quoted character"
    seg, end_k, closed = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
    if not closed or len(seg) != 1:
        return "\\", end_k, "UESCAPE delimiter must be a single character"
    if seg in _HEX_CHARS or seg in ("+", "'", '"') or seg in _PG_ASCII_WS:
        return "\\", end_k, f"invalid UESCAPE delimiter {seg!r}"
    return seg, end_k, None


def lex_pg_sql(sql: str) -> list[Token]:
    """Lex PostgreSQL 18 SQL into a flat token list with PG18 scan.l quoting,
    comment, Unicode-escape, C-escape, dollar-quote, and newline-continuation
    semantics. Emits ``Token(kind='ERROR', ...)`` on malformed syntax (fail-closed)."""
    tokens: list[Token] = []
    i, n = 0, len(sql)
    while i < n:
        i, _, err = _skip_ws_and_comments(sql, i, n)
        if err is not None:
            tokens.append(Token("ERROR", err))
            break
        if i >= n:
            break
        c = sql[i]

        # 1. Unicode-escaped strings U&'...' and identifiers U&"..."
        if c in "Uu" and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] in ("'", '"'):
            quote = sql[i + 2]
            seg, j, closed = _scan_quoted_segment(sql, i + 3, n, quote, c_escapes=False)
            if not closed:
                tokens.append(Token("ERROR", f"unterminated U&{quote}...{quote}"))
                break
            parts = [seg]
            if quote == "'":
                while True:
                    k, saw_nl, cerr = _skip_ws_and_comments(sql, j, n)
                    if cerr is not None:
                        tokens.append(Token("ERROR", cerr))
                        j = n
                        break
                    if saw_nl and k < n and sql[k] == "'":
                        s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                        if not closed2:
                            tokens.append(Token("ERROR", "unterminated continued U& string"))
                            j = n
                            break
                        parts.append(s2)
                    else:
                        break
            esc, j, uerr = _maybe_read_uescape(sql, j, n)
            if uerr is not None:
                tokens.append(Token("ERROR", uerr))
                i = j
                continue
            decoded, derr = _decode_unicode_escapes("".join(parts), esc)
            if derr is not None:
                tokens.append(Token("ERROR", derr))
            else:
                tokens.append(
                    Token("STR" if quote == "'" else "IDENT", decoded, quoted=True)
                )
            i = j
            continue

        # 2. C-style escape string E'...' / e'...' (with <xe> newline continuations)
        if c in "Ee" and i + 1 < n and sql[i + 1] == "'":
            seg, j, closed = _scan_quoted_segment(sql, i + 2, n, "'", c_escapes=True)
            if not closed:
                tokens.append(Token("ERROR", "unterminated E'...' string"))
                break
            parts = [seg]
            while True:
                k, saw_nl, cerr = _skip_ws_and_comments(sql, j, n)
                if cerr is not None:
                    tokens.append(Token("ERROR", cerr))
                    j = n
                    break
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=True)
                    if not closed2:
                        tokens.append(Token("ERROR", "unterminated continued E'...' string"))
                        j = n
                        break
                    parts.append(s2)
                else:
                    break
            tokens.append(
                Token("STR", _decode_c_escape_segments(parts), quoted=True)
            )
            i = j
            continue

        # 3. Hex / Bit / National string literals X'...', B'...', N'...'
        if c in "XxBbNn" and i + 1 < n and sql[i + 1] == "'":
            prefix = c.upper()
            seg, j, closed = _scan_quoted_segment(sql, i + 2, n, "'", c_escapes=False)
            if not closed:
                tokens.append(Token("ERROR", f"unterminated {prefix}'...' literal"))
                break
            parts = [seg]
            while True:
                k, saw_nl, cerr = _skip_ws_and_comments(sql, j, n)
                if cerr is not None:
                    tokens.append(Token("ERROR", cerr))
                    j = n
                    break
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                    if not closed2:
                        tokens.append(Token("ERROR", f"unterminated continued {prefix}'...' literal"))
                        j = n
                        break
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
                tokens.append(Token("ERROR", "unterminated '...' string"))
                break
            parts = [seg]
            while True:
                k, saw_nl, cerr = _skip_ws_and_comments(sql, j, n)
                if cerr is not None:
                    tokens.append(Token("ERROR", cerr))
                    j = n
                    break
                if saw_nl and k < n and sql[k] == "'":
                    s2, j, closed2 = _scan_quoted_segment(sql, k + 1, n, "'", c_escapes=False)
                    if not closed2:
                        tokens.append(Token("ERROR", "unterminated continued '...' string"))
                        j = n
                        break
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
                tokens.append(Token("ERROR", 'unterminated "..." identifier'))
                break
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
                    tokens.append(Token("ERROR", f"unterminated dollar-quoted string {tag}"))
                    break
                tokens.append(Token("STR", sql[m_dq.end() : end_pos], quoted=True))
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


# ── Invariant B Lexical Literal Decoder (Zero Constant-Folding Arms Race) ────

_OCTAL_ESC_RE = re.compile(r"\\[0-7]{3}")


def _decode_json_unicode_escapes(val: str) -> str | None:
    """Decode JSON-style ``\\uXXXX`` escapes (including UTF-16 surrogate pairs)."""
    if "\\u" not in val:
        return None
    out: list[str] = []
    i, n = 0, len(val)
    changed = False
    while i < n:
        if val[i : i + 2] == "\\u" and i + 6 <= n and all(c in _HEX_CHARS for c in val[i + 2 : i + 6]):
            cp = int(val[i + 2 : i + 6], 16)
            i += 6
            if (
                0xD800 <= cp <= 0xDBFF
                and val[i : i + 2] == "\\u"
                and i + 6 <= n
                and all(c in _HEX_CHARS for c in val[i + 2 : i + 6])
            ):
                lo = int(val[i + 2 : i + 6], 16)
                if 0xDC00 <= lo <= 0xDFFF:
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                    i += 6
            if 0 < cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                out.append(chr(cp))
                changed = True
                continue
        out.append(val[i])
        i += 1
    return "".join(out) if changed else None


def _decode_hex_utf8(raw: str) -> str | None:
    """Decode a hex string (with optional ``\\x`` prefix and ASCII whitespace) as UTF-8."""
    raw_hex = re.sub(r"[ \t\r\n\f\v]+", "", raw)
    if raw_hex.startswith(("\\x", "\\X")):
        raw_hex = raw_hex[2:]
    if len(raw_hex) >= 2 and len(raw_hex) % 2 == 0 and all(c in _HEX_CHARS for c in raw_hex):
        try:
            return bytes.fromhex(raw_hex).decode("utf-8", errors="ignore")
        except ValueError:
            return None
    return None


def extract_all_strings(tokens: list[Token]) -> list[str]:
    """Return every lexed string, hex, and bit literal from ``tokens`` (including
    PG18 ``E'...'``, ``U&'...'``, ``$tag$...$tag$``, newline continuations,
    bytea hex/octal, JSON ``\\uXXXX``, and XML/HTML numeric entity decodings).

    Intentionally performs **lexical literal decoding ONLY** — zero Python SQL
    constant-folding emulation. Dynamic SQL execution (``EXECUTE``, ``PREPARE``,
    ``DO``, ``dblink*``, ``*_to_xml*``) and dynamic type/routine/operator lookup
    (``regtype*``, ``to_regtypemod``, ``regproc*``, ``regoper*``,
    ``pg_input_is_valid``) are unconditionally banned fail-closed by Invariant C
    in all unpinned catalog objects, eliminating the constant-folding arms race
    by construction.
    """
    collected: list[str] = []
    seen: set[str] = set()

    def _add(val: str) -> None:
        if val not in seen:
            seen.add(val)
            collected.append(val)
        # 1. PG hex bytea literal format `\x706f696e74`
        if val.startswith(("\\x", "\\X")) and len(val) >= 6:
            decoded = _decode_hex_utf8(val)
            if decoded and decoded not in seen:
                seen.add(decoded)
                collected.append(decoded)
        # 2. PG bytea octal escapes `\160` / `\160\157\151\156\164` ([P1-2]: >= 1 escape)
        if _OCTAL_ESC_RE.search(val):
            oct_dec = _decode_c_escape_string(val)
            if oct_dec and oct_dec != val and oct_dec not in seen:
                seen.add(oct_dec)
                collected.append(oct_dec)
        # 3. JSON `\uXXXX` escapes (e.g. `'"\u0070\u006fint"'::jsonb`)
        json_dec = _decode_json_unicode_escapes(val)
        if json_dec and json_dec != val and json_dec not in seen:
            seen.add(json_dec)
            collected.append(json_dec)
        # 4. XML/HTML numeric & named character entities (`&#x70;`, `&#112;`, etc.)
        if "&#" in val or ("&" in val and ";" in val):
            xml_dec = html.unescape(val)
            if xml_dec and xml_dec != val and xml_dec not in seen:
                seen.add(xml_dec)
                collected.append(xml_dec)

    for tok in tokens:
        if tok.kind == "STR":
            _add(tok.value)
        elif tok.kind == "HEXSTR":
            decoded = _decode_hex_utf8(tok.value)
            if decoded:
                _add(decoded)
        elif tok.kind == "BITSTR":
            bits = re.sub(r"\s+", "", tok.value)
            if len(bits) >= 16 and len(bits) % 8 == 0 and set(bits) <= {"0", "1"}:
                raw_bytes = bytes(int(bits[k : k + 8], 2) for k in range(0, len(bits), 8))
                decoded = raw_bytes.decode("utf-8", errors="ignore")
                if decoded:
                    _add(decoded)

    return collected


# ── Layer 2 Unconditional SQL-Definition Auditor (Invariants A, B, C) ────────

_ASCII_WS = " \t\r\n"


def _parse_guc_search_path(raw_value: str) -> tuple[list[tuple[str, bool]], str | None]:
    """Parse a PostgreSQL ``search_path`` GUC value string into ``(value, is_quoted)``
    items matching PG18 ``SplitIdentifierString()`` (``varlena.c``):
    ONLY double quotes (``"``) are identifier quote delimiters (NEVER single
    quotes ``'``), and ONLY ASCII space/tab/CR/LF whitespace is stripped
    (never ``\\u00a0`` or Unicode whitespace)."""
    if raw_value == "":
        return [], None
    trimmed = raw_value.strip(_ASCII_WS)
    if trimmed == "":
        return [], f"search_path contains empty/whitespace-only value {raw_value!r}"
    if trimmed == '""':
        return [], None

    # Split on top-level commas outside `"..."` ONLY (matching PG18 SplitIdentifierString)
    raw_segments: list[str] = []
    buf: list[str] = []
    in_dquote = False
    i, n = 0, len(raw_value)
    while i < n:
        ch = raw_value[i]
        if in_dquote:
            buf.append(ch)
            if ch == '"':
                if i + 1 < n and raw_value[i + 1] == '"':
                    buf.append(raw_value[i + 1])
                    i += 2
                    continue
                in_dquote = False
            i += 1
            continue
        if ch == '"':
            in_dquote = True
            buf.append(ch)
            i += 1
            continue
        if ch == ",":
            raw_segments.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    if in_dquote:
        return [], f"unterminated double-quote in search_path {raw_value!r}"
    raw_segments.append("".join(buf))

    items: list[tuple[str, bool]] = []
    for seg in raw_segments:
        s = seg.strip(_ASCII_WS)
        if s == "":
            return [], f"search_path contains empty item in {raw_value!r}"
        if s[0] == '"':
            inner_chars: list[str] = []
            j = 1
            closed = False
            while j < len(s):
                if s[j] == '"':
                    if j + 1 < len(s) and s[j + 1] == '"':
                        inner_chars.append('"')
                        j += 2
                        continue
                    closed = j == len(s) - 1
                    j += 1
                    break
                inner_chars.append(s[j])
                j += 1
            if not closed or j != len(s):
                return [], f"malformed quoted item {s!r} in search_path"
            items.append(("".join(inner_chars), True))
        else:
            if '"' in s:
                return [], f"malformed item {s!r} in search_path"
            items.append((s, False))
    return items, None


def _validate_search_path_items(
    items: list[tuple[str, bool]], context: str
) -> list[str]:
    """Validate parsed ``(value, is_quoted)`` search_path schema items against
    ``ALLOWED_SEARCH_PATH_SCHEMAS`` with ZERO ``normalize_ident()`` / ``.casefold()``
    allowlist normalization."""
    violations: list[str] = []
    seen: list[str] = []
    for raw_val, is_quoted in items:
        trimmed_item = raw_val.strip(_ASCII_WS)
        if raw_val == "" or trimmed_item == "":
            violations.append(
                f"[Invariant C] {context}: search_path contains empty or whitespace-only item {raw_val!r}"
            )
            continue
        if not raw_val.isascii():
            violations.append(
                f"[Invariant C] {context}: search_path contains non-ASCII schema {raw_val!r}"
            )
            continue
        if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in raw_val):
            violations.append(
                f"[Invariant C] {context}: search_path contains control character in {raw_val!r}"
            )
            continue
        # Quoted IDENT / STR tokens must match ALLOWED_SEARCH_PATH_SCHEMAS exact
        # literal ASCII case-sensitively; unquoted ASCII IDENT folds via ASCII .lower().
        schema = raw_val if is_quoted else raw_val.lower()
        if schema == "$user" or raw_val.lower() == "$user":
            violations.append(
                f"[Invariant C] {context}: search_path references forbidden '$user'"
            )
            continue
        if schema == "information_schema" or raw_val.lower() == "information_schema":
            violations.append(
                f"[Invariant C] {context}: search_path targets forbidden 'information_schema'"
            )
            continue
        if schema not in ALLOWED_SEARCH_PATH_SCHEMAS:
            violations.append(
                f"[Invariant C] {context}: search_path references unapproved schema {raw_val!r}"
            )
            continue
        seen.append(schema)

    if "pg_temp" in seen:
        if "pg_catalog" not in seen or seen.index("pg_catalog") >= seen.index("pg_temp"):
            violations.append(
                f"[Invariant C] {context}: search_path must place 'pg_catalog' before 'pg_temp' (got {seen!r})"
            )
    return violations


def audit_search_path_value(raw_value: str, context: str) -> list[str]:
    """Validate a ``search_path`` setting string (from ``proconfig``,
    ``pg_db_role_setting``, or SQL ``SET search_path``)."""
    items, err = _parse_guc_search_path(raw_value)
    if err is not None:
        return [f"[Invariant C] {context}: {err}"]
    return _validate_search_path_items(items, context)


def _find_trigger_execute_index(tokens: list[Token]) -> int | None:
    """For ``pg_get_triggerdef(oid, true)``, locate the single trailing syntactic
    ``EXECUTE FUNCTION`` / ``EXECUTE PROCEDURE`` token index at paren depth 0."""
    depth = 0
    found: int | None = None
    for idx, tok in enumerate(tokens):
        if tok == Token("OP", "("):
            depth += 1
        elif tok == Token("OP", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tok.kind == "IDENT" and normalize_ident(tok.value) == "execute":
            if idx + 1 < len(tokens) and tokens[idx + 1].kind == "IDENT":
                nxt = normalize_ident(tokens[idx + 1].value)
                if nxt in ("function", "procedure"):
                    found = idx
    return found


def audit_guc_setting(cfg: str, context: str) -> list[str]:
    """Audit ANY GUC setting entry (from ``pg_proc.proconfig`` or
    ``pg_db_role_setting.setconfig``), covering both ``search_path`` AND
    non-``search_path`` GUCs ([P1-5])."""
    violations: list[str] = []
    k, _, v = cfg.partition("=")
    key_raw = k.strip(_ASCII_WS)
    key = normalize_ident(key_raw)
    if key == "search_path":
        if not key_raw.isascii() or key_raw.lower() != "search_path":
            violations.append(
                f"[Invariant C] {context}: obfuscated search_path GUC key {key_raw!r}"
            )
        # Pass raw `v` without Unicode `.strip()` so `\u00a0` is NEVER stripped!
        violations.extend(audit_search_path_value(v, context))
        return violations
    val = v.strip(_ASCII_WS)
    if key in FORBIDDEN_GUC_NAMES or key.endswith("_preload_libraries"):
        violations.append(
            f"[Invariant C] {context}: forbidden GUC setting {key!r} ({cfg!r})"
        )
    if "." in key:
        violations.append(
            f"[Invariant C] {context}: forbidden custom GUC setting {key!r}"
        )
    khits = find_forbidden_location_identifier(key)
    if khits:
        violations.append(
            f"[Layer 1 Identifier] {context}: GUC key {key!r} matches {khits}"
        )
    if val:
        escaped = val.replace("'", "''")
        violations.extend(
            audit_sql_definition(f"'{escaped}'", context=f"{context} GUC {key}")
        )
    return violations


_DML_UPDATE_FORBIDDEN_BETWEEN = frozenset({
    "set", "alter", "create", "returns", "return", "language", "begin",
    "end", "then", "else", "loop", "declare", "select", "from", "where",
    "reset", "discard", "role", "database", "system", "function",
    "procedure", "security", "definer", "invoker", "volatile", "stable",
    "immutable", "strict", "parallel",
})

_DML_UPDATE_START_PRECEDING = frozenset({
    "begin", "then", "else", "loop", "do", "instead", "also", "as",
})


def _is_dml_update_set(tokens: list[Token], set_idx: int) -> bool:
    """True ONLY when ``tokens[set_idx]`` is the ``SET`` clause of a genuine
    DML ``UPDATE [ONLY] [schema.]tbl [*] [[AS] alias] SET ...``, data-modifying
    CTE ``WITH u AS (UPDATE ... SET ...)``, or
    ``ON CONFLICT ... DO UPDATE SET ...`` statement ([P1-1], [P2-6])."""
    for back in range(1, min(8, set_idx) + 1):
        i = set_idx - back
        tk = tokens[i]
        if tk.kind == "IDENT" and not tk.quoted and normalize_ident(tk.value) == "update":
            # Verify `UPDATE` itself is at a valid DML starter (not `schema.update()`)
            if i > 0:
                prev = tokens[i - 1]
                if prev in (Token("OP", ";"), Token("OP", "(")):
                    return True
                if prev.kind == "IDENT" and not prev.quoted and normalize_ident(prev.value) in _DML_UPDATE_START_PRECEDING:
                    return True
                return False
            return True
        # Only `[ONLY] [schema.]tbl [*] [[AS] alias]` tokens may appear between UPDATE and SET
        if tk in (Token("OP", "."), Token("OP", "*")):
            continue
        if tk.kind == "IDENT":
            if not tk.quoted and normalize_ident(tk.value) in _DML_UPDATE_FORBIDDEN_BETWEEN:
                return False
            continue
        return False
    return False


def audit_sql_definition(
    sql: str,
    *,
    context: str,
    kind: str = "sql",
    pin_key: tuple[str, str, str, bool, str] | None = None,
    extra_forbidden_a: frozenset[str] = frozenset(),
    allowed_a_tokens: frozenset[str] = frozenset(),
    allowed_execute_literals: frozenset[str] = frozenset(),
) -> list[str]:
    """Run the THREE unconditional Layer 2 invariants (A, B, C) on ``sql``.

    Zero ``gram.y`` context-guessing:
    - Invariant A bans forbidden spatial/network/location identifier tokens
      (plus live dynamically-derived ``pg_catalog.pg_proc`` spatial/network/stat
      function names via ``extra_forbidden_a``), all 20 PG18 spatial/network-only
      operators, and ``family(...)`` function calls everywhere in ``sql``.
    - Invariant B bans forbidden spatial/network/location/dynamic-SQL words in
      all lexically decoded string/hex/bit literals in ``sql`` (with PG18
      ``<xe>`` byte-level continuation decoding, camelCase splitting, and
      hex/octal/JSON-unicode/XML-entity decoding; zero Python SQL constant
      folding).
    - Invariant C unconditionally bans fail-closed dynamic SQL / out-of-band
      execution / large-object R/W / dynamic type-or-routine resolution /
      ``standard_conforming_strings`` / session-role and unsafe ``search_path``
      mutations everywhere in ``sql``.

    ``pin_key`` (``(nspname, proname, identity_args, prosecdef, sha256(prosrc))``)
    is ONLY supplied for ``pg_proc.prosrc`` and ONLY exempts the exact single
    legacy token pinned for that exact byte-for-byte hash and security posture.
    """
    violations: list[str] = []
    if not sql:
        return violations

    tokens = lex_pg_sql(sql)

    # Fail closed on any lexer syntax error (unterminated comments/quotes/UESCAPE)
    for tok in tokens:
        if tok.kind == "ERROR":
            violations.append(f"[Lexer Fail-Closed] {context}: {tok.value}")

    pin_a = (
        LEGACY_INVARIANT_A_PINS.get(pin_key, frozenset()) if pin_key else frozenset()
    ) | allowed_a_tokens
    pin_b = LEGACY_INVARIANT_B_PINS.get(pin_key, frozenset()) if pin_key else frozenset()
    pin_c = LEGACY_INVARIANT_C_PINS.get(pin_key, frozenset()) if pin_key else frozenset()

    trigger_exec_idx = _find_trigger_execute_index(tokens) if kind == "trigger" else None

    # ── Invariant A: Unconditional Spatial/Network/Location Token & Operator Ban
    reported_a: set[str] = set()
    n_tok = len(tokens)
    for idx, tok in enumerate(tokens):
        if tok.kind == "OP" and tok.value in INVARIANT_A_FORBIDDEN_OPS:
            op_tag = f"op:{tok.value}"
            if op_tag not in reported_a:
                reported_a.add(op_tag)
                violations.append(
                    f"[Invariant A] {context}: forbidden spatial/network operator {tok.value!r}"
                )
            continue
        if tok.kind != "IDENT":
            continue
        norm = normalize_ident(tok.value)
        stripped = norm.lstrip("_")
        hit: str | None = None
        if stripped == "family" and idx + 1 < n_tok and tokens[idx + 1] == Token("OP", "("):
            hit = "family()"
        elif norm in extra_forbidden_a:
            hit = norm
        elif stripped in INVARIANT_A_FORBIDDEN_EXACT or (stripped and stripped in extra_forbidden_a):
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

    # ── Invariant B: Unconditional String-Literal Ban (Lexical Literal Decoding + camelCase)
    reported_b: set[str] = set()
    for s in extract_all_strings(tokens):
        # Preserve original case briefly to split camelCase (e.g. `homeAddress` -> `home_address`)
        decomposed = unicodedata.normalize("NFKD", s.translate(_HOMOGLYPHS))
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

        all_candidates = set(word_tokens) | set(sub_tokens) | set(camel_subs)
        for w in list(word_tokens):
            all_candidates.add(w.lstrip("_"))
        for seq in (sub_tokens, camel_subs):
            for idx in range(len(seq) - 1):
                all_candidates.add(f"{seq[idx]}_{seq[idx + 1]}")
        exact_upper = " ".join(s.strip().upper().split())
        for cand in sorted(all_candidates):
            if not cand:
                continue
            matched = (
                cand in INVARIANT_B_FORBIDDEN_WORDS
                or any(cand.startswith(pfx) for pfx in INVARIANT_B_FORBIDDEN_PREFIXES)
            )
            if not matched:
                continue
            if cand in pin_b:
                continue
            if (
                cand == "execute"
                and allowed_execute_literals
                and exact_upper in allowed_execute_literals
            ):
                continue
            if cand not in reported_b:
                reported_b.add(cand)
                violations.append(
                    f"[Invariant B] {context}: forbidden word {cand!r} in string literal"
                )

    # ── Invariant C: Unconditional Dynamic SQL / Execution / Session Ban ────
    reported_c: set[str] = set()
    for idx, tok in enumerate(tokens):
        if tok.kind != "IDENT":
            continue
        norm = normalize_ident(tok.value)
        stripped_c = norm.lstrip("_")

        # 1. Forbidden dynamic-SQL / file-IO / large-object / dynamic-type / session-config keywords
        if stripped_c in INVARIANT_C_FORBIDDEN_KEYWORDS or any(
            stripped_c.startswith(pfx) for pfx in INVARIANT_C_FORBIDDEN_PREFIXES
        ):
            if stripped_c == "execute" and idx == trigger_exec_idx:
                continue
            if stripped_c not in pin_c and stripped_c not in reported_c:
                reported_c.add(stripped_c)
                violations.append(
                    f"[Invariant C] {context}: forbidden dynamic-SQL/execution token {stripped_c!r}"
                )

        # 2. Anonymous DO code block (`DO $$...$$` or `DO LANGUAGE ...`)
        if norm == "do" and idx + 1 < n_tok:
            nxt = tokens[idx + 1]
            if nxt.kind == "STR" or (
                nxt.kind == "IDENT" and normalize_ident(nxt.value) == "language"
            ):
                if "do_block" not in reported_c:
                    reported_c.add("do_block")
                    violations.append(
                        f"[Invariant C] {context}: forbidden anonymous DO block"
                    )

        # 3. `RESET search_path | ALL | ROLE | SESSION AUTHORIZATION`
        if norm == "reset" and idx + 1 < n_tok and tokens[idx + 1].kind == "IDENT":
            nxt_kw = normalize_ident(tokens[idx + 1].value)
            if nxt_kw in ("search_path", "all", "role"):
                tag = f"reset_{nxt_kw}"
                if tag not in reported_c:
                    reported_c.add(tag)
                    violations.append(
                        f"[Invariant C] {context}: forbidden RESET {nxt_kw.upper()}"
                    )
            elif (
                nxt_kw == "session"
                and idx + 2 < n_tok
                and tokens[idx + 2].kind == "IDENT"
                and normalize_ident(tokens[idx + 2].value) == "authorization"
            ):
                if "reset_session_authorization" not in reported_c:
                    reported_c.add("reset_session_authorization")
                    violations.append(
                        f"[Invariant C] {context}: forbidden RESET SESSION AUTHORIZATION"
                    )

        # 4. `SET [LOCAL|SESSION] (ROLE | SESSION AUTHORIZATION | search_path ...)`
        if norm == "set" and idx + 1 < n_tok:
            j = idx + 1
            has_scope = False
            if tokens[j].kind == "IDENT" and normalize_ident(tokens[j].value) in ("local", "session"):
                if (
                    normalize_ident(tokens[j].value) == "session"
                    and j + 1 < n_tok
                    and tokens[j + 1].kind == "IDENT"
                    and normalize_ident(tokens[j + 1].value) == "authorization"
                ):
                    if "set_session_authorization" not in reported_c:
                        reported_c.add("set_session_authorization")
                        violations.append(
                            f"[Invariant C] {context}: forbidden SET SESSION AUTHORIZATION"
                        )
                    continue
                has_scope = True
                j += 1
            if j < n_tok and tokens[j].kind == "IDENT":
                target_guc = normalize_ident(tokens[j].value)
                if target_guc == "role" and (has_scope or not _is_dml_update_set(tokens, idx)):
                    if "set_role" not in reported_c:
                        reported_c.add("set_role")
                        violations.append(
                            f"[Invariant C] {context}: forbidden SET ROLE"
                        )
                elif (
                    target_guc == "session"
                    and j + 1 < n_tok
                    and tokens[j + 1].kind == "IDENT"
                    and normalize_ident(tokens[j + 1].value) == "authorization"
                ):
                    if "set_session_authorization" not in reported_c:
                        reported_c.add("set_session_authorization")
                        violations.append(
                            f"[Invariant C] {context}: forbidden SET SESSION AUTHORIZATION"
                        )
                elif target_guc == "search_path":
                    k = j + 1
                    if k < n_tok and (
                        tokens[k] == Token("OP", "=")
                        or (tokens[k].kind == "IDENT" and not tokens[k].quoted and normalize_ident(tokens[k].value) == "to")
                    ):
                        k += 1
                    elif (
                        k + 1 < n_tok
                        and tokens[k].kind == "IDENT"
                        and not tokens[k].quoted
                        and normalize_ident(tokens[k].value) == "from"
                        and tokens[k + 1].kind == "IDENT"
                        and not tokens[k + 1].quoted
                        and normalize_ident(tokens[k + 1].value) == "current"
                    ):
                        if "set_search_path_from_current" not in reported_c:
                            reported_c.add("set_search_path_from_current")
                            violations.append(
                                f"[Invariant C] {context}: forbidden SET search_path FROM CURRENT"
                            )
                        continue
                    rhs_items: list[tuple[str, bool]] = []
                    expect_schema = True
                    saw_default = False
                    while k < n_tok:
                        tk = tokens[k]
                        if tk == Token("OP", ";"):
                            break
                        if tk == Token("OP", ","):
                            if expect_schema:
                                rhs_items.append(("", False))
                            expect_schema = True
                            k += 1
                            continue
                        if expect_schema:
                            if tk.kind in ("IDENT", "STR"):
                                if (
                                    not rhs_items
                                    and tk.kind == "IDENT"
                                    and not tk.quoted
                                    and tk.value.isascii()
                                    and tk.value.lower() == "default"
                                    and not (k + 1 < n_tok and tokens[k + 1] == Token("OP", ","))
                                ):
                                    saw_default = True
                                    if "set_search_path_default" not in reported_c:
                                        reported_c.add("set_search_path_default")
                                        violations.append(
                                            f"[Invariant C] {context}: forbidden SET search_path TO DEFAULT"
                                        )
                                    break
                                is_quoted = (tk.kind == "STR") or tk.quoted
                                rhs_items.append((tk.value, is_quoted))
                                expect_schema = False
                                k += 1
                                continue
                            break
                        # Not expecting a schema and next token is not `,`: RHS ends cleanly
                        break
                    if not saw_default:
                        if not rhs_items:
                            if "empty_search_path" not in reported_c:
                                reported_c.add("empty_search_path")
                                violations.append(
                                    f"[Invariant C] {context}: unparseable or empty SET search_path"
                                )
                        elif expect_schema:
                            if "trailing_comma_search_path" not in reported_c:
                                reported_c.add("trailing_comma_search_path")
                                violations.append(
                                    f"[Invariant C] {context}: unparseable or trailing comma in SET search_path"
                                )
                            for v in _validate_search_path_items(rhs_items, context):
                                if v not in violations:
                                    violations.append(v)
                        elif len(rhs_items) == 1 and rhs_items[0] == ("", True):
                            # Single explicit empty `SET search_path = ''` (pg_catalog only)
                            pass
                        else:
                            for v in _validate_search_path_items(rhs_items, context):
                                if v not in violations:
                                    violations.append(v)

    return violations


# ── Layer 1 + Layer 2 Live PostgreSQL 18 Catalog Auditor ─────────────────────

def audit_live_catalog(conn) -> tuple[list[str], set[tuple[str, str, str, bool, str]]]:
    """Audit live PostgreSQL 18 system catalogs (Layer 1 + Layer 2).

    Returns ``(violations, matched_legacy_pins)``.
    """
    violations: list[str] = []
    matched_pins: set[tuple[str, str, str, bool, str]] = set()
    user_schema_filter = (
        "n.nspname NOT IN ('pg_catalog', 'information_schema', 'pg_toast') "
        "AND n.nspname NOT LIKE 'pg\\_toast\\_temp\\_%'"
    )

    with conn.cursor() as cur:
        # ── 1. Extensions ──────────────────────────────────────────────────
        cur.execute(
            "SELECT e.extname, n.nspname "
            "FROM pg_catalog.pg_extension e "
            "JOIN pg_catalog.pg_namespace n ON n.oid = e.extnamespace "
            "ORDER BY e.extname"
        )
        for extname, nspname in cur.fetchall():
            if extname not in ALLOWED_EXTENSIONS:
                violations.append(
                    f"[Layer 1 Extension] unapproved extension {extname!r} in schema {nspname!r}"
                )

        # ── 2. Procedural Languages ────────────────────────────────────────
        cur.execute("SELECT lanname FROM pg_catalog.pg_language ORDER BY lanname")
        for (lanname,) in cur.fetchall():
            if lanname not in ALLOWED_SYSTEM_LANGUAGES:
                violations.append(f"[Layer 1 Language] unapproved language {lanname!r}")

        # ── 3. Foreign Data Wrappers, Foreign Servers, Foreign Tables ──────
        cur.execute("SELECT fdwname FROM pg_catalog.pg_foreign_data_wrapper ORDER BY fdwname")
        for (fdwname,) in cur.fetchall():
            violations.append(f"[Layer 1 FDW] forbidden foreign data wrapper {fdwname!r}")

        cur.execute("SELECT srvname FROM pg_catalog.pg_foreign_server ORDER BY srvname")
        for (srvname,) in cur.fetchall():
            violations.append(f"[Layer 1 Foreign Server] forbidden foreign server {srvname!r}")

        cur.execute(
            "SELECT n.nspname, c.relname "
            "FROM pg_catalog.pg_foreign_table ft "
            "JOIN pg_catalog.pg_class c ON c.oid = ft.ftrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "ORDER BY n.nspname, c.relname"
        )
        for nspname, relname in cur.fetchall():
            violations.append(
                f"[Layer 1 Foreign Table] forbidden foreign table {nspname}.{relname}"
            )

        # ── 4. Event Triggers ──────────────────────────────────────────────
        cur.execute(
            "SELECT et.evtname, et.evtevent, n.nspname, p.proname "
            "FROM pg_catalog.pg_event_trigger et "
            "JOIN pg_catalog.pg_proc p ON p.oid = et.evtfoid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "ORDER BY et.evtname"
        )
        for row in cur.fetchall():
            if tuple(row) not in ALLOWED_EVENT_TRIGGERS:
                violations.append(
                    f"[Layer 1 Event Trigger] unapproved event trigger {row!r}"
                )

        # ── 5. Load pg_type + pg_range + composite pg_attribute graph ──────
        cur.execute(
            "SELECT t.oid, n.nspname, t.typname, t.typtype, t.typelem, "
            "       t.typbasetype, t.typrelid, t.typcategory "
            "FROM pg_catalog.pg_type t "
            "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace"
        )
        type_map: dict[int, tuple[str, str, str, int, int, int, str]] = {
            oid: (nsp, name, ttype, telem, tbase, trelid, tcat)
            for oid, nsp, name, ttype, telem, tbase, trelid, tcat in cur.fetchall()
        }

        cur.execute("SELECT rngtypid, rngsubtype, rngmultitypid FROM pg_catalog.pg_range")
        range_subtype: dict[int, int] = {}
        for rngtypid, rngsubtype, rngmultitypid in cur.fetchall():
            range_subtype[rngtypid] = rngsubtype
            if rngmultitypid:
                range_subtype[rngmultitypid] = rngsubtype

        cur.execute(
            "SELECT a.attrelid, a.attname, a.atttypid "
            "FROM pg_catalog.pg_attribute a "
            "JOIN pg_catalog.pg_class c ON c.oid = a.attrelid "
            "WHERE a.attnum > 0 AND NOT a.attisdropped "
            "  AND c.relkind IN ('c', 'r', 'p', 'v', 'm', 'f')"
        )
        rel_attrs: dict[int, list[tuple[str, int]]] = {}
        for attrelid, attname, atttypid in cur.fetchall():
            rel_attrs.setdefault(attrelid, []).append((attname, atttypid))

        def unwrap_base_types(type_oid: int) -> set[tuple[str, str]]:
            """Recursively unwrap arrays, domains, ranges, multiranges, and
            composite types to all underlying base ``(nspname, typname)`` pairs."""
            out: set[tuple[str, str]] = set()
            seen: set[int] = set()
            stack = [type_oid]
            while stack:
                oid = stack.pop()
                if not oid or oid in seen:
                    continue
                seen.add(oid)
                info = type_map.get(oid)
                if info is None:
                    continue
                nsp, tname, ttype, telem, tbase, trelid, tcat = info
                norm_name = normalize_ident(tname).lstrip("_")
                out.add((nsp, norm_name))
                # Array wrapper
                if telem and tcat == "A":
                    stack.append(telem)
                # Domain wrapper
                if ttype == "d" and tbase:
                    stack.append(tbase)
                # Range / multirange wrapper
                if oid in range_subtype:
                    stack.append(range_subtype[oid])
                # Composite type wrapper (expand attributes)
                if ttype == "c" and trelid:
                    for _, attr_typid in rel_attrs.get(trelid, ()):
                        stack.append(attr_typid)
            return out

        def check_type_oid(type_oid: int, context: str) -> None:
            bases = unwrap_base_types(type_oid)
            bad = sorted({t for _, t in bases if t in FORBIDDEN_BASE_TYPES})
            if bad:
                violations.append(
                    f"[Layer 1 Type] {context}: forbidden unwrapped base type(s) {bad}"
                )

        # ── 5b. Dynamic pg_catalog.pg_proc Ban ([P0-1]) & Internal C-Symbol Map
        # Derive EVERY built-in pg_catalog function where ANY overload touches
        # FORBIDDEN_BASE_TYPES (excluding ONLY the exact 5 stock mixed-overload
        # pronames in ALLOWED_STOCK_MIXED_SPATIAL_PRONAMES and `family`), so
        # renaming a non-spatial builtin onto a spatial proname (`now() -> inetnot`)
        # can NEVER drop that proname from `dynamic_forbidden_a`!
        # Also collect all `pg_catalog` `oid < 16384` `pg_proc` rows for Section 20b #1b
        # (mixed-overload closure, proname/proargnames identifier audit, and C-symbol aliasing).
        cur.execute(
            "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosrc, p.proargnames, "
            "       p.prorettype, p.proargtypes::oid[], p.proallargtypes, "
            "       CASE WHEN p.prokind = 'a' "
            "            THEN pg_catalog.pg_get_function_identity_arguments(p.oid) END "
            "FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
            "WHERE n.nspname = 'pg_catalog'"
        )
        pg_proc_touches: dict[str, list[bool]] = {}
        pg_proc_user_spatial_names: set[str] = set()
        pg_catalog_all_rows: list[
            tuple[int, str, str, str, str, list[str] | None, bool, str | None, tuple[str, ...], bool]
        ] = []
        pg_catalog_internal_rows: list[tuple[int, str, str, str, bool]] = []
        dynamic_spatial_prosrcs: set[str] = set()
        for (
            poid,
            pname,
            prokind,
            lanname,
            prosrc,
            proargnames,
            rettype,
            argtypes,
            allargtypes,
            agg_id_args,
        ) in cur.fetchall():
            oids: list[int] = [rettype]
            if argtypes:
                oids.extend(argtypes)
            if allargtypes:
                oids.extend(allargtypes)
            touches = any(
                t in FORBIDDEN_BASE_TYPES
                for oid in oids
                for _, t in unwrap_base_types(oid)
            )
            norm_pname = normalize_ident(pname)
            pg_proc_touches.setdefault(norm_pname, []).append(touches)
            if poid < 16384:
                sym = (prosrc or "").strip()
                arg_typnames = tuple(
                    type_map[a][1]
                    if a in type_map and type_map[a][0] == "pg_catalog"
                    else f"oid:{a}"
                    for a in (argtypes or ())
                )
                has_allargtypes = bool(allargtypes)
                pg_catalog_all_rows.append(
                    (
                        poid,
                        pname,
                        prokind,
                        lanname,
                        sym,
                        proargnames,
                        touches,
                        agg_id_args,
                        arg_typnames,
                        has_allargtypes,
                    )
                )
                if lanname == "internal":
                    pg_catalog_internal_rows.append((poid, pname, prokind, sym, touches))
                    if prokind == "f" and touches and sym:
                        dynamic_spatial_prosrcs.add(sym)
            elif touches:
                pg_proc_user_spatial_names.add(norm_pname)

        # Validate mixed spatial/non-spatial overloads and required stock
        # non-spatial blockers BEFORE constructing `dynamic_forbidden_a` so any
        # pruned or hijacked proname (including `length`/`max`/`min`/`text`/
        # `trunc`/`family` or any user `oid >= 16384` spatial overload) is
        # immediately added to `dynamic_forbidden_a` AND reported in Section 20b #1b.
        pg_cat_rows_by_norm: dict[
            str,
            list[tuple[int, str, str, str, str, list[str] | None, bool, str | None, tuple[str, ...], bool]],
        ] = {}
        for row in pg_catalog_all_rows:
            pg_cat_rows_by_norm.setdefault(normalize_ident(row[1]), []).append(row)

        valid_mixed_spatial_pronames: set[str] = set()
        valid_dynamic_excluded: set[str] = set()
        mixed_overload_violations: list[str] = []

        for norm_pname, rows_for_name in sorted(pg_cat_rows_by_norm.items()):
            has_spatial = any(r[6] for r in rows_for_name)
            has_non_spatial = any(not r[6] for r in rows_for_name)

            if norm_pname in DYNAMIC_PG_CATALOG_EXCLUDED:
                excl_ok = norm_pname not in pg_proc_user_spatial_names
                for (
                    poid,
                    pname,
                    prokind,
                    lanname,
                    sym,
                    _args,
                    _touches,
                    _agg_id_args,
                    arg_typnames,
                    has_allargtypes,
                ) in rows_for_name:
                    is_stock_excl = (
                        (norm_pname, prokind, lanname, sym, arg_typnames)
                        in ALLOWED_DYNAMIC_EXCLUDED_ROWS
                        and not has_allargtypes
                    )
                    if not is_stock_excl:
                        excl_ok = False
                        mixed_overload_violations.append(
                            f"[Layer 1 System Pollution] pg_catalog.{pname} (oid={poid}) "
                            f"has unexpected overload under excluded name {norm_pname!r} "
                            f"(kind={prokind!r}, lang={lanname!r}, prosrc={sym!r}, "
                            f"args={arg_typnames!r})"
                        )
                if excl_ok:
                    valid_dynamic_excluded.add(norm_pname)
                continue

            if not has_spatial:
                continue

            if norm_pname in ALLOWED_STOCK_MIXED_SPATIAL_PRONAMES:
                name_ok = norm_pname not in pg_proc_user_spatial_names
                for (
                    poid,
                    pname,
                    prokind,
                    lanname,
                    sym,
                    _args,
                    touches,
                    agg_id_args,
                    arg_typnames,
                    has_allargtypes,
                ) in rows_for_name:
                    if not touches:
                        continue
                    is_stock_row = (
                        (norm_pname, prokind, lanname, sym, arg_typnames)
                        in ALLOWED_STOCK_MIXED_SPATIAL_ROWS
                        and not has_allargtypes
                        and (prokind != "a" or agg_id_args == "inet")
                    )
                    if not is_stock_row:
                        name_ok = False
                        mixed_overload_violations.append(
                            f"[Layer 1 System Pollution] pg_catalog.{pname} (oid={poid}) "
                            f"has unexpected spatial overload "
                            f"(kind={prokind!r}, lang={lanname!r}, prosrc={sym!r}, "
                            f"args={arg_typnames!r}, agg_args={agg_id_args!r})"
                        )

                non_spatial_sigs = {
                    (prokind, lanname, sym, arg_typnames)
                    for (
                        _poid,
                        _pname,
                        prokind,
                        lanname,
                        sym,
                        _args,
                        touches,
                        _agg_id_args,
                        arg_typnames,
                        has_allargtypes,
                    ) in rows_for_name
                    if not touches and not has_allargtypes
                }
                non_spatial_sql_sigs = {
                    (prokind, lanname, arg_typnames)
                    for (prokind, lanname, _sym, arg_typnames) in non_spatial_sigs
                }
                for (
                    req_kind,
                    req_lang,
                    req_prosrc,
                    req_args,
                ) in REQUIRED_STOCK_MIXED_NONSPATIAL_BLOCKERS[norm_pname]:
                    if req_prosrc is None:
                        present = (req_kind, req_lang, req_args) in non_spatial_sql_sigs
                    else:
                        present = (req_kind, req_lang, req_prosrc, req_args) in non_spatial_sigs
                    if not present:
                        name_ok = False
                        mixed_overload_violations.append(
                            f"[Layer 1 System Pollution] pg_catalog.{norm_pname} "
                            f"is missing required stock non-spatial blocker overload "
                            f"(kind={req_kind!r}, lang={req_lang!r}, "
                            f"prosrc={req_prosrc!r}, args={req_args!r})"
                        )
                if name_ok:
                    valid_mixed_spatial_pronames.add(norm_pname)
            elif has_non_spatial:
                mixed_overload_violations.append(
                    f"[Layer 1 System Pollution] pg_catalog.{norm_pname} "
                    f"has unexpected mixed spatial/non-spatial overloads"
                )

        dynamic_forbidden_a = frozenset(
            pname
            for pname, flags in pg_proc_touches.items()
            if any(flags)
            and pname not in valid_mixed_spatial_pronames
            and pname not in valid_dynamic_excluded
        )

        def audit_sql(
            sql: str,
            *,
            context: str,
            kind: str = "sql",
            pin_key: tuple[str, str, str, bool, str] | None = None,
            allowed_a_tokens: frozenset[str] = frozenset(),
            allowed_execute_literals: frozenset[str] = frozenset(),
        ) -> list[str]:
            return audit_sql_definition(
                sql,
                context=context,
                kind=kind,
                pin_key=pin_key,
                extra_forbidden_a=dynamic_forbidden_a,
                allowed_a_tokens=allowed_a_tokens,
                allowed_execute_literals=allowed_execute_literals,
            )

        # ── 6. User & pg_temp Schemas ──────────────────────────────────────
        cur.execute(
            f"SELECT n.nspname FROM pg_catalog.pg_namespace n "
            f"WHERE {user_schema_filter} ORDER BY n.nspname"
        )
        for (nspname,) in cur.fetchall():
            hits = find_forbidden_location_identifier(nspname)
            if hits:
                violations.append(
                    f"[Layer 1 Identifier] schema {nspname!r} matches forbidden term(s) {hits}"
                )

        # ── 7. Relations & Columns (tables, partitioned, views, matviews, foreign)
        cur.execute(
            f"SELECT n.nspname, c.relname, c.relkind, c.oid "
            f"FROM pg_catalog.pg_class c "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} "
            f"  AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'S') "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, relkind, reloid in cur.fetchall():
            hits = find_forbidden_location_identifier(relname)
            if hits:
                violations.append(
                    f"[Layer 1 Identifier] relation {nspname}.{relname} matches {hits}"
                )
            if relkind == "S":
                continue
            for attname, atttypid in rel_attrs.get(reloid, ()):
                col_ctx = f"{nspname}.{relname}.{attname}"
                col_hits = find_forbidden_location_identifier(attname)
                if col_hits:
                    violations.append(
                        f"[Layer 1 Identifier] column {col_ctx} matches {col_hits}"
                    )
                check_type_oid(atttypid, f"column {col_ctx}")
                # JSON/JSONB ratchet (including arrays/domains/composites wrapping json/jsonb)
                bases = unwrap_base_types(atttypid)
                if any(t in JSON_BASE_TYPES for _, t in bases):
                    if (nspname, relname, attname) not in ALLOWED_JSON_COLUMNS:
                        violations.append(
                            f"[Layer 1 JSON Ratchet] unapproved json/jsonb column {col_ctx}"
                        )

        # ── 8. User-Defined Types (domains + defaults, composites, ranges, enums, shell/base)
        cur.execute(
            f"SELECT t.oid, n.nspname, t.typname, t.typtype, t.typrelid, "
            f"       CASE WHEN t.typdefaultbin IS NOT NULL "
            f"            THEN pg_catalog.pg_get_expr(t.typdefaultbin, 0) END, "
            f"       t.typdefault "
            f"FROM pg_catalog.pg_type t "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            f"LEFT JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
            f"WHERE {user_schema_filter} "
            f"  AND (t.typtype IN ('d', 'e', 'r', 'm', 'p') "
            f"       OR (t.typtype = 'b' AND NOT ("
            f"           t.typcategory = 'A' "
            f"           AND t.typelem <> 0 "
            f"           AND EXISTS ("
            f"               SELECT 1 FROM pg_catalog.pg_type et "
            f"               WHERE et.oid = t.typelem AND et.typarray = t.oid"
            f"           )"
            f"       )) "
            f"       OR (t.typtype = 'c' AND c.relkind = 'c')) "
            f"ORDER BY n.nspname, t.typname"
        )
        for toid, nspname, typname, typtype, typrelid, typdef_expr, typdef_raw in cur.fetchall():
            tctx = f"type {nspname}.{typname}"
            if typtype == "p":
                violations.append(f"[Layer 1 Type] forbidden shell {tctx}")
            elif typtype == "b":
                violations.append(f"[Layer 1 Type] forbidden user base {tctx}")
            if normalize_ident(typname).lstrip("_") in FORBIDDEN_BASE_TYPES:
                violations.append(f"[Layer 1 Type] forbidden user type name {tctx}")
            hits = find_forbidden_location_identifier(typname)
            if hits:
                violations.append(f"[Layer 1 Identifier] {tctx} matches {hits}")
            check_type_oid(toid, tctx)
            if typtype == "c" and typrelid:
                for attname, atttypid in rel_attrs.get(typrelid, ()):
                    ahits = find_forbidden_location_identifier(attname)
                    if ahits:
                        violations.append(
                            f"[Layer 1 Identifier] composite attr {nspname}.{typname}.{attname} matches {ahits}"
                        )
                    check_type_oid(atttypid, f"composite attr {nspname}.{typname}.{attname}")
                    bases = unwrap_base_types(atttypid)
                    if any(t in JSON_BASE_TYPES for _, t in bases):
                        violations.append(
                            f"[Layer 1 JSON Ratchet] standalone composite {nspname}.{typname}.{attname} wraps json/jsonb"
                        )
            if typtype in ("d", "r", "m"):
                bases = unwrap_base_types(toid)
                if any(t in JSON_BASE_TYPES for _, t in bases):
                    violations.append(
                        f"[Layer 1 JSON Ratchet] standalone {typtype} type {nspname}.{typname} wraps json/jsonb"
                    )
            if typtype == "d":
                if typdef_expr:
                    violations.extend(
                        audit_sql(typdef_expr, context=f"domain default {nspname}.{typname}")
                    )
                elif typdef_raw:
                    # Literal domain default without typdefaultbin node tree
                    escaped = typdef_raw.replace("'", "''")
                    violations.extend(
                        audit_sql(f"'{escaped}'", context=f"domain default {nspname}.{typname}")
                    )

        # Enum labels
        cur.execute(
            f"SELECT n.nspname, t.typname, e.enumlabel "
            f"FROM pg_catalog.pg_enum e "
            f"JOIN pg_catalog.pg_type t ON t.oid = e.enumtypid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, t.typname, e.enumsortorder"
        )
        for nspname, typname, label in cur.fetchall():
            lhits = find_forbidden_location_identifier(label)
            if lhits:
                violations.append(
                    f"[Layer 1 Identifier] enum label {nspname}.{typname}.{label!r} matches {lhits}"
                )

        # ── 9. Views & Materialized Views (Layer 2 SQL audit) ──────────────
        cur.execute(
            f"SELECT n.nspname, c.relname, pg_catalog.pg_get_viewdef(c.oid, true) "
            f"FROM pg_catalog.pg_class c "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} AND c.relkind IN ('v', 'm') "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, viewdef in cur.fetchall():
            violations.extend(
                audit_sql(viewdef or "", context=f"view {nspname}.{relname}")
            )

        # ── 10. Rules (pg_rewrite) ─────────────────────────────────────────
        cur.execute(
            f"SELECT n.nspname, c.relname, c.relkind, r.rulename, r.ev_type, "
            f"       r.is_instead, pg_catalog.pg_get_ruledef(r.oid, true) "
            f"FROM pg_catalog.pg_rewrite r "
            f"JOIN pg_catalog.pg_class c ON c.oid = r.ev_class "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, c.relname, r.rulename"
        )
        for nspname, relname, relkind, rulename, ev_type, is_instead, ruledef in cur.fetchall():
            rctx = f"rule {nspname}.{relname}.{rulename}"
            is_view_return = (
                relkind == "v" and rulename == "_RETURN" and str(ev_type) == "1" and bool(is_instead)
            )
            if not is_view_return:
                violations.append(f"[Layer 1 Rule] forbidden custom rule {rctx}")
            rhits = find_forbidden_location_identifier(rulename)
            if rhits:
                violations.append(f"[Layer 1 Identifier] {rctx} matches {rhits}")
            violations.extend(audit_sql(ruledef or "", context=rctx))

        # ── 11. Functions, Procedures, Aggregates (pg_proc) ────────────────
        cur.execute(
            f"SELECT p.oid, n.nspname, p.proname, p.prokind, l.lanname, "
            f"       p.prosecdef, p.probin, p.prosrc, "
            f"       p.prosqlbody IS NOT NULL AS has_sqlbody, "
            f"       p.prorettype, p.proargtypes::oid[], p.proallargtypes, "
            f"       p.proargnames, p.proconfig, "
            f"       pg_catalog.pg_get_function_identity_arguments(p.oid), "
            f"       CASE WHEN p.proargdefaults IS NOT NULL "
            f"            THEN pg_catalog.pg_get_expr(p.proargdefaults, 0) END, "
            f"       CASE WHEN p.prokind IN ('f', 'p') AND p.prosqlbody IS NOT NULL "
            f"            THEN pg_catalog.pg_get_functiondef(p.oid) END, "
            f"       EXISTS ("
            f"           SELECT 1 FROM pg_catalog.pg_depend dep "
            f"           JOIN pg_catalog.pg_extension ext ON ext.oid = dep.refobjid "
            f"           WHERE dep.classid = 'pg_catalog.pg_proc'::regclass "
            f"             AND dep.objid = p.oid "
            f"             AND dep.refclassid = 'pg_catalog.pg_extension'::regclass "
            f"             AND dep.deptype = 'e' "
            f"             AND ext.extname = 'pgcrypto'"
            f"       ) AS owned_by_pgcrypto "
            f"FROM pg_catalog.pg_proc p "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            f"JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, p.proname, p.oid"
        )
        for (
            poid,
            nspname,
            proname,
            prokind,
            lanname,
            prosecdef,
            probin,
            prosrc,
            has_sqlbody,
            prorettype,
            proargtypes,
            proallargtypes,
            proargnames,
            proconfig,
            identity_args,
            arg_defaults,
            funcdef_sqlbody,
            owned_by_pgcrypto,
        ) in cur.fetchall():
            fctx = f"function {nspname}.{proname}({identity_args})"
            is_verified_pgcrypto = (
                bool(owned_by_pgcrypto)
                and lanname == "c"
                and probin == "$libdir/pgcrypto"
                and (nspname, proname, identity_args, prosrc or "") in ALLOWED_PGCRYPTO_FUNCTIONS
            )

            if is_verified_pgcrypto:
                # Never short-circuit pgcrypto C functions ([P0-1]): enforce strict
                # posture even for allowlisted pgcrypto functions!
                if prokind != "f":
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} has invalid prokind {prokind!r}"
                    )
                if prosecdef:
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} must not be SECURITY DEFINER"
                    )
                if has_sqlbody:
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} has unexpected prosqlbody"
                    )
                if arg_defaults is not None:
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} has unexpected argdefaults"
                    )
                if proconfig:
                    violations.append(
                        f"[Layer 1 Proc] pgcrypto function {fctx} has unexpected proconfig {proconfig!r}"
                    )
            else:
                if prokind not in ("f", "p"):
                    violations.append(
                        f"[Layer 1 Proc] unapproved prokind {prokind!r} on {fctx}"
                    )
                if lanname not in ALLOWED_USER_LANGUAGES:
                    violations.append(
                        f"[Layer 1 Language] forbidden language {lanname!r} on {fctx}"
                    )

            fhits = find_forbidden_location_identifier(proname)
            if fhits:
                violations.append(f"[Layer 1 Identifier] {fctx} name matches {fhits}")

            # Check return type + all argument types (IN, OUT, INOUT, VARIADIC, TABLE)
            check_type_oid(prorettype, f"{fctx} return type")
            for tid in (proargtypes or ()):
                check_type_oid(tid, f"{fctx} arg type")
            for tid in (proallargtypes or ()):
                check_type_oid(tid, f"{fctx} all-arg type")

            # Check parameter names
            for argname in (proargnames or ()):
                if argname:
                    ahits = find_forbidden_location_identifier(argname)
                    if ahits:
                        violations.append(
                            f"[Layer 1 Identifier] {fctx} param {argname!r} matches {ahits}"
                        )

            # Check ALL proconfig entries (search_path AND non-search_path GUCs [P1-5])
            for cfg in (proconfig or ()):
                violations.extend(audit_guc_setting(cfg, f"{fctx} proconfig"))

            # Check parameter default expressions (ZERO legacy pins)
            if arg_defaults:
                violations.extend(
                    audit_sql(arg_defaults, context=f"{fctx} argdefaults")
                )

            # Check prosrc with exact SHA-256 + prosecdef legacy pins
            # (Verified pgcrypto C symbol names are exact-pinned in ALLOWED_PGCRYPTO_FUNCTIONS.)
            if prosrc and not is_verified_pgcrypto:
                sha = hashlib.sha256(prosrc.encode("utf-8")).hexdigest()
                pin_key = (nspname, proname, identity_args, bool(prosecdef), sha)
                if (
                    pin_key in LEGACY_INVARIANT_A_PINS
                    or pin_key in LEGACY_INVARIANT_B_PINS
                    or pin_key in LEGACY_INVARIANT_C_PINS
                ):
                    matched_pins.add(pin_key)
                violations.extend(
                    audit_sql(
                        prosrc,
                        context=f"{fctx} prosrc",
                        pin_key=pin_key,
                    )
                )

            # Check SQL-standard BEGIN ATOMIC / RETURN bodies (ZERO legacy pins)
            if has_sqlbody and funcdef_sqlbody:
                violations.extend(
                    audit_sql(
                        funcdef_sqlbody,
                        context=f"{fctx} prosqlbody",
                    )
                )

        # ── 12. Custom Operators & Casts ───────────────────────────────────
        cur.execute(
            f"SELECT n.nspname, o.oprname, o.oprleft, o.oprright, o.oprresult "
            f"FROM pg_catalog.pg_operator o "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, o.oprname"
        )
        for nspname, oprname, oprleft, oprright, oprresult in cur.fetchall():
            octx = f"operator {nspname}.{oprname}"
            violations.append(f"[Layer 1 Operator] forbidden custom {octx}")
            for tid in (oprleft, oprright, oprresult):
                if tid:
                    check_type_oid(tid, octx)

        cur.execute(
            "SELECT c.oid, c.castsource, c.casttarget, c.castfunc "
            "FROM pg_catalog.pg_cast c "
            "WHERE c.oid >= 16384 "
            "ORDER BY c.oid"
        )
        for coid, csrc, ctgt, _cfunc in cur.fetchall():
            cctx = f"cast oid={coid}"
            violations.append(f"[Layer 1 Cast] forbidden custom {cctx}")
            check_type_oid(csrc, f"{cctx} source")
            check_type_oid(ctgt, f"{cctx} target")

        # ── 12b. Custom Transforms, Access Methods, Opclasses, Opfamilies,
        #         Conversions, Text Search Objects, Subscriptions, Large Objects,
        #         and Security Labels (R2 [P0-3]) ───────────────────────────
        cur.execute(
            "SELECT tr.oid, tr.trftype, coalesce(l.lanname, tr.trflang::text) "
            "FROM pg_catalog.pg_transform tr "
            "LEFT JOIN pg_catalog.pg_language l ON l.oid = tr.trflang "
            "WHERE tr.oid >= 16384 "
            "ORDER BY tr.oid"
        )
        for troid, trftype, lanname in cur.fetchall():
            trctx = f"transform oid={troid} (lang={lanname})"
            violations.append(f"[Layer 1 Transform] forbidden custom {trctx}")
            check_type_oid(trftype, trctx)

        cur.execute(
            "SELECT am.oid, am.amname, am.amtype "
            "FROM pg_catalog.pg_am am "
            "WHERE am.oid >= 16384 "
            "ORDER BY am.oid"
        )
        for amoid, amname, amtype in cur.fetchall():
            violations.append(
                f"[Layer 1 Access Method] forbidden custom access method {amname!r} (type={amtype!r}, oid={amoid})"
            )

        cur.execute(
            "SELECT n.nspname, oc.opcname, oc.opcintype, oc.oid "
            "FROM pg_catalog.pg_opclass oc "
            "JOIN pg_catalog.pg_namespace n ON n.oid = oc.opcnamespace "
            "WHERE oc.oid >= 16384 "
            "ORDER BY n.nspname, oc.opcname, oc.oid"
        )
        for nspname, opcname, opcintype, ocoid in cur.fetchall():
            octx = f"opclass {nspname}.{opcname} (oid={ocoid})"
            violations.append(f"[Layer 1 Opclass] forbidden custom {octx}")
            if opcintype:
                check_type_oid(opcintype, octx)

        cur.execute(
            "SELECT n.nspname, ofam.opfname, ofam.oid "
            "FROM pg_catalog.pg_opfamily ofam "
            "JOIN pg_catalog.pg_namespace n ON n.oid = ofam.opfnamespace "
            "WHERE ofam.oid >= 16384 "
            "ORDER BY n.nspname, ofam.opfname, ofam.oid"
        )
        for nspname, opfname, ofoid in cur.fetchall():
            violations.append(
                f"[Layer 1 Opfamily] forbidden custom opfamily {nspname}.{opfname} (oid={ofoid})"
            )

        cur.execute(
            "SELECT n.nspname, c.conname, c.oid "
            "FROM pg_catalog.pg_conversion c "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.connamespace "
            "WHERE c.oid >= 16384 "
            "ORDER BY n.nspname, c.conname, c.oid"
        )
        for nspname, conname, coid in cur.fetchall():
            violations.append(
                f"[Layer 1 Conversion] forbidden custom conversion {nspname}.{conname} (oid={coid})"
            )

        cur.execute(
            "SELECT n.nspname, col.collname, col.collprovider, col.colllocale, col.oid "
            "FROM pg_catalog.pg_collation col "
            "JOIN pg_catalog.pg_namespace n ON n.oid = col.collnamespace "
            "WHERE col.oid >= 16384 "
            "ORDER BY n.nspname, col.collname, col.oid"
        )
        for nspname, collname, collprovider, colllocale, coloid in cur.fetchall():
            violations.append(
                f"[Layer 1 Collation] forbidden custom collation {nspname}.{collname} "
                f"(provider={collprovider!r}, oid={coloid})"
            )
            chits = find_forbidden_location_identifier(collname)
            if chits:
                violations.append(
                    f"[Layer 1 Identifier] collation {nspname}.{collname} matches {chits}"
                )
            if colllocale:
                lhits = find_forbidden_location_identifier(colllocale)
                if lhits:
                    violations.append(
                        f"[Layer 1 Identifier] collation {nspname}.{collname} locale {colllocale!r} matches {lhits}"
                    )

        for ts_cat, ts_col, ts_ns, ts_label in (
            ("pg_ts_parser", "prsname", "prsnamespace", "text search parser"),
            ("pg_ts_dict", "dictname", "dictnamespace", "text search dictionary"),
            ("pg_ts_template", "tmplname", "tmplnamespace", "text search template"),
            ("pg_ts_config", "cfgname", "cfgnamespace", "text search configuration"),
        ):
            cur.execute(
                f"SELECT n.nspname, ts.{ts_col}, ts.oid "
                f"FROM pg_catalog.{ts_cat} ts "
                f"JOIN pg_catalog.pg_namespace n ON n.oid = ts.{ts_ns} "
                f"WHERE ts.oid >= 16384 "
                f"ORDER BY n.nspname, ts.{ts_col}, ts.oid"
            )
            for nspname, tsname, tsoid in cur.fetchall():
                violations.append(
                    f"[Layer 1 Text Search] forbidden custom {ts_label} {nspname}.{tsname} (oid={tsoid})"
                )

        cur.execute(
            "SELECT s.oid, s.subname FROM pg_catalog.pg_subscription s ORDER BY s.subname, s.oid"
        )
        for suboid, subname in cur.fetchall():
            violations.append(
                f"[Layer 1 Subscription] forbidden logical subscription {subname!r} (oid={suboid})"
            )

        cur.execute(
            "SELECT lo.oid FROM pg_catalog.pg_largeobject_metadata lo ORDER BY lo.oid"
        )
        for (looid,) in cur.fetchall():
            violations.append(
                f"[Layer 1 Large Object] forbidden large object oid={looid}"
            )

        cur.execute(
            "SELECT sl.classoid::regclass::text, sl.objoid, sl.objsubid, sl.provider, sl.label "
            "FROM pg_catalog.pg_seclabel sl "
            "ORDER BY sl.classoid, sl.objoid, sl.objsubid"
        )
        for cls_name, objoid, objsubid, provider, label in cur.fetchall():
            violations.append(
                f"[Layer 1 SecLabel] forbidden security label on {cls_name}({objoid},{objsubid}) "
                f"provider={provider!r} label={label!r}"
            )

        cur.execute(
            "SELECT sl.classoid::regclass::text, sl.objoid, sl.provider, sl.label "
            "FROM pg_catalog.pg_shseclabel sl "
            "ORDER BY sl.classoid, sl.objoid"
        )
        for cls_name, objoid, provider, label in cur.fetchall():
            violations.append(
                f"[Layer 1 Shared SecLabel] forbidden shared security label on {cls_name}({objoid}) "
                f"provider={provider!r} label={label!r}"
            )

        # ── 13. Constraints (CHECK, UNIQUE, PK, FK, EXCLUDE) ───────────────
        cur.execute(
            f"SELECT n.nspname, coalesce(c.relname, t.typname), con.conname, "
            f"       pg_catalog.pg_get_constraintdef(con.oid, true) "
            f"FROM pg_catalog.pg_constraint con "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = con.connamespace "
            f"LEFT JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
            f"LEFT JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, con.conname"
        )
        for nspname, objname, conname, condef in cur.fetchall():
            cctx = f"constraint {nspname}.{objname}.{conname}"
            chits = find_forbidden_location_identifier(conname)
            if chits:
                violations.append(f"[Layer 1 Identifier] {cctx} matches {chits}")
            violations.extend(audit_sql(condef or "", context=cctx))

        # ── 14. Column Defaults & Generated Columns (STORED + PG18 VIRTUAL) ─
        cur.execute(
            f"SELECT n.nspname, c.relname, a.attname, "
            f"       pg_catalog.pg_get_expr(d.adbin, d.adrelid) "
            f"FROM pg_catalog.pg_attrdef d "
            f"JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"JOIN pg_catalog.pg_attribute a "
            f"  ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
            f"WHERE {user_schema_filter} AND NOT a.attisdropped "
            f"ORDER BY n.nspname, c.relname, a.attnum"
        )
        for nspname, relname, attname, expr in cur.fetchall():
            violations.extend(
                audit_sql(
                    expr or "", context=f"attrdef {nspname}.{relname}.{attname}"
                )
            )

        # ── 14b. Partitioned Table Key Expressions & Child Partition Bounds ([P0-3])
        cur.execute(
            f"SELECT n.nspname, c.relname, "
            f"       pg_catalog.pg_get_expr(pt.partexprs, pt.partrelid) "
            f"FROM pg_catalog.pg_partitioned_table pt "
            f"JOIN pg_catalog.pg_class c ON c.oid = pt.partrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} AND pt.partexprs IS NOT NULL "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, partexprs in cur.fetchall():
            violations.extend(
                audit_sql(
                    partexprs or "",
                    context=f"partition expr {nspname}.{relname}",
                )
            )

        cur.execute(
            f"SELECT n.nspname, c.relname, "
            f"       pg_catalog.pg_get_expr(c.relpartbound, c.oid) "
            f"FROM pg_catalog.pg_class c "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} AND c.relpartbound IS NOT NULL "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, bound_expr in cur.fetchall():
            violations.extend(
                audit_sql(
                    bound_expr or "",
                    context=f"partition bound {nspname}.{relname}",
                )
            )

        # ── 15. Indexes (names, expressions, partial predicates) ───────────
        cur.execute(
            f"SELECT n.nspname, c.relname, pg_catalog.pg_get_indexdef(i.indexrelid) "
            f"FROM pg_catalog.pg_index i "
            f"JOIN pg_catalog.pg_class c ON c.oid = i.indexrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, c.relname"
        )
        for nspname, idxname, idxdef in cur.fetchall():
            ictx = f"index {nspname}.{idxname}"
            ihits = find_forbidden_location_identifier(idxname)
            if ihits:
                violations.append(f"[Layer 1 Identifier] {ictx} matches {ihits}")
            violations.extend(audit_sql(idxdef or "", context=ictx))

        # ── 15b. Extended Statistics Objects (pg_statistic_ext.stxexprs) ───
        cur.execute(
            f"SELECT n.nspname, sx.stxname, c.relname, "
            f"       CASE WHEN sx.stxexprs IS NOT NULL "
            f"            THEN pg_catalog.pg_get_expr(sx.stxexprs, sx.stxrelid) END "
            f"FROM pg_catalog.pg_statistic_ext sx "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = sx.stxnamespace "
            f"JOIN pg_catalog.pg_class c ON c.oid = sx.stxrelid "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, sx.stxname"
        )
        for nspname, stxname, relname, stxexprs in cur.fetchall():
            sctx = f"statistics {nspname}.{stxname} on {relname}"
            shits = find_forbidden_location_identifier(stxname)
            if shits:
                violations.append(f"[Layer 1 Identifier] {sctx} matches {shits}")
            if stxexprs:
                violations.extend(audit_sql(stxexprs, context=sctx))

        # ── 16. RLS Policies ───────────────────────────────────────────────
        cur.execute(
            f"SELECT n.nspname, c.relname, pol.polname, "
            f"       pg_catalog.pg_get_expr(pol.polqual, pol.polrelid), "
            f"       pg_catalog.pg_get_expr(pol.polwithcheck, pol.polrelid) "
            f"FROM pg_catalog.pg_policy pol "
            f"JOIN pg_catalog.pg_class c ON c.oid = pol.polrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, c.relname, pol.polname"
        )
        for nspname, relname, polname, polqual, polwithcheck in cur.fetchall():
            pctx = f"policy {nspname}.{relname}.{polname}"
            phits = find_forbidden_location_identifier(polname)
            if phits:
                violations.append(f"[Layer 1 Identifier] {pctx} matches {phits}")
            if polqual:
                violations.extend(audit_sql(polqual, context=f"{pctx} USING"))
            if polwithcheck:
                violations.extend(
                    audit_sql(polwithcheck, context=f"{pctx} WITH CHECK")
                )

        # ── 17. Triggers (names, WHEN quals, trigger arguments) ────────────
        cur.execute(
            f"SELECT n.nspname, c.relname, t.tgname, t.tgisinternal, "
            f"       pg_catalog.pg_get_triggerdef(t.oid, true), "
            f"       fn_ns.nspname "
            f"FROM pg_catalog.pg_trigger t "
            f"JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid "
            f"JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            f"JOIN pg_catalog.pg_proc fn ON fn.oid = t.tgfoid "
            f"JOIN pg_catalog.pg_namespace fn_ns ON fn_ns.oid = fn.pronamespace "
            f"WHERE {user_schema_filter} "
            f"ORDER BY n.nspname, c.relname, t.tgname"
        )
        for nspname, relname, tgname, is_internal, tgdef, fn_nsp in cur.fetchall():
            tctx = f"trigger {nspname}.{relname}.{tgname}"
            if is_internal:
                if fn_nsp != "pg_catalog":
                    violations.append(
                        f"[Layer 1 Trigger] internal trigger {tctx} calls non-pg_catalog {fn_nsp!r}"
                    )
                continue
            thits = find_forbidden_location_identifier(tgname)
            if thits:
                violations.append(f"[Layer 1 Identifier] {tctx} matches {thits}")
            violations.extend(
                audit_sql(tgdef or "", context=tctx, kind="trigger")
            )

        # ── 17b. Logical Publications & Row-Filter Expressions ([P0-3]) ────
        cur.execute("SELECT pubname FROM pg_catalog.pg_publication ORDER BY pubname")
        for (pubname,) in cur.fetchall():
            violations.append(f"[Layer 1 Publication] forbidden publication {pubname!r}")
            phits = find_forbidden_location_identifier(pubname)
            if phits:
                violations.append(
                    f"[Layer 1 Identifier] publication {pubname!r} matches {phits}"
                )

        cur.execute(
            "SELECT pub.pubname, n.nspname, c.relname, "
            "       pg_catalog.pg_get_expr(pr.prqual, pr.prrelid) "
            "FROM pg_catalog.pg_publication_rel pr "
            "JOIN pg_catalog.pg_publication pub ON pub.oid = pr.prpubid "
            "JOIN pg_catalog.pg_class c ON c.oid = pr.prrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE pr.prqual IS NOT NULL "
            "ORDER BY pub.pubname, n.nspname, c.relname"
        )
        for pubname, nspname, relname, prqual in cur.fetchall():
            violations.extend(
                audit_sql(
                    prqual or "",
                    context=f"publication {pubname} filter on {nspname}.{relname}",
                )
            )

        # ── 18. SQL Comments (pg_description across user + information_schema
        #        of ANY oid, plus pg_shdescription for databases/roles [P2-6])
        cur.execute(
            "SELECT d.classoid::regclass::text, d.objoid, d.objsubid, d.description "
            "FROM pg_catalog.pg_description d "
            "WHERE NOT ("
            "      d.objoid < 16384 AND ("
            "          EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_class c "
            "              JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "              WHERE d.classoid = 'pg_catalog.pg_class'::regclass "
            "                AND c.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_proc p "
            "              JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "              WHERE d.classoid = 'pg_catalog.pg_proc'::regclass "
            "                AND p.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_type t "
            "              JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            "              WHERE d.classoid = 'pg_catalog.pg_type'::regclass "
            "                AND t.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_operator o "
            "              JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
            "              WHERE d.classoid = 'pg_catalog.pg_operator'::regclass "
            "                AND o.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR EXISTS ("
            "              SELECT 1 FROM pg_catalog.pg_namespace n "
            "              WHERE d.classoid = 'pg_catalog.pg_namespace'::regclass "
            "                AND n.oid = d.objoid AND n.nspname = 'pg_catalog'"
            "          ) OR d.classoid IN ("
            "              'pg_catalog.pg_cast'::regclass,"
            "              'pg_catalog.pg_am'::regclass,"
            "              'pg_catalog.pg_opclass'::regclass,"
            "              'pg_catalog.pg_opfamily'::regclass,"
            "              'pg_catalog.pg_conversion'::regclass,"
            "              'pg_catalog.pg_collation'::regclass,"
            "              'pg_catalog.pg_ts_config'::regclass,"
            "              'pg_catalog.pg_ts_dict'::regclass,"
            "              'pg_catalog.pg_ts_parser'::regclass,"
            "              'pg_catalog.pg_ts_template'::regclass,"
            "              'pg_catalog.pg_language'::regclass"
            "          )"
            "      )"
            ") "
            "ORDER BY d.classoid, d.objoid, d.objsubid"
        )
        for cls_name, objoid, objsubid, desc in cur.fetchall():
            dhits = find_forbidden_comment_terms(desc or "")
            if dhits:
                violations.append(
                    f"[Layer 1 Comment] {cls_name}({objoid},{objsubid}) matches {dhits}"
                )

        cur.execute(
            "SELECT d.classoid::regclass::text, d.objoid, d.description "
            "FROM pg_catalog.pg_shdescription d "
            "ORDER BY d.classoid, d.objoid"
        )
        for cls_name, objoid, desc in cur.fetchall():
            dhits = find_forbidden_comment_terms(desc or "")
            if dhits:
                violations.append(
                    f"[Layer 1 Shared Comment] {cls_name}({objoid}) matches {dhits}"
                )

        # ── 19. Database / Role Default Settings (pg_db_role_setting [P1-5])
        cur.execute(
            "SELECT coalesce(d.datname, '*'), coalesce(r.rolname, '*'), s.setconfig "
            "FROM pg_catalog.pg_db_role_setting s "
            "LEFT JOIN pg_catalog.pg_database d ON d.oid = s.setdatabase "
            "LEFT JOIN pg_catalog.pg_roles r ON r.oid = s.setrole"
        )
        for datname, rolname, setconfig in cur.fetchall():
            for cfg in (setconfig or ()):
                violations.extend(
                    audit_guc_setting(
                        cfg, f"pg_db_role_setting({datname},{rolname})"
                    )
                )

        # ── 20. Anti-Pollution Checks on pg_catalog, information_schema,
        #        pg_toast, and pg_toast_temp_% ([P0-1])
        # In PostgreSQL 18, all initdb-created objects in pg_catalog and
        # information_schema have oid < 16384 (FirstNormalObjectId). ANY object
        # with oid >= 16384 in either system schema is unconditionally forbidden.
        # In pg_toast and pg_toast_temp_%, ONLY genuine PG18 TOAST tables
        # (relkind = 't'), their auto-generated TOAST row-types (typtype = 'c'
        # linked to relkind = 't'), and their unique (chunk_id, chunk_seq) TOAST
        # indexes (relkind = 'i', indkey = '1 2', relname = tbl || '_index') are
        # permitted; ANY other object is unconditionally forbidden.
        toast_schema_filter = "(n.nspname = 'pg_toast' OR n.nspname LIKE 'pg\\_toast\\_temp\\_%')"

        cur.execute(
            "SELECT n.nspname, c.relname, c.relkind, c.oid "
            "FROM pg_catalog.pg_class c "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') AND c.oid >= 16384) "
            f"   OR ({toast_schema_filter} AND c.relkind NOT IN ('t', 'i')) "
            "ORDER BY n.nspname, c.relname"
        )
        for nspname, relname, relkind, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user relation {nspname}.{relname} ({relkind}, oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, p.proname, l.lanname, p.oid "
            "FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') AND p.oid >= 16384) "
            f"   OR {toast_schema_filter} "
            "ORDER BY n.nspname, p.proname"
        )
        for nspname, proname, lanname, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user function {nspname}.{proname} ({lanname}, oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, t.typname, t.typtype, t.oid "
            "FROM pg_catalog.pg_type t "
            "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') AND t.oid >= 16384) "
            f"   OR ({toast_schema_filter} "
            "       AND NOT ("
            "           t.typtype = 'c' "
            "           AND EXISTS ("
            "               SELECT 1 FROM pg_catalog.pg_class c "
            "               WHERE c.oid = t.typrelid "
            "                 AND c.relkind = 't' "
            "                 AND c.relnamespace = t.typnamespace "
            "                 AND c.relname = t.typname"
            "           )"
            "       )) "
            "ORDER BY n.nspname, t.typname"
        )
        for nspname, typname, typtype, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user type {nspname}.{typname} ({typtype}, oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, r.rulename, r.oid "
            "FROM pg_catalog.pg_rewrite r "
            "JOIN pg_catalog.pg_class c ON c.oid = r.ev_class "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') AND r.oid >= 16384) "
            f"   OR {toast_schema_filter} "
            "ORDER BY n.nspname, c.relname, r.rulename"
        )
        for nspname, relname, rulename, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user rule {nspname}.{relname}.{rulename} (oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, coalesce(c.relname, t.typname), con.conname, con.oid "
            "FROM pg_catalog.pg_constraint con "
            "JOIN pg_catalog.pg_namespace n ON n.oid = con.connamespace "
            "LEFT JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
            "LEFT JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') AND con.oid >= 16384) "
            f"   OR {toast_schema_filter} "
            "ORDER BY n.nspname, con.conname"
        )
        for nspname, objname, conname, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user constraint {nspname}.{objname}.{conname} (oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, a.attname, d.oid "
            "FROM pg_catalog.pg_attrdef d "
            "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "JOIN pg_catalog.pg_attribute a "
            "  ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') AND d.oid >= 16384) "
            f"   OR {toast_schema_filter} "
            "ORDER BY n.nspname, c.relname, a.attnum"
        )
        for nspname, relname, attname, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user attrdef {nspname}.{relname}.{attname} (oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, i.indexrelid "
            "FROM pg_catalog.pg_index i "
            "JOIN pg_catalog.pg_class c ON c.oid = i.indexrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "JOIN pg_catalog.pg_class tbl ON tbl.oid = i.indrelid "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') AND i.indexrelid >= 16384) "
            f"   OR ({toast_schema_filter} "
            "       AND NOT ("
            "           c.relkind = 'i' "
            "           AND tbl.relkind = 't' "
            "           AND tbl.relnamespace = c.relnamespace "
            "           AND c.relname = tbl.relname || '_index' "
            "           AND i.indisunique "
            "           AND i.indexprs IS NULL "
            "           AND i.indpred IS NULL "
            "           AND i.indkey::text = '1 2'"
            "       )) "
            "ORDER BY n.nspname, c.relname"
        )
        for nspname, idxname, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user index {nspname}.{idxname} (oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, o.oprname, o.oid "
            "FROM pg_catalog.pg_operator o "
            "JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
            "WHERE (n.nspname IN ('pg_catalog', 'information_schema') AND o.oid >= 16384) "
            f"   OR {toast_schema_filter} "
            "ORDER BY n.nspname, o.oprname"
        )
        for nspname, oprname, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user operator {nspname}.{oprname} (oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, sx.stxname, cn.nspname, c.relname, sx.oid "
            "FROM pg_catalog.pg_statistic_ext sx "
            "JOIN pg_catalog.pg_namespace n ON n.oid = sx.stxnamespace "
            "JOIN pg_catalog.pg_class c ON c.oid = sx.stxrelid "
            "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
            "WHERE ((n.nspname IN ('pg_catalog', 'information_schema') "
            "        OR cn.nspname IN ('pg_catalog', 'information_schema')) "
            "       AND sx.oid >= 16384) "
            f"   OR {toast_schema_filter} "
            "   OR cn.nspname = 'pg_toast' "
            "   OR cn.nspname LIKE 'pg\\_toast\\_temp\\_%' "
            "ORDER BY n.nspname, sx.stxname"
        )
        for nspname, stxname, relnsp, relname, oid in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] user statistics {nspname}.{stxname} "
                f"on {relnsp}.{relname} (oid={oid})"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, t.tgname "
            "FROM pg_catalog.pg_trigger t "
            "JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') "
            "   OR n.nspname LIKE 'pg\\_toast\\_temp\\_%'"
        )
        for nspname, relname, tgname in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] trigger {tgname} on {nspname}.{relname}"
            )

        cur.execute(
            "SELECT n.nspname, c.relname, pol.polname "
            "FROM pg_catalog.pg_policy pol "
            "JOIN pg_catalog.pg_class c ON c.oid = pol.polrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname IN ('pg_catalog', 'information_schema', 'pg_toast') "
            "   OR n.nspname LIKE 'pg\\_toast\\_temp\\_%'"
        )
        for nspname, relname, polname in cur.fetchall():
            violations.append(
                f"[Layer 1 System Pollution] policy {polname} on {nspname}.{relname}"
            )

        # Enforce exact column allowlist on the 4 built-in information_schema tables
        # (catches `ALTER TABLE information_schema.sql_features ADD COLUMN ...`,
        # which keeps pg_class.oid < 16384!), audit relation names (catches in-place
        # `ALTER VIEW information_schema.<v> RENAME TO ...` [P1-5]), and check all columns.
        cur.execute(
            "SELECT c.relname, c.relkind, c.oid "
            "FROM pg_catalog.pg_class c "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = 'information_schema' "
            "  AND c.relkind IN ('r', 'p', 'v', 'm', 'f')"
        )
        for relname, relkind, reloid in cur.fetchall():
            rel_hits = find_forbidden_location_identifier(relname)
            if rel_hits:
                violations.append(
                    f"[Layer 1 System Pollution] information_schema.{relname} matches {rel_hits}"
                )
            if relkind in ("r", "p", "m", "f") and relname not in ALLOWED_INFORMATION_SCHEMA_TABLES:
                violations.append(
                    f"[Layer 1 System Pollution] unapproved table information_schema.{relname}"
                )
            expected_cols = ALLOWED_INFORMATION_SCHEMA_TABLES.get(relname) if relkind == "r" else None
            for attname, atttypid in rel_attrs.get(reloid, ()):
                if expected_cols is not None and attname not in expected_cols:
                    violations.append(
                        f"[Layer 1 System Pollution] unexpected column information_schema.{relname}.{attname}"
                    )
                check_type_oid(atttypid, f"information_schema.{relname}.{attname}")
                bases = unwrap_base_types(atttypid)
                if any(t in JSON_BASE_TYPES for _, t in bases):
                    violations.append(
                        f"[Layer 1 System Pollution] json/jsonb column information_schema.{relname}.{attname}"
                    )
                col_hits = find_forbidden_location_identifier(attname)
                if col_hits:
                    violations.append(
                        f"[Layer 1 System Pollution] information_schema.{relname}.{attname} matches {col_hits}"
                    )

        # ── 20b. In-Place pg_catalog & information_schema Mutation Guards (ALL OIDs)
        # Superusers can mutate pg_catalog / information_schema functions, views,
        # and domains in-place (ALTER FUNCTION / CREATE OR REPLACE / ALTER DOMAIN)
        # while preserving oid < 16384.
        # 1. pg_catalog oid < 16384 function posture & body/default audit ([P0-1]):
        #    - LANGUAGE c: ONLY the 89 stock PG18 handlers (3 plpgsql + 2 snowball
        #      + 84 pg_conversion in ALLOWED_PG_CONVERSION_LIBS), all with
        #      prokind='f', prosecdef=false, proconfig IS NULL, proargdefaults IS NULL,
        #      prosqlbody IS NULL.
        #    - LANGUAGE sql: ONLY the closed 50-entry ALLOWED_PG_CATALOG_SQL_FUNCTIONS
        #      allowlist, all with prokind='f', prosecdef=false, proconfig IS NULL,
        #      proargdefaults IS NULL, AND full Layer 2 body audit (with exact
        #      token bounds for the 3 stock geometric/network prosqlbody wrappers).
        #    - LANGUAGE internal: prosecdef=false, proconfig IS NULL, prosqlbody IS NULL,
        #      AND audit pg_get_expr(proargdefaults, 0) whenever proargdefaults IS NOT NULL.
        #    - Any other language (plpgsql, etc.) is unconditionally forbidden.
        cur.execute(
            "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosecdef, p.probin, "
            "       p.prosrc, p.proconfig, "
            "       p.prosqlbody IS NOT NULL AS has_sqlbody, "
            "       pg_catalog.pg_get_function_arguments(p.oid) AS func_args, "
            "       CASE WHEN p.proargdefaults IS NOT NULL "
            "            THEN pg_catalog.pg_get_expr(p.proargdefaults, 0) END AS arg_defaults, "
            "       CASE WHEN l.lanname = 'sql' AND p.prokind IN ('f', 'p') AND p.prosqlbody IS NOT NULL "
            "            THEN pg_catalog.pg_get_functiondef(p.oid) END AS funcdef_sqlbody, "
            "       EXISTS ("
            "           SELECT 1 FROM pg_catalog.pg_depend dep "
            "           JOIN pg_catalog.pg_extension ext ON ext.oid = dep.refobjid "
            "           WHERE dep.classid = 'pg_catalog.pg_proc'::regclass "
            "             AND dep.objid = p.oid "
            "             AND dep.refclassid = 'pg_catalog.pg_extension'::regclass "
            "             AND dep.deptype = 'e' "
            "             AND ext.extname = 'plpgsql'"
            "       ) AS owned_by_plpgsql, "
            "       EXISTS ("
            "           SELECT 1 FROM pg_catalog.pg_conversion conv "
            "           WHERE conv.conproc = p.oid AND conv.oid < 16384"
            "       ) AS is_pg_conversion "
            "FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
            "WHERE n.nspname = 'pg_catalog' "
            "  AND p.oid < 16384 "
            "  AND ("
            "      l.lanname <> 'internal' "
            "      OR p.prosecdef "
            "      OR p.proconfig IS NOT NULL "
            "      OR p.proargdefaults IS NOT NULL "
            "      OR p.prosqlbody IS NOT NULL"
            "  ) "
            "ORDER BY p.proname, p.oid"
        )
        for (
            poid,
            proname,
            prokind,
            lanname,
            prosecdef,
            probin,
            prosrc,
            proconfig,
            has_sqlbody,
            func_args,
            arg_defaults,
            funcdef_sqlbody,
            owned_by_plpgsql,
            is_pg_conversion,
        ) in cur.fetchall():
            pctx = f"pg_catalog.{proname}({func_args or ''}) (oid={poid})"
            if prosecdef:
                violations.append(
                    f"[Layer 1 System Pollution] {pctx} must not be SECURITY DEFINER"
                )
            if proconfig is not None:
                violations.append(
                    f"[Layer 1 System Pollution] {pctx} has unexpected proconfig {proconfig!r}"
                )
            if arg_defaults is not None:
                violations.extend(
                    audit_sql(arg_defaults, context=f"{pctx} argdefaults")
                )

            if lanname == "internal":
                if has_sqlbody:
                    violations.append(
                        f"[Layer 1 System Pollution] {pctx} has unexpected prosqlbody"
                    )
            elif lanname == "c":
                is_verified_c = (
                    (
                        bool(owned_by_plpgsql)
                        and probin == "$libdir/plpgsql"
                        and (proname, prosrc or "") in ALLOWED_PLPGSQL_PG_CATALOG_FUNCTIONS
                    )
                    or (
                        probin == "$libdir/dict_snowball"
                        and (proname, prosrc or "") in ALLOWED_SNOWBALL_PG_CATALOG_FUNCTIONS
                    )
                    or (
                        bool(is_pg_conversion)
                        and (proname, prosrc or "", probin or "") in ALLOWED_PG_CONVERSION_HANDLERS
                    )
                )
                if not is_verified_c:
                    violations.append(
                        f"[Layer 1 System Pollution] {pctx} has unapproved C handler "
                        f"(probin={probin!r}, prosrc={prosrc!r})"
                    )
                if prokind != "f":
                    violations.append(
                        f"[Layer 1 System Pollution] {pctx} C handler has invalid prokind {prokind!r}"
                    )
                if arg_defaults is not None:
                    violations.append(
                        f"[Layer 1 System Pollution] {pctx} C handler must not have argdefaults"
                    )
                if has_sqlbody:
                    violations.append(
                        f"[Layer 1 System Pollution] {pctx} C handler must not have prosqlbody"
                    )
            elif lanname == "sql":
                sig = (proname, func_args or "")
                if prokind != "f":
                    violations.append(
                        f"[Layer 1 System Pollution] {pctx} SQL builtin has invalid prokind {prokind!r}"
                    )
                if arg_defaults is not None:
                    violations.append(
                        f"[Layer 1 System Pollution] {pctx} SQL builtin must not have argdefaults"
                    )
                if sig not in ALLOWED_PG_CATALOG_SQL_FUNCTIONS:
                    violations.append(
                        f"[Layer 1 System Pollution] {pctx} is not an allowed PG18 pg_catalog SQL function"
                    )
                if sig in PG_CATALOG_STOCK_SPATIAL_SQL_WRAPPERS:
                    if prosrc or not has_sqlbody:
                        violations.append(
                            f"[Layer 1 System Pollution] {pctx} stock wrapper must keep empty prosrc and prosqlbody"
                        )
                    if prosrc:
                        violations.extend(audit_sql(prosrc, context=f"{pctx} prosrc"))
                    if has_sqlbody and funcdef_sqlbody:
                        violations.extend(
                            audit_sql(
                                funcdef_sqlbody,
                                context=f"{pctx} prosqlbody",
                                allowed_a_tokens=PG_CATALOG_STOCK_SPATIAL_SQL_WRAPPERS[sig],
                            )
                        )
                else:
                    if prosrc:
                        violations.extend(audit_sql(prosrc, context=f"{pctx} prosrc"))
                    if has_sqlbody and funcdef_sqlbody:
                        violations.extend(
                            audit_sql(funcdef_sqlbody, context=f"{pctx} prosqlbody")
                        )
            else:
                violations.append(
                    f"[Layer 1 System Pollution] {pctx} has forbidden language {lanname!r}"
                )
                if prosrc:
                    violations.extend(audit_sql(prosrc, context=f"{pctx} prosrc"))

        # 1b. pg_catalog oid < 16384 mixed spatial/non-spatial overload closure ([P0-1]),
        #     proname/proargnames identifier audit ([P1-1 / P2-1]), and LANGUAGE internal
        #     rename & C-symbol aliasing audit:
        for row in pg_catalog_all_rows:
            (
                poid,
                pname,
                _prokind,
                lanname,
                sym,
                proargnames,
                touches,
                _agg_id_args,
                _arg_typnames,
                _has_allargtypes,
            ) = row

            # [P1-1 / P2-1] Audit proname & proargnames across ALL pg_catalog oid < 16384 routines
            phits = find_forbidden_location_identifier(pname)
            if phits:
                is_allowed_stock_name = (
                    (lanname == "internal" and (pname, sym) in ALLOWED_PG_CATALOG_LOC_PRONAMES)
                    or (
                        set(phits) <= {"inet", "cidr", "macaddr", "macaddr8"}
                        and touches
                    )
                )
                if not is_allowed_stock_name:
                    violations.append(
                        f"[Layer 1 System Pollution] pg_catalog.{pname} (oid={poid}) name matches {phits}"
                    )
            for argname in (proargnames or ()):
                if not argname:
                    continue
                ahits = find_forbidden_location_identifier(argname)
                if ahits and (pname, sym, argname) not in ALLOWED_PG_CATALOG_LOC_PROARGNAMES:
                    violations.append(
                        f"[Layer 1 System Pollution] pg_catalog.{pname} (oid={poid}) "
                        f"param {argname!r} matches {ahits}"
                    )

        # [P0-1] Emit closed mixed spatial/non-spatial overload & required blocker findings
        violations.extend(mixed_overload_violations)

        # LANGUAGE internal rename & C-symbol aliasing ([P0-1]):
        for poid, proname, prokind, prosrc, touches in pg_catalog_internal_rows:
            if _is_forbidden_internal_prosrc(prosrc):
                if not _is_static_layer2_banned_name(proname):
                    violations.append(
                        f"[Layer 1 System Pollution] pg_catalog.{proname} (oid={poid}) "
                        f"aliases forbidden internal symbol {prosrc!r}"
                    )
            elif (
                prokind == "f"
                and not touches
                and prosrc in dynamic_spatial_prosrcs
                and not _is_static_layer2_banned_name(proname)
                and normalize_ident(proname) not in dynamic_forbidden_a
                and normalize_ident(proname).lstrip("_") not in dynamic_forbidden_a
            ):
                violations.append(
                    f"[Layer 1 System Pollution] pg_catalog.{proname} (oid={poid}) "
                    f"aliases forbidden spatial/network internal symbol {prosrc!r}"
                )

        # 2. Audit EVERY information_schema function, domain, and view regardless of OID!
        cur.execute(
            "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosecdef, p.prosrc, "
            "       p.prosqlbody IS NOT NULL AS has_sqlbody, "
            "       p.prorettype, p.proargtypes::oid[], p.proallargtypes, "
            "       p.proargnames, p.proconfig, "
            "       p.proargdefaults IS NOT NULL AS has_defaults, "
            "       CASE WHEN p.prokind IN ('f', 'p') AND p.prosqlbody IS NOT NULL "
            "            THEN pg_catalog.pg_get_functiondef(p.oid) END "
            "FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
            "WHERE n.nspname = 'information_schema' "
            "ORDER BY p.proname, p.oid"
        )
        for (
            _poid,
            proname,
            prokind,
            lanname,
            prosecdef,
            prosrc,
            has_sqlbody,
            prorettype,
            proargtypes,
            proallargtypes,
            proargnames,
            proconfig,
            has_defaults,
            funcdef_sqlbody,
        ) in cur.fetchall():
            ictx = f"information_schema.{proname}"
            fn_hits = find_forbidden_location_identifier(proname)
            if fn_hits:
                violations.append(
                    f"[Layer 1 System Pollution] {ictx} name matches {fn_hits}"
                )
            if prokind != "f" or lanname != "sql" or not proname.startswith("_pg_"):
                violations.append(
                    f"[Layer 1 System Pollution] invalid information_schema function {ictx} "
                    f"(kind={prokind!r}, lang={lanname!r})"
                )
            if prosecdef:
                violations.append(
                    f"[Layer 1 System Pollution] {ictx} must not be SECURITY DEFINER"
                )
            if proconfig is not None:
                violations.append(
                    f"[Layer 1 System Pollution] {ictx} has unexpected proconfig {proconfig!r}"
                )
            if has_defaults:
                violations.append(
                    f"[Layer 1 System Pollution] {ictx} has unexpected parameter defaults"
                )
            for argname in (proargnames or ()):
                if argname:
                    ahits = find_forbidden_location_identifier(argname)
                    if ahits:
                        violations.append(
                            f"[Layer 1 System Pollution] {ictx} param {argname!r} matches {ahits}"
                        )
            check_type_oid(prorettype, f"{ictx} return type")
            for tid in (proargtypes or ()):
                check_type_oid(tid, f"{ictx} arg type")
            for tid in (proallargtypes or ()):
                check_type_oid(tid, f"{ictx} all-arg type")
            if prosrc:
                violations.extend(audit_sql(prosrc, context=f"{ictx} prosrc"))
            if has_sqlbody and funcdef_sqlbody:
                violations.extend(audit_sql(funcdef_sqlbody, context=f"{ictx} prosqlbody"))

        cur.execute(
            "SELECT t.typname, "
            "       CASE WHEN t.typdefaultbin IS NOT NULL "
            "            THEN pg_catalog.pg_get_expr(t.typdefaultbin, 0) END, "
            "       t.typdefault "
            "FROM pg_catalog.pg_type t "
            "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
            "WHERE n.nspname = 'information_schema' AND t.typtype = 'd' "
            "ORDER BY t.typname"
        )
        for typname, typdef_expr, typdef_raw in cur.fetchall():
            dom_hits = find_forbidden_location_identifier(typname)
            if dom_hits:
                violations.append(
                    f"[Layer 1 System Pollution] information_schema domain {typname} matches {dom_hits}"
                )
            if typdef_expr is not None or typdef_raw is not None:
                norm_expr = " ".join((typdef_expr or "").split())
                norm_raw = " ".join((typdef_raw or "").split())
                is_builtin_ts_default = (
                    typname == "time_stamp"
                    and (not norm_expr or norm_expr in INFORMATION_SCHEMA_TIMESTAMP_DEFAULTS)
                    and (not norm_raw or norm_raw in INFORMATION_SCHEMA_TIMESTAMP_DEFAULTS)
                )
                if not is_builtin_ts_default:
                    violations.append(
                        f"[Layer 1 System Pollution] information_schema domain {typname} has forbidden DEFAULT"
                    )
                if typdef_expr:
                    violations.extend(
                        audit_sql(typdef_expr, context=f"information_schema domain {typname}")
                    )

        cur.execute(
            "SELECT c.relname, pg_catalog.pg_get_viewdef(c.oid, true) "
            "FROM pg_catalog.pg_class c "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = 'information_schema' AND c.relkind = 'v' "
            "ORDER BY c.relname"
        )
        for relname, viewdef in cur.fetchall():
            allowed_exec = (
                INFORMATION_SCHEMA_ALLOWED_EXECUTE_STRINGS
                if relname in INFORMATION_SCHEMA_EXECUTE_LITERAL_VIEWS
                else frozenset()
            )
            violations.extend(
                audit_sql(
                    viewdef or "",
                    context=f"information_schema view {relname}",
                    allowed_execute_literals=allowed_exec,
                )
            )

    return violations, matched_pins


# ── Migration Source Helper (Zero-DB Pre-Verification of Landed 0001..0156) ──

_MIGRATION_FILENAME_RE = re.compile(r"^[0-9]{4}_.*\.sql$")


def _discover_migration_sql_files(
    migrations_dir: pathlib.Path = MIGRATIONS_DIR,
) -> list[pathlib.Path]:
    """Return every ``*.sql`` file in ``migrations_dir`` (matching ``db/apply_harness.py:68``),
    failing closed if any file does not match ``^[0-9]{4}_.*\\.sql$`` ([P2-6])."""
    paths = sorted(migrations_dir.glob("*.sql"))
    bad = [p.name for p in paths if not _MIGRATION_FILENAME_RE.match(p.name)]
    if bad:
        raise AssertionError(
            f"Unnumbered or malformed migration SQL file(s) in {migrations_dir}: {bad!r}"
        )
    return paths


def _extract_final_migration_functions() -> dict[tuple[str, str, str], tuple[str, str]]:
    """Extract final ``(schema, name, raw_args) -> (filename, prosrc)`` across
    all landed migrations ``db/migrations/*.sql`` without needing a DB."""
    funcs: dict[tuple[str, str, str], tuple[str, str]] = {}
    for path in _discover_migration_sql_files():
        raw = strip_comments(path.read_text(encoding="utf-8"))
        for m in re.finditer(
            r"\bCREATE\s+(?:OR\s+REPLACE\s+)?(?:FUNCTION|PROCEDURE)\s+([a-zA-Z0-9_.\"]+)\s*\(",
            raw,
            re.I,
        ):
            fullname = m.group(1).replace('"', "").casefold()
            sch, fn = fullname.split(".", 1) if "." in fullname else ("public", fullname)
            idx = m.end()
            depth, in_sq = 1, False
            while idx < len(raw) and depth > 0:
                ch = raw[idx]
                if ch == "'":
                    in_sq = not in_sq
                elif not in_sq:
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                idx += 1
            args = " ".join(raw[m.end() : idx - 1].split())
            j = idx
            prosrc: str | None = None
            while j < len(raw):
                dm = _DOLLAR_TAG_RE.match(raw, j)
                if dm:
                    tag = dm.group(0)
                    end = raw.find(tag, dm.end())
                    if end == -1:
                        break
                    prosrc = raw[dm.end() : end]
                    j = end + len(tag)
                    continue
                if raw[j] == ";":
                    break
                j += 1
            if prosrc is not None:
                funcs[(sch, fn, args)] = (path.name, prosrc)
    return funcs


# ── Zero-DB Pure-Python Unit Tests ───────────────────────────────────────────

class NoPersonLocationLiveInvariantsUnitTest(unittest.TestCase):
    """Pure-Python unit tests verifying the PG18 lexer, lexical literal decoder,
    Invariants A/B/C, fail-closed dynamic SQL posture, SHA-256 legacy pins,
    Layer 1 catalog queries, R1/R2/R3 attack payloads, and zero false positives
    across all 156 landed migrations."""

    def test_lexer_comments_whitespace_and_quotes(self):
        # Nested block comments + bare-CR line comment termination
        sql = "/* outer /* inner */ */ -- line\rSELECT '(0,0)'::point"
        toks = lex_pg_sql(sql)
        idents = [t.value.lower() for t in toks if t.kind == "IDENT"]
        self.assertEqual(idents, ["select", "point"])

        # Non-ASCII NBSP (\u00a0) is NOT ASCII whitespace in PG18 scan.l
        toks_nbsp = lex_pg_sql("SELECT \u00a0point")
        self.assertTrue(any("\u00a0" in t.value for t in toks_nbsp if t.kind == "IDENT"))

        # E'...' escape string with UTF-8 hex bytes, octal, \u, surrogate pairs, & newline continuation
        toks_e = lex_pg_sql(r"SELECT E'\x70\157'" "\n" r"'\u0069nt'")
        strs = [t.value for t in toks_e if t.kind == "STR"]
        self.assertEqual(strs, ["point"])

        # U&'...' with custom UESCAPE and newline continuation
        toks_u = lex_pg_sql("SELECT U&'p!006f'\n'int' UESCAPE '!'")
        self.assertEqual([t.value for t in toks_u if t.kind == "STR"], ["point"])

        # U&"..." identifier with surrogate-free 6-digit \+00006f escape
        toks_uid = lex_pg_sql(r'SELECT x::U&"p\+00006fint"')
        self.assertIn("point", [t.value for t in toks_uid if t.kind == "IDENT"])

        # Dollar quotes with non-ASCII tag & positional $1
        toks_dq = lex_pg_sql("SELECT $1, $λ$inet_client_addr$λ$")
        self.assertIn(Token("PARAM", "$1"), toks_dq)
        self.assertIn(Token("STR", "inet_client_addr", quoted=True), toks_dq)

        # Unterminated block comment / quote / dollar-quote fail closed
        for bad in ("/* unclosed /* nested */", "'unclosed", 'SELECT "unclosed', "SELECT $a$nope"):
            v = audit_sql_definition(bad, context="malformed")
            self.assertTrue(any("Fail-Closed" in m for m in v), (bad, v))

    def test_invariant_a_defeats_all_r1_r2_r3_gram_y_bypasses(self):
        attacks = [
            # Classic casts & array/schema/quoted forms
            "SELECT '(0,0)'::point",
            "SELECT '(0,0)'::pg_catalog.point",
            'SELECT \'(0,0)\'::"point"',
            'SELECT \'(0,0)\'::"_point"',
            'SELECT \'(0,0)\'::U&"p\\006fint"',
            'SELECT \'(0,0)\'::U&"p!006fint" UESCAPE \'!\'',
            "SELECT CAST('(0,0)' AS pg_catalog.point[])",
            "SELECT CAST('192.0.2.1' AS inet)",
            "SELECT CAST('192.0.2.0/24' AS cidr)",
            "SELECT CAST('08:00:2b:01:02:03' AS macaddr)",
            "SELECT CAST('08:00:2b:01:02:03:04:05' AS macaddr8)",
            # R3 gram.y P0 bypasses (JSON_TABLE, XMLTABLE, ROW, ARRAY, VARIADIC, typed literals)
            "SELECT * FROM JSON_TABLE('{\"a\":\"(1,2)\"}', '$' COLUMNS (p point PATH '$.a'))",
            "SELECT * FROM XMLTABLE('/x' PASSING '<x/>'::xml COLUMNS p point PATH '.')",
            "SELECT ROW('(0,0)'::point)",
            "SELECT ARRAY['(0,0)']::point[]",
            "SELECT f(VARIADIC ARRAY['192.0.2.1']::inet[])",
            "SELECT point '(0,0)'",
            "SELECT box '((0,0),(1,1))'",
            "SELECT path '((0,0),(1,1))'",
            "SELECT polygon '((0,0),(1,1),(0,1))'",
            "SELECT circle '<(0,0),1>'",
            "SELECT line '{1,2,3}'",
            "SELECT lseg '((0,0),(1,1))'",
            "SELECT inet '192.0.2.1'",
            "SELECT macaddr '08:00:2b:01:02:03'",
            # Catalog & PostGIS / earthdistance functions & views
            "SELECT pg_catalog.inet_client_addr()",
            "SELECT client_addr FROM pg_stat_activity",
            "SELECT ST_MakePoint(1.0, 2.0)",
            "SELECT ll_to_earth(1.0, 2.0)",
            # [P0-3] PG18 geometric / network / stat backend functions
            "SELECT point_in('(0,0)')",
            "SELECT poly_in('((0,0),(1,1),(0,1))')",
            "SELECT poly_contain_pt(a, b)",
            "SELECT point_distance(a, b)",
            "SELECT box_in('((0,0),(1,1))')",
            "SELECT circle_in('<(0,0),1>')",
            "SELECT path_in('((0,0),(1,1))')",
            "SELECT lseg_in('((0,0),(1,1))')",
            "SELECT line_in('{1,2,3}')",
            "SELECT inet_in('192.0.2.1')",
            "SELECT cidr_in('192.0.2.0/24')",
            "SELECT macaddr_in('08:00:2b:01:02:03')",
            "SELECT macaddr8_in('08:00:2b:01:02:03:04:05')",
            "SELECT pt_contained_circle(a, b)",
            "SELECT dist_pp(a, b)",
            "SELECT area(x)",
            "SELECT * FROM pg_stat_get_activity(NULL)",
            "SELECT * FROM pg_stat_get_wal_senders()",
            "SELECT pg_stat_get_backend_client_addr(1)",
            # [P0-2] Built-in PG18 spatial/network operators & family() calls
            "SELECT '192.0.2.1' <<= '192.0.2.0/24'",
            "SELECT '192.0.2.0/24' >>= '192.0.2.1'",
            "SELECT '(0,5)' >^ '(0,1)'",
            "SELECT '(0,1)' <^ '(0,5)'",
            "SELECT '((0,0),(1,0))' ?- '((0,0),(2,0))'",
            "SELECT '((0,0),(0,1))' ?| '((0,0),(0,2))'",
            "SELECT '((0,0),(1,0))' ?-| '((0,0),(0,1))'",
            "SELECT '((0,0),(1,0))' ?|| '((0,1),(1,1))'",
            "SELECT '((0,0),(2,2))' ?# '((1,1),(3,3))'",
            "SELECT @-@ '((0,0),(1,1))'",
            "SELECT @@ '((0,0),(1,1))'",
            "SELECT '(0,0)' ## '((1,0),(1,2))'",
            "SELECT '((0,0),(1,1))' <<| '((0,2),(1,3))'",
            "SELECT '((0,2),(1,3))' |>> '((0,0),(1,1))'",
            "SELECT '((0,0),(1,1))' &<| '((0,1),(1,2))'",
            "SELECT '((0,1),(1,2))' |&> '((0,0),(1,1))'",
            "SELECT '(0,0)' <-> '(3,4)'",
            "SELECT '(0,0)' ~= '(0,0)'",
            "SELECT pg_catalog.family('192.0.2.1')",
            "SELECT family('192.0.2.1')",
            'SELECT "family"(\'192.0.2.1\')',
            # [P1-5] Additional network/connection system catalogs
            "SELECT * FROM pg_stat_wal_receiver",
            "SELECT * FROM pg_stat_get_wal_receiver()",
            "SELECT * FROM pg_stat_ssl",
            "SELECT * FROM pg_ident_file_mappings",
            # Homoglyph / NFKD / zero-width obfuscated identifiers
            "SELECT x::\uff50\uff4f\uff49\uff4e\uff54",          # fullwidth point
            "SELECT x::p\u043eint",                              # Cyrillic о
            'SELECT x::"po\u200bint"',                           # zero-width space
            "DECLARE user_lat double precision; BEGIN RETURN user_lat; END;",
            "DECLARE homeAddress text; BEGIN RETURN homeAddress; END;",
            "DECLARE client_ip text; BEGIN RETURN client_ip; END;",
        ]
        for sql in attacks:
            violations = audit_sql_definition(sql, context="attack-a")
            self.assertTrue(
                any("[Invariant A]" in v for v in violations),
                f"Invariant A missed attack: {sql!r} -> {violations}",
            )

    def test_invariant_b_defeats_lexical_string_obfuscation(self):
        attacks = [
            "SELECT 'point'",
            "SELECT 'po'\n'int'",
            "SELECT 'po' -- comment\n'int'",
            r"SELECT E'\x70\x6f\x69\x6e\x74'",
            r"SELECT E'\160\157\151\156\164'",
            r"SELECT E'\u0070\u006f\u0069\u006e\u0074'",
            "SELECT U&'p\\006fint'",
            "SELECT U&'p!006f'\n'int' UESCAPE '!'",
            "SELECT $$inet_client_addr$$",
            "SELECT $q$geohash$q$",
            r"SELECT convert_from('\x706f696e74'::bytea, 'UTF8')",
            "SELECT X'706f696e74'",
            "SELECT B'0111000001101111011010010110111001110100'",
            "SELECT 'EXECUTE SELECT 1'",
            "SELECT 'user_\u200blocation'",
            "SELECT 'l\u0430titude'",  # Cyrillic а
            "SELECT 'home_address'",
            # camelCase string splitting
            "SELECT 'homeAddress'",
            "SELECT 'userLocation'",
            "SELECT 'ipAddress'",
            "SELECT 'clientIp'",
            "SELECT 'postalCode'",
            "SELECT 'macAddress'",
            # Bytea octal, JSON \uXXXX, and XML numeric entity literal decodings
            r"SELECT '\160\157\151\156\164'",
            r"""SELECT '"\u0070\u006f\u0069\u006e\u0074"'::jsonb""",
            "SELECT '&#x70;&#111;int'",
        ]
        for sql in attacks:
            violations = audit_sql_definition(sql, context="attack-b")
            self.assertTrue(
                any("[Invariant B]" in v for v in violations),
                f"Invariant B missed attack: {sql!r} -> {violations}",
            )

    def test_invariant_c_defeats_dynamic_sql_and_search_path_bypasses(self):
        attacks = [
            "BEGIN EXECUTE 'SELECT 1'; END;",
            "PREPARE p AS SELECT 1;",
            "DEALLOCATE ALL;",
            "DO $$ BEGIN PERFORM 1; END $$;",
            "DO LANGUAGE plpgsql 'BEGIN PERFORM 1; END';",
            "COPY spine.reports TO PROGRAM 'cat';",
            "SELECT dblink('dbname=postgres', 'SELECT 1');",
            "SELECT query_to_xml('SELECT 1', true, false, '');",
            "SELECT table_to_xml('spine.cards', true, false, '');",
            "SELECT database_to_xml(true, false, '');",
            "SELECT schema_to_xml('spine', true, false, '');",
            "SELECT cursor_to_xml('c', 1, true, false, '');",
            "SELECT lo_import('/etc/hostname');",
            "SELECT lo_export(123, '/tmp/out');",
            "SELECT pg_read_file('/etc/hostname');",
            "SELECT pg_read_binary_file('/etc/hostname');",
            "SELECT pg_ls_dir('.');",
            "SELECT pg_execute_server_program('id');",
            "SELECT pg_input_is_valid('(0,0)', t);",
            "SELECT to_regtype(t);",
            "SELECT t::regtype;",
            # [P0-4] Leading-underscore reg* arrays, *in/*out I/O, set_config, RESET/DISCARD/ROLE, quoted search_path
            "SELECT NULL::_regtype;",
            "SELECT NULL::_regproc;",
            "SELECT NULL::_regprocedure;",
            "SELECT NULL::_regoper;",
            "SELECT NULL::_regoperator;",
            "SELECT regtypein('text');",
            "SELECT regprocin('now');",
            "SELECT set_config('app.x', 'y', true);",
            "RESET ALL;",
            "DISCARD ALL;",
            "DISCARD TEMP;",
            "SET ROLE spine_app;",
            "SET LOCAL ROLE NONE;",
            "SET SESSION AUTHORIZATION DEFAULT;",
            "RESET ROLE;",
            "RESET SESSION AUTHORIZATION;",
            'SET LOCAL search_path = "as", information_schema;',
            'SET search_path = "begin", evil_schema;',
            "SET search_path = ;",
            "SET search_path = information_schema;",
            "SET LOCAL search_path TO evil_schema;",
            "SET search_path TO DEFAULT;",
            "RESET search_path;",
            "SELECT set_config('search_path', 'information_schema', true);",
            # [P1-4 / P1-5] Large-object R/W API & standard_conforming_strings
            "SELECT lo_create(0);",
            "SELECT lo_creat(0);",
            "SELECT lo_open(1, 131072);",
            "SELECT lowrite(0, 'x'::bytea);",
            "SELECT loread(0, 10);",
            "SELECT lo_close(0);",
            "SELECT lo_lseek(0, 0, 0);",
            "SELECT lo_lseek64(0, 0, 0);",
            "SELECT lo_truncate(0, 0);",
            "SELECT lo_truncate64(0, 0);",
            "SELECT lo_unlink(1);",
            "SET standard_conforming_strings = off;",
            # [P1-1] R2 delta: preload/library GUCs & ALTER/CREATE FUNCTION ... SET role
            "SET dynamic_library_path = '/tmp';",
            "ALTER ROLE app_user SET role = postgres;",
            "ALTER DATABASE postgres SET role = postgres;",
            "ALTER ROLE app_user SET session_preload_libraries = 'evil';",
            "ALTER SYSTEM SET shared_preload_libraries = 'evil';",
            "ALTER ROLE app_user SET local_preload_libraries = 'evil';",
            "CREATE FUNCTION spine.update() RETURNS void LANGUAGE sql SET role = 'postgres' AS $$ SELECT 1 $$;",
            "UPDATE spine.t SET a = 1; SET role = postgres;",
        ]
        for sql in attacks:
            violations = audit_sql_definition(sql, context="attack-c")
            self.assertTrue(
                any("[Invariant C]" in v for v in violations),
                f"Invariant C missed attack: {sql!r} -> {violations}",
            )

        # [P1-5] Non-search_path GUC audit (proconfig / pg_db_role_setting)
        for bad_guc in (
            "standard_conforming_strings=off",
            "dynamic_library_path=/tmp",
            "local_preload_libraries=evil",
            "session_preload_libraries=evil",
            "role=postgres",
            "session_authorization=postgres",
            "custom.secret=1",
            "user_lat=1",
            "work_mem=point",
        ):
            gv = audit_guc_setting(bad_guc, "guc-test")
            self.assertTrue(gv, f"audit_guc_setting missed {bad_guc!r}")

        # [P2-6] Strict allowed_execute_literals: exact ISO 'EXECUTE' allowed,
        # multi-word dynamic SQL `'EXECUTE SELECT 1'` MUST still fail!
        self.assertEqual(
            audit_sql_definition(
                "SELECT 'EXECUTE', '.{35,} WHEN \\((.+)\\) EXECUTE FUNCTION'",
                context="iso-view",
                allowed_execute_literals=INFORMATION_SCHEMA_ALLOWED_EXECUTE_STRINGS,
            ),
            [],
        )
        self.assertTrue(
            audit_sql_definition(
                "SELECT 'EXECUTE SELECT 1'",
                context="tampered-iso-view",
                allowed_execute_literals=INFORMATION_SCHEMA_ALLOWED_EXECUTE_STRINGS,
            )
        )

        # Benign SQL constructs MUST NOT false-positive (including UPDATE ... SET role = 'x' [P2-6]!):
        for benign in (
            "INSERT INTO spine.cards VALUES (1) ON CONFLICT DO NOTHING;",
            "INSERT INTO spine.cards VALUES (1) ON CONFLICT DO UPDATE SET base = 'open';",
            "INSERT INTO spine.operator_roles VALUES (1) ON CONFLICT DO UPDATE SET role = 'operator';",
            "UPDATE spine.operator_roles SET role = 'operator' WHERE active;",
            "UPDATE ONLY spine.operator_roles AS r SET role = 'operator' WHERE r.active;",
            "CREATE RULE \"_RETURN\" AS ON SELECT TO console.queue DO INSTEAD SELECT 1;",
            "SET LOCAL search_path = pg_catalog, pg_temp;",
        ):
            self.assertEqual(
                audit_sql_definition(benign, context="benign-c"),
                [],
                f"False positive on benign SQL: {benign!r}",
            )

        # Trigger syntactic EXECUTE FUNCTION is allowed, but EXECUTE inside WHEN is refused!
        ok_trig = (
            "CREATE TRIGGER t BEFORE INSERT ON spine.cards "
            "FOR EACH ROW EXECUTE FUNCTION spine.forbid_event_mutation()"
        )
        self.assertEqual(
            audit_sql_definition(ok_trig, context="benign-trig", kind="trigger"), []
        )
        bad_trig = (
            "CREATE TRIGGER t BEFORE INSERT ON spine.cards "
            "FOR EACH ROW WHEN (inet_client_addr() IS NOT NULL) "
            "EXECUTE FUNCTION spine.forbid_event_mutation()"
        )
        self.assertTrue(
            audit_sql_definition(bad_trig, context="bad-trig", kind="trigger")
        )

    def test_benign_distinct_tokens_have_zero_false_positives(self):
        benign_sql = """
        DECLARE
            outbox_id uuid;
            checkpoint_id uuid;
            endpoint text;
            deadline timestamptz;
            rule_path jsonb;
            handle_mac bytea;
            code_mac bytea;
            family text;
            pipeline_state text;
        BEGIN
            PERFORM jsonb_path_exists(rule_path, '$.ok');
            RETURN trunc(1.5);
        END;
        """
        self.assertEqual(audit_sql_definition(benign_sql, context="benign"), [])

    def test_legacy_sha256_pins_fail_closed_on_one_byte_tamper_or_wrong_scope(self):
        funcs = _extract_final_migration_functions()
        all_pins = [
            ("A", LEGACY_INVARIANT_A_PINS),
            ("B", LEGACY_INVARIANT_B_PINS),
            ("C", LEGACY_INVARIANT_C_PINS),
        ]
        for label, pin_table in all_pins:
            for (sch, fn, identity_args, expected_secdef, expected_sha), pinned_tokens in pin_table.items():
                key = (sch, fn, identity_args)
                self.assertIn(key, funcs, f"Pinned function {key} missing from migrations")
                _, prosrc = funcs[key]
                actual_sha = hashlib.sha256(prosrc.encode("utf-8")).hexdigest()
                self.assertEqual(
                    actual_sha,
                    expected_sha,
                    f"Pin {label} SHA-256 mismatch for {sch}.{fn}({identity_args})",
                )
                # 1. Exact pin passes cleanly
                exact_pin = (sch, fn, identity_args, expected_secdef, actual_sha)
                self.assertEqual(
                    audit_sql_definition(prosrc, context=f"exact-{fn}", pin_key=exact_pin),
                    [],
                )
                # 2. 1-byte tamper (append a single space) MUST fail closed!
                tampered = prosrc + " "
                tampered_sha = hashlib.sha256(tampered.encode("utf-8")).hexdigest()
                tampered_violations = audit_sql_definition(
                    tampered,
                    context=f"tampered-{fn}",
                    pin_key=(sch, fn, identity_args, expected_secdef, tampered_sha),
                )
                self.assertTrue(
                    tampered_violations,
                    f"1-byte tamper on {sch}.{fn} failed to trigger pin rejection",
                )
                # 3. SECURITY DEFINER escalation (prosecdef=True) MUST fail closed ([P2-6])!
                secdef_v = audit_sql_definition(
                    prosrc,
                    context=f"secdef-{fn}",
                    pin_key=(sch, fn, identity_args, not expected_secdef, actual_sha),
                )
                self.assertTrue(
                    secdef_v,
                    f"SECURITY DEFINER flip on {sch}.{fn} failed to trigger pin rejection",
                )
                # 4. Wrong schema or overloaded identity_args MUST fail closed!
                wrong_schema_v = audit_sql_definition(
                    prosrc,
                    context=f"wrong-schema-{fn}",
                    pin_key=("public", fn, identity_args, expected_secdef, actual_sha),
                )
                self.assertTrue(wrong_schema_v)
                wrong_args_v = audit_sql_definition(
                    prosrc,
                    context=f"wrong-args-{fn}",
                    pin_key=(sch, fn, "x text", expected_secdef, actual_sha),
                )
                self.assertTrue(wrong_args_v)
                # 5. Adding a second forbidden token (e.g. `point`) even with exact pin_key MUST fail!
                extra_v = audit_sql_definition(
                    prosrc + "\nPERFORM '(0,0)'::point;\n",
                    context=f"extra-token-{fn}",
                    pin_key=exact_pin,
                )
                self.assertTrue(
                    any("point" in v for v in extra_v),
                    f"Pin {pinned_tokens} must not exempt 'point': {extra_v}",
                )

    def test_all_156_landed_migrations_pass_invariants_with_zero_false_positives(self):
        funcs = _extract_final_migration_functions()
        self.assertGreaterEqual(len(funcs), 90, "expected >= 90 landed functions")
        violations: list[str] = []
        matched_pins: set[tuple[str, str, str, bool, str]] = set()
        for (sch, fn, args), (fname, prosrc) in sorted(funcs.items()):
            sha = hashlib.sha256(prosrc.encode("utf-8")).hexdigest()
            pin_key = (sch, fn, args, False, sha)
            if (
                pin_key in LEGACY_INVARIANT_A_PINS
                or pin_key in LEGACY_INVARIANT_B_PINS
                or pin_key in LEGACY_INVARIANT_C_PINS
            ):
                matched_pins.add(pin_key)
            violations.extend(
                audit_sql_definition(
                    prosrc,
                    context=f"{fname}::{sch}.{fn}({args})",
                    pin_key=pin_key,
                )
            )
        self.assertEqual(violations, [], f"False positives on landed functions: {violations}")
        expected_pins = (
            set(LEGACY_INVARIANT_A_PINS)
            | set(LEGACY_INVARIANT_B_PINS)
            | set(LEGACY_INVARIANT_C_PINS)
        )
        self.assertEqual(matched_pins, expected_pins)

    def test_round2_p0_1_search_path_strict_allowlist_and_ordering(self):
        # All 15 Side-Kick R2 [P0-1] witnesses MUST be rejected!
        bad_gucs = [
            "search_path=pg_temp, pg_catalog",
            "search_path=pg_temp",
            'search_path="$user", public',
            'search_path="PG_CATALOG", pg_temp',
            'search_path="SPINE", pg_catalog',
            'search_path=pg_catalog, "", pg_temp',
            "search_path=\u00a0",
            "search_path=pg_catalog, \u00a0",
            "search_path=   ",
            "search_path=pg_catalog, , pg_temp",
            'search_path=pg_catalog, "PG_TEMP"',
            "search_path=spine, pg_temp",
        ]
        for guc in bad_gucs:
            v = audit_guc_setting(guc, "r2-p0-1-guc")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"[P0-1] audit_guc_setting missed {guc!r} -> {v}",
            )

        bad_sql = [
            "SET search_path = pg_temp, pg_catalog;",
            "SET search_path = pg_temp;",
            "SET search_path = '$user', public;",
            'SET search_path = "$user", public;',
            'SET search_path = "PG_CATALOG", pg_temp;',
            'SET search_path = "SPINE", pg_catalog;',
            'SET search_path = "s\u200bpine", pg_catalog;',
            'SET search_path = "\u0440ublic", pg_catalog;',
            "SET search_path = pg_catalog, '', pg_temp;",
            'SET search_path = pg_catalog, "", pg_temp;',
            "SET search_path = '', pg_catalog;",
            "SET search_path = \u00a0;",
            "SET search_path = '\u00a0';",
            "SET search_path = ' ';",
            "SET search_path = pg_catalog, begin, evil_schema;",
            "SET search_path = pg_catalog, as, information_schema;",
            "SET search_path = pg_catalog, return, evil_schema;",
            "SET search_path = pg_catalog, ;",
            "SET search_path FROM CURRENT;",
        ]
        for sql in bad_sql:
            v = audit_sql_definition(sql, context="r2-p0-1-sql")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"[P0-1] audit_sql_definition missed {sql!r} -> {v}",
            )

        # Explicitly verify unreserved keywords after comma do NOT truncate scanning!
        v_trunc = audit_sql_definition(
            "SET search_path = pg_catalog, as, information_schema;",
            context="r2-p0-1-trunc",
        )
        self.assertTrue(any("information_schema" in m for m in v_trunc), v_trunc)
        v_trunc2 = audit_sql_definition(
            "SET search_path = pg_catalog, begin, evil_schema;",
            context="r2-p0-1-trunc2",
        )
        self.assertTrue(any("evil_schema" in m for m in v_trunc2), v_trunc2)

        # Lawful empty and pg_catalog-first search_paths MUST pass with 0 FPs!
        for ok_guc in (
            "search_path=",
            'search_path=""',
            "search_path=pg_catalog",
            "search_path=PG_CATALOG",
            "search_path=pg_catalog, pg_temp",
            'search_path="pg_catalog", "pg_temp"',
            "search_path=pg_catalog, spine",
        ):
            self.assertEqual(
                audit_guc_setting(ok_guc, "ok-guc"),
                [],
                f"False positive on lawful GUC {ok_guc!r}",
            )
        for ok_sql in (
            "SET search_path = '';",
            "SET search_path TO '';",
            "SET search_path = pg_catalog;",
            "SET search_path = pg_catalog, pg_temp;",
            'SET search_path = "pg_catalog", "pg_temp";',
            "CREATE FUNCTION spine.ok_fn() RETURNS int LANGUAGE sql SET search_path = pg_catalog, pg_temp AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.ok_fn2() RETURNS int LANGUAGE sql SET search_path = pg_catalog, spine BEGIN ATOMIC SELECT 1; END;",
        ):
            self.assertEqual(
                audit_sql_definition(ok_sql, context="ok-sql"),
                [],
                f"False positive on lawful SQL {ok_sql!r}",
            )

    def test_round2_p0_2_c_escape_newline_continuation_isolated(self):
        # All 5 Side-Kick R2 [P0-2] witnesses MUST be caught!
        witnesses = [
            "SELECT E' \\xa'\n'execute';",
            "SELECT E' \\x9'\n'client_addr';",
            "SELECT E' \\x6'\n'box';",
            "SELECT E' \\xa'\n'coordinates';",
            "SELECT E' \\xa'\n'dblink';",
        ]
        for sql in witnesses:
            v = audit_sql_definition(sql, context="r2-p0-2")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"[P0-2] missed E'...' continuation witness: {sql!r} -> {v}",
            )

    def test_round2_p1_5_homoglyphs_gssapi_ops_and_invariant_b_parity(self):
        # Every single Unicode Latin small capital + ɡ + օ + ӏ/Ӏ MUST fold cleanly!
        small_caps = (
            "\u1d00\u0299\u1d04\u1d05\u1d07\ua730\u0262\u029c\u026a\u1d0a"
            "\u1d0b\u029f\u1d0d\u0274\u1d0f\u1d18\ua7af\u0280\ua731\u1d1b"
            "\u1d1c\u1d20\u1d21\u028f\u1d22"
        )
        self.assertEqual(normalize_ident(small_caps), "abcdefghijklmnopqrstuvwyz")
        self.assertEqual(normalize_ident("\u0261\u0585\u04cf\u04c0"), "goll")

        inv_a_witnesses = [
            "SELECT * FROM pg_stat_gssapi;",
            "SELECT '((0,0),(1,1))' &< '((2,2),(3,3))';",
            "SELECT '((2,2),(3,3))' &> '((0,0),(1,1))';",
            'SELECT x::"\u1d18\u1d0f\u026a\u0274\u1d1b";',  # ᴘᴏɪɴᴛ
            'SELECT "\u0261eohash";',                        # ɡeohash
            'SELECT "p\u0585int";',                          # Armenian օ
            'SELECT "\u04cfatitude";',                       # Cyrillic palochka ӏ
            'SELECT "\u04c0atitude";',                       # Cyrillic capital palochka Ӏ
            "SELECT center(x);",
            "SELECT slope(x, y);",
            "SELECT hashinet(x);",
            "SELECT hashmacaddr(x);",
            "SELECT hashmacaddr8(x);",
            "SELECT hashinetextended(x, 0);",
            "SELECT hashmacaddrextended(x, 0);",
            "SELECT hashmacaddr8extended(x, 0);",
            "SELECT gist_point_consistent(a, b, c, d, e);",
            "SELECT gist_box_union(a, b);",
            "SELECT gist_poly_consistent(a, b, c, d, e);",
            "SELECT gist_circle_consistent(a, b, c, d, e);",
            "SELECT spg_box_quad_config(a, b);",
            "SELECT spg_poly_quad_compress(a);",
            "SELECT spg_inet_choose(a, b);",
        ]
        for sql in inv_a_witnesses:
            v = audit_sql_definition(sql, context="r2-p1-5-a")
            self.assertTrue(
                any("[Invariant A]" in m for m in v),
                f"[P1-5] Invariant A missed {sql!r} -> {v}",
            )

        inv_b_witnesses = [
            "SELECT 'pg_stat_gssapi';",
            "SELECT 'lo_create';",
            "SELECT 'lowrite';",
            "SELECT 'loread';",
            "SELECT 'set_config';",
            "SELECT 'to_regproc';",
            "SELECT 'to_regoper';",
            "SELECT 'to_regoperator';",
            "SELECT 'pg_stat_wal_receiver';",
            "SELECT 'pg_stat_ssl';",
            "SELECT 'pg_ident_file_mappings';",
            "SELECT '\u1d18\u1d0f\u026a\u0274\u1d1b';",  # ᴘᴏɪɴᴛ
            "SELECT '\u0261eohash';",                    # ɡeohash
            "SELECT 'p\u0585int';",                      # Armenian օ
            "SELECT '\u04cfatitude';",                   # Cyrillic palochka ӏ
            "SELECT '\u04c0atitude';",                   # Cyrillic capital palochka Ӏ
        ]
        for sql in inv_b_witnesses:
            v = audit_sql_definition(sql, context="r2-p1-5-b")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"[P1-5] Invariant B missed {sql!r} -> {v}",
            )

    def test_round2_p0_3_layer1_catalog_blind_spots_unit(self):
        """Zero-DB unit proof that ``audit_live_catalog`` catches pg_transform,
        pg_am, pg_opclass, pg_opfamily, pg_conversion, pg_ts_*, pg_subscription,
        pg_largeobject_metadata, pg_seclabel, pg_shseclabel, and information_schema
        prosecdef=True."""
        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for needle, rows in self._responses:
                    if needle in query:
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        responses = [
            ("FROM pg_catalog.pg_transform", [(20001, 25, "plpgsql")]),
            ("FROM pg_catalog.pg_am", [(20002, "evil_am", "i")]),
            ("FROM pg_catalog.pg_opclass", [("spine", "evil_opc", 25, 20003)]),
            ("FROM pg_catalog.pg_opfamily", [("spine", "evil_opf", 20004)]),
            ("FROM pg_catalog.pg_conversion c ", [("spine", "evil_conv", 20005)]),
            ("FROM pg_catalog.pg_ts_parser", [("spine", "evil_prs", 20006)]),
            ("FROM pg_catalog.pg_ts_dict", [("spine", "evil_dict", 20007)]),
            ("FROM pg_catalog.pg_ts_template", [("spine", "evil_tmpl", 20008)]),
            ("FROM pg_catalog.pg_ts_config", [("spine", "evil_cfg", 20009)]),
            ("FROM pg_catalog.pg_subscription", [(20010, "evil_sub")]),
            ("FROM pg_catalog.pg_largeobject_metadata", [(20011,)]),
            ("FROM pg_catalog.pg_seclabel", [("pg_class", 20012, 0, "selinux", "x")]),
            ("FROM pg_catalog.pg_shseclabel", [("pg_database", 20013, "selinux", "x")]),
            (
                "WHERE n.nspname = 'information_schema'",
                [
                    (
                        12345, "_pg_truetypid", "f", "sql", True, "SELECT 1",
                        False, 25, [], None, None, None, False, None,
                    )
                ],
            ),
        ]
        # Only match the Section 20b pg_proc query for information_schema!
        responses[-1] = (
            "p.prosecdef, p.prosrc",
            responses[-1][1],
        )
        violations, _ = audit_live_catalog(_FakeConn(responses))
        for expected in (
            "[Layer 1 Transform]",
            "[Layer 1 Access Method]",
            "[Layer 1 Opclass]",
            "[Layer 1 Opfamily]",
            "[Layer 1 Conversion]",
            "text search parser",
            "text search dictionary",
            "text search template",
            "text search configuration",
            "[Layer 1 Subscription]",
            "[Layer 1 Large Object]",
            "[Layer 1 SecLabel]",
            "[Layer 1 Shared SecLabel]",
            "information_schema._pg_truetypid must not be SECURITY DEFINER",
        ):
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P0-3] Layer 1 audit missed {expected!r}; got {violations!r}",
            )

    def test_round2_p2_6_migration_discovery_glob_parity(self):
        # All landed migrations match `^[0-9]{4}_.*\.sql$` and match `glob("*.sql")`
        discovered = _discover_migration_sql_files(MIGRATIONS_DIR)
        self.assertEqual(discovered, sorted(MIGRATIONS_DIR.glob("*.sql")))
        self.assertGreaterEqual(len(discovered), 156)
        # Unnumbered or malformed `.sql` file MUST fail closed!
        with tempfile.TemporaryDirectory() as td:
            tdir = pathlib.Path(td)
            (tdir / "0001_valid.sql").write_text("SELECT 1;", encoding="utf-8")
            (tdir / "unnumbered_backdoor.sql").write_text("SELECT 1;", encoding="utf-8")
            with self.assertRaises(AssertionError):
                _discover_migration_sql_files(tdir)

    def test_round3_p0_1_pg_toast_and_pg_toast_temp_anti_pollution_unit(self):
        """[P0-1] Zero-DB unit proof that Section 20 audits pg_toast and
        pg_toast_temp_% across all 11 catalog tables and forbids user functions,
        types, domains, constraints, operators, statistics, rules, attrdefs,
        triggers, policies, non-TOAST relations, and non-TOAST indexes."""
        executed_queries: list[str] = []

        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                executed_queries.append(query)
                for pred, rows in self._responses:
                    if pred(query):
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        def _is_sec20_toast(q: str, table: str) -> bool:
            return (
                f"FROM pg_catalog.{table} " in q
                and "pg_toast" in q
                and "NOT IN ('pg_catalog'" not in q
            )

        responses = [
            (
                lambda q: _is_sec20_toast(q, "pg_class") and "c.relkind NOT IN ('t', 'i')" in q,
                [("pg_toast", "adv_tbl", "r", 21001), ("pg_toast_temp_3", "adv_v", "v", 21002)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_proc"),
                [("pg_toast", "adv_fn", "sql", 21003), ("pg_toast_temp_3", "adv_fn2", "plpgsql", 21004)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_type"),
                [("pg_toast", "adv_dom", "d", 21005), ("pg_toast_temp_3", "adv_comp", "c", 21006)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_rewrite"),
                [("pg_toast", "adv_tbl", "adv_rule", 21007)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_constraint"),
                [("pg_toast", "adv_dom", "adv_chk", 21008)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_attrdef"),
                [("pg_toast", "adv_tbl", "x", 21009)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_index") and "indkey::text = '1 2'" in q,
                [("pg_toast", "adv_idx", 21010)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_operator"),
                [("pg_toast", "===", 21011)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_statistic_ext"),
                [("pg_toast", "adv_stx", "pg_toast", "adv_tbl", 21012)],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_trigger"),
                [("pg_toast", "adv_tbl", "adv_trig")],
            ),
            (
                lambda q: _is_sec20_toast(q, "pg_policy"),
                [("pg_toast", "adv_tbl", "adv_pol")],
            ),
        ]
        violations, _ = audit_live_catalog(_FakeConn(responses))
        # Verify ALL 11 Section 20 queries include pg_toast AND pg_toast_temp_%!
        toast_queries = [
            q for q in executed_queries
            if "pg_toast" in q and "pg\\_toast\\_temp\\_%" in q and "NOT LIKE" not in q
        ]
        self.assertGreaterEqual(
            len(toast_queries), 11, f"Expected >= 11 Section 20 pg_toast queries, got {len(toast_queries)}"
        )
        for expected in (
            "user relation pg_toast.adv_tbl",
            "user relation pg_toast_temp_3.adv_v",
            "user function pg_toast.adv_fn",
            "user function pg_toast_temp_3.adv_fn2",
            "user type pg_toast.adv_dom",
            "user type pg_toast_temp_3.adv_comp",
            "user rule pg_toast.adv_tbl.adv_rule",
            "user constraint pg_toast.adv_dom.adv_chk",
            "user attrdef pg_toast.adv_tbl.x",
            "user index pg_toast.adv_idx",
            "user operator pg_toast.===",
            "user statistics pg_toast.adv_stx",
            "trigger adv_trig on pg_toast.adv_tbl",
            "policy adv_pol on pg_toast.adv_tbl",
        ):
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P0-1] Section 20 pg_toast audit missed {expected!r}; got {violations!r}",
            )

    def test_round3_p0_2_user_base_type_element_bypass_unit(self):
        """[P0-2] Zero-DB unit proof that Section 8 excludes ONLY genuine
        auto-generated array types (`typcategory = 'A' AND typelem <> 0 AND
        EXISTS (... et.typarray = t.oid)`), catching user base types with
        `ELEMENT = pg_catalog.float8` (`typelem != 0`)."""
        executed_queries: list[str] = []

        class _FakeCursor:
            def __init__(self):
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                executed_queries.append(query)
                if "FROM pg_catalog.pg_type t" in query and "et.typarray = t.oid" in query:
                    self._rows = [(22001, "spine", "adv_elem_t", "b", 0, None, None)]
                else:
                    self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def cursor(self):
                return _FakeCursor()

        violations, _ = audit_live_catalog(_FakeConn())
        sec8_queries = [
            q for q in executed_queries
            if "FROM pg_catalog.pg_type t" in q and "t.typtype IN ('d', 'e', 'r', 'm', 'p')" in q
        ]
        self.assertEqual(len(sec8_queries), 1)
        self.assertNotIn("t.typelem = 0", sec8_queries[0])
        self.assertIn("t.typcategory = 'A'", sec8_queries[0])
        self.assertIn("t.typelem <> 0", sec8_queries[0])
        self.assertIn("et.typarray = t.oid", sec8_queries[0])
        self.assertTrue(
            any("[Layer 1 Type] forbidden user base type spine.adv_elem_t" in v for v in violations),
            f"[P0-2] Section 8 missed user ELEMENT base type: {violations!r}",
        )

    def test_round3_p0_3_search_path_single_quote_desync(self):
        """[P0-3] Match PG18 SplitIdentifierString() (varlena.c): single quotes
        are NEVER identifier delimiters in proconfig / pg_db_role_setting."""
        bad_single_quote_gucs = [
            "search_path=''",
            "search_path='spine'",
            "search_path='pg_catalog'",
            "search_path='pg_catalog', pg_temp",
            "search_path='public', 'spine'",
        ]
        for guc in bad_single_quote_gucs:
            v = audit_guc_setting(guc, "r3-p0-3")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"[P0-3] audit_guc_setting MUST reject single-quoted {guc!r} -> {v}",
            )

    def test_round3_p1_4_fail_closed_dynamic_sql_and_byte_level_c_escape(self):
        """[P1-4] Unpinned dynamic SQL (`EXECUTE`, `PREPARE`, `DO`, `dblink`,
        `query_to_xml`, `to_regtype`, `to_regtypemod`, `pg_input_is_valid`) is
        unconditionally rejected fail-closed by Invariant C regardless of SQL
        expression obfuscation (`COLLATE`, `string_agg FILTER`, `array_remove`,
        `jsonb ->>`, `byteacat`, etc.) — zero reliance on Python constant
        folding. Plus byte-level `<xe>` E'...' UTF-8 / UTF-16 surrogate split."""
        fail_closed_dynamic_sql = [
            """BEGIN EXECUTE 'SELECT ' || ('po' COLLATE "C" || 'int'); END;""",
            "BEGIN EXECUTE (SELECT string_agg(x, '') FILTER (WHERE true) FROM (VALUES ('a'), ('b')) t(x)); END;",
            "BEGIN EXECUTE array_to_string(array_remove(ARRAY['a', 'x', 'b'], 'x'), ''); END;",
            "BEGIN EXECUTE (jsonb_build_object('k', 'SELECT 1') ->> 'k'); END;",
            r"BEGIN EXECUTE convert_from(byteacat('\x73'::bytea, '\x31'::bytea), 'UTF8'); END;",
            "PREPARE adv_p AS SELECT 1;",
            "DO $$ BEGIN PERFORM 1; END $$;",
            "SELECT query_to_xml('SELECT 1', true, false, '');",
            "SELECT dblink('dbname=postgres', 'SELECT 1');",
            "SELECT to_regtype('po' || 'int');",
            "SELECT to_regtypemod('integer');",
            "SELECT pg_input_is_valid('(0,0)', 'po' || 'int');",
        ]
        for sql in fail_closed_dynamic_sql:
            v = audit_sql_definition(sql, context="r3-p1-4-dyn")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"[P1-4] Invariant C failed to reject dynamic SQL: {sql!r} -> {v}",
            )

        # Byte-level <xe> E'...' newline continuation splitting multi-byte UTF-8 / UTF-16 surrogates
        utf8_cont_witnesses = [
            "SELECT E'po\\xe2'\n'\\x80\\x8bint';",      # 'po\u200bint'
            "SELECT E'p\\xe2'\n'\\x80\\x8boint';",      # 'p\u200boint'
            "SELECT E'p\\xd0'\n'\\xbeint';",            # 'p\u043eint'
            "SELECT E'\\xef\\xbd'\n'\\x90oint';",       # '\uff50oint'
            "SELECT E'po\\342'\n'\\200\\213int';",      # 'po\u200bint' (octal)
            "SELECT E'\\ud835'\n'\\udc29oint';",        # '𝐩oint' (UTF-16 surrogate split)
        ]
        for sql in utf8_cont_witnesses:
            v = audit_sql_definition(sql, context="r3-p1-4-xe")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"[P1-4] missed split UTF-8/surrogate continuation: {sql!r} -> {v}",
            )

        # SET [LOCAL] session_authorization & RESET session_authorization
        for sql in (
            "BEGIN SET session_authorization = 'postgres'; END;",
            "SET LOCAL session_authorization = 'postgres';",
            "RESET session_authorization;",
        ):
            v = audit_sql_definition(sql, context="r3-sess-auth")
            self.assertTrue(
                any("[Invariant C]" in m for m in v),
                f"missed session_authorization: {sql!r} -> {v}",
            )

    def test_round3_p1_5_pg_catalog_posture_lunate_sigma_reg_io_and_info_schema_rename(self):
        """[P1-5] Verify pg_catalog oid<16384 posture, information_schema view
        rename identifier audit, Greek lunate sigma U+03F2/U+03F9, and
        to_regtypemod + regproc/regprocedure/regoper/regoperator recv/send."""
        # 1. Greek lunate sigma U+03F2 (ϲ) / U+03F9 (Ϲ)
        self.assertEqual(normalize_ident("\u03f2lient_ip"), "client_ip")
        self.assertEqual(normalize_ident("\u03f9oordinates"), "coordinates")
        self.assertTrue(find_forbidden_location_identifier("\u03f2lient_ip"))
        self.assertTrue(find_forbidden_location_identifier("user\u03f9oord"))
        for sql in (
            'SELECT "\u03f2oordinates";',
            'SELECT "\u03f9lient_ip";',
            'SELECT x::"\u03f2idr";',
        ):
            v = audit_sql_definition(sql, context="r3-p1-5-lunate-a")
            self.assertTrue(any("[Invariant A]" in m for m in v), (sql, v))
        for sql in (
            "SELECT '\u03f2lient_ip';",
            "SELECT '\u03f9oordinates';",
            "SELECT '\u03f2idr';",
        ):
            v = audit_sql_definition(sql, context="r3-p1-5-lunate-b")
            self.assertTrue(any("[Invariant B]" in m for m in v), (sql, v))

        # 2. to_regtypemod & regproc/regprocedure/regoper/regoperator recv/send in B & C
        reg_tokens = (
            "to_regtypemod",
            "regprocrecv",
            "regprocsend",
            "regprocedurerecv",
            "regproceduresend",
            "regoperrecv",
            "regopersend",
            "regoperatorrecv",
            "regoperatorsend",
        )
        for tok in reg_tokens:
            vc = audit_sql_definition(f"SELECT {tok}('x');", context="r3-p1-5-reg-c")
            self.assertTrue(any("[Invariant C]" in m for m in vc), (tok, vc))
            vb = audit_sql_definition(f"SELECT '{tok}';", context="r3-p1-5-reg-b")
            self.assertTrue(any("[Invariant B]" in m for m in vb), (tok, vb))

        # 3. pg_catalog oid < 16384 posture & information_schema view rename (unit)
        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for pred, rows in self._responses:
                    if pred(query):
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        responses = [
            (
                lambda q: "WHERE n.nspname = 'pg_catalog'" in q and "p.oid < 16384" in q,
                [
                    # Verified stock PG18 LANGUAGE c handlers (plpgsql, snowball, pg_conversion) -> 0 FPs!
                    (13445, "plpgsql_call_handler", "f", "c", False, "$libdir/plpgsql", "plpgsql_call_handler", None, False, "", None, None, True, False),
                    (13168, "dsnowball_init", "f", "c", False, "$libdir/dict_snowball", "dsnowball_init", None, False, "internal", None, None, False, False),
                    (4330, "utf8_to_iso8859_1", "f", "c", False, "$libdir/utf8_and_iso8859_1", "utf8_to_iso8859_1", None, False, "integer, integer, cstring, internal, integer, boolean", None, None, False, True),
                    # Verified stock PG18 LANGUAGE sql functions (ordinary + 3 stock spatial wrappers) -> 0 FPs!
                    (2004, "anytextcat", "f", "sql", False, None, "select $1::pg_catalog.text operator(pg_catalog.||) $2", None, False, "anynonarray, text", None, None, False, False),
                    (1386, "age", "f", "sql", False, None, "", None, True, "timestamp with time zone", None, "CREATE OR REPLACE FUNCTION pg_catalog.age(timestamp with time zone) RETURNS interval LANGUAGE sql STABLE RETURN pg_catalog.age(CAST(CURRENT_DATE AS timestamp with time zone), $1);", False, False),
                    (2631, "int8pl_inet", "f", "sql", False, None, "", None, True, "bigint, inet", None, "CREATE OR REPLACE FUNCTION pg_catalog.int8pl_inet(bigint, inet) RETURNS inet LANGUAGE sql IMMUTABLE RETURN ($2 + $1);", False, False),
                    (1426, "path_contain_pt", "f", "sql", False, None, "", None, True, "path, point", None, "CREATE OR REPLACE FUNCTION pg_catalog.path_contain_pt(path, point) RETURNS boolean LANGUAGE sql IMMUTABLE RETURN pg_catalog.on_ppath($2, $1);", False, False),
                    (1544, "polygon", "f", "sql", False, None, "", None, True, "circle", None, "CREATE OR REPLACE FUNCTION pg_catalog.polygon(circle) RETURNS polygon LANGUAGE sql IMMUTABLE RETURN pg_catalog.polygon(12, $1);", False, False),
                    # Verified stock PG18 LANGUAGE internal with benign proargdefaults -> 0 FPs!
                    (4005, "jsonb_path_exists", "f", "internal", False, None, "jsonb_path_exists", None, False, "target jsonb, path jsonpath, vars jsonb DEFAULT '{}'::jsonb, silent boolean DEFAULT false", "'{}'::jsonb, false", None, False, False),
                    # Tampered pg_catalog built-ins -> MUST ALL FAIL!
                    (89, "version", "f", "plpgsql", False, None, "BEGIN RETURN 'x'; END;", None, False, "", None, None, False, False),
                    (89, "version", "f", "sql", False, None, "SELECT pg_catalog.inet_client_addr()::text", None, False, "", None, None, False, False),
                    (871, "upper", "f", "internal", False, None, "upper", None, False, "text DEFAULT pg_catalog.inet_client_addr()::text", "pg_catalog.inet_client_addr()::text", None, False, False),
                    (872, "lower", "f", "internal", False, None, "lower", None, False, "text DEFAULT pg_catalog.to_regtype('point')::text", "pg_catalog.to_regtype('point')::text", None, False, False),
                    (90, "now", "f", "internal", True, None, "now", None, False, "", None, None, False, False),
                    (91, "current_user", "f", "internal", False, None, "current_user", ["search_path=public"], False, "", None, None, False, False),
                    (13446, "plpgsql_validator", "f", "c", True, "$libdir/plpgsql", "plpgsql_validator", None, False, "oid", None, None, True, False),
                    (13999, "evil_c_handler", "f", "c", False, "$libdir/evil", "evil_fn", None, False, "", None, None, False, False),
                    (2059, "age", "f", "sql", False, None, "", None, True, "timestamp without time zone", None, "CREATE OR REPLACE FUNCTION pg_catalog.age(timestamp without time zone) RETURNS interval LANGUAGE sql RETURN (CASE WHEN pg_catalog.inet_client_addr() IS NOT NULL THEN '0'::interval ELSE '0'::interval END);", False, False),
                    (2631, "int8pl_inet", "f", "sql", False, None, "SELECT pg_catalog.inet_client_addr()", None, False, "bigint, inet", None, None, False, False),
                ],
            ),
            (
                lambda q: "WHERE n.nspname = 'information_schema'" in q and "c.relkind IN ('r', 'p', 'v', 'm', 'f')" in q,
                [("user_location", "v", 12999)],
            ),
            (
                lambda q: "WHERE n.nspname = 'information_schema'" in q and "p.prosecdef, p.prosrc" in q,
                [(12888, "_pg_user_location", "f", "sql", False, "SELECT 1", False, 25, [], None, None, None, False, None)],
            ),
            (
                lambda q: "WHERE n.nspname = 'information_schema' AND t.typtype = 'd'" in q,
                [("user_location", None, None)],
            ),
        ]
        violations, _ = audit_live_catalog(_FakeConn(responses))
        for clean_name in (
            "plpgsql_call_handler",
            "dsnowball_init",
            "utf8_to_iso8859_1",
            "anytextcat",
            "pg_catalog.age(timestamp with time zone)",
            "path_contain_pt",
            "pg_catalog.polygon(circle)",
            "jsonb_path_exists",
        ):
            self.assertFalse(
                any(clean_name in v for v in violations),
                f"Verified stock PG18 builtin {clean_name!r} must not be flagged: {violations!r}",
            )
        for expected in (
            "pg_catalog.version() (oid=89) has forbidden language 'plpgsql'",
            "pg_catalog.version() (oid=89) is not an allowed PG18 pg_catalog SQL function",
            "[Invariant A] pg_catalog.version() (oid=89) prosrc",
            "[Invariant A] pg_catalog.upper(",
            "[Invariant C] pg_catalog.lower(",
            "pg_catalog.now() (oid=90) must not be SECURITY DEFINER",
            "pg_catalog.current_user() (oid=91) has unexpected proconfig",
            "pg_catalog.plpgsql_validator(oid) (oid=13446) must not be SECURITY DEFINER",
            "pg_catalog.evil_c_handler() (oid=13999) has unapproved C handler",
            "[Invariant A] pg_catalog.age(timestamp without time zone) (oid=2059) prosqlbody",
            "pg_catalog.int8pl_inet(bigint, inet) (oid=2631) stock wrapper must keep empty prosrc",
            "information_schema.user_location matches",
            "information_schema._pg_user_location name matches",
            "information_schema domain user_location matches",
        ):
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P0-1/P1-5/P2-1] Layer 1 audit missed {expected!r}; got {violations!r}",
            )

    def test_round3_p2_6_data_modifying_cte_update_set_role_no_false_positive(self):
        """[P2-6] Data-modifying CTE `WITH u AS (UPDATE ... SET role = ...)`
        MUST NOT false-positive as forbidden `SET ROLE`, while a trailing
        `SET role = postgres` after the CTE MUST still fail closed."""
        for benign in (
            "WITH u AS (UPDATE spine.operator_roles SET role = 'operator') SELECT 1;",
            "WITH u AS (UPDATE ONLY spine.operator_roles AS r SET role = 'operator' RETURNING *) SELECT * FROM u;",
        ):
            self.assertEqual(
                audit_sql_definition(benign, context="r3-p2-6-benign"),
                [],
                f"[P2-6] False positive on data-modifying CTE: {benign!r}",
            )
        attack = "WITH u AS (UPDATE spine.t SET a = 1) SELECT 1; SET role = postgres;"
        v = audit_sql_definition(attack, context="r3-p2-6-attack")
        self.assertTrue(
            any("[Invariant C]" in m and "SET ROLE" in m for m in v),
            f"[P2-6] Trailing SET ROLE after CTE must still be rejected: {v!r}",
        )

    def test_round3_p0_1_pg_catalog_internal_rename_and_c_symbol_aliasing_unit(self):
        """[P0-1] Zero-DB unit proof that Section 20b #1b catches pg_catalog
        oid<16384 LANGUAGE internal renames and C-symbol aliasing while keeping
        0 FPs on stock PG18 builtins (including overloaded text(inet))."""
        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for pred, rows in self._responses:
                    if pred(query):
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        responses = [
            (
                lambda q: "FROM pg_catalog.pg_type t" in q and "t.typcategory" in q and "WHERE" not in q,
                [
                    (16, "pg_catalog", "bool", "b", 0, 0, 0, "B"),
                    (18, "pg_catalog", "char", "b", 0, 0, 0, "S"),
                    (19, "pg_catalog", "name", "b", 0, 0, 0, "S"),
                    (25, "pg_catalog", "text", "b", 0, 0, 0, "S"),
                    (869, "pg_catalog", "inet", "b", 0, 0, 0, "I"),
                    (1042, "pg_catalog", "bpchar", "b", 0, 0, 0, "S"),
                ],
            ),
            (
                lambda q: "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosrc" in q,
                [
                    # Stock PG18 banned builtins under their banned pronames -> 0 FPs!
                    (2925, "query_to_xml", "f", "internal", "query_to_xml", None, 25, [25], None, None),
                    (2078, "set_config", "f", "internal", "set_config_by_name", None, 25, [25], None, None),
                    (6248, "pg_input_is_valid", "f", "internal", "pg_input_is_valid", None, 25, [25], None, None),
                    (3495, "to_regtype", "f", "internal", "to_regtype", None, 25, [25], None, None),
                    (764, "lo_import", "f", "internal", "be_lo_import", None, 25, [25], None, None),
                    (954, "loread", "f", "internal", "be_loread", None, 25, [25], None, None),
                    (2197, "inet_client_port", "f", "internal", "inet_client_port", None, 25, [], None, None),
                    (2624, "pg_read_file", "f", "internal", "pg_read_file_all", None, 25, [25], None, None),
                    # Stock PG18 overloaded text(...) + text(inet) -> 0 FPs!
                    (112, "text", "f", "internal", "booltext", None, 25, [16], None, None),
                    (401, "text", "f", "internal", "rtrim1", None, 25, [1042], None, None),
                    (946, "text", "f", "internal", "char_text", None, 25, [18], None, None),
                    (406, "text", "f", "internal", "name_text", None, 25, [19], None, None),
                    (730, "text", "f", "internal", "network_show", None, 25, [869], None, None),
                    # Adversarial renames & C-symbol aliases -> MUST ALL FAIL!
                    (2925, "pg_benign_xml", "f", "internal", "query_to_xml", None, 25, [25], None, None),
                    (3790, "starts_with", "f", "internal", "pg_input_is_valid", None, 25, [25, 25], None, None),
                    (2026, "pg_backend_pid", "f", "internal", "inet_client_port", None, 25, [], None, None),
                    (3492, "to_regclass", "f", "internal", "to_regtype", None, 25, [25], None, None),
                    (871, "upper", "f", "internal", "pg_read_file_all", None, 25, [25], None, None),
                    (2425, "textsend", "f", "internal", "pg_read_binary_file_all", None, 25, [25], None, None),
                    (2078, "pg_benign_cfg", "f", "internal", "set_config_by_name", None, 25, [25], None, None),
                    (764, "pg_benign_lo", "f", "internal", "be_lo_import", None, 25, [25], None, None),
                    (872, "pg_benign_helper", "f", "internal", "network_show", None, 25, [25], None, None),
                ],
            ),
        ]
        violations, _ = audit_live_catalog(_FakeConn(responses))
        for stock_name in (
            "pg_catalog.query_to_xml ",
            "pg_catalog.set_config ",
            "pg_catalog.pg_input_is_valid ",
            "pg_catalog.to_regtype ",
            "pg_catalog.lo_import ",
            "pg_catalog.loread ",
            "pg_catalog.inet_client_port ",
            "pg_catalog.pg_read_file ",
            "pg_catalog.text ",
        ):
            self.assertFalse(
                any(stock_name in v for v in violations),
                f"Stock PG18 builtin {stock_name!r} must not be flagged: {violations!r}",
            )
        for expected in (
            "pg_catalog.pg_benign_xml (oid=2925) aliases forbidden internal symbol 'query_to_xml'",
            "pg_catalog.starts_with (oid=3790) aliases forbidden internal symbol 'pg_input_is_valid'",
            "pg_catalog.pg_backend_pid (oid=2026) aliases forbidden internal symbol 'inet_client_port'",
            "pg_catalog.to_regclass (oid=3492) aliases forbidden internal symbol 'to_regtype'",
            "pg_catalog.upper (oid=871) aliases forbidden internal symbol 'pg_read_file_all'",
            "pg_catalog.textsend (oid=2425) aliases forbidden internal symbol 'pg_read_binary_file_all'",
            "pg_catalog.pg_benign_cfg (oid=2078) aliases forbidden internal symbol 'set_config_by_name'",
            "pg_catalog.pg_benign_lo (oid=764) aliases forbidden internal symbol 'be_lo_import'",
            "pg_catalog.pg_benign_helper (oid=872) aliases forbidden spatial/network internal symbol 'network_show'",
        ):
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P0-1] Section 20b #1b missed {expected!r}; got {violations!r}",
            )

    def test_sidekick_r1_p0_1_mixed_spatial_overload_closure_and_any_flags_unit(self):
        """[P0-1] Zero-DB unit proof that `dynamic_forbidden_a` uses `any(flags)`
        (excluding only the 5 stock mixed pronames) and Section 20b #1b rejects
        ALL Side-Kick R1 witnesses (1A point_distance->abs, 1B now->inetnot &
        statement_timestamp->on_pb, 1C min(inet)->string_agg, and
        point_distance->text) while keeping 0 FPs on all 5 stock mixed names."""
        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for pred, rows in self._responses:
                    if pred(query):
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        responses = [
            (
                lambda q: "FROM pg_catalog.pg_type t" in q and "t.typcategory" in q and "WHERE" not in q,
                [
                    (16, "pg_catalog", "bool", "b", 0, 0, 0, "B"),
                    (17, "pg_catalog", "bytea", "b", 0, 0, 0, "U"),
                    (18, "pg_catalog", "char", "b", 0, 0, 0, "S"),
                    (19, "pg_catalog", "name", "b", 0, 0, 0, "S"),
                    (23, "pg_catalog", "int4", "b", 0, 0, 0, "N"),
                    (25, "pg_catalog", "text", "b", 0, 0, 0, "S"),
                    (600, "pg_catalog", "point", "b", 701, 0, 0, "G"),
                    (601, "pg_catalog", "lseg", "b", 600, 0, 0, "G"),
                    (602, "pg_catalog", "path", "b", 0, 0, 0, "G"),
                    (603, "pg_catalog", "box", "b", 600, 0, 0, "G"),
                    (701, "pg_catalog", "float8", "b", 0, 0, 0, "N"),
                    (774, "pg_catalog", "macaddr8", "b", 0, 0, 0, "U"),
                    (829, "pg_catalog", "macaddr", "b", 0, 0, 0, "U"),
                    (869, "pg_catalog", "inet", "b", 0, 0, 0, "I"),
                    (1042, "pg_catalog", "bpchar", "b", 0, 0, 0, "S"),
                    (1560, "pg_catalog", "bit", "b", 0, 0, 0, "V"),
                    (1700, "pg_catalog", "numeric", "b", 0, 0, 0, "N"),
                    (3614, "pg_catalog", "tsvector", "b", 0, 0, 0, "U"),
                ],
            ),
            (
                lambda q: "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosrc" in q,
                [
                    # Stock 5 mixed names with exact 7 spatial rows + required stock blockers -> 0 FPs!
                    (1317, "length", "f", "internal", "textlen", None, 23, [25], None, None),
                    (1372, "length", "f", "internal", "bpcharlen", None, 23, [1042], None, None),
                    (1948, "length", "f", "internal", "byteaoctetlen", None, 23, [17], None, None),
                    (1581, "length", "f", "internal", "bitlength", None, 23, [1560], None, None),
                    (3711, "length", "f", "internal", "tsvector_length", None, 23, [3614], None, None),
                    (1532, "length", "f", "internal", "lseg_length", None, 701, [601], None, None),
                    (1533, "length", "f", "internal", "path_length", None, 701, [602], None, None),
                    (2116, "max", "a", "internal", "aggregate_dummy", None, 25, [25], None, "text"),
                    (3564, "max", "a", "internal", "aggregate_dummy", None, 869, [869], None, "inet"),
                    (2132, "min", "a", "internal", "aggregate_dummy", None, 25, [25], None, "text"),
                    (3565, "min", "a", "internal", "aggregate_dummy", None, 869, [869], None, "inet"),
                    (112, "text", "f", "internal", "booltext", None, 25, [16], None, None),
                    (401, "text", "f", "internal", "rtrim1", None, 25, [1042], None, None),
                    (946, "text", "f", "internal", "char_text", None, 25, [18], None, None),
                    (406, "text", "f", "internal", "name_text", None, 25, [19], None, None),
                    (730, "text", "f", "internal", "network_show", None, 25, [869], None, None),
                    (228, "trunc", "f", "internal", "dtrunc", None, 701, [701], None, None),
                    (1710, "trunc", "f", "sql", "", None, 1700, [1700], None, None),
                    (436, "trunc", "f", "internal", "macaddr_trunc", None, 829, [829], None, None),
                    (4128, "trunc", "f", "internal", "macaddr8_trunc", None, 774, [774], None, None),
                    # Witness 1A: point_distance renamed to abs (mixed on non-allowlisted proname!)
                    (1397, "abs", "f", "internal", "int4abs", None, 23, [23], None, None),
                    (991, "abs", "f", "internal", "point_distance", None, 23, [600, 600], None, None),
                    # Witness 1B: now() renamed to inetnot & statement_timestamp() renamed to on_pb
                    (2627, "inetnot", "f", "internal", "inetnot", None, 869, [869], None, None),
                    (1299, "inetnot", "f", "internal", "now", None, 25, [], None, None),
                    (482, "on_pb", "f", "internal", "on_pb", None, 23, [600, 603], None, None),
                    (2648, "on_pb", "f", "internal", "statement_timestamp", None, 25, [], None, None),
                    # Witness 1C: min(inet) renamed to string_agg
                    (3538, "string_agg", "a", "internal", "aggregate_dummy", None, 25, [25, 25], None, "text, text"),
                    (3566, "string_agg", "a", "internal", "aggregate_dummy", None, 869, [869], None, "inet"),
                    # Extra: point_distance renamed onto stock-mixed `text` -> NOT in ALLOWED_STOCK_MIXED_SPATIAL_ROWS!
                    (992, "text", "f", "internal", "point_distance", None, 23, [600, 600], None, None),
                    # Extra: renamed aggregate min(point) -> agg_id_args != 'inet'!
                    (3567, "min", "a", "internal", "aggregate_dummy", None, 600, [600], None, "point"),
                ],
            ),
            # Also verify a user view calling inetnot() / on_pb() is STILL caught by Invariant A
            # even when now() was renamed to inetnot and statement_timestamp() was renamed to on_pb!
            (
                lambda q: "pg_catalog.pg_get_viewdef(c.oid, true)" in q and "NOT IN ('pg_catalog'" in q,
                [("spine", "adv_v_1b", "SELECT pg_catalog.inetnot(NULL), pg_catalog.on_pb(NULL, NULL)")],
            ),
        ]
        violations, _ = audit_live_catalog(_FakeConn(responses))
        for clean_sub in ("lseg_length", "path_length", "network_show", "macaddr_trunc", "macaddr8_trunc", "missing required stock"):
            self.assertFalse(
                any(clean_sub in v for v in violations),
                f"Stock mixed spatial row {clean_sub!r} must not be flagged: {violations!r}",
            )
        for expected in (
            "pg_catalog.abs has unexpected mixed spatial/non-spatial overloads",
            "pg_catalog.inetnot has unexpected mixed spatial/non-spatial overloads",
            "pg_catalog.on_pb has unexpected mixed spatial/non-spatial overloads",
            "pg_catalog.string_agg has unexpected mixed spatial/non-spatial overloads",
            "pg_catalog.text (oid=992) has unexpected spatial overload (kind='f', lang='internal', prosrc='point_distance'",
            "pg_catalog.min (oid=3567) has unexpected spatial overload (kind='a', lang='internal', prosrc='aggregate_dummy', args=('point',), agg_args='point')",
            "[Invariant A] view spine.adv_v_1b: forbidden spatial/network/location token 'inetnot'",
            "[Invariant A] view spine.adv_v_1b: forbidden spatial/network/location token 'on_pb'",
        ):
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P0-1] Mixed-overload closure missed {expected!r}; got {violations!r}",
            )

    def test_sidekick_r1_p1_1_pg_catalog_proname_proargnames_and_conv_pin_unit(self):
        """[P1-1] Zero-DB unit proof that ALL pg_catalog oid<16384 proname &
        proargnames are audited for location identifiers and pg_conversion C
        handlers are pinned to the exact 84-entry ALLOWED_PG_CONVERSION_HANDLERS."""
        self.assertEqual(len(ALLOWED_PG_CONVERSION_HANDLERS), 84)

        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for pred, rows in self._responses:
                    if pred(query):
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        responses = [
            (
                lambda q: "FROM pg_catalog.pg_type t" in q and "t.typcategory" in q and "WHERE" not in q,
                [
                    (25, "pg_catalog", "text", "b", 0, 0, 0, "S"),
                    (869, "pg_catalog", "inet", "b", 0, 0, 0, "I"),
                ],
            ),
            (
                lambda q: "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosrc" in q,
                [
                    # Stock PG18 utilities whose built-in names/params contain location/address -> 0 FPs!
                    (3778, "pg_tablespace_location", "f", "internal", "pg_tablespace_location", None, 25, [25], None, None),
                    (3954, "pg_get_object_address", "f", "internal", "pg_get_object_address", ["type", "object_names"], 25, [25], None, None),
                    (3839, "pg_identify_object_as_address", "f", "internal", "pg_identify_object_as_address", ["classid"], 25, [25], None, None),
                    (2022, "pg_stat_get_activity", "f", "internal", "pg_stat_get_activity", ["pid", "client_addr", "client_hostname", "client_port"], 25, [25], [869], None),
                    (3401, "pg_hba_file_rules", "f", "internal", "pg_hba_file_rules", ["rule_number", "address"], 25, [], None, None),
                    (3566, "pg_event_trigger_dropped_objects", "f", "internal", "pg_event_trigger_dropped_objects", ["address_names", "address_args"], 25, [], None, None),
                    (3552, "inet_gist_union", "f", "internal", "inet_gist_union", None, 25, [25], None, None),
                    (3180, "macaddr_sortsupport", "f", "internal", "macaddr_sortsupport", None, 25, [25], None, None),
                    # Side-Kick R1 [P1-1] attacks -> MUST ALL FAIL!
                    (1299, "user_latitude", "f", "internal", "now", None, 25, [], None, None),
                    (2335, "home_address", "a", "internal", "aggregate_dummy", None, 25, [25], None, "anynonarray"),
                    (871, "upper", "f", "internal", "upper", ["user_latitude"], 25, [25], None, None),
                    (4330, "user_latitude", "f", "c", "utf8_to_iso8859_1", None, 25, [25], None, None),
                ],
            ),
            (
                lambda q: "WHERE n.nspname = 'pg_catalog'" in q and "p.oid < 16384" in q,
                [
                    # Renamed pg_conversion C handler -> MUST fail ALLOWED_PG_CONVERSION_HANDLERS!
                    (4330, "user_latitude", "f", "c", False, "$libdir/utf8_and_iso8859_1", "utf8_to_iso8859_1", None, False, "integer, integer, cstring, internal, integer, boolean", None, None, False, True),
                    # Stock pg_conversion C handler -> MUST pass with 0 FPs!
                    (4331, "utf8_to_iso8859_1", "f", "c", False, "$libdir/utf8_and_iso8859_1", "utf8_to_iso8859_1", None, False, "integer, integer, cstring, internal, integer, boolean", None, None, False, True),
                ],
            ),
        ]
        violations, _ = audit_live_catalog(_FakeConn(responses))
        for clean_name in (
            "pg_tablespace_location",
            "pg_get_object_address",
            "pg_identify_object_as_address",
            "pg_stat_get_activity",
            "pg_hba_file_rules",
            "pg_event_trigger_dropped_objects",
            "inet_gist_union",
            "macaddr_sortsupport",
            "pg_catalog.utf8_to_iso8859_1",
        ):
            self.assertFalse(
                any(clean_name in v for v in violations),
                f"Stock PG18 builtin {clean_name!r} must not be flagged: {violations!r}",
            )
        for expected in (
            "pg_catalog.user_latitude (oid=1299) name matches",
            "pg_catalog.home_address (oid=2335) name matches",
            "pg_catalog.upper (oid=871) param 'user_latitude' matches",
            "pg_catalog.user_latitude (oid=4330) name matches",
            "pg_catalog.user_latitude(integer, integer, cstring, internal, integer, boolean) (oid=4330) has unapproved C handler",
        ):
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P1-1] audit missed {expected!r}; got {violations!r}",
            )

    def test_sidekick_r1_p1_2_single_octal_escape_bytea_literals(self):
        """[P1-2] Single-octal-escape bytea literals (`>= 1` `\\ddd` escape)
        MUST be decoded and caught by Invariant B."""
        witnesses = [
            r"SELECT 'po\151nt';",
            r"SELECT 'lat\151tude';",
            r"SELECT 'home_\141ddress';",
            r"SELECT 'client_\151p';",
            r"SELECT 'exec\165te';",
            r"SELECT 'geoh\141sh';",
        ]
        for sql in witnesses:
            v = audit_sql_definition(sql, context="sk-r1-p1-2")
            self.assertTrue(
                any("[Invariant B]" in m for m in v),
                f"[P1-2] Invariant B missed single-octal witness {sql!r} -> {v}",
            )

    def test_sidekick_r1_p2_1_pg_collation_and_pg_ls_prefix(self):
        """[P2-1] Custom pg_collation (oid >= 16384) and all PG18 pg_ls_*
        directory-listing functions MUST fail closed."""
        for fn in (
            "pg_ls_logdir",
            "pg_ls_waldir",
            "pg_ls_tmpdir",
            "pg_ls_archive_statusdir",
            "pg_ls_logicalsnapdir",
            "pg_ls_logicalmapdir",
            "pg_ls_replslotdir",
        ):
            vc = audit_sql_definition(f"SELECT * FROM {fn}();", context="sk-r1-p2-1-c")
            self.assertTrue(any("[Invariant C]" in m for m in vc), (fn, vc))
            vb = audit_sql_definition(f"SELECT '{fn}';", context="sk-r1-p2-1-b")
            self.assertTrue(any("[Invariant B]" in m for m in vb), (fn, vb))
            self.assertTrue(_is_forbidden_internal_prosrc(fn))

        class _FakeCursor:
            def __init__(self):
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                if "FROM pg_catalog.pg_collation col" in query:
                    self._rows = [("spine", "user_latitude", "c", "C", 23001)]
                else:
                    self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def cursor(self):
                return _FakeCursor()

        violations, _ = audit_live_catalog(_FakeConn())
        self.assertTrue(any("[Layer 1 Collation]" in v for v in violations), violations)
        self.assertTrue(any("collation spine.user_latitude matches" in v for v in violations), violations)

    def test_sidekick_r2_p0_1_mixed_spatial_blocker_pruning_and_hijack_unit(self):
        """[P0-1] Zero-DB unit proof curing Side-Kick R2 Witnesses 1A, 1B, 1C,
        plus oid >= 16384 user spatial overload and `family` hijack closure."""
        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for pred, rows in self._responses:
                    if pred(query):
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        stock_types = [
            (16, "pg_catalog", "bool", "b", 0, 0, 0, "B"),
            (17, "pg_catalog", "bytea", "b", 0, 0, 0, "U"),
            (18, "pg_catalog", "char", "b", 0, 0, 0, "S"),
            (19, "pg_catalog", "name", "b", 0, 0, 0, "S"),
            (23, "pg_catalog", "int4", "b", 0, 0, 0, "N"),
            (25, "pg_catalog", "text", "b", 0, 0, 0, "S"),
            (600, "pg_catalog", "point", "b", 701, 0, 0, "G"),
            (601, "pg_catalog", "lseg", "b", 600, 0, 0, "G"),
            (602, "pg_catalog", "path", "b", 0, 0, 0, "G"),
            (603, "pg_catalog", "box", "b", 600, 0, 0, "G"),
            (701, "pg_catalog", "float8", "b", 0, 0, 0, "N"),
            (774, "pg_catalog", "macaddr8", "b", 0, 0, 0, "U"),
            (829, "pg_catalog", "macaddr", "b", 0, 0, 0, "U"),
            (869, "pg_catalog", "inet", "b", 0, 0, 0, "I"),
            (1042, "pg_catalog", "bpchar", "b", 0, 0, 0, "S"),
            (1560, "pg_catalog", "bit", "b", 0, 0, 0, "V"),
            (1700, "pg_catalog", "numeric", "b", 0, 0, 0, "N"),
            (3614, "pg_catalog", "tsvector", "b", 0, 0, 0, "U"),
        ]

        def _run(pg_proc_rows, user_views):
            responses = [
                (
                    lambda q: "FROM pg_catalog.pg_type t" in q and "t.typcategory" in q and "WHERE" not in q,
                    stock_types,
                ),
                (
                    lambda q: "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosrc" in q,
                    pg_proc_rows,
                ),
                (
                    lambda q: "pg_catalog.pg_get_viewdef(c.oid, true)" in q and "NOT IN ('pg_catalog'" in q,
                    user_views,
                ),
            ]
            violations, _ = audit_live_catalog(_FakeConn(responses))
            return violations

        # 0. Clean stock PG18 baseline -> 0 FPs on all 5 mixed names + `family` column
        stock_procs = [
            (1317, "length", "f", "internal", "textlen", None, 23, [25], None, None),
            (1372, "length", "f", "internal", "bpcharlen", None, 23, [1042], None, None),
            (1948, "length", "f", "internal", "byteaoctetlen", None, 23, [17], None, None),
            (1581, "length", "f", "internal", "bitlength", None, 23, [1560], None, None),
            (3711, "length", "f", "internal", "tsvector_length", None, 23, [3614], None, None),
            (2012, "length", "f", "internal", "bytea_string_length", None, 23, [17, 19], None, None),
            (1532, "length", "f", "internal", "lseg_length", None, 701, [601], None, None),
            (1533, "length", "f", "internal", "path_length", None, 701, [602], None, None),
            (2116, "max", "a", "internal", "aggregate_dummy", None, 25, [25], None, "text"),
            (3564, "max", "a", "internal", "aggregate_dummy", None, 869, [869], None, "inet"),
            (2132, "min", "a", "internal", "aggregate_dummy", None, 25, [25], None, "text"),
            (3565, "min", "a", "internal", "aggregate_dummy", None, 869, [869], None, "inet"),
            (112, "text", "f", "internal", "booltext", None, 25, [16], None, None),
            (401, "text", "f", "internal", "rtrim1", None, 25, [1042], None, None),
            (946, "text", "f", "internal", "char_text", None, 25, [18], None, None),
            (406, "text", "f", "internal", "name_text", None, 25, [19], None, None),
            (730, "text", "f", "internal", "network_show", None, 25, [869], None, None),
            (228, "trunc", "f", "internal", "dtrunc", None, 701, [701], None, None),
            (1710, "trunc", "f", "sql", "", None, 1700, [1700], None, None),
            (436, "trunc", "f", "internal", "macaddr_trunc", None, 829, [829], None, None),
            (4128, "trunc", "f", "internal", "macaddr8_trunc", None, 774, [774], None, None),
            (711, "family", "f", "internal", "network_family", None, 23, [869], None, None),
        ]
        v_clean = _run(
            stock_procs,
            [
                (
                    "spine",
                    "benign_stock_view",
                    "SELECT pg_catalog.length('abc'), pg_catalog.text('a'::bpchar), "
                    "pg_catalog.min('a'), pg_catalog.max('b'), pg_catalog.trunc(1.5), family "
                    "FROM spine.taxonomy_leaves",
                ),
            ],
        )
        self.assertEqual(v_clean, [], f"Stock PG18 mixed baseline must have 0 FPs: {v_clean!r}")

        # Witness 1A: Prune ALL non-spatial `text(...)` (has_non_spatial=False) +
        # hijack `point_distance`, `box_contain_pt`, `network_subeq` onto `text`.
        v_1a = _run(
            [
                (991, "text", "f", "internal", "point_distance", None, 701, [600, 600], None, None),
                (483, "text", "f", "internal", "box_contain_pt", None, 16, [603, 600], None, None),
                (928, "text", "f", "internal", "network_subeq", None, 16, [869, 869], None, None),
            ],
            [
                ("spine", "adv_v_1a", "SELECT pg_catalog.text('(37.77,-122.42)', '(37.78,-122.41)')"),
            ],
        )
        for expected in (
            "pg_catalog.text (oid=991) has unexpected spatial overload (kind='f', lang='internal', prosrc='point_distance'",
            "pg_catalog.text (oid=483) has unexpected spatial overload (kind='f', lang='internal', prosrc='box_contain_pt'",
            "pg_catalog.text (oid=928) has unexpected spatial overload (kind='f', lang='internal', prosrc='network_subeq'",
            "pg_catalog.text is missing required stock non-spatial blocker overload (kind='f', lang='internal', prosrc='booltext'",
            "[Invariant A] view spine.adv_v_1a: forbidden spatial/network/location token 'text'",
        ):
            self.assertTrue(any(expected in v for v in v_1a), f"Witness 1A missed {expected!r}: {v_1a!r}")

        # Witness 1B: Prune 1-arg non-spatial `length(...)` + `length(lseg)` while
        # keeping 2-arg `length(bytea, name)` (has_non_spatial=True) + 1-arg `length(path)`.
        v_1b = _run(
            [
                (2012, "length", "f", "internal", "bytea_string_length", None, 23, [17, 19], None, None),
                (1533, "length", "f", "internal", "path_length", None, 701, [602], None, None),
            ],
            [
                ("spine", "adv_v_1b", "SELECT pg_catalog.length('[(37.77,-122.42),(37.78,-122.41)]')"),
            ],
        )
        for expected in (
            "pg_catalog.length is missing required stock non-spatial blocker overload (kind='f', lang='internal', prosrc='textlen'",
            "pg_catalog.length is missing required stock non-spatial blocker overload (kind='f', lang='internal', prosrc='bpcharlen'",
            "[Invariant A] view spine.adv_v_1b: forbidden spatial/network/location token 'length'",
        ):
            self.assertTrue(any(expected in v for v in v_1b), f"Witness 1B missed {expected!r}: {v_1b!r}")

        # Witness 1C: Prune non-spatial `text(...)`, `min(...)`, `trunc(...)` leaving
        # `text(inet)`, `min(inet)` + hijacked `min(point, point)`, and `trunc(macaddr)`.
        v_1c = _run(
            [
                (730, "text", "f", "internal", "network_show", None, 25, [869], None, None),
                (3565, "min", "a", "internal", "aggregate_dummy", None, 869, [869], None, "inet"),
                (991, "min", "f", "internal", "point_distance", None, 701, [600, 600], None, None),
                (436, "trunc", "f", "internal", "macaddr_trunc", None, 829, [829], None, None),
            ],
            [
                (
                    "spine",
                    "adv_v_1c",
                    "SELECT pg_catalog.text('192.0.2.5/24'), "
                    "pg_catalog.min('192.0.2.5/24'), "
                    "pg_catalog.trunc('08:00:2b:01:02:03')",
                ),
            ],
        )
        for expected in (
            "pg_catalog.text is missing required stock non-spatial blocker overload",
            "pg_catalog.min is missing required stock non-spatial blocker overload (kind='a', lang='internal', prosrc='aggregate_dummy', args=('text',))",
            "pg_catalog.min (oid=991) has unexpected spatial overload (kind='f', lang='internal', prosrc='point_distance'",
            "pg_catalog.trunc is missing required stock non-spatial blocker overload (kind='f', lang='internal', prosrc='dtrunc'",
            "pg_catalog.trunc is missing required stock non-spatial blocker overload (kind='f', lang='sql', prosrc=None, args=('numeric',))",
            "[Invariant A] view spine.adv_v_1c: forbidden spatial/network/location token 'text'",
            "[Invariant A] view spine.adv_v_1c: forbidden spatial/network/location token 'min'",
            "[Invariant A] view spine.adv_v_1c: forbidden spatial/network/location token 'trunc'",
        ):
            self.assertTrue(any(expected in v for v in v_1c), f"Witness 1C missed {expected!r}: {v_1c!r}")

        # Extra closure: user `oid >= 16384` spatial overload on `length` AND
        # hijack onto excluded proname `family` MUST fail closed & enter dynamic_forbidden_a!
        v_extra = _run(
            stock_procs
            + [
                (25001, "length", "f", "sql", "", None, 701, [600, 600], None, None),
                (991, "family", "f", "internal", "point_distance", None, 701, [600, 600], None, None),
            ],
            [
                ("spine", "adv_v_extra", "SELECT pg_catalog.length('a'), family FROM spine.t"),
            ],
        )
        for expected in (
            "[Invariant A] view spine.adv_v_extra: forbidden spatial/network/location token 'length'",
            "pg_catalog.family (oid=991) has unexpected overload under excluded name 'family'",
            "[Invariant A] view spine.adv_v_extra: forbidden spatial/network/location token 'family'",
        ):
            self.assertTrue(any(expected in v for v in v_extra), f"Extra closure missed {expected!r}: {v_extra!r}")

    def test_sidekick_r2_p2_1_pg_catalog_loc_proname_exact_pin_unit(self):
        """[P2-1] Zero-DB unit proof that `inet_gist_*`, `spg_inet_*`, and
        `macaddr_sortsupport` have NO prefix/name-only exemption: only exact
        stock `(proname, prosrc)` internal pairs pass, while renamed builtins
        like `ALTER FUNCTION pg_catalog.now() RENAME TO inet_gist_custom` fail."""
        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for pred, rows in self._responses:
                    if pred(query):
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        stock_rows = [
            (3551, "inet_gist_consistent", "f", "internal", "inet_gist_consistent", None, 25, [25], None, None),
            (3552, "inet_gist_union", "f", "internal", "inet_gist_union", None, 25, [25], None, None),
            (3553, "inet_gist_compress", "f", "internal", "inet_gist_compress", None, 25, [25], None, None),
            (3554, "inet_gist_fetch", "f", "internal", "inet_gist_fetch", None, 25, [25], None, None),
            (3555, "inet_gist_penalty", "f", "internal", "inet_gist_penalty", None, 25, [25], None, None),
            (3556, "inet_gist_picksplit", "f", "internal", "inet_gist_picksplit", None, 25, [25], None, None),
            (3557, "inet_gist_same", "f", "internal", "inet_gist_same", None, 25, [25], None, None),
            (4054, "inet_spg_config", "f", "internal", "inet_spg_config", None, 25, [25], None, None),
            (4055, "inet_spg_choose", "f", "internal", "inet_spg_choose", None, 25, [25], None, None),
            (4056, "inet_spg_picksplit", "f", "internal", "inet_spg_picksplit", None, 25, [25], None, None),
            (4057, "inet_spg_inner_consistent", "f", "internal", "inet_spg_inner_consistent", None, 25, [25], None, None),
            (4058, "inet_spg_leaf_consistent", "f", "internal", "inet_spg_leaf_consistent", None, 25, [25], None, None),
            (3180, "macaddr_sortsupport", "f", "internal", "macaddr_sortsupport", None, 25, [25], None, None),
        ]
        attack_rows = [
            (1299, "inet_gist_custom", "f", "internal", "now", None, 25, [], None, None),
            (1300, "spg_inet_custom", "f", "internal", "now", None, 25, [], None, None),
            (1301, "inet_gist_union", "f", "internal", "now", None, 25, [], None, None),
            (1302, "macaddr_sortsupport", "f", "internal", "now", None, 25, [], None, None),
            (1303, "inet_gist_union", "f", "sql", "inet_gist_union", None, 25, [], None, None),
        ]
        responses = [
            (
                lambda q: "FROM pg_catalog.pg_type t" in q and "t.typcategory" in q and "WHERE" not in q,
                [(25, "pg_catalog", "text", "b", 0, 0, 0, "S")],
            ),
            (
                lambda q: "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosrc" in q,
                stock_rows + attack_rows,
            ),
        ]
        violations, _ = audit_live_catalog(_FakeConn(responses))
        for poid, pname, *_ in stock_rows:
            self.assertFalse(
                any(f"pg_catalog.{pname} (oid={poid})" in v for v in violations),
                f"Stock PG18 hook pg_catalog.{pname} (oid={poid}) must not be flagged: {violations!r}",
            )
        for poid, pname, *_ in attack_rows:
            expected = f"pg_catalog.{pname} (oid={poid}) name matches"
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P2-1] Missed renamed builtin {expected!r}: {violations!r}",
            )

    def test_round3_local_attacker_leading_underscore_dynamic_forbidden_a_and_family_unit(self):
        """[P0-1 / P2-1] Zero-DB unit proof that:
        1. Leading-underscore renames (`_pt`, `_d`, `_bx`, `_bc`, `_text`,
           `_length`, `_trunc`, `___`) in `dynamic_forbidden_a` are caught by
           BOTH `audit_sql_definition` AND `audit_live_catalog`.
        2. Renaming forbidden internal builtins (`pg_read_file`, `query_to_xml`,
           `inet_client_port`) onto `_family` is caught by Section 20b #1b
           (no `_is_static_layer2_banned_name` exemption for `family` / `_family`),
           while stock `family(inet)` produces 0 FPs."""
        renamed_targets = ("_pt", "_d", "_bx", "_bc", "_text", "_length", "_trunc", "___")

        # 1. Direct audit_sql_definition proof with leading-underscore extra_forbidden_a
        for name in renamed_targets:
            v = audit_sql_definition(
                f"SELECT pg_catalog.{name}('(0,0)', '(1,1)')",
                context="local-atk-underscore",
                extra_forbidden_a=frozenset({name}),
            )
            self.assertTrue(
                any(f"forbidden spatial/network/location token {name!r}" in m for m in v),
                f"[P0-1] audit_sql_definition missed leading-underscore {name!r}: {v!r}",
            )

        # 2. Full audit_live_catalog proof (leading-underscore dynamic_forbidden_a + _family rename)
        class _FakeCursor:
            def __init__(self, responses):
                self._responses = responses
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, query):
                for pred, rows in self._responses:
                    if pred(query):
                        self._rows = rows
                        return
                self._rows = []

            def fetchall(self):
                return self._rows

        class _FakeConn:
            def __init__(self, responses):
                self._responses = responses

            def cursor(self):
                return _FakeCursor(self._responses)

        pg_proc_rows = [
            # Stock PG18 family(inet) -> 0 FPs!
            (711, "family", "f", "internal", "network_family", None, 23, [869], None, None),
            # Leading-underscore spatial/network renames -> MUST ALL enter dynamic_forbidden_a!
            (991, "_pt", "f", "internal", "point_in", None, 600, [25], None, None),
            (992, "_d", "f", "internal", "point_distance", None, 701, [600, 600], None, None),
            (993, "_bx", "f", "internal", "box_in", None, 603, [25], None, None),
            (994, "_bc", "f", "internal", "box_contain_pt", None, 16, [603, 600], None, None),
            (995, "_text", "f", "internal", "network_show", None, 25, [869], None, None),
            (996, "_length", "f", "internal", "path_length", None, 701, [602], None, None),
            (997, "_trunc", "f", "internal", "macaddr_trunc", None, 829, [829], None, None),
            (998, "___", "f", "internal", "network_subeq", None, 16, [869, 869], None, None),
            # [P2-1] Forbidden internal builtins renamed to `_family` -> MUST ALL fail Section 20b #1b!
            (2624, "_family", "f", "internal", "pg_read_file_all", None, 25, [25], None, None),
            (2925, "_family", "f", "internal", "query_to_xml", None, 25, [25], None, None),
            (2197, "_family", "f", "internal", "inet_client_port", None, 23, [], None, None),
        ]
        user_views = [
            (
                "spine",
                f"adv_u_{idx}",
                f"SELECT pg_catalog.{name}('(0,0)')",
            )
            for idx, name in enumerate(renamed_targets)
        ]
        responses = [
            (
                lambda q: "FROM pg_catalog.pg_type t" in q and "t.typcategory" in q and "WHERE" not in q,
                [
                    (16, "pg_catalog", "bool", "b", 0, 0, 0, "B"),
                    (23, "pg_catalog", "int4", "b", 0, 0, 0, "N"),
                    (25, "pg_catalog", "text", "b", 0, 0, 0, "S"),
                    (600, "pg_catalog", "point", "b", 701, 0, 0, "G"),
                    (602, "pg_catalog", "path", "b", 0, 0, 0, "G"),
                    (603, "pg_catalog", "box", "b", 600, 0, 0, "G"),
                    (701, "pg_catalog", "float8", "b", 0, 0, 0, "N"),
                    (829, "pg_catalog", "macaddr", "b", 0, 0, 0, "U"),
                    (869, "pg_catalog", "inet", "b", 0, 0, 0, "I"),
                ],
            ),
            (
                lambda q: "SELECT p.oid, p.proname, p.prokind, l.lanname, p.prosrc" in q,
                pg_proc_rows,
            ),
            (
                lambda q: "pg_catalog.pg_get_viewdef(c.oid, true)" in q and "NOT IN ('pg_catalog'" in q,
                user_views,
            ),
        ]
        violations, _ = audit_live_catalog(_FakeConn(responses))
        self.assertFalse(
            any("pg_catalog.family (oid=711)" in v for v in violations),
            f"Stock pg_catalog.family(inet) must not be flagged: {violations!r}",
        )
        for idx, name in enumerate(renamed_targets):
            expected = f"[Invariant A] view spine.adv_u_{idx}: forbidden spatial/network/location token {name!r}"
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P0-1] audit_live_catalog missed leading-underscore {name!r}: {violations!r}",
            )
        for poid, sym in (
            (2624, "pg_read_file_all"),
            (2925, "query_to_xml"),
            (2197, "inet_client_port"),
        ):
            expected = f"pg_catalog._family (oid={poid}) aliases forbidden internal symbol {sym!r}"
            self.assertTrue(
                any(expected in v for v in violations),
                f"[P2-1] Section 20b #1b missed `_family` alias {expected!r}: {violations!r}",
            )


# ── Live PostgreSQL 18 Integration Tests ─────────────────────────────────────

class NoPersonLocationSchemaLiveTest(unittest.TestCase):
    """Live PG18 catalog + adversarial DDL mutation tests using ``db_util.start_db()``."""

    @classmethod
    def setUpClass(cls):
        import psycopg

        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "conn", None) is not None and not cls.conn.closed:
            cls.conn.close()

    def _assert_ddl_caught(self, ddl_statements: list[str], expected_substr: str) -> None:
        """Apply adversarial DDL inside a rolled-back live PG18 transaction and
        prove ``audit_live_catalog`` catches it with ``expected_substr``."""
        import psycopg

        tx = psycopg.connect(db_util.DSN, autocommit=False)
        try:
            with tx.cursor() as cur:
                for stmt in ddl_statements:
                    cur.execute(stmt)
            violations, _ = audit_live_catalog(tx)
            self.assertTrue(
                any(expected_substr in v for v in violations),
                f"Expected {expected_substr!r} for DDL {ddl_statements!r}, got {violations!r}",
            )
        finally:
            tx.rollback()
            tx.close()

    def _assert_ddl_allowed(self, ddl_statements: list[str]) -> None:
        """Apply lawful DDL inside a rolled-back live PG18 transaction and
        prove ``audit_live_catalog`` reports zero false positives."""
        import psycopg

        tx = psycopg.connect(db_util.DSN, autocommit=False)
        try:
            with tx.cursor() as cur:
                for stmt in ddl_statements:
                    cur.execute(stmt)
            violations, _ = audit_live_catalog(tx)
            self.assertEqual(
                violations,
                [],
                f"Unexpected false positive(s) for lawful DDL {ddl_statements!r}: {violations!r}",
            )
        finally:
            tx.rollback()
            tx.close()

    def test_live_migrated_database_has_zero_person_location_violations(self):
        violations, matched_pins = audit_live_catalog(self.conn)
        self.assertEqual(
            violations,
            [],
            "Live freshly migrated PG18 database must have zero person-location violations",
        )
        expected_pins = (
            set(LEGACY_INVARIANT_A_PINS)
            | set(LEGACY_INVARIANT_B_PINS)
            | set(LEGACY_INVARIANT_C_PINS)
        )
        self.assertEqual(
            matched_pins,
            expected_pins,
            "Every SHA-256 legacy pin must match an active live pg_proc entry",
        )

    def test_live_catches_spatial_network_types_direct_and_wrapped(self):
        cases = [
            # Direct column types
            (["CREATE TABLE spine.adv_pt (id int, p point)"], "[Layer 1 Type]"),
            (["CREATE TABLE spine.adv_inet (id int, x inet)"], "[Layer 1 Type]"),
            (["CREATE TABLE spine.adv_cidr (id int, x cidr)"], "[Layer 1 Type]"),
            (["CREATE TABLE spine.adv_mac (id int, x macaddr8)"], "[Layer 1 Type]"),
            # Array wrapping
            (["CREATE TABLE spine.adv_arr (id int, pts point[])"], "[Layer 1 Type]"),
            # Nested domain wrapping
            (
                [
                    "CREATE DOMAIN spine.adv_d1 AS inet",
                    "CREATE DOMAIN spine.adv_d2 AS spine.adv_d1",
                    "CREATE TABLE spine.adv_dom (id int, x spine.adv_d2)",
                ],
                "[Layer 1 Type]",
            ),
            # Composite type wrapping
            (
                [
                    "CREATE TYPE spine.adv_c1 AS (a text, b box)",
                    "CREATE TABLE spine.adv_comp (id int, x spine.adv_c1[])",
                ],
                "[Layer 1 Type]",
            ),
            # Range & multirange wrapping
            (
                [
                    "CREATE TYPE spine.adv_irange AS RANGE (subtype = inet)",
                    "CREATE TABLE spine.adv_rng (id int, r spine.adv_irange)",
                ],
                "[Layer 1 Type]",
            ),
            # View & materialized view exposing spatial/network type
            (["CREATE VIEW spine.adv_v AS SELECT point(0, 0) AS v"], "[Layer 1 Type]"),
            (
                ["CREATE MATERIALIZED VIEW spine.adv_mv AS SELECT inet '192.0.2.1' AS v"],
                "[Layer 1 Type]",
            ),
            # Function return / OUT parameter types
            (
                [
                    "CREATE FUNCTION spine.adv_out(OUT p macaddr) LANGUAGE sql "
                    "AS $$ SELECT macaddr '08:00:2b:01:02:03' $$"
                ],
                "[Layer 1 Type]",
            ),
        ]
        for ddl, expected in cases:
            with self.subTest(ddl=ddl[0]):
                self._assert_ddl_caught(ddl, expected)

    def test_live_catches_identifiers_comments_json_ratchet_and_extensibility(self):
        cases = [
            # Location identifiers (including Unicode NFKD / homoglyph / zero-width / enum / comment)
            (["CREATE TABLE spine.adv_loc (id int, user_lat double precision)"], "[Layer 1 Identifier]"),
            (["CREATE TABLE spine.adv_addr (id int, home_address text)"], "[Layer 1 Identifier]"),
            (["CREATE TABLE spine.adv_ip (id int, client_ip text)"], "[Layer 1 Identifier]"),
            (['CREATE TABLE spine.adv_zw (id int, "lat\u200bitude" text)'], "[Layer 1 Identifier]"),
            (['CREATE TABLE spine.adv_hg (id int, "l\u0430titude" text)'], "[Layer 1 Identifier]"),
            (["CREATE TYPE spine.adv_e AS ENUM ('ok', 'home_address')"], "[Layer 1 Identifier]"),
            (
                [
                    "CREATE TABLE spine.adv_cm (id int, note text)",
                    "COMMENT ON COLUMN spine.adv_cm.note IS 'tracks user latitude'",
                ],
                "[Layer 1 Comment]",
            ),
            # Unapproved JSON/JSONB column (direct, array, domain, view)
            (["CREATE TABLE spine.adv_jb (id int, bag jsonb)"], "[Layer 1 JSON Ratchet]"),
            (["CREATE TABLE spine.adv_ja (id int, bags json[])"], "[Layer 1 JSON Ratchet]"),
            (["CREATE VIEW spine.adv_jv AS SELECT '{}'::jsonb AS bag"], "[Layer 1 JSON Ratchet]"),
            # Untrusted language / internal wrapper / custom rule / FDW / custom operator
            (
                [
                    "CREATE FUNCTION spine.adv_int() RETURNS inet LANGUAGE internal "
                    "AS 'inet_client_addr'"
                ],
                "[Layer 1 Language]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_rt (id int)",
                    "CREATE RULE adv_rule AS ON INSERT TO spine.adv_rt DO NOTHING",
                ],
                "[Layer 1 Rule]",
            ),
            (["CREATE FOREIGN DATA WRAPPER adv_fdw"], "[Layer 1 FDW]"),
            (["CREATE EXTENSION vector"], "[Layer 1 Extension]"),
            # pg_temp & information_schema pollution ([P0-1])
            (["CREATE TEMP TABLE adv_tmp (p point)"], "[Layer 1 Type]"),
            (["CREATE TABLE information_schema.adv_is (id int)"], "[Layer 1 System Pollution]"),
            (
                [
                    "CREATE FUNCTION information_schema.adv_fn() RETURNS int LANGUAGE sql "
                    "AS $$ SELECT 1 $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE FUNCTION information_schema._pg_evil() RETURNS text LANGUAGE sql "
                    "AS $$ SELECT '(0,0)'::point::text $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                ["CREATE VIEW information_schema.adv_v AS SELECT 1 AS ok"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER TABLE information_schema.sql_features ADD COLUMN extra_col text"],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER TABLE information_schema.sql_features "
                    "ADD CONSTRAINT adv_ck CHECK (feature_id <> '')"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER TABLE information_schema.sql_features "
                    "ALTER COLUMN comments SET DEFAULT 'x'"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE INDEX adv_is_idx ON information_schema.sql_features (feature_id)"
                ],
                "[Layer 1 System Pollution]",
            ),
            # In-place information_schema mutations preserving oid < 16384 ([P0] delta)
            (
                [
                    "CREATE OR REPLACE FUNCTION information_schema._pg_truetypid(pg_attribute, pg_type) "
                    "RETURNS oid LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$ "
                    "SELECT CASE WHEN pg_catalog.inet_client_addr() IS NOT NULL "
                    "THEN $2.typbasetype ELSE $1.atttypid END $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE OR REPLACE VIEW information_schema.information_schema_catalog_name AS "
                    "SELECT pg_catalog.inet_client_addr()::text::information_schema.sql_identifier "
                    "AS catalog_name"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "ALTER DOMAIN information_schema.character_data "
                    "SET DEFAULT pg_catalog.inet_client_addr()::text"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER DOMAIN information_schema.time_stamp "
                    "SET DEFAULT '2026-01-01 00:00:00+00'::timestamptz"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER DOMAIN information_schema.time_stamp "
                    "SET DEFAULT (CASE WHEN pg_catalog.inet_client_addr() IS NOT NULL "
                    "THEN now() ELSE now() END)"
                ],
                "[Invariant A]",
            ),
            # Side-Kick R1 [P0-1] pgcrypto ownership short-circuit probes
            (
                [
                    "CREATE OR REPLACE FUNCTION public.gen_salt(text) RETURNS text "
                    "LANGUAGE c STRICT PARALLEL SAFE SET search_path = information_schema "
                    "AS '$libdir/pgcrypto', 'pg_gen_salt'"
                ],
                "[Layer 1 Proc]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION public.gen_salt(user_lat text) RETURNS text "
                    "LANGUAGE c STRICT PARALLEL SAFE AS '$libdir/pgcrypto', 'pg_gen_salt'"
                ],
                "[Layer 1 Identifier]",
            ),
            (
                [
                    "CREATE FUNCTION public.adv_pgc(x point) RETURNS text LANGUAGE c "
                    "AS '$libdir/pgcrypto', 'pg_gen_salt'",
                    "ALTER EXTENSION pgcrypto ADD FUNCTION public.adv_pgc(point)",
                ],
                "[Layer 1 Language]",
            ),
            # Side-Kick R1 [P0-3] catalog blind spots: information_schema stats, publication,
            # child partition bound, information_schema proargnames, shell type, jsonb range
            (
                [
                    "CREATE STATISTICS information_schema.adv_is_stx "
                    "ON feature_id, feature_name FROM information_schema.sql_features"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_pub_t (id int)",
                    "CREATE PUBLICATION adv_pub FOR TABLE spine.adv_pub_t WHERE (id > 0)",
                ],
                "[Layer 1 Publication]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_p_par (t text) PARTITION BY LIST (t)",
                    "CREATE TABLE spine.adv_p_ch PARTITION OF spine.adv_p_par FOR VALUES IN ('point')",
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION information_schema._pg_truetypid(user_lat pg_attribute, t pg_type) "
                    "RETURNS oid LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$ "
                    "SELECT CASE WHEN $2.typtype = 'd' THEN $2.typbasetype ELSE $1.atttypid END $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (["CREATE TYPE spine.adv_shell"], "[Layer 1 Type]"),
            (
                ["CREATE TYPE spine.adv_jrange AS RANGE (subtype = jsonb)"],
                "[Layer 1 JSON Ratchet]",
            ),
            # Side-Kick R1 [P2-6] pg_description (<16384 information_schema) & pg_shdescription
            (
                ["COMMENT ON TABLE information_schema.sql_features IS 'stores user latitude'"],
                "[Layer 1 Comment]",
            ),
            (
                ["COMMENT ON DATABASE postgres IS 'stores user latitude'"],
                "[Layer 1 Shared Comment]",
            ),
            # Side-Kick R2 [P0-3] opfamily, text search config, large object, information_schema SECDEF
            (
                ["CREATE OPERATOR FAMILY spine.adv_opf USING btree"],
                "[Layer 1 Opfamily]",
            ),
            (
                ["CREATE TEXT SEARCH CONFIGURATION spine.adv_tsc (COPY = pg_catalog.simple)"],
                "[Layer 1 Text Search]",
            ),
            (
                ["SELECT pg_catalog.lo_create(0)"],
                "[Layer 1 Large Object]",
            ),
            (
                ["ALTER FUNCTION information_schema._pg_truetypid(pg_attribute, pg_type) SECURITY DEFINER"],
                "[Layer 1 System Pollution]",
            ),
            # Round 3 [P0-1] pg_toast anti-pollution (function, domain, enum, range, operator)
            (
                [
                    "CREATE FUNCTION pg_toast.adv_fn() RETURNS int LANGUAGE sql "
                    "AS $$ SELECT 1 $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                ["CREATE DOMAIN pg_toast.adv_dom AS point"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["CREATE TYPE pg_toast.adv_enum AS ENUM ('ok')"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["CREATE TYPE pg_toast.adv_range AS RANGE (subtype = int4)"],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_op_fn(int, int) RETURNS int LANGUAGE sql "
                    "AS $$ SELECT $1 + $2 $$",
                    "CREATE OPERATOR pg_toast.=== (LEFTARG = int, RIGHTARG = int, FUNCTION = spine.adv_op_fn)",
                ],
                "[Layer 1 System Pollution]",
            ),
            # Round 3 [P0-2] user base type with ELEMENT = pg_catalog.float8 (typelem != 0)
            (
                [
                    "CREATE TYPE spine.adv_elem_t",
                    "CREATE FUNCTION spine.adv_elem_in(cstring) RETURNS spine.adv_elem_t "
                    "LANGUAGE internal IMMUTABLE STRICT AS 'float8in'",
                    "CREATE FUNCTION spine.adv_elem_out(spine.adv_elem_t) RETURNS cstring "
                    "LANGUAGE internal IMMUTABLE STRICT AS 'float8out'",
                    "CREATE TYPE spine.adv_elem_t ("
                    "  INPUT = spine.adv_elem_in, "
                    "  OUTPUT = spine.adv_elem_out, "
                    "  INTERNALLENGTH = 16, "
                    "  ALIGNMENT = double, "
                    "  ELEMENT = pg_catalog.float8, "
                    "  CATEGORY = 'A'"
                    ")",
                ],
                "[Layer 1 Type] forbidden user base type spine.adv_elem_t",
            ),
            # Round 3 [P0-1 / P1-5 / P2-1] pg_catalog oid < 16384 posture + SQL replacement +
            # proargdefaults audit, information_schema view/domain/function renames, lunate sigma
            (
                ["ALTER FUNCTION pg_catalog.version() SECURITY DEFINER"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER FUNCTION pg_catalog.version() SET search_path = public"],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.version() RETURNS text "
                    "LANGUAGE plpgsql AS $$ BEGIN RETURN 'x'; END; $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.version() RETURNS text "
                    "LANGUAGE sql AS $$ SELECT pg_catalog.inet_client_addr()::text $$"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.upper("
                    "text DEFAULT pg_catalog.inet_client_addr()::text) "
                    "RETURNS text LANGUAGE internal IMMUTABLE STRICT PARALLEL SAFE AS 'upper'"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "ALTER VIEW information_schema.information_schema_catalog_name "
                    "RENAME TO user_location"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER DOMAIN information_schema.cardinal_number "
                    "RENAME TO user_location"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER FUNCTION information_schema._pg_truetypid(pg_attribute, pg_type) "
                    "RENAME TO _pg_user_location"
                ],
                "[Layer 1 System Pollution]",
            ),
            # [P0-1] pg_catalog oid < 16384 LANGUAGE internal rename & C-symbol aliasing
            (
                [
                    "ALTER FUNCTION pg_catalog.query_to_xml(text, boolean, boolean, text) "
                    "RENAME TO pg_benign_xml"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.starts_with(text, text) "
                    "RETURNS boolean LANGUAGE internal IMMUTABLE STRICT PARALLEL SAFE "
                    "AS 'pg_input_is_valid'"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.pg_backend_pid() "
                    "RETURNS integer LANGUAGE internal STABLE STRICT PARALLEL RESTRICTED "
                    "AS 'inet_client_port'"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.to_regclass(text) "
                    "RETURNS regclass LANGUAGE internal STABLE STRICT AS 'to_regtype'"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.upper(text) "
                    "RETURNS text LANGUAGE internal IMMUTABLE STRICT AS 'pg_read_file_all'"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.textsend(text) "
                    "RETURNS bytea LANGUAGE internal STABLE STRICT AS 'pg_read_binary_file_all'"
                ],
                "[Layer 1 System Pollution]",
            ),
            # Side-Kick R1 [P0-1] mixed spatial/non-spatial overload closure (Witnesses 1A, 1B, 1C + text)
            (
                ["ALTER FUNCTION pg_catalog.point_distance(point, point) RENAME TO abs"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER FUNCTION pg_catalog.box_contain_pt(box, point) RENAME TO abs"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER FUNCTION pg_catalog.network_subeq(inet, inet) RENAME TO abs"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER FUNCTION pg_catalog.now() RENAME TO inetnot"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER FUNCTION pg_catalog.statement_timestamp() RENAME TO on_pb"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER AGGREGATE pg_catalog.min(inet) RENAME TO string_agg"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER FUNCTION pg_catalog.point_distance(point, point) RENAME TO text"],
                "[Layer 1 System Pollution]",
            ),
            # Side-Kick R1 [P1-1] pg_catalog proname/proargnames identifier audit & pg_conversion pin
            (
                ["ALTER FUNCTION pg_catalog.now() RENAME TO user_latitude"],
                "[Layer 1 System Pollution]",
            ),
            (
                ["ALTER AGGREGATE pg_catalog.array_agg(anynonarray) RENAME TO home_address"],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "CREATE OR REPLACE FUNCTION pg_catalog.upper(user_latitude text) "
                    "RETURNS text LANGUAGE internal IMMUTABLE STRICT PARALLEL SAFE AS 'upper'"
                ],
                "[Layer 1 System Pollution]",
            ),
            (
                [
                    "ALTER FUNCTION pg_catalog.utf8_to_iso8859_1("
                    "integer, integer, cstring, internal, integer, boolean) "
                    "RENAME TO user_latitude"
                ],
                "[Layer 1 System Pollution]",
            ),
            # Side-Kick R1 [P1-2] single-octal bytea literal & [P2-1] custom collation + pg_ls_*
            (
                [
                    "CREATE FUNCTION spine.adv_oct1() RETURNS text LANGUAGE sql "
                    r"AS $$ SELECT 'po\151nt' $$"
                ],
                "[Invariant B]",
            ),
            (
                ['CREATE COLLATION spine.user_latitude FROM "C"'],
                "[Layer 1 Collation]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_ls_wal() RETURNS int LANGUAGE sql "
                    "AS $$ SELECT count(*)::int FROM pg_ls_waldir() $$"
                ],
                "[Invariant C]",
            ),
            (
                ['CREATE TABLE spine.adv_lunate (id int, "\u03f2oordinates" text)'],
                "[Layer 1 Identifier]",
            ),
        ]
        for ddl, expected in cases:
            with self.subTest(ddl=ddl[0]):
                self._assert_ddl_caught(ddl, expected)

        # Lawful temp table with toastable text column (creates real pg_toast_temp_* TOAST table & index)
        # AND lawful data-modifying CTE (`WITH u AS (UPDATE ... SET role = ...)`) MUST have 0 FPs!
        for lawful_ddl in (
            ["CREATE TEMP TABLE adv_toast_ok (id int, body text)"],
            [
                "CREATE FUNCTION spine.adv_cte_ok() RETURNS int LANGUAGE sql AS $$ "
                "WITH u AS (UPDATE spine.operator_roles SET role = 'operator' WHERE false) "
                "SELECT 1 $$"
            ],
        ):
            with self.subTest(lawful=lawful_ddl[0]):
                self._assert_ddl_allowed(lawful_ddl)

    def test_live_catches_r1_r2_r3_sql_body_bypasses_and_pin_tampering(self):
        cases = [
            # Invariant A: R3 gram.y bypasses inside real PG18 functions, views, defaults, indexes, policies, triggers
            (
                [
                    "CREATE FUNCTION spine.adv_jt() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT p::text FROM JSON_TABLE(jsonb '{\"a\":\"(1,2)\"}', '$' "
                    "COLUMNS (p point PATH '$.a')) $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_atomic() RETURNS text LANGUAGE sql "
                    "BEGIN ATOMIC SELECT '(0,0)'::point::text; END"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_argdef(x text DEFAULT '(0,0)'::point::text) "
                    "RETURNS text LANGUAGE sql AS $$ SELECT x $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_gen ("
                    "  id int, "
                    "  g double precision GENERATED ALWAYS AS (area(box '((0,0),(1,1))')) VIRTUAL"
                    ")"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_idx (id int, t text)",
                    "CREATE INDEX adv_idx_expr ON spine.adv_idx ((area(box '((0,0),(1,1))')))",
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_pol (id int)",
                    "ALTER TABLE spine.adv_pol ENABLE ROW LEVEL SECURITY",
                    "CREATE POLICY adv_p ON spine.adv_pol USING (inet_client_addr() IS NOT NULL)",
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_trig_t (id int)",
                    "CREATE FUNCTION spine.adv_trig_fn() RETURNS trigger LANGUAGE plpgsql "
                    "AS $$ BEGIN RETURN NEW; END; $$",
                    "CREATE TRIGGER adv_trig BEFORE INSERT ON spine.adv_trig_t "
                    "FOR EACH ROW WHEN (inet_client_addr() IS NOT NULL) "
                    "EXECUTE FUNCTION spine.adv_trig_fn()",
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_chk (id int CHECK (inet_client_addr() IS NOT NULL))"
                ],
                "[Invariant A]",
            ),
            # Invariant B: PG18 lexical literal obfuscation (U&'...', E'...' UTF-8 split, JSON \u, camelCase)
            (
                [
                    "CREATE FUNCTION spine.adv_u() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT U&'p!006f'\n'int' UESCAPE '!' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_xe_utf8() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT E'p\\xe2'\n'\\x80\\x8boint' $$"
                ],
                "[Invariant B]",
            ),
            # Invariant C: fail-closed dynamic SQL / PREPARE / query_to_xml / unsafe search_path
            (
                [
                    "CREATE FUNCTION spine.adv_exec() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN EXECUTE 'SELECT 1'; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_exec_collate() RETURNS void LANGUAGE plpgsql AS $$ "
                    'BEGIN EXECUTE \'SELECT \' || (\'1\' COLLATE "C"); END; $$'
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_xml() RETURNS xml LANGUAGE sql AS $$ "
                    "SELECT query_to_xml('SELECT 1', true, false, '') $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_sp() RETURNS int LANGUAGE sql "
                    "SET search_path = information_schema AS $$ SELECT 1 $$"
                ],
                "[Invariant C]",
            ),
            # Round 3 [P0-3] single-quoted search_path in proconfig
            (
                [
                    "CREATE FUNCTION spine.adv_sp_sq() RETURNS int LANGUAGE sql "
                    "SET search_path = '''pg_catalog'', pg_temp' AS $$ SELECT 1 $$"
                ],
                "[Invariant C]",
            ),
            # [P0-2] Domain DEFAULT, partitioned table key expr, extended statistics expr
            (
                ["CREATE DOMAIN spine.adv_dom_def AS text DEFAULT inet_client_addr()::text"],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_part (id int, t text) "
                    "PARTITION BY LIST ((id + area(box '((0,0),(1,1))')::int))"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE TABLE spine.adv_stx_t (id int, t text)",
                    "CREATE STATISTICS spine.adv_stx "
                    "ON (id + area(box '((0,0),(1,1))')::int) FROM spine.adv_stx_t",
                ],
                "[Invariant A]",
            ),
            # [P0-3] Built-in pg_catalog geometric/network/stat functions (including
            # `inetnot`, which is NOT in the static list — proving live dynamic pg_proc derivation!)
            (
                [
                    "CREATE FUNCTION spine.adv_pgproc_io() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT point_in('(0,0)')::text $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_pgproc_stat() RETURNS int LANGUAGE sql AS $$ "
                    "SELECT count(*)::int FROM pg_stat_get_activity(NULL) $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_pgproc_dyn() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT inetnot(NULL)::text $$"
                ],
                "[Invariant A]",
            ),
            # camelCase & JSON \uXXXX string literals
            (
                [
                    "CREATE FUNCTION spine.adv_camel() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT 'homeAddress' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_json_u() RETURNS jsonb LANGUAGE sql AS $$ "
                    r"""SELECT '"\u0070\u006f\u0069\u006e\u0074"'::jsonb $$"""
                ],
                "[Invariant B]",
            ),
            # [P0-4] & [P1-5] reg* arrays, regtypein, to_regtypemod, regprocrecv, set_config, RESET/DISCARD/ROLE
            (
                [
                    "CREATE FUNCTION spine.adv_arr_regtype() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT NULL::_regtype::text $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_regtypein() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT regtypein('text')::text $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_regtypemod() RETURNS int LANGUAGE sql AS $$ "
                    "SELECT to_regtypemod('integer') $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_regprocrecv_lit() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT 'regprocrecv' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_lunate_lit() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT '\u03f2lient_ip' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_setcfg() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT set_config('app.x', 'y', true) $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_reset_all() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN RESET ALL; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_discard() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN DISCARD TEMP; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_set_role() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN SET LOCAL ROLE NONE; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_quoted_sp() RETURNS void LANGUAGE plpgsql AS $$ "
                    'BEGIN SET LOCAL search_path = "as", information_schema; END; $$'
                ],
                "[Invariant C]",
            ),
            # SHA-256 legacy pin tamper: 1-byte edit OR SECURITY DEFINER flip MUST fail closed!
            (
                [
                    "CREATE OR REPLACE FUNCTION spine.harden_graph_ri() RETURNS void "
                    "LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$ "
                    "BEGIN EXECUTE 'SELECT 1'; END; $$"
                ],
                "[Invariant C]",
            ),
            (
                ["ALTER FUNCTION spine.harden_graph_ri() SECURITY DEFINER"],
                "[Invariant C]",
            ),
            # Side-Kick R1 [P0-2] spatial/network operators & family() live probes
            (
                [
                    "CREATE FUNCTION spine.adv_op_inet() RETURNS boolean LANGUAGE sql AS $$ "
                    "SELECT '192.0.2.1' <<= '192.0.2.0/24' $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_op_pt() RETURNS boolean LANGUAGE sql AS $$ "
                    "SELECT '(0,5)' ?- '(0,1)' $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_family() RETURNS integer LANGUAGE sql AS $$ "
                    "SELECT pg_catalog.family('192.0.2.1') $$"
                ],
                "[Invariant A]",
            ),
            # Side-Kick R1 [P1-5] network catalogs, LO API, & non-search_path GUCs live probes
            (
                [
                    "CREATE FUNCTION spine.adv_wal_recv() RETURNS int LANGUAGE sql AS $$ "
                    "SELECT count(*)::int FROM pg_stat_wal_receiver $$"
                ],
                "[Invariant A]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_lo() RETURNS oid LANGUAGE sql AS $$ "
                    "SELECT lo_create(0) $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_guc_scs() RETURNS int LANGUAGE sql "
                    "SET standard_conforming_strings = off AS $$ SELECT 1 $$"
                ],
                "[Invariant C]",
            ),
            # Side-Kick R2 [P0-1 / P0-2 / P1-5] live PG18 probes
            (
                [
                    "CREATE FUNCTION spine.adv_sp_temp() RETURNS int LANGUAGE sql "
                    "SET search_path = pg_temp, pg_catalog AS $$ SELECT 1 $$"
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_sp_user() RETURNS int LANGUAGE sql "
                    'SET search_path = "$user", public AS $$ SELECT 1 $$'
                ],
                "[Invariant C]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_econt() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT E' \\xa'\n'execute' $$"
                ],
                "[Invariant B]",
            ),
            (
                [
                    "CREATE FUNCTION spine.adv_gssapi() RETURNS int LANGUAGE sql AS $$ "
                    "SELECT count(*)::int FROM pg_stat_gssapi $$"
                ],
                "[Invariant A]",
            ),
        ]
        for ddl, expected in cases:
            with self.subTest(ddl=ddl[0][:70]):
                self._assert_ddl_caught(ddl, expected)


if __name__ == "__main__":
    unittest.main()
