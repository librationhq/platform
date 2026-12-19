"""Offline unit tests proving closed non-template databases cannot leave CONNECT reachable."""
from __future__ import annotations

import contextlib
import dataclasses
import io
import os
import re
import unittest
from unittest.mock import patch

from infra import fictional_role


@dataclasses.dataclass
class _PgDatabaseRow:
    oid: int
    datname: str
    datallowconn: bool
    datistemplate: bool = False
    datdba: str = "postgres"
    public_connect: bool = True
    role_connect: frozenset[str] = frozenset()

    def has_connect(self, role: str) -> bool:
        return self.public_connect or (role in self.role_connect)


_TOKEN_RE = re.compile(
    r"\s*(?:"
    r"('(?:[^']|'')*')"
    r"|(\b[A-Za-z_][A-Za-z0-9_]*\b)"
    r"|(<>|<=|>=|[(),.=])"
    r")"
)


def _tokenize(sql: str) -> list[str]:
    tokens: list[str] = []
    pos = 0
    while pos < len(sql):
        if sql[pos].isspace():
            pos += 1
            continue
        match = _TOKEN_RE.match(sql, pos)
        if not match:
            raise AssertionError(f"Unsupported SQL token near: {sql[pos:pos + 30]!r}")
        tokens.append(match.group(1) or match.group(2) or match.group(3))
        pos = match.end()
    return tokens


class _WhereEvaluator:
    """Evaluate pg_database WHERE predicates against simulated catalog rows."""

    def __init__(self, where_sql: str, current_db: str) -> None:
        self.tokens = _tokenize(where_sql)
        self.pos = 0
        self.current_db = current_db

    def _peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _peek_upper(self) -> str | None:
        tok = self._peek()
        return tok.upper() if tok is not None else None

    def _consume(self, expected: str | None = None) -> str:
        tok = self._peek()
        if tok is None:
            raise AssertionError("Unexpected end of WHERE clause")
        if expected is not None and tok.upper() != expected.upper():
            raise AssertionError(f"Expected {expected!r}, got {tok!r}")
        self.pos += 1
        return tok

    def eval_row(self, row: _PgDatabaseRow) -> bool:
        self.pos = 0
        result = bool(self._parse_or(row))
        if self.pos != len(self.tokens):
            raise AssertionError(f"Trailing SQL tokens: {self.tokens[self.pos:]!r}")
        return result

    def _parse_or(self, row: _PgDatabaseRow) -> bool:
        val = self._parse_and(row)
        while self._peek_upper() == "OR":
            self._consume()
            right = self._parse_and(row)
            val = val or right
        return val

    def _parse_and(self, row: _PgDatabaseRow) -> bool:
        val = self._parse_not(row)
        while self._peek_upper() == "AND":
            self._consume()
            right = self._parse_not(row)
            val = val and right
        return val

    def _parse_not(self, row: _PgDatabaseRow) -> bool:
        if self._peek_upper() == "NOT":
            self._consume()
            return not self._parse_not(row)
        return self._parse_atom(row)

    def _parse_atom(self, row: _PgDatabaseRow):
        if self._peek() == "(":
            self._consume("(")
            val = self._parse_or(row)
            self._consume(")")
            return val
        lhs = self._parse_value(row)
        op = self._peek_upper()
        if op in ("=", "<>"):
            self._consume()
            rhs = self._parse_value(row)
            return (lhs == rhs) if op == "=" else (lhs != rhs)
        if op == "NOT" and self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1].upper() == "IN":
            self._consume("NOT")
            self._consume("IN")
            return lhs not in self._parse_tuple(row)
        if op == "IN":
            self._consume("IN")
            return lhs in self._parse_tuple(row)
        return bool(lhs)

    def _parse_tuple(self, row: _PgDatabaseRow) -> tuple:
        self._consume("(")
        items = [self._parse_value(row)]
        while self._peek() == ",":
            self._consume(",")
            items.append(self._parse_value(row))
        self._consume(")")
        return tuple(items)

    def _parse_value(self, row: _PgDatabaseRow):
        tok = self._consume()
        if tok.startswith("'") and tok.endswith("'"):
            return tok[1:-1].replace("''", "'")
        lower = tok.lower()
        if lower == "datallowconn":
            return row.datallowconn
        if lower == "datistemplate":
            return row.datistemplate
        if lower == "datname":
            return row.datname
        if lower == "oid":
            return row.oid
        if lower == "datdba":
            return row.datdba
        if lower == "current_database" and self._peek() == "(":
            self._consume("(")
            self._consume(")")
            return self.current_db
        if lower == "pg_get_userbyid" and self._peek() == "(":
            self._consume("(")
            arg = self._parse_value(row)
            self._consume(")")
            return arg
        if lower == "has_database_privilege" and self._peek() == "(":
            self._consume("(")
            role = self._parse_value(row)
            self._consume(",")
            oid = self._parse_value(row)
            self._consume(",")
            priv = self._parse_value(row)
            self._consume(")")
            if priv.upper() != "CONNECT":
                raise AssertionError(f"Unsupported privilege {priv!r}")
            if isinstance(oid, int):
                return row.has_connect(role) if row.oid == oid else False
            raise AssertionError(f"Unexpected oid argument {oid!r}")
        raise AssertionError(f"Unsupported SQL identifier {tok!r}")


