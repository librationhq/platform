"""Fail-closed static migration guard for Invariant 3: escape hatches, DDL ratchet, and system schemas.

Split PR 2214-S2 (Closes #2214): completes the static --no-database migration
guard alongside `test_no_person_location_schema.py` (Invariants 1, 2, 4) and
Layer 1 Live PG18 Catalog Guard (`test_no_person_location_schema_live.py`, #3219)
on top of the shared PG18 lexer/normalizer in `sql_migration_lexer.py`:

  - Escape-hatch statements & procedural languages: blocks `COPY`, `PREPARE`,
    `DEALLOCATE`, `LOAD`, `IMPORT`, `DISCARD`, `EXPLAIN`, `SET [LOCAL|SESSION]
    ROLE`, `SET [LOCAL|SESSION] SESSION AUTHORIZATION`, `SET [LOCAL|SESSION]
    SCHEMA`, `RESET (search_path|ALL|ROLE|SESSION AUTHORIZATION)`, untrusted or
    quoted `LANGUAGE` clauses in `DO` and `CREATE FUNCTION/PROCEDURE`, and
    escape-string (`E'...'` / `U&'...'`) routine/DO bodies, recursively walking
    nested routine/DO bodies (fail-closed at depth > 4).
  - Dynamic `EXECUTE` & escape-hatch symbols/GUCs: blocks dynamic `EXECUTE`
    (outside top-level `CREATE [OR REPLACE] [CONSTRAINT] TRIGGER ... EXECUTE
    FUNCTION|PROCEDURE`, `GRANT|REVOKE|ALTER DEFAULT PRIVILEGES ... EXECUTE`,
    and exact SHA-256 `E`-pinned legacy hardening migrations), `*_to_xml*`/
    `xml*`, `jsonpath`/`_jsonpath`, `pg_read_*`/`pg_ls_*`/`pg_stat_file*`/
    `pg_file_write*`, `to_reg*`/`reg*`/`reg*(in|out|recv|send)`, `pg_input_*`,
    `lo_*`/`loread`/`lowrite`, `dblink*`, `*_fdw`, `postgis*`, `earthdistance`,
    `cube`, `pg_read_all_*`/`pg_monitor`/`pg_*_server_*`/`pg_logdir_ls`,
    unpinned `set_config`, and forbidden GUCs (`session_replication_role`
    outside `current_setting(...)` / pinned comment, `standard_conforming_strings`,
    `backslash_quote`, `dynamic_library_path`, `*_preload_libraries`).
  - Closed-positive DDL allowlist: exact SHA-256 `D`-pinning of landed
    migrations using `VIEW`, `SCHEMA`, `EXTENSION`, `EVENT TRIGGER`, `ROLE`,
    role-membership `GRANT`/`REVOKE`, or `ALTER FUNCTION`; unconditional
    refusal of unpinned DDL classes (`CREATE/ALTER/DROP` outside the narrow
    positive allowlist), `GRANT`/`REVOKE ... ON PARAMETER`, `SELECT INTO TEMP`,
    `CREATE TABLE ... INHERITS`/`PARTITION OF`, and unpinned `ALTER TABLE`
    view-option/rename/owner/schema/inherit mutations.
  - Fail-closed `pg_catalog` & system-schema context allowlist: unconditionally
    blocks `information_schema`, `pg_toast*`, `pg_temp_*`, 3-part `.pg_catalog`,
    and any `pg_catalog.<ref>` in DDL/DML target clauses; enforces exact closed
    allowlists for `pg_catalog.<ident>` and `OPERATOR(pg_catalog.<op>)`;
    enforces `SET [LOCAL|SESSION] search_path` placing unquoted `pg_catalog`
    first with every subsequent item unquoted and in `ALLOWED_SEARCH_PATH_SCHEMAS`.
"""

from __future__ import annotations

