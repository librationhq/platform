"""PG-1's journeys — the primary verdict: a page reaches the named on-call
seat through the worker's own beats, and a stranger's published verifier
verifies what was sealed.

Everything runs through `worker.beat` with a fake as the SMS `adapter`
(A9: nothing leaves this machine), the real roster and acknowledge routes,
the real sweep, the real fold and the published CLI in its own process:

  * J2 LEG (after hours): a fictional campus sets its roster through
    `PUT /api/console/oncall/roster`; a routed card nobody picks up opens a
    task once the story's clock has passed the deadline routing sealed,
    organ 8 pages it, and organ 11 delivers it to the primary's fake
    endpoint on the same beat; the dispatch list shows the page; a named
    seat acknowledges it; later beats deliver nothing; the export verifies
    GREEN with `page.sent` before `page.delivery_attempted`, and a copy
    whose delivery outcome is rewritten is refused.
  * J3 LEG (business hours): an unreached high-need resident is paged by
    the any-hour arm and delivered on the same beat, verified the same way.

Journey 2 itself sets no roster, so its page is still recorded and never
delivered; this module walks the delivered leg.
"""
import copy
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_page_delivery as pd  # noqa: E402
from packages.spine.tests import test_third_party_verifier as tpv  # noqa: E402,E501
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)
from packages.spine.window import assemble_window  # noqa: E402

import psycopg  # noqa: E402

T1, NOW = loop.T1, loop.NOW
ONCALL, EP_ONCALL = "pg1-loop-oncall", "+12015550164"
NOTHING = {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0,
           "escalated": 0, "manual": 0, "failed": {}}


