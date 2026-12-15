"""Issue #602, first slice: signing out ends that session on the server.

Before this slice `POST /api/console/session/logout` deleted the browser's
copy of the cookie and nothing else, so a copy of the token taken before
sign-out (another tab, another program, anyone who copied it) kept reading
the queue, members' own words among it, as the seat that signed out, until
its twelve hours ran out. Each token now carries a signed session id
(`sid`); logout records that id's end in `spine.operator_session_ends`
before it answers, and the guard refuses a token whose id has ended.

Every leg is driven through the public entry: the real sign-in, the real
sign-out and the console's own routes, with seats of two fictional campuses
signed in through `POST /api/console/session/login`. The ways it can fail,
each with the test that names it:

  S1  a copied token outlives sign-out (the defect);
  S2  one seat's sign-out ends another seat's session;
  S3  her other session is ended by mistake;
  S4  a repeated sign-out errors or records twice;
  S5  someone else ends her session (no cookie, a forged signature, a token
      signed for another campus);
  S6  she is told she is out when the end was not recorded;
  S7a two sign-outs of one session at once;
  S7b the end lives only in the process, so a restart or a second worker
      serves the token again;
  S8  signing out an expired token errors, or writes a row;
  S9  a token from before this change can never be ended; a malformed
      session id answers 500;
  S10 coming back after sign-out fails, or revives the old copy;
  S11 the application's own role cannot read or write the table;
  S12 an ended session is revived by rewriting or removing its row;
  S14 an end recorded under another campus ends a session here, or keeps
      this campus's own end from being recorded.

(S13, the four public sign-in doors, is `test_console_route_guard.py`,
run unedited.)

No test reads the wall clock: an expired token is minted at the epoch
through `mint_token(now=0)`, and a forged payload borrows the `iat` and
`exp` of a token the product minted. The race in S7a is held open by a
transaction this module owns, and waited on against a deadline by asking
the database who is blocked, never by sleeping.
"""
import json
import os
import pathlib
import re
import sys
import threading
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.session import (  # noqa: E402
    SESSION_COOKIE, _unwitnessed, _b64d, _b64e, _sign, mint_token,
    router as _session_router)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_console_route_guard import (  # noqa: E402
    _is_gated, _resolved)

TENANT = "00000000-0000-4000-8000-000000000602"
RIVAL = "00000000-0000-4000-8000-000000000603"
PW = "fictional-session-ends-password"
DESK_A, DESK_B, RIVAL_DESK = "ends-desk-a", "ends-desk-b", "ends-rival-desk"
#: One fictional id for every path parameter of every gated route.
SOME_ID = "00000000-0000-4000-8000-0000000006ff"
THROWN_FOR = "drill: a fictional campus holds every send after re-entry"

#: The seam's one refusal, as the wire carries it.
REFUSED = {"detail": _unwitnessed().detail}
WHOAMI = "/api/console/session/whoami"
QUEUE = "/api/console/queue"
LOGOUT = "/api/console/session/logout"
LOGIN = "/api/console/session/login"
ENDS = "spine.operator_session_ends"


def _payload(token):
    return json.loads(_b64d(token.split(".")[0]))


def _signed(payload):
    """A token over `payload`, signed by the product's own signer — the
    shape `mint_token` writes, never a second encoder."""
    msg = _b64e(json.dumps(payload, separators=(",", ":"),
                           sort_keys=True).encode("utf-8"))
    return f"{msg}.{_sign(msg)}"


def _gated_console_routes():
    """`(VERB, path)` for every route under the console prefix that the
    LIVE route table lists behind `require_operator`, HEAD and OPTIONS
    excluded — derived through the route guard's own walk, never typed."""
    prefix = _session_router.prefix
    rows, _unknown = _resolved()
    out = []
    for key, dep, _shape in rows:
        verb, path = key.split(" ", 1)
        if verb in ("HEAD", "OPTIONS") or not path.startswith(prefix + "/"):
            continue
        if _is_gated(dep):
            out.append((verb, path))
    return sorted(set(out))


