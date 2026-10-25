# MD-2 · THE MEMBER DOOR'S ONE REFUSAL AND ITS THROTTLE. RED-FIRST (maker
# 6609, stream C). Each witness is named for the failure it refuses:
#
#   W1 F04 enumeration by status/headers/body  (S1 a per-handle parameter;
#                                               S2 a per-call token)
#   W2 the key forgets normalization           (S3 key the raw handle)
#   W3 F05 unbounded guessing                  (S4 ATTEMPTS 6; S5 WINDOW 16)
#   W4 F05 the bound races                     (S6 drop the advisory lock)
#   W5 the retention clock is not enforced     (S7 drop the prune)
#   W6 the table holds a raw handle or an
#      unknown outcome or a short key          (S8 a source column;
#                                               S9 drop the outcome CHECK)
#   W7 the one tenancy guard is not called     (S10 delete the guard call)
#   W8 F16 a report is throttled               (S11 gate create_report)
#   W9 F04 the door sequence tells matched
#      from unmatched                          (S2 again)
#
# MD-2 has no route. Its flow is W9's door sequence on the worker's own
# Postgres, and W8(b) through the real `POST /api/reports`. The 12-cell
# AC-13 run is MD-8's; nothing here claims an AC-13 cell green.
#
# This suite connects as `postgres`, which bypasses RLS; the RLS proof for
# the new table is test_rls_probe and db-apply (test_member_identity's
# reason). psycopg is imported INSIDE the database class; member_door (and
# through it fastapi's response class) inside each class that reads it, so
# the import scan's class imports without either.
import ast
import inspect
import pathlib
import re
import sys
import threading
import time
import unittest
import uuid
from datetime import timedelta

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

TARGET = "packages.spine.api.member_door"


def _load():
    global member_door, receipt_door, ride_back
    from packages.spine import ride_back
    from packages.spine.api import member_door, receipt_door


def _importers(files):
    """(rel, line) of every Import/ImportFrom of member_door, in every
    spelling (absolute, `from … import member_door`, relative), outside
    `packages/spine/api/member_*.py`."""
    hits = []
    for rel, src in files:
        name = rel.rsplit("/", 1)[-1]
        if rel.startswith("packages/spine/api/member_") and name.endswith(".py"):
            continue
        pkg = rel.split("/")[:-1]
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Import):
                mods = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                base = pkg[:len(pkg) - node.level + 1] if node.level else []
                full = ".".join(base + ([node.module] if node.module else []))
                mods = [full] + [f"{full}.{a.name}" for a in node.names]
            else:
                continue
            if any(m == TARGET or m.startswith(TARGET + ".") for m in mods):
                hits.append(f"{rel}:{node.lineno}")
    return hits


class TheOneRefusal(unittest.TestCase):
    """W1 (a)-(c): one status, one header set, one body (F04)."""

    @classmethod
    def setUpClass(cls):
        _load()

    def test_F04_refused_takes_NO_parameter_a_handle_could_ride_in(self):
        self.assertEqual(dict(inspect.signature(member_door.refused).parameters),
                         {}, "refused() takes a parameter: an answer that "
                         "can vary by what is on file can enumerate it")

    def test_F04_two_refusals_are_the_SAME_status_headers_and_bytes(self):
        a, b = member_door.refused(), member_door.refused()
        self.assertEqual((a.status_code, b.status_code), (404, 404))
        self.assertEqual(dict(a.headers), dict(b.headers))
        for k, v in member_door._PAGE_HEADERS.items():
            self.assertEqual(a.headers[k], v)
        self.assertEqual(a.body, b.body, "two refusals differ in their bytes")
        self.assertEqual(a.headers["content-length"], str(len(a.body)))

    def test_the_body_carries_SAFETY_the_mark_and_each_DRAFT_unseated(self):
        body = member_door.refused().body.decode("utf-8")
        self.assertIn(ride_back.SAFETY, body)
        self.assertEqual(body.count(ride_back.DRAFT_MARK), 1)
        for d in (member_door.TITLE, member_door.MESSAGE):
            with self.subTest(draft=d):
                self.assertRegex(body, re.escape(d) + r" (<small>)?"
                                 + re.escape(receipt_door.NOT_SEATED))


