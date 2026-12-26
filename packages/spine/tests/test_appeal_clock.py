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
    policy row (a new version, as his number will be) to the shortest the
    schema admits, one whole minute, and moves her start two minutes
    earlier (round one of the attack: a clock under a minute is refused,
    so it no longer waits on the database's clock);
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
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT                              # Meridian Ridge (0001 seed)
SEAT, ONCALL, PW = "dean-rivera", "ops-lead", "meridian-sandbox"
EP_ONCALL, EP_BACKUP = "+12015550178", "+12015550179"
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
        # (2026-11-22, issue #651: ~~self._sign_in()~~, SEAT: only the seat
        # that holds her appeal answers it, read here from the record)
        [(holder, question)] = self._q(
            "SELECT routed_to, NOT concerns ? 'report_id' FROM spine.appeals "
            "WHERE appeal_id = %s", appeal_id)
        self._sign_in(holder)
        body = {"outcome": outcome,
                "reason": "Fictional: the notice reached her building."}
        if question and outcome != "record_expired":
            # (issue #651) a question with no object's answer names the
            # cards it was checked against: none here
            body["checked_cards"] = []
        r = self.client.post(f"/api/console/appeals/{appeal_id}/answer",
                             json=body)
        self.client.cookies.clear()
        return r

    # ── the worker ───────────────────────────────────────────────────────
    def _beat(self, wire=None, sign=None, conn=None, window=AFTER_HOURS):
        out = worker.beat(conn or self.conn, tenant_id=T1,
                          adapter=wire if wire is not None else FakeWire(),
                          window_at=window, sign=sign)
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
        # own policy row, the shortest the schema admits (one whole minute;
        # on main the key does not exist and this touches nothing), and her
        # clock's start moved two minutes earlier, the one direction the
        # guard allows (on main there is no clock to move, and this moves
        # nothing). (Round one of the attack, D3: a clock under one minute
        # is refused, so this no longer waits on a 0.01-minute clock.)
        self._q("UPDATE spine.send_policy SET value = '{\"minutes\": 1}' "
                "WHERE policy_key = 'appeal_answer_escalation'")
        if self._q("SELECT to_regclass('spine.appeal_clocks')")[0][0]:
            self._q("UPDATE spine.appeal_clocks SET started_at = started_at "
                    "- interval '2 minutes' WHERE tenant_id = %s "
                    "AND appeal_id = %s", T1, appeal_id)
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
            {"kind": KIND, "appeal_id": appeal_id, "clock_minutes": 1,
             "clock_version": 2, "routed_to": ONCALL})
        self.assertIs(type(seal["clock_minutes"]), int,
                      "the seal's clock passed through a float")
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


T2 = "00000000-0000-4000-8000-0000000006a2"      # fictional; no on-call
T2_SEAT = "two-desk"


class Crash(BaseException):
    """The process dying between two writes (not an `Exception`: no organ
    catches it, so it leaves the beat as a killed process would)."""


def _second_campus(cls):
    """A second fictional campus with one seat and no on-call contact, no
    roster and no assignee: nobody to hold an appeal."""
    with cls.conn.cursor() as cur:
        cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic) VALUES (%s, 'appeal-clock-two', "
                    "'Appeal Clock Two College', true)", (T2,))
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, "
                    "'Two Desk', crypt(%s, gen_salt('bf')))",
                    (T2, T2_SEAT, PW))
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))


def _waiting_on_a_lock(conn, n, like, bound=30):
    """A bounded poll of a named condition: `n` backends waiting on a lock
    while running a statement that matches `like`."""
    deadline = time.monotonic() + bound
    while True:
        got = conn.execute(
            "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = "
            "'Lock' AND query ILIKE %s", (like,)).fetchone()[0]
        if got >= n:
            return
        if time.monotonic() > deadline:
            raise AssertionError(f"fixture: {got} of {n} never waited")
        time.sleep(0.02)


def _beat_apart(results, key, wire):
    """One beat of the worker on its own connection, as a second worker
    process would run it; its report (or what it raised) lands in
    `results[key]`."""
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    try:
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        results[key] = worker.beat(conn, tenant_id=T1, adapter=wire,
                                   window_at=AFTER_HOURS)
    except BaseException as exc:  # noqa: BLE001 — reported to the test
        results[key] = exc
    finally:
        conn.close()


