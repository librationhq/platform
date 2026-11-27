"""Attack record for #1028 at e56ff7f: a re-admitted report's three clocks
and its reserved id, driven through the console's HTTP route on PostgreSQL.

Three clocks, three facts. RECEPTION is the report's `provenance.time`: the
channel's own time, or the finished queue row's `enqueued_at` when the
channel gave none, or the quarantine's `created_at` when that row is gone.
QUARANTINE is `staging_quarantine.created_at`, which the operator's listing
and the `quarantine.readmitted` seal show. The DESK is `received_at`, the
moment of re-admission (`readmitted_at`). Every case signs in the seeded
fictional seat and re-admits through `POST /api/console/quarantine/{id}/
readmit`. A held lock keeps each overlap open, never the machine's speed.

Failure modes named before the cases were built:
  1. reception stamped with the quarantine or desk time although the
     finished queue row still proves the enqueue;
  2. an explicit channel time replaced or reformatted;
  3. a JSON null treated as a supplied time;
  4. a missing receipt filled from the wrong row: another tenant's, or none,
     with an error instead of the quarantine fallback;
  5. an overlap that writes the quarantine before the enqueue, so a receipt
     "earlier than quarantine" is wrongly discarded (round one of #788);
  6. two re-admissions at once, or a re-admission racing an arrival on the
     channel lock: two reports, a second id, or a lost receipt;
  7. a re-queue, once the first finished row is removed, restamping
     reception with the second queue row's enqueue time;
  8. the desk clock backdated, or the quarantine clock rewritten;
  9. the reserved report id (#485) not used, or used twice;
 10. the application role (`spine_app`, row security on) unable to read the
     finished row that the owner can read.
"""
import json
import os
import pathlib
import sys
import time
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000010c8"
#: the seeded sandbox operator (migration 0092, in the open there)
OPERATOR, PW = "dean-rivera", "meridian-sandbox"
EMAIL, WEB, SMS = "campus_email", "member_web", "member_sms"
REPORTER = "desk@example.edu"


def _shut():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0})


def _open():
    return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 10_000})