class TheKey(unittest.TestCase):
    """W2: the throttle key is an HMAC of the NORMALIZED handle + source."""

    @classmethod
    def setUpClass(cls):
        _load()

    def K(self, handle, source):
        return member_door.throttle_key(handle, source)

    def test_the_key_is_32_bytes_and_deterministic(self):
        k = self.K("ann.lee@example.edu", "203.0.113.5")
        self.assertIsInstance(k, bytes)
        self.assertEqual(len(k), 32)
        self.assertEqual(k, self.K("ann.lee@example.edu", "203.0.113.5"))

    def test_phone_spellings_that_normalize_equal_give_ONE_key(self):
        keys = {self.K(raw, "s") for raw in (
            "+12025550143", "(202) 555-0143", "202.555.0143", "2025550143")}
        self.assertEqual(len(keys), 1, "one phone, many spellings, many "
                         "keys: the throttle resets by re-spelling")

    def test_V02_local_part_case_splits_the_key_domain_case_does_not(self):
        self.assertNotEqual(self.K("Ann.Lee@example.edu", "s"),
                            self.K("ann.lee@example.edu", "s"))
        self.assertEqual(self.K("Ann.Lee@EXAMPLE.EDU", "s"),
                         self.K("Ann.Lee@example.edu", "s"))

    def test_another_source_gives_another_key(self):
        self.assertNotEqual(self.K("+12025550143", "203.0.113.5"),
                            self.K("+12025550143", "203.0.113.6"))

    def test_a_MALFORMED_handle_still_gets_a_key_no_normalized_one_shares(self):
        good = {self.K(h, "s") for h in ("+12025550143", "ann.lee@example.edu")}
        for raw in (None, 42, b"+12025550143", "", "a@b@example.edu",
                    "+12025550143\x00"):
            with self.subTest(raw=raw):
                k = self.K(raw, "s")
                self.assertEqual(len(k), 32)
                self.assertNotIn(k, good)

    def test_the_key_is_DOMAIN_separated(self):
        import hashlib
        import hmac
        from packages.spine.api import session
        msg = (b"normalized\x00" + (12).to_bytes(4, "big") + b"+12025550143"
               + (1).to_bytes(4, "big") + b"s")
        self.assertEqual(self.K("+12025550143", "s"), hmac.new(
            session._secret(), member_door._DOMAIN + msg,
            hashlib.sha256).digest())
        self.assertNotEqual(self.K("+12025550143", "s"), hmac.new(
            session._secret(), msg, hashlib.sha256).digest())


class OnlyTheMemberDoorImportsIt(unittest.TestCase):
    """W8(a) (F16): no report, redirect or other path imports the
    throttle; only `packages/spine/api/member_*.py` may."""

    def test_F16_no_module_outside_the_member_door_imports_member_door(self):
        files = []
        for f in sorted((REPO / "packages" / "spine").rglob("*.py")):
            rel = f.relative_to(REPO).as_posix()
            if rel.startswith("packages/spine/tests/"):
                continue
            files.append((rel, f.read_text(encoding="utf-8")))
        self.assertGreater(len(files), 50, "the scan walked almost nothing")
        self.assertEqual(_importers(files), [], "a module outside the member "
                         "door imports its throttle: a report or emergency "
                         "redirect could be delayed (F16)")

    def test_the_scan_FLAGS_every_spelling_and_admits_a_member_module(self):
        planted = [
            ("packages/spine/intake/a.py",
             "from packages.spine.api import member_door\n"),
            ("packages/spine/intake/b.py",
             "from packages.spine.api.member_door import admit\n"),
            ("packages/spine/intake/c.py",
             "import packages.spine.api.member_door as md\n"),
            ("packages/spine/api/d.py", "from .member_door import refused\n"),
            ("packages/spine/api/e.py", "from . import member_door\n"),
            ("packages/spine/intake/f.py", "from ..api import member_door\n"),
        ]
        self.assertEqual(_importers(planted),
                         [f"{rel}:1" for rel, _ in planted])
        self.assertEqual(_importers([(
            "packages/spine/api/member_x.py",
            "from packages.spine.api import member_door\n")]), [])


