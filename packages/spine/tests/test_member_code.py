# MD-3 · THE CODE DOOR (MB-2) ON A FAKE WIRE, WITH FOUNDER RULING A21'S
# FRESHNESS RULE. RED-FIRST (maker 6613, stream C). Each witness is named
# for the failure it refuses:
#
#   W1 F04 the answer tells a handle         (S1 ack only when sent;
#                                             S2 a distinct unknown body)
#   W2 F06 spent/expired/wrong/dead opens    (S3 S4 S5 drop a predicate)
#   W3 F07 two verifies, two sessions        (S6 drop FOR UPDATE)
#   W4 F18 a code or handle logged; a
#      plaintext column                      (S7 log the code; S8 a column)
#   W5 F01 a campus that is not fictional    (S9 drop the route's check;
#                                             S10 drop the wire's check)
#   W6 A21 fresh or stale                    (S11 S12 S13)
#   W7 F05 the per-contact bound and the
#      handle+source throttle                (S14 a dead code is spent;
#                                             S15 drop admit in verify)
#   W8 one live code per contact, raced     (S16 drop the index)
#   W9 the code itself                       (S17 random.randint;
#                                             S-W9pred a derived code)
#   W10 the first statement; the framework  (S18 the flag read late;
#                                             S-W10selfref a typed field)
#   W11 F16 reports never wait on this door (S19, S20 in app.py)
#   W12 one lock per campus, any spelling    (S21 the raw tenant id)
#   W13 the documented flow                  (S2 again)
#   W14 L-8 the bound per code; the ceiling
#       a denial, never access               (S-L11 a dead code is spent)
#   W15 F04 every failure, the one refusal   (S-L10a S-L10b a narrow catch)
#   W16 L-12 an unjudgeable code burns none  (S-L12 it counts again)
#   W17 L-13 the mark in subject and body    (S-L13a S-L13b drop a mark)
#
# W3, W8 and W12 assert that `_await_lock` saw B wait on a lock before A
# commits, so a late B can never pass them vacuously.
#
# This suite connects as `postgres`, which bypasses RLS; the RLS proof for
# the new table is test_rls_probe and db-apply. psycopg, fastapi and the
# door are imported inside the database class.
import ast
import itertools
import logging
import os
import pathlib
import re
import sys
import threading
import time
import unittest
import uuid
from datetime import timedelta
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

SRC = "203.0.113.10"
# fictional numbers only: 555-01xx (`packages/spine/pii.py:5`)
_NUMBERS = (f"+1{area}55501{n:02d}" for area, n in itertools.product(
    ("202", "303", "404", "505", "606", "707", "808"), range(100)))
UNMATCHED = "+16175550198"


class TheCodeItself(unittest.TestCase):
    """W9(a): the code is drawn from `secrets.randbelow`, never `random`."""

    def test_the_code_comes_from_secrets_randbelow_and_no_random_import(self):
        src = (REPO / "packages/spine/api/member_code.py").read_text("utf-8")
        tree = ast.parse(src)
        imports = [a.name for n in ast.walk(tree) if isinstance(n, ast.Import)
                   for a in n.names]
        imports += [n.module for n in ast.walk(tree)
                    if isinstance(n, ast.ImportFrom) and n.module]
        self.assertNotIn("random", imports)
        calls = [ast.unparse(n) for n in ast.walk(tree)
                 if isinstance(n, ast.Call)
                 and ast.unparse(n.func) == "secrets.randbelow"]
        self.assertEqual(calls, ["secrets.randbelow(10 ** CODE_DIGITS)"])


