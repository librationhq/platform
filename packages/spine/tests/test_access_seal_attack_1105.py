"""The reviewer's attack on #1105 (E10.2 read-access seals), on fictional data.

Every case drives the application's public HTTP entries (the FastAPI app with a
test client) on real migrated PostgreSQL and reads what the store staged. It
asks what the change's own census does not: what a REFUSED read records (no
seat, a signed-out seat, a seat without the shield role, a card that is not
there, a link no key signed); whether the record-request seals carry anything
that ties them to her request beyond the #528 commitment, before and after the
scrub; whether each console read is withheld when its seal cannot be written;
whether the reading seat, not another, is named; and whether the deploy's
restricted role can write the seals the doors stage.

Two defects are witnessed here. BLOCKING: `AnExportIsNotAnActOnHerCard`
(a seat that only exported her case's proof is read as a seat she contests,
so on a campus one human deep her contest is held by nobody). OPEN, marked:
`test_7_...` (one permanent row per fetch of a public link).
"""
import hashlib
import itertools
import json
import os
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import access  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
SEAT, OFFICER, PW = "dean-rivera", "shield-officer", "meridian-sandbox"
LINK = re.compile(r'href="/ask/([A-Za-z0-9_-]{43})"')
#: Sentinels no seal may carry: her words and a dialable fictional contact.
WORDS = "zq-attack-1105 words"
CONTACT = "+12015550177"
NOWHERE = "00000000-0000-4000-8000-0000000110ff"
_LAMP = itertools.count(1)
_ASKED = itertools.count(1)