class _Journey(unittest.TestCase):
    """Shared walk helpers; no tests of its own."""

    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _authority = loop.LivingLoop._authority
    _notice_of = loop.LivingLoop._notice_of
    _understanding = loop.LivingLoop._understanding

    @classmethod
    def _open(cls):
        """The living campus and its roster, on the class's own database
        (each subclass calls `start_db()` itself)."""
        loop.prepare_living_campus(cls)
        cls.client.cookies.clear()
        r = cls.client.post("/api/console/session/login",
                            json={"handle": loop.SEAT, "password": loop.PW})
        assert r.status_code == 200, r.text
        # The roster's seats can sign in and answer the pages sent to
        # them (#547: a page answers only to a seat it addressed), and the
        # door saves no other seat (DD-017).
        with cls.conn.cursor() as cur:
            for handle in (ONCALL, BACKUP):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, %s, "
                    "crypt(%s, gen_salt('bf')))",
                    (T1, handle, f"Seat {handle}", loop.PW))
        r = cls.client.put("/api/console/oncall/roster",
                           json={"primary_ref": ONCALL,
                                 "primary_endpoint": EP_ONCALL})
        assert r.status_code == 200, r.text

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _page_of(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id::text FROM spine.pages "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            return [p for (p,) in cur.fetchall()]

    def _attempt_of(self, page):
        with self.conn.cursor() as cur:
            cur.execute("SELECT attempt_id::text, state FROM "
                        "spine.page_delivery_attempts WHERE tenant_id = %s "
                        "AND page_id = %s", (T1, page))
            return cur.fetchall()

    def _stranger(self, card, ca_path, rewrite=None):
        """The route's export of `card`, verified by the published CLI in
        its own process, the CA and the head pinned. Returns the exit code,
        the CLI's words, the export's text and its events by seq."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT head_seq, head_hash FROM spine.chain_state "
                        "WHERE tenant_id = %s", (T1,))
            head_seq, head_hash = cur.fetchone()
        self._sign_in()
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        bundle = served.json()
        if rewrite:
            bundle = copy.deepcopy(bundle)
            rewrite(bundle)
        work = tempfile.mkdtemp(prefix="libration-pg1-")
        self.addCleanup(shutil.rmtree, work, True)
        path = os.path.join(work, "proof.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(bundle, f)
        r = subprocess.run(
            [sys.executable, tpv.VERIFIER, path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        events = sorted(bundle["events"], key=lambda e: e["seq"])
        return r.returncode, r.stdout + r.stderr, served.text, events

    def _answers_only_the_addressed(self, page, seat):
        """The dispatcher, signed in and never paged, is refused and
        writes nothing; then `seat`, which the page was sent to, answers
        (#547). The dispatcher is signed in again after."""
        self._sign_in()
        refused = self.client.post(f"/api/console/pages/{page}/acknowledge",
                                   json={})
        self.assertEqual(refused.status_code, 403, refused.text)
        self.assertNotIn(seat, refused.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT acked_at FROM spine.pages WHERE "
                        "tenant_id = %s AND page_id = %s", (T1, page))
            self.assertEqual(cur.fetchall(), [(None,)], "a refusal wrote")
        self._sign_in(seat)
        acked = self.client.post(f"/api/console/pages/{page}/acknowledge",
                                 json={})
        self.assertEqual(acked.json(), {"page_id": page,
                                        "acknowledged_by": seat})
        self._sign_in()

    def _assert_chain(self, events, page, export_text):
        sent = [e["seq"] for e in events if e["literal"] == "page.sent"
                and e["payload"].get("page_id") == page]
        tried = [e for e in events
                 if e["literal"] == "page.delivery_attempted"
                 and e["payload"]["page_id"] == page]
        self.assertEqual(len(sent), 1)
        self.assertEqual(len(tried), 1)
        self.assertLess(sent[0], tried[0]["seq"],
                        "the delivery was sealed before the page")
        self.assertEqual(tried[0]["payload"]["outcome"], "accepted")
        self.assertEqual((tried[0]["actor_type"], tried[0]["actor_ref"]),
                         ("system_job", "page_delivery.beat"))
        self.assertNotIn(EP_ONCALL, export_text,
                         "an endpoint reached the sealed record")
        for e in events:
            if e["literal"].startswith("page."):
                self.assertNotIn("member_ref", e["payload"])
        return tried[0]


class DeliveredAfterHours(_Journey):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open()

    def _beat(self, answers=None, wire=None, now=NOW):
        """ONE beat of the real worker (journey 2's `_beat`): the stub
        model when there is a card to understand, the fake wire, the local
        authority, and the campus's REAL window, on the story's clock `now`
        (`NOW` until the story moves it past the deadline routing sealed)."""
        mind = answers and worker.Understanding(
            call=lambda step, prompt, on_progress: answers(step),
            prompts_for=loop._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0", window_at=self.window,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=wire or pd.FakeWire(), understanding=mind,
                          sign=self.sign, window_at=self.window, now=now)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _opened_once(self, b1, past):
        """Of routing's beat and the beat past the deadline it sealed,
        the ONE that opened the routed clock's task, paged it once and
        delivered it once; the other opened, paged and delivered nothing.
        Which one depends on the clock the sweep compares the sealed
        deadline with: routing's own beat on the database's `now()`, the
        beat past it on the beat's clock (issue 1055)."""
        self.assertEqual(
            sorted(b["stale"]["routed_tasks"] for b in (b1, past)), [0, 1],
            f"the routed clock was not opened ONCE, by routing's beat or by "
            f"the beat past the sealed deadline: {b1['stale']} "
            f"{past['stale']}")
        [opened] = [b for b in (b1, past) if b["stale"]["routed_tasks"]]
        [other] = [b for b in (b1, past) if b is not opened]
        self.assertEqual((other["page"]["pages_sent"], other["page_delivery"]),
                         (0, NOTHING), f"the beat that opened no task paged "
                                       f"or delivered: {other}")
        return opened

    def test_J2_a_routed_card_nobody_takes_PAGES_and_REACHES_the_on_call(
            self):
        self.sign, _, ca_path = self._authority()
        self.window, unconfigured = assemble_window(self.conn, tenant_id=T1)
        self.assertIsNone(unconfigured)
        self.assertEqual(self.window(NOW), "after_hours")

        card = self._report("The east corridor of Loop Hall lost power and "
                            "the exit signs are dark.")
        wire = pd.FakeWire()
        b1 = self._beat(loop._confident, wire)
        # The story's clock passes the deadline routing sealed (read from
        # the seal) and stays past it for every later beat; the same wire
        # carries both beats, so one delivery means one.
        later = loop.past_the_sealed_ack_deadline(self.conn, card)
        opened = self._opened_once(b1, self._beat(wire=wire, now=later))
        self.assertEqual(opened["stale"]["routed_tasks"], 1, opened["stale"])
        self.assertEqual(opened["page"]["pages_sent"], 1, opened["page"])
        self.assertEqual(opened["page_delivery"],
                         {**NOTHING, "sent": 1, "accepted": 1}, opened)
        [page] = self._page_of(card)
        [(attempt, state)] = self._attempt_of(page)
        self.assertEqual(state, "accepted")
        self.assertEqual(wire.sent, [(EP_ONCALL, page_delivery.PAGE_BODY
                                      .format(page_id=page), attempt)])

        self._sign_in()
        lane = self.client.get("/api/console/dispatch")
        self.assertEqual(lane.status_code, 200, lane.text)
        self.assertIn(page, [p["page_id"] for p in lane.json()["pages"]])
        self._answers_only_the_addressed(page, ONCALL)
        for _ in range(2):
            quiet = pd.FakeWire()
            self.assertEqual(self._beat(wire=quiet, now=later)
                             ["page_delivery"], NOTHING)
            self.assertEqual([s for s in quiet.sent if s[0] == EP_ONCALL],
                             [])

        code, words, text, events = self._stranger(card, ca_path)
        self.assertEqual(code, 0, words)
        self.assertTrue(words.startswith("GREEN:"), words)
        tried = self._assert_chain(events, page, text)
        self.assertEqual(tried["card_id"], card)

        def rewrite(bundle):
            [mine] = [e for e in bundle["events"]
                      if e["literal"] == "page.delivery_attempted"
                      and e["payload"]["page_id"] == page]
            mine["payload"]["outcome"] = "refused"
        forged, words, _, _ = self._stranger(card, ca_path, rewrite)
        self.assertEqual((code, forged), (0, 1), words)
        self.assertTrue(words.startswith("RED"), words)


class DeliveredAnyHour(_Journey):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open()

    def _beat(self, *, wire=None, sign=None):
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          understanding=self._understanding(), sign=sign,
                          window_at=lambda now: "business_hours", now=NOW)
        self.assertEqual(out["errors"], {}, out)
        return out

    def test_J3_an_unreached_HIGH_NEED_resident_is_paged_and_REACHES_the_on_call_in_daylight(  # noqa: E501
            self):
        sign, _, ca_path = self._authority()
        card = self._report("Loop Hall east stair has no power.")
        self._beat(sign=sign)
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "residents need the guidance",
                                   "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)
        wire = pd.FakeWire(refuse={loop.EP[loop.WREN]})
        out = self._beat(wire=wire, sign=sign)
        self.assertEqual(out["page"]["high_need_pages"], 1, out)
        self.assertEqual(out["page"]["reason"], "window_open", out)
        self.assertEqual(out["page_delivery"],
                         {**NOTHING, "sent": 1, "accepted": 1}, out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id::text FROM spine.pages WHERE "
                        "tenant_id = %s AND subject_kind = "
                        "'restore_reach_high_need'", (T1,))
            [page] = [p for (p,) in cur.fetchall()]
        [(attempt, state)] = self._attempt_of(page)
        self.assertEqual(state, "accepted")
        self.assertEqual([s for s in wire.sent if s[0] == EP_ONCALL],
                         [(EP_ONCALL, page_delivery.PAGE_BODY.format(
                             page_id=page), attempt)])
        self._beat(sign=sign)   # the chain organ folds the beat's seals
        code, words, text, events = self._stranger(card, ca_path)
        self.assertEqual(code, 0, words)
        self.assertTrue(words.startswith("GREEN:"), words)
        self._assert_chain(events, page, text)


# ══ PG-2's journeys: nobody answers ═══════════════════════════════════════
BACKUP, EP_BACKUP = "pg2-loop-backup", "+12015550165"


def _page_chain(events, page):
    return [e for e in events if e["literal"].startswith("page.")
            and e["payload"].get("page_id") == page]


class EscalatedAfterHours(_Journey):
    _beat = DeliveredAfterHours._beat
    _opened_once = DeliveredAfterHours._opened_once

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open()

    def test_J2_backup_is_paged_then_a_witnessed_seat_ACKNOWLEDGES(  # noqa: E501
            self):
        self.sign, _, ca_path = self._authority()
        self.window, unconfigured = assemble_window(self.conn, tenant_id=T1)
        self.assertIsNone(unconfigured)
        self.assertEqual(self.window(NOW), "after_hours")
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_ONCALL,
            "backup_ref": BACKUP, "backup_endpoint": EP_BACKUP})
        self.assertEqual(r.status_code, 200, r.text)

        card = self._report("The east corridor of Loop Hall lost power and "
                            "the exit signs are dark.")
        wire = pd.FakeWire()
        b1 = self._beat(loop._confident, wire)
        # The story's clock passes the deadline routing sealed (read from
        # the seal) and stays past it for every later beat.
        later = loop.past_the_sealed_ack_deadline(self.conn, card)
        opened = self._opened_once(b1, self._beat(wire=wire, now=later))
        self.assertEqual(opened["stale"]["routed_tasks"], 1, opened["stale"])
        self.assertEqual(opened["page"]["pages_sent"], 1, opened["page"])
        self.assertEqual(opened["page_delivery"],
                         {**NOTHING, "sent": 1, "accepted": 1}, opened)
        [page] = self._page_of(card)
        # Nobody answers: the primary's deadline moved as the owner.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = %s", (T1, page))
        backup = pd.FakeWire()
        b2 = self._beat(wire=backup, now=later)
        self.assertEqual(b2["page"]["stale_pages"], 1, b2["page"])
        self.assertEqual(b2["page_delivery"], {**NOTHING, "sent": 1,
                                               "accepted": 1,
                                               "escalated": 1}, b2)
        [(_, body, _)] = [s for s in backup.sent if s[0] == EP_BACKUP]
        self.assertEqual(body, page_delivery.BACKUP_BODY.format(page_id=page))
        self.assertEqual([s for s in backup.sent if s[0] == EP_ONCALL], [])

        self._answers_only_the_addressed(page, BACKUP)
        for _ in range(2):
            quiet = pd.FakeWire()
            self.assertEqual(self._beat(wire=quiet, now=later)
                             ["page_delivery"], NOTHING)
            self.assertEqual([s for s in quiet.sent
                              if s[0] in (EP_ONCALL, EP_BACKUP)], [])

        code, words, text, events = self._stranger(card, ca_path)
        self.assertEqual(code, 0, words)
        self.assertTrue(words.startswith("GREEN:"), words)
        chain = _page_chain(events, page)
        self.assertEqual(
            [(e["literal"], e["payload"].get("slot"),
              e["payload"].get("cascade")) for e in chain],
            [("page.sent", None, None),
             ("page.delivery_attempted", "primary", None),
             ("page.stale_escalated", None, "backup"),
             ("page.delivery_attempted", "backup", None),
             ("page.acknowledged", None, None)])
        self.assertEqual((chain[3]["payload"]["seat_ref"],
                          chain[3]["payload"]["outcome"]),
                         (BACKUP, "accepted"))
        self.assertEqual((chain[4]["actor_type"], chain[4]["actor_ref"]),
                         ("human", BACKUP))
        for endpoint in (EP_ONCALL, EP_BACKUP):
            self.assertNotIn(endpoint, text)

        def rewrite(bundle):
            [mine] = [e for e in bundle["events"]
                      if e["literal"] == "page.delivery_attempted"
                      and e["payload"]["page_id"] == page
                      and e["payload"]["slot"] == "backup"]
            mine["payload"]["outcome"] = "refused"
        forged, words, _, _ = self._stranger(card, ca_path, rewrite)
        self.assertEqual((code, forged), (0, 1), words)
        self.assertTrue(words.startswith("RED"), words)


