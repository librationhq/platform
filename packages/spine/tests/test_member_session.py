# MD-4 · THE MEMBER SESSION AND HER OWN RECORD. RED-FIRST (maker 6660,
# stream C). Each witness is named for the failure it refuses:
#
#   W1 F13 no cookie verifies as another     (S1 drop the domain prefix)
#   W2 the token's validity                  (S2 skip exp; S3 skip t)
#   W3 a token for another campus            (S4 skip the tid compare)
#   W4 A21 at the mint                       (S5 mint on a stale pass)
#   W5 F12 every view is sealed              (S6 no seal; S7 no scope)
#   W6 F14 one placeholder, whatever         (S8 render a count)
#   W7 F08 level code shows no sensitive     (S9 drop the is_sensitive filter)
#   W8 F11 departed at code sees nothing     (S10 departed as current)
#   W9 L-3 a campus that is not fictional    (S11 drop _door)
#   W10 the first statement; the framework  (S12 lifecycle before the flag)
#   W11 require_member takes no body         (S13 a member_ref parameter)
#   W12 F16 at its widest                    (S14, S15 in app.py)
#   W13 F18 nothing names her in a log       (S16 log the member_ref)
#   W14 the cookie's attributes              (S17 samesite lax)
#   W15 sign-out                             (S18 delete at path /)
#   W16 L-10 every failure, the one refusal  (S19 a failure as a page)
#   W17 the documented flow                  (S5 and S6 again)
#   W18 V04's recycled-handle leg            (S9 again)
#
# This suite connects as `postgres`, which bypasses RLS. psycopg, fastapi
# and the doors are imported inside the classes that need them.
import ast
import inspect
import itertools
import json
import logging
import os
import pathlib
import re
import sys
import time
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

SRC = "203.0.113.20"
T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000000002"
# fictional numbers only: 555-01xx (`packages/spine/pii.py:5`)
_NUMBERS = (f"+1{area}55501{n:02d}" for area, n in itertools.product(
    ("212", "313", "414", "515", "616", "717", "818"), range(100)))