class _Walks(_Clock):
    """More helpers; no tests of its own."""

    def _age(self, appeal_id, minutes=300, tenant=T1):
        """Her clock's START moved EARLIER by the owner — the one direction
        the guard allows (a later start is refused: see the guard witness).
        The sweep measures from LEAST(started_at, created_at), so this is the
        clock having run `minutes`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute("UPDATE spine.appeal_clocks SET started_at = "
                        "started_at - make_interval(mins => %s) WHERE "
                        "tenant_id = %s AND appeal_id = %s",
                        (minutes, tenant, appeal_id))
            self.assertEqual(cur.rowcount, 1, "fixture: no clock row")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))

    def _clock(self, appeal_id):
        return self._q(
            "SELECT started_at, escalated_at, clock_minutes, clock_version "
            "FROM spine.appeal_clocks WHERE tenant_id = %s "
            "AND appeal_id = %s", T1, appeal_id)

    def _mine(self, appeal_id, listed=None):
        listed = self._listed() if listed is None else listed
        return [t for t in listed if t.get("appeal_id") == appeal_id]

    def _policy(self):
        return self._q(
            "SELECT (value->>'minutes')::numeric, version FROM "
            "spine.send_policy WHERE policy_key = 'appeal_answer_escalation' "
            "ORDER BY version DESC LIMIT 1")[0]

    def _unanchored(self, who, words, where="Loop Annex", when="Tuesday"):
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": who, "content_text": words,
            "appeal": {"where": where, "when": when}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "appealed", r.text)
        return r.json()

    def _escalated(self, tag):
        """One of her contests on her own report, past its clock, after one
        beat: returns her reply, her contest and the receiving wire."""
        mine = self._report(tag)
        contest = self._contest(
            mine, f"Nobody told me about the {tag} outage, fictionally.")
        self._age(contest["appeal_id"])
        wire = FakeWire()
        out = self._beat(wire)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(len(self._mine(contest["appeal_id"])), 1)
        return mine, contest, wire



class AppealClock(_Walks):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _open_campus(cls)
        _second_campus(cls)

    # ── M2 · a CLOSED case ───────────────────────────────────────────────
    def test_a_contest_of_a_CLOSED_case_ESCALATES_and_the_case_STAYS_closed(self):  # noqa: E501
        mine = self._report("clock-closed")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{mine['card_id']}/not-campus",
                             json={"reason": "Fictional: not this campus."})
        self.assertEqual(r.status_code, 200, r.text)
        contest = self._contest(mine, "It was ours, fictionally, and nobody "
                                      "told me.")
        self._age(contest["appeal_id"])
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        [row] = self._mine(contest["appeal_id"])
        self.assertEqual(row["card_id"], mine["card_id"])
        [(seal, card)] = self._seals(contest["appeal_id"])
        self.assertEqual((seal["kind"], card), (KIND, mine["card_id"]))
        self.assertEqual(self._q(
            "SELECT base, stale_pending FROM spine.cards WHERE tenant_id = %s "
            "AND card_id = %s", T1, mine["card_id"]),
            [("closed_not_campus", False)],
            "the appeal's escalation moved her case")
        self.assertEqual(len(self._pages(contest["appeal_id"])), 1)

    # ── M3 · no report at all ────────────────────────────────────────────
    def test_an_UNANCHORED_appeal_ESCALATES_on_its_OWN_card(self):
        said = self._unanchored("clock-bare@example.edu",
                                "I should have been told about the fictional "
                                "annex leak.", where="Loop Annex west")
        self._age(said["appeal_id"])
        # the waiting-card clock still never takes the appeal's own card
        self._q("UPDATE spine.cards SET created_at = now() - interval "
                "'2 days' WHERE tenant_id = %s AND card_id = %s", T1,
                said["card_id"])
        self.assertEqual(self._beat()["errors"], {})
        [row] = self._mine(said["appeal_id"])
        self.assertEqual((row["card_id"], row["held_by"]),
                         (said["card_id"], ONCALL))
        [(seal, card)] = self._seals(said["appeal_id"])
        self.assertEqual(card, said["card_id"])
        self.assertEqual(self._q(
            "SELECT kind FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s", T1, said["card_id"]), [],
            "the waiting-card clock took the appeal's own card")

    # ── M4 · two unanswered appeals on one card ──────────────────────────
    def test_TWO_appeals_on_ONE_card_each_ESCALATE_on_their_own_clock(self):
        words = "Nobody told us the fictional annex boiler failed."
        first = self._unanchored("clock-two-a@example.edu", words,
                                 where="Loop Annex boiler room")
        second = self._unanchored("clock-two-b@example.edu", words,
                                  where="Loop Annex boiler room")
        self.assertEqual(first["card_id"], second["card_id"],
                         "fixture: the second did not join the first's card")
        self.assertNotEqual(first["appeal_id"], second["appeal_id"])
        both = (first["appeal_id"], second["appeal_id"])
        # each on its OWN clock: the first runs out while the second still
        # has time; then the second runs out on a card that already carries
        # an open escalation, and is escalated all the same
        for n, appeal_id in enumerate(both):
            self._age(appeal_id)
            wire = FakeWire()
            self.assertEqual(self._beat(wire)["errors"], {})
            listed = self._listed()
            with self.subTest(appeal=appeal_id):
                self.assertEqual(len(self._mine(appeal_id, listed)), 1)
                self.assertEqual(len(self._seals(appeal_id)), 1)
                [page] = self._pages(appeal_id)
                self.assertEqual(
                    [s[0] for s in wire.sent if f"(ref {page})" in s[1]],
                    [EP_ONCALL])
                if n == 0:
                    self.assertEqual(self._mine(both[1], listed), [],
                                     "the second escalated on the first's "
                                     "clock")
        # answering one leaves the other open, listed and never re-told
        self.assertEqual(self._answer(first["appeal_id"]).status_code, 200)
        listed = self._listed()
        self.assertEqual(self._mine(first["appeal_id"], listed), [])
        self.assertEqual(len(self._mine(second["appeal_id"], listed)), 1)
        self.assertEqual(self._beat()["errors"], {})
        self.assertEqual(len(self._mine(second["appeal_id"])), 1)
        for appeal_id in both:
            self.assertEqual(len(self._seals(appeal_id)), 1)
            self.assertEqual(len(self._pages(appeal_id)), 1)

    # ── M31 · paged after hours, and only while open ─────────────────────
    def test_an_escalation_opened_in_DAYLIGHT_is_paged_at_NIGHT_only_while_she_is_UNANSWERED(self):  # noqa: E501
        daylight = lambda now: "business_hours"  # noqa: E731
        open_ = self._contest(self._report("clock-day-open"),
                              "Fictionally, still nobody.")["appeal_id"]
        shut = self._contest(self._report("clock-day-shut"),
                             "Fictionally, answered by day.")["appeal_id"]
        self._age(open_)
        self._age(shut)
        wire = FakeWire()
        out = self._beat(wire, window=daylight)
        self.assertEqual(out["errors"], {}, out)
        for appeal_id in (open_, shut):
            self.assertEqual(len(self._mine(appeal_id)), 1)
            self.assertEqual(self._pages(appeal_id), [],
                             "the page lane paged in business hours")
        self.assertEqual(wire.sent, [])
        self.assertEqual(self._answer(shut).status_code, 200)
        wire = FakeWire()
        self.assertEqual(self._beat(wire)["errors"], {})
        [page] = self._pages(open_)
        self.assertEqual([s[0] for s in wire.sent if f"(ref {page})" in s[1]],
                         [EP_ONCALL])
        self.assertEqual(self._pages(shut), [],
                         "an answered appeal was paged")

    # ── M5 · answered before the clock ───────────────────────────────────
    def test_an_appeal_ANSWERED_before_its_clock_NEVER_escalates(self):
        mine = self._report("clock-early")
        contest = self._contest(mine, "Fictionally, I was not told in time.")
        self.assertEqual(self._answer(contest["appeal_id"]).status_code, 200)
        self._age(contest["appeal_id"])
        wire = FakeWire()
        self.assertEqual(self._beat(wire)["errors"], {})
        self.assertEqual(self._mine(contest["appeal_id"]), [])
        self.assertEqual(self._seals(contest["appeal_id"]), [])
        self.assertEqual(self._pages(contest["appeal_id"]), [])
        [(_, escalated, _, _)] = self._clock(contest["appeal_id"])
        self.assertIsNone(escalated)

    # ── M6 · the answer and ONLY the answer ──────────────────────────────
    def test_NO_road_but_her_ANSWER_ends_it(self):
        _, contest, _ = self._escalated("clock-only")
        appeal_id = contest["appeal_id"]
        # the generic resolve route touches stale tasks only
        self._sign_in()
        r = self.client.post(f"/api/console/stale/{appeal_id}/resolve",
                             json={"reason": "Fictional: handled."})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 409, r.text)
        for sql, guard in (
                ("DELETE FROM spine.appeal_clocks WHERE appeal_id = %s",
                 "an appeal's clock is kept"),
                ("UPDATE spine.appeal_clocks SET escalated_at = NULL, "
                 "clock_minutes = NULL, clock_version = NULL "
                 "WHERE appeal_id = %s", "is not withdrawn or rewritten"),
                ("UPDATE spine.appeal_clocks SET escalated_at = now() "
                 "+ interval '1 day' WHERE appeal_id = %s",
                 "is not withdrawn or rewritten"),
                ("UPDATE spine.appeal_clocks SET started_at = now() "
                 "WHERE appeal_id = %s", "never starts later"),
                ("UPDATE spine.appeal_clocks SET appeal_id = "
                 "gen_random_uuid() WHERE appeal_id = %s",
                 "is not re-keyed")):
            with self.subTest(sql=sql), self.assertRaises(
                    psycopg.errors.CheckViolation) as refused:
                self._q(sql, appeal_id)
            self.assertIn(guard, str(refused.exception))
        with self.assertRaises(psycopg.errors.CheckViolation) as refused:
            self._q("TRUNCATE spine.appeal_clocks")
        self.assertIn("an appeal's clock is kept", str(refused.exception))
        # replica mode does not turn the guard off (ENABLE ALWAYS)
        with psycopg.connect(db_util.DSN, autocommit=True) as replica:
            replica.execute("SET session_replication_role = replica")
            with self.assertRaises(psycopg.errors.CheckViolation):
                replica.execute("DELETE FROM spine.appeal_clocks "
                                "WHERE appeal_id = %s", (appeal_id,))
        # the application's own role: no DELETE at all, and its UPDATE meets
        # the guard
        with psycopg.connect(db_util.DSN, autocommit=True) as app:
            app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            app.execute("SET ROLE spine_app")
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                app.execute("DELETE FROM spine.appeal_clocks "
                            "WHERE appeal_id = %s", (appeal_id,))
            with self.assertRaises(psycopg.errors.CheckViolation):
                app.execute("UPDATE spine.appeal_clocks SET escalated_at = "
                            "NULL, clock_minutes = NULL, clock_version = "
                            "NULL WHERE appeal_id = %s", (appeal_id,))
        self.assertEqual(len(self._mine(appeal_id)), 1,
                         "a road other than her answer ended it")
        self.assertEqual(self._beat()["errors"], {})
        self.assertEqual(len(self._seals(appeal_id)), 1)

    # ── M30 · the card's clock is not hers ───────────────────────────────
    def test_resolving_the_CARD_s_clock_leaves_HERS_open(self):
        mine = self._report("clock-trap")
        contest = self._contest(mine, "Fictionally nobody has looked at it.")
        self._q("UPDATE spine.cards SET created_at = now() - interval "
                "'300 minutes' WHERE tenant_id = %s AND card_id = %s", T1,
                mine["card_id"])
        self._age(contest["appeal_id"])
        self.assertEqual(self._beat()["errors"], {})
        [task] = [t for t in self._listed() if t["task_id"]
                  and t["card_id"] == mine["card_id"]]
        self._sign_in()
        r = self.client.post(f"/api/console/stale/{task['task_id']}/resolve",
                             json={"reason": "Fictional: the card moved."})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(len(self._mine(contest["appeal_id"])), 1,
                         "resolving the card's clock ended her escalation")

    # ── M8 · the answer races the sweep ──────────────────────────────────
    def test_the_ANSWER_racing_the_SWEEP_never_leaves_an_escalation_on_an_answered_appeal(self):  # noqa: E501
        import threading

        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        mine = self._report("clock-race")
        contest = self._contest(mine, "Fictionally, this was wrong.")
        appeal_id = contest["appeal_id"]
        self._age(appeal_id)
        seat = TestClient(app)
        # (issue #651: ~~SEAT~~ the on-call that holds her appeal answers it)
        r = seat.post("/api/console/session/login",
                      json={"handle": ONCALL, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        answered = {}

        def answer():
            answered["r"] = seat.post(
                f"/api/console/appeals/{appeal_id}/answer",
                json={"outcome": "covered", "reason": "Fictional: told."})
        results = {}
        with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
            blocker.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
            with blocker.transaction():
                blocker.execute("SELECT 1 FROM spine.appeals WHERE "
                                "appeal_id = %s FOR UPDATE", (appeal_id,))
                # her answer first in the lock's queue, then the sweep, which
                # has already read her as due
                a = threading.Thread(target=answer)
                a.start()
                _waiting_on_a_lock(self.conn, 1, "%FOR UPDATE%")
                b = threading.Thread(
                    target=_beat_apart,
                    args=(results, "beat", FakeWire()))
                b.start()
                _waiting_on_a_lock(self.conn, 1, "%FOR SHARE%")
            a.join(60)
            b.join(60)
        self.assertEqual(answered["r"].status_code, 200, answered["r"].text)
        self.assertEqual(results["beat"]["errors"], {}, results["beat"])
        [(_, escalated, _, _)] = self._clock(appeal_id)
        self.assertIsNone(escalated, "an answered appeal escalated")
        self.assertEqual(self._seals(appeal_id), [])
        self.assertEqual(self._pages(appeal_id), [])

    # ── M11 · two beats at once ──────────────────────────────────────────
    def test_TWO_beats_AT_ONCE_open_ONE_escalation_ONE_seal_ONE_page(self):
        import threading
        mine = self._report("clock-twin")
        contest = self._contest(mine, "Fictionally, I was skipped.")
        appeal_id = contest["appeal_id"]
        self._age(appeal_id)
        results, wires = {}, (FakeWire(), FakeWire())
        with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
            blocker.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
            with blocker.transaction():
                blocker.execute("SELECT 1 FROM spine.appeals WHERE "
                                "appeal_id = %s FOR UPDATE", (appeal_id,))
                beats = [threading.Thread(
                    target=_beat_apart,
                    args=(results, n, wires[n])) for n in (0, 1)]
                for t in beats:
                    t.start()
                _waiting_on_a_lock(self.conn, 2, "%FOR SHARE%")
            for t in beats:
                t.join(120)
        for n in (0, 1):
            self.assertEqual(results[n]["errors"], {}, results[n])
        self.assertEqual(sum(results[n]["appeal_clock"]["escalated"]
                             for n in (0, 1)), 1,
                         "both beats escalated: one was told twice")
        self.assertEqual(len(self._seals(appeal_id)), 1)
        [page] = self._pages(appeal_id)
        sent = [s for w in wires for s in w.sent if f"(ref {page})" in s[1]]
        self.assertEqual(len(sent), 1, "the on-call was paged twice")
        self.assertEqual(len(self._mine(appeal_id)), 1)

    # ── M12 · a restarted worker ─────────────────────────────────────────
    def test_a_RESTARTED_worker_tells_NOBODY_twice(self):
        _, contest, _ = self._escalated("clock-restart")
        appeal_id = contest["appeal_id"]
        [before] = self._clock(appeal_id)
        env = {"PATH": os.environ["PATH"], "SPINE_DATABASE_URL": db_util.DSN,
               "SPINE_TENANT_ID": T1, "TMPDIR": os.environ.get("TMPDIR", "")}
        r = subprocess.run(
            [sys.executable, "-m", "packages.spine.worker", "--once"],
            cwd=str(pathlib.Path(__file__).resolve().parents[3]), env=env,
            capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        [line] = [json.loads(s.split("beat: ", 1)[1])
                  for s in r.stderr.splitlines() if s.startswith("beat: ")]
        self.assertEqual(line["appeal_clock"], {"escalated": 0}, line)
        self.assertNotIn("appeal_clock", line.get("errors", {}))
        self.assertEqual(self._clock(appeal_id), [before])
        self.assertEqual(len(self._seals(appeal_id)), 1)
        self.assertEqual(len(self._pages(appeal_id)), 1)

    # ── M13 · a beat stopped between its writes ──────────────────────────
    def test_a_beat_STOPPED_between_its_writes_leaves_NOTHING_half_written(self):  # noqa: E501
        from unittest import mock

        from packages.spine import escalation
        mine = self._report("clock-crash")
        contest = self._contest(mine, "Fictionally, I am still waiting.")
        appeal_id = contest["appeal_id"]
        self._age(appeal_id)
        real = escalation.json.dumps

        def dies_before_the_seal(obj, *a, **k):
            if (isinstance(obj, dict) and obj.get("kind") == KIND
                    and obj.get("appeal_id") == appeal_id):
                raise Crash()   # after the clock row's write, before the seal
            return real(obj, *a, **k)
        with mock.patch.object(escalation.json, "dumps",
                               dies_before_the_seal):
            with self.assertRaises(Crash):
                self._beat()
        [(_, escalated, _, _)] = self._clock(appeal_id)
        self.assertIsNone(escalated, "an escalation was written with no seal")
        self.assertEqual(self._seals(appeal_id), [])
        self.assertEqual(self._mine(appeal_id), [])
        self.assertEqual(self._beat()["errors"], {})
        self.assertEqual(len(self._seals(appeal_id)), 1)
        self.assertEqual(len(self._mine(appeal_id)), 1)
        self.assertEqual(len(self._pages(appeal_id)), 1)

    # ── M14 · one bad appeal never silences the rest ─────────────────────
    def test_ONE_appeal_that_cannot_be_written_never_SILENCES_the_others(self):  # noqa: E501
        from unittest import mock

        from packages.spine import escalation
        bad = self._contest(self._report("clock-bad"),
                            "Fictionally, the first one.")["appeal_id"]
        good = self._contest(self._report("clock-good"),
                             "Fictionally, the second one.")["appeal_id"]
        self._age(bad)
        self._age(good)
        real = escalation.json.dumps

        def refuses_one(obj, *a, **k):
            if (isinstance(obj, dict) and obj.get("kind") == KIND
                    and obj.get("appeal_id") == bad):
                raise RuntimeError("fixture: this appeal cannot be sealed")
            return real(obj, *a, **k)
        with mock.patch.object(escalation.json, "dumps", refuses_one):
            out = self._beat()
        self.assertIn("could not be escalated", out["errors"]["appeal_clock"])
        self.assertEqual(out["appeal_clock"]["failed"], {"RuntimeError": 1})
        # D4 (round one of the attack): the beat NAMES the appeal it could
        # not escalate (an appeal id is a reference, never her data), so a
        # seat can find her; a count alone names nobody.
        self.assertEqual(out["appeal_clock"]["failed_appeals"], [bad])
        self.assertIn(bad, out["errors"]["appeal_clock"])
        self.assertNotIn(good, out["errors"]["appeal_clock"])
        self.assertGreaterEqual(out["appeal_clock"]["escalated"], 1)
        self.assertNotIn("stale", out["errors"])
        self.assertIn("page", out)
        self.assertEqual(len(self._mine(good)), 1)
        self.assertEqual(self._mine(bad), [])
        self.assertEqual(self._beat()["errors"], {})
        self.assertEqual(len(self._mine(bad)), 1)
        self.assertEqual(len(self._seals(bad)), 1)

    # ── M16 · the routed seat has left ───────────────────────────────────
    def test_a_ROUTED_seat_that_LEFT_holds_nothing_and_the_ON_CALL_is_paged(self):  # noqa: E501
        mine = self._report("clock-left")
        contest = self._contest(mine, "Fictionally, my contest went nowhere.")
        appeal_id = contest["appeal_id"]
        self.assertEqual(self._q(
            "SELECT routed_to FROM spine.appeals WHERE appeal_id = %s",
            appeal_id), [(ONCALL,)])
        # the routed seat leaves, and another seat takes the on-call
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": SEAT,
                                  "primary_endpoint": EP_BACKUP})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", T1, ONCALL)

        def back():
            self._q("UPDATE spine.operators SET active = true WHERE "
                    "tenant_id = %s AND handle = %s", T1, ONCALL)
            self._sign_in()
            self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": EP_ONCALL})
            self.client.cookies.clear()
        self.addCleanup(back)
        self._age(appeal_id)
        wire = FakeWire()
        self.assertEqual(self._beat(wire)["errors"], {})
        [row] = self._mine(appeal_id)
        self.assertIsNone(row["held_by"], "a seat that left holds it")
        [(seal, _)] = self._seals(appeal_id)
        self.assertEqual(seal["routed_to"], ONCALL)
        [page] = self._pages(appeal_id)
        self.assertEqual([s[0] for s in wire.sent if f"(ref {page})" in s[1]],
                         [EP_BACKUP], "the page did not reach the on-call")

    # ── M17 · a campus with nobody ───────────────────────────────────────
    def test_a_campus_with_NOBODY_still_ESCALATES_held_by_NOBODY_and_her_page_says_ONLY_it_was_wrong(self):  # noqa: E501
        from packages.spine import appeal
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            said = self._unanchored("clock-nobody@example.edu",
                                    "Fictionally, nobody told Two Hall.",
                                    where="Two Hall")
            self.assertEqual(said["words"], appeal.UNHELD)
            before = self._her_page(said["receipt"])
            self._age(said["appeal_id"], tenant=T2)
            self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                              (T2,))
            try:
                out = worker.beat(self.conn, tenant_id=T2,
                                  adapter=FakeWire(), window_at=AFTER_HOURS)
            finally:
                self.conn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (T1,))
            self.assertEqual(out["errors"], {}, out)
            self.assertEqual(out["appeal_clock"], {"escalated": 1})
            self.assertEqual(out["page"].get("unconfigured"),
                             "oncall_contact")
            self._sign_in(T2_SEAT)
            r = self.client.get("/api/console/stale")
            self.client.cookies.clear()
            self.assertEqual(r.status_code, 200, r.text)
            [row] = [t for t in r.json()["tasks"]
                     if t.get("appeal_id") == said["appeal_id"]]
            self.assertIsNone(row["held_by"])
            after = self._her_page(said["receipt"])
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        self.assertEqual(after, before, "her page changed")
        self.assertIn(appeal.UNHELD, after)
        self.assertNotIn(appeal.HELD, after)

    # ── M19 · M20 · refusals ─────────────────────────────────────────────
    def test_NO_session_and_ANOTHER_campus_s_seat_read_nothing_and_close_nothing(self):  # noqa: E501
        _, contest, _ = self._escalated("clock-refused")
        appeal_id = contest["appeal_id"]
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/console/stale").status_code,
                         401)
        r = self.client.post(f"/api/console/appeals/{appeal_id}/answer",
                             json={"outcome": "covered", "reason": "x."})
        self.assertEqual(r.status_code, 401)
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            self._sign_in(T2_SEAT)
            r = self.client.post(f"/api/console/appeals/{appeal_id}/answer",
                                 json={"outcome": "covered",
                                       "reason": "Fictional: not ours."})
            self.assertEqual(r.status_code, 404, r.text)
            self.assertNotIn(appeal_id, r.text)
            theirs = self.client.get("/api/console/stale").json()["tasks"]
            self.client.cookies.clear()
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        self.assertEqual(self._mine(appeal_id, theirs), [])
        self.assertNotIn(appeal_id, json.dumps(theirs))
        self.assertEqual(self._q(
            "SELECT state FROM spine.appeals WHERE appeal_id = %s",
            appeal_id), [("routed",)])
        self.assertEqual(self._q(
            "SELECT 1 FROM spine.event_staging WHERE literal = "
            "'appeal.answered' AND payload->>'appeal_id' = %s", appeal_id),
            [])
        self.assertEqual(len(self._mine(appeal_id)), 1)

    # ── M21 · what is carried ────────────────────────────────────────────
    def test_the_LISTING_the_SEAL_and_the_PAGE_carry_neither_WHO_asked_nor_HER_WORDS(self):  # noqa: E501
        words = "Fictionally, the clinic notice never reached me."
        mine = self._report("clock-minimal")
        contest = self._contest(mine, words)
        appeal_id = contest["appeal_id"]
        self._age(appeal_id)
        wire = FakeWire()
        self.assertEqual(self._beat(wire)["errors"], {})
        [page] = self._pages(appeal_id)
        carried = {
            "listing": json.dumps(self._mine(appeal_id)),
            "seal": json.dumps(self._seals(appeal_id)),
            "page.sent": json.dumps(self._q(
                "SELECT payload FROM spine.event_staging WHERE literal = "
                "'page.sent' AND payload->>'page_id' = %s", page)),
            "receiver": json.dumps([s for s in wire.sent
                                    if f"(ref {page})" in s[1]])}
        for where, text in carried.items():
            for absent in ("reporter-of:", mine["report_id"],
                           "clock-minimal", words, "clinic"):
                with self.subTest(where=where, absent=absent):
                    self.assertNotIn(absent, text)
        self.assertIn(appeal_id, carried["page.sent"])

    # ── M23 · the missing policy row ─────────────────────────────────────
    def test_a_MISSING_policy_row_is_REFUSED_LOUDLY_here_alone_and_the_row_back_escalates(self):  # noqa: E501
        mine = self._report("clock-unset")
        contest = self._contest(mine, "Fictionally, no one answered.")
        appeal_id = contest["appeal_id"]
        self._age(appeal_id)
        rows = self._q("SELECT policy_key, value::text, version, "
                       "ratified_by, ratified_at FROM spine.send_policy "
                       "WHERE policy_key = 'appeal_answer_escalation'")
        self._q("DELETE FROM spine.send_policy WHERE policy_key = "
                "'appeal_answer_escalation'")

        def restore():
            if not self._q("SELECT 1 FROM spine.send_policy WHERE "
                           "policy_key = 'appeal_answer_escalation'"):
                for row in rows:
                    self._q("INSERT INTO spine.send_policy (policy_key, "
                            "value, version, ratified_by, ratified_at) "
                            "VALUES (%s, %s::jsonb, %s, %s, %s)", *row)
        self.addCleanup(restore)
        out = self._beat()
        self.assertEqual(set(out["errors"]), {"appeal_clock"}, out)
        self.assertIn("LookupError", out["errors"]["appeal_clock"])
        self.assertIn("appeal_answer_escalation",
                      out["errors"]["appeal_clock"])
        self.assertIn("stale", out, "the other floor-4 clocks did not run")
        self.assertIn("page", out)
        self.assertEqual(self._mine(appeal_id), [])
        self.assertEqual(self._seals(appeal_id), [])
        restore()
        self.assertEqual(self._beat()["errors"], {})
        self.assertEqual(len(self._mine(appeal_id)), 1)

    # ── M9 · the clock is never pushed later ─────────────────────────────
    def test_a_NEW_policy_version_never_WITHDRAWS_an_escalation_and_the_SEAL_names_the_version_that_ran(self):  # noqa: E501
        _, contest, _ = self._escalated("clock-version")
        escalated = contest["appeal_id"]
        waiting = self._contest(self._report("clock-version-two"),
                                "Fictionally, me too.")["appeal_id"]
        self._age(waiting)
        minutes, version = self._policy()

        def back():
            self._q("UPDATE spine.send_policy SET value = '{\"minutes\": "
                    "240}' WHERE policy_key = 'appeal_answer_escalation'")
        self.addCleanup(back)
        # a longer clock: the escalation stands, and her 300 minutes are
        # inside it, so nothing new opens
        self._q("UPDATE spine.send_policy SET value = '{\"minutes\": 480}' "
                "WHERE policy_key = 'appeal_answer_escalation'")
        self.assertEqual(self._beat()["errors"], {})
        self.assertEqual(len(self._mine(escalated)), 1)
        self.assertEqual(self._mine(waiting), [])
        # a shorter one: escalates by the new number, and says so
        self._q("UPDATE spine.send_policy SET value = '{\"minutes\": 120}' "
                "WHERE policy_key = 'appeal_answer_escalation'")
        self.assertEqual(self._beat()["errors"], {})
        [(seal, _)] = self._seals(waiting)
        self.assertEqual((seal["clock_minutes"], seal["clock_version"]),
                         (120, version + 2))
        [(_, _, kept_minutes, kept_version)] = self._clock(escalated)
        self.assertEqual((kept_minutes, kept_version), (minutes, version))

    # ── M24 · M28 · the schema's own refusals ────────────────────────────
    def test_the_SCHEMA_refuses_a_malformed_clock_a_bogus_subject_and_a_clock_for_no_appeal_of_its_campus(self):  # noqa: E501
        for value in ('{"minutes": 0}', '{"minutes": "240"}', '{}',
                      '{"minutes": -5}'):
            with self.subTest(value=value), self.assertRaises(
                    psycopg.errors.CheckViolation) as refused:
                self._q("UPDATE spine.send_policy SET value = %s::jsonb "
                        "WHERE policy_key = 'appeal_answer_escalation'",
                        value)
            self.assertIn("send_policy_value_is_typed", str(refused.exception))
        mine = self._report("clock-schema")
        contest = self._contest(mine, "Fictionally, a schema check.")
        page = ("INSERT INTO spine.pages (tenant_id, subject_kind, "
                "subject_id, card_id, contact_ref, channel, ack_deadline) "
                "VALUES (%s, %s, %s, %s, 'ops-lead', 'seam', now())")

        class _Rollback(Exception):
            pass
        try:
            with self.conn.transaction():
                self._q(page, T1, KIND, contest["appeal_id"], mine["card_id"])
                raise _Rollback
        except _Rollback:
            pass
        with self.assertRaises(psycopg.errors.CheckViolation) as refused:
            self._q(page, T1, "bogus_kind", contest["appeal_id"],
                    mine["card_id"])
        self.assertIn("pages_subject_kind_check", str(refused.exception))
        for tenant, appeal_id in ((T2, contest["appeal_id"]),
                                  (T1, str(uuid.uuid4()))):
            with self.subTest(tenant=tenant), self.assertRaises(
                    psycopg.errors.ForeignKeyViolation) as refused:
                self._q("INSERT INTO spine.appeal_clocks (tenant_id, "
                        "appeal_id) VALUES (%s, %s)", tenant, appeal_id)
            self.assertIn("names an appeal of its own campus",
                          str(refused.exception))

    # ── M25 · a contest queued behind the door's cap ─────────────────────
    def test_a_QUEUED_contest_s_clock_starts_when_the_DOOR_RECEIVED_her(self):
        from unittest import mock

        from packages.spine.intake import damper
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 0}):
            r = self.client.post("/api/reports", json={
                "reporter_ref": "clock-queued@example.edu",
                "content_text": "Fictionally, the queue swallowed my note.",
                "appeal": {"where": "Loop Annex queue", "when": "today"}})
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        [(received,)] = self._q(
            "SELECT (payload->'provenance'->>'time')::timestamptz FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND payload->'appeal' "
            "->>'where' = 'Loop Annex queue'", T1)
        deadline = time.monotonic() + 30
        while not self._q("SELECT now() > %s::timestamptz + interval '1 s'",
                          received)[0][0]:
            self.assertLess(time.monotonic(), deadline)
            time.sleep(0.05)
        drained = damper.drain_overflow(self.conn, tenant_id=T1,
                                        source_channel="member_web")
        self.assertEqual(len(drained), 1, drained)
        [(started, created)] = self._q(
            "SELECT k.started_at, a.created_at FROM spine.appeal_clocks k "
            "JOIN spine.appeals a USING (tenant_id, appeal_id) WHERE "
            "a.concerns->'uncovered_claim'->>'where' = 'Loop Annex queue'")
        self.assertEqual(started, received,
                         "her clock started at the drain, not at the door")
        self.assertLess(started, created)

    # ── M26 · the first beat after landing ───────────────────────────────
    def test_the_FIRST_beat_after_landing_escalates_an_overdue_appeal_that_has_NO_clock_row(self):  # noqa: E501
        # the shape a database holds at landing: an appeal opened before 0142,
        # five hours ago, with no clock row (the owner writes the old writer's
        # two rows as it wrote them then)
        [(card,)] = self._q("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id::text", T1)
        [(appeal_id,)] = self._q(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
            "concerns, state, routed_to, created_at) VALUES (%s, %s, "
            "'clock-landing@example.edu', %s, 'routed', %s, now() - "
            "interval '5 hours') RETURNING appeal_id::text", T1, card,
            json.dumps({"uncovered_claim": {"description": "Fictional.",
                                            "where": None, "when": None}}),
            ONCALL)
        self.assertEqual(self._clock(appeal_id), [])
        self.assertEqual(self._beat()["errors"], {})
        [(started, escalated, _, _)] = self._clock(appeal_id)
        [(created,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                               "appeal_id = %s", appeal_id)
        self.assertEqual(started, created)
        self.assertIsNotNone(escalated)
        self.assertEqual(len(self._mine(appeal_id)), 1)
        self.assertEqual(len(self._seals(appeal_id)), 1)

    # ── M28 · the application's own role ─────────────────────────────────
    def test_the_APPLICATION_role_writes_the_clock_at_the_door_and_escalates_it(self):  # noqa: E501
        from packages.spine import appeal
        from packages.spine.escalation import sweep_appeal_clocks
        mine = self._report("clock-role")
        with psycopg.connect(db_util.DSN, autocommit=True) as app:
            app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            app.execute("SET ROLE spine_app")
            opened = appeal.open_appeal(
                app, tenant_id=T1, by=None, words="Fictionally, as the app.",
                report_id=mine["report_id"],
                provenance={"source": "member_web", "chain": "direct",
                            "time": datetime.now(timezone.utc).isoformat()})
            self._age(opened["appeal_id"])
            out = sweep_appeal_clocks(app, tenant_id=T1)
        self.assertGreaterEqual(out["escalated"], 1)
        [(started, escalated, _, _)] = self._clock(opened["appeal_id"])
        self.assertIsNotNone(escalated)
        self.assertEqual(len(self._seals(opened["appeal_id"])), 1)

    # ── M18 · an unacknowledged appeal page ──────────────────────────────
    def test_an_UNACKNOWLEDGED_appeal_page_goes_to_the_BACKUP_then_the_MANUAL_path(self):  # noqa: E501
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": EP_ONCALL,
                                  "backup_ref": SEAT,
                                  "backup_endpoint": EP_BACKUP})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)

        def back():
            self._sign_in()
            self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": EP_ONCALL})
            self.client.cookies.clear()
        self.addCleanup(back)
        _, contest, wire = self._escalated("clock-unacked")
        [page] = self._pages(contest["appeal_id"])
        self.assertEqual([s[0] for s in wire.sent if f"(ref {page})" in s[1]],
                         [EP_ONCALL])
        self._q("UPDATE spine.pages SET ack_deadline = now() - interval "
                "'1 minute' WHERE page_id = %s", page)
        wire = FakeWire()
        out = self._beat(wire)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(len(self._q(
            "SELECT 1 FROM spine.event_staging WHERE literal = "
            "'page.stale_escalated' AND payload->>'page_id' = %s", page)), 1)
        self.assertEqual([s[0] for s in wire.sent if f"(ref {page})" in s[1]],
                         [EP_BACKUP])
        self._q("UPDATE spine.page_deliveries SET escalated_at = escalated_at "
                "- interval '2 hours', backup_deadline = backup_deadline - "
                "interval '2 hours' WHERE page_id = %s", page)
        self.assertEqual(self._beat()["errors"], {})
        self.assertEqual(self._q(
            "SELECT phase FROM spine.page_deliveries WHERE page_id = %s",
            page), [("manual_required",)])

    # ── round two (the independent check's F1, F2, F14) ──────────────────
    def _app_login(self):
        """A real login of the application's own role on this test database
        only (`db/apply_harness.py`'s Gate-A rehearsal: LOGIN and a scratch
        password, nothing else), taken away again when the test ends."""
        self._q("ALTER ROLE spine_app LOGIN PASSWORD 'appeal-clock-test'")
        self.addCleanup(self._q, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        app = psycopg.connect(
            f"postgresql://spine_app:appeal-clock-test@127.0.0.1:"
            f"{db_util.PORT}/postgres", autocommit=True)
        self.addCleanup(app.close)
        app.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(app.execute(
            "SELECT current_user, session_user, r.rolsuper FROM pg_roles r "
            "WHERE r.rolname = current_user").fetchone(),
            ("spine_app", "spine_app", False), "fixture: not the app's role")
        return app

    def _escalated_unpaged(self, tag, n):
        """`n` of her contests escalated in daylight, one beat apart (so the
        first escalated is the first the page lane writes), none yet paged,
        and no task's page waiting to be written before theirs."""
        daylight = lambda now: "business_hours"  # noqa: E731
        self.assertEqual(self._beat()["errors"], {})   # page every backlog
        ids = [self._contest(self._report(f"{tag}-{k}"),
                             f"Fictionally, {tag} {k}.")["appeal_id"]
               for k in range(n)]
        for appeal_id in ids:
            self._age(appeal_id)
            self.assertEqual(self._beat(window=daylight)["errors"], {})
            self.assertEqual(len(self._mine(appeal_id)), 1)
            self.assertEqual(self._pages(appeal_id), [])
        self.assertEqual(self._q(
            "SELECT t.task_id FROM spine.escalation_tasks t "
            "LEFT JOIN spine.pages p ON p.tenant_id = t.tenant_id "
            "  AND p.subject_kind = 'escalation_task' "
            "  AND p.subject_id = t.task_id "
            "WHERE t.tenant_id = %s AND t.resolved_at IS NULL "
            "  AND p.page_id IS NULL", T1), [],
            "fixture: a task's page would be written before hers")
        return ids

    def _pages_apart(self, results):
        """The page lane after hours on its own connection, as the worker's
        page organ runs it; its counts (or what it raised) land in
        `results["pages"]`."""
        from packages.spine import paging
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))
            results["pages"] = paging.sweep_pages(
                conn, tenant_id=T1, window_at=AFTER_HOURS)
        except BaseException as exc:  # noqa: BLE001 — reported to the test
            results["pages"] = exc
        finally:
            conn.close()

    # ── F1 · she is answered while the page lane is writing ──────────────
    def test_an_appeal_ANSWERED_while_the_page_lane_is_WRITING_is_never_PAGED(self):  # noqa: E501
        import threading
        first, second = self._escalated_unpaged("clock-midpage", 2)
        results = {}
        with psycopg.connect(db_util.DSN) as blocker:
            blocker.execute("LOCK TABLE spine.pages IN SHARE MODE")
            lane = threading.Thread(target=self._pages_apart, args=(results,))
            lane.start()
            # the lane has read both as unanswered and waits writing the
            # first one's page; the second is answered through the seat's
            # own route before the lane reaches her
            _waiting_on_a_lock(self.conn, 1, "%INSERT INTO spine.pages%")
            r = self._answer(second)
            self.assertEqual(r.status_code, 200, r.text)
            blocker.commit()
        lane.join(60)
        self.assertFalse(lane.is_alive(), "the page lane never finished")
        self.assertIsInstance(results["pages"], dict, results)
        wire = FakeWire()
        self.assertEqual(self._beat(wire)["errors"], {})
        hers = self._pages(second)
        self.assertEqual(
            (hers, [s[0] for s in wire.sent for p in hers
                    if f"(ref {p})" in s[1]]), ([], []),
            "a page was written, and delivered to the fictional pager, for "
            "an appeal already answered")
        self.assertEqual(self._q(
            "SELECT 1 FROM spine.event_staging WHERE literal = 'page.sent' "
            "AND payload->>'subject_id' = %s", second), [])
        self.assertEqual(results["pages"]["pages_sent"], 1, results)
        [page] = self._pages(first)
        self.assertEqual([s[0] for s in wire.sent if f"(ref {page})" in s[1]],
                         [EP_ONCALL])
        self.assertEqual(self._mine(second), [])

    # ── F1 · the other order: the page is being written, then she is
    # answered — her answer waits for the page and nothing deadlocks ────
    def test_a_page_being_WRITTEN_for_her_holds_her_ANSWER_until_it_is_written(self):  # noqa: E501
        import threading

        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        [appeal_id] = self._escalated_unpaged("clock-pagefirst", 1)
        seat = TestClient(app)
        # (issue #651: ~~SEAT~~ the on-call that holds her appeal answers it)
        r = seat.post("/api/console/session/login",
                      json={"handle": ONCALL, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        results, answered = {}, {}

        def answer():
            answered["r"] = seat.post(
                f"/api/console/appeals/{appeal_id}/answer",
                json={"outcome": "covered", "reason": "Fictional: told."})
        with psycopg.connect(db_util.DSN) as blocker:
            blocker.execute("LOCK TABLE spine.pages IN SHARE MODE")
            lane = threading.Thread(target=self._pages_apart, args=(results,))
            lane.start()
            _waiting_on_a_lock(self.conn, 1, "%INSERT INTO spine.pages%")
            her = threading.Thread(target=answer)
            her.start()
            # her answer waits on the appeal the lane holds while it writes
            try:
                _waiting_on_a_lock(self.conn, 1,
                                   "%FROM spine.appeals%FOR UPDATE%", bound=10)
            except AssertionError:
                blocker.commit()
                her.join(60)
                lane.join(60)
                self.fail("her answer did not wait for the page being written "
                          "for her: nothing holds her appeal while its page is "
                          "written (answer: "
                          f"{getattr(answered.get('r'), 'status_code', None)})")
            blocker.commit()
        lane.join(60)
        her.join(60)
        self.assertFalse(lane.is_alive() or her.is_alive(), "a deadlock")
        self.assertEqual(answered["r"].status_code, 200, answered["r"].text)
        self.assertIsInstance(results["pages"], dict, results)
        [page] = self._pages(appeal_id)
        [(sent, told)] = self._q(
            "SELECT (SELECT staging_seq FROM spine.event_staging WHERE "
            "  literal = 'page.sent' AND payload->>'page_id' = %s), "
            "(SELECT staging_seq FROM spine.event_staging WHERE "
            "  literal = 'appeal.answered' AND payload->>'appeal_id' = %s)",
            page, appeal_id)
        self.assertLess(sent, told, "the page was written after her answer")
        self.assertEqual(self._mine(appeal_id), [])

    # ── F2 · no setting keeps her silent for more than a day ─────────────
    def test_NO_setting_keeps_an_unanswered_appeal_silent_for_more_than_a_DAY(self):  # noqa: E501
        from decimal import Decimal
        app = self._app_login()
        self.addCleanup(
            self._q, "UPDATE spine.send_policy SET value = '{\"minutes\": "
                     "240}' WHERE policy_key = 'appeal_answer_escalation'")
        update = ("UPDATE spine.send_policy SET value = jsonb_build_object("
                  "'minutes', %s::numeric) WHERE policy_key = "
                  "'appeal_answer_escalation'")
        for minutes in ("1441", "1440.01", "100000000", "0", "-5"):
            with self.subTest(minutes=minutes):
                with self.assertRaises(psycopg.errors.CheckViolation) as no:
                    app.execute(update, (minutes,))
                self.assertIn("send_policy_value_is_typed", str(no.exception))
        for minutes in ("1440", "240"):
            with self.subTest(minutes=minutes):
                self.assertEqual(app.execute(update, (minutes,)).rowcount, 1)
                self.assertEqual(self._policy()[0], Decimal(minutes))

    # ── F14 · no escalation is written from the future or before her start
    def test_NO_escalation_is_dated_in_the_FUTURE_or_before_her_START(self):
        from packages.spine.escalation import sweep_appeal_clocks
        app = self._app_login()
        appeal_id = self._contest(self._report("clock-forged"),
                                  "Fictionally, nobody wrote it.")["appeal_id"]
        whole = ", clock_minutes = 240, clock_version = 1 WHERE appeal_id = %s"
        for at, guard in (
                ("now() + interval '1 hour'", "after the database's clock"),
                ("clock_timestamp() + interval '5 seconds'",
                 "after the database's clock"),
                ("started_at - interval '1 minute'", "before her clock")):
            with self.subTest(at=at):
                with self.assertRaises(psycopg.errors.CheckViolation) as no:
                    app.execute("UPDATE spine.appeal_clocks SET escalated_at"
                                " = " + at + whole, (appeal_id,))
                self.assertIn(guard, str(no.exception))
        # an appeal with no clock row yet (the shape before 0142): its first
        # row cannot arrive already escalated from the future either
        [(card,)] = self._q("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id::text", T1)
        [(bare,)] = self._q(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
            "concerns, state, created_at) VALUES (%s, %s, "
            "'clock-forged-bare@example.edu', %s, 'opened', now() - "
            "interval '5 hours') RETURNING appeal_id::text", T1, card,
            json.dumps({"uncovered_claim": {"description": "Fictional.",
                                            "where": None, "when": None}}))
        with self.assertRaises(psycopg.errors.CheckViolation) as refused:
            app.execute(
                "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, "
                "started_at, escalated_at, clock_minutes, clock_version) "
                "VALUES (%s, %s, now() - interval '5 hours', now() + "
                "interval '1 day', 240, 1)", (T1, bare))
        self.assertIn("after the database's clock", str(refused.exception))
        for appeal_id_ in (appeal_id, bare):
            self.assertEqual(self._mine(appeal_id_), [])
        # the sweep's own write, as the same role, is the road that opens it
        self._age(appeal_id)
        self.assertGreaterEqual(
            sweep_appeal_clocks(app, tenant_id=T1)["escalated"], 2)
        for appeal_id_ in (appeal_id, bare):
            [(started, escalated, _, _)] = self._clock(appeal_id_)
            self.assertLessEqual(started, escalated)
            self.assertEqual(len(self._seals(appeal_id_)), 1)
            [row] = self._mine(appeal_id_)
            self.assertGreaterEqual(row["age_minutes"], 0)


#: The floor no clock instant goes below (0142; the 0048 to 0054 form):
#: no contest predates the product, and every reader holds it.
FLOOR = "2000-01-01 00:00:00+00"
IN_RANGE = "appeal_clock_instants_in_range"
IN_BOUNDS = "appeal_clock_minutes_in_bounds"
TYPED = "send_policy_value_is_typed"
FUTURE_START = "does not start after the database's clock"
FUTURE_ESCALATION = "after the database's clock"
BEFORE_START = "before her clock started"
#: The integer type's edges, written as powers (a ten-digit literal reads as
#: a telephone number to the fictional-data scan).
INT4_MIN, INT4_MAX = -2 ** 31, 2 ** 31 - 1


class _Edges(_Walks):
    """Round one of the attack on #634 (BLOCKING x3, OPEN x1): the schema
    admitted values its own readers could not hold. THE CLASS, witnessed
    edge by edge (`ADMITTED-VALUES.md` of the cure lists each column and
    field, its admitted range and its readers): every write here is made
    by a real login of the application's role, and either the schema
    refuses it, by its constraint or the guard's sentence, or the beat,
    the seat's read and the page lane hold it and every appeal is
    escalated, listed and paged."""

    _app_login = AppealClock._app_login

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _open_campus(cls)

    def _refused(self, conn, sql, *params, constraint=None, says=None,
                 error=psycopg.errors.CheckViolation):
        """The write, in a transaction always rolled back (so an admitted
        one never moves the next edge's row): refused by `error`, named by
        its constraint or the guard's sentence."""
        class _Admitted(Exception):
            pass
        try:
            with conn.transaction():
                conn.execute(sql, params)
                raise _Admitted
        except _Admitted:
            self.fail(f"admitted: {sql[:120]!r} {str(params)[:80]}")
        except error as no:
            if constraint is not None:
                self.assertEqual(no.diag.constraint_name, constraint, str(no))
            if says is not None:
                self.assertIn(says, str(no))

    def _bare(self, who, created="now()", conn=None):
        """An appeal with no clock row (the shape before 0142, or one a
        writer put in without the door), opened at `created`."""
        conn = conn or self.conn
        [(card,)] = conn.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) "
            "RETURNING card_id::text", (T1,)).fetchall()
        [(appeal_id,)] = conn.execute(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
            "concerns, state, created_at) VALUES (%s, %s, %s, %s, 'opened', "
            + created + ") RETURNING appeal_id::text",
            (T1, card, f"{who}@example.edu",
             json.dumps({"uncovered_claim": {"description": "Fictional.",
                                             "where": None, "when": None}}))
        ).fetchall()
        return appeal_id

    def _held_everywhere(self, *appeal_ids):
        """After a beat after hours: none silent, each listed once and
        paged once."""
        self.assertEqual(self._silent(), [])
        listed = self._listed()
        for appeal_id in appeal_ids:
            with self.subTest(appeal_id=appeal_id):
                self.assertEqual(len(self._mine(appeal_id, listed)), 1)
                self.assertEqual(len(self._pages(appeal_id)), 1)
        return listed


