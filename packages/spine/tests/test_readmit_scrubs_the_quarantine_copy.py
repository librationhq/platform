"""#517 · a re-admitted report's words and contact leave the quarantine copy
in the same commit that makes her report (founder ruling 174, 2026-09-30).

The ruling, as selected: "In the re-admission's own transaction the
quarantine row is marked and its words removed, once the report exists —
ruling 160's principle applied one table over. A separate small unit after
OV-1, with its own witness." Ruling 160's principle is the drain's: the row is
kept and marked, and what was hers is cut from it (`damper._FINISH_SQL`).

THIS SLICE IS THE ADMITTED PATH ONLY. When the window has room, the report
exists inside the re-admission's own transaction, so the copy is cut there.
When the window is full the re-admission is `overflowed`: no report exists
yet, the copy is the only recoverable one, and it stays whole. Cutting it at
the drain that later lands the report is the next slice; the last test here
pins that limit so the next slice changes it on purpose.

The ways this can fail, each with its witness below:
  1. the words or the contact stay in the copy after her report exists (a);
  2. the cut commits while the re-admission rolls back, so her words are
     nowhere recoverable and no report holds them (b: the seal is made to
     fail after the cut);
  3. the cut runs after the report commits, so a failed cut leaves her words
     in the copy beside her report (d: the cut is made to fail);
  4. the cut reaches rows that are not this one (a: an open dead letter and
     an event-shaped row stand beside it, byte for byte);
  5. the cut drops the identifiers its readers join on (a: `source` and
     `overflow_id` kept);
  6. the cut runs before a report exists, destroying the only copy (c).

EVERY TEST DRIVES PUBLIC ENTRIES AS THE APPLICATION'S RESTRICTED ROLE. A
test-only login, `readmit_scrub_probe`, is created in this class's database
cluster: NOSUPERUSER NOBYPASSRLS NOINHERIT, member of `spine_app` (which it
becomes at connection start) and `spine_console_reader`, the pattern of
`test_overflow_mark_and_scrub.py`. `POST /api/reports`, the operator's
sign-in, `GET /api/console/quarantine`, `POST /api/console/quarantine/{id}/
readmit` and the worker's beat (`worker.drain_tick`) all run on that login;
the route's default connection is a superuser and would hide a missing
privilege. The owner's connection is the fixture and the strongest reader
only.

Her words and contact are checked as booleans (present or absent) and no
failure message carries them. Fictional campus and identities only
(`example.edu`).
"""
import contextlib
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
PROBE = "readmit_scrub_probe"
PROBE_PASSWORD = "readmit-scrub-probe"
SEAT, SEAT_PASSWORD = "dean-rivera", "meridian-sandbox"  # 0092's sandbox seat


def _shut():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0})


def _open():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 10_000})