class AccessSealAttack(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-1105"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.lenient = TestClient(app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        self.lenient.cookies.clear()
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── the record, by the owner connection ─────────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _access(self) -> dict:
        return {r[0]: (r[1], r[2], r[3]) for r in self._q(
            "SELECT staging_id, literal, card_id::text, payload FROM "
            "spine.event_staging WHERE tenant_id = %s "
            "AND literal LIKE 'access.%%'", T1)}

    def _new(self, before) -> list:
        return [v for k, v in self._access().items() if k not in before]

    # ── her side and the seat's side ────────────────────────────────────
    def _sign_in(self, client=None, handle=SEAT) -> str:
        client = client or self.client
        client.cookies.clear()
        r = client.post("/api/console/session/login",
                        json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        from packages.spine.api.session import SESSION_COOKIE
        return client.cookies.get(SESSION_COOKIE)

    def _report(self):
        from packages.spine.store.fold import fold_staging
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": CONTACT,
            "content_text": f"The Loop Hall lights are out {WORDS} "
                            f"(lamp {next(_LAMP)})."})
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        fold_staging(self.conn, tenant_id=T1)
        return r.json()

    def _ask(self):
        """Her question filed at her own door: (token, request id)."""
        self.client.cookies.clear()
        r = self.client.post("/ask", data={
            "words": f"What does the campus hold about me? {WORDS} "
                     f"(question {next(_ASKED)})"})
        self.assertEqual(r.status_code, 200)
        [token] = LINK.findall(r.text)
        [(rid,)] = self._q(
            "SELECT request_id::text FROM spine.record_requests WHERE "
            "tenant_id = %s AND token_hash = %s", T1,
            hashlib.sha256(token.encode("ascii")).digest())
        return token, rid

    def _console_routes(self, card):
        """Every console route the change classifies as a person-data read,
        from its own table, each with a request for `card`."""
        when = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        out = []
        for route in sorted(access._SEAL):
            method, template = route.split(" ", 1)
            if not template.startswith("/api/console/"):
                continue
            path = (template.replace("{card_id}", card)
                    .replace("{task_id}", NOWHERE))
            kwargs = {}
            if route.endswith("/as-recorded"):
                kwargs["params"] = {"recorded_before": when}
            if method == "POST":
                kwargs["json"] = {"reason": "walked the manual path"}
            out.append((route, method, path, kwargs))
        return out

    def _call(self, client, method, path, kwargs):
        return getattr(client, method.lower())(path, **kwargs)

    # ── 1 · a refused read records nothing ──────────────────────────────
    def test_1_a_REFUSED_console_read_stages_NO_access_record(self):
        """No seat, and a seat that signed out (#602's ended session
        replayed): every console person-data route answers 401 and stages
        nothing. A signed-in seat that holds no shield role is refused the
        record-request list (403) and stages nothing."""
        card = self._report()["card_id"]
        routes = self._console_routes(card)
        self.assertEqual(len(routes), 10, [r[0] for r in routes])
        before = self._access()
        for route, method, path, kwargs in routes:
            with self.subTest(route=route, seat="none"):
                self.client.cookies.clear()
                r = self._call(self.client, method, path, kwargs)
                self.assertEqual(r.status_code, 401, route)
        self.assertEqual(self._new(before), [])
        from packages.spine.api.session import SESSION_COOKIE
        ended = self._sign_in()
        self.assertEqual(
            self.client.post("/api/console/session/logout").status_code, 200)
        for route, method, path, kwargs in routes:
            with self.subTest(route=route, seat="signed out"):
                self.client.cookies.clear()
                self.client.cookies.set(SESSION_COOKIE, ended)
                r = self._call(self.client, method, path, kwargs)
                self.assertEqual(r.status_code, 401, route)
        self.client.cookies.clear()
        self.assertEqual(self._new(before), [],
                         "a refused or ended session's read was recorded")
        self._sign_in(handle=SEAT)
        r = self.client.get("/api/console/record-requests")
        self.assertEqual(r.status_code, 403)
        self.assertEqual(self._new(before), [],
                         "a seat refused the shield list was recorded as reading it")

    def test_2_a_read_of_NOTHING_stages_no_access_record(self):
        """A card that is not there (ledger, its as-recorded form, its
        disposition facts, its export), a link no key signed, a well-shaped
        question link that opens nothing: refused, and nothing staged."""
        self._sign_in()
        when = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        before = self._access()
        for path, kwargs in (
                (f"/api/console/cards/{NOWHERE}/ledger", {}),
                (f"/api/console/cards/{NOWHERE}/ledger/as-recorded",
                 {"params": {"recorded_before": when}}),
                (f"/api/console/cards/{NOWHERE}/late-disposition", {}),
                (f"/api/console/cards/{NOWHERE}/export", {})):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path, **kwargs).status_code,
                                 404)
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/r/not-a-receipt").status_code, 404)
        self.assertEqual(self.client.get("/ask/" + "A" * 43).status_code, 404)
        self.assertEqual(self._new(before), [],
                         "a read that served nothing was recorded")

    # ── 2 · #528: the commitment, and nothing else of her request ───────
    def test_3_record_request_seals_carry_ONLY_the_commitment_and_UNTIE_at_the_scrub(self):
        """Her own read (`GET /ask/{token}`) and the shield seat's list carry
        her request as the #528 commitment only: never its id (with or
        without dashes), its short reference, her link, her link's hash, her
        words or the salt. After the scrub her read and the list carry no
        tie at all, and nothing the database holds names the old one."""
        from packages.spine import record_requests as rr
        token, rid = self._ask()
        [(salt,)] = self._q("SELECT seal_salt FROM spine.record_requests "
                            "WHERE tenant_id = %s AND request_id = %s",
                            T1, rid)
        tie = rr.seal_ref(bytes(salt), T1, rid)
        before = self._access()
        self.client.cookies.clear()
        self.assertEqual(self.client.get(f"/ask/{token}").status_code, 200)
        [(lit, card, hers)] = self._new(before)
        self.assertEqual((lit, card), (access.MEMBER_VIEW, None))
        self.assertEqual((hers["route"], hers["seat"], hers["_actor"],
                          hers["subjects"], hers["count"]),
                         ("GET /ask/{token}", None,
                          {"type": "system_job", "ref": "ask_door"},
                          {"record_request": [tie]}, 1))
        mid = self._access()
        self._sign_in(handle=OFFICER)
        listed = self.client.get("/api/console/record-requests")
        self.assertEqual(listed.status_code, 200)
        [(lit, card, seats)] = self._new(mid)
        self.assertEqual(seats["_actor"], {"type": "human", "ref": OFFICER})
        self.assertIn(tie, seats["subjects"]["record_request"])
        self.assertEqual(set(seats["subjects"]), {"record_request"})
        served = {i["seal_ref"] for i in listed.json()["requests"]} | {
            m["seal_ref"] for i in listed.json()["requests"]
            for m in i["folded"]}
        self.assertEqual(set(seats["subjects"]["record_request"]),
                         {s for s in served if s})
        forbidden = {
            "request id": rid, "request id hex": uuid.UUID(rid).hex,
            "short reference": rr.ref(rid), "her link": token,
            "her link's hash": hashlib.sha256(token.encode()).hexdigest(),
            "her words": WORDS, "the salt": bytes(salt).hex()}
        for seal in (hers, seats):
            text = json.dumps(seal)
            for name, value in forbidden.items():
                self.assertNotIn(value, text, f"a seal carries {name}")
            self.assertNotIn('"request_id"', text)
        # the scrub (the clock organ's own sweep, past her maximum age)
        self._q("UPDATE spine.record_requests SET created_at = created_at - "
                "make_interval(days => 91) WHERE tenant_id = %s "
                "AND request_id = %s", T1, rid)
        self.assertGreaterEqual(rr.sweep(self.conn, tenant_id=T1)
                                .get("scrubbed", 0), 1)
        [(gone,)] = self._q("SELECT seal_salt IS NULL FROM "
                            "spine.record_requests WHERE tenant_id = %s "
                            "AND request_id = %s", T1, rid)
        self.assertTrue(gone)
        after = self._access()
        self.client.cookies.clear()
        self.assertEqual(self.client.get(f"/ask/{token}").status_code, 200)
        self._sign_in(handle=OFFICER)
        self.assertEqual(
            self.client.get("/api/console/record-requests").status_code, 200)
        for _lit, _card, seal in self._new(after):
            self.assertNotIn(tie, json.dumps(seal),
                             "a read after the scrub still ties to her request")
        [(_l, _c, her_late)] = [s for s in self._new(after)
                                if s[2]["route"] == "GET /ask/{token}"]
        self.assertEqual((her_late["subjects"], her_late["count"]), ({}, 0))
        held = self._q("SELECT count(*) FROM spine.record_requests r WHERE "
                       "r.tenant_id = %s AND to_jsonb(r)::text LIKE %s",
                       T1, f"%{tie.split(':', 1)[1]}%")
        self.assertEqual(held, [(0,)], "her row names the old tie")
        opened = [r for r, s in self._q(
            "SELECT request_id::text, seal_salt FROM spine.record_requests "
            "WHERE tenant_id = %s AND seal_salt IS NOT NULL", T1)
            if rr.seal_ref(bytes(s), T1, r) == tie]
        self.assertEqual(opened, [], "a salt still held opens the old tie")

    # ── 3 · fail closed at the console ──────────────────────────────────
    def test_4_each_console_read_is_WITHHELD_when_its_seal_cannot_be_written(self):
        """For every console person-data route the change seals (but the
        resolve act, whose rollback the change's own test holds): a seal the
        store refuses answers 500, serves none of the served words, and
        leaves no access row."""
        rep = self._report()
        card = rep["card_id"]
        self.client.cookies.clear()
        self.client.post(f"/r/{rep['receipt']}",
                         data={"why": f"The fix did not hold. {WORDS}"})
        self._ask()
        for route, method, path, kwargs in self._console_routes(card):
            if method != "GET":
                continue
            handle = (OFFICER if route == "GET /api/console/record-requests"
                      else SEAT)
            with self.subTest(route=route):
                if route.endswith("/export"):
                    from packages.spine.store.anchor import (
                        checkpoint_card, checkpoint_tenant)
                    from packages.spine.store.fold import fold_staging
                    fold_staging(self.conn, tenant_id=T1)
                    sign = self._signer()
                    checkpoint_card(self.conn, tenant_id=T1, card_id=card,
                                    sign=sign)
                    checkpoint_tenant(self.conn, tenant_id=T1, sign=sign)
                self._sign_in(self.lenient, handle=handle)
                ok = self._call(self.lenient, method, path, kwargs)
                self.assertEqual(ok.status_code, 200, route)
                before = self._access()
                with mock.patch.object(
                        access, "stage",
                        side_effect=psycopg.OperationalError("fictional")):
                    r = self._call(self.lenient, method, path, kwargs)
                self.assertEqual(r.status_code, 500, route)
                self.assertNotIn(WORDS, r.text, route)
                self.assertNotIn(card, r.text, route)
                self.assertEqual(self._new(before), [], route)

    def _signer(self):
        import shutil
        import tempfile
        from packages.spine.store.anchor import local_tsa_signer
        from packages.spine.tests.test_proof_export import _generate_local_tsa
        if not hasattr(type(self), "_tsa"):
            d = tempfile.mkdtemp(prefix="attack-1105-tsa-")
            _generate_local_tsa(d)
            type(self)._tsa = d
            self.addClassCleanup(shutil.rmtree, d, True)
        return local_tsa_signer(type(self)._tsa)

    # ── 4 · the reading seat, and no other ──────────────────────────────
    def test_5_the_seal_names_the_seat_that_READ_not_another(self):
        """Two seats read the same card's ledger and the queue: each read is
        one row naming its own reader, and a second client signed in as the
        other seat at the same time changes nothing."""
        card = self._report()["card_id"]
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        other = TestClient(app)
        self.addCleanup(other.close)
        # Ruling 140 (#2697) excludes shield seats from operational console
        # reads; use a second seeded non-shield seat (0092: ops-lead) to prove
        # each operational read seals its own distinct reader.
        other_seat = "ops-lead"
        self._sign_in(handle=SEAT)
        self._sign_in(other, handle=other_seat)
        for path, scope in ((f"/api/console/cards/{card}/ledger",
                             "console.card_ledger"),
                            ("/api/console/queue", "console.queue")):
            for client, who in ((self.client, SEAT), (other, other_seat),
                                (self.client, SEAT)):
                with self.subTest(path=path, who=who):
                    before = self._access()
                    self.assertEqual(client.get(path).status_code, 200)
                    [(lit, row_card, seal)] = self._new(before)
                    self.assertEqual(
                        (lit, row_card, seal["scope"], seal["seat"],
                         seal["_actor"]),
                        (access.MEMBER_VIEW, None, scope, who,
                         {"type": "human", "ref": who}))
                    self.assertIn(card, seal["subjects"]["card"])

    # ── 5 · the deploy's restricted role ────────────────────────────────
    def test_6_the_member_doors_seal_as_the_DEPLOYS_RESTRICTED_ROLE(self):
        """`seal_page` opens its own connection from SPINE_DATABASE_URL.
        Where that, and each door's own read, is the deploy's restricted
        role (`spine_app`, as `test_member_door` binds the receipt door's
        read), both pages still render (the question door's read now also
        takes her request's salt, for its tie) and each seal is written,
        once."""
        import contextlib
        import types
        from packages.spine.api import ask_door
        from packages.spine.api import app as api
        rep = self._report()
        token, _rid = self._ask()
        real = psycopg.connect
        roles = []

        def as_app(*args, **kwargs):
            conn = real(*args, **kwargs)
            conn.execute("SET ROLE spine_app")
            roles.append(conn.execute("SELECT current_user").fetchone()[0])
            return conn

        @contextlib.contextmanager
        def receipt_conn():
            conn = as_app(db_util.DSN, autocommit=True)
            try:
                yield conn
            finally:
                conn.close()

        @contextlib.contextmanager
        def ask_conn(tenant_id):
            conn = as_app(db_util.DSN, autocommit=True)
            try:
                conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                             (tenant_id,))
                yield conn
            finally:
                conn.close()
        before = self._access()
        self.client.cookies.clear()
        with mock.patch.object(access, "psycopg",
                               types.SimpleNamespace(connect=as_app)), \
                mock.patch.object(api, "_conn", receipt_conn), \
                mock.patch.object(ask_door, "_conn", ask_conn), \
                self.assertNoLogs("packages.spine.access", "WARNING"):
            self.assertEqual(
                self.client.get(f"/r/{rep['receipt']}").status_code, 200)
            self.assertEqual(self.client.get(f"/ask/{token}").status_code,
                             200)
        self.assertEqual(sorted(s[2]["route"] for s in self._new(before)),
                         ["GET /ask/{token}", "GET /r/{receipt}"])
        self.assertEqual(roles, ["spine_app"] * 4,
                         "each door's read and each seal ran as spine_app")

    # ── 6 · no read the change leaves unsealed serves her words ─────────
    def test_8_no_UNSEALED_get_route_serves_her_words_or_her_contact(self):
        """Every GET route the change classifies as serving no person's data
        (or as keeping its own seal), read by a signed-in seat and by a
        shield seat while her report, her contest and her question are in
        the store: none answers with her words or her contact, so no
        person-data read is left without its access record."""
        rep = self._report()
        card = rep["card_id"]
        self.client.cookies.clear()
        self.client.post(f"/r/{rep['receipt']}",
                         data={"why": f"The fix did not hold. {WORDS}"})
        self._ask()
        unsealed = sorted(k for k, v in access.ROUTES.items()
                          if v != access.PERSON_DATA and k.startswith("GET "))
        read = 0
        for handle in (SEAT, OFFICER):
            self._sign_in(handle=handle)
            for route in unsealed:
                template = route.split(" ", 1)[1]
                if template in ("/{spa_path:path}",):
                    continue
                path = re.sub(r"\{[a-z_]+\}", NOWHERE,
                              template.replace("{card_id}", card))
                with self.subTest(route=route, seat=handle):
                    r = self.client.get(path, follow_redirects=False)
                    read += r.status_code == 200
                    for secret in (WORDS, CONTACT, CONTACT[2:]):
                        self.assertNotIn(secret, r.text, route)
        self.assertGreater(read, 10, "too few reads answered to judge")

    # ── 8 · everything this run sealed: folds, verifies, holds no person ─
    def test_9_every_seal_of_this_run_FOLDS_VERIFIES_and_ADDRESSES_nobody(self):
        """Last in the class: every access row the cases above staged (her
        reads at both doors, the seats' reads, refusals that staged nothing)
        folds with nothing quarantined; the campus's chain, anchored by the
        beat's own chain organ, exports through the console and verifies
        against the pinned authority; and no access payload carries a way
        to reach a person (fictional or not) or her words."""
        import tempfile
        from packages.spine.pii import addresses_a_person, non_fictional_pii
        from packages.spine.proof.export import read_export
        from packages.spine.proof.verify import verify_export
        from packages.spine.worker import _seal
        rep = self._report()
        self.client.cookies.clear()
        self.assertEqual(self.client.get(f"/r/{rep['receipt']}").status_code,
                         200)
        self._sign_in()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{rep['card_id']}/ledger").status_code, 200)
        out = _seal(self.conn, tenant_id=T1, sign=self._signer())
        self.assertEqual(out["quarantined"], 0, out)
        quarantined = self._q(
            "SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id = %s "
            "AND staging_row->>'literal' LIKE 'access.%%'", T1)
        self.assertEqual(quarantined, [(0,)])
        rows = self._q("SELECT literal, actor_type, actor_ref, payload "
                       "FROM spine.events WHERE tenant_id = %s "
                       "AND literal LIKE 'access.%%'", T1)
        self.assertGreaterEqual(len(rows), 2)
        for literal, _t, actor_ref, payload in rows:
            text = json.dumps([actor_ref, payload])
            self.assertEqual(non_fictional_pii(text), [], literal)
            self.assertFalse(addresses_a_person(text), literal)
            self.assertNotIn(WORDS, text, literal)
        r = self.client.get(f"/api/console/cards/{rep['card_id']}/export")
        self.assertEqual(r.status_code, 200, r.text[:200])
        with tempfile.TemporaryDirectory(prefix="attack-1105-") as d:
            f = pathlib.Path(d) / "export.json"
            f.write_text(json.dumps(r.json()), encoding="utf8")
            with open(pathlib.Path(type(self)._tsa) / "ca.crt", "rb") as ca:
                verdict = verify_export(read_export(f), trusted_ca_pem=ca.read())
        self.assertTrue(verdict.ok, f"{verdict.failed_layer}: {verdict.detail}")
        self.assertIn("access.member_view",
                      {e["literal"] for e in r.json()["events"]})

    # ── 7 · a public link is not an unbounded chain-append ──────────────
    @unittest.expectedFailure
    def test_7_a_fetch_loop_on_one_public_link_does_not_add_a_permanent_row_per_fetch(self):
        """`/n/{token}` seals only its first counted fetch "because a
        per-fetch seal would hand any stranger holding the URL an unbounded
        chain-append primitive" (`api/app.py`). This change seals every
        fetch of two links any stranger may hold or mint: a receipt (any
        report returns one) and a question link (any question returns one).
        Fifty fetches of each stage fifty rows each, which fold into the
        append-only chain that every card's export carries whole.
        EXPECTED_FAILURE: #1433, a restraint on per-read seals at the public doors (a window or a count, as `/n/{token}`'s first counted fetch, or a throttle), under a client that fetches one public link in a loop; no such client is a supported condition today.
        EXPECTED_FAILURE_PATH: packages/spine/access.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/api/ask_door.py
        """
        rep = self._report()
        token, _rid = self._ask()
        self.client.cookies.clear()
        counts = {}
        for route, path in (("GET /r/{receipt}", f"/r/{rep['receipt']}"),
                            ("GET /ask/{token}", f"/ask/{token}")):
            before = self._access()
            for _ in range(50):
                self.assertEqual(self.client.get(path).status_code, 200)
            counts[route] = len(self._new(before))
        self.assertLess(max(counts.values()), 50,
                        f"one permanent row per fetch: {counts}")