class TheSchemaAdmitsOnlyWhatEveryReaderHolds(_Edges):
    # ── started_at, escalated_at: D1 (the floor) and D2 (no future start)
    def test_an_INSTANT_before_2000_or_after_2100_or_a_START_in_the_FUTURE_is_REFUSED_and_every_admitted_one_is_ESCALATED_LISTED_and_PAGED(self):  # noqa: E501
        app = self._app_login()
        moved = self._contest(self._report("edge-moved"),
                              "Fictionally, an edge.")["appeal_id"]
        move = ("UPDATE spine.appeal_clocks SET started_at = %s::timestamptz "
                "WHERE tenant_id = %s AND appeal_id = %s")
        for at in ("0044-03-15 00:00:00+00 BC", "0001-01-01 00:00:00+00",
                   "-infinity", "1999-12-31 23:59:59.999999+00"):
            with self.subTest(start_moved_to=at):
                self._refused(app, move, at, T1, moved, constraint=IN_RANGE)
        # THE TOLERANCE (one second). The guard judges by the clock of the
        # moment, so a server that stalls inside this statement may rightly
        # admit it: an admitted start is a break when it is still more than a
        # second ahead of a clock read AFTER the guard's.
        class _Undo(Exception):
            pass
        near = self._bare("edge-near")
        try:
            with app.transaction():
                [(ahead,)] = app.execute(
                    "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, "
                    "started_at) VALUES (%s, %s, clock_timestamp() + "
                    "interval '2 seconds') RETURNING started_at - "
                    "clock_timestamp() > interval '1 second'",
                    (T1, near)).fetchall()
                self.assertFalse(ahead, "admitted a start two seconds ahead")
                raise _Undo
        except _Undo:
            pass
        except psycopg.errors.CheckViolation as no:
            self.assertIn(FUTURE_START, str(no))
        for at, constraint, says in (
                ("now() + interval '1 minute'", None, FUTURE_START),
                ("now() + interval '100 years'", None, FUTURE_START),
                ("'infinity'", None, FUTURE_START),
                ("'9999-12-31 00:00:00+00'", None, FUTURE_START),
                ("'10000-01-01 00:00:00+00'", None, FUTURE_START),
                ("'294276-01-01 00:00:00+00'", None, FUTURE_START),
                ("'0044-03-15 00:00:00+00 BC'", IN_RANGE, None),
                ("'1999-12-31 23:59:59+00'", IN_RANGE, None),
                ("'-infinity'", IN_RANGE, None)):
            with self.subTest(inserted_start=at):
                self._refused(
                    app, "INSERT INTO spine.appeal_clocks (tenant_id, "
                         "appeal_id, started_at) VALUES (%s, %s, ("
                         + at + ")::timestamptz)",
                    T1, self._bare("edge-inserted"), constraint=constraint,
                    says=says)
        # ADMITTED: a start at the floor itself, which only makes her due
        # sooner; an escalation equal to its start; a start inserted now
        self.assertEqual(app.execute(move, (FLOOR, T1, moved)).rowcount, 1)
        equal = self._contest(self._report("edge-equal"),
                              "Fictionally, equal.")["appeal_id"]
        self.assertEqual(app.execute(move, (FLOOR, T1, equal)).rowcount, 1)
        first = ("UPDATE spine.appeal_clocks SET escalated_at = {}, "
                 "clock_minutes = 240, clock_version = 1 "
                 "WHERE tenant_id = %s AND appeal_id = %s")
        for at, says in (
                ("'0044-03-15 00:00:00+00 BC'", BEFORE_START),
                ("'1999-12-31 23:59:59+00'", BEFORE_START),
                ("'-infinity'", BEFORE_START),
                ("'infinity'", FUTURE_ESCALATION),
                ("'10000-01-01 00:00:00+00'", FUTURE_ESCALATION)):
            with self.subTest(escalated_at=at):
                self._refused(app, first.format("(" + at + ")::timestamptz"),
                              T1, equal, says=says)
        self.assertEqual(app.execute(first.format("started_at"),
                                     (T1, equal)).rowcount, 1)
        now = self._bare("edge-now")
        app.execute("INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, "
                    "started_at) VALUES (%s, %s, now())", (T1, now))
        self._age(now, minutes=300)
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        listed = self._held_everywhere(moved, equal, now)
        [row] = self._mine(equal, listed)
        self.assertTrue(row["opened_at"].startswith("2000-01-01T00:00:00"),
                        row)
        self.assertGreater(row["age_minutes"], 0)
        [(started, escalated, _, _)] = self._clock(moved)
        self.assertEqual(started, datetime(2000, 1, 1, tzinfo=timezone.utc))
        self.assertGreaterEqual(escalated, started)

    # ── the policy value: D3 (whole minutes, 1 to 1440, no float) ────────
    def test_a_CLOCK_other_than_WHOLE_minutes_from_1_to_1440_is_REFUSED_and_every_admitted_one_RUNS_and_is_SEALED_as_itself(self):  # noqa: E501
        from decimal import Decimal
        app = self._app_login()
        [row] = self._q("SELECT policy_key, value::text, version, "
                        "ratified_by, ratified_at FROM spine.send_policy "
                        "WHERE policy_key = 'appeal_answer_escalation'")

        def back():
            with self.conn.transaction():
                self._q("DELETE FROM spine.send_policy WHERE policy_key = "
                        "'appeal_answer_escalation'")
                self._q("INSERT INTO spine.send_policy (policy_key, value, "
                        "version, ratified_by, ratified_at) VALUES "
                        "(%s, %s::jsonb, %s, %s, %s)", *row)
        self.addCleanup(back)
        write = ("UPDATE spine.send_policy SET value = %s::jsonb "
                 "WHERE policy_key = 'appeal_answer_escalation'")
        for value in ('{"minutes": 1e-400}', '{"minutes": 1e+400}',
                      '{"minutes": 1.' + '0' * 300 + '1}',
                      '{"minutes": ' + '9' * 400 + '}',
                      '{"minutes": -0}', '{"minutes": 0}',
                      '{"minutes": 0.5}', '{"minutes": 0.999}',
                      '{"minutes": 240.0}', '{"minutes": 1440.5}',
                      '{"minutes": 1441}', '{"minutes": "240"}',
                      '{"minutes": null}', '{"minutes": true}',
                      '{"minutes": [240]}', '{"minutes": 240, "extra": 1}'):
            with self.subTest(value=value[:40]):
                self._refused(app, write, value, constraint=TYPED)
        for value in ('{"minutes": NaN}', '{"minutes": Infinity}',
                      '{"minutes": -Infinity}'):
            with self.subTest(value=value):
                self._refused(app, write, value,
                              error=psycopg.errors.InvalidTextRepresentation)
        # ADMITTED: the edges, each at a version at its type's edge (the
        # row's version is main's column and has no bound: the owner writes
        # it whole, as a new row would carry it)
        for value, minutes, version in (
                ('{"minutes": 1440}', 1440, INT4_MAX),
                ('{"minutes": 2.4e2}', 240, INT4_MIN),
                ('{"minutes": 1}', 1, 0)):
            with self.subTest(value=value):
                with self.conn.transaction():
                    self._q("DELETE FROM spine.send_policy WHERE policy_key "
                            "= 'appeal_answer_escalation'")
                    self._q("INSERT INTO spine.send_policy (policy_key, "
                            "value, version, ratified_by, ratified_at) "
                            "VALUES ('appeal_answer_escalation', %s::jsonb, "
                            "%s, 'fictional test row', '2026-11-22')",
                            value, version)
                due = self._contest(self._report(f"edge-due-{minutes}"),
                                    "Fictionally, due.")["appeal_id"]
                left = self._contest(self._report(f"edge-left-{minutes}"),
                                     "Fictionally, not yet.")["appeal_id"]
                self._age(due, minutes=minutes + 5)
                self._age(left, minutes=minutes - 1)
                out = self._beat()
                self.assertEqual(out["errors"], {}, out)
                self._held_everywhere(due)
                [(seal, _)] = self._seals(due)
                self.assertEqual(
                    (seal["clock_minutes"], seal["clock_version"]),
                    (minutes, version))
                self.assertIs(type(seal["clock_minutes"]), int)
                [(_, _, kept, kept_version)] = self._clock(due)
                self.assertEqual((kept, kept_version),
                                 (Decimal(minutes), version))
                self.assertEqual(self._mine(left), [], "time left on it")
                self.assertEqual(self._seals(left), [])

    # ── clock_minutes and clock_version as recorded: D3 ─────────────────
    def test_the_RECORDED_clock_admits_only_what_the_policy_admits_and_any_VERSION_and_each_is_LISTED_and_PAGED(self):  # noqa: E501
        app = self._app_login()
        target = self._contest(self._report("edge-recorded"),
                               "Fictionally, recorded.")["appeal_id"]
        first = ("UPDATE spine.appeal_clocks SET escalated_at = now(), "
                 "clock_minutes = {}::numeric, clock_version = {} "
                 "WHERE tenant_id = %s AND appeal_id = %s")
        for minutes in ("'NaN'", "'Infinity'", "'-Infinity'", "1e-400",
                        "1e+400", "1." + "0" * 300 + "1", "-0", "0", "0.5",
                        "240.0", "1441"):
            with self.subTest(clock_minutes=minutes[:30]):
                self._refused(app, first.format(minutes, 1), T1, target,
                              constraint=IN_BOUNDS)
        self._refused(app, first.format(240, INT4_MAX + 1), T1, target,
                      error=psycopg.errors.NumericValueOutOfRange)
        self._refused(app, first.format(240, "NULL"), T1, target,
                      constraint="appeal_clock_escalation_is_whole")
        admitted = []
        for minutes, version in ((1, INT4_MIN), (1440, INT4_MAX),
                                 (240, 0)):
            with self.subTest(minutes=minutes, version=version):
                appeal_id = self._contest(
                    self._report(f"edge-recorded-{minutes}"),
                    "Fictionally, recorded too.")["appeal_id"]
                self.assertEqual(app.execute(
                    first.format(minutes, version),
                    (T1, appeal_id)).rowcount, 1)
                admitted.append(appeal_id)
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        self._held_everywhere(*admitted)

    # ── the door: D2's other half ────────────────────────────────────────
    def test_the_DOOR_never_refuses_her_contest_for_a_TIME_ahead_of_the_database_or_before_the_floor(self):  # noqa: E501
        from datetime import timedelta

        from packages.spine import appeal
        app = self._app_login()
        opened = {}
        for tag, moment in (
                ("ahead", datetime.now(timezone.utc) + timedelta(hours=1)),
                ("before-floor", datetime(1, 1, 1, tzinfo=timezone.utc))):
            with self.subTest(door=tag):
                mine = self._report(f"edge-door-{tag}")
                opened[tag] = appeal.open_appeal(
                    app, tenant_id=T1, by=None,
                    words=f"Fictionally, the door said {tag}.",
                    report_id=mine["report_id"],
                    provenance={"source": "member_web", "chain": "direct",
                                "time": moment.isoformat()})["appeal_id"]
        [(started, created, db_now)] = self._q(
            "SELECT k.started_at, a.created_at, now() FROM "
            "spine.appeal_clocks k JOIN spine.appeals a USING (tenant_id, "
            "appeal_id) WHERE a.appeal_id = %s", opened["ahead"])
        self.assertEqual(started, created,
                         "a door time ahead of the database's clock is not "
                         "the clock's start: the database's clock is")
        self.assertLessEqual(started, db_now)
        [(started, _, _, _)] = self._clock(opened["before-floor"])
        self.assertEqual(started, datetime(2000, 1, 1, tzinfo=timezone.utc))
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        self._held_everywhere(opened["before-floor"])
        self.assertEqual(self._mine(opened["ahead"]), [])