class CodeDoorOnPostgres(unittest.TestCase):
    """W1-W6, W9(b)(c), W12, W13 — the worker's own Postgres and the app."""

    @classmethod
    def setUpClass(cls):
        global psycopg, member_code, member_door, fake_wire, receipt_door
        import psycopg
        from fastapi.testclient import TestClient
        from packages.spine.api import member_code, member_door, receipt_door
        from packages.spine.api import app as api
        from packages.spine.notify import fake_wire
        from packages.spine.tests import db_util
        cls.db_util, cls.api, cls.TC = db_util, api, TestClient
        cls.T1, cls.T2 = db_util.TENANT, "00000000-0000-4000-8000-000000000002"
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (cls.T1,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'cedar-hollow', 'Cedar Hollow College', true) "
                        "ON CONFLICT DO NOTHING", (cls.T2,))
        cls.client = TestClient(api.app, client=(SRC, 50000))

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.conn.close()
        cls.db_util.stop_db()

    # ── fixtures ────────────────────────────────────────────────────────
    def _member(self, channel="sms", opted_out=False, bound=timedelta(days=60)):
        endpoint = (next(_NUMBERS) if channel == "sms"
                    else f"m{uuid.uuid4().hex[:8]}@example.edu")
        ref = f"mem-{uuid.uuid4().hex[:8]}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s, %s, %s, %s, "
                        "'sis.contacts', now() - %s, now() - %s, %s) "
                        "RETURNING contact_id",
                        (self.T1, ref, channel, endpoint, bound, bound,
                         opted_out))
            cid = str(cur.fetchone()[0])
        return ref, endpoint, cid

    def _sent_to(self, endpoint):
        return [e for e in fake_wire.OUTBOX if e[0] == endpoint]

    def _code_of(self, endpoint):
        return re.search(r"\b([0-9]{6})\b", self._sent_to(endpoint)[-1][2])[1]

    def _issue(self, handle, source=SRC):
        with self.conn.cursor() as cur:
            wire = fake_wire.FakeWire(cur, self.T1)
        member_code.issue(self.conn, self.T1, handle, source, wire)
        return self._code_of(handle) if self._sent_to(handle) else None

    def _verify(self, handle, code, source=SRC):
        return member_code.verify(self.conn, self.T1, handle, code, source)

    def _rows(self, cid, tenant=None):
        t = tenant or self.T1
        mac = member_code._mac(member_code._CONTACT, member_code._canon(t), cid)
        with self.conn.cursor() as cur:
            cur.execute("SELECT spent_at, attempts, expires_at FROM "
                        "intake_meta.member_door_codes WHERE tenant_id = %s "
                        "AND contact_mac = %s", (t, mac))
            return cur.fetchall()

    def _expire(self, cid):
        mac = member_code._mac(member_code._CONTACT,
                               member_code._canon(self.T1), cid)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE intake_meta.member_door_codes SET expires_at "
                        "= now() - interval '1 second' WHERE tenant_id = %s "
                        "AND contact_mac = %s", (self.T1, mac))

    def _plant_failed(self, handle, source=SRC, n=5):
        k = member_door.throttle_key(handle, source)
        with self.conn.cursor() as cur:
            for _ in range(n):
                cur.execute("INSERT INTO intake_meta.member_door_attempts "
                            "(tenant_id, throttle_key, outcome) VALUES "
                            "(%s, %s, 'failed')", (self.T1, k))
        return k

    def _answer(self, r):
        return (r.status_code, tuple(sorted(r.headers.items())), r.content)

    def _refused(self):
        r = member_door.refused()
        return (r.status_code, tuple(sorted(r.headers.items())), r.body)

    def _text(self, endpoint, words=None):
        # distinct words each time: the damper collapses near-duplicates
        words = words or (f"The light in stairwell {uuid.uuid4().hex[:6]} "
                          "is out.")
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": endpoint, "body": words})
        self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT report_id FROM spine.reports WHERE tenant_id "
                        "= %s AND reporter_ref = %s ORDER BY received_at DESC "
                        "LIMIT 1", (self.T1, endpoint))
            return cur.fetchone()[0]

    def _age(self, report_id, age):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET received_at = now() - %s "
                        "WHERE tenant_id = %s AND report_id = %s",
                        (age, self.T1, report_id))

    def _await_lock(self, pids, thread):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and thread.is_alive():
            if pids:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT wait_event_type FROM pg_stat_activity "
                                "WHERE pid = %s", (pids[0],))
                    row = cur.fetchone()
                if row and row[0] == "Lock":
                    return True
            time.sleep(0.02)
        return False

    # ── W1 F04 (V09) ────────────────────────────────────────────────────
    def test_F04_POST_m_code_answers_ONE_page_whatever_the_handle(self):
        _, sms, _ = self._member("sms")
        _, email, _ = self._member("email")
        _, opted, _ = self._member("sms", opted_out=True)
        _, live, _ = self._member("sms")
        self.assertIsNotNone(self._issue(live))
        _, throttled, _ = self._member("sms")
        self._plant_failed(throttled)
        before = len(fake_wire.OUTBOX)
        answers = set()
        for data in ({"handle": sms}, {"handle": email}, {"handle": UNMATCHED},
                     {"handle": "not a handle"}, {}, {"handle": opted},
                     {"handle": live}, {"handle": throttled},
                     {"handle": "x" * 321 + "@example.edu"}):
            r = self.client.post("/m/code", data=data)
            self.assertEqual(r.headers["content-length"], str(len(r.content)))
            answers.add(self._answer(r))
        self.assertEqual(len(answers), 1, "the acknowledgment differs by "
                         "handle: it tells which handles are on file")
        self.assertEqual(next(iter(answers))[0], 200)
        sent = [e[0] for e in list(fake_wire.OUTBOX)[before:]]
        self.assertEqual(sorted(sent), sorted([sms, email]))

    def test_F04_POST_m_code_verify_refuses_with_the_ONE_refusal(self):
        _, h, _ = self._member("sms")
        code = self._issue(h)
        wrong = f"{(int(code) + 1) % 10 ** 6:06d}"
        _, throttled, _ = self._member("sms")
        self._issue(throttled)
        self._plant_failed(throttled)
        for data in ({"handle": h, "code": wrong},
                     {"handle": UNMATCHED, "code": code},
                     {"handle": h, "code": "12ab56"},
                     {"handle": throttled, "code": self._code_of(throttled)}):
            with self.subTest(data=data):
                r = self.client.post("/m/code/verify", data=data)
                self.assertEqual(self._answer(r), self._refused())

    # ── W2 F06 (V06) ────────────────────────────────────────────────────
    def test_F06_a_SPENT_code_opens_nothing_and_a_new_one_works(self):
        ref, h, _ = self._member("sms")
        code = self._issue(h)
        self.assertEqual(self._verify(h, code)[0], ref)
        self.assertIsNone(self._verify(h, code, "203.0.113.11"),
                          "the right code opened twice: replay")
        r = self.client.post("/m/code/verify", data={"handle": h, "code": code})
        self.assertEqual(self._answer(r), self._refused())
        again = self._issue(h, "203.0.113.12")
        self.assertNotEqual(self._sent_to(h)[-1], self._sent_to(h)[0])
        self.assertEqual(self._verify(h, again, "203.0.113.12")[0], ref)

    def test_F06_an_EXPIRED_code_opens_nothing(self):
        _, h, cid = self._member("sms")
        code = self._issue(h)
        self._expire(cid)
        self.assertIsNone(self._verify(h, code), "an expired code opened")

    def test_F06_a_WRONG_code_and_ANOTHER_members_code_open_nothing(self):
        _, a, _ = self._member("sms")
        _, b, _ = self._member("sms")
        code_a = self._issue(a)
        self._issue(b)
        self.assertIsNone(self._verify(a, f"{(int(code_a) + 1) % 10 ** 6:06d}"))
        self.assertIsNone(self._verify(b, code_a, "203.0.113.13"))

    def test_F06_a_DEAD_code_opens_nothing_and_after_expiry_a_new_one_works(self):
        ref, h, cid = self._member("sms")
        code = self._issue(h)
        wrong = f"{(int(code) + 1) % 10 ** 6:06d}"
        for i in range(member_door.ATTEMPTS):
            self.assertIsNone(self._verify(h, wrong, f"203.0.113.{20 + i}"))
        self.assertIsNone(self._verify(h, code, "203.0.113.30"),
                          "the right code opened after ATTEMPTS wrong tries")
        self._expire(cid)
        fresh_code = self._issue(h, "203.0.113.31")
        self.assertEqual(self._verify(h, fresh_code, "203.0.113.31")[0], ref)

    # ── W3 F07 (V05) ────────────────────────────────────────────────────
    def test_F07_two_CONCURRENT_verifies_make_ONE_success(self):
        ref, h, cid = self._member("sms")
        code = self._issue(h)
        got, pids = [], []

        def b_side():
            with psycopg.connect(self.db_util.DSN, autocommit=True) as c:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "false)", (self.T1,))
                pids.append(c.info.backend_pid)
                got.append(member_code.verify(c, self.T1, h, code,
                                              "203.0.113.41"))

        with psycopg.connect(self.db_util.DSN, autocommit=True) as a:
            with a.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.T1,))
            with a.transaction():
                first = member_code.verify(a, self.T1, h, code, "203.0.113.40")
                t = threading.Thread(target=b_side)
                t.start()
                self.assertTrue(self._await_lock(pids, t), "B was never seen "
                                "waiting on A's row lock: the race never ran")
        t.join(timeout=15)
        self.assertFalse(t.is_alive(), "B never returned")
        self.assertEqual(first, (ref, False))
        self.assertEqual(got, [None], "two concurrent verifies both opened")
        self.assertEqual([r[0] is not None for r in self._rows(cid)], [True])

    # ── W4 F18 ──────────────────────────────────────────────────────────
    def test_F18_no_code_handle_or_MAC_reaches_any_log(self):
        _, h, cid = self._member("sms")
        records = []

        class Keep(logging.Handler):
            def emit(self, record):
                records.append(record)

        keep, root = Keep(logging.DEBUG), logging.getLogger()
        old = root.level
        root.addHandler(keep)
        root.setLevel(logging.DEBUG)
        try:
            self.client.post("/m/code", data={"handle": h})
            code = self._code_of(h)
            self.client.post("/m/code/verify", data={"handle": h,
                                                     "code": "000000"})
            self.client.post("/m/code/verify", data={"handle": h,
                                                     "code": code})
            self.client.post("/m/code/verify", data={"handle": h,
                                                     "code": code})
            with mock.patch.object(member_code.session, "_conn",
                                   side_effect=psycopg.OperationalError("x")):
                r = self.client.post("/m/code/verify", data={"handle": h,
                                                             "code": code})
            self.assertEqual(self._answer(r), self._refused())
        finally:
            root.removeHandler(keep)
            root.setLevel(old)
        t = member_code._canon(self.T1)
        secrets_ = [code, h, h.lstrip("+"),
                    member_code._mac(member_code._CONTACT, t, cid).hex(),
                    member_code._mac(member_code._CODE, t, cid, code).hex()]
        self.assertTrue(records, "nothing was captured: the handler is blind")
        for rec in records:
            text = f"{rec.getMessage()} {rec.args!r} {rec.msg!r}"
            for s in secrets_:
                self.assertNotIn(s, text, "a code, handle or MAC was logged")

    def test_F18_the_table_has_NO_plaintext_column_and_its_CHECKs_by_name(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT column_name FROM information_schema.columns "
                        "WHERE table_schema = 'intake_meta' AND table_name = "
                        "'member_door_codes' ORDER BY ordinal_position")
            cols = [r[0] for r in cur.fetchall()]
        self.assertEqual(cols, ["code_id", "tenant_id", "contact_mac",
                                "code_mac", "expires_at", "spent_at",
                                "attempts"])
        ok = b"\x01" * 32
        for cmac, kmac, att, name in (
                (b"\x01" * 31, ok, 0, "member_door_codes_contact_mac_is_32_bytes"),
                (ok, b"\x01" * 31, 0, "member_door_codes_code_mac_is_32_bytes"),
                (ok, ok, -1, "member_door_codes_attempts_not_negative")):
            with self.subTest(name=name):
                with self.assertRaises(psycopg.errors.CheckViolation) as cm:
                    with self.conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO intake_meta.member_door_codes "
                            "(tenant_id, contact_mac, code_mac, expires_at, "
                            "attempts) VALUES (%s, %s, %s, now(), %s)",
                            (self.T1, cmac, kmac, att))
                self.assertEqual(cm.exception.diag.constraint_name, name)

    # ── W5 F01 and L-3 ──────────────────────────────────────────────────
    def _fictional_again(self):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = true "
                        "WHERE tenant_id = %s", (self.T1,))

    def test_F01_a_campus_that_is_NOT_fictional_gets_one_empty_404(self):
        _, h, cid = self._member("sms")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = false "
                        "WHERE tenant_id = %s", (self.T1,))
        self.addCleanup(self._fictional_again)
        before = len(fake_wire.OUTBOX)
        answers = set()
        for handle in (h, UNMATCHED):
            answers.add(self._answer(self.client.get("/m/code")))
            answers.add(self._answer(self.client.post(
                "/m/code", data={"handle": handle})))
            answers.add(self._answer(self.client.post(
                "/m/code/verify", data={"handle": handle, "code": "123456"})))
        self.assertEqual(len(answers), 1, "a campus that is not fictional "
                         "answered something other than one constant")
        status, headers, body = next(iter(answers))
        self.assertEqual((status, body), (404, b""))
        for k, v in member_door._PAGE_HEADERS.items():
            self.assertIn((k.lower(), v), headers)
        self.assertEqual(len(fake_wire.OUTBOX), before)
        self.assertEqual(self._rows(cid), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM intake_meta.member_door_attempts "
                        "WHERE tenant_id = %s AND throttle_key IN (%s, %s)",
                        (self.T1, member_door.throttle_key(h, SRC),
                         member_door.throttle_key(UNMATCHED, SRC)))
            self.assertEqual(cur.fetchone()[0], 0)

    def test_F01_the_FAKE_WIRE_refuses_a_campus_that_is_not_fictional(self):
        from packages.spine.notify.provider import SendRefused
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = false "
                        "WHERE tenant_id = %s", (self.T1,))
            self.addCleanup(self._fictional_again)
            wire = fake_wire.FakeWire(cur, self.T1)
        before = len(fake_wire.OUTBOX)
        with self.assertRaises(SendRefused):
            wire.send(endpoint="+12025550101", body="x", client_ref="r")
        self.assertEqual(len(fake_wire.OUTBOX), before)
        self.assertEqual(fake_wire.FakeWire.wire, "fake")

    # ── W6 A21 (L-7) ────────────────────────────────────────────────────
    def _fresh(self, ref, cid):
        with self.conn.cursor() as cur:
            return member_code.fresh(cur, self.T1, ref, cid)

    def test_A21_a_text_after_the_binding_began_is_FRESH_and_none_is_stale(self):
        ref, h, cid = self._member("sms")
        self.assertFalse(self._fresh(ref, cid), "no text, yet fresh")
        code = self._issue(h)
        r = self.client.post("/m/code/verify", data={"handle": h, "code": code})
        self.assertEqual(r.content, member_code._STALE_PAGE.encode("utf-8"))
        self._text(h)
        self.assertTrue(self._fresh(ref, cid))
        code = self._issue(h)
        r = self.client.post("/m/code/verify", data={"handle": h, "code": code})
        self.assertEqual((r.status_code, r.content),
                         (200, member_code._FRESH_PAGE.encode("utf-8")))

    def test_A21_the_FRESHNESS_boundary(self):
        ref, h, cid = self._member("sms", bound=timedelta(days=90))
        rid = self._text(h)
        # the literal 30 days: a moved window must red here (S13)
        self._age(rid, timedelta(days=30) + timedelta(hours=1))
        self.assertFalse(self._fresh(ref, cid), "a text older than the "
                         "window counted")
        self._age(rid, timedelta(days=30) - timedelta(hours=1))
        self.assertTrue(self._fresh(ref, cid), "a text inside the window "
                        "did not count")

    def test_A21_a_text_from_the_PREVIOUS_holder_is_stale(self):
        ref, h, cid = self._member("sms", bound=timedelta(days=1))
        rid = self._text(h)
        self._age(rid, timedelta(days=2))
        self.assertFalse(self._fresh(ref, cid), "a text sent before this "
                         "member held the number made her fresh")

    def test_A21_a_WEB_report_naming_the_endpoint_is_stale(self):
        ref, h, cid = self._member("sms")
        r = self.client.post("/api/reports", json={
            "reporter_ref": h, "content_text": "the west door sticks"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertFalse(self._fresh(ref, cid), "a self-asserted web "
                         "reporter_ref made a contact fresh")

    def test_A21_an_EMAIL_contact_is_never_fresh(self):
        ref, email, cid = self._member("email")
        rid = self._text(next(_NUMBERS))
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET reporter_ref = %s WHERE "
                        "tenant_id = %s AND report_id = %s",
                        (email, self.T1, rid))
        self.assertFalse(self._fresh(ref, cid))

    def test_A21_a_text_on_ANOTHER_campus_is_stale(self):
        ref, h, cid = self._member("sms")
        with mock.patch.dict(os.environ, SPINE_TENANT_ID=self.T2):
            r = self.client.post("/webhooks/sms/inbound", json={
                "from_number": h, "body": "The north gate is jammed."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertFalse(self._fresh(ref, cid))

    # ── W9 (b)(c) ───────────────────────────────────────────────────────
    def test_200_codes_are_six_ASCII_digits_and_other_digits_are_refused(self):
        # the code as the message carries it, read by the message's own words
        head, tail = member_code.CODE_MESSAGE.split("{code}")
        sent = re.compile(re.escape(head) + "(.*?)" +
                          re.escape(tail.split("{minutes}")[0]))
        for drawn, want in ((1234, "001234"), (987654, "987654")):
            ref, h, _ = self._member("sms")
            with mock.patch.object(member_code.secrets, "randbelow",
                                   return_value=drawn) as draw:
                self._issue(h)
            self.assertEqual(draw.call_args_list,
                             [mock.call(10 ** member_code.CODE_DIGITS)])
            self.assertEqual(sent.match(self._sent_to(h)[-1][2])[1], want,
                             "the code sent is not the value drawn")
            self.assertEqual(self._verify(h, want)[0], ref)
        for _ in range(200):
            _, e, _ = self._member("email")
            self._issue(e)
            self.assertRegex(sent.match(self._sent_to(e)[-1][2])[1],
                             r"\A[0-9]{6}\Z")
        ref, h, _ = self._member("sms")
        code = self._issue(h)
        for alt in (0x0660, 0xFF10):
            other = "".join(chr(alt + int(d)) for d in code)
            self.assertIsNone(self._verify(h, other, "203.0.113.50"))
        self.assertEqual(self._verify(h, f" {code} ", "203.0.113.51")[0], ref)

    # ── W12 (L-6) ───────────────────────────────────────────────────────
    def test_the_lock_is_ONE_per_campus_however_it_is_spelled(self):
        for spelling in ("{%s}" % self.T1, self.T1.replace("-", "")):
            with self.subTest(spelling=spelling):
                k = self._plant_failed(f"m{uuid.uuid4().hex[:8]}@example.edu",
                                       n=4)
                got, pids = [], []

                def b_side():
                    with psycopg.connect(self.db_util.DSN) as c:
                        with c.cursor() as cur:
                            cur.execute("SELECT set_config('app.tenant_id', "
                                        "%s, false)", (self.T1,))
                            pids.append(c.info.backend_pid)
                            got.append(member_door.admit(cur, spelling, k))
                        c.rollback()

                with psycopg.connect(self.db_util.DSN) as a:
                    with a.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, "
                                    "false)", (self.T1,))
                        self.assertTrue(member_door.admit(cur, self.T1, k))
                        t = threading.Thread(target=b_side)
                        t.start()
                        self.assertTrue(self._await_lock(pids, t), "B was "
                                        "never seen waiting on A's advisory "
                                        "lock: the race never ran")
                        member_door.record(cur, self.T1, k, "failed")
                    a.commit()
                t.join(timeout=15)
                self.assertEqual(got, [False], "a second spelling of the "
                                 "campus took a second lock: the bound raced")

    # ── W13 the documented flow ─────────────────────────────────────────
    def test_the_DOCUMENTED_flow_from_form_to_page(self):
        form = self.client.get("/m/code")
        self.assertEqual(form.status_code, 200)
        self.assertIn('action="/m/code"', form.text)
        self.assertIn(receipt_door.NOT_SEATED, form.text)
        _, h, _ = self._member("sms")
        self._text(h)
        ack = self.client.post("/m/code", data={"handle": h})
        self.assertIn('action="/m/code/verify"', ack.text)
        code = self._code_of(h)
        ok = self.client.post("/m/code/verify", data={"handle": h,
                                                      "code": code})
        self.assertEqual(ok.content, member_code._FRESH_PAGE.encode("utf-8"))
        replay = self.client.post("/m/code/verify", data={"handle": h,
                                                          "code": code})
        unknown = self.client.post("/m/code/verify", data={
            "handle": UNMATCHED, "code": code})
        self.assertEqual(self._answer(replay), self._refused())
        self.assertEqual(self._answer(unknown), self._refused())
        _, h2, _ = self._member("sms")
        self.client.post("/m/code", data={"handle": h2})
        stale = self.client.post("/m/code/verify", data={
            "handle": h2, "code": self._code_of(h2)})
        self.assertEqual(stale.content, member_code._STALE_PAGE.encode("utf-8"))


    # ── W7 F05 (L-8) ────────────────────────────────────────────────────
    def test_F05_at_most_ATTEMPTS_wrong_codes_per_contact_across_sources(self):
        ref, h, cid = self._member("sms")
        code = self._issue(h)
        wrong = f"{(int(code) + 1) % 10 ** 6:06d}"
        for src in ("203.0.113.60", "203.0.113.61", "203.0.113.62"):
            for _ in range(2):
                self.assertIsNone(self._verify(h, wrong, src))
        self.assertEqual([r[1] for r in self._rows(cid)],
                         [member_door.ATTEMPTS], "more than ATTEMPTS wrong "
                         "codes were judged against one contact's code")
        self.assertIsNone(self._verify(h, code, "203.0.113.63"))
        before = len(self._sent_to(h))
        self._issue(h, "203.0.113.64")
        self.assertEqual(len(self._sent_to(h)), before, "a new code was "
                         "sent while the dead one was unexpired: guessing "
                         "restarts at once")
        self._expire(cid)
        self._issue(h, "203.0.113.64")
        self.assertEqual(len(self._sent_to(h)), before + 1)

    def test_F05_the_handle_source_throttle_holds_with_no_live_code(self):
        ref, h, _ = self._member("sms")
        for _ in range(member_door.ATTEMPTS):
            self.assertIsNone(self._verify(h, "000000", "203.0.113.70"))
        code = self._issue(h, "203.0.113.71")
        k = member_door.throttle_key(h, "203.0.113.70")
        self.assertIsNone(self._verify(h, code, "203.0.113.70"),
                          "a throttled handle+source judged a proof")
        with self.conn.cursor() as cur:
            cur.execute("SELECT outcome FROM intake_meta.member_door_attempts "
                        "WHERE tenant_id = %s AND throttle_key = %s "
                        "ORDER BY attempted_at DESC LIMIT 1", (self.T1, k))
            self.assertEqual(cur.fetchone()[0], "throttled")
        self.assertEqual(self._verify(h, code, "203.0.113.72")[0], ref)

    # ── W8 one live code per contact, raced ─────────────────────────────
    def test_two_CONCURRENT_requests_make_ONE_code_and_ONE_message(self):
        _, h, cid = self._member("sms")
        pids = []

        def b_side():
            with psycopg.connect(self.db_util.DSN, autocommit=True) as c:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "false)", (self.T1,))
                    wire = fake_wire.FakeWire(cur, self.T1)
                pids.append(c.info.backend_pid)
                member_code.issue(c, self.T1, h, "203.0.113.81", wire)

        with psycopg.connect(self.db_util.DSN, autocommit=True) as a:
            with a.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.T1,))
                wire = fake_wire.FakeWire(cur, self.T1)
            with a.transaction():
                member_code.issue(a, self.T1, h, "203.0.113.80", wire)
                t = threading.Thread(target=b_side)
                t.start()
                self.assertTrue(self._await_lock(pids, t), "B was never seen "
                                "waiting on A's uncommitted code: the race "
                                "never ran")
        t.join(timeout=15)
        self.assertFalse(t.is_alive(), "B never returned")
        self.assertEqual(len(self._rows(cid)), 1, "two live codes for one "
                         "contact")
        self.assertEqual(len(self._sent_to(h)), 1, "two messages")

    # ── W10 the first statement; the framework never answers ────────────
    def _recording(self, seen):
        from contextlib import contextmanager
        real = member_code.session._conn

        class Cur:
            def __init__(s, c):
                s._c = c

            def __enter__(s):
                s._c.__enter__()
                return s

            def __exit__(s, *a):
                return s._c.__exit__(*a)

            def execute(s, q, params=None):
                seen.append(q)
                return s._c.execute(q, params)

            def __getattr__(s, n):
                return getattr(s._c, n)

        class Conn:
            def __init__(s, c):
                s._c = c

            def cursor(s):
                return Cur(s._c.cursor())

            def __getattr__(s, n):
                return getattr(s._c, n)

        @contextmanager
        def conn():
            with real() as c:
                yield Conn(c)
        return mock.patch.object(member_code.session, "_conn", conn)

    def test_each_route_reads_the_campus_flag_FIRST(self):
        _, h, _ = self._member("sms")
        calls = (lambda: self.client.get("/m/code"),
                 lambda: self.client.post("/m/code", data={"handle": h}),
                 lambda: self.client.post("/m/code/verify", data={
                     "handle": h, "code": "123456"}))
        for fictional in (True, False):
            if not fictional:
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.tenants SET synthetic = false "
                                "WHERE tenant_id = %s", (self.T1,))
                self.addCleanup(self._fictional_again)
            for call in calls:
                seen = []
                with self._recording(seen):
                    call()
                with self.subTest(fictional=fictional, first=seen[:1]):
                    self.assertEqual(seen[:1], [member_code._SYNTHETIC])
                    if not fictional:
                        self.assertEqual(seen, [member_code._SYNTHETIC])

    def test_the_FRAMEWORK_never_answers_on_these_routes(self):
        ack = (200, member_code._ACK_PAGE.encode("utf-8"))
        for path in ("/m/code", "/m/code/verify"):
            for kw in ({"content": b"\xff\xfehandle=\xff"},
                       {"json": {"handle": UNMATCHED, "code": "123456"}},
                       {"content": b""}):
                with self.subTest(path=path, kw=kw):
                    r = self.client.post(path, **kw)
                    if path == "/m/code/verify":
                        self.assertEqual(self._answer(r), self._refused())
                        continue
                    self.assertEqual((r.status_code, r.content), ack)
                    for k, v in member_door._PAGE_HEADERS.items():
                        self.assertEqual(r.headers.get(k), v)

    # ── W11 F16 ─────────────────────────────────────────────────────────
    def test_F16_reports_and_the_911_redirect_never_wait_on_this_door(self):
        boom = mock.Mock(side_effect=RuntimeError("the code door is down"))
        client = self.TC(self.api.app, raise_server_exceptions=False)
        self.addCleanup(client.close)
        with mock.patch.object(member_door, "admit", boom), \
                mock.patch.object(member_door, "record", boom), \
                mock.patch.object(member_code, "issue", boom), \
                mock.patch.object(member_code, "verify", boom):
            r = client.post("/api/reports", json={
                "reporter_ref": f"r{uuid.uuid4().hex[:8]}@example.edu",
                "content_text": f"the south ramp rail {uuid.uuid4().hex[:6]} "
                                "is loose"})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["disposition"], "admitted", r.text)
            r = client.post("/webhooks/sms/inbound", json={
                "from_number": next(_NUMBERS), "body": "911"})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertTrue(r.json()["emergency_redirect"], r.text)

    # ── W14 L-8: the bound is per code; the ceiling a denial ────────────
    def test_L8_the_BOUND_is_per_code_and_the_CEILING_is_a_denial_never_access(
            self):
        ref, h, cid = self._member("sms")
        hers, n = "203.0.113.120", itertools.count(1)
        for cycle in range(3):
            with self.subTest(cycle=cycle):
                before = len(self._sent_to(h))
                code = self._issue(h, f"2001:db8::{next(n):x}")
                self.assertEqual(len(self._sent_to(h)), before + 1,
                                 "one request did not send one new code")
                wrong = f"{(int(code) + 1) % 10 ** 6:06d}"
                for i in range(member_door.ATTEMPTS + 1):
                    self.assertIsNone(self._verify(
                        h, wrong, f"2001:db8::{next(n):x}"), "a guess opened")
                    self.assertEqual(
                        [r[1] for r in self._rows(cid)],
                        [min(i + 1, member_door.ATTEMPTS)], "one code judged "
                        "more than ATTEMPTS wrong codes")
                self.assertIsNone(self._verify(h, code, hers),
                                  "her right code opened a burned code")
                sent = len(self._sent_to(h))
                self._issue(h, hers)
                self.assertEqual(len(self._sent_to(h)), sent, "her own "
                                 "request sent a code while the burned one "
                                 "lived")
                self._expire(cid)
        before = len(self._sent_to(h))
        code = self._issue(h, hers)
        self.assertEqual(len(self._sent_to(h)), before + 1)
        self.assertEqual(self._verify(h, code, hers)[0], ref, "once he "
                         "stops, her own code opens")
        # two contacts, two bounds: one live code for each
        ref2, sms, cid_s = self._member("sms")
        email = f"m{uuid.uuid4().hex[:8]}@example.edu"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s, %s, 'email', %s, "
                        "'sis.contacts', now() - interval '60 days', "
                        "now() - interval '60 days') RETURNING contact_id",
                        (self.T1, ref2, email))
            cid_e = str(cur.fetchone()[0])
        self._issue(sms, "203.0.113.121")
        self._issue(email, "203.0.113.121")
        self.assertEqual([len(self._rows(c)) for c in (cid_s, cid_e)], [1, 1])

    # ── W15 F04: every failure answers the one refusal (L-10) ───────────
    def _failing(self, mode, nth):
        """`_recording`'s wrapper, failing the route at its nth tenancy-guard
        statement: a `QueryCanceled` raised in its place, or the route's own
        backend terminated just before it. Returns the patch and a counter
        of the guard statements seen."""
        from contextlib import contextmanager
        real, seen, admin = member_code.session._conn, [0], self.conn

        class Cur:
            def __init__(s, c, conn):
                s._c, s._conn = c, conn

            def __enter__(s):
                s._c.__enter__()
                return s

            def __exit__(s, *a):
                return s._c.__exit__(*a)

            def execute(s, q, params=None):
                if q == "SELECT spine.current_tenant()":
                    seen[0] += 1
                    if seen[0] == nth and mode == "cancel":
                        raise psycopg.errors.QueryCanceled(
                            "canceling statement due to statement timeout")
                    if seen[0] == nth and mode == "terminate":
                        with admin.cursor() as a:
                            a.execute("SELECT pg_terminate_backend(%s, 5000)",
                                      (s._conn.info.backend_pid,))
                return s._c.execute(q, params)

            def __getattr__(s, name):
                return getattr(s._c, name)

        class Conn:
            def __init__(s, c):
                s._c = c

            def cursor(s):
                return Cur(s._c.cursor(), s._c)

            def __getattr__(s, name):
                return getattr(s._c, name)

        @contextmanager
        def conn():
            with real() as c:
                yield Conn(c)
        return mock.patch.object(member_code.session, "_conn", conn), seen

    def test_F04_every_FAILURE_on_a_code_door_route_answers_the_ONE_refusal(
            self):
        records = []

        class Keep(logging.Handler):
            def emit(self, record):
                records.append(record)

        client = self.TC(self.api.app, raise_server_exceptions=False,
                         client=("203.0.113.90", 50000))
        self.addCleanup(client.close)
        keep, root = Keep(logging.DEBUG), logging.getLogger()
        self.addCleanup(root.setLevel, root.level)
        self.addCleanup(root.removeHandler, keep)
        root.addHandler(keep)
        root.setLevel(logging.DEBUG)
        verify = "POST /m/code/verify"
        cases = [("cancel", n, url) for url in ("POST /m/code", verify)
                 for n in (1, 2, 3)]
        cases += [("terminate", 1, "POST /m/code"), ("terminate", 1, verify),
                  ("terminate", 2, verify), ("act", 0, "POST /m/code"),
                  ("act", 0, verify), ("conn", 0, "GET /m/code"),
                  ("conn", 0, "POST /m/code")]
        secrets_ = []
        for mode, nth, url in cases:
            for matched in (True, False):
                _, h, cid = self._member("sms")
                code = (self._issue(h, "203.0.113.91") if url == verify
                        else "123456")
                t = member_code._canon(self.T1)
                secrets_ += [h, h.lstrip("+"), code, member_code._mac(
                    member_code._CONTACT, t, cid).hex(), member_code._mac(
                    member_code._CODE, t, cid, code).hex()]
                data = {"handle": h if matched else UNMATCHED, "code": code}
                if mode in ("cancel", "terminate"):
                    patch, seen = self._failing(mode, nth)
                elif mode == "act":
                    patch, seen = mock.patch.object(
                        member_code, "contact_on_file",
                        side_effect=RuntimeError("the act failed")), None
                else:
                    patch, seen = mock.patch.object(
                        member_code.session, "_conn",
                        side_effect=psycopg.OperationalError("gone")), None
                before, mark = len(fake_wire.OUTBOX), len(records)
                with self.subTest(mode=mode, nth=nth, url=url,
                                  matched=matched):
                    method, path = url.split()
                    with patch as p:
                        r = (client.get(path) if method == "GET"
                             else client.post(path, data=data))
                    if seen is None:
                        self.assertTrue(p.called, "the failure never fired")
                    else:
                        self.assertEqual(seen[0], nth, "the failure never "
                                         "fired at that guard statement")
                    self.assertEqual(self._answer(r), self._refused(),
                                     r.content[:40])
                    self.assertEqual(len(fake_wire.OUTBOX), before)
                    if url == "POST /m/code":
                        self.assertEqual(self._rows(cid), [], "a failed "
                                         "request left a code behind")
                    if url == verify:
                        self.assertEqual([x[:2] for x in self._rows(cid)],
                                         [(None, 0)])
                    # the test client's own transport and event loop log
                    # too; only the server's records are the door's
                    server = [x for x in records[mark:] if not x.name
                              .startswith(("httpx", "httpcore", "asyncio"))]
                    self.assertLessEqual(len(server), 1, [
                        x.getMessage() for x in server])
        self.assertTrue(records, "nothing was captured: the handler is blind")
        for rec in records:
            text = f"{rec.getMessage()} {rec.args!r} {rec.msg!r}"
            for s in secrets_:
                self.assertNotIn(s, text, "a code, handle or MAC was logged")

    # ── W16 L-12: an unjudgeable code burns nothing ─────────────────────
    def test_an_UNJUDGEABLE_code_burns_nothing_and_the_right_code_still_opens(
            self):
        _, h, cid = self._member("sms")
        code = self._issue(h)
        sent = ("", code[:5], code + "0",
                "".join(chr(0x0660 + int(d)) for d in code),
                "".join(chr(0xFF10 + int(d)) for d in code),
                "1" * (member_code._LONGEST + 1))
        for i, value in enumerate(sent):
            src = f"203.0.113.{100 + i}"
            client = self.TC(self.api.app, client=(src, 50000))
            self.addCleanup(client.close)
            with self.subTest(value=value[:8], length=len(value)):
                r = client.post("/m/code/verify",
                                data={"handle": h, "code": value})
                self.assertEqual(self._answer(r), self._refused())
                self.assertEqual([x[1] for x in self._rows(cid)], [0],
                                 "an unjudgeable submission was counted "
                                 "against her code")
                with self.conn.cursor() as cur:
                    cur.execute("SELECT outcome FROM intake_meta."
                                "member_door_attempts WHERE tenant_id = %s "
                                "AND throttle_key = %s", (self.T1,
                                member_door.throttle_key(h, src)))
                    self.assertEqual([x[0] for x in cur.fetchall()],
                                     ["failed"])
        client = self.TC(self.api.app, client=("203.0.113.110", 50000))
        self.addCleanup(client.close)
        r = client.post("/m/code/verify", data={"handle": h, "code": code})
        self.assertEqual((r.status_code, r.content),
                         (200, member_code._STALE_PAGE.encode("utf-8")))

    # ── W17 L-13: the code message carries the mark ─────────────────────
    def test_the_code_message_carries_the_MARK_in_SUBJECT_and_BODY(self):
        _, email, _ = self._member("email")
        _, sms, _ = self._member("sms")
        self._issue(email)
        self._issue(sms)
        (e,), (s,) = self._sent_to(email), self._sent_to(sms)
        self.assertTrue(e[1].startswith(member_code.CODE_SUBJECT), e[1])
        self.assertTrue(e[1].endswith(receipt_door.NOT_SEATED), "the e-mail "
                        "subject, a member-read sentence, carries no mark")
        for entry in (e, s):
            self.assertTrue(entry[2].endswith(receipt_door.NOT_SEATED),
                            "the code message's body carries no mark")


if __name__ == "__main__":
    unittest.main()
