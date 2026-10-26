# SR-1 — A SIGNED-OUT SESSION STAYS OUT (maker 6620, 2026-10-26).
#
# Each token mint_token signs carries a session id (`sid`). `POST
# /api/console/session/logout` writes a row to
# `spine.operator_session_revocations` for a verified token of this campus
# whose `sid` is in canonical form (the string `str(uuid.UUID(sid))` prints),
# and the acting-plane guard refuses that session inside the one seat read it
# already makes. Each test below is a written way that could be false, and
# its name is the failure it refuses; W1-W8 and W10 name in their docstrings
# the sabotage that turns each red (W5 names S6, S7 and S15; W10 names S13),
# and W9's class docstring names S12. Maker 6671 (2026-10-26) added W10, the
# canonical-form legs of W5, two cookies in W7 and W4's row count.
import ast
import inspect
import json
import os
import pathlib
import re
import sys
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
TABLE = "operator_session_revocations"
SESSION_PY = "packages/spine/api/session.py"
#: The seeded sandbox password and seat (migration 0092, in the open there).
PW = "meridian-sandbox"
SEAT = "dean-rivera"
#: A second, fictional campus (the `test_console_ledger.py` seed form).
T2 = "00000000-0000-4000-8000-0000000062a0"
FREEZE = "/api/console/send-posture/freeze"


def _payload(token):
    from packages.spine.api import session
    return json.loads(session._b64d(token.split(".")[0]))


def _hand_built(claims):
    """A correctly SIGNED token over exactly these claims — the shape a token
    minted before SR-1 has (no `sid`), or a malformed `sid`."""
    from packages.spine.api import session
    msg = session._b64e(json.dumps(claims, separators=(",", ":"),
                                   sort_keys=True).encode("utf-8"))
    return f"{msg}.{session._sign(msg)}"


def _deletion(response):
    """The session cookie's deletion header with its `expires=` date removed:
    Starlette stamps that date from the wall clock, so two answers given a
    second apart can differ in it."""
    raw = response.headers.get("set-cookie", "")
    return re.sub(r"expires=[^;]*;\s*", "", raw)