class ReadersStandEachAppealAlone(_Edges):
    """D4: even with the schema's bounds, no one row makes the sweep or the
    seat's read fail whole, and the beat names what it could not escalate
    (`AppealClock`'s one-bad-appeal witness names the id)."""

    def test_an_APPEAL_dated_before_year_one_by_the_app_role_never_SILENCES_the_campus(self):  # noqa: E501
        # 0004's created_at has no bound and 0112 keeps it; the sweep read
        # it through LEAST into Python before this cure
        app = self._app_login()
        honest = self._contest(self._report("year-one-campus"),
                               "Fictionally, nobody answered.")["appeal_id"]
        self._age(honest)
        ancient = self._bare("year-one-ancient",
                             "'0044-03-15 00:00:00+00 BC'", conn=app)
        endless = self._bare("year-one-endless", "'-infinity'", conn=app)
        out = self._beat()
        self.assertNotIn("appeal_clock", out["errors"], out)
        self._held_everywhere(honest, ancient, endless)
        for appeal_id in (ancient, endless):
            [(started, escalated, _, _)] = self._clock(appeal_id)
            self.assertEqual(started,
                             datetime(2000, 1, 1, tzinfo=timezone.utc))
            self.assertGreaterEqual(escalated, started)

    def test_ONE_row_NO_schema_admits_never_fails_the_SWEEP_or_the_SEAT_s_READ_WHOLE(self):  # noqa: E501
        # the breach: the owner drops the clock's bounds on this class's own
        # database and writes what no role could, the guard bypassed only
        # for those writes; each reader then meets rows it cannot hold
        mine = self._report("breach-card")
        self._q("UPDATE spine.cards SET created_at = now() - interval "
                "'300 minutes' WHERE tenant_id = %s AND card_id = %s", T1,
                mine["card_id"])
        honest = self._contest(mine, "Fictionally, honest.")["appeal_id"]
        self._age(honest)
        poisoned = {
            tag: self._contest(self._report(f"breach-{tag}"),
                               f"Fictionally, {tag}.")["appeal_id"]
            for tag in ("start-bc", "escalated-bc", "escalated-10000",
                        "escalated-infinity")}
        for (name,) in self._q(
                "SELECT conname FROM pg_constraint WHERE conrelid = "
                "'spine.appeal_clocks'::regclass AND contype = 'c' "
                "AND conname <> 'appeal_clock_escalation_is_whole'"):
            self._q(f"ALTER TABLE spine.appeal_clocks DROP CONSTRAINT {name}")
        self._q("ALTER TABLE spine.appeal_clocks DISABLE TRIGGER "
                "an_appeal_clock_runs_toward_her")
        try:
            self._q("UPDATE spine.appeal_clocks SET started_at = "
                    "'0044-03-15 00:00:00+00 BC' WHERE appeal_id = %s",
                    poisoned["start-bc"])
            for tag, at in (("escalated-bc", "0044-03-15 00:00:00+00 BC"),
                            ("escalated-10000", "10000-01-01 00:00:00+00"),
                            ("escalated-infinity", "infinity")):
                self._q("UPDATE spine.appeal_clocks SET started_at = "
                        "'-infinity', escalated_at = %s::timestamptz, "
                        "clock_minutes = 240, clock_version = 1 "
                        "WHERE appeal_id = %s", at, poisoned[tag])
        finally:
            self._q("ALTER TABLE spine.appeal_clocks ENABLE ALWAYS TRIGGER "
                    "an_appeal_clock_runs_toward_her")
        out = self._beat()
        self.assertNotIn("appeal_clock", out["errors"], out)
        self.assertNotIn("page", out["errors"], out)
        [(silent,)] = self._q(
            "SELECT count(*) FROM spine.appeals a LEFT JOIN "
            "spine.appeal_clocks k USING (tenant_id, appeal_id) WHERE "
            "a.tenant_id = %s AND a.state <> 'answered' AND "
            "k.escalated_at IS NULL AND a.appeal_id::text = ANY(%s)", T1,
            [honest, *poisoned.values()])
        self.assertEqual(silent, 0)
        listed = self._listed()
        self.assertIn(("card_waiting_received", mine["card_id"]),
                      {(t["kind"], t["card_id"]) for t in listed})
        for appeal_id in (honest, *poisoned.values()):
            with self.subTest(appeal_id=appeal_id):
                self.assertEqual(len(self._mine(appeal_id, listed)), 1)
                self.assertEqual(len(self._pages(appeal_id)), 1)
        for tag in ("escalated-bc", "escalated-10000", "escalated-infinity"):
            [row] = self._mine(poisoned[tag], listed)
            self.assertEqual((row["opened_at"], row["age_minutes"]),
                             (None, None), row)