import hashlib
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import work_count  # noqa: E402
from packages.spine.tests.sql_migration_lexer import (  # noqa: E402
    MigrationLexError,
    Token,
    extract_routine_bodies,
    is_fn_body_start,
    is_fn_reset_clause_start,
    is_fn_set_clause_start,
    is_label_ident,
    norm_ident,
    normalize_text,
    parse_dotted_target,
    scan_create_fn_header,
    skip_fn_reset_clause,
    skip_fn_set_clause,
    split_statements,
    strip_leading_labels,
    tokenize_sql,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO_ROOT / "db" / "migrations"


# ---------------------------------------------------------------------------
# 1. Exact SHA-256 Pinned Landed Migrations (Invariant 3: D & E Pins Only)
# ---------------------------------------------------------------------------

# Pin flags:
#   D = landed pinned DDL (VIEW / SCHEMA / EXTENSION / EVENT TRIGGER / ROLE / ROLE MEMBERSHIP / ALTER FUNCTION)
#   E = landed legacy hardening dynamic EXECUTE (0034, 0035, 0046, 0047, 0109, 0129, 0135)
PINNED_MIGRATIONS: dict[str, tuple[str, str]] = {
    "0001_tenants_and_rls.sql": ("f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df", "D"),
    "0004_intake_and_cures.sql": ("ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04", "D"),
    "0009_anchor_resolution.sql": ("a4456dfa6edbc3a4c3d10fba7a8eb08ec758ab41acaea4fe9e4e045e092e6096", "D"),
    "0015_console_read_path.sql": ("2d0afb6fd61bdce25c5142b5c21bb5bd0392995aba988370fa0c3b8567a61bd2", "D"),
    "0016_queue_is_cards.sql": ("2b032394d93069ca2837992d4b46a59e98c0ec2ca37c6956279ab0ba0153e153", "D"),
    "0017_console_definer_view.sql": ("39b04ef9534e6867657995df292c85710b768bd107607260801c56349ba94072", "D"),
    "0018_one_triage_order.sql": ("d16831f5081dca95e06a3d74d3a431ab23799b6b3f225d16bdfa2c11c5b46f93", "D"),
    "0019_queue_honesty.sql": ("9b45fad4a2fd2f5cb867a3e01afa37f02a36313e7ffdfb62a1bd3e9226e88360", "D"),
    "0020_overflow_is_visible.sql": ("404e1b843ceb844f9f0813de9dbc68404603d9f1db41e4815169fd93b68b3356", "D"),
    "0021_shred_from_the_record.sql": ("d09946a123862d782f3092e3c7461298a28f48eec4f7f91c44034c1f68b239e7", "D"),
    "0022_no_phantom_cards.sql": ("425d4d8d26edf7a7209ef4ee35cff339746a7ab6fcad493a433926b27cbf7fd3", "D"),
    "0023_backlog_says_deferred.sql": ("93241700819b84699ee5c2f4f5f62d1cf190cd3c71a0e89b9219b4d36120ab7c", "D"),
    "0024_the_queue_filters_early.sql": ("8306896c3097162eb511ba3226511afb5c0a89e03bc442ffd4106e955baae29d", "D"),
    "0025_raw_is_not_understood.sql": ("4e733bb36450d6baad7f183d973e81b3a52c8b69585b1c5bdc440d6f033ba51b", "D"),
    "0026_declined_is_not_understood.sql": ("41eba45160991b339a972dfca3d86f29b85590d88108a6ee89fef8eea892204e", "D"),
    "0028_the_evidence_and_its_read_time_shield.sql": ("df08842370adbd4c0129e4039f779100852fbf0c8c2f7cadfb5188f61972efcb", "D"),
    "0029_the_shield_learns_about_shredding.sql": ("b2e6eb476566245a15ec32cf73c93aa8107208f6007108f6e35a6081116fa8ff", "D"),
    "0030_the_shred_follows_the_ancestry.sql": ("aeb5a3929c82d97b85b0581b45bf450914425d1a731dabe480084b9e163b1368", "D"),
    "0031_the_graph_release.sql": ("3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732", "D"),
    "0033_the_quarantine_follows_the_edges.sql": ("c7027e4890a918aa7e6d5a9d33bf7b375706915bfc5a43850408fdc882447b4f", "D"),
    "0034_the_type_gate_survives_replica_mode.sql": ("9f4ec30d7c435e37884b8ffacee77398856f9e9131e619926bb420c19a19f166", "E"),
    "0035_the_ri_hardening_becomes_a_law.sql": ("ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5", "DE"),
    "0038_the_queue_owes_the_implicated_chain_its_silence.sql": ("3f09b1490d7938ebcd8345a3609072a4573ca69541b8a2b449cd55da3d5433b8", "D"),
    "0039_in_force_means_most_recently_ratified.sql": ("fd38781319641d6e068133dc7fc53ced636928abaea91806a6ab63315914d840", "D"),
    "0046_the_hardening_stops_naming_its_tables.sql": ("277e59d24400dce5d045e09480c5f2ac4033a05a71cecb12833d94395c1db9fa", "E"),
    "0047_the_hardening_stops_naming_its_schema.sql": ("669fdb1db106ec2e84b78b5c63cf7518504ed6ebe6a63aa9334fa754cd6e1fa6", "E"),
    "0048_the_assignment_and_the_restraint.sql": ("34923afca1643bd8385dc4052f7ae88a6e6ec548912b56ba6b407ef1851aed73", "D"),
    "0049_the_incumbent_and_the_person_i_left_out.sql": ("d66a808e3a521c49784439143a29cfaf6cfa4e4fa3bb293179a667bdff2dd09c", "D"),
    "0052_the_expansion_law_reaches_its_reader.sql": ("ef6568191b3c9ab98fe137ad3629595521bbabdcb423a4400d429d427d45e2e3", "D"),
    "0053_the_replace_erased_what_0033_warned_about.sql": ("dcd91b88c3483c7cc5863c8de4febe20b0bc7df3329272c109e0482ef145922c", "D"),
    "0092_the_seat_gets_a_witnessed_name.sql": ("e5e1a2bb6675fcedf634bd5f62c132589b84d0b2cf7d55e99a07c8f3fafa604d", "D"),
    "0109_a_stated_line_may_not_reverse_itself.sql": ("844a806a860c1b29632060d6e07566059e4603837229290f3622e27ca10e9d25", "E"),
    "0113_card_deadline_floors_the_queue.sql": ("0f11d61c44fd566fe20220e9d57711f176d61ac80f1667cbe008fbaa9efaa718", "D"),
    "0116_the_role_that_rls_binds.sql": ("fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4", "D"),
    "0124_a_shreddable_home_for_ai_prose.sql": ("05a476134d44a3fd93e7edf448f43ff492308dcf6f1b330dfb22c68120bf11eb", "D"),
    "0129_the_hardener_names_its_catalogs.sql": ("919e8642d1ff0b4975118f34d6642bd0267f140d05c845f0d6810fde3733613d", "E"),
    "0133_native_refusal_reaches_triage.sql": ("2c073d89dec9578b4665e60911e0f852f6c3df789998deb9ffaba1fee587ff8b", "D"),
    "0135_the_hardener_rechecks_each_pending_trigger.sql": ("8ce5ae87d6fb91592fd434aa3af41a58a9c258c6889423dff0aaca4834968c61", "E"),
    "0158_spine_app_can_assume_console_reader.sql": ("997daf5135346760708c96d02ff33aaa9be684aa3b02a5c1478658cebaf187be", "D"),
    "0171_triage_signals_w6_3_shield.sql": ("5f7d70460b1e7ad5d07418a6809b192c61fddad92059959d5caf567222595a7d", "D"),
}


# ---------------------------------------------------------------------------
# 2. Closed Allowlists & Forbidden Escape-Hatch Vocabularies
# ---------------------------------------------------------------------------

PINNED_SAFE_SET_CONFIG_SETTINGS: frozenset[str] = frozenset()

ALLOWED_SEARCH_PATH_SCHEMAS: frozenset[str] = frozenset({
    "pg_catalog",
    "pg_temp",
    "spine",
    "console",
    "graph",
    "intake_meta",
    "public",
})

ALLOWED_PG_CATALOG_OPS: frozenset[str] = frozenset({"-", "->", "<>", "=", "?", "~"})
ALLOWED_PG_CATALOG_REFS: frozenset[str] = frozenset(
    "array_position bool bool_or cardinality casefold clock_timestamp "
    "current_setting default format isfinite jsonb jsonb_array_elements_text "
    "jsonb_build_object jsonb_each jsonb_typeof lower make_interval min "
    "normalize now octet_length pg_attribute pg_class pg_current_xact_id "
    "pg_namespace pg_roles pg_trigger pg_unicode_fast regclass "
    "regexp_replace row_security_active substr text to_jsonb unnest uuid "
    "xid8".split()
)

_FORBIDDEN_REG_TYPES: frozenset[str] = frozenset(
    "regtype regproc regprocedure regoper regoperator regnamespace regrole "
    "regcollation regconfig regdictionary regdatabase".split()
)

FORBIDDEN_ESCAPE_EXACT: frozenset[str] = (
    frozenset(
        "xml _xml xmltable xmlparse xmlserialize xmlpi xmlroot xmlforest xmlconcat "
        "xmlelement xmlattributes xmlagg xmlexists xpath xpath_exists jsonpath _jsonpath "
        "pg_input_is_valid pg_input_error_info loread lowrite postgres_fdw file_fdw "
        "earthdistance cube pg_read_all_data pg_write_all_data pg_read_all_stats "
        "pg_read_all_settings pg_stat_scan_tables pg_monitor pg_database_owner "
        "pg_signal_backend pg_signal_autovacuum_worker pg_checkpoint pg_maintain "
        "pg_use_reserved_connections pg_create_subscription "
        "pg_read_server_files pg_write_server_files pg_execute_server_program "
        "pg_logdir_ls".split()
    )
    | _FORBIDDEN_REG_TYPES
    | frozenset(f"_{t}" for t in _FORBIDDEN_REG_TYPES)
)

FORBIDDEN_ESCAPE_PREFIXES: tuple[str, ...] = (
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_",
    "pg_stat_file",
    "pg_file_write",
    "to_reg",
    "lo_",
    "dblink",
    "postgis",
    "xml",
)

FORBIDDEN_GUCS: frozenset[str] = frozenset({
    "session_replication_role",
    "standard_conforming_strings",
    "backslash_quote",
    "session_authorization",
    "allow_system_table_mods",
    "check_function_bodies",
    "row_security",
    "dynamic_library_path",
    "local_preload_libraries",
    "session_preload_libraries",
    "shared_preload_libraries",
})
_FORBIDDEN_GUC_STR_RES: dict[str, re.Pattern[str]] = {
    guc: re.compile(rf"(?<![a-z0-9_]){re.escape(guc)}(?![a-z0-9_])")
    for guc in FORBIDDEN_GUCS
}

_REG_IO_RE = re.compile(
    r"^reg(?:type|proc|procedure|oper|operator|class|namespace|role|"
    r"collation|config|dictionary|database)(?:in|out|recv|send)$"
)

_ALLOWED_LANGS: frozenset[str] = frozenset({"sql", "plpgsql"})
_FORBIDDEN_STMT_HEADS: frozenset[str] = frozenset({
    "copy", "prepare", "deallocate", "load", "import", "discard", "reassign",
})
_PLPGSQL_SPLIT_KWS: frozenset[str] = frozenset({"begin", "atomic", "then", "else", "loop"})

_CREATE_MODS: frozenset[str] = frozenset(
    "or replace temp temporary recursive materialized unlogged global local "
    "foreign trusted procedural unique concurrently if not exists constraint".split()
)
_ALLOWED_CREATE: frozenset[str] = frozenset({"table", "index", "function", "procedure", "trigger", "policy"})
_PINNABLE_CREATE: frozenset[str] = frozenset({"view", "schema", "extension", "event", "role"})
_ALLOWED_ALTER: frozenset[str] = frozenset({"table", "index", "trigger", "policy"})
_PINNABLE_ALTER: frozenset[str] = frozenset({"view", "materialized", "function", "role"})
_ALLOWED_DROP: frozenset[str] = frozenset({"table", "index", "trigger", "policy"})
_ALTER_TBL_DROP_SUBS: frozenset[str] = frozenset({
    "column", "constraint", "default", "not", "expression", "identity",
})
_ALTER_TBL_COL_ACTIONS: frozenset[str] = frozenset({
    "set", "drop", "add", "restart", "type", "reset",
})

_KNOWN_VIEWS: frozenset[tuple[str, str]] = frozenset({
    ("console", "card_assignment"),
    ("console", "card_evidence"),
    ("console", "intake_backlog"),
    ("console", "queue"),
    ("graph", "edge_expansion"),
    ("graph", "edges"),
    ("graph", "nodes"),
    ("graph", "releases"),
    ("spine", "card_triage_signals"),
})
_KNOWN_VIEW_NAMES: frozenset[str] = frozenset(v for _, v in _KNOWN_VIEWS)

_DDL_DML_HEADS: frozenset[str] = frozenset(
    "create alter drop truncate insert update delete merge grant revoke "
    "comment lock vacuum analyze reindex cluster security".split()
)
_PGCAT_CLAUSE_STOPS: frozenset[str] = frozenset(
    "where values set using returning select default returns as is to having "
    "order group limit when and case then else between like ilike check add "
    "column constraint from into".split()
)


# ---------------------------------------------------------------------------
# 3. Statement Helpers & Invariant 3 Enforcement
# ---------------------------------------------------------------------------

def _substatements(stmt: list[Token]) -> list[list[Token]]:
    stripped = strip_leading_labels(stmt)
    out: list[list[Token]] = [stripped] if stripped else []
    depth = 0
    for i, tok in enumerate(stmt):
        if tok.kind == "PUNCT" and tok.value == "(":
            depth += 1
        elif tok.kind == "PUNCT" and tok.value == ")":
            depth = max(0, depth - 1)
        elif (
            depth == 0
            and tok.kind == "IDENT"
            and not tok.quoted
            and norm_ident(tok) in _PLPGSQL_SPLIT_KWS
            and not is_label_ident(stmt, i)
            and i + 1 < len(stmt)
        ):
            sub = strip_leading_labels(stmt[i + 1 :])
            if sub:
                out.append(sub)
    return out


def _is_priv_stmt(stmt: list[Token]) -> bool:
    stmt = strip_leading_labels(stmt)
    head = norm_ident(stmt[0]) if stmt else ""
    return head in ("grant", "revoke") or (
        head == "alter"
        and len(stmt) >= 3
        and not stmt[1].quoted
        and norm_ident(stmt[1]) == "default"
        and not stmt[2].quoted
        and norm_ident(stmt[2]) == "privileges"
    )


def _paren_depth_at(stmt: list[Token], target_idx: int) -> int:
    depth = 0
    for k in range(target_idx):
        tk = stmt[k]
        if tk.kind == "PUNCT" and tk.value == "(":
            depth += 1
        elif tk.kind == "PUNCT" and tk.value == ")":
            depth = max(0, depth - 1)
    return depth


def _enclosing_substatement(stmt: list[Token], i: int) -> list[Token]:
    sub_start = 0
    depth = 0
    for k in range(i):
        tk = stmt[k]
        if tk.kind == "PUNCT" and tk.value == "(":
            depth += 1
        elif tk.kind == "PUNCT" and tk.value == ")":
            depth = max(0, depth - 1)
        elif (
            depth == 0
            and tk.kind == "IDENT"
            and not tk.quoted
            and norm_ident(tk) in _PLPGSQL_SPLIT_KWS
            and not is_label_ident(stmt, k)
        ):
            sub_start = k + 1
    return strip_leading_labels(stmt[sub_start:])


def _is_allowed_execute(stmt: list[Token], i: int, is_top_level: bool) -> bool:
    if _paren_depth_at(stmt, i) != 0:
        return False
    enclosing = _enclosing_substatement(stmt, i)
    head = norm_ident(enclosing[0]) if enclosing else ""
    if is_top_level and head == "create":
        idx = 1
        while idx < len(enclosing) and not enclosing[idx].quoted and norm_ident(enclosing[idx]) in ("or", "replace", "constraint"):
            idx += 1
        if idx < len(enclosing) and not enclosing[idx].quoted and norm_ident(enclosing[idx]) == "trigger":
            return (
                i + 1 < len(stmt)
                and not stmt[i + 1].quoted
                and norm_ident(stmt[i + 1]) in ("function", "procedure")
            )
    return _is_priv_stmt(enclosing) and (
        (i + 1 < len(stmt) and not stmt[i + 1].quoted and norm_ident(stmt[i + 1]) == "on")
        or (i + 1 < len(stmt) and stmt[i + 1].kind == "PUNCT" and stmt[i + 1].value == ",")
        or (i > 0 and not stmt[i - 1].quoted and norm_ident(stmt[i - 1]) in ("grant", "revoke"))
        or (i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == ",")
    )


_INTO_TEMP_STOP_KWS: frozenset[str] = frozenset(
    "from where group having window union intersect except order limit offset fetch for".split()
)
_EXPR_LANG_PREV_KWS: frozenset[str] = frozenset({
    "return", "and", "or", "not", "case", "when", "then", "else",
    "is", "in", "between", "like", "ilike",
})
_EXPR_LANG_NEXT_KWS: frozenset[str] = frozenset({
    "is", "in", "not", "and", "or", "like", "ilike", "between",
    "similar", "at", "collate", "when", "then", "else", "end",
    "language", "immutable", "stable", "volatile", "strict", "called",
    "returns", "security", "external", "leakproof", "cost", "rows",
    "support", "set", "reset", "parallel", "window", "transform",
})


def _check_language_clause(sub: list[Token], idx: int, violations: list[str]) -> None:
    nxt = sub[idx + 1] if idx + 1 < len(sub) else None
    if nxt is None or nxt.kind != "IDENT" or nxt.quoted or norm_ident(nxt) not in _ALLOWED_LANGS:
        bad_lang = nxt.raw if nxt is not None else "<eof>"
        violations.append(f"L{sub[idx].line} [Inv3]: forbidden procedural language {bad_lang!r}")


def _is_expr_language_ident(sub: list[Token], idx: int) -> bool:
    """True iff unquoted `language` at `sub[idx]` after RETURN is an expression identifier."""
    if idx <= 0:
        return False
    prev = sub[idx - 1]
    prev_ok = (
        prev.kind == "OP"
        or (prev.kind == "PUNCT" and prev.value == ",")
        or (prev.kind == "IDENT" and not prev.quoted and norm_ident(prev) in _EXPR_LANG_PREV_KWS)
    )
    if not prev_ok:
        return False
    if idx + 1 >= len(sub):
        return True
    nxt = sub[idx + 1]
    return (
        nxt.kind in ("OP", "PUNCT")
        or (nxt.kind == "IDENT" and not nxt.quoted and norm_ident(nxt) in _EXPR_LANG_NEXT_KWS)
    )


def _check_fn_post_body_language(sub: list[Token], fn_kw_idx: int, violations: list[str]) -> None:
    """Validate trailing `LANGUAGE <lang>` clauses after `RETURN <expr>` in CREATE FUNCTION/PROCEDURE."""
    depth, saw_params, just_skipped, in_return_body = 0, False, False, False
    n = len(sub)
    i = fn_kw_idx + 1
    while i < n:
        t = sub[i]
        if t.kind == "PUNCT" and t.value == "(":
            depth += 1
            just_skipped = False
        elif t.kind == "PUNCT" and t.value == ")":
            if depth == 1:
                saw_params = True
            depth = max(0, depth - 1)
            just_skipped = False
        elif depth == 0 and saw_params and t.kind == "IDENT" and not t.quoted:
            w = norm_ident(t)
            prev_dot = i > 0 and sub[i - 1].kind == "PUNCT" and sub[i - 1].value == "."
            if not prev_dot and w == "as" and i + 1 < n and sub[i + 1].kind == "STRING":
                just_skipped = False
                i += 2
                continue
            if not prev_dot and w == "set" and is_fn_set_clause_start(sub, i, just_skipped):
                i = skip_fn_set_clause(sub, i)
                just_skipped = True
                continue
            if not in_return_body:
                if not prev_dot and w == "reset" and is_fn_reset_clause_start(sub, i, just_skipped):
                    i = skip_fn_reset_clause(sub, i)
                    just_skipped = True
                    continue
                if not prev_dot and is_fn_body_start(sub, i, saw_params, just_skipped):
                    if w == "begin":
                        break
                    in_return_body = True
                    just_skipped = False
                    i += 1
                    continue
            elif not prev_dot and w == "language" and not _is_expr_language_ident(sub, i):
                _check_language_clause(sub, i, violations)
            just_skipped = False
        else:
            just_skipped = False
        i += 1


def _check_fn_header_set_clauses(sub: list[Token], fn_kw_idx: int, violations: list[str]) -> None:
    """Reject `SET ROLE` / `SET SESSION AUTHORIZATION` in CREATE FUNCTION/PROCEDURE headers."""
    depth, saw_params = 0, False
    n = len(sub)
    i = fn_kw_idx + 1
    while i < n:
        t = sub[i]
        if t.kind == "PUNCT" and t.value == "(":
            depth += 1
        elif t.kind == "PUNCT" and t.value == ")":
            if depth == 1:
                saw_params = True
            depth = max(0, depth - 1)
        elif depth == 0 and saw_params and t.kind == "IDENT" and not t.quoted:
            w = norm_ident(t)
            prev_dot = sub[i - 1].kind == "PUNCT" and sub[i - 1].value == "."
            if not prev_dot and w == "as" and i + 1 < n and sub[i + 1].kind == "STRING":
                i += 2
                continue
            if not prev_dot and w == "begin" and i + 1 < n and not sub[i + 1].quoted and norm_ident(sub[i + 1]) == "atomic":
                break
            if not prev_dot and w == "set" and i + 1 < n and sub[i + 1].kind == "IDENT":
                w1 = norm_ident(sub[i + 1])
                if w1 == "role":
                    violations.append(f"L{t.line} [Inv3]: forbidden SET ROLE in routine header")
                elif (
                    w1 == "session"
                    and i + 2 < n
                    and sub[i + 2].kind == "IDENT"
                    and not sub[i + 2].quoted
                    and norm_ident(sub[i + 2]) == "authorization"
                ):
                    violations.append(f"L{t.line} [Inv3]: forbidden SET SESSION AUTHORIZATION in routine header")
        i += 1


_DML_UPDATE_FORBIDDEN_BETWEEN: frozenset[str] = frozenset({
    "set", "alter", "create", "returns", "return", "language", "begin",
    "end", "then", "else", "loop", "declare", "select", "from", "where",
    "reset", "discard", "role", "database", "system", "function",
    "procedure", "security", "definer", "invoker", "volatile", "stable",
    "immutable", "strict", "parallel", "atomic",
})

_DML_UPDATE_START_PRECEDING: frozenset[str] = frozenset({
    "begin", "then", "else", "loop", "do", "instead", "also",
})


def _is_dml_update_set(stmt: list[Token], set_idx: int) -> bool:
    """True ONLY when `stmt[set_idx]` is the `SET` clause of a genuine DML
    `UPDATE [ONLY] [schema.]tbl [*] [[AS] alias] SET ...` or `ON CONFLICT ... DO UPDATE SET`."""
    for back in range(1, min(8, set_idx) + 1):
        i = set_idx - back
        tk = stmt[i]
        if tk.kind == "IDENT" and not tk.quoted and norm_ident(tk) == "update":
            if i == 0:
                return True
            prev = stmt[i - 1]
            if prev.kind == "PUNCT" and prev.value in (";", "("):
                return True
            if prev.kind == "IDENT" and not prev.quoted and norm_ident(prev) in _DML_UPDATE_START_PRECEDING:
                return True
            return False
        if (tk.kind == "PUNCT" and tk.value == ".") or (tk.kind == "OP" and tk.value == "*"):
            continue
        if tk.kind == "IDENT":
            if not tk.quoted and norm_ident(tk) in _DML_UPDATE_FORBIDDEN_BETWEEN:
                return False
            continue
        return False
    return False


def _is_pg_catalog_ddl_dml_target(stmt: list[Token], i: int) -> bool:
    """True iff `pg_catalog.<ref>` at `stmt[i]` sits in a DDL/DML target clause."""
    if i >= 1 and stmt[i - 1].kind == "IDENT" and not stmt[i - 1].quoted and norm_ident(stmt[i - 1]) == "references":
        return True
    p = i - 1
    while p >= 0 and stmt[p].kind == "IDENT" and not stmt[p].quoted and norm_ident(stmt[p]) in (
        "table", "unlogged", "strict", "temp", "temporary", "local", "global",
    ):
        p -= 1
    if p >= 0 and stmt[p].kind == "IDENT" and not stmt[p].quoted and norm_ident(stmt[p]) == "into":
        return True
    frame_start, bal = 0, 0
    for k in range(i - 1, -1, -1):
        tk = stmt[k]
        if tk.kind == "PUNCT" and tk.value == ")":
            bal += 1
        elif tk.kind == "PUNCT" and tk.value == "(":
            if bal == 0:
                frame_start = k + 1
                break
            bal -= 1
    frame_toks: list[Token] = []
    depth = 0
    for tk in stmt[frame_start:i]:
        if tk.kind == "PUNCT" and tk.value == "(":
            depth += 1
        elif tk.kind == "PUNCT" and tk.value == ")":
            depth = max(0, depth - 1)
        elif depth == 0:
            frame_toks.append(tk)
    sub_start = 0
    for k, tk in enumerate(frame_toks):
        if (
            tk.kind == "IDENT"
            and not tk.quoted
            and norm_ident(tk) in _PLPGSQL_SPLIT_KWS
            and not is_label_ident(frame_toks, k)
        ):
            sub_start = k + 1
    sub_toks = strip_leading_labels(frame_toks[sub_start:])
    if not sub_toks:
        return False
    sub_head = norm_ident(sub_toks[0]) if not sub_toks[0].quoted else ""
    if sub_head not in _DDL_DML_HEADS and sub_head != "with":
        return False
    for k in range(len(sub_toks) - 1, -1, -1):
        tk = sub_toks[k]
        if tk.kind == "OP":
            return False
        if tk.kind == "PUNCT" and tk.value in (",", "."):
            continue
        if tk.kind != "IDENT":
            return False
        if tk.quoted:
            continue
        if (
            (k >= 1 and sub_toks[k - 1].kind == "PUNCT" and sub_toks[k - 1].value == ".")
            or (k + 1 < len(sub_toks) and sub_toks[k + 1].kind == "PUNCT" and sub_toks[k + 1].value == ",")
        ):
            continue
        w = norm_ident(tk)
        if w in ("create", "alter", "drop", "truncate", "update", "lock", "vacuum", "analyze", "reindex", "cluster"):
            return True
        if w == "into" and k >= 1 and not sub_toks[k - 1].quoted and norm_ident(sub_toks[k - 1]) in ("insert", "merge"):
            return True
        if w == "from":
            if k >= 1 and not sub_toks[k - 1].quoted and norm_ident(sub_toks[k - 1]) == "delete":
                return True
            if (
                sub_head == "create"
                and any(not t.quoted and norm_ident(t) == "trigger" for t in sub_toks[:k])
                and not any(not t.quoted and norm_ident(t) == "select" for t in sub_toks[:k])
            ):
                return True
        if w == "on":
            if sub_head in ("grant", "revoke", "comment", "security", "cluster"):
                return True
            if sub_head in ("create", "drop", "alter") and not any(
                not t.quoted and norm_ident(t) in ("join", "select") for t in sub_toks[:k]
            ):
                return True
            return False
        if (
            w == "type"
            and sub_head == "alter"
            and len(sub_toks) >= 2
            and not sub_toks[1].quoted
            and norm_ident(sub_toks[1]) == "table"
        ):
            return False
        if w in _PGCAT_CLAUSE_STOPS:
            if sub_head in ("comment", "security") and w in ("column", "constraint"):
                continue
            return False
    return False


def _validate_search_path_clause(stmt: list[Token], sp_idx: int, violations: list[str]) -> tuple[set[int], int]:
    """Validate `SET [LOCAL|SESSION] search_path (=|TO) pg_catalog [, <allowed>]*`.

    Returns `(allowed_token_indices, next_index)` where `allowed_token_indices`
    contains the exact token indices of validated `pg_catalog` and `pg_temp`
    items inside this clause so the system-schema audit does not double-flag them.
    """
    n = len(stmt)
    allowed_indices: set[int] = set()
    k = sp_idx + 1
    if k >= n:
        violations.append(f"L{stmt[sp_idx].line} [Inv3]: incomplete SET search_path")
        return allowed_indices, k

    if (
        k + 1 < n
        and stmt[k].kind == "IDENT" and not stmt[k].quoted and norm_ident(stmt[k]) == "from"
        and stmt[k + 1].kind == "IDENT" and not stmt[k + 1].quoted and norm_ident(stmt[k + 1]) == "current"
    ):
        violations.append(f"L{stmt[k].line} [Inv3]: forbidden SET search_path FROM CURRENT")
        return allowed_indices, k + 2

    if (stmt[k].kind == "OP" and stmt[k].value == "=") or (
        stmt[k].kind == "IDENT" and not stmt[k].quoted and norm_ident(stmt[k]) == "to"
    ):
        k += 1
    else:
        violations.append(f"L{stmt[sp_idx].line} [Inv3]: malformed SET search_path (expected '=' or TO)")
        return allowed_indices, k

    item_num = 0
    saw_catalog = False
    while True:
        if k >= n:
            violations.append(f"L{stmt[sp_idx].line} [Inv3]: missing schema item in SET search_path")
            return allowed_indices, k
        tk = stmt[k]
        if tk.kind == "STRING":
            violations.append(f"L{tk.line} [Inv3]: quoted string literal forbidden in SET search_path")
            return allowed_indices, k + 1
        if tk.kind != "IDENT":
            violations.append(f"L{tk.line} [Inv3]: unexpected token {tk.raw!r} in SET search_path")
            return allowed_indices, k
        if tk.quoted or not tk.raw.isascii():
            violations.append(f"L{tk.line} [Inv3]: quoted or non-ASCII schema {tk.raw!r} forbidden in SET search_path")
            return allowed_indices, k + 1
        if k + 1 < n and stmt[k + 1].kind == "PUNCT" and stmt[k + 1].value == ".":
            violations.append(f"L{tk.line} [Inv3]: dotted schema reference forbidden in SET search_path")
            return allowed_indices, k + 1
        schema = tk.raw.lower()
        if item_num == 0:
            if schema != "pg_catalog":
                violations.append(f"L{tk.line} [Inv3]: SET search_path must put pg_catalog first (got {tk.raw!r})")
                return allowed_indices, k + 1
            saw_catalog = True
            allowed_indices.add(k)
        else:
            if schema not in ALLOWED_SEARCH_PATH_SCHEMAS:
                violations.append(f"L{tk.line} [Inv3]: unapproved schema {tk.raw!r} in SET search_path")
                return allowed_indices, k + 1
            if schema in ("pg_catalog", "pg_temp"):
                if schema == "pg_temp" and not saw_catalog:
                    violations.append(f"L{tk.line} [Inv3]: pg_temp must follow pg_catalog in SET search_path")
                    return allowed_indices, k + 1
                allowed_indices.add(k)
        item_num += 1
        k += 1
        if k < n and stmt[k].kind == "PUNCT" and stmt[k].value == ",":
            k += 1
            continue
        break
    return allowed_indices, k


def _check_invariant_3_stmt(
    stmt: list[Token],
    body_ids: set[int],
    is_top_level: bool,
    allow_pinned_ddl: bool,
    allow_pinned_exec: bool,
    violations: list[str],
) -> None:
    if not stmt:
        return
    n = len(stmt)

    # 3a. Statement-head bans, untrusted/quoted LANGUAGE, SET ROLE / SESSION AUTHORIZATION
    for sub in _substatements(stmt):
        if not sub:
            continue
        sh = norm_ident(sub[0]) if not sub[0].quoted else ""
        if sh in _FORBIDDEN_STMT_HEADS:
            violations.append(f"L{sub[0].line} [Inv3]: forbidden statement {sh.upper()}")
        elif sh == "end":
            # PG18 func_opt_list permits trailing options after `BEGIN ATOMIC ...; END`
            depth = 0
            idx = 1
            while idx < len(sub):
                tk = sub[idx]
                if tk.kind == "PUNCT" and tk.value in "()":
                    depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
                    prev_dot = sub[idx - 1].kind == "PUNCT" and sub[idx - 1].value == "."
                    w = norm_ident(tk)
                    if not prev_dot and w == "set" and is_fn_set_clause_start(sub, idx):
                        idx = skip_fn_set_clause(sub, idx)
                        continue
                    if not prev_dot and w == "language":
                        _check_language_clause(sub, idx, violations)
                idx += 1
        elif sh in ("grant", "revoke"):
            # Distinguish object-privilege GRANT/REVOKE (... ON <target> TO/FROM ...)
            # from role-membership GrantRoleStmt (no depth-0 unquoted ON before TO/FROM).
            # Stopping at TO/FROM prevents `WITH ADMIN|INHERIT|SET ON` from spoofing `ON`.
            stop_kw = "to" if sh == "grant" else "from"
            depth = 0
            on_idx: int | None = None
            for idx in range(1, len(sub)):
                tk = sub[idx]
                if tk.kind == "PUNCT" and tk.value in "()":
                    depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
                    w = norm_ident(tk)
                    if w == "on":
                        on_idx = idx
                        break
                    if w == stop_kw:
                        break
            if on_idx is None:
                if not allow_pinned_ddl:
                    violations.append(f"L{sub[0].line} [Inv3]: unpinned {sh.upper()} role membership")
            elif on_idx + 1 < len(sub) and sub[on_idx + 1].kind == "IDENT" and not sub[on_idx + 1].quoted:
                on_target = norm_ident(sub[on_idx + 1])
                if on_target == "parameter":
                    violations.append(f"L{sub[on_idx].line} [Inv3]: forbidden {sh.upper()} ON PARAMETER")
                elif sh == "grant" and on_target in ("foreign", "large", "language", "database", "tablespace"):
                    violations.append(f"L{sub[on_idx].line} [Inv3]: forbidden GRANT ON {on_target.upper()}")
                elif sh == "grant" and on_target == "schema" and not allow_pinned_ddl:
                    p_depth = 0
                    for ptk in sub[1:on_idx]:
                        if ptk.kind == "PUNCT" and ptk.value in "()":
                            p_depth = p_depth + 1 if ptk.value == "(" else max(0, p_depth - 1)
                        elif p_depth == 0 and ptk.kind == "IDENT" and not ptk.quoted and norm_ident(ptk) in ("create", "all"):
                            violations.append(
                                f"L{sub[0].line} [Inv3]: unpinned GRANT {norm_ident(ptk).upper()} ON SCHEMA"
                            )
                            break
        elif sh == "alter":
            if (
                not allow_pinned_ddl
                and len(sub) >= 4
                and not sub[1].quoted and norm_ident(sub[1]) == "default"
                and not sub[2].quoted and norm_ident(sub[2]) == "privileges"
            ):
                for g_idx in range(3, len(sub)):
                    if sub[g_idx].kind == "IDENT" and not sub[g_idx].quoted and norm_ident(sub[g_idx]) == "grant":
                        p_depth = 0
                        on_i: int | None = None
                        for idx in range(g_idx + 1, len(sub)):
                            tk = sub[idx]
                            if tk.kind == "PUNCT" and tk.value in "()":
                                p_depth = p_depth + 1 if tk.value == "(" else max(0, p_depth - 1)
                            elif p_depth == 0 and tk.kind == "IDENT" and not tk.quoted:
                                w = norm_ident(tk)
                                if w == "on":
                                    on_i = idx
                                    break
                                if w == "to":
                                    break
                        if (
                            on_i is not None
                            and on_i + 1 < len(sub)
                            and sub[on_i + 1].kind == "IDENT"
                            and not sub[on_i + 1].quoted
                            and norm_ident(sub[on_i + 1]) == "schemas"
                        ):
                            for ptk in sub[g_idx + 1 : on_i]:
                                if ptk.kind == "IDENT" and not ptk.quoted and norm_ident(ptk) in ("create", "all"):
                                    violations.append(
                                        f"L{sub[0].line} [Inv3]: unpinned ALTER DEFAULT PRIVILEGES GRANT {norm_ident(ptk).upper()} ON SCHEMAS"
                                    )
                                    break
                        break
        elif sh == "do":
            depth = 0
            for idx in range(1, len(sub)):
                tk = sub[idx]
                if tk.kind == "PUNCT" and tk.value in "()":
                    depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                elif depth == 0 and tk.kind == "IDENT" and not tk.quoted and norm_ident(tk) == "language":
                    _check_language_clause(sub, idx, violations)
        elif sh == "create":
            j = 1
            while j < len(sub) and not sub[j].quoted and norm_ident(sub[j]) in ("or", "replace"):
                j += 1
            if j < len(sub) and not sub[j].quoted and norm_ident(sub[j]) in ("function", "procedure"):
                _, lang_indices, _ = scan_create_fn_header(sub, j)
                for idx in lang_indices:
                    _check_language_clause(sub, idx, violations)
                _check_fn_post_body_language(sub, j, violations)
                _check_fn_header_set_clauses(sub, j, violations)

    # 3a'. Statement-wide SET [LOCAL|SESSION] ROLE / SESSION AUTHORIZATION (catches
    #      standalone SET, DO bodies, routine headers, and trailing `BEGIN ATOMIC ...; END SET ...`)
    for i, tok in enumerate(stmt):
        if (
            tok.kind != "IDENT"
            or tok.quoted
            or norm_ident(tok) != "set"
            or (i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == ".")
        ):
            continue
        j = i + 1
        has_scope = False
        if j < n and stmt[j].kind == "IDENT" and not stmt[j].quoted and norm_ident(stmt[j]) in ("local", "session"):
            if (
                norm_ident(stmt[j]) == "session"
                and j + 1 < n
                and stmt[j + 1].kind == "IDENT"
                and not stmt[j + 1].quoted
                and norm_ident(stmt[j + 1]) == "authorization"
            ):
                violations.append(f"L{tok.line} [Inv3]: forbidden SET SESSION AUTHORIZATION")
                continue
            has_scope = True
            j += 1
        if j < n and stmt[j].kind == "IDENT":
            target = norm_ident(stmt[j])
            if target == "role" and (has_scope or not _is_dml_update_set(stmt, i)):
                violations.append(f"L{tok.line} [Inv3]: forbidden SET ROLE")
            elif (
                target == "session"
                and j + 1 < n
                and stmt[j + 1].kind == "IDENT"
                and not stmt[j + 1].quoted
                and norm_ident(stmt[j + 1]) == "authorization"
            ):
                violations.append(f"L{tok.line} [Inv3]: forbidden SET SESSION AUTHORIZATION")

    # 3b. Escape-hatch symbols, EXPLAIN, set_config, GUCs, dynamic EXECUTE
    stripped_stmt = strip_leading_labels(stmt)
    head = norm_ident(stripped_stmt[0]) if stripped_stmt and not stripped_stmt[0].quoted else ""
    for i, tok in enumerate(stmt):
        if tok.kind == "IDENT":
            name = norm_ident(tok)
            prev_dot = i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == "."
            if (
                name in FORBIDDEN_ESCAPE_EXACT
                or any(name.startswith(p) for p in FORBIDDEN_ESCAPE_PREFIXES)
                or "_to_xml" in name
                or _REG_IO_RE.fullmatch(name)
            ):
                violations.append(f"L{tok.line} [Inv3]: forbidden escape-hatch symbol {name!r}")
            elif name == "explain" and not tok.quoted and not prev_dot:
                violations.append(f"L{tok.line} [Inv3]: forbidden statement EXPLAIN")
            elif name == "set_config":
                ok = (
                    bool(PINNED_SAFE_SET_CONFIG_SETTINGS)
                    and i + 2 < n
                    and stmt[i + 1].kind == "PUNCT"
                    and stmt[i + 1].value == "("
                    and stmt[i + 2].kind == "STRING"
                    and normalize_text(stmt[i + 2].value) in PINNED_SAFE_SET_CONFIG_SETTINGS
                )
                if not ok:
                    violations.append(f"L{tok.line} [Inv3]: forbidden set_config outside pinned app.* allowlist")
            elif name in FORBIDDEN_GUCS or name.endswith("_preload_libraries"):
                violations.append(f"L{tok.line} [Inv3]: forbidden GUC {name!r} reference")
            elif (
                name == "execute"
                and not prev_dot
                and not allow_pinned_exec
                and not _is_allowed_execute(stmt, i, is_top_level)
            ):
                violations.append(f"L{tok.line} [Inv3]: forbidden dynamic EXECUTE")
        elif tok.kind == "STRING" and id(tok) not in body_ids:
            norm_s = normalize_text(tok.value)
            for guc, guc_re in _FORBIDDEN_GUC_STR_RES.items():
                if guc_re.search(norm_s):
                    in_cs = (
                        guc == "session_replication_role"
                        and i >= 2
                        and stmt[i - 1].kind == "PUNCT"
                        and stmt[i - 1].value == "("
                        and norm_ident(stmt[i - 2]) == "current_setting"
                    )
                    ok_comment = guc == "session_replication_role" and head == "comment" and allow_pinned_exec
                    if not in_cs and not ok_comment:
                        violations.append(f"L{tok.line} [Inv3]: forbidden {guc} string literal")

    # 3c. Closed-positive DDL escape-hatch ratchet (CREATE / ALTER / DROP / RESET)
    in_alter_table = False
    is_priv = any(_is_priv_stmt(sub) for sub in _substatements(stmt))
    for i, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == "."):
            continue
        kw = norm_ident(tok)
        if kw in _PLPGSQL_SPLIT_KWS and not is_label_ident(stmt, i):
            in_alter_table = False
            continue
        if kw == "create":
            if is_priv and (
                (i + 1 < n and not stmt[i + 1].quoted and norm_ident(stmt[i + 1]) == "on")
                or (i + 1 < n and stmt[i + 1].kind == "PUNCT" and stmt[i + 1].value == ",")
                or (i > 0 and not stmt[i - 1].quoted and norm_ident(stmt[i - 1]) in ("grant", "revoke"))
                or (i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == ",")
            ):
                continue
            j = i + 1
            saw_foreign = False
            saw_materialized = False
            saw_temp = False
            while j < n and not stmt[j].quoted and norm_ident(stmt[j]) in _CREATE_MODS:
                mw = norm_ident(stmt[j])
                if mw == "foreign":
                    saw_foreign = True
                elif mw == "materialized":
                    saw_materialized = True
                elif mw in ("temp", "temporary"):
                    saw_temp = True
                j += 1
            target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
            if saw_foreign:
                violations.append(f"L{tok.line} [Inv3]: forbidden CREATE FOREIGN {target.upper() or '<EOF>'}")
            elif saw_materialized:
                violations.append(f"L{tok.line} [Inv3]: forbidden CREATE MATERIALIZED {target.upper() or '<EOF>'}")
            elif saw_temp:
                violations.append(f"L{tok.line} [Inv3]: forbidden CREATE TEMP {target.upper() or '<EOF>'}")
            elif target in _ALLOWED_CREATE:
                if target == "table":
                    depth = 0
                    for k in range(j + 1, n):
                        tk = stmt[k]
                        if tk.kind == "PUNCT" and tk.value in "()":
                            depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                        elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
                            w = norm_ident(tk)
                            if w == "inherits" and k + 1 < n and stmt[k + 1].kind == "PUNCT" and stmt[k + 1].value == "(":
                                violations.append(f"L{tk.line} [Inv3]: forbidden CREATE TABLE INHERITS")
                            elif (
                                w == "partition"
                                and k + 1 < n
                                and stmt[k + 1].kind == "IDENT"
                                and not stmt[k + 1].quoted
                                and norm_ident(stmt[k + 1]) == "of"
                            ):
                                violations.append(f"L{tk.line} [Inv3]: forbidden CREATE TABLE PARTITION OF")
            elif target in _PINNABLE_CREATE:
                if not allow_pinned_ddl:
                    violations.append(f"L{tok.line} [Inv3]: unpinned CREATE {target.upper()}")
            else:
                violations.append(f"L{tok.line} [Inv3]: forbidden CREATE {target.upper() or '<EOF>'}")
        elif kw == "alter":
            target = norm_ident(stmt[i + 1]) if (i + 1 < n and not stmt[i + 1].quoted) else ""
            if in_alter_table and i + 1 < n:
                if not stmt[i + 1].quoted and target in ("column", "constraint"):
                    continue
                if (
                    stmt[i + 1].kind == "IDENT"
                    and i + 2 < n
                    and stmt[i + 2].kind == "IDENT"
                    and not stmt[i + 2].quoted
                    and norm_ident(stmt[i + 2]) in _ALTER_TBL_COL_ACTIONS
                ):
                    continue
            if target == "table" and i + 1 < n and not stmt[i + 1].quoted:
                in_alter_table = True
                tpos = i + 2
                while tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) in ("if", "exists", "only"):
                    tpos += 1
                tgt_schema, tgt_tbl, tpos = parse_dotted_target(stmt, tpos)
                if not allow_pinned_ddl and (
                    (tgt_schema, tgt_tbl) in _KNOWN_VIEWS or (not tgt_schema and tgt_tbl in _KNOWN_VIEW_NAMES)
                ):
                    violations.append(f"L{tok.line} [Inv3]: unpinned ALTER TABLE targeting view {tgt_tbl!r}")
                depth = 0
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value in "()":
                        depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                    elif tk.kind == "IDENT":
                        w = norm_ident(tk)
                        if w in ("security_invoker", "security_barrier") and not allow_pinned_ddl:
                            violations.append(f"L{tk.line} [Inv3]: unpinned ALTER TABLE view option {w!r}")
                        elif not tk.quoted and depth == 0:
                            if w == "rename" and k + 1 < n and not stmt[k + 1].quoted and norm_ident(stmt[k + 1]) == "to" and not allow_pinned_ddl:
                                violations.append(f"L{tk.line} [Inv3]: unpinned ALTER TABLE RENAME TO")
                            elif w == "set" and k + 1 < n and not stmt[k + 1].quoted and norm_ident(stmt[k + 1]) == "schema" and not allow_pinned_ddl:
                                violations.append(f"L{tk.line} [Inv3]: unpinned ALTER TABLE SET SCHEMA")
                            elif w == "owner" and k + 1 < n and not stmt[k + 1].quoted and norm_ident(stmt[k + 1]) == "to" and not allow_pinned_ddl:
                                violations.append(f"L{tk.line} [Inv3]: unpinned ALTER TABLE OWNER TO")
                            elif w == "inherit":
                                violations.append(f"L{tk.line} [Inv3]: forbidden ALTER TABLE INHERIT")
                            elif (
                                w == "disable"
                                and k + 3 < n
                                and not stmt[k + 1].quoted and norm_ident(stmt[k + 1]) == "row"
                                and not stmt[k + 2].quoted and norm_ident(stmt[k + 2]) == "level"
                                and not stmt[k + 3].quoted and norm_ident(stmt[k + 3]) == "security"
                            ):
                                violations.append(f"L{tk.line} [Inv3]: forbidden ALTER TABLE DISABLE ROW LEVEL SECURITY")
                            elif (
                                w == "no"
                                and k + 4 < n
                                and not stmt[k + 1].quoted and norm_ident(stmt[k + 1]) == "force"
                                and not stmt[k + 2].quoted and norm_ident(stmt[k + 2]) == "row"
                                and not stmt[k + 3].quoted and norm_ident(stmt[k + 3]) == "level"
                                and not stmt[k + 4].quoted and norm_ident(stmt[k + 4]) == "security"
                            ):
                                violations.append(f"L{tk.line} [Inv3]: forbidden ALTER TABLE NO FORCE ROW LEVEL SECURITY")
                            elif (
                                w == "disable"
                                and k + 1 < n
                                and not stmt[k + 1].quoted
                                and norm_ident(stmt[k + 1]) in ("trigger", "rule")
                            ):
                                violations.append(f"L{tk.line} [Inv3]: forbidden ALTER TABLE DISABLE {norm_ident(stmt[k + 1]).upper()}")
                            elif w == "enable" and k + 1 < n and not stmt[k + 1].quoted:
                                nxt1 = norm_ident(stmt[k + 1])
                                if nxt1 == "replica":
                                    violations.append(f"L{tk.line} [Inv3]: forbidden ALTER TABLE ENABLE REPLICA")
                                elif nxt1 == "trigger":
                                    violations.append(
                                        f"L{tk.line} [Inv3]: forbidden ALTER TABLE ENABLE TRIGGER (requires ENABLE ALWAYS TRIGGER)"
                                    )
                                elif nxt1 == "rule":
                                    violations.append(f"L{tk.line} [Inv3]: forbidden ALTER TABLE ENABLE RULE")
                                elif (
                                    nxt1 == "always"
                                    and k + 2 < n
                                    and not stmt[k + 2].quoted
                                    and norm_ident(stmt[k + 2]) == "rule"
                                ):
                                    violations.append(f"L{tk.line} [Inv3]: forbidden ALTER TABLE ENABLE ALWAYS RULE")
                            elif (
                                w in ("attach", "detach")
                                and k + 1 < n
                                and not stmt[k + 1].quoted
                                and norm_ident(stmt[k + 1]) == "partition"
                            ):
                                violations.append(f"L{tk.line} [Inv3]: forbidden ALTER TABLE {w.upper()} PARTITION")
                            elif w == "of" and not allow_pinned_ddl:
                                violations.append(f"L{tk.line} [Inv3]: unpinned ALTER TABLE OF")
            if target == "default" and i + 2 < n and not stmt[i + 2].quoted and norm_ident(stmt[i + 2]) == "privileges":
                continue
            if target in _ALLOWED_ALTER:
                pass
            elif target in _PINNABLE_ALTER:
                if not allow_pinned_ddl:
                    violations.append(f"L{tok.line} [Inv3]: unpinned ALTER {target.upper()}")
            else:
                violations.append(f"L{tok.line} [Inv3]: forbidden ALTER {target.upper() or '<EOF>'}")
        elif kw == "drop":
            if in_alter_table:
                j = i + 1
                if (
                    j + 1 < n
                    and not stmt[j].quoted and norm_ident(stmt[j]) == "if"
                    and not stmt[j + 1].quoted and norm_ident(stmt[j + 1]) == "exists"
                ):
                    j += 2
                sub_t = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
                if sub_t in _ALTER_TBL_DROP_SUBS:
                    continue
                if j < n and stmt[j].kind == "IDENT":
                    after = j + 1
                    if after == n or (stmt[after].kind == "PUNCT" and stmt[after].value == ","):
                        continue
                    if (
                        stmt[after].kind == "IDENT"
                        and not stmt[after].quoted
                        and norm_ident(stmt[after]) in ("restrict", "cascade")
                        and (
                            after + 1 == n
                            or (stmt[after + 1].kind == "PUNCT" and stmt[after + 1].value == ",")
                        )
                    ):
                        continue
                violations.append(f"L{tok.line} [Inv3]: forbidden ALTER TABLE DROP {sub_t.upper() or '<EOF>'}")
                continue
            j = i + 1
            is_mat = j < n and not stmt[j].quoted and norm_ident(stmt[j]) == "materialized"
            if is_mat:
                j += 1
            while j < n and not stmt[j].quoted and norm_ident(stmt[j]) in ("concurrently", "if", "exists"):
                j += 1
            target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
            if target == "view":
                if not allow_pinned_ddl:
                    violations.append(f"L{tok.line} [Inv3]: unpinned DROP VIEW")
            elif not is_mat and target in _ALLOWED_DROP:
                pass
            else:
                violations.append(f"L{tok.line} [Inv3]: forbidden DROP {target.upper() or '<EOF>'}")
        elif kw == "into" and i + 1 < n and stmt[i + 1].kind == "IDENT" and not stmt[i + 1].quoted:
            j = i + 1
            if norm_ident(stmt[j]) in ("local", "global") and j + 1 < n and stmt[j + 1].kind == "IDENT" and not stmt[j + 1].quoted:
                j += 1
            if norm_ident(stmt[j]) in ("temp", "temporary"):
                after = j + 1
                if (
                    after < n
                    and stmt[after].kind == "IDENT"
                    and (stmt[after].quoted or norm_ident(stmt[after]) not in _INTO_TEMP_STOP_KWS)
                ):
                    violations.append(f"L{tok.line} [Inv3]: forbidden SELECT INTO TEMP")
        elif kw == "reset" and i + 1 < n and stmt[i + 1].kind == "IDENT":
            nxt_w = norm_ident(stmt[i + 1])
            if nxt_w in ("search_path", "role") or (not stmt[i + 1].quoted and nxt_w == "all"):
                violations.append(f"L{tok.line} [Inv3]: forbidden RESET {nxt_w.upper()}")
            elif (
                not stmt[i + 1].quoted
                and nxt_w == "session"
                and i + 2 < n
                and not stmt[i + 2].quoted
                and norm_ident(stmt[i + 2]) == "authorization"
            ):
                violations.append(f"L{tok.line} [Inv3]: forbidden RESET SESSION AUTHORIZATION")

    # 3d. System schemas (pg_catalog / pg_toast* / pg_temp* / information_schema) & SET search_path / SCHEMA
    allowed_sp_tokens: set[int] = set()
    i = 0
    while i < n:
        tok = stmt[i]
        if tok.kind != "IDENT":
            i += 1
            continue
        name = norm_ident(tok)
        prev_dot = i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == "."
        if (
            name == "schema"
            and not tok.quoted
            and not prev_dot
            and i > 0
            and not stmt[i - 1].quoted
            and norm_ident(stmt[i - 1]) in ("set", "local", "session")
            and i + 1 < n
            and (
                stmt[i + 1].kind == "STRING"
                or (stmt[i + 1].kind == "OP" and stmt[i + 1].value == "=")
                or (stmt[i + 1].kind == "IDENT" and not stmt[i + 1].quoted and norm_ident(stmt[i + 1]) == "to")
            )
        ):
            violations.append(f"L{tok.line} [Inv3]: forbidden SET SCHEMA (alias for SET search_path)")
            i += 1
            continue
        if (
            name == "search_path"
            and not prev_dot
            and i > 0
            and not stmt[i - 1].quoted
            and norm_ident(stmt[i - 1]) in ("set", "local", "session")
        ):
            ok_idxs, next_i = _validate_search_path_clause(stmt, i, violations)
            allowed_sp_tokens.update(ok_idxs)
            i = max(i + 1, next_i)
            continue
        i += 1

    for i, tok in enumerate(stmt):
        if tok.kind != "IDENT":
            continue
        name = norm_ident(tok)
        prev_dot = i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == "."
        if name == "information_schema" or name.startswith("pg_toast"):
            violations.append(f"L{tok.line} [Inv3]: forbidden system schema identifier {name!r}")
        elif name.startswith("pg_temp_"):
            violations.append(f"L{tok.line} [Inv3]: forbidden numbered temp schema {name!r}")
        elif name == "pg_temp":
            if i + 1 < n and stmt[i + 1].kind == "PUNCT" and stmt[i + 1].value == ".":
                violations.append(f"L{tok.line} [Inv3]: forbidden pg_temp object reference")
            elif i not in allowed_sp_tokens:
                violations.append(f"L{tok.line} [Inv3]: pg_temp allowed only after pg_catalog in SET search_path")
        elif name == "pg_catalog":
            if prev_dot:
                violations.append(f"L{tok.line} [Inv3]: forbidden 3-part .pg_catalog reference")
            elif i + 1 < n and stmt[i + 1].kind == "PUNCT" and stmt[i + 1].value == ".":
                if _is_pg_catalog_ddl_dml_target(stmt, i):
                    violations.append(f"L{tok.line} [Inv3]: forbidden DDL/DML target in pg_catalog")
                elif i + 2 >= n:
                    violations.append(f"L{tok.line} [Inv3]: dangling pg_catalog reference")
                else:
                    rt = stmt[i + 2]
                    if rt.kind == "OP":
                        ok_op = (
                            rt.value in ALLOWED_PG_CATALOG_OPS
                            and i >= 2
                            and not stmt[i - 2].quoted
                            and norm_ident(stmt[i - 2]) == "operator"
                            and stmt[i - 1].kind == "PUNCT"
                            and stmt[i - 1].value == "("
                            and i + 3 < n
                            and stmt[i + 3].kind == "PUNCT"
                            and stmt[i + 3].value == ")"
                        )
                        if not ok_op:
                            violations.append(f"L{tok.line} [Inv3]: unallowlisted pg_catalog operator {rt.value!r}")
                    elif rt.kind == "IDENT":
                        ref = norm_ident(rt)
                        if ref not in ALLOWED_PG_CATALOG_REFS:
                            violations.append(f"L{tok.line} [Inv3]: unallowlisted pg_catalog.{ref} reference")
                    else:
                        violations.append(f"L{tok.line} [Inv3]: invalid pg_catalog.{rt.raw!r} reference")
            elif i not in allowed_sp_tokens:
                violations.append(
                    f"L{tok.line} [Inv3]: pg_catalog allowed only first in SET search_path or allowlisted ref"
                )