class ManualPathAnyHour(_Journey):
    _beat = DeliveredAnyHour._beat

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open()

    def test_J3_nobody_answers_and_a_NAMED_seat_records_the_MANUAL_PATH(
            self):
        sign, _, ca_path = self._authority()
        card = self._report("Loop Hall east stair has no power.")
        self._beat(sign=sign)
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "residents need the guidance",
                                   "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)
        wire = pd.FakeWire(refuse={loop.EP[loop.WREN]})
        out = self._beat(wire=wire, sign=sign)
        self.assertEqual(out["page"]["high_need_pages"], 1, out)
        self.assertEqual(out["page_delivery"],
                         {**NOTHING, "sent": 1, "accepted": 1}, out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id::text FROM spine.pages WHERE "
                        "tenant_id = %s AND subject_kind = "
                        "'restore_reach_high_need'", (T1,))
            [page] = [p for (p,) in cur.fetchall()]
            # Nobody answers: the deadline moved as the owner.
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = %s", (T1, page))
        # No wire on this beat: nothing is sent, and the manual path is
        # asked for all the same (the roster names no backup).
        out = self._beat(sign=sign)
        self.assertEqual(out["page"]["stale_pages"], 1, out)
        self.assertEqual(out["page_delivery"],
                         {"unconfigured": "adapter (the SMS seam)",
                          "escalated": 0, "manual": 1, "failed": {}}, out)
        self._sign_in()
        listed = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(listed.status_code, 200, listed.text)
        self.assertEqual([p["page_id"] for p in listed.json()["pages"]],
                         [page])
        r = self.client.post(f"/api/console/pages/{page}/manual-fallback",
                             json={"outcome": "reached",
                                   "reached_ref": "desk-2026"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["recorded_by"], loop.SEAT)
        self._beat(sign=sign)   # the chain organ folds the record
        code, words, text, events = self._stranger(card, ca_path)
        self.assertEqual(code, 0, words)
        self.assertTrue(words.startswith("GREEN:"), words)
        chain = _page_chain(events, page)
        self.assertEqual([e["literal"] for e in chain],
                         ["page.sent", "page.delivery_attempted",
                          "page.stale_escalated",
                          "page.manual_fallback_recorded"])
        self.assertEqual(chain[2]["payload"]["cascade"], "none_configured")
        self.assertEqual(
            (chain[3]["actor_type"], chain[3]["actor_ref"],
             chain[3]["payload"]),
            ("human", loop.SEAT, {"page_id": page, "outcome": "reached",
                                  "reached_ref": "desk-2026"}))
        self.assertNotIn(EP_ONCALL, text)

        def rewrite(bundle):
            [mine] = [e for e in bundle["events"]
                      if e["literal"] == "page.manual_fallback_recorded"]
            mine["payload"]["outcome"] = "unreachable"
        forged, words, _, _ = self._stranger(card, ca_path, rewrite)
        self.assertEqual((code, forged), (0, 1), words)
        self.assertTrue(words.startswith("RED"), words)


if __name__ == "__main__":
    unittest.main()
