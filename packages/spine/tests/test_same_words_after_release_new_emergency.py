"""Issue #678 (mark 40): her same words after a named human's release
are a new emergency.

Drives the public entry points (receipt page `POST /r/{receipt}`, JSON report
door `POST /api/reports`, deflection confirmation, overflow drain, seat handoff
attempt/confirmation/answer/reopen/not-campus, `worker.beat`, and console
exports verified by `verifier/verify_libration_export.py` as `spine_app`).

Covers:
  - Release on her own card and on a closed card's born emergency card.
  - All failure modes & concurrency races named in the charge: concurrent
    identical repeats, retry after lost reply, repeat vs release in both
    orders on both cards across receipt page, JSON door and drain, three
    queued repeats drained in one transaction, closed card with released born
    card, two holds (State S pass-over prevention / Decision 4 Option A, and
    D4's shape + flips), refused seal, answered appeal, bad receipt / other
    campus isolation, calm words, new words, burst expiry.
  - Full `Base x Overlay` table (all 40 `0003`-admissible pairs on her card
    crossed with `None` and every `Overlay` of the born emergency card),
    using FIXTURE only where no route reaches a state, with expected outcomes
    from explicit test maps keyed by every `Base` and `Overlay` member.
  - Full receiving-side journey as `spine_app`, ending with both card exports
    verified GREEN in a subprocess of the published verifier.

Fictional campuses, seats and numbers only (`example.edu`, `555-01xx`).
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.intake.tripwire import (  # noqa: E402
    TRIPWIRE_VERSION, tripwire_hit)
from packages.spine.statespec.model import (  # noqa: E402
    Base, Overlay, TERMINALS)
from packages.spine.tests import db_util  # noqa: E402

SEAT = "dean-rivera"
ONCALL = "ops-lead"
EP_ONCALL = "+12015550167"
PW = "meridian-sandbox"
OTHER = "00000000-0000-4000-8000-000000006780"
OTHER_SLUG = "same-words-678-other"
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
BOUND = 60

#: Decided map keyed by EVERY member of `Base`: whether `overlay_engage` may
#: still take her card (`overlay = 'none'` and base not terminal).
BASE_CAN_ENGAGE = {
    Base.RECEIVED: True,
    Base.UNDERSTANDING: True,
    Base.TRIAGE_REVIEW: True,
    Base.TRIAGED: True,
    Base.ROUTING_EXCEPTION: True,
    Base.ACTIVE: True,
    Base.RESOLVED_PENDING_PROOF: True,
    Base.RESOLVED: False,
    Base.CLOSED_UNVERIFIED: False,
    Base.CLOSED_NOT_CAMPUS: False,
    Base.MERGED: False,
    Base.REOPENED_FOR_CORRECTION: True,
}

#: Decided map keyed by EVERY member of `Overlay`: whether the hold is live.
#: Never imports or computes from `appeal._HELD_NOW`.
OVERLAY_IS_LIVE = {
    Overlay.NONE: False,
    Overlay.ENGAGED: True,
    Overlay.CONTACT_ATTEMPTED: True,
    Overlay.HANDOFF_CONFIRMED: False,
}


def _tag():
    """Fictional tag that can never look like a 10-digit run."""
    h = uuid.uuid4().hex
    return f"h{h[:5]}-k{h[5:10]}"


def _alarm(tag, kind="smoke"):
    words = {
        "smoke": f"There is heavy smoke in the fictional {tag} hall now.",
        "fire": f"There is a fire and gas leak beside the fictional {tag} "
                "bench, someone collapsed.",
    }[kind]
    if not tripwire_hit(words):
        raise AssertionError("fixture: the alarm missed the wire")
    return words


def _calm(tag):
    words = f"Actually the light in the fictional {tag} hall is flickering."
    if tripwire_hit(words):
        raise AssertionError("fixture: the calm words hit the wire")
    return words


def _client():
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    return TestClient(app)


class _Pause:
    """An injected wait on a function's first call; forwards *args, **kwargs."""

    def __init__(self, real):
        self.real = real
        self.entered = threading.Event()
        self.go = threading.Event()
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        if self.calls == 1:
            self.entered.set()
            if not self.go.wait(BOUND):
                raise AssertionError("fixture: the pause was never released")
        return self.real(*args, **kwargs)


def _run(fn):
    box = {}

    def body():
        try:
            box["result"] = fn()
        except BaseException as exc:  # noqa: BLE001 — surfaced by caller
            box["error"] = exc
    thread = threading.Thread(target=body, daemon=True)
    thread.start()
    return thread, box


def _result(case, thread, box):
    thread.join(BOUND)
    case.assertFalse(thread.is_alive(), "fixture: a thread did not finish")
    if "error" in box:
        raise box["error"]
    return box["result"]


def _waiting_or_done(conn, thread):
    """Wait until another backend is Lock-waiting or `thread` finishes."""
    deadline = time.monotonic() + BOUND
    while time.monotonic() < deadline:
        waiting = conn.execute(
            "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = "
            "'Lock' AND pid <> pg_backend_pid()").fetchone()[0]
        if waiting:
            return True
        if not thread.is_alive():
            return False
        time.sleep(0.05)
    raise AssertionError("fixture: neither a lock wait nor completion came")


def _expected_table_outcome(her_base, her_overlay, born_overlay, *,
                            same_words):
    """Test's own decided outcome from `BASE_CAN_ENGAGE` and `OVERLAY_IS_LIVE`."""
    her_can_engage = (her_overlay is Overlay.NONE
                      and BASE_CAN_ENGAGE[her_base])
    if her_can_engage:
        return "her_held"
    her_live = OVERLAY_IS_LIVE[her_overlay]
    if not same_words:
        return "live_ridden" if her_live else "born"
    if her_live:
        return "folded"
    if born_overlay is not None and OVERLAY_IS_LIVE[born_overlay]:
        return "folded"
    return "born"


