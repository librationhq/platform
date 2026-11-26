"""THE RECORD UNDER RETRIES AND HUMAN RECOVERY: the record attacker's findings
on #999 (issue 485, first slice).

The change says a queued web report is filed under the id its queue row
reserved when it was queued: by the beat, by the next arrival's drain, and by
a named human's re-admission. Its own module drives each road once, along the
shortest path. Four reachable states are not on those paths, and on each of
them a break of the change's guarded code passes the change's whole module
while the person's report goes under another id, into the dead letter, or
nowhere. Each case below is the missing witness: it passes on the change's
head and fails under the named break (the attacker's kill table, R4, R7, R9,
R11 and R28, each applied once and restored byte for byte).

  FINDING BLOCKING (witness) 1: a row dead-lettered a SECOND time.
  FINDING BLOCKING (witness) 2: two reserved rows in ONE arrival's drain.
  FINDING BLOCKING (witness) 3: a BURST-DEFERRED fresh web filing.
  FINDING BLOCKING (witness) 4: a second CAMPUS.

No product code needs to change for any of them: the cure is to carry these
witnesses with the change. Every case drives a public entry
(`POST /api/reports`, the worker's beat `worker.drain_tick`, the console's
re-admission route with a witnessed operator session), holds the queue with
the web door's cap, never the wall clock, and finds its rows by a fresh tag in
fictional words.
"""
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
#: a second fictional campus, seeded by this module (synthetic)
NEIGHBOUR = "00000000-0000-4000-8000-0000000009e5"
#: the seeded sandbox operator (migration 0092, in the open there)
OPERATOR, PW = "dean-rivera", "meridian-sandbox"


def _shut():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0})


def _open():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 10_000})