def _extract_pg_database_where(sql: str) -> str:
    match = re.search(r"FROM\s+pg_database\s+WHERE\s+(.*)", sql, re.IGNORECASE | re.DOTALL)
    if not match:
        raise AssertionError(f"Could not locate pg_database WHERE clause in: {sql!r}")
    body = match.group(1).strip()
    if body.endswith(")"):
        # Strip closing parenthesis from outer SELECT NOT EXISTS (...)
        depth = 0
        for idx, ch in enumerate(body):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth < 0:
                    body = body[:idx].strip()
                    break
    return body


class _Result:
    def __init__(self, row):
        self._row = row

    def fetchone(self):
        return self._row


class _FakeOwnerConn:
    """In-memory PostgreSQL connection simulator for infra.fictional_role."""

    def __init__(self, *, current_db: str, databases: list[_PgDatabaseRow]) -> None:
        self.current_db = current_db
        self.databases = databases
        self.executed: list[str] = []
        self.app_can_login = False
        self.reader_members: set[tuple[str, bool, bool, bool]] = {
            ("spine_master_sim", False, False, True),
            ("spine_master_sim", False, True, False),
        }
        self.force_rls = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    @contextlib.contextmanager
    def transaction(self):
        saved_login = self.app_can_login
        saved_members = set(self.reader_members)
        saved_rls = self.force_rls
        try:
            yield
        except Exception:
            self.app_can_login = saved_login
            self.reader_members = saved_members
            self.force_rls = saved_rls
            raise

    def execute(self, statement: str, params=None) -> _Result:
        self.executed.append(statement)
        normalized = " ".join(statement.split())
        if "FROM pg_class WHERE oid = 'spine.tenants'::regclass" in normalized:
            if "pg_get_userbyid(relowner) = current_user" in normalized:
                return _Result((params == (self.current_db,),))
            if "relrowsecurity AND relforcerowsecurity" in normalized:
                return _Result((self.force_rls,))
        if "FROM pg_database" in normalized:
            where_sql = _extract_pg_database_where(statement)
            evaluator = _WhereEvaluator(where_sql, current_db=self.current_db)
            matched = [row for row in self.databases if evaluator.eval_row(row)]
            if "SELECT NOT EXISTS" in normalized:
                return _Result((not matched,))
            if "string_agg(datname" in normalized:
                names = ", ".join(sorted(row.datname for row in matched))
                return _Result((names,))
        if normalized == "LOCK TABLE spine.tenants IN ACCESS EXCLUSIVE MODE":
            return _Result(None)
        if normalized == "ALTER TABLE spine.tenants NO FORCE ROW LEVEL SECURITY":
            self.force_rls = False
            return _Result(None)
        if normalized == "ALTER TABLE spine.tenants FORCE ROW LEVEL SECURITY":
            self.force_rls = True
            return _Result(None)
        if "FROM spine.tenants" in normalized:
            return _Result((params == (fictional_role.FICTIONAL_TENANT,),))
        if "FROM pg_roles AS app" in normalized:
            return _Result((True,))
        if normalized == "ALTER ROLE spine_app LOGIN":
            self.app_can_login = True
            return _Result(None)
        if normalized == "GRANT spine_console_reader TO spine_app WITH SET TRUE, INHERIT FALSE":
            self.reader_members = {
                member for member in self.reader_members if member[0] != "spine_app"
            } | {("spine_app", True, False, False)}
            return _Result(None)
        if normalized == "REVOKE spine_console_reader FROM CURRENT_USER":
            self.reader_members = {
                ("spine_master_sim", False, False, True) if member[0] == "spine_master_sim" else member
                for member in self.reader_members
            }
            return _Result(None)
        if "FROM pg_auth_members" in normalized:
            app_grants = [m for m in self.reader_members if m[0] == "spine_app"]
            ok = (
                len(app_grants) == 1
                and app_grants[0] == ("spine_app", True, False, False)
                and all(
                    m == ("spine_app", True, False, False)
                    or m == ("spine_master_sim", False, False, True)
                    for m in self.reader_members
                )
            )
            return _Result((ok,))
        raise AssertionError(f"Unexpected SQL executed: {statement!r}")