class ClosedCaseExport(_Walks):
    """M2 with M27: the closed case, escalated and answered, verifies GREEN
    in the published verifier in its own process."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _open_campus(cls)

    def test_a_CLOSED_case_s_escalation_and_answer_VERIFY_in_the_published_verifier(self):  # noqa: E501
        sign, ca_path = self._authority()
        mine = self._report("clock-export")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{mine['card_id']}/not-campus",
                             json={"reason": "Fictional: not this campus."})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        words = "Fictionally, it was ours and I was not told."
        contest = self._contest(mine, words)
        self._age(contest["appeal_id"])
        self.assertEqual(self._beat(sign=sign)["errors"], {})
        self.assertEqual(self._answer(contest["appeal_id"],
                                      "should_have_been").status_code, 200)
        self.assertEqual(self._beat(sign=sign)["errors"], {})
        code, said, text, events = self._stranger(mine["card_id"], ca_path)
        self.assertEqual(code, 0, said)
        self.assertIn("GREEN", said)
        self.assertEqual(
            [e["literal"] for e in events
             if e["payload"].get("appeal_id") == contest["appeal_id"]],
            ["appeal.opened", "appeal.routed", "report.stale_escalated",
             "appeal.answered"])
        self.assertNotIn(words, text)
        self.assertEqual(self._q(
            "SELECT base, stale_pending FROM spine.cards WHERE card_id = %s",
            mine["card_id"]), [("closed_not_campus", False)])


if __name__ == "__main__":
    unittest.main()