def _walk_scope(
    tokens: list[Token],
    *,
    is_top_level: bool,
    depth: int,
    flags: str,
    violations: list[str],
) -> None:
    if depth > 4:
        violations.append("L1 [Lex]: excessive nested SQL body depth (fail-closed)")
        return
    code_tokens = [t for t in tokens if t.kind != "COMMENT"]
    for stmt in split_statements(code_tokens):
        bodies = extract_routine_bodies(stmt)
        _check_invariant_3_stmt(
            stmt,
            {id(b) for b, _ in bodies},
            is_top_level=is_top_level,
            allow_pinned_ddl="D" in flags,
            allow_pinned_exec="E" in flags,
            violations=violations,
        )
        for body_tok, _ in bodies:
            if body_tok.is_escape:
                violations.append(f"L{body_tok.line} [Inv3]: forbidden escape-string literal as routine/DO body")
            try:
                inner = tokenize_sql(body_tok.value)
            except MigrationLexError as exc:
                violations.append(f"L{body_tok.line} [Lex]: nested body lex error: {exc}")
                continue
            _walk_scope(
                inner,
                is_top_level=False,
                depth=depth + 1,
                flags=flags,
                violations=violations,
            )


def audit_inv3_sql(filename: str, sql: str) -> list[str]:
    """Run fail-closed Invariant 3 (escape hatches, DDL ratchet, pg_catalog allowlist) over SQL."""
    digest = hashlib.sha256(sql.encode("utf-8")).hexdigest()
    pin = PINNED_MIGRATIONS.get(filename)
    flags = pin[1] if (pin is not None and pin[0] == digest) else ""
    try:
        tokens = tokenize_sql(sql)
    except MigrationLexError as exc:
        return [f"L1 [Lex]: {exc}"]
    violations: list[str] = []
    _walk_scope(tokens, is_top_level=True, depth=0, flags=flags, violations=violations)
    return violations


