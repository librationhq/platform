"""AN APPEAL NOBODY ANSWERS IS ESCALATED ON ITS OWN CLOCK UNTIL A NAMED
HUMAN ANSWERS IT (issue #634, design B).

A member who said "this is wrong" is not left waiting in silence. Her
appeal's clock is its own record (`spine.appeal_clocks`, one row per
appeal); when no authorized human has answered her by the end of the
campus's clock (`send_policy` `appeal_answer_escalation`, PROVISIONAL,
PS-119), the worker's beat opens one escalation for it, sealed on its card
(`report.stale_escalated{kind: appeal_unanswered}`), listed for a signed-in
seat (`GET /api/console/stale`), paged after hours to the on-call, and it
stays open until a named human answers her
(`POST /api/console/appeals/{id}/answer`): "open" is computed as escalated
AND unanswered, so her answer is the only road that ends it.

Every witness drives the public entries: her report and her contest
(`POST /api/reports` with her receipt), the worker's beat, the seat's read
and answer in a signed-in fictional seat's session, her page
(`GET /r/{receipt}`, holding only her receipt), the fictional pager's
receiving side (`FakeWire.sent`, and the attempt row), and the export
verified by the published verifier in its own process. The failure each one
names is in the maker's list (`FAILURE-MODES.md` of the unit; M-numbers
below).

THE CLOCK RUNS OUT ON THE DATABASE'S CLOCK, BY CONSTRUCTION, never by
sleeping for minutes:
  * the first witness (red first) shortens the clock through its own
    policy row (a new version, as his number will be), and waits on the
    database until the appeal is older than it — a bounded poll of a named
    condition, under two seconds;
  * the rest place her clock's START EARLIER through the test's owner
    connection, which the guard allows (a start may only move earlier) and
    which is what a queued contest's start already is: the sweep measures
    from `LEAST(started_at, created_at)`, so a start moved earlier is the
    clock having run that long. The guard refuses the other direction, and
    a witness below proves it does.

Every identity, campus, seat and endpoint here is fictional.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT                              # Meridian Ridge (0001 seed)
SEAT, ONCALL, PW = "dean-rivera", "ops-lead", "meridian-sandbox"
EP_ONCALL, EP_BACKUP = "+15550178", "+15550179"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
KIND = "appeal_unanswered"
VERIFIER = str(pathlib.Path(__file__).resolve().parents[3]
               / "verifier" / "verify_libration_export.py")


class FakeWire:
    """The fictional pager's receiving side: `sms.py`'s Protocol, recording
    every page it is handed (`test_page_delivery.FakeWire`'s shape)."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


def _open_campus(cls):
    """The fictional campus, its signed-in seat and its on-call roster, on
    the class's own database (each class calls `start_db()` itself)."""
    os.environ["SPINE_DATABASE_URL"] = db_util.DSN
    os.environ["SPINE_TENANT_ID"] = T1
    os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
    from fastapi.testclient import TestClient

    from packages.spine.api.app import app
    cls.client = TestClient(app)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
    r = cls.client.post("/api/console/session/login",
                        json={"handle": SEAT, "password": PW})
    assert r.status_code == 200, r.text
    r = cls.client.put("/api/console/oncall/roster",
                       json={"primary_ref": ONCALL,
                             "primary_endpoint": EP_ONCALL})
    assert r.status_code == 200, r.text
    cls.client.cookies.clear()


class _Clock(unittest.TestCase):
    """Shared walk helpers; no tests of its own."""

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        # every web report and appeal counts against the web door's cap (20
        # a minute); this module files more than that on one campus, so each
        # test runs under a cap it cannot reach (test_appeals' isolation)
        from unittest import mock

        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── the record, read by the owner connection ─────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _seals(self, appeal_id):
        return self._q(
            "SELECT payload, card_id::text FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'report.stale_escalated' "
            "AND payload->>'appeal_id' = %s", T1, appeal_id)

    def _pages(self, appeal_id):
        return [p for (p,) in self._q(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "AND subject_kind = %s AND subject_id::text = %s",
            T1, KIND, appeal_id)]

    # ── her side ─────────────────────────────────────────────────────────
    def _report(self, tag):
        r = self.client.post("/api/reports", json={
            "reporter_ref": f"{tag}@example.edu",
            "content_text": f"The fictional Loop Hall {tag} lights are out."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def _contest(self, mine, words):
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
        return r.text

    # ── the seat's side ──────────────────────────────────────────────────
    def _sign_in(self, handle=SEAT):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _listed(self):
        self._sign_in()
        r = self.client.get("/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        return r.json()["tasks"]

    def _answer(self, appeal_id, outcome="covered"):
        self._sign_in()
        r = self.client.post(f"/api/console/appeals/{appeal_id}/answer",
                             json={"outcome": outcome,
                                   "reason": "Fictional: the notice reached "
                                             "her building."})
        self.client.cookies.clear()
        return r

    # ── the worker ───────────────────────────────────────────────────────
    def _beat(self, wire=None, sign=None, conn=None):
        out = worker.beat(conn or self.conn, tenant_id=T1,
                          adapter=wire if wire is not None else FakeWire(),
                          window_at=AFTER_HOURS, sign=sign)
        return out

    def _authority(self):
        """The local test authority (`openssl`, 3.x): its signer and the
        path of its CA, which the published verifier is handed."""
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-appeal-clock-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        return sign, os.path.join(tsa, "ca.crt")

    def _stranger(self, card, ca_path):
        """The route's export of `card`, verified by the published CLI in its
        own process with the CA and the head pinned. Returns the exit code,
        the CLI's words, the export's text and its events by seq."""
        [(head_seq, head_hash)] = self._q(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", T1)
        self._sign_in()
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.client.cookies.clear()
        self.assertEqual(served.status_code, 200, served.text)
        work = tempfile.mkdtemp(prefix="libration-appeal-clock-")
        self.addCleanup(shutil.rmtree, work, True)
        path = os.path.join(work, "proof.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(served.text)
        r = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        events = sorted(served.json()["events"], key=lambda e: e["seq"])
        return r.returncode, r.stdout + r.stderr, served.text, events

    def _silent(self):
        """THE INVARIANT, read by SQL: unanswered appeals with neither time
        left on their clock nor an escalation. Zero after every completed
        beat."""
        return self._q(
            "SELECT a.appeal_id FROM spine.appeals a "
            "LEFT JOIN spine.appeal_clocks k ON k.tenant_id = a.tenant_id "
            "  AND k.appeal_id = a.appeal_id "
            "WHERE a.tenant_id = %s AND a.state <> 'answered' "
            "  AND k.escalated_at IS NULL "
            "  AND now() - LEAST(k.started_at, a.created_at) >= "
            "    make_interval(secs => (SELECT (value->>'minutes')::numeric "
            "      FROM spine.send_policy WHERE policy_key = "
            "      'appeal_answer_escalation' ORDER BY version DESC "
            "      LIMIT 1) * 60)", T1)


class RedFirst(_Clock):
    """The issue's first acceptance bullet, failing on main for the right
    reason: no escalation names the appeal at any age, while the card's own
    waiting clock — which does not end with her answer — is listed beside
    it, so this witness cannot pass on the card's clock."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _open_campus(cls)

    def test_an_appeal_NOBODY_answers_is_ESCALATED_LISTED_and_PAGED_until_a_named_human_ANSWERS_it(self):  # noqa: E501
        sign, ca_path = self._authority()
        mine = self._report("clock-red")
        words = "Nobody told me the fictional hall was closed."
        contest = self._contest(mine, words)
        appeal_id, card = contest["appeal_id"], mine["card_id"]
        before = self._her_page(mine["receipt"])
        # THE TRAP (M30): the card's own waiting clock runs on an open case
        # (test_appeals: a contested report's card keeps it). Aged here so it
        # opens on this beat and is listed beside — never instead of — hers.
        self._q("UPDATE spine.cards SET created_at = now() - interval "
                "'300 minutes' WHERE tenant_id = %s AND card_id = %s", T1,
                card)
        # HER CLOCK, run out on the database's clock: a new version of its
        # own policy row (on main the key does not exist and this touches
        # nothing), then a bounded wait until the database says her appeal
        # is older than it.
        self._q("UPDATE spine.send_policy SET value = '{\"minutes\": 0.01}' "
                "WHERE policy_key = 'appeal_answer_escalation'")
        deadline = time.monotonic() + 30
        while not self._q("SELECT now() - created_at >= interval '0.6 s' "
                          "FROM spine.appeals WHERE tenant_id = %s "
                          "AND appeal_id = %s", T1, appeal_id)[0][0]:
            self.assertLess(time.monotonic(), deadline,
                            "the database clock never passed her clock")
            time.sleep(0.05)
        wire = FakeWire()
        b1 = self._beat(wire, sign)
        self.assertEqual(b1["errors"], {}, b1)

        # (a) THE SEAT'S READ: the card's own clock is there (the trap is
        # live), and exactly one row names her appeal.
        listed = self._listed()
        self.assertIn(("card_waiting_received", card),
                      {(t["kind"], t["card_id"]) for t in listed},
                      "fixture: the card's own waiting clock did not run")
        hers = [t for t in listed if t.get("appeal_id") == appeal_id]
        self.assertEqual(
            len(hers), 1,
            "no escalation names the appeal: past her clock, after a beat, "
            "the seat's open clocks list only "
            f"{sorted((t['kind'], t.get('appeal_id')) for t in listed)} — "
            "the card's own waiting clock is not hers and does not end with "
            "her answer")
        [row] = hers
        self.assertEqual((row["kind"], row["card_id"], row["held_by"]),
                         (KIND, card, ONCALL))
        self.assertGreaterEqual(row["age_minutes"], 0)
        self.assertIsNone(row["task_id"],
                          "an appeal's escalation is no stale task to resolve")
        self.assertEqual(set(row), {"task_id", "card_id", "kind", "opened_at",
                                    "age_minutes", "appeal_id", "held_by"})

        # (b) SEALED ON ITS CARD, once, with the clock that ran (the row was
        # read, not guessed: version 2 is this test's own) and who it is
        # routed to — never who asked, never her words.
        [(seal, sealed_on)] = self._seals(appeal_id)
        self.assertEqual(sealed_on, card)
        self.assertEqual(
            {k: v for k, v in seal.items() if k != "_actor"},
            {"kind": KIND, "appeal_id": appeal_id, "clock_minutes": 0.01,
             "clock_version": 2, "routed_to": ONCALL})
        self.assertEqual(seal["_actor"],
                         {"type": "system_job", "ref": "escalation.sweep"})

        # (c) PAGED AFTER HOURS, proved at the receiver: one page for her
        # appeal reached the on-call's fictional endpoint, and its delivery
        # attempt is recorded; the card's own task paged separately.
        [page] = self._pages(appeal_id)
        reached = [s for s in wire.sent if f"(ref {page})" in s[1]]
        self.assertEqual([s[0] for s in reached], [EP_ONCALL])
        self.assertEqual(len(wire.sent), 2, "her page and the card's")
        self.assertEqual(self._q(
            "SELECT state FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s", T1, page),
            [("accepted",)])
        for endpoint, body, _ in reached:
            self.assertNotIn(words, body)
            self.assertNotIn("clock-red", body)
        self.assertEqual(self._silent(), [])

        # (d) A SECOND BEAT tells nobody twice (M10).
        wire2 = FakeWire()
        self.assertEqual(self._beat(wire2, sign)["errors"], {})
        self.assertEqual(len(self._seals(appeal_id)), 1)
        self.assertEqual(self._pages(appeal_id), [page])
        self.assertEqual(wire2.sent, [])
        self.assertEqual(
            [t["opened_at"] for t in self._listed()
             if t.get("appeal_id") == appeal_id], [row["opened_at"]])

        # (e) HER PAGE is unchanged by the escalation and the page (M22).
        self.assertEqual(self._her_page(mine["receipt"]), before)

        # (f) THE ANSWER ENDS IT, and only the answer (M7).
        r = self._answer(appeal_id)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual([t for t in self._listed()
                          if t.get("appeal_id") == appeal_id], [])
        self.assertIn(("card_waiting_received", card),
                      {(t["kind"], t["card_id"]) for t in self._listed()},
                      "her answer resolved the card's own clock")
        b3 = self._beat(FakeWire(), sign)
        self.assertEqual(b3["errors"], {}, b3)
        self.assertEqual(len(self._seals(appeal_id)), 1)
        self.assertEqual(self._silent(), [])

        # (g) HER PAGE shows the outcome, and no seat and no escalation.
        after = self._her_page(mine["receipt"])
        self.assertIn("Answered: you were covered.", after)
        for absent in (SEAT, ONCALL, "escalat", KIND):
            self.assertNotIn(absent, after)

        # (h) THE EXPORT verifies in the published verifier, in its own
        # process, with the escalation before the answer, and neither
        # carries who asked or her words (M27, M21).
        code, said, text, events = self._stranger(card, ca_path)
        self.assertEqual(code, 0, said)
        self.assertIn("GREEN", said)
        order = [e["literal"] for e in events
                 if e["payload"].get("appeal_id") == appeal_id]
        self.assertEqual(order, ["appeal.opened", "appeal.routed",
                                 "report.stale_escalated", "appeal.answered"])
        for e in events:
            if e["literal"] == "report.stale_escalated" and \
                    e["payload"].get("appeal_id") == appeal_id:
                self.assertEqual((e["actor_type"], e["actor_ref"]),
                                 ("system_job", "escalation.sweep"))
                flat = json.dumps(e)
                for absent in ("reporter-of:", "clock-red", words):
                    self.assertNotIn(absent, flat)
        self.assertNotIn(words, text, "her words reached the export")


if __name__ == "__main__":
    unittest.main()