class SigningOutEndsTheSession(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._env = {k: os.environ.get(k) for k in (
            "SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")}
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "fictional-session-ends-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.seat = {}
        with cls.conn.cursor() as cur:
            for t, slug in ((TENANT, "ends-campus"), (RIVAL, "ends-rival")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s,%s,%s,true)",
                    (t, slug, f"{slug} College (synthetic)"))
            for t, handle in ((TENANT, DESK_A), (TENANT, DESK_B),
                              (RIVAL, RIVAL_DESK)):
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (t,))
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf'))) RETURNING operator_id::text",
                    (t, handle, handle.replace("-", " ").title(), PW))
                cls.seat[handle] = cur.fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.TestClient, cls.app = TestClient, app
        # A 500 is an answer the legs below assert against, not an error
        # the client raises into the test.
        cls.client = TestClient(app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        for k, v in cls._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()

    # ── the public entry ────────────────────────────────────────────────
    def _sign_in(self, handle):
        """A real sign-in; the session token the browser was handed."""
        self.client.cookies.clear()
        r = self.client.post(LOGIN, json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        token = r.cookies[SESSION_COOKIE]
        self.client.cookies.clear()
        return token

    def _as(self, token, verb, path, **kw):
        """One request carrying exactly `token` (or no cookie at all)."""
        self.client.cookies.clear()
        headers = ({} if token is None
                   else {"cookie": f"{SESSION_COOKIE}={token}"})
        try:
            return self.client.request(verb, path, headers=headers, **kw)
        finally:
            self.client.cookies.clear()

    def _logout(self, token):
        return self._as(token, "POST", LOGOUT)

    def _refused(self, r, why):
        self.assertEqual((r.status_code, r.json()), (401, REFUSED), why)

    def _clears_the_cookie(self, r):
        set_cookie = [v for k, v in r.headers.multi_items()
                      if k.lower() == "set-cookie"
                      and v.startswith(SESSION_COOKIE + "=")]
        return any("max-age=0" in v.lower() for v in set_cookie)

    # ── the record, read as the owner ───────────────────────────────────
    def _count(self, sid):
        return self.conn.execute(
            f"SELECT count(*) FROM {ENDS} WHERE session_id = %s",
            (sid,)).fetchone()[0]

    def _total(self):
        return self.conn.execute(f"SELECT count(*) FROM {ENDS}").fetchone()[0]

    # ── S1 ──────────────────────────────────────────────────────────────
    def test_S1_a_copied_token_is_refused_by_every_gated_route_after_sign_out(self):  # noqa: E501
        routes = _gated_console_routes()
        self.assertIn(("GET", WHOAMI), routes)
        self.assertGreater(len({verb for verb, _ in routes}), 1,
                           "the derived route set names one verb only")
        copied = self._sign_in(DESK_A)
        self.assertEqual(self._as(copied, "GET", WHOAMI).status_code, 200,
                         "fixture: the session never worked")
        out = self._logout(copied)
        self.assertEqual((out.status_code, out.json()),
                         (200, {"signed_out": True}), out.text)
        self._refused(self._as(copied, "GET", WHOAMI),
                      "a token copied before sign-out still reads whoami")
        for verb, path in routes:
            filled = re.sub(r"\{[^}]+\}", SOME_ID, path)
            with self.subTest(route=f"{verb} {path}"):
                kw = {} if verb == "GET" else {"json": {}}
                self._refused(self._as(copied, verb, filled, **kw),
                              f"{verb} {path} served a signed-out token")

    # ── S2 ──────────────────────────────────────────────────────────────
    def test_S2_her_sign_out_leaves_another_seat_signed_in(self):
        a, b = self._sign_in(DESK_A), self._sign_in(DESK_B)
        self.assertEqual(self._logout(a).status_code, 200)
        self.assertEqual(self._as(b, "GET", QUEUE).status_code, 200,
                         "her sign-out ended another seat's session")
        me = self._as(b, "GET", WHOAMI)
        self.assertEqual((me.status_code, me.json().get("handle")),
                         (200, DESK_B), me.text)
        self._refused(self._as(a, "GET", WHOAMI), "fixture: she is still in")

    # ── S3 ──────────────────────────────────────────────────────────────
    def test_S3_her_sign_out_on_one_client_leaves_her_other_session(self):
        first, second = self._sign_in(DESK_A), self._sign_in(DESK_A)
        self.assertEqual(self._logout(first).status_code, 200)
        me = self._as(second, "GET", WHOAMI)
        self.assertEqual((me.status_code, me.json().get("handle")),
                         (200, DESK_A),
                         "signing out on one client ended her other session")
        self._refused(self._as(first, "GET", WHOAMI),
                      "fixture: the first session is still in")

    # ── S4 ──────────────────────────────────────────────────────────────
    def test_S4_a_repeated_sign_out_answers_200_and_records_one_end(self):
        token = self._sign_in(DESK_A)
        claims = _payload(token)
        for attempt in ("first", "second"):
            with self.subTest(sign_out=attempt):
                r = self._logout(token)
                self.assertEqual((r.status_code, r.json()),
                                 (200, {"signed_out": True}), r.text)
        self._refused(self._as(token, "GET", WHOAMI),
                      "a twice signed-out token still reads")
        self.assertEqual(self._count(claims["sid"]), 1)
        self.assertEqual(self.conn.execute(
            f"SELECT tenant_id::text, valid_until = to_timestamp(%s) "
            f"FROM {ENDS} WHERE session_id = %s",
            (claims["exp"], claims["sid"])).fetchone(), (TENANT, True),
            "the end is not recorded under this campus with the token's "
            "own expiry")

    # ── S5 ──────────────────────────────────────────────────────────────
    def test_S5_no_one_else_ends_her_session(self):
        token = self._sign_in(DESK_A)
        claims = _payload(token)
        msg, sig = token.split(".")
        other_campus = dict(claims, tid=RIVAL)
        callers = {
            "no cookie": None,
            "her payload under an altered signature":
                f"{msg}.{sig[:-1]}{'A' if sig[-1] != 'A' else 'B'}",
            "her session id in a token signed for another campus":
                _signed(other_campus),
        }
        before = self._total()
        for who, cookie in callers.items():
            with self.subTest(caller=who):
                r = self._logout(cookie)
                self.assertEqual((r.status_code, r.json()),
                                 (200, {"signed_out": True}), r.text)
                self.assertEqual(self._count(claims["sid"]), 0,
                                 f"{who} recorded the end of her session")
                self.assertEqual(self._as(token, "GET", QUEUE).status_code,
                                 200, f"{who} ended her session")
        self.assertEqual(self._total(), before, "a refused sign-out wrote")

    # ── S6 ──────────────────────────────────────────────────────────────
    def test_S6_an_end_that_cannot_be_recorded_is_not_told_as_signed_out(self):  # noqa: E501
        token = self._sign_in(DESK_A)
        self.conn.execute(
            "CREATE FUNCTION public.s6_the_end_cannot_be_written() "
            "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION "
            "'s6: the end cannot be written'; END $$")
        self.addCleanup(self.conn.execute,
                        "DROP FUNCTION public.s6_the_end_cannot_be_written()")
        self.conn.execute(
            f"CREATE TRIGGER s6_the_end_cannot_be_written BEFORE INSERT ON "
            f"{ENDS} FOR EACH ROW EXECUTE FUNCTION "
            f"public.s6_the_end_cannot_be_written()")
        self.addCleanup(self.conn.execute,
                        f"DROP TRIGGER s6_the_end_cannot_be_written ON {ENDS}")
        r = self._logout(token)
        self.assertNotEqual(r.status_code, 200, r.text)
        self.assertNotIn("signed_out", r.text)
        self.assertFalse(self._clears_the_cookie(r),
                         "an unrecorded sign-out deleted the browser's cookie")
        self.assertEqual(self._as(token, "GET", WHOAMI).status_code, 200,
                         "a sign-out that recorded nothing ended the session")

    # ── S7 ──────────────────────────────────────────────────────────────
    def test_S7a_two_sign_outs_of_one_session_at_once_answer_200_once_recorded(self):  # noqa: E501
        token = self._sign_in(DESK_A)
        sid = _payload(token)["sid"]
        holder = psycopg.connect(db_util.DSN)            # not autocommit
        self.addCleanup(holder.close)
        watch = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(watch.close)
        holder.execute("SELECT set_config('app.tenant_id',%s,false)",
                       (TENANT,))
        holder.execute(
            f"INSERT INTO {ENDS} (session_id, tenant_id, valid_until) "
            f"VALUES (%s, %s, to_timestamp(%s))",
            (sid, TENANT, _payload(token)["exp"]))
        held_by = holder.info.backend_pid
        result = {}
        client = self.TestClient(self.app, raise_server_exceptions=False)
        self.addCleanup(client.close)

        def sign_out():
            try:
                result["r"] = client.post(
                    LOGOUT, headers={"cookie": f"{SESSION_COOKIE}={token}"})
            except BaseException as exc:  # noqa: BLE001 — asserted below
                result["error"] = exc
        t = threading.Thread(target=sign_out)
        t.start()
        waiting, deadline = None, time.monotonic() + 20
        while waiting is None and t.is_alive() and time.monotonic() < deadline:
            row = watch.execute(
                "SELECT pid, query FROM pg_stat_activity "
                "WHERE %s = ANY(pg_blocking_pids(pid))", (held_by,)).fetchone()
            if row is not None:
                waiting = row
        try:
            self.assertIsNotNone(
                waiting, "the sign-out never waited on the held end: "
                f"it answered {result.get('r') and result['r'].status_code} "
                "without writing it")
            self.assertIn("operator_session_ends", waiting[1])
        finally:
            holder.commit()
            t.join(30)
        self.assertFalse(t.is_alive(), "the sign-out never finished")
        self.assertNotIn("error", result)
        r = result["r"]
        self.assertEqual((r.status_code, r.json()),
                         (200, {"signed_out": True}), r.text)
        self.assertEqual(self._count(sid), 1)
        self._refused(self._as(token, "GET", WHOAMI), "the session is open")

    def test_S7b_the_database_is_the_authority_on_an_ended_session(self):
        token = self._sign_in(DESK_A)
        claims = _payload(token)
        writer = psycopg.connect(db_util.DSN)            # not autocommit
        self.addCleanup(writer.close)
        writer.execute("SELECT set_config('app.tenant_id',%s,false)",
                       (TENANT,))
        writer.execute(
            f"INSERT INTO {ENDS} (session_id, tenant_id, valid_until) "
            f"VALUES (%s, %s, to_timestamp(%s))",
            (claims["sid"], TENANT, claims["exp"]))
        self.assertEqual(self._as(token, "GET", WHOAMI).status_code, 200,
                         "an end nobody committed refused the session")
        writer.commit()
        self._refused(self._as(token, "GET", WHOAMI),
                      "an end committed by another connection, never by "
                      "this process, did not refuse the session")

    # ── S8 ──────────────────────────────────────────────────────────────
    def test_S8_signing_out_an_expired_token_clears_it_and_writes_nothing(self):  # noqa: E501
        expired = mint_token(self.seat[DESK_A], TENANT, now=0)
        before = self._total()
        r = self._logout(expired)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"signed_out": True}), r.text)
        self.assertTrue(self._clears_the_cookie(r), r.headers)
        self.assertEqual(self._count(_payload(expired)["sid"]), 0)
        self.assertEqual(self._total(), before)

    # ── S9 ──────────────────────────────────────────────────────────────
    def test_S9_a_token_without_a_well_formed_session_id_is_refused(self):
        live = _payload(self._sign_in(DESK_A))
        base = {k: live[k] for k in ("op", "tid", "iat", "exp")}
        self.assertGreater(base["exp"], base["iat"])
        tokens = {
            "minted before this change (no sid)": _signed(base),
            "a sid that is not a UUID": _signed(dict(base, sid="not-a-uuid")),
            "a sid that is a number": _signed(dict(base, sid=123)),
        }
        for why, token in tokens.items():
            for path in (WHOAMI, QUEUE):
                with self.subTest(token=why, read=path):
                    self._refused(self._as(token, "GET", path),
                                  f"{path} served a token {why}")

    # ── S10 ─────────────────────────────────────────────────────────────
    def test_S10_signing_in_again_is_served_and_the_old_copy_stays_refused(self):  # noqa: E501
        old = self._sign_in(DESK_A)
        self.assertEqual(self._logout(old).status_code, 200)
        self.client.cookies.clear()
        again = self.client.post(LOGIN, json={"handle": DESK_A,
                                              "password": PW})
        self.assertEqual(again.status_code, 200, again.text)
        self.assertEqual(self.client.get(QUEUE).status_code, 200,
                         "signing in again after sign-out is not served")
        act = self.client.post("/api/console/send-posture/freeze",
                               json={"reason": THROWN_FOR})
        self.assertEqual(act.status_code, 200, act.text)
        self.client.cookies.clear()
        self._refused(self._as(old, "GET", QUEUE),
                      "signing in again revived the signed-out copy")
        self.assertNotEqual(_payload(again.cookies[SESSION_COOKIE])["sid"],
                            _payload(old)["sid"])

    # ── S11 ─────────────────────────────────────────────────────────────
    def _as_the_app(self):
        """The application's own role, a real login on this test database
        only (`test_appeal_clock.py`'s `_app_login`), taken away again when
        the test ends; the app reaches the database through it."""
        self.conn.execute(
            "ALTER ROLE spine_app LOGIN PASSWORD 'session-ends-test'")
        self.addCleanup(self.conn.execute,
                        "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        dsn = (f"postgresql://spine_app:session-ends-test@127.0.0.1:"
               f"{db_util.PORT}/postgres")
        with psycopg.connect(dsn, autocommit=True) as app:
            self.assertEqual(app.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user").fetchone(),
                ("spine_app", False, False), "fixture: not the app's role")
        os.environ["SPINE_DATABASE_URL"] = dsn
        self.addCleanup(os.environ.__setitem__, "SPINE_DATABASE_URL",
                        db_util.DSN)
        return dsn

    def test_S11_the_applications_own_role_records_and_reads_the_end(self):
        self._as_the_app()
        token = self._sign_in(DESK_A)
        # The open session's control is whoami: the queue's own read cannot
        # be served under this role on main at all (`console/queue.py`: the
        # role cannot assume `spine_console_reader`, Q-12), so its leg below
        # is the refusal only, which the guard gives before that read.
        self.assertEqual(self._as(token, "GET", WHOAMI).status_code, 200,
                         "fixture: the app's role cannot read an open session")
        for attempt in ("first", "second"):
            with self.subTest(sign_out=attempt):
                r = self._logout(token)
                self.assertEqual((r.status_code, r.json()),
                                 (200, {"signed_out": True}), r.text)
        for path in (WHOAMI, QUEUE):
            with self.subTest(read=path):
                self._refused(self._as(token, "GET", path),
                              f"{path} served a signed-out token under the "
                              "application's own role")
        self.assertEqual(self._count(_payload(token)["sid"]), 1)

    # ── S12 ─────────────────────────────────────────────────────────────
    _GUARD = "an ended session stays ended"

    def _ended(self):
        token = self._sign_in(DESK_A)
        self.assertEqual(self._logout(token).status_code, 200)
        return _payload(token)["sid"]

    def test_S12_an_ended_row_is_never_rewritten_or_removed(self):
        sid = self._ended()
        attempts = {
            "re-keyed": (f"UPDATE {ENDS} SET session_id = %s "
                         f"WHERE session_id = %s", (str(uuid.uuid4()), sid)),
            "re-dated": (f"UPDATE {ENDS} SET valid_until = valid_until "
                         f"- interval '1 day' WHERE session_id = %s", (sid,)),
            "deleted": (f"DELETE FROM {ENDS} WHERE session_id = %s", (sid,)),
            "truncated": (f"TRUNCATE {ENDS}", ()),
        }
        for what, (sql, args) in attempts.items():
            with self.subTest(owner=what):
                with self.assertRaises(psycopg.errors.CheckViolation) as cm:
                    self.conn.execute(sql, args)
                self.assertIn(self._GUARD, str(cm.exception))
        dsn = self._as_the_app()
        with psycopg.connect(dsn, autocommit=True) as app:
            app.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            self.assertEqual(app.execute(
                f"SELECT count(*) FROM {ENDS} WHERE session_id = %s",
                (sid,)).fetchone()[0], 1, "fixture: the app cannot see it")
            for what, (sql, args) in attempts.items():
                with self.subTest(application=what):
                    with self.assertRaises(psycopg.Error):
                        app.execute(sql, args)
        self.assertEqual(self._count(sid), 1, "the ended row moved")

    # ── S14 ─────────────────────────────────────────────────────────────
    def test_S14_an_end_recorded_under_another_campus_ends_nothing_here(self):  # noqa: E501
        token = self._sign_in(DESK_B)
        claims = _payload(token)
        self.conn.execute(
            f"INSERT INTO {ENDS} (session_id, tenant_id, valid_until) "
            f"VALUES (%s, %s, to_timestamp(%s))",
            (claims["sid"], RIVAL, claims["exp"]))
        self.assertEqual(self._as(token, "GET", WHOAMI).status_code, 200,
                         "another campus's record ended a session here")
        # ... and does not stand in for this campus's own end: her sign-out
        # still records it here (the key is the campus and the session).
        r = self._logout(token)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"signed_out": True}), r.text)
        self._refused(self._as(token, "GET", WHOAMI),
                      "another campus's record of the same session id kept "
                      "this campus's sign-out from being recorded")
        self.assertEqual(self.conn.execute(
            f"SELECT tenant_id::text FROM {ENDS} WHERE session_id = %s "
            f"ORDER BY 1", (claims["sid"],)).fetchall(),
            sorted([(TENANT,), (RIVAL,)]))


if __name__ == "__main__":
    unittest.main()