class TheTokenItself(unittest.TestCase):
    """W2 at unit level, W1's static half, W11's signature, W12's static."""

    @classmethod
    def setUpClass(cls):
        global member_session, session
        from packages.spine.api import member_session, session

    def _forge(self, payload, signer=None):
        msg = session._b64e(json.dumps(payload, separators=(",", ":"),
                                       sort_keys=True).encode("utf-8"))
        return f"{msg}.{(signer or member_session._sig)(msg)}"

    def _good(self, now=1_000_000):
        return {"t": "member", "tid": T1, "m": "mem-a", "lvl": "code",
                "via": ["code"], "sim": False, "iat": now,
                "exp": now + int(member_session.TTL.total_seconds())}

    def test_W2_an_expired_tampered_or_misshapen_token_verifies_as_NOTHING(
            self):
        now = 1_000_000
        tok = member_session.mint("mem-a", T1, "code", ["code"], False,
                                  now=now)
        self.assertEqual(member_session.verify(tok, now=now)["m"], "mem-a")
        msg, sig = tok.split(".")
        exp = now + int(member_session.TTL.total_seconds())
        other = self._forge({**self._good(), "m": "mem-b"}).split(".")[0]
        cases = {
            "exp == now": (tok, exp),
            "exp < now": (tok, exp + 1),
            "tampered msg": (f"{other}.{sig}", now),
            "tampered sig": (f"{msg}.{sig[:-2]}AA", now),
            "three parts": (f"{tok}.x", now),
            "not base64": (f"!!!.{member_session._sig('!!!')}", now),
            "a JSON list": (self._forge([1, 2]), now),
            "wrong t": (self._forge({**self._good(), "t": "flow"}), now),
            "unknown level": (self._forge({**self._good(), "lvl": "sso"}),
                              now),
            "unknown factor": (self._forge({**self._good(),
                                            "via": ["sso"]}), now),
            "an op key": (self._forge({**self._good(), "op": "x"}), now),
            "a missing key": (self._forge({k: v for k, v in
                                           self._good().items()
                                           if k != "sim"}), now),
            "a string sim": (self._forge({**self._good(), "sim": "no"}), now),
            "a string exp": (self._forge({**self._good(),
                                          "exp": str(exp)}), now),
        }
        for name, (raw, at) in cases.items():
            with self.subTest(name):
                self.assertIsNone(member_session.verify(raw, now=at))
        for level, via in (("sso", ["code"]), ("code", ["sso"])):
            with self.subTest(mint=(level, via)):
                with self.assertRaises(ValueError):
                    member_session.mint("mem-a", T1, level, via, False)

    def test_W2_the_payload_carries_NO_op_key(self):
        tok = member_session.mint("mem-a", T1, "code", ["code"], False)
        payload = json.loads(session._b64d(tok.split(".")[0]))
        self.assertEqual(sorted(payload), ["exp", "iat", "lvl", "m", "sim",
                                           "t", "tid", "via"])

    def test_W1_F13_the_operator_signer_and_the_member_signer_never_cross(
            self):
        forged = self._forge(self._good(now=int(time.time())), session._sign)
        with self.subTest("(a) the operator key signs a member payload"):
            self.assertIsNone(member_session.verify(forged))
        tok = member_session.mint("mem-a", T1, "code", ["code"], False)
        with self.subTest("(d) _read_flow"):
            self.assertIsNone(session._read_flow(tok))
        with self.subTest("(e) _verify_token"):
            self.assertIsNone(session._verify_token(tok))

    def test_W11_require_member_takes_ONE_parameter_the_cookie(self):
        params = inspect.signature(member_session.require_member).parameters
        self.assertEqual(list(params), ["member"])
        self.assertEqual(params["member"].default.alias,
                         "spine_member_session")

    def test_W12_app_py_names_member_record_only_in_its_include(self):
        src = (REPO / "packages/spine/api/app.py").read_text("utf-8")
        lines = set()
        for n in ast.walk(ast.parse(src)):
            names = []
            if isinstance(n, ast.ImportFrom):
                names = [n.module or ""] + [a.name for a in n.names]
            elif isinstance(n, ast.Import):
                names = [a.name for a in n.names]
            elif isinstance(n, ast.Name):
                names = [n.id]
            elif isinstance(n, ast.Attribute):
                names = [n.attr]
            self.assertFalse([x for x in names if "member_session" in x])
            if [x for x in names if "member_record" in x]:
                lines.add(n.lineno)
        at = src.splitlines().index(
            "app.include_router(member_code_router)") + 1
        self.assertEqual(lines, {at + 1, at + 2})