class ReadmitScrubsTheQuarantineCopy(unittest.TestCase):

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
        # A failing act answers a status code, never a traceback.
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)
        cls.app = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T,))

    @classmethod
    def _drop_probe(cls):
        # A role is the cluster's: it goes, as in
        # `test_overflow_mark_and_scrub._drop_probe`.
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

    def _file(self, words, ref):
        """Her web report, filed through the door while the window is full."""
        with _shut():
            r = self.client.post("/api/reports", json={
                "reporter_ref": ref, "content_text": words})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "queued")

    def _beat(self):
        with _open():
            return worker.drain_tick(self.app, tenant_id=T)

    def _dead_letter(self, tag):
        """File her report, then the worker's beat, whose `intake_report`
        refuses the tagged row once: the drain's own writer dead-letters it.
        Returns (quarantine_id, words, contact)."""
        words = f"The fictional {tag} stairwell handrail is loose."
        ref = f"r-{tag}@example.edu"
        self._file(words, ref)
        real, seen = damper.intake_report, []

        def once(conn, **kw):
            if tag in (kw.get("content_text") or "") and not seen:
                seen.append(True)
                raise ValueError("the fixture's refusal")
            return real(conn, **kw)
        with mock.patch.object(damper, "intake_report", once):
            self._beat()
        [(qid,)] = self._own(
            "SELECT quarantine_id::text FROM spine.staging_quarantine WHERE "
            "tenant_id = %s AND reconciled_at IS NULL AND position(%s in "
            "staging_row::text) > 0", T, tag)
        self.assertTrue(self._holds(qid, words) and self._holds(qid, ref),
                        "the fixture's dead letter does not hold her words "
                        "and contact, so nothing here could be removed")
        return qid, words, ref

    def _sign_in(self):
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": SEAT_PASSWORD})
        self.assertEqual(r.status_code, 200, r.text)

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

    def _stored(self, qid):
        """(staging_row as stored text, its envelope, unmarked)."""
        [row] = self._own(
            "SELECT staging_row::text, staging_row, reconciled_at IS NULL "
            "AND reconciled_by IS NULL AND reconciled_reason IS NULL FROM "
            "spine.staging_quarantine WHERE tenant_id = %s AND "
            "quarantine_id = %s", T, qid)
        return row

    def _reports_holding(self, words):
        return self._own("SELECT count(*) FROM spine.reports WHERE "
                         "tenant_id = %s AND content_text = %s",
                         T, words)[0][0]

    def _listed(self, qid):
        r = self.client.get("/api/console/quarantine")
        self.assertEqual(r.status_code, 200, r.text)
        return qid in {q["quarantine_id"] for q in r.json()["quarantined"]}

    def _event_shaped_row(self, tag):
        """`store/fold.py`'s shape: an unfoldable staged event, no `source`."""
        [(qid,)] = self._own(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, "
            "reason) VALUES (%s, jsonb_build_object('staging_id', %s::text, "
            "'card_id', %s::text, 'literal', 'report.received', 'payload', "
            "jsonb_build_object('content_text', %s::text)), "
            "'the fixture''s unfoldable event') RETURNING quarantine_id::text",
            T, str(uuid.uuid4()), str(uuid.uuid4()),
            f"The fictional {tag} event words.")
        return qid

    # ── the witnesses ───────────────────────────────────────────────────
    def test_the_route_really_runs_as_the_restricted_role(self):
        """The precondition the others stand on."""
        who = self.app.execute(
            "SELECT current_user, session_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user").fetchone()
        self.assertEqual(who, ("spine_app", PROBE, False, False))
        self.assertEqual(os.environ["SPINE_DATABASE_URL"], self.app_dsn)

    def test_an_admitted_readmission_leaves_her_words_only_in_her_report(self):
        """RED-FIRST, (a): failure modes 1, 4 and 5. A signed-in operator
        re-admits her dead letter into a window with room. Her report holds
        her words once; the marked copy holds neither her words nor her
        contact and keeps `source` and `overflow_id`; a second open dead
        letter and an event-shaped row are untouched byte for byte."""
        tag = uuid.uuid4().hex
        qid, words, ref = self._dead_letter(tag)
        _, before, _ = self._stored(qid)
        other_tag = uuid.uuid4().hex
        other_qid, _, _ = self._dead_letter(other_tag)
        event_qid = self._event_shaped_row(uuid.uuid4().hex)
        bystanders = {q: self._stored(q)[0] for q in (other_qid, event_qid)}
        self._sign_in()
        with _open():
            r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        self.assertEqual(self._reports_holding(words), 1,
                         "her report is not on the desk exactly once")
        _, after, unmarked = self._stored(qid)
        self.assertFalse(unmarked, "the copy is not marked re-admitted")
        self.assertFalse(self._holds(qid, words),
                         "the marked copy still holds her words")
        self.assertFalse(self._holds(qid, ref),
                         "the marked copy still holds her contact")
        self.assertEqual(sorted(after), ["overflow_id", "payload", "source"],
                         "the kept envelope is not source, overflow_id and "
                         "the cut payload")
        self.assertEqual(after["source"], damper.INTAKE_SOURCE)
        self.assertEqual(after["overflow_id"], before["overflow_id"],
                         "the copy lost the id its readers join on")
        self.assertEqual(sorted(after["payload"]), ["source_channel"],
                         "the cut payload keeps more than its channel")
        self.assertEqual(after["payload"]["source_channel"], "member_web")
        for q, stored in bystanders.items():
            self.assertTrue(self._stored(q)[0] == stored,
                            f"row {q}, not the one re-admitted, was changed")
        self.assertTrue(self._listed(other_qid))

    def test_a_failing_seal_leaves_the_copy_whole_and_a_retry_admits_it(self):
        """RED-FIRST, (b): failure mode 2, the atomicity proof. The write of
        the `quarantine.readmitted` seal, which comes after the cut, is made
        to fail (the idiom of `test_console_quarantine`'s
        `test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK`), through the
        route. The copy is byte-identical, unmarked and listed; no report
        exists; and the same operator's retry admits it and cuts the copy."""
        tag = uuid.uuid4().hex
        qid, words, ref = self._dead_letter(tag)
        before, _, _ = self._stored(qid)
        real_dumps = damper.json.dumps

        def refuse_the_seal(obj, *a, **k):
            if isinstance(obj, dict) and "readmitted_by" in obj:
                raise RuntimeError("the fixture's seal could not be written")
            return real_dumps(obj, *a, **k)
        self._sign_in()
        with _open(), mock.patch.object(damper.json, "dumps",
                                        refuse_the_seal):
            r = self._readmit(qid)
        self.assertEqual(r.status_code, 500, r.text)
        after, _, unmarked = self._stored(qid)
        self.assertTrue(after == before,
                        "the copy changed although the re-admission failed")
        self.assertTrue(unmarked, "the failed re-admission marked the copy")
        self.assertTrue(self._listed(qid),
                        "the copy left the operator's list")
        self.assertEqual(self._reports_holding(words), 0)
        with _open():
            again = self._readmit(qid)
        self.assertEqual(again.status_code, 200, again.text)
        self.assertEqual(again.json()["disposition"], "admitted", again.text)
        self.assertEqual(self._reports_holding(words), 1)
        self.assertFalse(self._holds(qid, words) or self._holds(qid, ref),
                         "the retry left her words or contact in the copy")

    def test_a_failing_cut_takes_her_report_back_with_it(self):
        """RED-FIRST, (d): failure mode 3. The cut itself is made to fail: a
        fixture trigger refuses any change to `staging_row` (the mark moves
        other columns and passes). The report, the mark and the cut are one
        commit, so nothing lands: no report, the copy unmarked, whole and
        listed. Once the trigger is gone, the retry admits it."""
        tag = uuid.uuid4().hex
        qid, words, ref = self._dead_letter(tag)
        before, _, _ = self._stored(qid)
        self._own(
            "CREATE FUNCTION spine.fixture_refuse_the_cut() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION "
            "'the fixture refuses the cut'; END $$")
        self._own(
            "CREATE TRIGGER fixture_refuse_the_cut BEFORE UPDATE ON "
            "spine.staging_quarantine FOR EACH ROW WHEN "
            "(OLD.staging_row IS DISTINCT FROM NEW.staging_row) "
            "EXECUTE FUNCTION spine.fixture_refuse_the_cut()")
        with contextlib.ExitStack() as stack:
            stack.callback(self._own,
                           "DROP FUNCTION IF EXISTS "
                           "spine.fixture_refuse_the_cut() CASCADE")
            self._sign_in()
            with _open():
                r = self._readmit(qid)
            self.assertEqual(r.status_code, 500, r.text)
            self.assertEqual(self._reports_holding(words), 0,
                             "her report landed although its cut failed")
            after, _, unmarked = self._stored(qid)
            self.assertTrue(unmarked, "the copy was marked although its cut "
                                      "failed")
            self.assertTrue(after == before, "the copy changed")
            self.assertTrue(self._listed(qid))
        with _open():
            again = self._readmit(qid)
        self.assertEqual(again.status_code, 200, again.text)
        self.assertEqual(self._reports_holding(words), 1)
        self.assertFalse(self._holds(qid, words) or self._holds(qid, ref))

    def test_an_overflowed_readmission_keeps_the_copy_until_a_report_exists(
            self):
        """GUARD, (c): failure mode 6. Into a full window the re-admission is
        `overflowed`: no report exists, so the copy is the recoverable one
        and stays byte-identical, though marked."""
        tag = uuid.uuid4().hex
        qid, words, ref = self._dead_letter(tag)
        before, _, _ = self._stored(qid)
        self._sign_in()
        with _shut():
            r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "overflowed", r.text)
        self.assertEqual(self._reports_holding(words), 0)
        after, _, unmarked = self._stored(qid)
        self.assertFalse(unmarked)
        self.assertTrue(after == before,
                        "the only recoverable copy was cut before her report "
                        "existed")

    def test_THE_LIMIT_the_drain_that_lands_it_does_not_cut_the_copy(self):
        """THE LIMIT OF THIS SLICE, PINNED (c). After an overflowed
        re-admission, the worker's beat lands her report, and the marked copy
        still holds her words and contact: the cut at the drain is the next
        slice of #517. This test goes red the day that slice lands, and that
        slice changes these two assertions on purpose."""
        tag = uuid.uuid4().hex
        qid, words, ref = self._dead_letter(tag)
        self._sign_in()
        with _shut():
            r = self._readmit(qid)
        self.assertEqual(r.json()["disposition"], "overflowed", r.text)
        self._beat()
        self.assertEqual(self._reports_holding(words), 1,
                         "the beat did not land the re-admitted report")
        self.assertTrue(self._holds(qid, words))
        self.assertTrue(self._holds(qid, ref))


if __name__ == "__main__":
    unittest.main()