class SignedOutSessionStaysOut(unittest.TestCase):
    """W1-W8 and W10, against a real Postgres carrying every migration."""

    @classmethod
    def setUpClass(cls):
        import psycopg
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app = app
        cls.client = TestClient(app)
        cls.quiet = TestClient(app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'sr1-other-campus','Other Campus "
                "College',true) ON CONFLICT DO NOTHING", (T2,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        self.quiet.cookies.clear()
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"

    # ── helpers ─────────────────────────────────────────────────────────
    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        from packages.spine.api.session import SESSION_COOKIE
        token = self.client.cookies.get(SESSION_COOKIE)
        self.client.cookies.clear()
        return token, r.json()["operator_id"]

    def _as(self, client, token):
        from packages.spine.api.session import SESSION_COOKIE
        client.cookies.clear()
        if token is not None:
            client.cookies.set(SESSION_COOKIE, token)
        return client

    def _whoami(self, token, client=None):
        c = self._as(client or self.client, token)
        try:
            return c.get("/api/console/session/whoami")
        finally:
            c.cookies.clear()

    def _logout(self, token, client=None):
        c = self._as(client or self.client, token)
        try:
            return c.post("/api/console/session/logout")
        finally:
            c.cookies.clear()

    def _freeze(self, token, client=None, path=FREEZE):
        c = self._as(client or self.client, token)
        try:
            return c.post(path, json={"reason": "sr-1 witness drill"})
        finally:
            c.cookies.clear()

    def _episodes(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.send_freeze_episodes "
                        "WHERE tenant_id = %s", (db_util.TENANT,))
            return cur.fetchone()[0]

    def _rows(self, sid=None):
        with self.conn.cursor() as cur:
            if sid is None:
                cur.execute(f"SELECT count(*) FROM spine.{TABLE}")
            else:
                cur.execute(f"SELECT count(*) FROM spine.{TABLE} WHERE "
                            "tenant_id = %s AND session_id = %s",
                            (db_util.TENANT, sid))
            return cur.fetchone()[0]

    def _not_ascii(self, client, method, path):
        """`method path` whose one cookie is the session cookie `é.x`, sent as
        raw header bytes: its payload half (before the dot) is not ASCII."""
        client.cookies.clear()
        try:
            return client.request(method, path, headers={
                "cookie": b"spine_operator_session=" + b"\xc3\xa9.x"})
        finally:
            client.cookies.clear()

    def _absent_401(self):
        r = self._whoami(None)
        self.assertEqual(r.status_code, 401)
        return r.content

    def _counting(self):
        from packages.spine.api import session as session_mod
        real, calls = session_mod._conn, []

        def counting(*a, **kw):
            calls.append(1)
            return real(*a, **kw)
        return counting, calls

    def _table_away(self):
        with self.conn.cursor() as cur:
            cur.execute(f"ALTER TABLE spine.{TABLE} RENAME TO {TABLE}_away")

    def _table_back(self):
        with self.conn.cursor() as cur:
            cur.execute(f"ALTER TABLE IF EXISTS spine.{TABLE}_away "
                        f"RENAME TO {TABLE}")
            cur.execute("SELECT to_regclass(%s)", (f"spine.{TABLE}",))
            self.assertIsNotNone(cur.fetchone()[0],
                                 "the revocation table's name was not restored")

    # ── W1 ──────────────────────────────────────────────────────────────
    def test_a_token_copied_before_logout_never_acts_after_it(self):
        """W1. Sabotage S1 (the NOT EXISTS clause and its parameter dropped)
        turns the copy's whoami back to 200."""
        flat = self._absent_401()
        token, me = self._sign_in()
        copy = token
        r = self._logout(token)
        self.assertEqual((r.status_code, r.json()), (200, {"signed_out": True}))

        replay = self._whoami(copy)
        self.assertEqual((replay.status_code, replay.content), (401, flat),
                         "a token copied before logout still answers after it")
        before = self._episodes()
        act = self._freeze(copy)
        self.assertEqual((act.status_code, act.content), (401, flat))
        self.assertEqual(self._episodes(), before,
                         "a signed-out session's act wrote an episode")

        # The route is alive: a fresh sign-in's act does write.
        fresh, _ = self._sign_in()
        try:
            self.assertEqual(self._freeze(fresh).status_code, 200)
            self.assertEqual(self._episodes(), before + 1)
        finally:
            self.assertEqual(
                self._freeze(fresh, path=FREEZE + "/lift").status_code, 200)

        claims = _payload(copy)
        with self.conn.cursor() as cur:
            cur.execute("SELECT tenant_id, session_id, expires_at, "
                        "revoked_at, extract(epoch FROM expires_at) "
                        "FROM " f"spine.{TABLE} WHERE tenant_id = %s AND "
                        "session_id = %s", (db_util.TENANT, claims["sid"]))
            [row] = cur.fetchall()
        self.assertEqual(int(row[4]), claims["exp"],
                         "the row's expiry is not the token's own")
        self.assertNotIn(me, [str(v) for v in row[:4]],
                         "the revocation row names the operator")

    # ── W2 ──────────────────────────────────────────────────────────────
    def test_one_logout_ends_one_session_not_the_seat(self):
        """W2. Sabotage S2 (`AND r.session_id = %s` dropped) ends every
        session of the campus at the first logout."""
        a, _ = self._sign_in()
        b, _ = self._sign_in()
        self.assertNotEqual(_payload(a)["sid"], _payload(b)["sid"])
        self.assertEqual(self._logout(a).status_code, 200)
        self.assertEqual(self._whoami(a).status_code, 401)
        self.assertEqual(self._whoami(b).status_code, 200,
                         "signing out of one session ended another")

    # ── W3 ──────────────────────────────────────────────────────────────
    def test_a_guard_that_cannot_check_revocation_refuses_and_never_admits(self):
        """W3: with the revocation table unreadable the guard RAISES, so it
        fails closed (a 500 to a real caller) and never answers 200. S3 (catch
        psycopg.Error and re-read without the revocation clause) admits."""
        import psycopg
        token, _ = self._sign_in()
        before = self._episodes()
        self._table_away()
        try:
            with self.assertRaises(psycopg.Error):
                self._whoami(token)
            self.assertEqual(self._whoami(token, self.quiet).status_code, 500)
            self.assertEqual(self._freeze(token, self.quiet).status_code, 500)
            self.assertEqual(self._episodes(), before)
        finally:
            self._table_back()

    # ── W4 ──────────────────────────────────────────────────────────────
    def test_logout_never_opens_a_connection_for_another_campus_token(self):
        """W4 (a)+(b). Sabotage S5 (logout omits the `tid` comparison) opens
        a connection for the foreign token."""
        from unittest import mock

        from packages.spine.api import session as session_mod
        live, _ = self._sign_in()
        control = self._logout(live)
        foreign = session_mod.mint_token(str(uuid.uuid4()), T2)
        native = session_mod.mint_token(str(uuid.uuid4()), db_util.TENANT)
        total = self._rows()
        counting, calls = self._counting()
        with mock.patch.object(session_mod, "_conn", counting):
            r = self._logout(foreign)
            self.assertEqual((r.status_code, r.content, _deletion(r)),
                             (200, control.content, _deletion(control)))
            self.assertEqual(calls, [], "a foreign-campus token bought a "
                             "connection on logout")
            self.assertEqual(self._rows(), total)
            self.assertEqual(self._logout(native).status_code, 200)
            self.assertEqual(len(calls), 1, "the same-campus control did not "
                             "reach the database, so the leg above proves "
                             "nothing")
        self.assertEqual(self._rows(), total + 1, "the same-campus control "
                         "wrote no row, so the leg above proves nothing")

    def test_another_campus_revocation_never_ends_this_campus_session(self):
        """W4 (c). Sabotage S4 (`r.tenant_id = o.tenant_id` dropped) lets a
        row of campus T2 end a session of this campus."""
        token, _ = self._sign_in()
        with self.conn.cursor() as cur:
            cur.execute(f"INSERT INTO spine.{TABLE} (tenant_id, session_id, "
                        "expires_at) VALUES (%s, %s, now() + interval '1 hour')",
                        (T2, _payload(token)["sid"]))
        self.assertEqual(self._whoami(token).status_code, 200,
                         "another campus's revocation ended this session")

    # ── W5 ──────────────────────────────────────────────────────────────
    def test_a_token_without_a_well_formed_sid_is_refused_before_the_database(self):
        """W5, the deploy edge. Sabotage S6 (a missing `sid` let through)
        admits (a); S7 (the `sid` UUID parse deleted) reds or raises (b);
        S15 (the guard's canonical-form comparison replaced by a bare
        `uuid.UUID(sid)` parse) admits the upper-case spelling of a live
        session's `sid` (c). Logout writes no row for any of these shapes."""
        from unittest import mock

        from packages.spine.api import session as session_mod
        flat = self._absent_401()
        live, me = self._sign_in()
        control = self._logout(live)
        now = int(time.time())
        base = {"op": me, "tid": db_util.TENANT, "iat": now,
                "exp": now + 3600}
        fresh = str(uuid.uuid4())
        shapes = [base] + [dict(base, sid=s) for s in
                           ("not-a-uuid", 12345, None, fresh.upper(),
                            "urn:uuid:" + fresh, "{" + fresh + "}",
                            " " + fresh + " ")]
        total = self._rows()
        counting, calls = self._counting()
        with mock.patch.object(session_mod, "_conn", counting):
            for claims in shapes:
                r = self._whoami(_hand_built(claims))
                self.assertEqual((r.status_code, r.content), (401, flat),
                                 f"admitted or answered apart: {claims}")
                out = self._logout(_hand_built(claims))
                self.assertEqual(
                    (out.status_code, out.content, _deletion(out)),
                    (200, control.content, _deletion(control)),
                    f"logout told this shape apart: {claims}")
        self.assertEqual(calls, [], "a token with no canonical sid "
                         "reached the database")
        self.assertEqual(self._rows(), total)

    # ── W6 ──────────────────────────────────────────────────────────────
    def test_the_table_holds_no_person_and_is_forced_rls(self):
        """W6. Sabotage S8 (an `operator_id` column added) reds the columns
        leg. The insert-only refusals are `test_schema_immutability`'s."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT column_name FROM information_schema.columns "
                        "WHERE table_schema = 'spine' AND table_name = %s "
                        "ORDER BY ordinal_position", (TABLE,))
            self.assertEqual([r[0] for r in cur.fetchall()],
                             ["tenant_id", "session_id", "expires_at",
                              "revoked_at"])
            cur.execute(
                "SELECT a.attname FROM pg_index i JOIN pg_attribute a ON "
                "a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey) "
                "WHERE i.indrelid = %s::regclass AND i.indisprimary "
                "ORDER BY array_position(i.indkey::int2[], a.attnum)",
                (f"spine.{TABLE}",))
            self.assertEqual([r[0] for r in cur.fetchall()],
                             ["tenant_id", "session_id"])
            cur.execute("SELECT relrowsecurity, relforcerowsecurity FROM "
                        "pg_class WHERE oid = %s::regclass", (f"spine.{TABLE}",))
            self.assertEqual(cur.fetchone(), (True, True))
            cur.execute(
                "SELECT has_table_privilege('spine_app', %s, 'SELECT'), "
                "has_table_privilege('spine_app', %s, 'INSERT'), "
                "has_table_privilege('spine_app', %s, 'UPDATE'), "
                "has_table_privilege('spine_app', %s, 'DELETE')",
                (f"spine.{TABLE}",) * 4)
            self.assertEqual(cur.fetchone(), (True, True, True, False))

    # ── W7 ──────────────────────────────────────────────────────────────
    def test_logout_answers_every_cookie_alike_and_twice_is_one_row(self):
        """W7: logout is no oracle and is idempotent. Sabotage S10 (401 for
        an absent cookie) reds."""
        from packages.spine.api import session as session_mod
        valid, me = self._sign_in()
        expired = session_mod.mint_token(
            me, db_util.TENANT, now=int(time.time()) - 13 * 3600)
        msg, sig = valid.split(".")
        forged = f"{msg}.{'B' if sig[0] != 'B' else 'C'}{sig[1:]}"
        foreign = session_mod.mint_token(me, T2)
        now = int(time.time())
        no_sid = _hand_built({"op": me, "tid": db_util.TENANT, "iat": now,
                              "exp": now + 3600})
        answers = [self._logout(c) for c in
                   (valid, expired, forged, foreign, None, no_sid)]
        answers.append(self._not_ascii(self.client, "POST",
                                       "/api/console/session/logout"))
        self.assertEqual(
            {(r.status_code, r.content, _deletion(r)) for r in answers},
            {(200, answers[0].content, _deletion(answers[0]))},
            "logout told its cookies apart")
        self.assertEqual(answers[0].json(), {"signed_out": True})
        self.assertIn("Max-Age=0", answers[0].headers["set-cookie"])
        again = self._logout(valid)
        self.assertEqual((again.status_code, again.content, _deletion(again)),
                         (200, answers[0].content, _deletion(answers[0])))
        self.assertEqual(self._rows(_payload(valid)["sid"]), 1)

    # ── W8 ──────────────────────────────────────────────────────────────
    def test_a_sign_out_that_cannot_be_recorded_is_never_claimed(self):
        """W8: no row, no claim. Sabotage S11 (the insert wrapped in `except
        psycopg.Error: pass`) answers signed_out while the copy lives."""
        from packages.spine.api.session import SESSION_COOKIE
        token, _ = self._sign_in()
        self._table_away()
        try:
            r = self._logout(token, self.quiet)
            self.assertNotEqual(r.status_code, 200,
                                "a sign-out that wrote nothing claimed success")
            self.assertNotIn(SESSION_COOKIE, r.headers.get("set-cookie", ""),
                             "a failed sign-out deleted the browser's cookie")
        finally:
            self._table_back()
        self.assertEqual(self._whoami(token).status_code, 200)
        self.assertEqual(self._logout(token).status_code, 200)
        self.assertEqual(self._whoami(token).status_code, 401)

    # ── W10 ─────────────────────────────────────────────────────────────
    def test_a_cookie_that_is_not_ascii_signs_out_and_never_raises(self):
        """W10: a session cookie whose payload half is not ASCII gets from
        logout the answer a successful write gets, writes no row and opens no
        connection; the guard answers the flat 401; and both
        `_verify_token` and `_read_flow` return None. Sabotage S13 (the
        payload-half refusal in `_verify_token` removed) raises
        UnicodeEncodeError out of `_sign`, a 500 from both routes."""
        from unittest import mock

        from packages.spine.api import session as session_mod
        flat = self._absent_401()
        valid, _ = self._sign_in()
        control = self._logout(valid)
        total = self._rows()
        counting, calls = self._counting()
        with mock.patch.object(session_mod, "_conn", counting):
            with self.subTest("logout"):
                r = self._not_ascii(self.quiet, "POST",
                                    "/api/console/session/logout")
                self.assertEqual(
                    (r.status_code, r.content, _deletion(r)),
                    (200, control.content, _deletion(control)),
                    "a cookie that is not ASCII broke logout")
            with self.subTest("guard"):
                g = self._not_ascii(self.quiet, "GET",
                                    "/api/console/session/whoami")
                self.assertEqual((g.status_code, g.content), (401, flat),
                                 "a cookie that is not ASCII broke the guard")
        self.assertEqual(calls, [], "a cookie that is not ASCII bought a "
                         "connection")
        self.assertEqual(self._rows(), total)
        with self.subTest("functions"):
            self.assertIsNone(session_mod._verify_token("\u00e9.x"))
            self.assertIsNone(session_mod._read_flow("\u00e9.x"))


# ── W9 — the static acceptance ──────────────────────────────────────────
def _scan(sources):
    """`{relpath: source}` → the (file, enclosing function) of every `"sid"`
    dict key, every non-docstring string naming the table, every call of
    `mint_token` and every call of `_set_session_cookie`."""
    found = {"sid": set(), "table": set(), "mint": set(), "cookie": set()}
    for rel, text in sources.items():
        tree = ast.parse(text)
        docs = set()
        for node in ast.walk(tree):
            if (isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef,
                                  ast.AsyncFunctionDef)) and node.body
                    and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)):
                docs.add(id(node.body[0].value))

        def visit(node, fn):
            for child in ast.iter_child_nodes(node):
                here = (child.name if isinstance(
                    child, (ast.FunctionDef, ast.AsyncFunctionDef)) else fn)
                if isinstance(child, ast.Dict) and any(
                        isinstance(k, ast.Constant) and k.value == "sid"
                        for k in child.keys):
                    found["sid"].add((rel, here))
                if (isinstance(child, ast.Constant)
                        and isinstance(child.value, str)
                        and TABLE in child.value and id(child) not in docs):
                    found["table"].add((rel, here))
                if isinstance(child, ast.Call):
                    name = (getattr(child.func, "id", None)
                            or getattr(child.func, "attr", None))
                    if name == "mint_token":
                        found["mint"].add((rel, here))
                    if name == "_set_session_cookie":
                        found["cookie"].add((rel, here))
                visit(child, here)
        visit(tree, None)
    return found


def _production():
    out = {}
    for f in sorted((REPO / "packages" / "spine").rglob("*.py")):
        rel = f.relative_to(REPO).as_posix()
        if "/tests/" not in rel:
            out[rel] = f.read_text(encoding="utf-8")
    return out


class TheRevocationTableHasOneWriterAndOneReader(unittest.TestCase):
    """W9: one writer and one reader. S12 (a second reader in `whoami`) reds."""

    def test_one_writer_one_reader_and_the_guard_keeps_its_one_input(self):
        from packages.spine.api import session
        params = inspect.signature(session.require_operator).parameters
        self.assertEqual(list(params), ["session"])
        default = params["session"].default
        self.assertEqual(type(default).__name__, "Cookie")
        self.assertEqual(default.alias, session.SESSION_COOKIE)
        self.assertNotIn(TABLE, session._SEAT_SELECT)
        found = _scan(_production())
        self.assertEqual(found["sid"], {(SESSION_PY, "mint_token")})
        self.assertEqual(found["table"], {(SESSION_PY, "_resolve_operator"),
                                          (SESSION_PY, "logout")})
        self.assertEqual(found["mint"], {(SESSION_PY, "_set_session_cookie")})
        self.assertLessEqual({(SESSION_PY, "login"),
                              (SESSION_PY, "oidc_callback")}, found["cookie"])

    def test_each_scan_flags_a_planted_violation(self):
        planted = {"planted.py": (
            "def elsewhere():\n"
            "    \"\"\"spine.operator_session_revocations, in prose.\"\"\"\n"
            "    claims = {\"sid\": \"x\"}\n"
            "    q = \"SELECT 1 FROM spine.operator_session_revocations\"\n"
            "    mint_token(\"a\", \"b\")\n"
            "    _set_session_cookie(None, None, None, None)\n")}
        found = _scan(planted)
        spot = {("planted.py", "elsewhere")}
        self.assertEqual(found, {"sid": spot, "table": spot, "mint": spot,
                                 "cookie": spot})


if __name__ == "__main__":
    unittest.main()