class MemberSessionOnPostgres(unittest.TestCase):
    """W1, W3-W18 on the worker's own Postgres and the app."""

    @classmethod
    def setUpClass(cls):
        global psycopg, member_code, member_door, member_record
        global member_session, session, fake_wire
        import psycopg
        from fastapi.testclient import TestClient
        from packages.spine.api import (member_code, member_door,
                                        member_record, member_session,
                                        session)
        from packages.spine.api import app as api
        from packages.spine.notify import fake_wire
        from packages.spine.tests import db_util
        cls.db_util, cls.api, cls.TC = db_util, api, TestClient
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'cedar-hollow', 'Cedar Hollow College', true) "
                        "ON CONFLICT DO NOTHING", (T2,))
        cls.client = TestClient(api.app, client=(SRC, 50000))

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.conn.close()
        cls.db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()

    # ── fixtures ────────────────────────────────────────────────────────
    def _member(self, bound=timedelta(days=60), life="current", items=0):
        endpoint, ref = next(_NUMBERS), f"mem-{uuid.uuid4().hex[:8]}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s, %s, 'sms', %s, "
                        "'sis.contacts', now() - %s, now() - %s)",
                        (T1, ref, endpoint, bound, bound))
            now = datetime.now(timezone.utc)
            spans = {"current": [(now - timedelta(days=30), None)],
                     "departed": [(now - timedelta(days=90),
                                   now - timedelta(days=1))],
                     None: []}[life]
            for start, end in spans:
                cur.execute("INSERT INTO spine.memberships (tenant_id, "
                            "member_ref, entity_ref, relation, valid_from, "
                            "valid_to, source, as_of) VALUES (%s, %s, %s, "
                            "'registration', %s, %s, 'sis.registrar', "
                            "now())", (T1, ref, f"course-{ref}", start, end))
        if items:
            self._items(ref, endpoint)
        return ref, endpoint

    def _items(self, ref, endpoint, dependency=True):
        """Two deliveries and (unless told not) one declared dependency:
        each item is sensitive at this head."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T1,))
            card = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx, status) VALUES (%s, %s, 0, "
                        "'unserved')", (T1, card))
            cur.execute("INSERT INTO spine.notices (tenant_id, card_id, "
                        "audience_idx, state, owner_ref, expiry) VALUES "
                        "(%s, %s, 0, 'draft', 'fictional-ops', now() + "
                        "interval '1 day') RETURNING notice_id", (T1, card))
            notice = cur.fetchone()[0]
            for channel, to in (("sms", endpoint),
                                ("email", f"{ref}@example.edu")):
                cur.execute("INSERT INTO spine.delivery_projections "
                            "(tenant_id, notice_id, recipient_ref, channel, "
                            "endpoint, state) VALUES (%s, %s, %s, %s, %s, "
                            "'queued')", (T1, notice, ref, channel, to))
            if dependency:
                cur.execute("INSERT INTO spine.declared_dependencies "
                            "(tenant_id, member_ref, target_ref, relation, "
                            "target_kind) VALUES (%s, %s, 'lift-north', "
                            "'depends_on', 'asset')", (T1, ref))

    def _text(self, endpoint):
        # every word new: the damper queues a third near-duplicate
        words = " ".join(uuid.uuid4().hex[i:i + 4] for i in range(0, 32, 4))
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": endpoint, "body": words})
        self.assertEqual(r.status_code, 200, r.text)
        # aged by five minutes: it stays fresh, and leaves `damper.ADMISSION`'s
        # window, which this suite's texts would otherwise fill
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET received_at = now() - "
                        "interval '5 minutes' WHERE tenant_id = %s AND "
                        "reporter_ref = %s", (T1, endpoint))
            self.assertEqual(cur.rowcount, 1)

    def _code_of(self, endpoint):
        sent = [e for e in fake_wire.OUTBOX if e[0] == endpoint]
        return re.search(r"\b([0-9]{6})\b", sent[-1][2])[1]

    def _pass(self, endpoint, client=None):
        """A code requested and passed through the real routes."""
        client = client or self.client
        self.assertEqual(client.post("/m/code", data={
            "handle": endpoint}).status_code, 200)
        return client.post("/m/code/verify", data={
            "handle": endpoint, "code": self._code_of(endpoint)})

    def _signed_in(self, endpoint):
        """A fresh contact's session cookie, minted by the real routes."""
        self._text(endpoint)
        r = self._pass(endpoint)
        self.assertEqual(r.content, member_code._FRESH_PAGE.encode("utf-8"))
        token = r.cookies.get(member_session.COOKIE)
        self.assertTrue(token)
        self.client.cookies.clear()
        return token

    def _get(self, token=None, client=None, **kw):
        headers = kw.pop("headers", {})
        if token is not None:
            headers["cookie"] = f"{member_session.COOKIE}={token}"
        return (client or self.client).get("/m/record", headers=headers, **kw)

    def _answer(self, r):
        return (r.status_code, tuple(sorted(r.headers.items())), r.content)

    def _refused(self):
        r = member_door.refused()
        return (r.status_code, tuple(sorted(r.headers.items())), r.body)

    def _closed(self):
        r = member_code._closed()
        return (r.status_code, tuple(sorted(r.headers.items())), r.body)

    def _seals(self, ref):
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND literal = "
                        "'access.member_view' AND payload->>'member_ref' "
                        "= %s", (T1, ref))
            return cur.fetchall()

    def _empty_page(self):
        """The record page of a current member with no item, by the route."""
        if not hasattr(type(self), "_EMPTY"):
            ref, h = self._member()
            r = self._get(self._signed_in(h))
            self.assertEqual(r.status_code, 200)
            type(self)._EMPTY = r.content
        return type(self)._EMPTY

    def _fictional_again(self):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = true "
                        "WHERE tenant_id = %s", (T1,))

    def _wrapped(self, on_execute, on_commit=None):
        """A wrapper over each real connection `session._conn` opens:
        `on_execute(q, conn)` runs before every statement, `on_commit(conn)`
        before each transaction commits."""
        real = session._conn

        class Cur:
            def __init__(s, c, conn):
                s._c, s._conn = c, conn

            def __enter__(s):
                s._c.__enter__()
                return s

            def __exit__(s, *a):
                return s._c.__exit__(*a)

            def execute(s, q, params=None):
                on_execute(q, s._conn)
                return s._c.execute(q, params)

            def __getattr__(s, n):
                return getattr(s._c, n)

        class Conn:
            def __init__(s, c):
                s._c = c

            def cursor(s):
                return Cur(s._c.cursor(), s._c)

            @contextmanager
            def transaction(s):
                with s._c.transaction() as tx:
                    yield tx
                    if on_commit:
                        on_commit(s._c)

            def __getattr__(s, n):
                return getattr(s._c, n)

        @contextmanager
        def conn():
            with real() as c:
                yield Conn(c)
        return mock.patch.object(session, "_conn", conn)

    # ── W1 F13 ──────────────────────────────────────────────────────────
    def test_W1_F13_NO_cookie_verifies_as_another(self):
        forged = TheTokenItself._forge(self, {
            "t": "member", "tid": T1, "m": "mem-a", "lvl": "code",
            "via": ["code"], "sim": False, "iat": int(time.time()),
            "exp": int(time.time()) + 600}, session._sign)
        ref, h = self._member()
        tok = self._signed_in(h)
        with self.subTest("(a) the operator key signs a member payload"):
            self.assertIsNone(member_session.verify(forged))
            self.assertEqual(self._answer(self._get(forged)), self._refused())
        with self.subTest("(b) a member token as the operator cookie"):
            r = self.client.get("/api/console/session/whoami", headers={
                "cookie": f"{session.SESSION_COOKIE}={tok}"})
            self.assertEqual(r.status_code, 401)
        with self.subTest("(c) an operator token as the member cookie"):
            op = session.mint_token(str(uuid.uuid4()), T1)
            self.assertEqual(self._answer(self._get(op)), self._refused())
        with self.subTest("(d) a flow cookie as the member cookie"):
            flow = session._mint_flow("state-x", "nonce-x")
            self.assertEqual(self._answer(self._get(flow)), self._refused())
            self.assertIsNone(session._read_flow(tok))
        with self.subTest("(e) _verify_token"):
            self.assertIsNone(session._verify_token(tok))

    # ── W3 ──────────────────────────────────────────────────────────────
    def test_W3_a_token_for_ANOTHER_campus_is_refused(self):
        # minted directly: this app serves one campus, so no route of it
        # can mint a second campus's token
        ref, _ = self._member(items=3)
        tok = member_session.mint(ref, T2, "code", ["code"], False)
        self.assertEqual(self._answer(self._get(tok)), self._refused())
        self.assertEqual(self._seals(ref), [])

    def test_W3_an_EXPIRED_or_TAMPERED_token_is_refused_at_the_route(self):
        ref, h = self._member()
        tok = self._signed_in(h)
        msg, sig = tok.split(".")
        # the expired token is minted directly: a route mints only a live one
        old = member_session.mint(ref, T1, "code", ["code"], False,
                                  now=int(time.time()) - 3600)
        for name, raw in (("expired", old), ("tampered", f"{msg}.x{sig}")):
            with self.subTest(name):
                self.assertEqual(self._answer(self._get(raw)),
                                 self._refused())
        self.assertEqual(self._seals(ref), [])

    # ── W4 A21 at the mint ──────────────────────────────────────────────
    def test_W4_A21_ONLY_a_fresh_pass_mints_a_session(self):
        _, fresh = self._member()
        self._text(fresh)
        r = self._pass(fresh)
        self.assertEqual((r.status_code, r.content),
                         (200, member_code._FRESH_PAGE.encode("utf-8")))
        self.assertIn(f"{member_session.COOKIE}=",
                      r.headers.get("set-cookie", ""))
        self.client.cookies.clear()
        _, stale = self._member()
        r = self._pass(stale)
        self.assertEqual((r.status_code, r.content),
                         (200, member_code._STALE_PAGE.encode("utf-8")))
        self.assertNotIn("set-cookie", r.headers)

    def test_W4_a_failure_after_the_spend_REFUSES_and_the_code_stays_spent(
            self):
        _, h = self._member()
        self._text(h)
        self.assertEqual(self.client.post("/m/code", data={
            "handle": h}).status_code, 200)
        code = self._code_of(h)
        boom = mock.Mock(side_effect=RuntimeError("mint failed"))
        with mock.patch.object(member_session, "mint", boom):
            r = self.client.post("/m/code/verify", data={
                "handle": h, "code": code})
        self.assertEqual(self._answer(r), self._refused())
        self.assertEqual(boom.call_count, 1)
        r = self.client.post("/m/code/verify", data={"handle": h,
                                                     "code": code})
        self.assertEqual(self._answer(r), self._refused(), "the code was "
                         "not spent: it passed twice")

    # ── W5 F12 ──────────────────────────────────────────────────────────
    def test_W5_F12_EVERY_view_is_sealed_and_folds_sealed(self):
        from packages.spine.store.fold import fold_staging
        fold_staging(self.conn, tenant_id=T1)
        ref, h = self._member(items=3)
        r = self._get(self._signed_in(h))
        self.assertEqual(r.status_code, 200)
        seals = self._seals(ref)
        self.assertEqual(len(seals), 1, "a record view left no seal")
        card, payload = seals[0]
        self.assertIsNone(card)
        self.assertEqual(payload, {
            "scope": "member_record", "member_ref": ref, "level": "code",
            "via": ["code"], "simulator": False, "shown": [],
            "withheld": True,
            "_actor": {"type": "system_job", "ref": "member_record"}})
        out = fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(out["quarantined"], 0, "the seal was quarantined")
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id, actor_type, payload ? 'scope' FROM "
                        "spine.events WHERE tenant_id = %s AND literal = "
                        "'access.member_view' AND payload->>'member_ref' "
                        "= %s", (T1, ref))
            self.assertEqual(cur.fetchall(), [(None, "system_job", True)])

    def test_W5_a_failed_seal_REFUSES_with_no_page_and_no_row(self):
        ref, h = self._member(items=3)
        tok = self._signed_in(h)

        def fail(q, conn):
            if "spine.event_staging" in q:
                raise psycopg.errors.QueryCanceled("canceling statement")
        with self._wrapped(fail):
            r = self._get(tok)
        self.assertEqual(self._answer(r), self._refused())
        self.assertEqual(self._seals(ref), [])

    # ── W6 F14, W7 F08 ──────────────────────────────────────────────────
    def test_W6_F14_ONE_placeholder_whatever_is_withheld(self):
        empty = self._empty_page()
        ref, h = self._member(items=3)
        full = self._get(self._signed_in(h)).content
        self.assertEqual(full, empty, "the page tells 0 items from 3")
        self.assertIn(member_record.WITHHELD.encode("utf-8"), empty)
        self.assertEqual(empty, member_record._record_page([]).encode(
            "utf-8"))

    def test_W7_F08_level_code_NEVER_shows_a_sensitive_item(self):
        ref, h = self._member(items=3)
        body = self._get(self._signed_in(h)).text
        for label in member_record.KIND_LABELS.values():
            self.assertNotIn(label, body)
        self.assertNotIn(datetime.now(timezone.utc).date().isoformat(), body)
        self.assertEqual(body.encode("utf-8"), self._empty_page())
        self.assertEqual(self._seals(ref)[0][1]["shown"], [])

    # ── W8 F11 ──────────────────────────────────────────────────────────
    def test_W8_F11_a_DEPARTED_or_unknown_member_at_code_sees_nothing(self):
        second = member_record._SECOND_STEP_PAGE.encode("utf-8")
        for life in ("departed", None):
            with self.subTest(life=life):
                ref, h = self._member(life=life, items=3)
                tok = self._signed_in(h)
                seen = []
                with self._wrapped(lambda q, c: seen.append(q)):
                    r = self._get(tok)
                self.assertEqual((r.status_code, r.content), (200, second))
                self.assertFalse([q for q in seen if q in (
                    member_record._DELIVERIES, member_record._DEPENDENCIES,
                    member_record._SEAL)], "an item was read")
                self.assertEqual(self._seals(ref), [])

    # ── W9 L-3 ──────────────────────────────────────────────────────────
    def test_W9_L3_a_campus_that_is_NOT_FICTIONAL_answers_one_constant(self):
        ref, h = self._member(items=3)
        tok = self._signed_in(h)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = false "
                        "WHERE tenant_id = %s", (T1,))
        self.addCleanup(self._fictional_again)
        for name, call in (
                ("record, no cookie", lambda: self._get()),
                ("record, her cookie", lambda: self._get(tok)),
                ("logout", lambda: self.client.post("/m/logout"))):
            with self.subTest(name):
                r = call()
                self.assertEqual(self._answer(r), self._closed())
                self.assertNotIn("set-cookie", r.headers)
        self.assertEqual(self._seals(ref), [])

    # ── W10 ─────────────────────────────────────────────────────────────
    def test_W10_each_route_reads_the_campus_flag_FIRST(self):
        ref, h = self._member(items=3)
        tok = self._signed_in(h)
        for name, call in (("record", lambda: self._get(tok)),
                           ("logout", lambda: self.client.post("/m/logout"))):
            seen = []
            with self._wrapped(lambda q, c: seen.append(q)):
                call()
            with self.subTest(name):
                self.assertEqual(seen[:1], [member_code._SYNTHETIC])
                if name == "logout":
                    self.assertEqual(seen, [member_code._SYNTHETIC])

    def test_W10_the_FRAMEWORK_never_answers_on_these_routes(self):
        ref, h = self._member()
        tok = self._signed_in(h)
        page = self._get(tok).content
        refused = self._refused()
        for name, kw in (
                ("long", {"headers": {"cookie": f"{member_session.COOKIE}="
                                                f"{'a' * 10000}"}}),
                ("non-ASCII", {"headers": {"cookie": (
                    member_session.COOKIE.encode() + b"=\xff\xfe.\xfd")}}),
                ("two", {"headers": {"cookie": (
                    f"{member_session.COOKIE}=x.y; "
                    f"{member_session.COOKIE}={tok}")}}),
                ("query", {"headers": {"cookie": f"{member_session.COOKIE}="
                                                 f"{tok}"},
                           "params": {"member_ref": "mem-other",
                                      "m": "mem-other"}})):
            with self.subTest(name):
                r = self.client.get("/m/record", **kw)
                self.assertIn(self._answer(r)[2], (refused[2], page))
                self.assertIn(r.status_code, (200, 404))
                self.assertTrue(r.headers["content-type"].startswith(
                    "text/html"))
        out = member_record._SIGNED_OUT_PAGE.encode("utf-8")
        for name, kw in (("json", {"json": {"member_ref": "mem-other"}}),
                         ("non-UTF-8", {"content": b"\xff\xfe=\xff"}),
                         ("empty", {"content": b""})):
            with self.subTest(name):
                r = self.client.post("/m/logout", **kw)
                self.assertEqual((r.status_code, r.content), (200, out))

    # ── W11 ─────────────────────────────────────────────────────────────
    def test_W11_a_query_or_form_naming_ANOTHER_member_changes_nothing(self):
        ref, h = self._member()
        tok = self._signed_in(h)
        plain = self._get(tok).content
        r = self._get(tok, params={"member_ref": "mem-other", "m": "mem-x"})
        self.assertEqual(r.content, plain)
        self.assertEqual([s[1]["member_ref"] for s in self._seals(ref)],
                         [ref, ref])
        self.assertEqual(self._seals("mem-other"), [])

    # ── W12 F16 ─────────────────────────────────────────────────────────
    def test_W12_F16_reports_and_the_911_redirect_never_wait_on_this_door(
            self):
        boom = mock.Mock(side_effect=RuntimeError("the record door is down"))
        client = self.TC(self.api.app, raise_server_exceptions=False)
        self.addCleanup(client.close)
        with mock.patch.object(member_session, "mint", boom), \
                mock.patch.object(member_session, "verify", boom), \
                mock.patch.object(member_session, "require_member", boom), \
                mock.patch.object(member_record, "items", boom), \
                mock.patch.object(member_record, "seal", boom):
            r = client.post("/api/reports", json={
                "reporter_ref": f"r{uuid.uuid4().hex[:8]}@example.edu",
                "content_text": f"the west ramp rail {uuid.uuid4().hex[:6]} "
                                "is loose"})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["disposition"], "admitted", r.text)
            r = client.post("/webhooks/sms/inbound", json={
                "from_number": next(_NUMBERS), "body": "911"})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertTrue(r.json()["emergency_redirect"], r.text)

    # ── W13 F18 ─────────────────────────────────────────────────────────
    def test_W13_F18_NOTHING_names_her_in_a_log(self):
        records = []

        class Keep(logging.Handler):
            def emit(self, record):
                records.append(record)

        keep, root = Keep(logging.DEBUG), logging.getLogger()
        self.addCleanup(root.setLevel, root.level)
        self.addCleanup(root.removeHandler, keep)
        root.addHandler(keep)
        root.setLevel(logging.DEBUG)
        ref, h = self._member(items=3)
        self._text(h)
        self.client.post("/m/code", data={"handle": h})
        code = self._code_of(h)
        r = self.client.post("/m/code/verify", data={"handle": h,
                                                     "code": code})
        tok = r.cookies.get(member_session.COOKIE)
        self.assertTrue(tok)
        self.assertEqual(self.client.get("/m/record").status_code, 200)

        def fail(q, conn):
            if "spine.event_staging" in q:
                raise psycopg.errors.QueryCanceled("canceling statement")
        with self._wrapped(fail):
            self.assertEqual(self._answer(self.client.get("/m/record")),
                             self._refused())
        self.client.post("/m/logout")
        self.assertTrue(records)
        for rec in records:
            text = f"{rec.getMessage()} {rec.args!r}"
            for secret in (tok, ref, h, h[2:], code):
                self.assertNotIn(secret, text, rec.name)

    # ── W14 ─────────────────────────────────────────────────────────────
    def test_W14_the_cookie_is_HttpOnly_strict_on_m_and_lives_TTL(self):
        for base, secure in (("http://testserver", False),
                             ("https://testserver", True)):
            with self.subTest(base=base):
                client = self.TC(self.api.app, base_url=base,
                                 client=(SRC, 50000))
                self.addCleanup(client.close)
                _, h = self._member()
                self._text(h)
                r = self._pass(h, client)
                parts = [p.strip() for p in
                         r.headers["set-cookie"].split(";")]
                self.assertTrue(parts[0].startswith(
                    f"{member_session.COOKIE}="))
                low = [p.lower() for p in parts[1:]]
                self.assertIn("httponly", low)
                self.assertIn("samesite=strict", low)
                self.assertIn("path=/m", low)
                self.assertIn(f"max-age="
                              f"{int(member_session.TTL.total_seconds())}",
                              low)
                self.assertEqual("secure" in low, secure)

    # ── W15 sign-out ────────────────────────────────────────────────────
    def test_W15_sign_out_is_ONE_page_and_clears_the_m_cookie(self):
        ref, h = self._member()
        tok = self._signed_in(h)
        answers = set()
        for cookie in (None, tok, "garbage.cookie"):
            headers = ({"cookie": f"{member_session.COOKIE}={cookie}"}
                       if cookie else {})
            r = self.client.post("/m/logout", headers=headers)
            gone = [p.strip().lower() for p in
                    r.headers["set-cookie"].split(";")]
            self.assertTrue(gone[0].startswith(f"{member_session.COOKIE}="))
            self.assertIn("path=/m", gone)
            self.assertIn("max-age=0", gone)
            answers.add((r.status_code, r.content))
        self.assertEqual(answers, {(200, member_record._SIGNED_OUT_PAGE.encode(
            "utf-8"))})

    def test_W15_after_sign_out_the_browser_is_REFUSED(self):
        _, h = self._member()
        self._text(h)
        self._pass(h)
        self.assertEqual(self.client.get("/m/record").status_code, 200)
        self.client.post("/m/logout")
        self.assertEqual(self._answer(self.client.get("/m/record")),
                         self._refused())

    # ── W16 L-10 ────────────────────────────────────────────────────────
    def test_W16_L10_EVERY_failure_on_the_record_route_REFUSES(self):
        ref, h = self._member(items=3)
        tok = self._signed_in(h)
        client = self.TC(self.api.app, raise_server_exceptions=False,
                         client=(SRC, 50000))
        self.addCleanup(client.close)
        for at in ("spine.tenants", "spine.current_tenant()",
                   "spine.memberships", "spine.delivery_projections",
                   "spine.declared_dependencies", "spine.event_staging",
                   "commit"):
            def fail(q, conn, at=at):
                if at in q:
                    raise psycopg.errors.QueryCanceled("canceling statement")

            def commit(conn, at=at):
                if at == "commit":
                    raise psycopg.errors.QueryCanceled("canceling commit")
            with self.subTest(at=at):
                with self._wrapped(fail, commit):
                    r = self._get(tok, client=client)
                self.assertEqual(self._answer(r), self._refused())
        self.assertEqual(self._seals(ref), [])

    # ── W17 the documented flow ─────────────────────────────────────────
    def test_W17_the_documented_flow_end_to_end(self):
        """The doctrine's verdict for this unit: real routes, in order."""
        from packages.spine.store.fold import fold_staging
        empty = self._empty_page()
        ref, h = self._member()
        self._items(ref, h, dependency=False)
        self._text(h)
        self.assertEqual(self.client.get("/m/code").status_code, 200)
        r = self._pass(h)
        self.assertEqual((r.status_code, r.content),
                         (200, member_code._FRESH_PAGE.encode("utf-8")))
        self.assertIn('href="/m/record"', r.text)
        self.assertIn(member_session.COOKIE, r.headers["set-cookie"])
        r = self.client.get("/m/record")
        self.assertEqual((r.status_code, r.content), (200, empty))
        self.assertEqual(len(self._seals(ref)), 1)
        self.assertEqual(fold_staging(self.conn, tenant_id=T1)[
            "quarantined"], 0)
        r = self.client.post("/m/logout")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self._answer(self.client.get("/m/record")),
                         self._refused())
        self.client.cookies.clear()
        other, h2 = self._member()
        r = self._pass(h2)
        self.assertEqual(r.content, member_code._STALE_PAGE.encode("utf-8"))
        self.assertNotIn("set-cookie", r.headers)
        self.assertEqual(self._answer(self.client.get("/m/record")),
                         self._refused())
        self.assertEqual(self._seals(other), [])

    # ── W18 V04 ─────────────────────────────────────────────────────────
    def test_W18_V04_a_RECYCLED_handle_shows_nothing_of_her_record(self):
        """Member A's contact row is still live when its number's new
        holder texts the campus, so the contact is fresh (L-7) and the
        holder's pass mints a session that names A. At this head that
        session shows nothing of A's record. The seal names A and `code`:
        the attribution ceiling of L-23, which cannot tell the holder from
        A."""
        empty = self._empty_page()
        a, number = self._member(items=3)
        self._text(number)  # the new holder, after A's binding began
        r = self._pass(number)
        self.assertEqual(r.content, member_code._FRESH_PAGE.encode("utf-8"))
        r = self.client.get("/m/record")
        self.assertEqual((r.status_code, r.content), (200, empty))
        seal = self._seals(a)[0][1]
        self.assertEqual((seal["member_ref"], seal["via"]), (a, ["code"]))


if __name__ == "__main__":
    unittest.main()