# ---------------------------------------------------------------------------
# 4. Comprehensive Unit & Adversarial Tests (Landed Migrations + Witnesses)
# ---------------------------------------------------------------------------

class NoPersonLocationSchemaInv3Tests(unittest.TestCase):
    def _assert_rejected(self, sql: str, needle: str = "[Inv3]", filename: str = "9999_attack.sql") -> None:
        vs = audit_inv3_sql(filename, sql)
        self.assertTrue(vs, f"Expected rejection for SQL:\n{sql}")
        if needle:
            self.assertIn(needle, "\n".join(vs), f"Expected {needle!r} in:\n" + "\n".join(vs))

    def _assert_allowed(self, sql: str, filename: str = "9999_safe.sql") -> None:
        vs = audit_inv3_sql(filename, sql)
        self.assertEqual(vs, [], f"Unexpected violations for SQL:\n{sql}\nGot: {vs}")

    def test_all_landed_migrations_pass_within_budget(self) -> None:
        sql_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        self.assertGreaterEqual(len(sql_files), 159)
        migrations = [(p.name, p.read_text(encoding="utf-8")) for p in sql_files]
        # The alarm ends a regex that explodes, which the count of lines below cannot see (the whole corpus costs 0.4 s).
        with work_count.cpu_alarm(30):
            failures = [f"{name}: {vs[:3]}" for name, sql in migrations if (vs := audit_inv3_sql(name, sql))]
        self.assertEqual(failures, [], "Landed migration false positives:\n" + "\n".join(failures))
        # What the guard costs: lines of Python for each character of the longest migration (measured: about 21). A
        # clock turned red on a slow machine and with each migration added; a guard whose cost grows with the square
        # of the text passes this limit many times over.
        name, sql = max(migrations, key=lambda migration: len(migration[1]))
        with work_count.lines(100 * len(sql)):
            audit_inv3_sql(name, sql)

    def test_all_pinned_migrations_exist_and_match_sha256(self) -> None:
        for fn, (expected, _) in PINNED_MIGRATIONS.items():
            path = MIGRATIONS_DIR / fn
            self.assertTrue(path.is_file(), f"Missing pinned migration {fn}")
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, f"SHA-256 drift on {fn}")

    def test_tampered_pinned_migrations_fail_closed(self) -> None:
        # Every single entry in PINNED_MIGRATIONS must be live: exact bytes pass,
        # and a 1-byte mutation loses its pin and fails closed with [Inv3].
        for fn in sorted(PINNED_MIGRATIONS):
            orig = (MIGRATIONS_DIR / fn).read_text(encoding="utf-8")
            self._assert_allowed(orig, filename=fn)
            self._assert_rejected(orig + "\n", "[Inv3]", filename=fn)

    def test_escape_hatch_statements_languages_and_dynamic_execute(self) -> None:
        for sql in (
            # Dynamic EXECUTE & PREPARE / DEALLOCATE
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN EXECUTE 'SELECT 1'; END $$;",
            "DO $$ BEGIN EXECUTE format('CREATE TABLE spine.%I (id int)', 'x'); END $$;",
            "PREPARE p AS SELECT 1; EXECUTE p;",
            "DEALLOCATE ALL;",
            "DO $$ BEGIN PREPARE p AS SELECT 1; END $$;",
            "CREATE TRIGGER t BEFORE INSERT ON spine.cards FOR EACH ROW WHEN (execute('x')) EXECUTE FUNCTION spine.f();",
            # COPY / LOAD / IMPORT / DISCARD / EXPLAIN
            "COPY spine.cards TO PROGRAM 'cat';",
            "DO $$ BEGIN COPY spine.cards TO PROGRAM 'cat'; END $$;",
            "LOAD 'postgis';",
            "IMPORT FOREIGN SCHEMA s FROM SERVER srv INTO spine;",
            "DISCARD ALL;",
            "DISCARD TEMP;",
            "DO $$ BEGIN DISCARD ALL; END $$;",
            "DO $$ BEGIN <<lbl>> DISCARD TEMP; END $$;",
            "EXPLAIN ANALYZE CREATE TABLE spine.t AS SELECT to_jsonb(r) FROM spine.reports r;",
            "DO $$ DECLARE r record; BEGIN FOR r IN EXPLAIN SELECT 1 LOOP NULL; END LOOP; END $$;",
            "CREATE FUNCTION spine.f() RETURNS SETOF text LANGUAGE plpgsql AS $$ BEGIN RETURN QUERY EXPLAIN SELECT 1; END $$;",
            "DO $$ DECLARE c refcursor; BEGIN OPEN c FOR EXPLAIN SELECT 1; END $$;",
            # XML / jsonpath / file I/O / reg* / pg_input_* / lo_* / dblink / FDWs / server roles
            "SELECT query_to_xml('SELECT 1', true, false, '');",
            "SELECT table_to_xml('spine.cards', true, false, '');",
            "SELECT * FROM XMLTABLE('/a' PASSING '<a/>' COLUMNS x text PATH '.');",
            "SELECT pg_read_file('/etc/hostname');",
            "SELECT pg_read_binary_file('/etc/hostname');",
            "SELECT pg_ls_dir('.');",
            "SELECT pg_stat_file('PG_VERSION');",
            "SELECT to_regtype('point');",
            "SELECT regtypein('point');",
            "CREATE TABLE spine.t (id uuid, x _regtype);",
            "CREATE TABLE spine.t (id uuid, x regdatabase);",
            "CREATE TABLE spine.t (id uuid, x jsonpath);",
            "SELECT pg_input_is_valid('(1,2)', 'text');",
            "SELECT pg_input_error_info('(1,2)', 'text');",
            "SELECT lo_import('/etc/hostname');",
            "SELECT loread(0, 10);",
            "SELECT lowrite(0, ''::bytea);",
            "SELECT dblink('dbname=x', 'SELECT 1');",
            "GRANT pg_read_all_stats TO spine_app;",
            "GRANT pg_monitor TO spine_app;",
            # Untrusted & quoted procedural languages + E'...' / U&'...' bodies
            "CREATE LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE c AS 'lib', 'sym';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE 'c' AS 'lib', 'sym';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE 'internal' AS 'int4in';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE 'plpython3u' AS $$ return 1 $$;",
            "DO LANGUAGE 'plpython3u' $$ pass $$;",
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE "sql" AS $$ SELECT 1 $$;',
            "DO E'BEGIN \\X2F\\X2A; EXECUTE ''SELECT 1''; \\X2A\\X2F END';",
            "DO E'BEGIN PERFORM 1; END';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql AS E'SELECT 1';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql AS U&'SELECT 1';",
            # Forbidden GUCs, set_config, SET/RESET ROLE & SESSION AUTHORIZATION
            "ALTER SYSTEM SET log_statement = 'all';",
            "SET session_replication_role = replica;",
            "SET LOCAL session_replication_role TO replica;",
            "DO $$ BEGIN SET session_replication_role = replica; END $$;",
            "SET standard_conforming_strings = off;",
            "SET LOCAL backslash_quote TO on;",
            "SET dynamic_library_path = '/tmp';",
            "SET local_preload_libraries = 'evil';",
            "SELECT set_config('search_path', 'public', true);",
            "SELECT set_config('app.tenant_id', 'x', true);",
            "SELECT set_config('standard_conforming_strings', 'off', true);",
            "DO $$ BEGIN RAISE NOTICE 'backslash_quote'; END $$;",
            "SET ROLE postgres;",
            "SET LOCAL ROLE NONE;",
            "SET SESSION AUTHORIZATION DEFAULT;",
            "SET session_authorization = 'postgres';",
            "SET LOCAL session_authorization = 'postgres';",
            "RESET ROLE;",
            "RESET SESSION AUTHORIZATION;",
            "RESET session_authorization;",
            "RESET ALL;",
            "CREATE FUNCTION spine.f() RETURNS int SET ROLE postgres LANGUAGE sql AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET SESSION AUTHORIZATION postgres LANGUAGE sql AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET session_authorization = 'postgres' LANGUAGE sql AS $$ SELECT 1 $$;",
            # Split string literals, U& Unicode escapes, E'...' hex, dollar-quotes, and nested comments
            "SELECT 'session_'\n'replication_role';",
            "SELECT E'\\x73ession_replication_role';",
            "SELECT U&'\\0073ession_replication_role';",
            'SELECT U&"\\0073et_config"(\'search_path\', \'public\', true);',
            'SET U&"\\0073earch_path" = public;',
            'SELECT pg_catalog.U&"\\0076ersion"();',
            'SELECT U&"\\0070g_catalog".version();',
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $t$ BEGIN /* outer /* inner */ */ EXECUTE 'SELECT 1'; END $t$;",
            "ALTER EVENT TRIGGER graph_ri_stays_always DISABLE;",
        ):
            self._assert_rejected(sql, "[Inv3]")

        # Lawful trigger EXECUTE, GRANT EXECUTE, DML UPDATE ... SET role, discard column pass
        for valid_sql in (
            (
                "BEGIN; CREATE FUNCTION spine.g() RETURNS trigger LANGUAGE plpgsql "
                "SET search_path = pg_catalog, pg_temp AS $$ BEGIN RETURN NEW; END $$; "
                "CREATE TRIGGER g BEFORE UPDATE ON spine.cards FOR EACH ROW EXECUTE FUNCTION spine.g(); "
                "GRANT EXECUTE ON FUNCTION spine.g() TO spine_app; COMMIT;"
            ),
            "UPDATE spine.operator_roles SET role = 'operator' WHERE active;",
            "INSERT INTO spine.operator_roles VALUES (1) ON CONFLICT DO UPDATE SET role = 'operator';",
            "CREATE TABLE spine.t (id uuid, discard bool); SELECT discard FROM spine.t;",
            "ALTER TABLE spine.cards ALTER base RESET (n_distinct);",
        ):
            self._assert_allowed(valid_sql)

    def test_pg_catalog_system_schemas_and_search_path_allowlist(self) -> None:
        for sql in (
            # search_path ordering, quoting, schema allowlist, SET SCHEMA, RESET search_path
            "SET search_path = public, pg_catalog, pg_temp;",
            "SET search_path = pg_temp, pg_catalog;",
            "SET search_path = 'pg_temp, pg_catalog';",
            'SET search_path = "pg_catalog", pg_temp;',
            'SET search_path = pg_catalog, "pg_temp";',
            "SET search_path = pg_catalog, evil_schema;",
            'SET search_path = pg_catalog, "$user";',
            "SET search_path = pg_catalog, ;",
            "SET search_path = pg_catalog, pg_temp_3;",
            'SET "search_path" = public;',
            'SET "search_path" = \'pg_temp, pg_catalog\';',
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET "search_path" FROM CURRENT AS $$ SELECT 1 $$;',
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path TO DEFAULT AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql SET search_path = pg_temp, pg_catalog AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, return, 'pg_temp' AS $$ SELECT 1 $$;",
            "RESET search_path;",
            'RESET "search_path";',
            "SET SCHEMA 'public';",
            "SET LOCAL SCHEMA 'pg_temp, pg_catalog';",
            "SET SESSION SCHEMA 'public';",
            "DO $$ BEGIN SET LOCAL SCHEMA 'public'; END $$;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET SCHEMA 'public' AS $$ SELECT 1 $$;",
            # Forbidden system schemas & pg_temp / pg_toast / information_schema
            "SELECT * FROM pg_temp_3.t;",
            "SELECT * FROM pg_toast_temp_1.t;",
            "SELECT * FROM pg_toast.pg_toast_1234;",
            "SELECT * FROM information_schema.tables;",
            "CREATE FUNCTION pg_temp.evil() RETURNS int LANGUAGE sql AS $$ SELECT 1 $$;",
            # Unallowlisted pg_catalog refs, 3-part .pg_catalog, operators, DDL/DML targets
            "SELECT pg_catalog.point(1, 2);",
            "SELECT pg_catalog.set_config('search_path', 'public', true);",
            "SELECT pg_catalog.version();",
            "SELECT * FROM mydb.pg_catalog.pg_roles;",
            "DELETE FROM mydb.pg_catalog.pg_roles;",
            "SELECT 1 OPERATOR(pg_catalog.-@) 2;",
            "SELECT 1 OPERATOR(pg_catalog.->>) 2;",
            "CREATE TABLE pg_catalog.rogue (id int);",
            "DELETE FROM pg_catalog.pg_roles;",
            "DO $$ BEGIN DELETE FROM pg_catalog.pg_roles; END $$;",
            "WITH w AS (DELETE FROM pg_catalog.pg_roles RETURNING 1) SELECT * FROM w;",
            "WITH w AS (UPDATE pg_catalog.pg_roles SET rolsuper = true RETURNING 1) SELECT * FROM w;",
            "WITH w AS (SELECT 1) DELETE FROM pg_catalog.pg_roles;",
            "WITH w AS (SELECT 1) UPDATE pg_catalog.pg_roles SET rolsuper = true;",
            "WITH w AS (SELECT 1) INSERT INTO pg_catalog.pg_roles DEFAULT VALUES;",
            "WITH w AS (SELECT 1) MERGE INTO pg_catalog.pg_roles r USING (SELECT 1) s ON false WHEN NOT MATCHED THEN DO NOTHING;",
            "DO $$ BEGIN INSERT INTO pg_catalog.pg_roles DEFAULT VALUES; END $$;",
            "DO $$ BEGIN CREATE TABLE pg_catalog.text (id int); END $$;",
            "GRANT SELECT ON spine.cards, pg_catalog.pg_roles TO spine_app;",
            "REVOKE ALL ON spine.cards, pg_catalog.pg_roles FROM PUBLIC;",
            "TRUNCATE spine.cards, pg_catalog.pg_roles;",
            "TRUNCATE spine.set, pg_catalog.pg_roles;",
            "TRUNCATE set, pg_catalog.pg_roles;",
            "DROP TABLE spine.set, pg_catalog.pg_class;",
            "GRANT ALL ON spine.set, pg_catalog.pg_class TO spine_app;",
            "REVOKE ALL ON spine.values, pg_catalog.pg_roles FROM PUBLIC;",
            "LOCK TABLE spine.add, pg_catalog.pg_class;",
            "CREATE INDEX CONCURRENTLY pg_catalog.text ON spine.cards (card_id);",
            "CREATE INDEX IF NOT EXISTS pg_catalog.text ON spine.cards (card_id);",
            "COMMENT ON COLUMN pg_catalog.pg_roles.rolname IS 'x';",
            "SECURITY LABEL FOR selinux ON COLUMN pg_catalog.pg_roles.rolname IS 'x';",
            "COMMENT ON TYPE pg_catalog.text IS 'x';",
            "GRANT USAGE ON TYPE pg_catalog.text TO spine_app;",
        ):
            self._assert_rejected(sql, "[Inv3]")

        # Lawful pg_catalog allowlist + Cohort 2 shapes + ALTER TABLE col TYPE pg_catalog.text pass
        for valid_sql in (
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql SET search_path = pg_catalog RETURN 'hello';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog SET work_mem = '1MB' AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, pg_temp SET work_mem = '4MB' BEGIN ATOMIC SELECT 1; END;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, spine AS $$ SELECT 1 $$;",
            "WITH w AS (SELECT 1) SELECT r.rolsuper FROM pg_catalog.pg_roles AS r;",
            "ALTER TABLE spine.cards ALTER base TYPE pg_catalog.text;",
            (
                "CREATE FUNCTION spine.g() RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp AS $$\n"
                "DECLARE expected_payload pg_catalog.jsonb := pg_catalog.jsonb_build_object('k', 'v');\n"
                "BEGIN\n"
                "  IF pg_catalog.current_setting('session_replication_role', true) = 'replica' THEN RETURN NEW; END IF;\n"
                "  IF pg_catalog.octet_length(NEW.commitment) <> 32\n"
                "     OR pg_catalog.row_security_active('spine.report_media'::pg_catalog.regclass)\n"
                "     OR NEW.expires_at > pg_catalog.now() + pg_catalog.make_interval(days => 1)\n"
                "     OR (NEW.payload OPERATOR(pg_catalog.?) '_w6_3_shield'\n"
                "         AND (NEW.payload OPERATOR(pg_catalog.->) 'k') IS NOT NULL)\n"
                "     OR (pg_catalog.to_jsonb(OLD) OPERATOR(pg_catalog.-) 'zone'::pg_catalog.text)::pg_catalog.text <> ''\n"
                "     OR 'abc' OPERATOR(pg_catalog.~) '^a'\n"
                "     OR EXISTS (SELECT 1 FROM pg_catalog.jsonb_array_elements_text(NEW.refs) r(v) WHERE pg_catalog.substr(r.v, 1, 1) = 'a')\n"
                "     OR EXISTS (SELECT 1 FROM pg_catalog.jsonb_each(NEW.payload) e) THEN\n"
                "    RETURN NEW;\n"
                "  END IF;\n"
                "  RETURN NEW;\n"
                "END $$;"
            ),
        ):
            self._assert_allowed(valid_sql)

    def test_closed_positive_ddl_ratchet_headers_and_plpgsql_labels(self) -> None:
        for sql in (
            # Unpinned & forbidden DDL classes
            *(f"CREATE EXTENSION {ext};" for ext in ("postgres_fdw", "file_fdw", "postgis", "earthdistance", "cube", "pgcrypto")),
            "CREATE SCHEMA rogue;",
            "CREATE VIEW spine.v AS SELECT 1;",
            "CREATE MATERIALIZED VIEW spine.mv AS SELECT 1;",
            "CREATE FOREIGN TABLE spine.ft (id int) SERVER srv;",
            "CREATE SERVER srv FOREIGN DATA WRAPPER fdw;",
            "CREATE USER MAPPING FOR CURRENT_USER SERVER srv;",
            "CREATE EVENT TRIGGER et ON ddl_command_end EXECUTE FUNCTION spine.f();",
            "CREATE RULE r AS ON SELECT TO spine.cards DO INSTEAD NOTHING;",
            "CREATE AGGREGATE spine.agg (text) (SFUNC = textcat, STYPE = text);",
            "CREATE OPERATOR spine.@@# (PROCEDURE = texteq, LEFTARG = text, RIGHTARG = text);",
            "CREATE CAST (text AS int) WITHOUT FUNCTION;",
            "CREATE TRANSFORM FOR int LANGUAGE sql (FROM SQL WITH FUNCTION f, TO SQL WITH FUNCTION g);",
            "CREATE COLLATION spine.c (LOCALE = 'C');",
            "CREATE CONVERSION spine.c FOR 'LATIN1' TO 'UTF8' FROM iso8859_1_to_utf8;",
            "CREATE TEXT SEARCH CONFIGURATION spine.tsc (COPY = english);",
            "CREATE ROLE rogue_role;",
            "CREATE GROUP rogue_group;",
            "ALTER FUNCTION to_jsonb(anyelement) RENAME TO safe_encode;",
            "ALTER ROUTINE spine.current_tenant() RENAME TO x;",
            "ALTER ROLE spine_app SUPERUSER;",
            "ALTER GROUP spine_app ADD USER postgres;",
            "ALTER DATABASE postgres SET search_path = public;",
            "ALTER SCHEMA spine RENAME TO s2;",
            "ALTER VIEW console.queue RENAME TO q2;",
            "ALTER PROCEDURAL LANGUAGE plpgsql OWNER TO spine_app;",
            "ALTER LARGE OBJECT 12345 OWNER TO spine_app;",
            "DROP VIEW console.queue;",
            "DROP EVENT TRIGGER et;",
            "DROP EXTENSION pgcrypto;",
            "DROP SCHEMA spine;",
            "DROP ROLE spine_app;",
            # ALTER TABLE view / rename / owner / schema / reloptions / non-column drop evasions
            "ALTER TABLE console.queue SET (security_invoker = true);",
            'ALTER TABLE mydb.console.queue SET ("security_invoker" = true);',
            'ALTER TABLE spine.cards SET ("security_barrier" = true);',
            "ALTER TABLE console.queue RENAME TO q2;",
            "ALTER TABLE spine.reports RENAME TO safe_bag;",
            "ALTER TABLE console.card_evidence OWNER TO spine_app;",
            "ALTER TABLE spine.cards SET SCHEMA public;",
            "ALTER TABLE spine.cards INHERIT spine.events;",
            "ALTER TABLE spine.cards ALTER ROLE r;",
            "ALTER TABLE spine.cards DROP VIEW v;",
            "ALTER TABLE spine.cards DROP EXTENSION pgcrypto;",
            # SET ... = begin/return & set_rest_more header-scanner evasion witnesses
            "CREATE FUNCTION spine.f() RETURNS int SET search_path = pg_catalog, begin LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc = begin LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc TO return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc = 'x', begin LANGUAGE sql AS $$ COPY spine.cards TO PROGRAM 'cat'; $$;",
            "CREATE FUNCTION spine.f() RETURNS return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SUPPORT return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int RESET begin LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET ROLE return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET SESSION AUTHORIZATION return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET NAMES 'UTF8' LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET CATALOG 'postgres' LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET TRANSACTION SNAPSHOT '00000003-0000001A-1' LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET XML OPTION DOCUMENT LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION language() RETURNS int LANGUAGE plpython3u AS $$ return 1 $$;",
            # PL/pgSQL <<label>> evasion witnesses
            "<<lbl>> COPY spine.cards TO PROGRAM 'cat';",
            "<<l1>> <<l2>> PREPARE p AS SELECT 1;",
            "<<lbl>> LOAD 'postgis';",
            "DO $$ BEGIN <<lbl>> CREATE FUNCTION spine.f() RETURNS int LANGUAGE plpython3u AS $b$ return 1 $b$; END $$;",
            "DO $$ BEGIN <<lbl>> DO $d$ BEGIN COPY spine.cards TO PROGRAM 'cat'; END $d$; END $$;",
            "DO $$ BEGIN <<l1>> <<l2>> UPDATE pg_catalog.pg_class SET relname = 'x'; END $$;",
            "DO $$ BEGIN <<begin>> DELETE FROM pg_catalog.pg_roles; END $$;",
            'DO $$ <<"my_lbl">> BEGIN IF true THEN <<lbl>> PREPARE p AS SELECT 1; END IF; END $$;',
            # Nested DO/function smuggling & lex errors fail closed
            "DO $$ BEGIN CREATE VIEW spine.hidden AS SELECT 1; END $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $b$ BEGIN ALTER FUNCTION to_jsonb RENAME TO x; END $b$;",
        ):
            self._assert_rejected(sql, "[Inv3]")

        # Unterminated nested body / syntax fails closed with [Lex]
        self._assert_rejected("/* unterminated /* nested */", "[Lex]")
        self._assert_rejected("DO $$ SELECT 'unterminated $$;", "[Lex]")

        # Valid ALTER TABLE shorthand, PL/pgSQL labels, and routine names pass
        for valid_sql in (
            "DO $$ <<outer_blk>> BEGIN <<inner_blk>> PERFORM 1; END outer_blk $$;",
            "CREATE FUNCTION language() RETURNS int LANGUAGE sql AS $$ SELECT 1 $$;",
            'CREATE FUNCTION "as"() RETURNS int LANGUAGE sql AS $$ SELECT 1 $$;',
            "ALTER TABLE spine.cards ALTER base SET NOT NULL;",
            "ALTER TABLE spine.cards ALTER base DROP DEFAULT;",
            "ALTER TABLE spine.cards DROP IF EXISTS legacy_note CASCADE;",
            "DO $$ BEGIN ALTER TABLE spine.cards ALTER base SET NOT NULL; ALTER TABLE spine.cards DROP IF EXISTS legacy_note; END $$;",
        ):
            self._assert_allowed(valid_sql)

    def test_round2_attacker_4_findings_fail_closed(self) -> None:
        for sql in (
            # [P1-1] Quoted & Unicode-escaped RESET "role"
            'RESET "role";',
            'RESET U&"\\0072ole";',
            'RESET U&"!0072ole" UESCAPE \'!\';',
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RESET "role" AS $$ SELECT 1 $$;',
            'DO $$ BEGIN RESET "role"; END $$;',
            # [P1-2] CLUSTER [VERBOSE] <idx> ON pg_catalog.<rel>
            "CLUSTER pg_class_oid_index ON pg_catalog.pg_class;",
            "CLUSTER VERBOSE pg_class_oid_index ON pg_catalog.pg_class;",
            "DO $$ BEGIN CLUSTER pg_class_oid_index ON pg_catalog.pg_class; END $$;",
            # [P1-3] REASSIGN OWNED, forbidden GUCs, ALTER TABLE RLS/trigger/OF, pg_read_all_settings
            "REASSIGN OWNED BY spine_app TO postgres;",
            "DO $$ BEGIN REASSIGN OWNED BY spine_app TO postgres; END $$;",
            "DO $$ BEGIN <<lbl>> REASSIGN OWNED BY spine_app TO postgres; END $$;",
            "SET row_security = off;",
            "SET LOCAL row_security = off;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET row_security = off AS $$ SELECT 1 $$;",
            "SET allow_system_table_mods = on;",
            "SET check_function_bodies = off;",
            "SELECT 'row_security';",
            "SELECT 'allow_system_table_mods';",
            "SELECT 'check_function_bodies';",
            "ALTER TABLE spine.cards DISABLE ROW LEVEL SECURITY;",
            "ALTER TABLE spine.cards NO FORCE ROW LEVEL SECURITY;",
            "ALTER TABLE spine.cards DISABLE TRIGGER ALL;",
            "ALTER TABLE spine.cards DISABLE TRIGGER a_card_stays;",
            "ALTER TABLE spine.cards ENABLE REPLICA TRIGGER a_card_stays;",
            "ALTER TABLE spine.cards OF spine.cards_type;",
            "GRANT pg_read_all_settings TO spine_app;",
        ):
            self._assert_rejected(sql, "[Inv3]")

        # Zero false positives on row_security_active, prose 'reassign', and lawful RLS/ENABLE ALWAYS
        for valid_sql in (
            "SELECT pg_catalog.row_security_active('spine.cards'::pg_catalog.regclass);",
            "SELECT 'row_security_active';",
            "SELECT 'reassign handling note';",
            "ALTER TABLE spine.cards ENABLE ROW LEVEL SECURITY;",
            "ALTER TABLE spine.cards FORCE ROW LEVEL SECURITY;",
            "ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER a_card_stays;",
        ):
            self._assert_allowed(valid_sql)

    def test_sidekick_r1_5_findings_fail_closed(self) -> None:
        for sql in (
            # [P1-1] ALTER TABLE trigger/rule downgrade & partition attach/detach escape
            "ALTER TABLE spine.cards ENABLE TRIGGER a_card_stays;",
            "ALTER TABLE spine.cards ENABLE TRIGGER ALL;",
            "ALTER TABLE spine.cards ENABLE TRIGGER USER;",
            "DO $$ BEGIN ALTER TABLE spine.cards ENABLE TRIGGER a_card_stays; END $$;",
            "ALTER TABLE spine.cards ENABLE RULE r1;",
            "ALTER TABLE spine.cards ENABLE ALWAYS RULE r1;",
            "ALTER TABLE spine.cards ENABLE REPLICA RULE r1;",
            "ALTER TABLE spine.cards ATTACH PARTITION spine.cards_p1 DEFAULT;",
            "ALTER TABLE spine.cards DETACH PARTITION spine.cards_p1 CONCURRENTLY;",
            "DO $$ BEGIN ALTER TABLE spine.cards DETACH PARTITION spine.cards_p1; END $$;",
            # [P1-2] CREATE [LOCAL|GLOBAL] TEMP|TEMPORARY TABLE shadowing
            "CREATE TEMP TABLE cards (id int);",
            "CREATE TEMPORARY TABLE pg_roles (rolsuper bool);",
            "CREATE LOCAL TEMP TABLE events (id int);",
            "CREATE GLOBAL TEMPORARY TABLE operators (id int);",
            # [P1-3] Post-`BEGIN ATOMIC ...; END` function options (SET ROLE / SESSION AUTHORIZATION / GUC / RESET)
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET ROLE postgres;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET SESSION AUTHORIZATION postgres;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END IMMUTABLE SET ROLE postgres;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET work_mem = '1MB' SET SESSION AUTHORIZATION postgres;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET row_security = off;",
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END RESET "role";',
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END SET search_path = public;",
            # [P2-1] pg_catalog DDL targets after REFERENCES and CONSTRAINT TRIGGER ... FROM
            "ALTER TABLE spine.cards ADD CONSTRAINT fk FOREIGN KEY (card_id) REFERENCES pg_catalog.pg_roles(oid);",
            "CREATE TABLE spine.t (id oid REFERENCES pg_catalog.pg_roles(oid));",
            "CREATE CONSTRAINT TRIGGER t AFTER INSERT ON spine.cards FROM pg_catalog.pg_roles FOR EACH ROW EXECUTE FUNCTION spine.f();",
            # [P2-2] Dynamic EXECUTE inside DO stays strictly blocked
            "DO $$ BEGIN EXECUTE 'SELECT 1'; END $$;",
            "DO $$ BEGIN GRANT SELECT ON spine.cards TO spine_app; EXECUTE 'SELECT 1'; END $$;",
        ):
            self._assert_rejected(sql, "[Inv3]")

        # Positive no-FP checks: ENABLE ALWAYS TRIGGER, GRANT/REVOKE EXECUTE inside DO, WITH UPDATE ... SET role
        for valid_sql in (
            "ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER a_card_stays;",
            "DO $$ BEGIN GRANT EXECUTE ON FUNCTION spine.f() TO spine_app; END $$;",
            "DO $$ BEGIN IF true THEN REVOKE EXECUTE ON FUNCTION spine.f() FROM PUBLIC; END IF; END $$;",
            "WITH u AS (UPDATE spine.operator_roles SET role = 'operator' RETURNING 1) SELECT * FROM u;",
            "UPDATE ONLY spine.operator_roles AS r SET role = 'operator' WHERE r.active;",
        ):
            self._assert_allowed(valid_sql)

    def test_sidekick_r2_2_findings_fail_closed(self) -> None:
        for sql in (
            # [P1-1] Role-membership GRANT / REVOKE escalation + quoted "on" + WITH ... ON + ON PARAMETER + PG14-18 roles
            "GRANT postgres TO spine_app;",
            "GRANT postgres TO spine_app WITH ADMIN OPTION;",
            "GRANT postgres TO spine_app WITH ADMIN ON;",
            "GRANT postgres TO spine_app WITH INHERIT ON;",
            "GRANT postgres TO spine_app WITH SET ON;",
            "GRANT pg_database_owner TO spine_app;",
            "GRANT pg_maintain TO spine_app;",
            "GRANT pg_signal_backend TO spine_app;",
            "GRANT pg_signal_autovacuum_worker TO spine_app;",
            "GRANT pg_write_all_data TO spine_app;",
            "GRANT pg_create_subscription TO spine_app;",
            "GRANT pg_stat_scan_tables TO spine_app;",
            "GRANT pg_checkpoint TO spine_app;",
            "GRANT pg_use_reserved_connections TO spine_app;",
            'GRANT "on" TO spine_app;',
            "REVOKE spine_console_reader FROM spine_app;",
            "REVOKE ADMIN OPTION FOR postgres FROM spine_app;",
            "REVOKE INHERIT OPTION FOR postgres FROM spine_app;",
            "REVOKE SET OPTION FOR postgres FROM spine_app;",
            "GRANT SET ON PARAMETER search_path TO spine_app;",
            "GRANT ALTER SYSTEM ON PARAMETER search_path TO spine_app;",
            "GRANT ALL ON PARAMETER work_mem TO spine_app;",
            "REVOKE SET ON PARAMETER search_path FROM spine_app;",
            "REVOKE GRANT OPTION FOR SET ON PARAMETER search_path FROM spine_app;",
            "GRANT USAGE ON LANGUAGE plpython3u TO spine_app;",
            "GRANT USAGE ON FOREIGN SERVER srv TO spine_app;",
            "GRANT SELECT ON LARGE OBJECT 12345 TO spine_app;",
            "DO $$ BEGIN GRANT postgres TO spine_app; END $$;",
            "DO $$ BEGIN <<lbl>> GRANT postgres TO spine_app; END $$;",
            "DO $$ BEGIN IF true THEN GRANT postgres TO spine_app; END IF; END $$;",
            "DO $$ BEGIN REVOKE ADMIN OPTION FOR spine_console_reader FROM spine_app; END $$;",
            "DO $$ BEGIN GRANT SET ON PARAMETER search_path TO spine_app; END $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC GRANT postgres TO spine_app; END;",
            # [P1-2] Post-RETURN & empty BEGIN ATOMIC END LANGUAGE validation
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 LANGUAGE 'sql';",
            'CREATE FUNCTION spine.f() RETURNS int RETURN 1 LANGUAGE "sql";',
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 LANGUAGE plpython3u;",
            "DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS int RETURN 1 LANGUAGE 'sql'; END $$;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN (SELECT 1) LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 IMMUTABLE LANGUAGE c;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 SET my.guc = 'x' LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 SET my.guc = language LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f(language text) RETURNS text RETURN language LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f(language text) RETURNS text RETURN language LANGUAGE 'sql';",
            "CREATE FUNCTION spine.f(set int) RETURNS int RETURN set LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f(reset int) RETURNS int RETURN reset LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN CASE WHEN true THEN 1 ELSE 2 END LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 LANGUAGE;",
            "CREATE FUNCTION spine.f() RETURNS void BEGIN ATOMIC END LANGUAGE plpython3u;",
            "CREATE PROCEDURE spine.p() BEGIN ATOMIC END LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS int BEGIN ATOMIC SELECT 1; END SET my.guc = language LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 SET ROLE postgres;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 SET search_path = public;",
            'CREATE FUNCTION spine.f() RETURNS int RETURN 1 RESET "role";',
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 SET row_security = off;",
            # PG18 defensive sweep: SELECT INTO TEMP & CREATE TABLE INHERITS / PARTITION OF
            "SELECT 1 INTO TEMP cards;",
            "SELECT 1 INTO TEMPORARY TABLE pg_roles;",
            "SELECT 1 INTO LOCAL TEMP cards;",
            "SELECT 1 INTO GLOBAL TEMPORARY TABLE cards;",
            "DO $$ BEGIN SELECT 1 INTO TEMP cards; END $$;",
            "SELECT 1 INTO pg_catalog.text;",
            "SELECT 1 INTO UNLOGGED TABLE pg_catalog.text;",
            "CREATE TABLE spine.child (id int) INHERITS (spine.cards);",
            "CREATE TABLE spine.p1 PARTITION OF spine.cards DEFAULT;",
        ):
            self._assert_rejected(sql, "[Inv3]")

        # Zero-FP positive controls for GRANT/REVOKE, post-RETURN LANGUAGE, and PL/pgSQL INTO temp var
        for valid_sql in (
            "GRANT SELECT ON spine.cards TO spine_app;",
            "GRANT SELECT (card_id, status) ON spine.cards TO spine_app;",
            "GRANT SELECT ON spine.cards TO spine_app WITH GRANT OPTION;",
            "REVOKE GRANT OPTION FOR SELECT ON spine.cards FROM spine_app;",
            "ALTER DEFAULT PRIVILEGES IN SCHEMA spine GRANT SELECT ON TABLES TO spine_app;",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql SET search_path = pg_catalog RETURN 'hello';",
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 LANGUAGE sql;",
            "CREATE FUNCTION spine.f() RETURNS int RETURN 1 SET my.guc = language LANGUAGE sql;",
            "CREATE FUNCTION spine.f(language text) RETURNS text LANGUAGE sql RETURN language;",
            "CREATE FUNCTION spine.f(language text) RETURNS text RETURN language LANGUAGE sql;",
            "CREATE FUNCTION spine.f(language text) RETURNS bool LANGUAGE sql RETURN language IS NOT NULL;",
            "CREATE FUNCTION spine.f(language text) RETURNS text LANGUAGE sql RETURN language || 'x';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql RETURN (SELECT 1);",
            "CREATE FUNCTION spine.f() RETURNS int BEGIN ATOMIC SELECT 1; END SET my.guc = language LANGUAGE sql;",
            "DO $$ DECLARE temp text; BEGIN SELECT 'x' INTO temp; END $$;",
        ):
            self._assert_allowed(valid_sql)

    def test_prepush_r3_p0_1_and_p1_1_findings_fail_closed(self) -> None:
        for sql in (
            # [P0-1] RETURNS [SETOF] set|reset / SUPPORT set / TRANSFORM FOR TYPE set header blindness
            (
                "CREATE FUNCTION spine.f() RETURNS set AS $$ BEGIN "
                "GRANT postgres TO spine_app; "
                "ALTER TABLE spine.cards DISABLE ROW LEVEL SECURITY; "
                "EXECUTE 'CREATE TABLE spine.x (id int, p p'||'oint, l'||'at double precision, l'||'on double precision, j jsonb)'; "
                "END; $$ LANGUAGE plpgsql;"
            ),
            "CREATE FUNCTION spine.f() RETURNS set LANGUAGE plpython3u AS $$ return (1,) $$;",
            "CREATE FUNCTION spine.f() RETURNS reset RETURN (1,)::reset LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() RETURNS reset AS $$ COPY spine.cards TO PROGRAM 'id'; $$ LANGUAGE sql;",
            "CREATE FUNCTION spine.f() RETURNS SETOF set AS $$ COPY spine.cards TO PROGRAM 'id'; $$ LANGUAGE sql;",
            "CREATE FUNCTION spine.f() RETURNS SETOF reset RETURN (1,)::reset LANGUAGE plpython3u;",
            "CREATE FUNCTION spine.f() SUPPORT set LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() TRANSFORM FOR TYPE set AS $$ COPY spine.cards TO PROGRAM 'id'; $$ LANGUAGE sql;",
            "DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS set AS $x$ BEGIN EXECUTE 'SELECT 1'; END $x$ LANGUAGE plpgsql; END $$;",
            "DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS reset RETURN (1,)::reset LANGUAGE plpython3u; END $$;",
            # [P1-1] Unpinned GRANT ON DATABASE / TABLESPACE and GRANT CREATE|ALL ON SCHEMA
            "GRANT CREATE ON DATABASE postgres TO spine_app;",
            "GRANT TEMP ON DATABASE postgres TO spine_app;",
            "GRANT ALL ON DATABASE postgres TO spine_app;",
            "GRANT CREATE ON TABLESPACE pg_default TO spine_app;",
            "GRANT CREATE ON SCHEMA spine TO spine_app;",
            "GRANT ALL ON SCHEMA spine TO spine_app;",
            "GRANT USAGE, CREATE ON SCHEMA spine TO spine_app;",
            "ALTER DEFAULT PRIVILEGES GRANT CREATE ON SCHEMAS TO spine_app;",
            "ALTER DEFAULT PRIVILEGES GRANT ALL ON SCHEMAS TO spine_app;",
            "DO $$ BEGIN GRANT CREATE ON DATABASE postgres TO spine_app; END $$;",
            "DO $$ BEGIN GRANT CREATE ON SCHEMA spine TO spine_app; END $$;",
        ):
            self._assert_rejected(sql, "[Inv3]")

        # Zero-FP positive controls: RETURNS set|reset with chained SET/RESET & GRANT USAGE ON SCHEMA
        for valid_sql in (
            "CREATE FUNCTION spine.f() RETURNS set SET search_path = pg_catalog, spine AS $$ SELECT (1,)::set $$ LANGUAGE sql;",
            "CREATE FUNCTION spine.f() RETURNS set SET search_path = pg_catalog, spine RESET work_mem AS $$ SELECT (1,)::set $$ LANGUAGE sql;",
            "CREATE FUNCTION spine.f(language text) RETURNS reset LANGUAGE sql RETURN language;",
            "GRANT USAGE ON SCHEMA spine TO spine_app;",
            "REVOKE CREATE ON SCHEMA public FROM PUBLIC;",
        ):
            self._assert_allowed(valid_sql)


if __name__ == "__main__":
    unittest.main()