class ReadmittedClocks(unittest.TestCase):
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

        from packages.spine.api import app as api
        from packages.spine.api import console_api
        cls.TestClient = TestClient
        cls.api, cls.console_api = api, console_api
        cls.seat = TestClient(api.app)
        cls.addClassCleanup(cls.seat.close)
        cls.her = TestClient(api.app)
        cls.addClassCleanup(cls.her.close)
        cls.conn = cls._connect()
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'rival-attack-1028', 'Rival Hollow', "
            "true) ON CONFLICT DO NOTHING", (T2,))

    @staticmethod
    def _connect(role=None):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        if role:
            conn.execute(f"SET ROLE {role}")
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return conn

    def setUp(self):
        self.seat.cookies.clear()
        for table in ("intake_meta.content_keys", "spine.intake_overflow",
                      "spine.staging_quarantine", "spine.reports",
                      "spine.dek_registry", "spine.cards"):
            self.conn.execute(f"DELETE FROM {table}")

    # ── acts ──────────────────────────────────────────────────────────────
    def _q(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    def _queue(self, channel, words, provenance, conn=None):
        with _shut():
            out = damper.submit_report(
                conn or self.conn, tenant_id=T1, source_channel=channel,
                reporter_ref=REPORTER, verification_tier="unverified",
                content_text=words, provenance=provenance)
        self.assertEqual(out["disposition"], "overflowed", out)
        return out["overflow_id"]

    def _age_queue(self, overflow_id, hours=3):
        """The member's submission waited `hours` before the drain reached
        it: the issue's own fixture, applied while the row is still active."""
        [(enqueued,)] = self._q(
            "UPDATE spine.intake_overflow SET enqueued_at = enqueued_at - "
            "make_interval(hours => %s) WHERE tenant_id = %s AND "
            "overflow_id = %s AND drained_at IS NULL RETURNING enqueued_at",
            hours, T1, overflow_id)
        return enqueued

    def _poison_beat(self, tag):
        """The standing worker's beat, with the one transfer of the tagged
        row refused, so the real dead-letter writer files it."""
        real, seen = damper.intake_report, []

        def once(conn, **kw):
            if tag in (kw.get("content_text") or "") and not seen:
                seen.append(1)
                raise ValueError("fictional transfer failure")
            return real(conn, **kw)
        with mock.patch.object(damper, "intake_report", once), _open():
            worker.drain_tick(self.conn, tenant_id=T1)
        self.assertEqual(seen, [1], "the beat never reached the tagged row")
        return self._open_quarantine(tag)

    def _open_quarantine(self, tag):
        [(qid,)] = self._q(
            "SELECT quarantine_id::text FROM spine.staging_quarantine WHERE "
            "tenant_id = %s AND reconciled_at IS NULL AND position(%s in "
            "staging_row->'payload'->>'content_text') > 0", T1, tag)
        return qid

    def _sign_in(self, client=None):
        client = client or self.seat
        client.cookies.clear()
        r = client.post("/api/console/session/login",
                        json={"handle": OPERATOR, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _press(self, qid, client=None):
        """The seat's press, with the cap as the caller set it. Threads use
        this under ONE outer `_open()`: `patch.dict` entered and left by two
        threads at once restores the wrong cap."""
        return (client or self.seat).post(
            f"/api/console/quarantine/{qid}/readmit",
            json={"reason": "The fictional transfer failure is cured"})

    def _readmit(self, qid, client=None):
        with _open():
            return self._press(qid, client)

    def _admitted(self, response):
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["disposition"], "admitted",
                         response.text)
        return response.json()

    # ── reads ─────────────────────────────────────────────────────────────
    def _quarantined_at(self, qid):
        [(created,)] = self._q(
            "SELECT created_at FROM spine.staging_quarantine WHERE "
            "tenant_id = %s AND quarantine_id = %s", T1, qid)
        return created

    def _report(self, report_id):
        """(provenance.time as stored, received_at, card_id)"""
        [row] = self._q(
            "SELECT provenance->>'time', received_at, card_id::text FROM "
            "spine.reports WHERE tenant_id = %s AND report_id = %s",
            T1, report_id)
        return row

    def _reports(self, tag):
        return self._q(
            "SELECT report_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND position(%s in content_text) > 0", T1, tag)

    def _restored(self, qid):
        """Re-admit through the route; return (reply, reception, desk)."""
        reply = self._admitted(self._readmit(qid))
        stored, received, _card = self._report(reply["report_id"])
        self.assertIsNotNone(stored, "the restored report has no reception "
                                     "time at all")
        return reply, datetime.fromisoformat(stored), received

    # ── 1 · missing channel time: the three clocks ───────────────────────
    def test_1_missing_time_restores_the_enqueue_and_keeps_both_desk_clocks(
            self):
        tag = uuid.uuid4().hex
        oid = self._queue(EMAIL, f"The fictional {tag} studio lamp is dim.",
                          {"source": EMAIL, "chain": "direct"})
        enqueued = self._age_queue(oid)
        qid = self._poison_beat(tag)
        quarantined = self._quarantined_at(qid)
        [(drained, finished)] = self._q(
            "SELECT drained_at, payload FROM spine.intake_overflow WHERE "
            "tenant_id = %s AND overflow_id = %s", T1, oid)

        self._sign_in()
        listing = self.seat.get("/api/console/quarantine")
        self.assertEqual(listing.status_code, 200, listing.text)
        [entry] = [e for e in listing.json()["quarantined"]
                   if e["quarantine_id"] == qid]
        self.assertEqual(datetime.fromisoformat(entry["quarantined_at"]),
                         quarantined, "the operator's quarantine clock moved")

        reply, reception, desk = self._restored(qid)
        readmitted = datetime.fromisoformat(reply["readmitted_at"])
        self.assertEqual(reception, enqueued,
                         "reception is not the finished row's enqueue")
        self.assertNotEqual(reception, quarantined)
        self.assertEqual(desk, readmitted, "the desk clock is not the moment "
                                           "of re-admission")
        self.assertLess(enqueued, quarantined)
        self.assertLessEqual(quarantined, readmitted)
        # the quarantine row keeps its own clock; the seal quotes it
        self.assertEqual(self._quarantined_at(qid), quarantined)
        [(seal,)] = self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s AND "
            "literal = 'quarantine.readmitted' AND payload->>'quarantine_id' "
            "= %s", T1, qid)
        self.assertEqual(datetime.fromisoformat(seal["quarantined_at"]),
                         quarantined)
        # the sealed arrival carries the same reception as the report row
        _stored, _received, card = self._report(reply["report_id"])
        from packages.spine.store.fold import fold_staging
        fold_staging(self.conn, tenant_id=T1)
        [(sealed_time,)] = self._q(
            "SELECT payload->'provenance'->>'time' FROM spine.events WHERE "
            "tenant_id = %s AND card_id = %s AND literal = 'report.received'",
            T1, card)
        self.assertEqual(datetime.fromisoformat(sealed_time), enqueued)
        # the finished queue row is read, never changed
        self.assertEqual(self._q(
            "SELECT enqueued_at, drained_at, payload FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s",
            T1, oid), [(enqueued, drained, finished)])
        self.assertEqual(finished, {"source_channel": EMAIL})

    # ── 2 · JSON null channel time, on two channels ──────────────────────
    def test_2_a_null_time_restores_the_enqueue(self):
        for channel in (SMS, EMAIL):
            with self.subTest(channel=channel):
                self.setUp()
                tag = uuid.uuid4().hex
                oid = self._queue(
                    channel, f"The fictional {tag} hall heater rattles.",
                    {"source": channel, "chain": "relay", "time": None})
                enqueued = self._age_queue(oid)
                qid = self._poison_beat(tag)
                self._sign_in()
                _reply, reception, desk = self._restored(qid)
                self.assertEqual(reception, enqueued)
                self.assertGreater(desk, self._quarantined_at(qid))

    # ── 3 · explicit channel time, byte for byte ─────────────────────────
    def test_3a_the_web_doors_own_time_survives_under_her_reserved_id(self):
        tag = uuid.uuid4().hex
        with _shut():
            filed = self.her.post("/api/reports", json={
                "content_text": f"The fictional {tag} lift is stuck.",
                "reporter_ref": REPORTER})
        self.assertEqual(filed.status_code, 200, filed.text)
        self.assertEqual(filed.json()["disposition"], "queued", filed.text)
        [(reserved, carried)] = self._q(
            "SELECT overflow_id::text, payload->>'queued_report_id' FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND position(%s in "
            "payload->>'content_text') > 0", T1, tag)
        self.assertEqual(carried, reserved)
        enqueued = self._age_queue(reserved)
        qid = self._poison_beat(tag)
        [(door_time,)] = self._q(
            "SELECT staging_row->'payload'->'provenance'->>'time' FROM "
            "spine.staging_quarantine WHERE quarantine_id = %s", qid)
        self.assertIsNotNone(door_time)
        self.assertNotEqual(datetime.fromisoformat(door_time), enqueued)
        self._sign_in()
        reply = self._admitted(self._readmit(qid))
        self.assertEqual(reply["report_id"], reserved)
        stored, _received, _card = self._report(reserved)
        self.assertEqual(stored, door_time,
                         "the door's own time was replaced or reformatted")
        again = self._readmit(qid)
        self.assertEqual(again.status_code, 409, again.text)
        self.assertEqual(self._reports(tag), [(reserved,)])

    def test_3b_a_relays_own_older_time_survives_exactly(self):
        relay_time = "2026-11-26T21:04:05.000123+00:00"
        tag = uuid.uuid4().hex
        oid = self._queue(EMAIL, f"The fictional {tag} sink overflows.",
                          {"source": EMAIL, "chain": "relay",
                           "time": relay_time})
        self._age_queue(oid)
        qid = self._poison_beat(tag)
        self._sign_in()
        reply = self._admitted(self._readmit(qid))
        stored, _received, _card = self._report(reply["report_id"])
        self.assertEqual(stored, relay_time)

    # ── 4 · the receipt is unavailable: the quarantine fallback ──────────
    def test_4_without_a_usable_receipt_the_quarantine_time_is_used(self):
        cases = {
            "finished row removed by maintenance": "DELETE FROM "
            "spine.intake_overflow WHERE tenant_id = %(t)s AND overflow_id = "
            "%(oid)s",
            "envelope written before the locator": "UPDATE "
            "spine.staging_quarantine SET staging_row = staging_row - "
            "'overflow_id' WHERE quarantine_id = %(qid)s",
            "locator that is not a string": "UPDATE spine.staging_quarantine "
            "SET staging_row = jsonb_set(staging_row, '{overflow_id}', "
            "'12345'::jsonb) WHERE quarantine_id = %(qid)s",
            "locator naming another campus's finished row": "UPDATE "
            "spine.staging_quarantine SET staging_row = jsonb_set(staging_row,"
            " '{overflow_id}', to_jsonb(%(rival)s::text)) WHERE quarantine_id "
            "= %(qid)s",
        }
        [(rival,)] = self._q(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, "
            "enqueued_at, drained_at) VALUES (%s, %s, now() - interval "
            "'5 hours', now()) RETURNING overflow_id::text", T2,
            json.dumps({"source_channel": EMAIL}))
        for label, sql in cases.items():
            with self.subTest(label):
                tag = uuid.uuid4().hex
                oid = self._queue(EMAIL, f"The fictional {tag} gate sticks.",
                                  {"source": EMAIL, "chain": "direct"})
                enqueued = self._age_queue(oid)
                qid = self._poison_beat(tag)
                quarantined = self._quarantined_at(qid)
                self.conn.execute(sql, {"t": T1, "oid": oid, "qid": qid,
                                        "rival": rival})
                self._sign_in()
                reply, reception, desk = self._restored(qid)
                self.assertEqual(reception, quarantined)
                self.assertLessEqual(enqueued, reception,
                                     "the fallback is earlier than the "
                                     "real receipt")
                self.assertEqual(desk, datetime.fromisoformat(
                    reply["readmitted_at"]))
                repeat = self._readmit(qid)
                self.assertEqual(repeat.status_code, 409, repeat.text)
                self.assertEqual(len(self._reports(tag)), 1)

    # ── 5 · overlap: round one of #788, alongside #485 ───────────────────
    def _fill_the_window(self, channel):
        for i in range(damper.ADMISSION["unverified_per_window"]):
            damper.submit_report(
                self.conn, tenant_id=T1, source_channel=channel,
                reporter_ref="filler@example.edu",
                verification_tier="unverified",
                content_text=f"A quiet fictional report about room {i}.",
                provenance={"source": channel, "chain": "direct"})

    def _blocked_on(self, holder_pid, pid):
        [(waiting,)] = self._q("SELECT %s = ANY(pg_blocking_pids(%s))",
                               holder_pid, pid)
        return waiting

    def _wait_until(self, probe, what):
        deadline = time.monotonic() + 10
        while not probe():
            self.assertLess(time.monotonic(), deadline, what)
            time.sleep(0.01)

    def _overlapped_dead_letter(self, channel, provenance):
        """An ordinary arrival begins its transaction and waits on the
        channel lock; meanwhile the lock's owner enqueues and commits the
        target, and the window rolls. Released, the arrival drains the
        target, whose one transfer is refused: the dead letter is written in
        the arrival's transaction, so its `created_at` precedes the target's
        `enqueued_at` (round one of #788). Returns
        (tag, words, overflow_id, quarantine_id, quarantined, enqueued,
        carried queued_report_id)."""
        tag = uuid.uuid4().hex
        words = f"The fictional {tag} reading lamp is dim."
        self._fill_the_window(channel)
        real = damper.intake_report

        def transfer(conn, **kw):
            if kw["content_text"] == words:
                raise ValueError("fictional transfer failure")
            return real(conn, **kw)
        key = (f"{T1}:{channel}",)
        owner = self.conn.info.backend_pid
        with psycopg.connect(db_util.DSN, autocommit=True) as arrival, \
                ThreadPoolExecutor(1) as pool:
            arrival.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,))
            self.conn.execute("SELECT pg_advisory_lock(hashtext(%s))", key)
            with mock.patch.object(damper, "intake_report", transfer):
                try:
                    later = pool.submit(
                        damper.submit_report, arrival, tenant_id=T1,
                        source_channel=channel, reporter_ref=REPORTER,
                        verification_tier="unverified",
                        content_text=f"The fictional {tag} clock stopped.",
                        provenance=dict(provenance))
                    self._wait_until(
                        lambda: self._blocked_on(owner,
                                                 arrival.info.backend_pid),
                        "the arrival never waited on the channel lock")
                    out = damper.submit_report(
                        self.conn, tenant_id=T1, source_channel=channel,
                        reporter_ref=REPORTER, verification_tier="unverified",
                        content_text=words, provenance=provenance)
                    self.assertEqual(out["disposition"], "overflowed")
                    self._q("DELETE FROM spine.reports RETURNING 1")
                finally:
                    self.conn.execute(
                        "SELECT pg_advisory_unlock(hashtext(%s))", key)
                self.assertEqual(later.result(timeout=10)["disposition"],
                                 "admitted")
        oid = out["overflow_id"]
        qid = self._open_quarantine(tag)
        [(quarantined, enqueued, carried)] = self._q(
            "SELECT q.created_at, o.enqueued_at, "
            "q.staging_row->'payload'->>'queued_report_id' FROM "
            "spine.staging_quarantine q JOIN spine.intake_overflow o "
            "ON o.overflow_id = (q.staging_row->>'overflow_id')::uuid "
            "WHERE q.quarantine_id = %s AND o.overflow_id = %s "
            "AND o.drained_at IS NOT NULL", qid, oid)
        self.assertLess(quarantined, enqueued,
                        "the fixture did not build the overlap")
        return tag, words, oid, qid, quarantined, enqueued, carried

    def test_5_an_arrival_that_began_before_the_enqueue_keeps_the_receipt(
            self):
        """Both shapes of the overlap: a missing time on email, and a null
        time on a reserved web row (#485)."""
        for channel, provenance in (
                (EMAIL, {"source": EMAIL, "chain": "direct"}),
                (WEB, {"source": WEB, "chain": "direct", "time": None})):
            with self.subTest(channel=channel):
                self.setUp()
                (_tag, words, oid, qid, _quarantined, enqueued,
                 carried) = self._overlapped_dead_letter(channel, provenance)
                self._sign_in()
                reply, reception, _desk = self._restored(qid)
                self.assertEqual(reception, enqueued)
                if channel == WEB:
                    self.assertEqual(carried, oid)
                    self.assertEqual(reply["report_id"], oid)
                self.assertEqual(len(self._q(
                    "SELECT 1 FROM spine.reports WHERE content_text = %s",
                    words)), 1)

    # ── 6 · two re-admissions at once ────────────────────────────────────
    def test_6_two_simultaneous_readmissions_land_one_report_under_her_id(
            self):
        tag = uuid.uuid4().hex
        oid = self._queue(WEB, f"The fictional {tag} cupboard is open.",
                          {"source": WEB, "chain": "direct"})
        enqueued = self._age_queue(oid)
        qid = self._poison_beat(tag)
        seats = [self.TestClient(self.api.app) for _ in range(2)]
        for seat in seats:
            self.addCleanup(seat.close)
            self._sign_in(seat)
        waiting = ("SELECT count(*) FROM pg_stat_activity WHERE "
                   "wait_event_type = 'Lock' AND query LIKE "
                   "'UPDATE spine.staging_quarantine SET reconciled_at%%'")
        with psycopg.connect(db_util.DSN, autocommit=True) as locker, \
                ThreadPoolExecutor(2) as pool, _open():
            locker.execute("SELECT set_config('app.tenant_id', %s, false)",
                           (T1,))
            with locker.transaction():
                locker.execute("SELECT 1 FROM spine.staging_quarantine WHERE "
                               "quarantine_id = %s FOR UPDATE", (qid,))
                presses = [pool.submit(self._press, qid, seat)
                           for seat in seats]
                self._wait_until(lambda: self._q(waiting)[0][0] == 2,
                                 "the two presses never both waited")
            replies = [p.result(timeout=10) for p in presses]
        codes = sorted(r.status_code for r in replies)
        self.assertEqual(codes, [200, 409], [r.text for r in replies])
        [won] = [r.json() for r in replies if r.status_code == 200]
        [lost] = [r.json() for r in replies if r.status_code == 409]
        self.assertEqual(won["disposition"], "admitted")
        self.assertIn(OPERATOR, lost["detail"])
        self.assertEqual(won["report_id"], oid)
        self.assertEqual(self._reports(tag), [(oid,)])
        stored, _received, _card = self._report(oid)
        self.assertEqual(datetime.fromisoformat(stored), enqueued)
        self.assertEqual(len(self._q(
            "SELECT 1 FROM spine.event_staging WHERE literal = "
            "'quarantine.readmitted' AND payload->>'quarantine_id' = %s",
            qid)), 1)

    def test_6b_two_reports_readmitted_together_keep_their_own_receipts(
            self):
        """Two distinct quarantined reports, re-admitted at once by two
        seats while an arrival holds the channel lock, newer first: each
        keeps its own enqueue, none borrows the other's."""
        rows = []
        for hours in (5, 2):
            tag = uuid.uuid4().hex
            oid = self._queue(EMAIL, f"The fictional {tag} vent rattles.",
                              {"source": EMAIL, "chain": "direct"})
            enqueued = self._age_queue(oid, hours=hours)
            rows.append((tag, enqueued, self._poison_beat(tag)))
        seats = [self.TestClient(self.api.app) for _ in rows]
        for seat in seats:
            self.addCleanup(seat.close)
            self._sign_in(seat)
        key = (f"{T1}:{EMAIL}",)
        owner = self.conn.info.backend_pid
        advisory = ("SELECT count(*) FROM pg_stat_activity WHERE "
                    "wait_event = 'advisory' AND %s = ANY(pg_blocking_pids("
                    "pid))")
        self.conn.execute("SELECT pg_advisory_lock(hashtext(%s))", key)
        with ThreadPoolExecutor(2) as pool, _open():
            try:
                presses = [pool.submit(self._press, qid, seat) for
                           (_t, _e, qid), seat in zip(reversed(rows), seats)]
                self._wait_until(lambda: self._q(advisory, owner)[0][0] == 2,
                                 "the two presses never both waited")
            finally:
                self.conn.execute("SELECT pg_advisory_unlock(hashtext(%s))",
                                  key)
            replies = [self._admitted(p.result(timeout=10)) for p in presses]
        for (tag, enqueued, _qid), reply in zip(reversed(rows), replies):
            stored, _received, _card = self._report(reply["report_id"])
            self.assertEqual(datetime.fromisoformat(stored), enqueued)
            self.assertEqual(self._reports(tag), [(reply["report_id"],)])

    # ── 7 · a re-admission racing an arrival on the channel lock ─────────
    def test_7_a_readmission_that_waits_behind_an_arrival_keeps_the_receipt(
            self):
        tag = uuid.uuid4().hex
        oid = self._queue(EMAIL, f"The fictional {tag} radiator leaks.",
                          {"source": EMAIL, "chain": "direct"})
        enqueued = self._age_queue(oid)
        qid = self._poison_beat(tag)
        quarantined = self._quarantined_at(qid)
        self._sign_in()
        key = (f"{T1}:{EMAIL}",)
        owner = self.conn.info.backend_pid
        advisory = ("SELECT count(*) FROM pg_stat_activity WHERE "
                    "wait_event = 'advisory' AND %s = ANY(pg_blocking_pids("
                    "pid))")
        self.conn.execute("SELECT pg_advisory_lock(hashtext(%s))", key)
        with ThreadPoolExecutor(1) as pool, _open():
            try:
                press = pool.submit(self._press, qid)
                self._wait_until(lambda: self._q(advisory, owner)[0][0] == 1,
                                 "the re-admission never waited on the lock")
                other = damper.submit_report(
                    self.conn, tenant_id=T1, source_channel=EMAIL,
                    reporter_ref=REPORTER, verification_tier="unverified",
                    content_text=f"The fictional {tag} lift chimes.",
                    provenance={"source": EMAIL, "chain": "direct"})
                self.assertEqual(other["disposition"], "admitted")
            finally:
                self.conn.execute("SELECT pg_advisory_unlock(hashtext(%s))",
                                  key)
            reply = self._admitted(press.result(timeout=10))
        stored, received, _card = self._report(reply["report_id"])
        self.assertEqual(datetime.fromisoformat(stored), enqueued)
        self.assertEqual(received,
                         datetime.fromisoformat(reply["readmitted_at"]))
        self.assertEqual(self._quarantined_at(qid), quarantined)
        self.assertEqual(len(self._reports(tag)), 2)

    # ── 8 · a re-queue keeps the first receipt and her id ────────────────
    def test_8_a_requeued_readmission_keeps_the_first_receipt(self):
        """Re-admitted into a full window, the report queues again under a
        new row. The first finished row is then removed by maintenance, and
        the second row is dead-lettered or drained: reception stays the
        first enqueue under both roads."""
        for road in ("dead-lettered again", "drained by the beat"):
            with self.subTest(road):
                self.setUp()
                tag = uuid.uuid4().hex
                oid = self._queue(WEB, f"The fictional {tag} ramp is iced.",
                                  {"source": WEB, "chain": "direct"})
                enqueued = self._age_queue(oid, hours=5)
                first = self._poison_beat(tag)
                self._sign_in()
                with _shut():
                    r = self.seat.post(
                        f"/api/console/quarantine/{first}/readmit",
                        json={"reason": "The fictional failure is cured"})
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(r.json()["disposition"], "overflowed")
                again = r.json()["overflow_id"]
                self.assertNotEqual(again, oid)
                [(carried_time, carried_id)] = self._q(
                    "SELECT payload->'provenance'->>'time', "
                    "payload->>'queued_report_id' FROM spine.intake_overflow "
                    "WHERE overflow_id = %s", again)
                self.assertEqual(datetime.fromisoformat(carried_time),
                                 enqueued)
                self.assertEqual(carried_id, oid)
                self._q("DELETE FROM spine.intake_overflow WHERE "
                        "overflow_id = %s RETURNING 1", oid)
                if road == "dead-lettered again":
                    second = self._poison_beat(tag)
                    reply, reception, _desk = self._restored(second)
                    self.assertEqual(reply["report_id"], oid)
                    self.assertEqual(reception, enqueued)
                else:
                    with _open():
                        worker.drain_tick(self.conn, tenant_id=T1)
                    stored, _received, _card = self._report(oid)
                    self.assertEqual(datetime.fromisoformat(stored), enqueued)
                self.assertEqual(self._reports(tag), [(oid,)])

    # ── 9 · the application's real role ──────────────────────────────────
    def test_9_spine_app_reads_the_finished_receipt_under_row_security(self):
        tag = uuid.uuid4().hex
        oid = self._queue(EMAIL, f"The fictional {tag} door alarm chirps.",
                          {"source": EMAIL, "chain": "direct"})
        enqueued = self._age_queue(oid)
        qid = self._poison_beat(tag)
        roles = []

        @contextmanager
        def app_connection():
            conn = self._connect("spine_app")
            roles.append(conn.execute("SELECT current_user").fetchone()[0])
            try:
                yield conn
            finally:
                conn.close()
        self._sign_in()
        with mock.patch.object(self.console_api, "_conn", app_connection):
            reply, reception, _desk = self._restored(qid)
        self.assertEqual(roles, ["spine_app"])
        self.assertEqual(reception, enqueued)
        self.assertEqual(len(self._reports(tag)), 1)


    # ── OPEN · real, under conditions nobody has said we support ─────────
    @unittest.expectedFailure
    def test_open_a_the_fallback_after_an_overlap_precedes_her_submission(
            self):
        """OPEN. Once the finished queue row is removed, the quarantine's
        `created_at` is the only receipt left. It is its transaction's start,
        so after the overlap of case 5 the restored report says intake held
        her words before her submission reached intake: the harm round one
        of #788 named, kept on the fallback road. No code removes a finished
        row today; the DELETE below stands in for ruling 172's maintenance
        role.
        EXPECTED_FAILURE: ruling 172's maintenance role (OV-3, #516) removing finished queue rows; until then nothing removes the row this fallback replaces.
        EXPECTED_FAILURE_PATH: packages/spine/intake/damper.py
        """
        (_tag, _words, oid, qid, quarantined, enqueued,
         _carried) = self._overlapped_dead_letter(
            EMAIL, {"source": EMAIL, "chain": "direct"})
        self._q("DELETE FROM spine.intake_overflow WHERE overflow_id = %s "
                "RETURNING 1", oid)
        self._sign_in()
        _reply, reception, _desk = self._restored(qid)
        self.assertEqual(reception, quarantined)
        self.assertGreaterEqual(
            reception, enqueued,
            "the restored report says it was received before her submission "
            "reached intake")

    @unittest.expectedFailure
    def test_open_b_a_null_time_on_the_ordinary_roads_is_stored_as_null(self):
        """OPEN, and before this change: it neither touches nor reaches this
        road. A channel time of JSON null is kept as null by `intake_report`'s
        `setdefault`, on the direct admission and on the ordinary drain,
        where a missing time is filled with the received moment. The same
        null is a missing time on re-admission since #1028 (case 2).
        EXPECTED_FAILURE: a channel adapter that sends a JSON-null provenance time; every door today stamps its own time (`api/app.py::_server_provenance`).
        EXPECTED_FAILURE_PATH: packages/spine/intake/intake.py
        """
        null = {"source": EMAIL, "chain": "relay", "time": None}
        tag = uuid.uuid4().hex
        with _open():
            direct = damper.submit_report(
                self.conn, tenant_id=T1, source_channel=EMAIL,
                reporter_ref=REPORTER, verification_tier="unverified",
                content_text=f"The fictional {tag} porch light flickers.",
                provenance=null)
        self.assertEqual(direct["disposition"], "admitted")
        oid = self._queue(EMAIL, f"The fictional {tag} hall fan hums.", null)
        enqueued = self._age_queue(oid)
        with _open():
            worker.drain_tick(self.conn, tenant_id=T1)
        [(drained,)] = self._q(
            "SELECT report_id::text FROM spine.reports WHERE report_id <> %s "
            "AND position(%s in content_text) > 0", direct["report_id"], tag)
        stored_direct, _r, _c = self._report(direct["report_id"])
        stored_drained, _r, _c = self._report(drained)
        self.assertIsNotNone(stored_drained, "the ordinary drain stored a "
                             "null reception; a missing time there is the "
                             "enqueue")
        self.assertEqual(datetime.fromisoformat(stored_drained), enqueued)
        self.assertIsNotNone(stored_direct, "the direct admission stored a "
                             "null reception")


if __name__ == "__main__":
    unittest.main()