def _cluster_rows(*, closed_public_connect: bool, closed_app_connect: bool = False,
                  open_postgres_connect: bool = False, open_template1_connect: bool = False) -> list[_PgDatabaseRow]:
    return [
        _PgDatabaseRow(oid=1, datname="fictional", datallowconn=True, datistemplate=False, public_connect=True),
        _PgDatabaseRow(oid=2, datname="postgres", datallowconn=True, datistemplate=False,
                       public_connect=open_postgres_connect),
        _PgDatabaseRow(oid=3, datname="template1", datallowconn=True, datistemplate=True,
                       public_connect=open_template1_connect),
        _PgDatabaseRow(oid=4, datname="template0", datallowconn=False, datistemplate=True, public_connect=True),
        _PgDatabaseRow(oid=5, datname="spine_tmpl_abcdefabcdefabcd", datallowconn=False, datistemplate=True,
                       public_connect=True),
        _PgDatabaseRow(
            oid=6,
            datname="closed_campus_attack_1285_r2",
            datallowconn=False,
            datistemplate=False,
            public_connect=closed_public_connect,
            role_connect=frozenset({"spine_app"} if closed_app_connect else set()) | frozenset({"other_owner"}),
        ),
    ]


class FictionalRoleClosedDatabaseTests(unittest.TestCase):
    def test_closed_non_template_database_holding_public_connect_is_refused_before_writes(self):
        rows = _cluster_rows(closed_public_connect=True)
        conn = _FakeOwnerConn(current_db="fictional", databases=rows)
        with self.assertRaises(fictional_role.Refused) as ctx:
            fictional_role.enable_fictional_role(conn, database="fictional")
        self.assertIn("closed_campus_attack_1285_r2", str(ctx.exception))
        self.assertFalse(conn.app_can_login)
        self.assertFalse(any(
            stmt.strip().startswith(("ALTER ROLE", "GRANT", "REVOKE"))
            for stmt in conn.executed
        ))
        # Once CONNECT is revoked on the closed DB, activation succeeds on the same connection.
        rows[-1].public_connect = False
        fictional_role.enable_fictional_role(conn, database="fictional")
        self.assertTrue(conn.app_can_login)

    def test_closed_non_template_database_with_direct_role_connect_is_refused(self):
        conn = _FakeOwnerConn(
            current_db="fictional",
            databases=_cluster_rows(closed_public_connect=False, closed_app_connect=True),
        )
        with self.assertRaises(fictional_role.Refused) as ctx:
            fictional_role.enable_fictional_role(conn, database="fictional")
        self.assertIn("closed_campus_attack_1285_r2", str(ctx.exception))
        self.assertFalse(conn.app_can_login)

    def test_revoked_closed_db_allows_enable_keeps_templates_and_target_and_is_idempotent(self):
        rows = _cluster_rows(closed_public_connect=False, closed_app_connect=False)
        conn = _FakeOwnerConn(current_db="fictional", databases=rows)
        fictional_role.enable_fictional_role(conn, database="fictional")
        fictional_role.enable_fictional_role(conn, database="fictional")
        self.assertTrue(conn.app_can_login)
        self.assertTrue(conn.force_rls)
        by_name = {row.datname: row for row in rows}
        self.assertTrue(by_name["fictional"].has_connect("spine_app"))
        self.assertTrue(by_name["template0"].public_connect)
        self.assertTrue(by_name["spine_tmpl_abcdefabcdefabcd"].public_connect)
        # Reopening the closed database leaves spine_app without CONNECT while other_owner keeps access.
        by_name["closed_campus_attack_1285_r2"].datallowconn = True
        self.assertFalse(by_name["closed_campus_attack_1285_r2"].has_connect("spine_app"))
        self.assertTrue(by_name["closed_campus_attack_1285_r2"].has_connect("other_owner"))

    def test_open_databases_and_connectable_template1_still_refused_alongside_closed_db(self):
        conn = _FakeOwnerConn(
            current_db="fictional",
            databases=_cluster_rows(
                closed_public_connect=True,
                open_postgres_connect=True,
                open_template1_connect=True,
            ),
        )
        with self.assertRaises(fictional_role.Refused) as ctx:
            fictional_role.enable_fictional_role(conn, database="fictional")
        message = str(ctx.exception)
        self.assertIn("closed_campus_attack_1285_r2", message)
        self.assertIn("postgres", message)
        self.assertIn("template1", message)
        self.assertFalse(conn.app_can_login)

    def test_cli_main_checks_closed_db_without_opening_extra_connections(self):
        conn = _FakeOwnerConn(
            current_db="fictional",
            databases=_cluster_rows(closed_public_connect=True),
        )
        with (patch.dict(os.environ, {"SPINE_MIGRATE_DATABASE_URL": "fictional owner connection"}, clear=True),
              patch.object(fictional_role.psycopg, "connect", return_value=conn) as fake_connect,
              contextlib.redirect_stderr(io.StringIO()) as err):
            exit_code = fictional_role.main(["--database", "fictional"])
        self.assertEqual(exit_code, 2)
        fake_connect.assert_called_once_with("fictional owner connection", connect_timeout=10)
        self.assertIn("closed_campus_attack_1285_r2", err.getvalue())
        self.assertFalse(conn.app_can_login)


if __name__ == "__main__":
    unittest.main()