class TheRecordAttack999(unittest.TestCase):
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
        cls.her = TestClient(api.app)
        cls.addClassCleanup(cls.her.close)
        cls.seat = TestClient(api.app)
        cls.addClassCleanup(cls.seat.close)
        cls.conn = cls._connect()
        cls.addClassCleanup(cls.conn.close)

    @staticmethod
    def _connect(tenant=TENANT):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (tenant,))
        return conn

    def setUp(self):
        self.seat.cookies.clear()
        self._beat()        # an empty web queue: no other row takes a slot

    # ── her acts, the worker's and the seat's, each through its door ─────
    def _post(self, text):
        return self.her.post("/api/reports", json={"content_text": text})

    def _file(self, text):
        with _shut():
            r = self._post(text)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "queued", r.text)

    def _beat(self, conn=None, tenant=TENANT):
        with _open():
            return worker.drain_tick(conn or self.conn, tenant_id=tenant)

    def _sign_in(self):
        r = self.seat.post("/api/console/session/login",
                           json={"handle": OPERATOR, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _readmit(self, qid):
        return self.seat.post(f"/api/console/quarantine/{qid}/readmit",
                              json={"reason": "the fixture's refusal is cured"})

    # ── reads, by the case's own tag ──────────────────────────────────────
    def _rows(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    def _queued(self, tag, tenant=TENANT):
        return self._rows(
            "SELECT overflow_id::text, payload->>'queued_report_id' FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NULL "
            "AND position(%s in payload->>'content_text') > 0 "
            "ORDER BY enqueued_at", tenant, tag)

    def _reports(self, tag, tenant=TENANT):
        return self._rows(
            "SELECT report_id::text, intake_priority FROM spine.reports "
            "WHERE tenant_id = %s AND position(%s in content_text) > 0 "
            "ORDER BY report_id", tenant, tag)

    def _open_quarantine(self, tag):
        return [q for (q,) in self._rows(
            "SELECT quarantine_id::text FROM spine.staging_quarantine WHERE "
            "tenant_id = %s AND reconciled_at IS NULL AND position(%s in "
            "staging_row->'payload'->>'content_text') > 0", TENANT, tag)]

    def _reserved(self, tag, tenant=TENANT):
        [(overflow_id, reserved)] = self._queued(tag, tenant)
        self.assertEqual(reserved, overflow_id,
                         "the queue row reserves no report id of its own")
        return reserved

    def _dead_letter(self, tag):
        """The drain's own `intake_report`, refusing the tagged row once."""
        real, seen = damper.intake_report, []

        def once(conn, **kw):
            if tag in (kw.get("content_text") or "") and not seen:
                seen.append(kw)
                raise ValueError("the fixture's refusal")
            return real(conn, **kw)
        with mock.patch.object(damper, "intake_report", once):
            self._beat()
        [qid] = self._open_quarantine(tag)
        return qid

    # ── 1 · a row dead-lettered twice is still filed under her id ────────
    def test_a_twice_dead_lettered_readmission_files_under_the_reserved_id(self):
        """FINDING BLOCKING (witness) 1. Queued; dead-lettered; re-admitted
        into a full window (a new row whose `overflow_id` the database
        picks, her id in its payload); dead-lettered again; re-admitted with
        room. The second dead letter's `overflow_id` is NOT her id. In the
        change's module every re-admitted dead letter has `overflow_id`
        equal to her key, so a re-admission that files under the dead row's
        id (break R7) or honours her key only when it equals that id (break
        R28) passes all twelve of its tests, and her report is filed under
        an id her reference does not name. Where:
        `packages/spine/intake/damper.py`, `readmit_quarantined`, the
        `report_id=reserved` it passes to `submit_report`."""
        tag = uuid.uuid4().hex
        self._file(f"The fictional {tag} porch light flickers.")
        reserved = self._reserved(tag)
        first = self._dead_letter(tag)
        self._sign_in()
        with _shut():
            again = self._readmit(first)
        self.assertEqual(again.status_code, 200, again.text)
        self.assertEqual(again.json()["disposition"], "overflowed")
        [(second_row, carried)] = self._queued(tag)
        self.assertNotEqual(second_row, reserved)
        self.assertEqual(carried, reserved)
        second = self._dead_letter(tag)
        self.assertNotEqual(second, first)
        [(dead_row,)] = self._rows(
            "SELECT staging_row->>'overflow_id' FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND quarantine_id = %s", TENANT, second)
        self.assertEqual(dead_row, second_row)
        with _open():
            r = self._readmit(second)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted")
        self.assertEqual(r.json()["report_id"], reserved)
        self.assertEqual(self._reports(tag), [(reserved, "normal")],
                         "her report was filed under another id")

    # ── 2 · two reserved rows in ONE drain keep their own ids ────────────
    def test_two_reserved_rows_in_one_arrivals_drain_keep_their_ids(self):
        """FINDING BLOCKING (witness) 2. The next arrival's drain takes up to
        three rows in one call (`_DRAIN_BATCH`); the beat takes one per
        call, and the change's module never puts two reserved rows in one
        arrival's drain. A key carried from the first row of a batch to the
        next (break R4) passes all twelve of its tests, while the second
        report is refused as a duplicate and destroyed into the dead letter:
        filed nowhere until a human puts it back. Where:
        `packages/spine/intake/damper.py`, `_drain_locked`, the
        `report_id=payload.get("queued_report_id")` it passes per row."""
        a, b = uuid.uuid4().hex, uuid.uuid4().hex
        self._file(f"The fictional {a} mailbox is jammed.")
        self._file(f"The fictional {b} bike rack is bent.")
        ra, rb = self._reserved(a), self._reserved(b)
        with _open():
            r = self._post(f"The fictional {uuid.uuid4().hex} fan rattles.")
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        self.assertEqual(self._open_quarantine(a) + self._open_quarantine(b),
                         [], "a reserved row was dead-lettered by its batch")
        self.assertEqual(self._reports(a), [(ra, "normal")])
        self.assertEqual(self._reports(b), [(rb, "normal")])

    # ── 3 · a burst-deferred web row reserves its id too ─────────────────
    def test_a_burst_deferred_web_row_reserves_and_is_filed_under_it(self):
        """FINDING BLOCKING (witness) 3. The third identical filing inside a
        burst is queued and DEFERRED (`not_before`) with the cap far from
        full: a fresh web filing that queues, which the change says reserves
        an id. The change's module queues only by the cap, where no burst is
        counted, so a reservation that skips a deferred row (break R11)
        passes all twelve of its tests and her report is filed under an id
        the database picks at the drain. The deferral is ended by moving
        the row's own `not_before` (the queue's clock), never by waiting.
        Where: `packages/spine/intake/damper.py`, `submit_report`, the
        reservation (`key = ...`) on the queue branch."""
        tag = uuid.uuid4().hex
        words = f"The fictional {tag} hall vending machine is empty."
        with _open():
            replies = [self._post(words).json()["disposition"]
                       for _ in range(damper.BURST["identical_tolerance"] + 1)]
        self.assertEqual(replies[-1], "queued", replies)
        reserved = self._reserved(tag)
        [(deferred,)] = self._rows(
            "SELECT not_before IS NOT NULL FROM spine.intake_overflow WHERE "
            "tenant_id = %s AND overflow_id = %s", TENANT, reserved)
        self.assertTrue(deferred, "the fixture did not reach the deferral")
        self._rows("UPDATE spine.intake_overflow SET not_before = now() - "
                   "interval '1 second' WHERE tenant_id = %s AND "
                   "overflow_id = %s RETURNING 1", TENANT, reserved)
        self._beat()
        self.assertIn(reserved, [r for r, _ in self._reports(tag)])
        self.assertEqual(len(self._reports(tag)), len(replies))

    # ── 4 · a second campus ──────────────────────────────────────────────
    def test_reserved_ids_are_never_shared_across_campuses(self):
        """FINDING BLOCKING (witness) 4. One queued web filing in each of two
        fictional campuses, in one process: two different reserved ids,
        each filed in its own campus under its own id. Both tables' keys
        are global (`overflow_id`, `report_id`), and the change's module
        files in one campus only, so a reservation unique only per campus
        and process (break R9) passes all twelve of its tests while the
        second campus's queued filing is refused with a server error: her
        report is not queued at all. Where:
        `packages/spine/intake/damper.py`, `submit_report`, the reservation
        (`key = ...`)."""
        self._rows("INSERT INTO spine.tenants (tenant_id, slug, display_name,"
                   " synthetic) VALUES (%s, 'record-attack-neighbour', "
                   "'Record Attack Neighbour College (synthetic)', true) "
                   "ON CONFLICT (tenant_id) DO NOTHING RETURNING 1", NEIGHBOUR)
        here, there = uuid.uuid4().hex, uuid.uuid4().hex
        self._file(f"The fictional {here} quad sprinkler is stuck on.")
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": NEIGHBOUR}):
            self._file(f"The fictional {there} quad sprinkler is stuck on.")
        mine, theirs = self._reserved(here), self._reserved(there, NEIGHBOUR)
        self.assertNotEqual(mine, theirs)
        other = self._connect(NEIGHBOUR)
        self.addCleanup(other.close)
        self._beat()
        self._beat(other, NEIGHBOUR)
        self.assertEqual(self._reports(here), [(mine, "normal")])
        self.assertEqual(self._reports(there, NEIGHBOUR),
                         [(theirs, "normal")])


if __name__ == "__main__":
    unittest.main()
