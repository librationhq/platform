"""A QUEUED WEB REPORT KEEPS THE REPORT ID IT WAS GIVEN WHEN IT WAS QUEUED
(issue #485, first slice).

During a flood the web door queues a report instead of filing it. Until this
slice the report was filed later, by the worker's drain or by a named human's
re-admission, under an id the database chose at that moment, so nothing that
existed at queueing named the report she would eventually have. Here the queue
row reserves that id when it is written (`overflow_id` = the id, and the
payload's `queued_report_id`), and every road that later files the row files
it under that id. Nothing a person sees changes in this slice.

Every test drives a public entry: `POST /api/reports`, the worker's beat
(`worker.drain_tick`) and the console's re-admission route with a witnessed
operator session. The queue is held by the web door's cap (0 while filing,
open for the beat), never by speed or the wall clock, and every row is found
by a fresh tag in its fictional words. RED-FIRST tests fail on the code before
this slice; GUARD tests pass there and keep a named failure from appearing.
"""
import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = db_util.TENANT
#: the seeded sandbox operator (migration 0092, in the open there)
OPERATOR, PW = "dean-rivera", "meridian-sandbox"
WEB = "member_web"


def _shut():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0})


def _open():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 10_000})


class QueuedWebReference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.api = api
        cls.her = TestClient(api.app)
        cls.addClassCleanup(cls.her.close)
        cls.seat = TestClient(api.app)
        cls.addClassCleanup(cls.seat.close)
        cls.conn = cls._connect()
        cls.addClassCleanup(cls.conn.close)

    @staticmethod
    def _connect(role=None):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        if role:
            conn.execute(f"SET ROLE {role}")
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (TENANT,))
        return conn

    def setUp(self):
        self.seat.cookies.clear()

    # ── her acts, the worker's and the seat's, each through its door ─────
    def _file(self, text):
        with _shut():
            r = self.her.post("/api/reports", json={"content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        return r.json()

    def _beat(self, conn=None):
        with _open():
            return worker.drain_tick(conn or self.conn, tenant_id=TENANT)

    def _sign_in(self):
        r = self.seat.post("/api/console/session/login",
                           json={"handle": OPERATOR, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _readmit(self, qid):
        return self.seat.post(f"/api/console/quarantine/{qid}/readmit",
                              json={"reason": "the fixture's refusal is cured"})

    # ── reads, by the test's own tag ─────────────────────────────────────
    def _rows(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    def _queued(self, tag):
        """[(overflow_id, queued_report_id)] of the active rows with tag."""
        return self._rows(
            "SELECT overflow_id::text, payload->>'queued_report_id' FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NULL "
            "AND position(%s in payload->>'content_text') > 0 "
            "ORDER BY enqueued_at", TENANT, tag)

    def _reports(self, tag):
        return self._rows(
            "SELECT report_id::text, intake_priority FROM spine.reports "
            "WHERE tenant_id = %s AND position(%s in content_text) > 0 "
            "ORDER BY report_id", TENANT, tag)

    def _open_quarantine(self, tag):
        return [q for (q,) in self._rows(
            "SELECT quarantine_id::text FROM spine.staging_quarantine WHERE "
            "tenant_id = %s AND reconciled_at IS NULL AND position(%s in "
            "staging_row->'payload'->>'content_text') > 0", TENANT, tag)]

    def _reserved(self, tag):
        [(overflow_id, reserved)] = self._queued(tag)
        self.assertEqual(reserved, overflow_id,
                         "the queue row reserves no report id of its own")
        return reserved

    def _old_shape_row(self, text):
        """A web queue row as the code before this slice wrote it: no key."""
        [(oid,)] = self._rows(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
            "VALUES (%s, %s, 'normal') RETURNING overflow_id::text", TENANT,
            json.dumps({"source_channel": WEB, "reporter_ref": None,
                        "verification_tier": "unverified",
                        "content_text": text, "occurred_at": None,
                        "provenance": {"source": WEB, "chain": "direct"}}))
        return oid

    def _poison(self, tag, exc):
        """The drain's own `intake_report`, refusing the tagged row once."""
        real, seen = damper.intake_report, []

        def once(conn, **kw):
            if tag in (kw.get("content_text") or "") and not seen:
                seen.append(kw)
                raise exc
            return real(conn, **kw)
        return mock.patch.object(damper, "intake_report", once)

    def _dead_letter(self, tag):
        with self._poison(tag, ValueError("the fixture's refusal")):
            self._beat()
        [qid] = self._open_quarantine(tag)
        return qid

    # ── 1 · the drain files her report under the id it reserved ─────────
    def test_the_beat_files_a_queued_report_under_its_reserved_id(self):
        """RED-FIRST: before, the queue row had no key and the drain filed
        under an id the database chose then."""
        for kind, words in (("ordinary", "The fictional {} hall door sticks."),
                            ("tripwire", "There is smoke in the fictional {} "
                                         "hall.")):
            with self.subTest(kind):
                tag = uuid.uuid4().hex
                reply = self._file(words.format(tag))
                self.assertIsNone(reply["report_id"],
                                  "a queued reply now names a report")
                self.assertIsNone(reply["receipt"])
                reserved = self._reserved(tag)
                [(lane,)] = self._rows(
                    "SELECT priority FROM spine.intake_overflow WHERE "
                    "tenant_id = %s AND overflow_id = %s", TENANT, reserved)
                self._beat()
                self.assertEqual(self._reports(tag), [(reserved, lane)],
                                 "the drain filed her report under another "
                                 "id, or in another lane")
                if kind == "tripwire":
                    self.assertEqual(lane, "tripwire_lexicon")

    def test_the_next_arrival_files_a_queued_report_under_its_id(self):
        """RED-FIRST: the door's own opportunistic drain is the second road
        by which a queued row is filed."""
        tag = uuid.uuid4().hex
        self._file(f"The fictional {tag} lift is stuck.")
        reserved = self._reserved(tag)
        with _open():
            r = self.her.post("/api/reports", json={
                "content_text": f"The fictional {uuid.uuid4().hex} tap drips."})
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        self.assertEqual(self._reports(tag), [(reserved, "normal")])

    # ── 2 · two filings with the same words are two ids ─────────────────
    def test_two_filings_with_identical_words_are_two_reserved_ids(self):
        """RED-FIRST."""
        tag = uuid.uuid4().hex
        words = f"The fictional {tag} corridor light is out."
        self._file(words)
        self._file(words)
        rows = self._queued(tag)
        self.assertEqual(len(rows), 2)
        self.assertEqual([o for o, _ in rows], [r for _, r in rows],
                         "a queue row does not reserve its own id")
        self.assertNotEqual(rows[0][0], rows[1][0])
        self._beat()
        self.assertEqual(sorted(r for r, _ in self._reports(tag)),
                         sorted(o for o, _ in rows))

    # ── 3 · a world failure in the drain keeps the row and its id ────────
    def test_a_world_failure_keeps_the_row_and_the_next_beat_uses_the_id(self):
        """RED-FIRST. Main's drain raises a WORLD failure out of the beat
        (`_drain_locked`: `isinstance(exc, NOT_THE_ROW)` → raise) and its
        transaction rolls back, so the row stays active with its words."""
        tag = uuid.uuid4().hex
        self._file(f"The fictional {tag} stair rail is loose.")
        reserved = self._reserved(tag)
        with self._poison(tag, psycopg.OperationalError("the world failed")):
            with self.assertRaises(psycopg.OperationalError):
                self._beat()
        self.assertEqual(self._queued(tag), [(reserved, reserved)],
                         "the row left the queue, or lost its id")
        self.assertEqual(self._reports(tag), [])
        self._beat()
        self.assertEqual(self._reports(tag), [(reserved, "normal")])

    # ── 4 · a named human's re-admission files under the reserved id ─────
    def test_a_readmission_files_under_the_reserved_id(self):
        """RED-FIRST. (a) no session moves nothing; (b) the cap open, it
        lands under her id, the reply's keys as for a row of the old shape;
        (c) the cap shut, it queues again under a new row that carries her
        id, and the beat files it under that id."""
        old = uuid.uuid4().hex
        self._old_shape_row(f"The fictional {old} window will not shut.")
        old_qid = self._dead_letter(old)
        self._sign_in()
        with _open():
            old_reply = self._readmit(old_qid)
        self.assertEqual(old_reply.status_code, 200, old_reply.text)

        tag = uuid.uuid4().hex
        self._file(f"The fictional {tag} cupboard door is propped open.")
        reserved = self._reserved(tag)
        qid = self._dead_letter(tag)
        self.seat.cookies.clear()
        with _open():
            refused = self._readmit(qid)
        self.assertEqual(refused.status_code, 401, refused.text)
        self.assertEqual(self._reports(tag), [])
        self.assertEqual(self._open_quarantine(tag), [qid])

        self._sign_in()
        with _open():
            r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted")
        self.assertEqual(self._reports(tag), [(reserved, "normal")])
        self.assertEqual(r.json()["report_id"], reserved)
        self.assertNotIn("queued_report_id", r.json())
        self.assertEqual(set(r.json()), set(old_reply.json()))

    def test_a_readmission_into_a_full_window_queues_with_her_id(self):
        """RED-FIRST, (c) of failure mode 4."""
        old = uuid.uuid4().hex
        self._old_shape_row(f"The fictional {old} gate is jammed.")
        old_qid = self._dead_letter(old)
        tag = uuid.uuid4().hex
        self._file(f"The fictional {tag} ramp is iced over.")
        reserved = self._reserved(tag)
        qid = self._dead_letter(tag)
        self._sign_in()
        with _shut():
            old_reply = self._readmit(old_qid)
            r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "overflowed")
        self.assertEqual(set(r.json()), set(old_reply.json()))
        [(again, carried)] = self._queued(tag)
        self.assertEqual(again, r.json()["overflow_id"])
        self.assertNotEqual(again, reserved)
        self.assertEqual(carried, reserved,
                         "the queued re-admission dropped her id")
        self._beat()
        self.assertEqual(self._reports(tag), [(reserved, "normal")])

    def test_a_reserved_id_that_is_not_an_id_is_refused_and_stays_open(self):
        """RED-FIRST, decision 5: the drain cannot file a row whose key is
        not a uuid (the store refuses the cast, so it is dead-lettered), and
        its re-admission answers 409 and leaves the row open."""
        tag = uuid.uuid4().hex
        oid = self._old_shape_row(f"The fictional {tag} sign has fallen.")
        self.conn.execute(
            "UPDATE spine.intake_overflow SET payload = payload || "
            "'{\"queued_report_id\": \"not-an-id\"}' WHERE tenant_id = %s "
            "AND overflow_id = %s", (TENANT, oid))
        self._beat()
        self.assertEqual(self._reports(tag), [])
        [qid] = self._open_quarantine(tag)
        self._sign_in()
        with _open():
            r = self._readmit(qid)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self._open_quarantine(tag), [qid])
        self.assertEqual(self._reports(tag), [])

    # ── 5 · rows already queued before the change ───────────────────────
    def test_a_row_queued_before_the_change_is_filed_as_before(self):
        """GUARD: a row with no key is filed once, under a fresh id, and its
        finished row keeps only its channel."""
        tag = uuid.uuid4().hex
        oid = self._old_shape_row(f"The fictional {tag} bench is broken.")
        self._beat()
        [(rid, _)] = self._reports(tag)
        self.assertNotEqual(rid, oid)
        self.assertEqual(self._rows(
            "SELECT payload FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND overflow_id = %s", TENANT, oid), [({"source_channel": WEB},)])

    def test_a_finished_reserved_row_keeps_only_its_channel(self):
        """GUARD: the scrub removes the new key with her words."""
        tag = uuid.uuid4().hex
        self._file(f"The fictional {tag} hall clock is wrong.")
        [(oid, _)] = self._queued(tag)
        self._beat()
        self.assertEqual(self._rows(
            "SELECT payload FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND overflow_id = %s", TENANT, oid),
            [({"source_channel": WEB},)])

    # ── 6 · an admitted filing reserves nothing ─────────────────────────
    def test_an_admitted_filing_reserves_nothing(self):
        """GUARD."""
        tag = uuid.uuid4().hex
        with _open():
            r = self.her.post("/api/reports", json={
                "content_text": f"The fictional {tag} hall heater hums."})
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        [(rid, _)] = self._reports(tag)
        self.assertEqual(r.json()["report_id"], rid)
        self.assertEqual(self._rows(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND (overflow_id = %s OR position(%s in payload::text) > 0)",
            TENANT, rid, tag), [(0,)])

    def test_a_queued_text_reserves_nothing(self):
        """GUARD, decision 7: the reservation is the web door's alone; a
        text queued past its cap is keyed and filed as before."""
        tag = uuid.uuid4().hex
        with _shut():
            r = self.her.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550142",
                "body": f"The fictional {tag} hall tap drips."})
        self.assertEqual(r.status_code, 200, r.text)
        [(oid, reserved)] = self._queued(tag)
        self.assertIsNone(reserved, "a queued text reserved a report id")
        self._beat()
        [(rid, _)] = self._reports(tag)
        self.assertNotEqual(rid, oid)

    # ── 7 · the application's real role ─────────────────────────────────
    def test_the_application_role_reserves_and_files_under_rls(self):
        """RED-FIRST: the explicit `overflow_id` and `report_id` inserts as
        `spine_app`, which row security binds (0116)."""
        roles = []

        def app_connection():
            conn = self._connect("spine_app")
            roles.append(conn.execute("SELECT current_user").fetchone()[0])
            return conn

        tag = uuid.uuid4().hex
        with mock.patch.object(self.api, "_conn", app_connection):
            self._file(f"The fictional {tag} hall door sticks.")
        reserved = self._reserved(tag)
        beat = self._connect("spine_app")
        self.addCleanup(beat.close)
        self._beat(beat)
        self.assertEqual(set(roles), {"spine_app"})
        self.assertEqual(
            beat.execute("SELECT current_user").fetchone()[0], "spine_app")
        self.assertEqual(self._reports(tag), [(reserved, "normal")])


if __name__ == "__main__":
    unittest.main()