#: A fictional campus one human deep: one seat, the campus's on-call contact.
SOLO = "00000000-0000-4000-8000-00000011050a"
LONE = "solo-desk-1105"
REASON = "Fictional: the notice log shows it reached her building."


class AnExportIsNotAnActOnHerCard(unittest.TestCase):
    """BLOCKING (#1105). The export route now stages `access.export_generated`
    ON HER CARD in the reading seat's name (`api/console_api.py`,
    `console_card_export`; `access.seal`), and a seat she contests is read as
    the named human of ANY act staged on her card before her appeal opened
    (`appeal.py::_contested_sql`, issue #651: "every kind of human act
    counts, by the actor"). So a seat that only READ her case's proof is
    barred from holding, answering or taking over her contest. On a campus
    one human deep her contest is then held by nobody, and no named human
    may answer it, though nobody acted on her report: her second look is
    taken away by a read."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-1105-solo"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (SOLO,))
        cls.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'attack-1105-solo', "
            "'Attack Solo College', true)", (SOLO,))
        cls.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'Solo Desk', "
            "crypt(%s, gen_salt('bf')))", (SOLO, LONE, PW))
        cls.conn.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                         "contact_ref) VALUES (%s, %s)", (SOLO, LONE))

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = SOLO
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        self.client.cookies.clear()
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": LONE, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _anchor(self):
        """The beat's own chain organ: fold, each card's anchor, the
        campus's head."""
        import shutil
        import tempfile
        from packages.spine.store.anchor import local_tsa_signer
        from packages.spine.tests.test_proof_export import _generate_local_tsa
        from packages.spine.worker import _seal
        d = tempfile.mkdtemp(prefix="attack-1105-solo-tsa-")
        self.addCleanup(shutil.rmtree, d, True)
        _generate_local_tsa(d)
        _seal(self.conn, tenant_id=SOLO, sign=local_tsa_signer(d))

    def test_the_only_seat_that_EXPORTED_her_proof_still_holds_and_answers_her_contest(self):  # noqa: E501
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": "solo-1105@example.edu",
            "content_text": "The fictional Loop Hall annex lights are out."})
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        mine = r.json()
        self._anchor()
        # the one seat reads her case's sealed proof: no act on her report
        self._sign_in()
        exported = self.client.get(
            f"/api/console/cards/{mine['card_id']}/export")
        self.assertEqual(exported.status_code, 200, exported.text[:200])
        # she says the handling was wrong, holding only her receipt
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "content_text": "This was wrong; nobody told me.",
            "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(r.json()["disposition"], "appealed", r.text)
        aid = r.json()["appeal_id"]
        [(state, held_by)] = self.conn.execute(
            "SELECT state, routed_to FROM spine.appeals WHERE tenant_id = %s "
            "AND appeal_id = %s", (SOLO, aid)).fetchall()
        self.assertEqual(
            (state, held_by), ("routed", LONE),
            "a seat that only read her proof is read as one she contests: "
            "her contest is held by nobody")
        self._sign_in()
        answered = self.client.post(
            f"/api/console/appeals/{aid}/answer",
            json={"outcome": "covered", "reason": REASON})
        self.assertEqual(answered.status_code, 200, answered.text)


if __name__ == "__main__":
    unittest.main()