class MemberDoorOnPostgres(unittest.TestCase):
    """W1(d), W3-W7, W8(b), W9 — the worker's own Postgres, and the app."""

    @classmethod
    def setUpClass(cls):
        global psycopg
        import os
        import psycopg
        _load()
        from packages.spine.tests import db_util
        cls.db_util = db_util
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

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.db_util.stop_db()

    def _key(self, source="203.0.113.5"):
        return member_door.throttle_key(
            f"m{uuid.uuid4().hex[:8]}@example.edu", source)

    def _plant(self, key, outcome, age=timedelta(0), tenant=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO intake_meta.member_door_attempts (tenant_id, "
                "throttle_key, outcome, attempted_at) VALUES "
                "(%s, %s, %s, now() - %s)", (tenant or self.T1, key, outcome,
                                             age))

    def _admit(self, key, tenant=None):
        with self.conn.cursor() as cur:
            if tenant:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant,))
            try:
                return member_door.admit(cur, tenant or self.T1, key)
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.T1,))

    # ── W1(d) ──────────────────────────────────────────────────────────
    def test_the_header_COPY_equals_the_apps_page_headers(self):
        from packages.spine.api import app as api
        self.assertEqual(member_door._PAGE_HEADERS, api._PAGE_HEADERS)

    # ── W3 ─────────────────────────────────────────────────────────────
    def test_F05_the_FIFTH_failure_closes_the_door(self):
        k = self._key()
        for _ in range(4):
            self._plant(k, "failed")
        self.assertTrue(self._admit(k), "four failures closed the door")
        self._plant(k, "failed")
        self.assertFalse(self._admit(k), "five failures in the window and "
                         "the door still judges a proof: unbounded guessing")

    def test_passed_and_throttled_rows_are_never_counted(self):
        k = self._key()
        for _ in range(4):
            self._plant(k, "failed")
        for _ in range(3):
            self._plant(k, "passed")
            self._plant(k, "throttled")
        self.assertTrue(self._admit(k))

    def test_F05_the_WINDOW_boundary(self):
        k = self._key()
        for _ in range(4):
            self._plant(k, "failed")
        self._plant(k, "failed", timedelta(minutes=15, seconds=1))
        self.assertTrue(self._admit(k), "a failure 15 min 1 s old counted")
        self._plant(k, "failed", timedelta(minutes=14, seconds=59))
        self.assertFalse(self._admit(k), "a failure 14 min 59 s old did not "
                         "count")

    def test_another_SOURCE_and_another_TENANT_do_not_count(self):
        handle = f"m{uuid.uuid4().hex[:8]}@example.edu"
        k = member_door.throttle_key(handle, "203.0.113.5")
        other = member_door.throttle_key(handle, "203.0.113.6")
        for _ in range(5):
            self._plant(other, "failed")
            self._plant(k, "failed", tenant=self.T2)
        self.assertTrue(self._admit(k))
        self.assertFalse(self._admit(k, tenant=self.T2))

    # ── W4 ─────────────────────────────────────────────────────────────
    def test_F05_the_bound_holds_under_CONCURRENCY(self):
        k = self._key()
        for _ in range(4):
            self._plant(k, "failed")
        got = []

        def b_side():
            with psycopg.connect(self.db_util.DSN) as c:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "false)", (self.T1,))
                    got.append(member_door.admit(cur, self.T1, k))
                c.rollback()

        with psycopg.connect(self.db_util.DSN) as a:
            with a.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.T1,))
                self.assertTrue(member_door.admit(cur, self.T1, k))
                t = threading.Thread(target=b_side)
                t.start()
                time.sleep(0.5)
                member_door.record(cur, self.T1, k, "failed")
            a.commit()
        t.join(timeout=15)
        self.assertFalse(t.is_alive(), "B never returned")
        self.assertEqual(got, [False], "B judged a sixth proof while A held "
                         "the fifth: the bound raced")

    # ── W5 ─────────────────────────────────────────────────────────────
    def test_the_RETENTION_clock_deletes_old_rows_of_THIS_campus_only(self):
        old, young, t2 = self._key(), self._key(), self._key()
        r = member_door.RETENTION
        self._plant(old, "failed", r + timedelta(minutes=1))
        self._plant(young, "failed", r - timedelta(minutes=1))
        self._plant(t2, "failed", r + timedelta(minutes=1), tenant=self.T2)
        with self.conn.cursor() as cur:
            member_door.record(cur, self.T1, self._key(), "passed")
            cur.execute("SELECT throttle_key FROM "
                        "intake_meta.member_door_attempts WHERE tenant_id "
                        "IN (%s, %s) AND throttle_key IN (%s, %s, %s)",
                        (self.T1, self.T2, old, young, t2))
            left = {bytes(row[0]) for row in cur.fetchall()}
        self.assertEqual(left, {young, t2}, "the retention clock kept an "
                         "expired row, deleted a live one, or crossed "
                         "campuses")

    # ── W6 ─────────────────────────────────────────────────────────────
    def test_the_table_holds_NO_raw_handle_or_address_column(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT column_name FROM information_schema.columns "
                        "WHERE table_schema = 'intake_meta' AND table_name = "
                        "'member_door_attempts' ORDER BY ordinal_position")
            cols = [r[0] for r in cur.fetchall()]
        self.assertEqual(cols, ["attempt_id", "tenant_id", "throttle_key",
                                "outcome", "attempted_at"])

    def test_an_unknown_outcome_and_a_short_key_are_refused_BY_NAME(self):
        for key, outcome, name in (
                (self._key(), "maybe", "member_door_attempts_outcome_known"),
                (b"\x00" * 31, "failed",
                 "member_door_attempts_key_is_32_bytes")):
            with self.subTest(name=name):
                with self.assertRaises(psycopg.errors.CheckViolation) as cm:
                    self._plant(key, outcome)
                self.assertEqual(cm.exception.diag.constraint_name, name)

    # ── W7 ─────────────────────────────────────────────────────────────
    def test_admit_and_record_call_THE_ONE_GUARD(self):
        k = self._key()
        with psycopg.connect(self.db_util.DSN, autocommit=True) as c:
            with c.cursor() as cur:
                for setting in (None, self.T2):
                    if setting:
                        cur.execute("SELECT set_config('app.tenant_id', %s, "
                                    "false)", (setting,))
                    for call in (lambda: member_door.admit(cur, self.T1, k),
                                 lambda: member_door.record(
                                     cur, self.T1, k, "failed")):
                        with self.subTest(setting=setting, call=call):
                            with self.assertRaisesRegex(
                                    ValueError, "app.tenant_id|the "
                                    "session's tenant is"):
                                call()

    # ── W8(b) ──────────────────────────────────────────────────────────
    def test_F16_an_exhausted_key_never_delays_a_REPORT(self):
        from fastapi.testclient import TestClient
        from packages.spine.api import app as api
        ref = f"r{uuid.uuid4().hex[:8]}@example.edu"
        k = member_door.throttle_key(ref, "testclient")
        for _ in range(5):
            self._plant(k, "failed")
        self.assertFalse(self._admit(k))
        r = TestClient(api.app).post("/api/reports", json={
            "reporter_ref": ref,
            "content_text": "the north-stair elevator is stuck on 3"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)

    # ── W9 ─────────────────────────────────────────────────────────────
    def test_F04_the_door_sequence_is_the_SAME_matched_or_unmatched(self):
        n = uuid.uuid4().int % 100
        matched, unmatched = f"+1202555{n:04d}", f"+1303555{n:04d}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s, %s, 'sms', %s, "
                        "'sis.contacts', now(), now(), false)",
                        (self.T1, f"mem-{uuid.uuid4().hex[:8]}", matched))
        seqs, bodies = {}, set()
        for handle in (matched, unmatched):
            k = member_door.throttle_key(handle, "203.0.113.9")
            seq = []
            with self.conn.cursor() as cur:
                for _ in range(6):
                    ok = member_door.admit(cur, self.T1, k)
                    seq.append(ok)
                    member_door.record(cur, self.T1, k,
                                       "failed" if ok else "throttled")
                    r = member_door.refused()
                    bodies.add((r.status_code, tuple(sorted(
                        r.headers.items())), r.body))
            seqs[handle] = seq
        self.assertEqual(seqs[matched], [True] * 5 + [False])
        self.assertEqual(seqs[matched], seqs[unmatched])
        self.assertEqual(len(bodies), 1, "the twelve answers are not one: "
                         "the door tells a matched handle from an unmatched")


if __name__ == "__main__":
    unittest.main()