class SameWordsAfterReleaseNewEmergency(unittest.TestCase):
    """All issue #678 rules, races, bounds, isolation and the full
    `Base x Overlay` table, running doors and worker as `spine_app`."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": APP_DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = _client()
        cls.addClassCleanup(cls.client.close)
        # Owner connection for FIXTURE row setups and invariant reads.
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        # Application role connection (`spine_app`) for worker & drain.
        cls.app = psycopg.connect(APP_DSN, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
        who = cls.app.execute("SELECT current_user").fetchone()[0]
        if who != "spine_app":
            raise AssertionError("fixture: worker is not running as spine_app")
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-678-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        cls.signer = (
            worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})[0],)
        cls.client.post("/api/console/session/login",
                        json={"handle": SEAT, "password": PW})
        roster = cls.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_ONCALL})
        cls.client.cookies.clear()
        if roster.status_code != 200:
            raise AssertionError(f"fixture: roster route failed: {roster.text}")

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        self.wires = []

    # ── helpers ──────────────────────────────────────────────────────────
    def _rows(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    def _card(self, card_id):
        return tuple(self._rows(
            "SELECT overlay, base FROM spine.cards WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, card_id)[0])

    def _born_card(self, reply_or_pair):
        """Resolve the born emergency card_id from a JSON contest reply or
        `emergency_report` pair (which exposes only `report_id` and
        `render_token`)."""
        pair = (reply_or_pair.get("emergency_report", reply_or_pair)
                if "emergency_report" in reply_or_pair else reply_or_pair)
        self.assertEqual(sorted(pair), ["render_token", "report_id"])
        return str(self._rows(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND report_id = %s", db_util.TENANT, pair["report_id"])[0][0])

    def _signed_in(self, handle=SEAT, client=None):
        client = client or self.client
        res = client.post("/api/console/session/login",
                          json={"handle": handle, "password": PW})
        self.assertEqual(res.status_code, 200, res.text)
        return client

    def _seat(self, path, body, client=None, handle=SEAT):
        c = self._signed_in(handle, client)
        try:
            return c.post(path, json=body)
        finally:
            c.cookies.clear()

    def _get(self, path, handle=SEAT, client=None):
        c = self._signed_in(handle, client)
        try:
            got = c.get(path)
        finally:
            c.cookies.clear()
        self.assertEqual(got.status_code, 200, got.text)
        return got.json()

    def _report(self, words=None):
        tag = _tag()
        res = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": words or f"Cracked stairs near the fictional "
                                     f"{tag} doorway."})
        self.assertEqual(res.status_code, 200, res.text)
        self.assertEqual(res.json()["disposition"], "admitted")
        return res.json(), tag

    def _json_contest(self, receipt, words, client=None):
        return (client or self.client).post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})

    def _page_contest(self, receipt, words, client=None):
        return (client or self.client).post(
            f"/r/{receipt}", data={"why": words})

    def _confirm(self, report_id, render_token, client=None):
        return (client or self.client).post(
            f"/api/reports/{report_id}/deflection-rendered",
            json={"render_token": render_token})

    def _page_confirms(self, report, reply, client=None):
        if reply.get("emergency_redirect") is not True:
            return None
        pair = reply.get("emergency_report")
        if pair is not None:
            return self._confirm(pair["report_id"], pair["render_token"],
                                 client)
        if (reply.get("disposition") == "appealed"
                and reply.get("report_id") == report["report_id"]):
            return self._confirm(report["report_id"], report["render_token"],
                                 client)
        return None

    def _close(self, card_id, how="closed_not_campus"):
        if how == "closed_not_campus":
            r = self._seat(f"/api/console/cards/{card_id}/not-campus",
                           {"reason": "Fictional: outside campus."})
            self.assertEqual(r.status_code, 200, r.text)
        else:
            resolve, protect = {
                "closed_unverified": ("closed_unverified", "none"),
                "resolved": ("verified_resolved", "protect_complete"),
                "merged": ("none", "none")}[how]
            # FIXTURE: routes do not cheaply reach every terminal.
            self._rows("UPDATE spine.cards SET base = %s, resolve = %s, "
                       "protect = %s WHERE tenant_id = %s AND card_id = %s "
                       "RETURNING card_id",
                       how, resolve, protect, db_util.TENANT, card_id)

    def _reopen(self, card_id):
        return self._seat(f"/api/console/cards/{card_id}/reopen",
                          {"reason": "Fictional: reopened for test."})

    def _age(self, card_id):
        # FIXTURE: bypasses the provisional unrendered-card age wait.
        self._rows("UPDATE spine.cards SET created_at = now() - interval "
                   "'3 minutes' WHERE tenant_id = %s AND card_id = %s "
                   "RETURNING card_id", db_util.TENANT, card_id)

    def _release(self, card_id, handle=ONCALL):
        self._age(card_id)
        if self._card(card_id)[0] == "engaged":
            tried = self._seat(
                f"/api/console/cards/{card_id}/contact-attempted",
                {"reason": "Fictional: seat phoned member."},
                handle=handle)
            self.assertEqual(tried.status_code, 200, tried.text)
        confirmed = self._seat(
            f"/api/console/cards/{card_id}/handoff-confirmed",
            {"reason": "Fictional: member reached 911."},
            handle=handle)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(self._card(card_id)[0], "handoff_confirmed")

    def _burst_live(self, report_id, words):
        # FIXTURE: keeps the burst window live via DB row rather than clock.
        rows = self._rows(
            "UPDATE intake_meta.content_keys SET expires_at = now() + "
            "interval '1 hour' WHERE tenant_id = %s AND source_channel = %s "
            "AND content_key = %s RETURNING seen_count",
            db_util.TENANT, f"appeal:{report_id}", content_key(words))
        self.assertEqual(len(rows), 1, "fixture: missing content key")

    def _appeals(self, report_id):
        return [r[0] for r in self._rows(
            "SELECT appeal_id::text FROM spine.appeals WHERE tenant_id = %s "
            "AND concerns->>'report_id' = %s ORDER BY created_at, appeal_id",
            db_util.TENANT, report_id)]

    def _her_appeals(self, report_id):
        return [a for a in self._get("/api/console/appeals", ONCALL)["appeals"]
                if a.get("concerns", {}).get("report_id") == report_id]

    def _state(self, appeal_id):
        return self._rows(
            "SELECT state FROM spine.appeals WHERE tenant_id = %s "
            "AND appeal_id = %s", db_util.TENANT, appeal_id)[0][0]

    def _queue_cards(self, words):
        page = self._get("/api/console/queue")
        return [r["card_id"] for r in page["rows"]
                if r.get("content_text") == words]

    def _pages(self, card_id):
        return [r[0] for r in self._rows(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, card_id)]

    def _sent_for(self, card_id, wires=None):
        from packages.spine import page_delivery
        bodies = {page_delivery.PAGE_BODY.format(page_id=p)
                  for p in self._pages(card_id)}
        return [(ep, sent)
                for wire in (self.wires if wires is None else wires)
                for ep, sent, _ in wire.sent if sent in bodies]

    def _beat(self, wires=None):
        from packages.spine import worker
        from packages.spine.tests import test_page_delivery as pd
        [(now,)] = self._rows("SELECT clock_timestamp()")
        wire = pd.FakeWire()
        (self.wires if wires is None else wires).append(wire)
        out = worker.beat(self.app, tenant_id=db_util.TENANT, adapter=wire,
                          sign=self.signer[0], now=now, send_clock=now,
                          claimant="fictional-678")
        self.assertEqual(out["errors"], {}, out)
        return out

    def _sweep_to_idle(self, wires=None, *, max_beats=80):
        for _ in range(max_beats):
            out = self._beat(wires)
            h = out.get("emergency_handoff") or {}
            pd_out = out.get("page_delivery") or {}
            pages = (h.get("pages") or {}).get("sent", 0)
            discovered = h.get("discovered", 0)
            moved = (h.get("bound", 0)
                     + sum((h.get("manual") or {}).values()))
            pd_sent = pd_out.get("sent", 0) + pd_out.get("accepted", 0)
            if discovered == 0 and moved == 0 and pages == 0 and pd_sent == 0:
                return
        raise AssertionError("fixture: handoff sweep did not go idle")

    def _assert_born_links(self, born_card, report_id, appeal_id, words, *,
                           check_queue=True):
        [(received,)] = self._rows(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received' "
            "UNION ALL "
            "SELECT payload FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            db_util.TENANT, born_card, db_util.TENANT, born_card)
        self.assertEqual(received["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(received["provenance"]["contest"],
                         {"appeal_id": appeal_id, "report_id": report_id})
        [(concerns,)] = self._rows(
            "SELECT concerns FROM spine.appeals WHERE tenant_id = %s "
            "AND appeal_id = %s", db_util.TENANT, appeal_id)
        self.assertEqual(concerns["emergency"]["card_id"], born_card)
        self.assertEqual(concerns["description"], words)
        if check_queue:
            self.assertIn(born_card, self._queue_cards(words))
        else:
            qrows = self._rows(
                "SELECT card_id::text FROM console.queue WHERE card_id = %s",
                born_card)
            self.assertEqual(qrows, [(born_card,)])

    def _counts(self, tenant):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (tenant,))
            return c.execute(
                "SELECT (SELECT count(*) FROM spine.appeals WHERE "
                "tenant_id = %s), (SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s), (SELECT count(*) FROM "
                "intake_meta.content_keys WHERE tenant_id = %s), "
                "(SELECT count(*) FROM spine.cards WHERE tenant_id = %s)",
                (tenant, tenant, tenant, tenant)).fetchone()

    def _set_card_state(self, card_id, base, overlay):
        """FIXTURE: sets a card to any 0003-admitted (Base, Overlay) tuple."""
        prior = ("closed_not_campus"
                 if base is Base.REOPENED_FOR_CORRECTION else None)
        if base in (Base.RESOLVED_PENDING_PROOF, Base.RESOLVED):
            resolve, protect = "verified_resolved", "protect_complete"
        elif base is Base.CLOSED_UNVERIFIED:
            resolve, protect = "closed_unverified", "none"
        else:
            resolve, protect = "none", "none"
        self._rows(
            "UPDATE spine.cards SET base = %s, overlay = %s, resolve = %s, "
            "protect = %s, prior_terminal = %s WHERE tenant_id = %s "
            "AND card_id = %s RETURNING card_id",
            base.value, overlay.value, resolve, protect, prior,
            db_util.TENANT, card_id)
        self.assertEqual(self._card(card_id), (overlay.value, base.value))

    # ── tests ────────────────────────────────────────────────────────────
    def test_01_released_own_card_then_same_words_births_and_pages_once(self):
        """After her own hold is released, her same words inside the burst
        birth a new emergency card linked both ways and page once; further
        repeats fold into that new appeal until its born card is released."""
        report, tag = self._report()
        words = _alarm(tag)
        card, receipt = report["card_id"], report["receipt"]
        first = self._json_contest(receipt, words)
        self.assertEqual(first.status_code, 200, first.text)
        first_id = first.json()["appeal_id"]
        confirmed = self._page_confirms(report, first.json())
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self._age(card)
        self._sweep_to_idle()
        self.assertEqual(len(self._sent_for(card)), 1)
        self._release(card)

        self._burst_live(report["report_id"], words)
        second = self._json_contest(receipt, words)
        self.assertEqual(second.status_code, 200, second.text)
        s_json = second.json()
        self.assertTrue(s_json["emergency_redirect"])
        self.assertNotEqual(s_json["appeal_id"], first_id)
        pair = s_json["emergency_report"]
        self.assertIsNotNone(pair)
        born = self._born_card(pair)
        self.assertNotEqual(born, card)
        self.assertEqual(self._page_confirms(report, s_json).status_code, 200)
        self._assert_born_links(born, report["report_id"],
                                s_json["appeal_id"], words)

        # Further repeat in burst joins the new held born card, no 3rd card.
        self._burst_live(report["report_id"], words)
        fold = self._json_contest(receipt, words)
        self.assertEqual(fold.status_code, 200, fold.text)
        self.assertEqual(fold.json()["appeal_id"], s_json["appeal_id"])
        self.assertEqual(self._appeals(report["report_id"]),
                         [first_id, s_json["appeal_id"]])

        self._age(born)
        self._sweep_to_idle()
        self.assertEqual(len(self._sent_for(born)), 1)
        self.assertEqual(len(self._sent_for(card)), 1)

        # Second release -> third emergency, second born card.
        self._release(born)
        self._burst_live(report["report_id"], words)
        third = self._json_contest(receipt, words)
        self.assertEqual(third.status_code, 200, third.text)
        t_json = third.json()
        self.assertNotIn(t_json["appeal_id"],
                         [first_id, s_json["appeal_id"]])
        born2 = self._born_card(t_json)
        self.assertNotIn(born2, (card, born))
        self.assertEqual(self._page_confirms(report, t_json).status_code, 200)
        self._age(born2)
        self._sweep_to_idle()
        self.assertEqual(len(self._sent_for(born2)), 1)
        self.assertEqual(len(self._sent_for(born)), 1)

    def test_02_closed_card_released_born_card_births_second_born_card(self):
        """A closed card's born emergency card is released; her same words
        inside the burst birth a second emergency card and page it once."""
        report, tag = self._report()
        words = _alarm(tag)
        card, receipt = report["card_id"], report["receipt"]
        self._close(card, "closed_not_campus")
        first = self._json_contest(receipt, words).json()
        e1 = self._born_card(first)
        self.assertEqual(self._page_confirms(report, first).status_code, 200)
        self._age(e1)
        self._sweep_to_idle()
        self.assertEqual(len(self._sent_for(e1)), 1)

        self._release(e1)
        self._burst_live(report["report_id"], words)
        again = self._json_contest(receipt, words).json()
        self.assertNotEqual(again["appeal_id"], first["appeal_id"])
        e2 = self._born_card(again)
        self.assertNotIn(e2, (card, e1))
        self.assertEqual(self._page_confirms(report, again).status_code, 200)
        self._assert_born_links(e2, report["report_id"],
                                again["appeal_id"], words)
        self._age(e2)
        self._sweep_to_idle()
        self.assertEqual(len(self._sent_for(e2)), 1)
        self.assertEqual(len(self._sent_for(e1)), 1)

    def test_03_two_repeats_at_once_and_retry_after_lost_reply(self):
        """Two concurrent repeats after a release serialize to one born card
        and one page; a retry after a lost reply returns that same pair."""
        from packages.spine import appeal
        from packages.spine.api import receipt_door
        for kind in ("own", "born"):
            with self.subTest(kind=kind):
                report, tag = self._report()
                words = _alarm(tag)
                card, receipt = report["card_id"], report["receipt"]
                if kind == "born":
                    self._close(card, "closed_not_campus")
                    f = self._json_contest(receipt, words).json()
                    target = self._born_card(f)
                else:
                    f = self._json_contest(receipt, words).json()
                    target = card
                self._release(target)
                self._burst_live(report["report_id"], words)

                pause = _Pause(appeal._route)
                c1, c2 = _client(), _client()
                self.addCleanup(c1.close)
                self.addCleanup(c2.close)
                with mock.patch.object(appeal, "_route", pause):
                    t1, b1 = _run(lambda: self._page_contest(receipt, words, c1))
                    self.assertTrue(pause.entered.wait(BOUND),
                                    "fixture: repeat 1 did not enter _route")
                    t2, b2 = _run(lambda: self._page_contest(receipt, words, c2))
                    waited = _waiting_or_done(self.conn, t2)
                    self.assertTrue(waited, "concurrent repeat did not wait")
                    pause.go.set()
                    r1, r2 = _result(self, t1, b1), _result(self, t2, b2)
                for r in (r1, r2):
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(r.text,
                                     receipt_door.deflection_page(queued=False))
                appeals = self._appeals(report["report_id"])
                self.assertEqual(len(appeals), 2)
                born2 = self._rows(
                    "SELECT (concerns->'emergency'->>'card_id') FROM "
                    "spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
                    db_util.TENANT, appeals[1])[0][0]
                self.assertIsNotNone(born2)
                self.assertEqual(self._queue_cards(words), [born2]
                                 if kind == "own" else [target, born2])
                self._age(born2)
                self._sweep_to_idle()
                self.assertEqual(len(self._sent_for(born2)), 1)

        # Retry after a lost reply via JSON door: exact same pair, 1 page.
        report, tag = self._report()
        words = _alarm(tag)
        first = self._json_contest(report["receipt"], words).json()
        self._release(report["card_id"])
        self._burst_live(report["report_id"], words)
        lost = self._json_contest(report["receipt"], words)
        self.assertEqual(lost.status_code, 200, lost.text)
        retry = self._json_contest(report["receipt"], words)
        self.assertEqual(retry.status_code, 200, retry.text)
        self.assertEqual(retry.json()["appeal_id"], lost.json()["appeal_id"])
        self.assertEqual(self._born_card(retry.json()),
                         self._born_card(lost.json()))
        self.assertEqual(len(self._appeals(report["report_id"])), 2)
        born = self._born_card(retry.json())
        self.assertEqual(self._page_confirms(report, retry.json()).status_code,
                         200)
        self._age(born)
        self._sweep_to_idle()
        self.assertEqual(len(self._sent_for(born)), 1)

    def _fire_door(self, door, report, words, client):
        if door == "receipt":
            res = self._page_contest(report["receipt"], words, client)
            self.assertEqual(res.status_code, 200, res.text)
            return None
        if door == "json":
            res = self._json_contest(report["receipt"], words, client)
            self.assertEqual(res.status_code, 200, res.text)
            return res.json()
        # Drain door: execute via app role connection.
        with psycopg.connect(APP_DSN, autocommit=True) as dc:
            dc.execute("SELECT set_config('app.tenant_id', %s, false)",
                       (db_util.TENANT,))
            [out] = damper.drain_overflow(
                dc, tenant_id=db_util.TENANT, source_channel="member_web",
                limit=1)
            return out

    def _queue_one(self, report, words):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1}):
            q = self._json_contest(report["receipt"], words)
        self.assertEqual(q.status_code, 200, q.text)
        self.assertEqual(q.json()["disposition"], "queued")

    def test_04_repeat_vs_release_on_her_card_through_both_doors_and_drain(self):
        """Both orders of repeat vs release on her own card through receipt
        page, JSON door and drain."""
        from packages.spine import appeal
        from packages.spine.triage import release as triage_release
        non_wait_web = hasattr(appeal, "_fold_on_a_live_hold")

        for door in ("receipt", "json", "drain"):
            # Order A: release in flight, then repeat arrives.
            with self.subTest(order="release_first", door=door):
                report, tag = self._report()
                words = _alarm(tag)
                first = self._json_contest(report["receipt"], words).json()
                card = report["card_id"]
                self._age(card)
                self.assertEqual(self._seat(
                    f"/api/console/cards/{card}/contact-attempted",
                    {"reason": "Fictional: attempt."}, handle=ONCALL
                ).status_code, 200)
                if door == "drain":
                    self._queue_one(report, words)
                self._burst_live(report["report_id"], words)
                hc = _client()
                self.addCleanup(hc.close)
                seat_conn = psycopg.connect(db_util.DSN, autocommit=True)
                self.addCleanup(seat_conn.close)
                seat_conn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (db_util.TENANT,))
                with seat_conn.transaction():
                    triage_release.confirm_handoff(
                        seat_conn, tenant_id=db_util.TENANT, card_id=card,
                        actor_ref=ONCALL, reason="Fictional: releasing.")
                    t, box = _run(
                        lambda d=door, r=report, w=words, c=hc:
                        self._fire_door(d, r, w, c))
                    waited = _waiting_or_done(self.conn, t)
                    if door in ("receipt", "json") and non_wait_web:
                        self.assertFalse(waited)
                        pre_reply = _result(self, t, box)
                        if door == "json":
                            self.assertEqual(pre_reply["appeal_id"],
                                             first["appeal_id"])
                    else:
                        self.assertTrue(waited)
                out = _result(self, t, box) if not (
                    door in ("receipt", "json") and non_wait_web) else pre_reply
                if not (door in ("receipt", "json") and non_wait_web):
                    appeals = self._appeals(report["report_id"])
                    self.assertEqual(len(appeals), 2)
                    if out is not None:
                        self.assertIsNotNone(out.get("emergency")
                                             or out.get("emergency_report"))

            # Order B: repeat reads first (`_recorded_appeal_hit` paused),
            # then release arrives.
            with self.subTest(order="repeat_first", door=door):
                report, tag = self._report()
                words = _alarm(tag)
                first = self._json_contest(report["receipt"], words).json()
                card = report["card_id"]
                self._age(card)
                self.assertEqual(self._seat(
                    f"/api/console/cards/{card}/contact-attempted",
                    {"reason": "Fictional: attempt."}, handle=ONCALL
                ).status_code, 200)
                if door == "drain":
                    self._queue_one(report, words)
                self._burst_live(report["report_id"], words)
                pause = _Pause(appeal._recorded_appeal_hit)
                hc, sc = _client(), _client()
                self.addCleanup(hc.close)
                self.addCleanup(sc.close)
                with mock.patch.object(appeal, "_recorded_appeal_hit", pause):
                    t_rep, b_rep = _run(
                        lambda d=door, r=report, w=words, c=hc:
                        self._fire_door(d, r, w, c))
                    self.assertTrue(pause.entered.wait(BOUND),
                                    "fixture: repeat did not reach _recorded_appeal_hit")
                    try:
                        t_rel, b_rel = _run(lambda card=card, sc=sc: self._seat(
                            f"/api/console/cards/{card}/handoff-confirmed",
                            {"reason": "Fictional: confirmed."},
                            client=sc, handle=ONCALL))
                        rel_waited = _waiting_or_done(self.conn, t_rel)
                        if not non_wait_web or door == "drain":
                            self.assertTrue(rel_waited)
                    finally:
                        pause.go.set()
                    rep_out = _result(self, t_rep, b_rep)
                    rel_res = _result(self, t_rel, b_rel)
                self.assertEqual(rel_res.status_code, 200, rel_res.text)
                self.assertEqual(self._appeals(report["report_id"]),
                                 [first["appeal_id"]])
                if rep_out is not None:
                    self.assertEqual(rep_out["appeal_id"], first["appeal_id"])
                # Subsequent repeat after committed release births a born card.
                self._burst_live(report["report_id"], words)
                nxt = self._json_contest(report["receipt"], words).json()
                self.assertNotEqual(nxt["appeal_id"], first["appeal_id"])
                self.assertIsNotNone(nxt["emergency_report"])

    def test_05_repeat_vs_release_on_born_card_through_both_doors_and_drain(self):
        """Both orders of repeat vs release on a born card across receipt
        page, JSON door and drain: neither card nor release waits, fold
        before commit folds without post-hit card re-read, repeat after commit
        births a new born card."""
        from packages.spine import appeal
        from packages.spine.triage import release as triage_release

        for door in ("receipt", "json", "drain"):
            # Order A: born card's release held open in flight -> repeat.
            with self.subTest(order="release_first", door=door):
                report, tag = self._report()
                words = _alarm(tag)
                self._close(report["card_id"], "closed_not_campus")
                first = self._json_contest(report["receipt"], words).json()
                born1 = self._born_card(first)
                self._age(born1)
                self.assertEqual(self._seat(
                    f"/api/console/cards/{born1}/contact-attempted",
                    {"reason": "Fictional: attempt."}, handle=ONCALL
                ).status_code, 200)
                if door == "drain":
                    self._queue_one(report, words)
                self._burst_live(report["report_id"], words)

                hc = _client()
                self.addCleanup(hc.close)
                seat_conn = psycopg.connect(db_util.DSN, autocommit=True)
                self.addCleanup(seat_conn.close)
                seat_conn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (db_util.TENANT,))
                if door == "receipt":
                    from packages.spine.api import app as api_app
                    seal_pause = _Pause(api_app._seal_deflection)
                    with mock.patch.object(api_app, "_seal_deflection",
                                           seal_pause),                             self.assertLogs("packages.spine.api.app",
                                            "ERROR") as logs:
                        with seat_conn.transaction():
                            triage_release.confirm_handoff(
                                seat_conn, tenant_id=db_util.TENANT,
                                card_id=born1, actor_ref=ONCALL,
                                reason="Fictional: releasing born.")
                            t, box = _run(
                                lambda r=report, w=words, c=hc:
                                self._fire_door("receipt", r, w, c))
                            try:
                                # submit_appeal/fold must reach _seal_deflection
                                # without waiting on born1's row lock.
                                self.assertTrue(
                                    seal_pause.entered.wait(BOUND),
                                    "repeat fold waited on born card's release")
                                self.assertEqual(
                                    self._appeals(report["report_id"]),
                                    [first["appeal_id"]])
                                # Once released, _seal_deflection locks FOR
                                # UPDATE on born1 and waits behind confirm.
                                seal_pause.go.set()
                                self.assertTrue(
                                    _waiting_or_done(self.conn, t),
                                    "_seal_deflection did not lock born1")
                            finally:
                                seal_pause.go.set()
                        _result(self, t, box)
                        self.assertEqual(len(logs.output), 1)
                        self.assertIn(born1, logs.output[0])
                        self.assertEqual(self._appeals(report["report_id"]),
                                         [first["appeal_id"]])
                else:
                    with seat_conn.transaction():
                        triage_release.confirm_handoff(
                            seat_conn, tenant_id=db_util.TENANT, card_id=born1,
                            actor_ref=ONCALL, reason="Fictional: releasing born.")
                        t, box = _run(
                            lambda d=door, r=report, w=words, c=hc:
                            self._fire_door(d, r, w, c))
                        waited = _waiting_or_done(self.conn, t)
                        self.assertFalse(
                            waited, "repeat waited on born card's release")
                        # Reply finishes while release is still open in flight.
                        out = _result(self, t, box)
                        self.assertEqual(self._appeals(report["report_id"]),
                                         [first["appeal_id"]])
                        self.assertEqual(out["appeal_id"], first["appeal_id"])
                # Release committed: next repeat births a new born card.
                self._burst_live(report["report_id"], words)
                after = self._json_contest(report["receipt"], words).json()
                self.assertNotEqual(after["appeal_id"], first["appeal_id"])
                self.assertNotEqual(self._born_card(after),
                                    born1)

            # Order B: repeat reads first (`_recorded_appeal_hit` paused),
            # born release commits during pause; no re-read after hit check.
            with self.subTest(order="repeat_first", door=door):
                report, tag = self._report()
                words = _alarm(tag)
                self._close(report["card_id"], "closed_not_campus")
                first = self._json_contest(report["receipt"], words).json()
                born1 = self._born_card(first)
                self._age(born1)
                self.assertEqual(self._seat(
                    f"/api/console/cards/{born1}/contact-attempted",
                    {"reason": "Fictional: attempt."}, handle=ONCALL
                ).status_code, 200)
                if door == "drain":
                    self._queue_one(report, words)
                self._burst_live(report["report_id"], words)
                pause = _Pause(appeal._recorded_appeal_hit)
                hc = _client()
                self.addCleanup(hc.close)
                with mock.patch.object(appeal, "_recorded_appeal_hit", pause):
                    t_rep, b_rep = _run(
                        lambda d=door, r=report, w=words, c=hc:
                        self._fire_door(d, r, w, c))
                    self.assertTrue(pause.entered.wait(BOUND),
                                    "fixture: repeat did not enter hit check")
                    try:
                        rel = self._seat(
                            f"/api/console/cards/{born1}/handoff-confirmed",
                            {"reason": "Fictional: confirmed born."},
                            handle=ONCALL)
                        self.assertEqual(rel.status_code, 200, rel.text)
                        self.assertEqual(self._card(born1)[0],
                                         "handoff_confirmed")
                    finally:
                        pause.go.set()
                    out = _result(self, t_rep, b_rep)
                self.assertEqual(self._appeals(report["report_id"]),
                                 [first["appeal_id"]])
                if out is not None:
                    self.assertEqual(out["appeal_id"], first["appeal_id"])
                # Next repeat after committed release births a second born card.
                self._burst_live(report["report_id"], words)
                after = self._json_contest(report["receipt"], words).json()
                self.assertNotEqual(after["appeal_id"], first["appeal_id"])
                self.assertNotEqual(self._born_card(after),
                                    born1)

    def test_06_three_queued_repeats_drained_in_one_transaction_after_release(self):
        """Three queued same-words repeats drained in one transaction after a
        release birth one emergency card, fold the rest, and page once."""
        for target_kind in ("own", "closed_born"):
            with self.subTest(target=target_kind):
                report, tag = self._report()
                words = _alarm(tag)
                if target_kind == "closed_born":
                    self._close(report["card_id"], "closed_not_campus")
                first = self._json_contest(report["receipt"], words).json()
                rel_card = (self._born_card(first)
                            if target_kind == "closed_born"
                            else report["card_id"])
                self._release(rel_card)
                self._burst_live(report["report_id"], words)

                with mock.patch.dict(damper.ADMISSION,
                                     {"unverified_per_window": 1}):
                    for _ in range(3):
                        q = self._json_contest(report["receipt"], words)
                        self.assertEqual(q.status_code, 200, q.text)
                        self.assertEqual(q.json()["disposition"], "queued")

                with self.app.transaction():
                    drained = damper.drain_overflow(
                        self.app, tenant_id=db_util.TENANT,
                        source_channel="member_web", limit=3)
                self.assertEqual(len(drained), 3)
                new_aid = drained[0]["appeal_id"]
                self.assertNotEqual(new_aid, first["appeal_id"])
                self.assertFalse(drained[0]["collapsed"])
                born = drained[0]["emergency"]["card_id"]
                self.assertEqual(
                    [(d["appeal_id"], d["collapsed"],
                      d["emergency"]["card_id"]) for d in drained[1:]],
                    [(new_aid, True, born), (new_aid, True, born)])
                self.assertEqual(self._appeals(report["report_id"]),
                                 [first["appeal_id"], new_aid])
                self._age(born)
                self._sweep_to_idle()
                self.assertEqual(len(self._sent_for(born)), 1)

    def test_07_two_holds_state_S_and_D4_shape_and_flips(self):
        """Decision 4 Option A: State S (her card live under other words while
        these words' born card was released) folds into her earlier act; D4's
        shape passes over her released own card to her still-held born card,
        and releasing that born card plus flipping closed/reopened yields one
        new born card."""
        from packages.spine import appeal
        # ── State S ──────────────────────────────────────────────────────
        report, tag = self._report()
        words_a = _alarm(tag, "smoke")
        words_b = _alarm(tag, "fire")
        card, receipt = report["card_id"], report["receipt"]
        self._close(card, "closed_not_campus")
        a_a = self._json_contest(receipt, words_a).json()
        e1 = self._born_card(a_a)
        self.assertEqual(self._reopen(card).status_code, 200)
        a_b = self._json_contest(receipt, words_b).json()
        self.assertEqual(self._card(card), ("engaged", "reopened_for_correction"))
        self._release(e1)
        self._burst_live(report["report_id"], words_a)

        holder = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)",
                       (db_util.TENANT,))
        hc = _client()
        self.addCleanup(hc.close)
        has_unlocked_fold = hasattr(appeal, "_fold_on_a_live_hold")
        with holder.transaction():
            holder.execute(
                "SELECT card_id FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR UPDATE", (db_util.TENANT, card))
            t, box = _run(lambda: self._json_contest(receipt, words_a, hc))
            waited = _waiting_or_done(self.conn, t)
            if has_unlocked_fold:
                self.assertFalse(waited, "State S waited on her card's row")
                rep = _result(self, t, box)
            else:
                self.assertTrue(waited)
        if not has_unlocked_fold:
            rep = _result(self, t, box)
        self.assertEqual(rep.status_code, 200, rep.text)
        self.assertEqual(rep.json()["appeal_id"], a_a["appeal_id"],
                         "State S did not fold into her earlier act")
        self.assertEqual(self._appeals(report["report_id"]),
                         [a_a["appeal_id"], a_b["appeal_id"]])

        # ── D4's shape + D4's flips ──────────────────────────────────────
        report2, tag2 = self._report()
        words2 = _alarm(tag2)
        c2, r2 = report2["card_id"], report2["receipt"]
        self._close(c2, "closed_not_campus")
        first = self._json_contest(r2, words2).json()
        e_d4 = self._born_card(first)
        self.assertEqual(self._reopen(c2).status_code, 200)
        own = self._json_contest(r2, words2).json()
        self.assertNotEqual(own["appeal_id"], first["appeal_id"])
        self._release(c2)

        # Passes over `own` (released) and folds into `first` (E_d4 still held).
        self._burst_live(report2["report_id"], words2)
        mid = self._json_contest(r2, words2).json()
        self.assertEqual(mid["appeal_id"], first["appeal_id"])
        self.assertEqual(self._appeals(report2["report_id"]),
                         [first["appeal_id"], own["appeal_id"]])

        # Now release E_d4 too -> same words birth E_next, then flips fold.
        self._release(e_d4)
        self._burst_live(report2["report_id"], words2)
        born_resp = self._json_contest(r2, words2).json()
        self.assertNotIn(born_resp["appeal_id"],
                         [first["appeal_id"], own["appeal_id"]])
        e_next = self._born_card(born_resp)
        self._age(e_next)
        self._sweep_to_idle()
        self.assertEqual(len(self._sent_for(e_next)), 1)

        all_three = [first["appeal_id"], own["appeal_id"],
                     born_resp["appeal_id"]]
        for _ in range(3):
            # FIXTURE: reterminalize requires authority; row write flips back.
            self._rows("UPDATE spine.cards SET base = prior_terminal, "
                       "prior_terminal = NULL WHERE tenant_id = %s AND "
                       "card_id = %s RETURNING card_id", db_util.TENANT, c2)
            self._burst_live(report2["report_id"], words2)
            self.assertEqual(self._json_contest(r2, words2).json()["appeal_id"],
                             born_resp["appeal_id"])
            self.assertEqual(self._reopen(c2).status_code, 200)
            self._burst_live(report2["report_id"], words2)
            self.assertEqual(self._json_contest(r2, words2).json()["appeal_id"],
                             born_resp["appeal_id"])
        self.assertEqual(self._appeals(report2["report_id"]), all_three)

    def test_08_refused_seal_answered_appeal_calm_new_words_bad_receipt_other_campus_burst_expiry(self):
        """Refused seal on born card, answered appeal passed over, calm words,
        new words, expired burst, and bad receipt / other campus isolation."""
        from packages.spine.api import app as api_app
        from packages.spine.api import receipt_door
        # 1. Refused seal when born card releases before _seal_deflection.
        report, tag = self._report()
        words = _alarm(tag)
        self._json_contest(report["receipt"], words)
        self._release(report["card_id"])
        self._burst_live(report["report_id"], words)
        pause = _Pause(api_app._seal_deflection)
        tc = _client()
        self.addCleanup(tc.close)
        with mock.patch("packages.spine.api.app._seal_deflection", pause):
            t, box = _run(lambda: self._page_contest(report["receipt"], words, tc))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: did not hit _seal_deflection")
            try:
                born = [r["card_id"] for r in self._get("/api/console/queue")["rows"]
                        if r.get("content_text") == words][0]
                self._release(born)
                with self.assertLogs("packages.spine.api.app", "ERROR") as logs:
                    pause.go.set()
                    res = _result(self, t, box)
            finally:
                pause.go.set()
        self.assertEqual(res.text, receipt_door.deflection_page(queued=False))
        [line] = logs.output
        self.assertIn(born, line)
        self.assertIn("409", line)
        self.assertNotIn(words, line)
        self.assertNotIn(report["receipt"], line)

        # 2. Appeal a seat answered is passed over even if its born card is held.
        report2, tag2 = self._report()
        words2 = _alarm(tag2)
        self._json_contest(report2["receipt"], words2)
        self._release(report2["card_id"])
        self._burst_live(report2["report_id"], words2)
        rep2 = self._json_contest(report2["receipt"], words2).json()
        a2 = rep2["appeal_id"]
        e_a2 = self._born_card(rep2)
        [a2_row] = [a for a in self._her_appeals(report2["report_id"])
                    if a["appeal_id"] == a2]
        ans = self._seat(
            f"/api/console/appeals/{a2}/answer",
            {"outcome": "covered", "reason": "Fictional: answered."},
            handle=a2_row["held_by"])
        self.assertEqual(ans.status_code, 200, ans.text)
        self.assertEqual(self._card(e_a2)[0], "engaged")
        self._burst_live(report2["report_id"], words2)
        rep3 = self._json_contest(report2["receipt"], words2).json()
        self.assertNotEqual(rep3["appeal_id"], a2)
        self.assertNotEqual(self._born_card(rep3), e_a2)

        # 3. Calm words after release never engage or birth anything.
        calm = _calm(tag2)
        before_q = len(self._get("/api/console/queue")["rows"])
        c_res = self._json_contest(report2["receipt"], calm)
        self.assertEqual(c_res.status_code, 200, c_res.text)
        self.assertFalse(c_res.json()["emergency_redirect"])
        self.assertIsNone(c_res.json().get("emergency_report"))
        self.assertEqual(len(self._get("/api/console/queue")["rows"]),
                         before_q)

        # 4. New words inside the burst birth their own card.
        new_alarm = _alarm(tag2, "fire")
        n_res = self._json_contest(report2["receipt"], new_alarm).json()
        e_a3 = self._born_card(rep3)
        self.assertNotIn(self._born_card(n_res),
                         (report2["card_id"], e_a2, e_a3))

        # 5. Burst expired -> starts fresh burst count, births new card.
        self._release(e_a3)
        self._rows(
            "UPDATE intake_meta.content_keys SET expires_at = now() - "
            "interval '1 minute' WHERE tenant_id = %s AND source_channel = %s "
            "AND content_key = %s RETURNING seen_count",
            db_util.TENANT, f"appeal:{report2['report_id']}",
            content_key(words2))
        after_exp = self._json_contest(report2["receipt"], words2).json()
        self.assertNotEqual(after_exp["appeal_id"], rep3["appeal_id"])
        self.assertNotEqual(self._born_card(after_exp), e_a3)

        # 6. Bad receipt & other campus isolation: nothing written or read.
        self._rows(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional 678 Other Campus', true) "
            "ON CONFLICT DO NOTHING RETURNING tenant_id", OTHER, OTHER_SLUG)
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": OTHER}):
            theirs, otag = self._report()
            o_words = _alarm(otag)
            self._json_contest(theirs["receipt"], o_words)
        before = (self._counts(db_util.TENANT), self._counts(OTHER))
        bad = self._json_contest("A" * 43, words2)
        self.assertEqual(bad.status_code, 404, bad.text)
        cross = self._json_contest(theirs["receipt"], o_words)
        self.assertEqual(cross.status_code, 404, cross.text)
        self.assertEqual((self._counts(db_util.TENANT), self._counts(OTHER)),
                         before)

    def test_09_base_x_overlay_table(self):
        """Every 0003-admitted (Base, Overlay) pair on her card crossed with
        (None, *Overlay) on the act's born emergency card, testing both new
        words and same words inside the burst."""
        self.assertEqual(set(BASE_CAN_ENGAGE), set(Base))
        self.assertEqual(set(OVERLAY_IS_LIVE), set(Overlay))

        # First witness that 0003 itself rejects TERMINALS x LIVE pairs.
        probe, _ = self._report()
        for t_base in sorted(TERMINALS, key=lambda b: b.value):
            for live_ov in (Overlay.ENGAGED, Overlay.CONTACT_ATTEMPTED):
                with self.subTest(rejected=(t_base.value, live_ov.value)):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        self._rows(
                            "UPDATE spine.cards SET base = %s, overlay = %s "
                            "WHERE tenant_id = %s AND card_id = %s",
                            t_base.value, live_ov.value,
                            db_util.TENANT, probe["card_id"])

        her_states = [
            (base, overlay)
            for base in Base
            for overlay in Overlay
            if not (base in TERMINALS
                    and overlay in (Overlay.ENGAGED, Overlay.CONTACT_ATTEMPTED))
        ]
        self.assertEqual(len(her_states), len(Base) * len(Overlay) - 8)
        born_states = [None, *list(Overlay)]

        trials = []
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 5000}):
            for base, overlay in her_states:
                for born_ov in born_states:
                    for same in (False, True):
                        report, tag = self._report()
                        same_w = _alarm(tag, "smoke")
                        test_w = same_w if same else _alarm(tag, "fire")
                        cid = report["card_id"]
                        rec = report["receipt"]
                        if born_ov is not None:
                            self._close(cid, "closed_not_campus")
                        first = self._json_contest(rec, same_w).json()
                        first_id = first["appeal_id"]
                        e1 = (self._born_card(first)
                              if born_ov is not None else None)
                        if e1 is not None and born_ov is not Overlay.ENGAGED:
                            if born_ov is Overlay.CONTACT_ATTEMPTED:
                                self._age(e1)
                                self.assertEqual(self._seat(
                                    f"/api/console/cards/{e1}/contact-attempted",
                                    {"reason": "Fictional: attempt."},
                                    handle=ONCALL).status_code, 200)
                            elif born_ov is Overlay.HANDOFF_CONFIRMED:
                                self._release(e1)
                            else:
                                # FIXTURE: Overlay.NONE on a born card.
                                self._set_card_state(e1, Base.RECEIVED,
                                                     Overlay.NONE)
                        # Put her card in the row's (Base, Overlay) tuple.
                        self._set_card_state(cid, base, overlay)
                        self._burst_live(report["report_id"], same_w)
                        trials.append({
                            "base": base, "overlay": overlay,
                            "born_ov": born_ov, "same": same,
                            "report": report, "first_id": first_id,
                            "e1": e1, "test_w": test_w,
                            "expected": _expected_table_outcome(
                                base, overlay, born_ov, same_words=same),
                        })

            # Age & sweep all pre-existing held cards first, so post-sweep
            # measures ONLY new pages caused by the test alarm.
            for tr in trials:
                if tr["overlay"] in (Overlay.ENGAGED, Overlay.CONTACT_ATTEMPTED):
                    self._age(tr["report"]["card_id"])
                if tr["e1"] is not None and tr["born_ov"] in (
                        Overlay.ENGAGED, Overlay.CONTACT_ATTEMPTED):
                    self._age(tr["e1"])
            pre_wires = []
            self._sweep_to_idle(pre_wires, max_beats=60)

            # Drive new_words and same_words across every row.
            for tr in trials:
                report = tr["report"]
                cid = report["card_id"]
                reply = self._page_contest(report["receipt"], tr["test_w"])
                self.assertEqual(reply.status_code, 200, reply.text)
                appeals = self._appeals(report["report_id"])
                exp = tr["expected"]
                if exp == "her_held":
                    self.assertEqual(len(appeals), 2)
                    self.assertEqual(self._card(cid)[0], "contact_attempted")
                    tr["new_card"] = None
                elif exp == "live_ridden":
                    self.assertEqual(len(appeals), 2)
                    tr["new_card"] = None
                elif exp == "folded":
                    self.assertEqual(appeals, [tr["first_id"]])
                    tr["new_card"] = None
                else:
                    self.assertEqual(exp, "born")
                    self.assertEqual(len(appeals), 2)
                    [(born2,)] = self._rows(
                        "SELECT concerns->'emergency'->>'card_id' FROM "
                        "spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
                        db_util.TENANT, appeals[1])
                    self.assertIsNotNone(born2)
                    self.assertNotIn(born2, (cid, tr["e1"]))
                    self._assert_born_links(born2, report["report_id"],
                                            appeals[1], tr["test_w"],
                                            check_queue=False)
                    self._age(born2)
                    tr["new_card"] = born2

            post_wires = []
            self._sweep_to_idle(post_wires, max_beats=60)

            for tr in trials:
                cid = tr["report"]["card_id"]
                exp = tr["expected"]
                with self.subTest(base=tr["base"].value,
                                  overlay=tr["overlay"].value,
                                  born_overlay=(tr["born_ov"].value
                                                if tr["born_ov"] else None),
                                  same_words=tr["same"]):
                    if exp == "her_held":
                        self.assertEqual(len(self._sent_for(cid, post_wires)),
                                         1)
                    elif exp == "born":
                        self.assertEqual(
                            len(self._sent_for(tr["new_card"], post_wires)), 1)
                        self.assertEqual(self._sent_for(cid, post_wires), [])
                    else:
                        self.assertEqual(self._sent_for(cid, post_wires), [])
                        if tr["e1"] is not None:
                            self.assertEqual(
                                self._sent_for(tr["e1"], post_wires), [])


    def test_10_d2_option_b_post_burst_bind_while_live_and_birth_after_release(self):
        """S3-B2-4 (D2 Option B): while an earlier matching appeal's born
        emergency card is still live (`engaged` or `contact_attempted`),
        identical words fold into it at any interval (past both the 60s
        content burst and the 24h `APPEAL_BURST` window) with no second born
        card and no second page; once released, same words birth a new card."""
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 5000}):
            report, tag = self._report()
            words = _alarm(tag)
            card, receipt = report["card_id"], report["receipt"]
            self.assertEqual(self._json_contest(receipt, words).status_code,
                             200)
            self._release(card)

            self._burst_live(report["report_id"], words)
            a1 = self._json_contest(receipt, words).json()
            born1 = self._born_card(a1)
            self.assertEqual(self._card(born1)[0], "engaged")

            # 1. 60s content burst expires while born1 is `engaged`: folds.
            self._rows(
                "UPDATE intake_meta.content_keys SET expires_at = now() - "
                "interval '1 minute' WHERE tenant_id = %s "
                "AND source_channel = %s AND content_key = %s "
                "RETURNING seen_count",
                db_util.TENANT, f"appeal:{report['report_id']}",
                content_key(words))
            r_after_60s = self._json_contest(receipt, words).json()
            self.assertEqual(r_after_60s["appeal_id"], a1["appeal_id"])
            self.assertEqual(r_after_60s["emergency_report"]["report_id"],
                             a1["emergency_report"]["report_id"])
            self.assertEqual(self._born_card(r_after_60s), born1)

            # 2. Confirm render (`contact_attempted`), expire 60s burst AND let
            # the DB clock pass a 1s `APPEAL_BURST` window (never rewriting
            # `spine.appeals.created_at`, E5.3 floor 3): still folds while live.
            from packages.spine import appeal
            self.assertEqual(self._page_confirms(report, a1).status_code, 200)
            self.assertEqual(self._card(born1)[0], "contact_attempted")
            self._rows(
                "UPDATE intake_meta.content_keys SET expires_at = now() - "
                "interval '1 minute' WHERE tenant_id = %s "
                "AND source_channel = %s AND content_key = %s "
                "RETURNING seen_count",
                db_util.TENANT, f"appeal:{report['report_id']}",
                content_key(words))
            with mock.patch.dict(appeal.APPEAL_BURST, {"window_seconds": 1}):
                deadline = time.monotonic() + BOUND
                while time.monotonic() < deadline:
                    [(young,)] = self._rows(
                        "SELECT count(*) FROM spine.appeals "
                        "WHERE tenant_id = %s AND appeal_id = %s "
                        "AND created_at > clock_timestamp() - "
                        "make_interval(secs => %s)",
                        db_util.TENANT, a1["appeal_id"], 1)
                    if young == 0:
                        break
                    time.sleep(0.05)
                else:
                    raise AssertionError(
                        "fixture: database clock never passed 1s")
                r_after_24h = self._json_contest(receipt, words).json()
            self.assertEqual(r_after_24h["appeal_id"], a1["appeal_id"])
            self.assertEqual(r_after_24h["emergency_report"]["report_id"],
                             a1["emergency_report"]["report_id"])
            self.assertEqual(self._born_card(r_after_24h), born1)
            self._age(born1)
            self._sweep_to_idle()
            self.assertEqual(len(self._sent_for(born1)), 1)

            # 3. Release born1 and expire burst again -> births new born card.
            self._release(born1)
            self._rows(
                "UPDATE intake_meta.content_keys SET expires_at = now() - "
                "interval '1 minute' WHERE tenant_id = %s "
                "AND source_channel = %s AND content_key = %s "
                "RETURNING seen_count",
                db_util.TENANT, f"appeal:{report['report_id']}",
                content_key(words))
            a2 = self._json_contest(receipt, words).json()
            self.assertNotEqual(a2["appeal_id"], a1["appeal_id"])
            born2 = self._born_card(a2)
            self.assertNotIn(born2, (card, born1))
            self._assert_born_links(born2, report["report_id"],
                                    a2["appeal_id"], words, check_queue=False)
            self._age(born2)
            self._sweep_to_idle()
            self.assertEqual(len(self._sent_for(born2)), 1)


    def test_11_state_s_both_doors_seal_her_live_report_card_without_409(self):
        """State S regression: when her own card `C1` holds her (`engaged` or
        `contact_attempted`) and her earlier same-words appeal's born card `e1`
        was already released (`handoff_confirmed`), repeating `words_a` across
        both web doors returns `emergency_report is None`, confirms 200 on her
        report's card (`C1`), and emits zero 409 / ERROR seal logs on `e1`."""
        from packages.spine.api import receipt_door
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 5000}):
            for door in ("json", "receipt"):
                for c1_overlay in ("engaged", "contact_attempted"):
                    with self.subTest(door=door, c1_overlay=c1_overlay):
                        report, tag = self._report()
                        words_a = _alarm(tag, "smoke")
                        words_b = _alarm(tag, "fire")
                        card, receipt = report["card_id"], report["receipt"]
                        self._close(card, "closed_not_campus")
                        a_a = self._json_contest(receipt, words_a).json()
                        e1 = self._born_card(a_a)
                        self.assertEqual(self._reopen(card).status_code, 200)
                        a_b = self._json_contest(receipt, words_b).json()
                        self.assertEqual(self._card(card),
                                         ("engaged", "reopened_for_correction"))
                        if c1_overlay == "contact_attempted":
                            c0 = self._confirm(report["report_id"],
                                               report["render_token"])
                            self.assertEqual(c0.status_code, 200, c0.text)
                        self._release(e1)
                        self.assertEqual(self._card(card)[0], c1_overlay)
                        self.assertEqual(self._card(e1)[0],
                                         "handoff_confirmed")

                        if door == "json":
                            rep = self._json_contest(receipt, words_a)
                            self.assertEqual(rep.status_code, 200, rep.text)
                            body = rep.json()
                            self.assertEqual(body["appeal_id"],
                                             a_a["appeal_id"])
                            self.assertIsNone(body.get("emergency_report"))
                            conf = self._confirm(report["report_id"],
                                                 report["render_token"])
                            self.assertEqual(conf.status_code, 200, conf.text)
                            self.assertEqual(
                                conf.json()["already_sealed"],
                                c1_overlay == "contact_attempted")
                            self.assertEqual(self._card(card)[0],
                                             "contact_attempted")
                        else:
                            with self.assertNoLogs("packages.spine.api.app",
                                                   "ERROR"):
                                page = self._page_contest(receipt, words_a)
                            self.assertEqual(page.status_code, 200, page.text)
                            self.assertEqual(
                                page.text,
                                receipt_door.deflection_page(queued=False))
                            self.assertEqual(
                                self._appeals(report["report_id"]),
                                [a_a["appeal_id"], a_b["appeal_id"]])
                            self.assertEqual(self._card(card)[0],
                                             "contact_attempted")


