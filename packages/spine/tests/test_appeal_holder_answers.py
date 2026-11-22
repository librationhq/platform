"""ONLY THE SEAT THAT HOLDS AN APPEAL ANSWERS IT, AND THAT SEAT IS NEVER ONE
WHOSE ACT SHE CONTESTS (issue #651; decision #626, decided under the
founder's standing delegation of 22 November 2026).

A member who says "this is wrong" gets her second look from a second
person. Every witness here drives the public entries: her report and her
contest (`POST /api/reports`, the contest with her receipt), the console's
routes in a signed-in fictional seat's session, and her page
(`GET /r/{receipt}`, holding only her receipt). The failure each one names
is in the maker's list (`FAILURE-MODES.md` of the unit; P-, R- and
O-numbers below).

Every identity, campus, seat and endpoint here is fictional (the fictional
campus registry's seats; `example.edu`; `555-01xx`).
"""
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"
#: the fictional campus registry's seats (`db/fixtures/FICTIONAL_CAMPUS_
#: REGISTRY.md`, section 1): dean-rivera holds the campus-wide approval
#: right, ops-lead approves its zones only, r-okafor is the campus-wide
#: on-call role
DEAN, OPS, OKAFOR = "dean-rivera", "ops-lead", "r-okafor"
EP_PRIMARY, EP_BACKUP = "+15550171", "+15550172"
REASON = "Fictional: the notice log shows it reached her building."


class _Campus(unittest.TestCase):
    """The fictional campus on the class's own database; no tests."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        # every web report and contest counts against the web door's cap
        # (20 a minute); this module files more than that on one campus
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── the record, read by the owner connection ─────────────────────────
    def _q(self, sql, *params, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _row(self, appeal_id, tenant=T1):
        return self._q(
            "SELECT state, routed_to, answer_class, answered_by "
            "FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
            tenant, appeal_id, tenant=tenant)[0]

    def _staged(self, appeal_id, literal, tenant=T1):
        return self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = %s AND payload->>'appeal_id' = %s "
            "ORDER BY created_at, staging_seq",
            tenant, literal, appeal_id, tenant=tenant)

    def _written(self, tenant=T1):
        """Everything a refusal could have written: each appeal row whole,
        and the count of staged events, of clocks and of pages."""
        return (
            self._q("SELECT appeal_id, state, routed_to, answer_class, "
                    "answered_by FROM spine.appeals WHERE tenant_id = %s "
                    "ORDER BY appeal_id", tenant, tenant=tenant),
            self._q("SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s", tenant, tenant=tenant),
            self._q("SELECT appeal_id, started_at, escalated_at FROM "
                    "spine.appeal_clocks WHERE tenant_id = %s "
                    "ORDER BY appeal_id", tenant, tenant=tenant))

    # ── her side ─────────────────────────────────────────────────────────
    def _report(self, tag):
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": f"{tag}@example.edu",
            "content_text": f"The fictional Loop Hall {tag} lights are out."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def _contest(self, mine, words="This was wrong; nobody told me."):
        self.assertFalse(tripwire_hit(words), "fixture: the words alarm")
        self.client.cookies.clear()   # she holds only her receipt
        r = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "appealed", r.text)
        return r.json()

    def _her_page(self, receipt):
        self.client.cookies.clear()   # only the capability her receipt is
        r = self.client.get(f"/r/{receipt}")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(receipt in r.text, "a page carries its receipt")
        return r.text

    # ── the seat's side ──────────────────────────────────────────────────
    def _sign_in(self, handle):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _as(self, handle, method, path, body=None):
        self._sign_in(handle)
        r = self.client.request(method, path, json=body)
        self.client.cookies.clear()
        return r

    def _on_call(self, primary, backup=None):
        """The campus's on-call, set by the roster route (PG-1) as a seat
        would set it; it also points 0120's contact at the primary."""
        body = {"primary_ref": primary, "primary_endpoint": EP_PRIMARY}
        if backup is not None:
            body.update(backup_ref=backup, backup_endpoint=EP_BACKUP)
        r = self._as(DEAN, "PUT", "/api/console/oncall/roster", body)
        self.assertEqual(r.status_code, 200, r.text)

    def _not_campus(self, handle, card_id):
        r = self._as(handle, "POST", f"/api/console/cards/{card_id}/not-campus",
                     {"reason": "Fictional: the lights are the city's."})
        self.assertEqual(r.status_code, 200, r.text)

    def _answer(self, handle, appeal_id, outcome="covered", **extra):
        return self._as(handle, "POST",
                        f"/api/console/appeals/{appeal_id}/answer",
                        {"outcome": outcome, "reason": REASON, **extra})


class FirstWitness(_Campus):
    """Acceptance line 1: the test that fails on the base for the right
    reason."""

    def test_A1_the_seat_she_contests_does_not_answer_her(self):
        """P1. dean-rivera is the on-call (the roster route), closes her
        report as not the campus's and is the seat her contest would reach
        first. On the base the contest is routed to dean-rivera and its
        answer is 200, sealed in dean-rivera's name, and her page shows its
        outcome. Now dean-rivera's answer is refused, nothing is written,
        her page is byte for byte what it was, and her contest is held by
        another named human."""
        self._on_call(DEAN)
        mine = self._report("a1-contested")
        self._not_campus(DEAN, mine["card_id"])
        contest = self._contest(mine)
        before, page = self._written(), self._her_page(mine["receipt"])
        r = self._answer(DEAN, contest["appeal_id"],
                         "correctly_not_covered")
        self.assertEqual(
            r.status_code, 403,
            "the seat whose act she contests answered her contest: "
            f"{r.status_code} {r.text}")
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._staged(contest["appeal_id"],
                                      "appeal.answered"), [])
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "her page moved on a refusal")
        self.assertNotEqual(self._row(contest["appeal_id"])[1], DEAN,
                            "her contest is held by the seat she contests")

    def test_A1b_a_seat_that_holds_nothing_does_not_answer(self):
        """P2. ops-lead is the on-call and holds her contest; r-okafor holds
        nothing. On the base r-okafor's answer is 200. Now it is refused,
        and nothing is written."""
        self._on_call(OPS)
        mine = self._report("a1b-another")
        contest = self._contest(mine)
        self.assertEqual(self._row(contest["appeal_id"])[:2],
                         ("routed", OPS))
        before, page = self._written(), self._her_page(mine["receipt"])
        r = self._answer(OKAFOR, contest["appeal_id"])
        self.assertEqual(
            r.status_code, 403,
            "a seat that holds nothing answered her contest: "
            f"{r.status_code} {r.text}")
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)


if __name__ == "__main__":
    unittest.main()
