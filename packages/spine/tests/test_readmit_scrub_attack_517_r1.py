"""#517, round one: the attacker's finding on the re-admission's cut of the
quarantine copy (founder ruling 174: "In the re-admission's own transaction
the quarantine row is marked and its words removed, once the report exists").

  FINDING OPEN 1: a report dead-lettered twice keeps her words and contact in
  its FIRST quarantine copy after an `admitted` re-admission files it.

The change cuts the row it re-admits when the re-entry is `admitted`, and
leaves an `overflowed` re-entry's row whole (its declared limit, pinned by
`test_readmit_scrubs_the_quarantine_copy`'s limit test for the case where the
worker's beat later lands the report). This case is not that one: the queued
row an overflowed re-admission made is dead-lettered AGAIN, and her report is
then filed by a second, `admitted` re-admission. Her report exists; the
second copy is cut; the first copy still holds her words and contact, and her
report's shred never reaches it. Main keeps both copies whole, so nobody is
worse off than on main: OPEN.

The case drives public entries (`POST /api/reports`, the worker's beat
`worker.drain_tick`, the operator's sign-in,
`POST /api/console/quarantine/{id}/readmit`) on a probe login that becomes
`spine_app`, the pattern of `test_overflow_mark_and_scrub.py`. The owner's
connection is the fixture and the reader. Her words and contact are compared
as booleans; no failure message carries them. Fictional campus and identities
only (`example.edu`).
"""
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.intake import damper, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
PROBE = "readmit_attack_probe"
PROBE_PASSWORD = "readmit-attack-probe"
SEAT, SEAT_PASSWORD = "dean-rivera", "meridian-sandbox"  # 0092's sandbox seat


def _shut():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0})


def _open():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 10_000})


class ReadmitScrubAttack517(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        with cls.owner.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS " + PROBE)
            cur.execute(
                "CREATE ROLE " + PROBE + " LOGIN PASSWORD '" + PROBE_PASSWORD
                + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB "
                "NOCREATEROLE NOREPLICATION")
            cur.execute("GRANT spine_app TO " + PROBE)
            cur.execute("GRANT spine_console_reader TO " + PROBE)
        cls.addClassCleanup(cls._drop_probe)
        cls.app_dsn = make_conninfo(db_util.DSN, user=PROBE,
                                    password=PROBE_PASSWORD,
                                    options="-c role=spine_app")
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T,
            "SPINE_SESSION_SECRET": "test-session-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)
        cls.app = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T,))

    @classmethod
    def _drop_probe(cls):
        db_util.stop_db()
        admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute("DROP ROLE IF EXISTS " + PROBE)

    def setUp(self):
        self.client.cookies.clear()
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            cur.execute("DELETE FROM spine.cards WHERE tenant_id = %s", (T,))

    # ── fixtures and readers ────────────────────────────────────────────
    def _own(self, sql, *params):
        with self.owner.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else cur.rowcount

    def _refused_beat(self, tag):
        """The worker's beat, whose `intake_report` refuses the tagged row
        once, so the drain's own writer dead-letters it."""
        real, seen = damper.intake_report, []

        def once(conn, **kw):
            if tag in (kw.get("content_text") or "") and not seen:
                seen.append(True)
                raise ValueError("the fixture's refusal")
            return real(conn, **kw)
        with mock.patch.object(damper, "intake_report", once):
            with _open():
                worker.drain_tick(self.app, tenant_id=T)

    def _open_dead_letters(self, tag):
        return [q for (q,) in self._own(
            "SELECT quarantine_id::text FROM spine.staging_quarantine WHERE "
            "tenant_id = %s AND reconciled_at IS NULL AND position(%s in "
            "staging_row::text) > 0", T, tag)]

    def _readmit(self, qid):
        return self.client.post(
            f"/api/console/quarantine/{qid}/readmit",
            json={"reason": "the fixture's refusal is cured"})

    def _holds(self, qid, needle):
        [(present,)] = self._own(
            "SELECT position(%s in staging_row::text) > 0 FROM "
            "spine.staging_quarantine WHERE tenant_id = %s AND "
            "quarantine_id = %s", needle, T, qid)
        return present

    def _reports_holding(self, words):
        return self._own("SELECT count(*) FROM spine.reports WHERE "
                         "tenant_id = %s AND content_text = %s",
                         T, words)[0][0]

    # ── finding 1 ───────────────────────────────────────────────────────
    @unittest.expectedFailure
    def test_OPEN_a_twice_dead_lettered_report_leaves_no_copy_once_it_is_filed(
            self):
        """OPEN (attack on #517, round one). Her web report is queued and
        dead-lettered; an operator re-admits it into a full window
        (`overflowed`: the first copy is marked and kept whole, as it must
        be while no report exists); the queued row that made is
        dead-lettered again; the operator re-admits the second copy with
        room (`admitted`). Her report now exists and the second copy is
        cut, but the first copy still holds her words and contact, where
        her report's shred never reaches. Where:
        `packages/spine/intake/damper.py`, `readmit_quarantined`: the cut
        reaches only the row it re-admits, and nothing links the first copy
        to the report (a web row's payload carries the same
        `queued_report_id`; a text's carries none). The declared limit and
        its pin cover the beat landing the report, not this road, so the
        overflowed-path slice could land and leave it. Main keeps both
        copies whole.
        EXPECTED_FAILURE: #517's overflowed-path slice: once her report exists, every quarantine copy of it is cut, including a first copy whose overflowed re-admission was dead-lettered again and filed by a later admitted re-admission
        EXPECTED_FAILURE_PATH: packages/spine/intake/damper.py
        """
        tag = uuid.uuid4().hex
        words = f"The fictional {tag} lift button sticks."
        ref = f"a-{tag}@example.edu"
        with _shut():
            r = self.client.post("/api/reports", json={
                "reporter_ref": ref, "content_text": words})
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        self._refused_beat(tag)
        [first] = self._open_dead_letters(tag)
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": SEAT_PASSWORD})
        self.assertEqual(r.status_code, 200, r.text)
        with _shut():
            r = self._readmit(first)
        self.assertEqual(r.json()["disposition"], "overflowed", r.text)
        self._refused_beat(tag)
        [second] = self._open_dead_letters(tag)
        self.assertNotEqual(second, first)
        with _open():
            r = self._readmit(second)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        self.assertEqual(self._reports_holding(words), 1,
                         "her report is not on the desk exactly once")
        self.assertFalse(self._holds(second, words)
                         or self._holds(second, ref),
                         "the admitted copy still holds her words or contact")
        self.assertFalse(self._holds(first, words) or self._holds(first, ref),
                         "the first, overflowed copy still holds her words "
                         "or contact although her report exists")


if __name__ == "__main__":
    unittest.main()