class ReceivingSideAfterReleaseAsSpineApp(unittest.TestCase):
    """End-to-end receiving side as `spine_app` (steps 1-7)."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": APP_DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = _client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        cls.app = psycopg.connect(APP_DSN, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
        who = cls.app.execute("SELECT current_user").fetchone()[0]
        if who != "spine_app":
            raise AssertionError("fixture: worker is not running as spine_app")

    _rows = SameWordsAfterReleaseNewEmergency._rows
    _card = SameWordsAfterReleaseNewEmergency._card
    _born_card = SameWordsAfterReleaseNewEmergency._born_card
    _signed_in = SameWordsAfterReleaseNewEmergency._signed_in
    _seat = SameWordsAfterReleaseNewEmergency._seat
    _get = SameWordsAfterReleaseNewEmergency._get
    _age = SameWordsAfterReleaseNewEmergency._age
    _burst_live = SameWordsAfterReleaseNewEmergency._burst_live

    def _authority(self):
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-678-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        return sign, os.path.join(tsa, "ca.crt")

    def _beat(self, sign, wires):
        from packages.spine import worker
        from packages.spine.tests import test_page_delivery as pd
        [(now,)] = self._rows("SELECT clock_timestamp()")
        wire = pd.FakeWire()
        wires.append(wire)
        out = worker.beat(self.app, tenant_id=db_util.TENANT, adapter=wire,
                          sign=sign, now=now, send_clock=now,
                          claimant="fictional-678-e2e")
        self.assertEqual(out["errors"], {}, out)
        return out

    def _verify_export(self, card_id, ca_path):
        from packages.spine.tests.test_third_party_verifier import VERIFIER
        head_seq, head_hash = self._rows(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", db_util.TENANT)[0]
        served = self._get(f"/api/console/cards/{card_id}/export")
        work = tempfile.mkdtemp(prefix="libration-678-proof-")
        self.addCleanup(shutil.rmtree, work, True)
        path = os.path.join(work, "proof.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(served, f)
        res = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue(res.stdout.startswith("GREEN:"), res.stdout)
        return sorted(served["events"], key=lambda e: e["seq"])

    def test_receiving_side_same_words_after_release_new_emergency(self):
        """Steps 1-7 as `spine_app`: roster -> report -> JSON alarm + confirm
        -> beat pages first episode -> seat release -> same words in burst
        births & confirms -> beats page born card once, next beat none,
        first episode & page unchanged -> both exports GREEN."""
        from packages.spine import page_delivery
        sign, ca_path = self._authority()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

        # 1. Roster.
        self._signed_in(SEAT)
        roster = self.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_ONCALL})
        self.client.cookies.clear()
        self.assertEqual(roster.status_code, 200, roster.text)

        # 2. Her report.
        tag = _tag()
        filed = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": f"The fictional {tag} hall ceiling leaked."})
        self.assertEqual(filed.status_code, 200, filed.text)
        report = filed.json()
        card, receipt = report["card_id"], report["receipt"]

        # 3. Alarm by JSON door -> confirm render -> beats page first episode.
        alarm = _alarm(tag)
        first = self.client.post("/api/reports", json={
            "content_text": alarm, "appeal": {"receipt": receipt}})
        self.assertEqual(first.status_code, 200, first.text)
        first_json = first.json()
        self.assertTrue(first_json["emergency_redirect"])
        self.assertIsNone(first_json.get("emergency_report"))
        conf1 = self.client.post(
            f"/api/reports/{report['report_id']}/deflection-rendered",
            json={"render_token": report["render_token"]})
        self.assertEqual(conf1.status_code, 200, conf1.text)
        wires1 = []
        for _ in range(2):
            self._beat(sign, wires1)
        ep1 = self._get(
            f"/api/console/cards/{card}/emergency-handoff")["episode"]
        self.assertIsNotNone(ep1)
        p1 = ep1["page_id"]
        self.assertIsNotNone(p1)
        sent1 = [(ep, body) for w in wires1 for ep, body, _ in w.sent
                 if body == page_delivery.PAGE_BODY.format(page_id=p1)]
        self.assertEqual(sent1, [(EP_ONCALL,
                                  page_delivery.PAGE_BODY.format(page_id=p1))])

        # 4. Seat attempt if still engaged, then confirmation (card aged).
        self._age(card)
        if self._card(card)[0] == "engaged":
            self.assertEqual(self._seat(
                f"/api/console/cards/{card}/contact-attempted",
                {"reason": "Fictional: attempt."}, handle=ONCALL
            ).status_code, 200)
        rel = self._seat(
            f"/api/console/cards/{card}/handoff-confirmed",
            {"reason": "Fictional: member reached 911."}, handle=ONCALL)
        self.assertEqual(rel.status_code, 200, rel.text)
        self.assertEqual(self._card(card)[0], "handoff_confirmed")

        # 5. Same words, burst held -> reply names born report -> confirm.
        self._burst_live(report["report_id"], alarm)
        again = self.client.post("/api/reports", json={
            "content_text": alarm, "appeal": {"receipt": receipt}})
        self.assertEqual(again.status_code, 200, again.text)
        again_json = again.json()
        self.assertNotEqual(again_json["appeal_id"], first_json["appeal_id"])
        pair = again_json.get("emergency_report")
        self.assertIsNotNone(pair)
        born = self._born_card(pair)
        self.assertNotEqual(born, card)
        conf2 = self.client.post(
            f"/api/reports/{pair['report_id']}/deflection-rendered",
            json={"render_token": pair["render_token"]})
        self.assertEqual(conf2.status_code, 200, conf2.text)

        # 6. Beats on DB clock: 1 page for born card, next beat 0, 1st unchanged.
        wires2 = []
        for _ in range(2):
            self._beat(sign, wires2)
        ep2 = self._get(
            f"/api/console/cards/{born}/emergency-handoff")["episode"]
        self.assertIsNotNone(ep2)
        p2 = ep2["page_id"]
        self.assertIsNotNone(p2)
        self.assertNotEqual(p2, p1)
        sent2 = [(ep, body) for w in wires2 for ep, body, _ in w.sent
                 if ep == EP_ONCALL]
        self.assertEqual(sent2, [(EP_ONCALL,
                                  page_delivery.PAGE_BODY.format(page_id=p2))])

        quiet_wires = []
        self._beat(sign, quiet_wires)
        self.assertEqual([s for w in quiet_wires for s in w.sent], [])

        ep1_after = self._get(
            f"/api/console/cards/{card}/emergency-handoff")["episode"]
        self.assertEqual((ep1_after["episode_id"], ep1_after["page_id"]),
                         (ep1["episode_id"], p1))
        self.assertEqual(
            self._rows("SELECT page_id::text FROM spine.pages WHERE "
                       "tenant_id = %s AND card_id = %s",
                       db_util.TENANT, card),
            [(p1,)])

        # 7. Both cards' exports GREEN in published verifier subprocess.
        events1 = [e for e in self._verify_export(card, ca_path)
                   if e["card_id"] == card]
        events2 = [e for e in self._verify_export(born, ca_path)
                   if e["card_id"] == born]
        opened1 = [e for e in events1 if e["literal"] == "appeal.opened"]
        self.assertEqual(
            [e["payload"]["appeal_id"] for e in opened1],
            [first_json["appeal_id"], again_json["appeal_id"]])
        self.assertIn("redirect.handoff_confirmed",
                      [e["literal"] for e in events1])
        [rec2] = [e for e in events2 if e["literal"] == "report.received"]
        self.assertEqual(rec2["payload"]["provenance"]["contest"],
                         {"appeal_id": again_json["appeal_id"],
                          "report_id": report["report_id"]})
        self.assertIn("redirect.deflection_sealed",
                      [e["literal"] for e in events2])
        self.assertIn("page.sent", [e["literal"] for e in events2])


if __name__ == "__main__":
    unittest.main()
