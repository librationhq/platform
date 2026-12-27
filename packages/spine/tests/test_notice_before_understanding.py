"""An approved URGENT notice does not wait for the beat's reports to be read.

One beat is one thread, and understanding reads up to `CARDS_PER_BEAT` reports, each three model rounds, so a notice a
human approved waited for all of them. The dispatch now also runs before the first card and between cards, for harm
corrections and life-safety notices alone. The ways that can fail, each a witness below:

  (1) the notice still waits: approved before the beat, or while a report is read;
  (2) a later pass keeps the first pass's send clock or budget, and a second worker steals its live calls;
  (3) several passes together send for longer than one did, and the pages and the reports behind them wait;
  (4) a fan-out begun early takes the whole beat's seconds, and the last pass has none (what is left goes in the dispatch
      organ's own order: a life-safety notice already begun before one approved later);
  (5) an early pass FAILS rows past the not-attempted bound which this same beat still has seconds, or a wire, to send;
  (6) an early pass takes a notice whose own clock has run out, or the expiry's work stands before the reading;
  (7) a freeze is sealed once per pass, or its lifting is not met on the same beat;
  (8) a beat with nothing to read does the work twice;
  (9) one failure is told once per pass, or the two reports do not read as one;
 (10) a stop asked while a report is read still sends;
 (11) sends that never stop coming keep a new report, which may be an emergency, from its first look;
 (12) what a pass reads before its first text is taken from the next pass too, and on a slow campus nobody is texted for
      as long as reports keep coming;
 (13) what is counted once a beat is counted once a pass: the two ordinary notices a live serious event lets through for
      its zone, the ride-back asks, the provider's lookup of an unknown send;
 (14) an early pass arms, claims or sends an ORDINARY notice (what that costs an urgent one, and what a broken send does
      to the reading: `test_notice_before_understanding_attack_r1.py`);
 (15) a notice whose row or card another session holds keeps the reports from being read;
 (16) an early pass sends a notice ahead of one that is approved, still waits and ranks higher, which then finds the day's
      cap of people or the beat's seconds used up: the higher one was met before, is held by another session
      (`test_notice_before_understanding_attack_r2.py`), or is refused in the pass a moment before it could go;
 (17) one that waits for a second signature keeps every other from going early;
 (18) a refused notice that further passes meet again is written and sealed again.

Every act is `worker.beat` or a console route. The model and the wire are in-process stubs, and time is virtual: it moves
only when a model round or a text says it took time, so no witness depends on how fast this machine is. Fictional data only.
"""
import functools
import os
import pathlib
import sys
import threading
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import provider  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.budget import (EARLY_SEND_SECONDS, SEND_BUDGET_SECONDS,  # noqa: E402
                                          SendBudget)
from packages.spine.notify.serious_event import (ORDINARY_MAX_PER_BEAT,  # noqa: E402
                                                 activate_serious_event_mode)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.understand.client import CallResult  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.understand.pipeline import ROUNDS  # noqa: E402
from packages.spine.understand.prompts import prompts_for  # noqa: E402

T1 = wc.T1
ROUND_S = 8.845  # a healthy completion, `pipeline.BREAKER`'s own measured figure
CARD_CALLS = sum(len(r) for r in ROUNDS) - 1  # U5 is not asked (C5-5)


class ReadingAndSending(unittest.TestCase):
    def setUp(self):
        """A fresh campus for each witness: a beat meets every notice and every report on the desk."""
        self.addCleanup(db_util.stop_db)
        db_util.start_db()
        self.addCleanup(worker._SEND_CUT.clear)
        self.enterContext(mock.patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=T1,
                                          SPINE_SESSION_SECRET="test-session-secret"))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self.client = TestClient(app)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.ontology = wc.open_release(self.conn)
        self.start = wc.db_now(self.conn)
        self.halls = 0
        self.t, self.calls, self.sent = 0.0, 0, []
        self.on_call, self.on_send = {}, None
        self.lock = threading.Lock()
        self.send_s = 0.25
        for patch in (mock.patch.object(worker, "wall_clock", self.wall),
                      mock.patch.object(worker, "SendBudget", functools.partial(SendBudget, clock=lambda: self.t))):
            self.enterContext(patch)
        self.mind = worker.Understanding(
            call=self.model, prompts_for=prompts_for, model_for=lambda step: ("stub", "stub-model"),
            taxonomy_release=worker._taxonomy_release_in_force(self.conn), window_at=wc.AFTER_HOURS,
            health=DbProviderHealth(lambda: psycopg.connect(db_util.DSN, autocommit=True)))

    # ── the stubs ──────────────────────────────────────────────────────
    wire = "fake"

    def wall(self):
        return self.start + timedelta(seconds=self.t)

    def model(self, step, prompt, on_progress):
        with self.lock:
            self.calls += 1
            if step in {r[0] for r in ROUNDS}:
                self.t += ROUND_S
            act = self.on_call.pop(self.calls, None)
            if act is not None:
                act()
        answer = {"rationale": "The report says a light is out in a hall, and nothing else.", "confidence": 0.9,
                  **{"u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                     "u2": {"leaf": "access.entrance"},
                     "u3": {"graph_release_ref": wc.RELEASE, "candidates": []},
                     "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
                     "u7": {"issue_description": "a light that is out"}}.get(step, {})}
        on_progress()
        return CallResult(answer, 100, 50, "stub-model")

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, self.t, self.calls))
        self.t += self.send_s
        if self.on_send is not None:
            self.on_send()
        return f"SM{len(self.sent):06d}{client_ref}"

    # ── the acts ───────────────────────────────────────────────────────
    def reports(self, n):
        for i in range(n):
            r = self.client.post("/api/reports", json={
                "reporter_ref": f"reader{i}@example.edu", "content_text": f"The light by stair {i} is out."})
            self.assertEqual(r.status_code, 200, r.text)

    def drafted(self, n, *, urgency="urgent"):
        base = self.halls * 200
        self.halls += 1
        return wc.drafted(self.conn, self.ontology, {
            f"{wc.letters()}{'abcdefghij'[i // 100]}{'abcdefghij'[i // 10 % 10]}{'abcdefghij'[i % 10]}":
            {"endpoint": f"+12{(base + i) // 100:03d}55501{(base + i) % 100:02d}"} for i in range(n)},
            urgency=urgency)

    def approved(self, n, **kw):
        notice, phones = self.drafted(n, **kw)
        wc.approve(self.client, notice)
        return notice, phones

    def beat(self, **kw):
        out = worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind, **kw)
        for name in ("understanding", "lifecycle", "dispatch"):
            self.assertNotIn(name, out["errors"], out["errors"])
        return out

    def states(self, notice):
        return sorted(r[0] for r in wc.rows(self.conn, notice).values())

    def freeze(self, on):
        with self.conn.transaction():
            self.conn.execute("SELECT set_config('app.freeze_actor','dean-rivera',true), "
                              "set_config('app.freeze_reason','a drill',true)")
            self.conn.execute("INSERT INTO spine.tenant_send_freeze (tenant_id, frozen, reason) VALUES (%s, %s, 'a drill') "
                              "ON CONFLICT (tenant_id) DO UPDATE SET frozen = EXCLUDED.frozen", (T1, on))

    # ── (1) the wait ───────────────────────────────────────────────────
    def test_a_notice_approved_BEFORE_the_beat_is_texted_before_any_report_is_read(self):
        notice, _ = self.approved(2)
        self.reports(3)
        out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 3)
        self.assertEqual([calls for _, _, calls in self.sent], [0, 0],
                         "an approved notice waited behind the model")
        self.assertEqual(self.states(notice), ["dispatched"] * 2)

    def test_a_notice_approved_WHILE_a_report_is_read_waits_for_that_report_alone(self):
        notice, _ = self.drafted(2)
        self.reports(3)
        self.on_call[1] = lambda: wc.approve(self.client, notice)
        out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 3, "the reading stopped for the send")
        self.assertEqual([calls for _, _, calls in self.sent], [CARD_CALLS] * 2)

    def test_a_notice_approved_during_the_LAST_report_goes_out_on_the_same_beat(self):
        notice, _ = self.drafted(1)
        self.reports(2)
        self.on_call[CARD_CALLS + 1] = lambda: wc.approve(self.client, notice)
        self.beat()
        self.assertEqual(self.states(notice), ["dispatched"])

    # ── (2) the clock of each pass ─────────────────────────────────────
    def test_a_second_worker_never_steals_a_call_of_a_LATER_pass(self):
        """P-STEAL (`notify/budget.py`) over two passes: every call takes 19 s, a report 26 s. During each call a
        second worker sweeps at the true time. A pass that kept the beat's first clock would move its rows with a
        stamp more than 60 s old, and the sweep would call them unknown."""
        first, _ = self.approved(1)
        later, _ = self.drafted(1)
        self.reports(3)
        self.on_call[2 * CARD_CALLS + 1] = lambda: wc.approve(self.client, later)
        self.send_s = 19.0
        other = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(other.close)
        other.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        stolen = []
        self.on_send = lambda: stolen.append(send_mod.mark_ambiguous(
            other, tenant_id=T1, older_than_seconds=send_mod.SEND_UNKNOWN_SECONDS, send_clock=self.wall()))
        self.beat()
        self.assertGreater(self.sent[-1][1] - self.sent[0][1], send_mod.SEND_UNKNOWN_SECONDS)
        self.assertEqual(stolen, [0, 0])
        self.assertEqual(self.states(first) + self.states(later), ["dispatched"] * 2)

    # ── (3), (4) the budget over every pass ────────────────────────────
    def test_what_the_early_share_leaves_reaches_a_critical_notice_approved_WHILE_the_reports_were_read(self):
        big, _ = self.approved(100)
        critical, phones = self.drafted(3, urgency="critical")
        self.reports(3)
        self.on_call[CARD_CALLS + 1] = lambda: wc.approve(self.client, critical)
        self.beat()
        early = [to for to, _, calls in self.sent if calls < 3 * CARD_CALLS]
        self.assertEqual(len(early), EARLY_SEND_SECONDS / self.send_s)
        self.assertEqual({to for to, _, _ in self.sent[-3:]}, set(phones.values()))
        self.assertEqual(self.states(big) + self.states(critical), ["dispatched"] * 103)

    def test_every_pass_together_sends_no_longer_than_ONE_did(self):
        """130 people are more than a beat can text: their rest goes before a critical notice approved later."""
        big, _ = self.approved(130)
        critical, phones = self.drafted(3, urgency="critical")
        self.reports(3)
        self.on_call[CARD_CALLS + 1] = lambda: wc.approve(self.client, critical)
        out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 3)
        self.assertEqual(len(self.sent), SEND_BUDGET_SECONDS / self.send_s,
                         "a beat with reports to read sends for longer, or shorter, than one without")
        early = [to for to, _, calls in self.sent if calls < 3 * CARD_CALLS]
        self.assertEqual(len(early), EARLY_SEND_SECONDS / self.send_s)
        self.assertEqual(out["dispatch"]["released"][-1]["over_budget"], 10)
        self.assertEqual((self.states(big).count("queued"), self.states(critical)), (10, []))
        self.beat()
        self.assertEqual({to for to, _, _ in self.sent[-3:]}, set(phones.values()))
        self.assertEqual(self.states(big) + self.states(critical), ["dispatched"] * 133)

    # ── (11) the other way round ───────────────────────────────────────
    def test_sends_that_never_stop_coming_hold_a_report_back_by_the_early_share_and_no_more(self):
        """A notice longer than a beat's whole budget is approved before every beat, and eleven reports wait."""
        self.send_s = 1.0
        self.reports(11)
        looks, pages = [], []
        real = worker.understand_and_route

        def look(*a, **kw):
            looks.append((kw["card_id"], self.t))
            return real(*a, **kw)
        lane = worker._page_lane

        def page_lane(*a, **kw):
            pages.append(self.t)
            return lane(*a, **kw)
        waiting = [c for c, _ in worker._pending_cards(self.conn, tenant_id=T1, limit=20)]
        read_s = ROUND_S * len(ROUNDS)
        with mock.patch.object(worker, "understand_and_route", look), \
                mock.patch.object(worker, "_page_lane", page_lane):
            for cards in (10, 1):
                self.approved(40)
                began, sent, seen = self.t, len(self.sent), len(looks)
                out = self.beat()
                self.assertEqual(len(self.sent) - sent, SEND_BUDGET_SECONDS, "the sends did not fill the budget")
                self.assertEqual(out["understanding"]["understood"], cards)
                self.assertAlmostEqual(looks[seen][1] - began, EARLY_SEND_SECONDS)
                # the page lane, which pages for what was read: when it ran before, the reading and one budget
                self.assertAlmostEqual(pages[-1] - began, cards * read_s + SEND_BUDGET_SECONDS)
        self.assertEqual([card for card, _ in looks], waiting, "the reports were not read oldest first")

    # ── (12) the checks before the first text ──────────────────────────
    def test_what_a_pass_reads_before_its_first_text_is_not_taken_from_the_NEXT_pass(self):
        """Every pass reads for 12 s, then for 22 s (more than the early share, less than a budget) before its first
        text, and more people wait than a beat can text. A beat with a report to read texts as many as one without."""
        self.send_s = 1.0
        real, reads = worker.prioritize_pending_dispatches, 0.0

        def slow(*a, **kw):
            self.t += reads
            return real(*a, **kw)
        texted = []
        with mock.patch.object(worker, "prioritize_pending_dispatches", slow):
            for reads in (12.0, 22.0):
                for reports in (0, 1):
                    self.approved(20)
                    self.reports(reports)
                    before = len(self.sent)
                    self.assertEqual(self.beat()["understanding"]["understood"], reports)
                    texted.append(len(self.sent) - before)
        self.assertEqual(texted, [18, 18, 8, 8])

    # ── (13) what is counted once a beat ───────────────────────────────
    def event(self, *notices):
        """A serious event, live from now on, for a zone of its own: the building that holds the halls of `notices`."""
        zone = f"bldg-wired-{wc.letters()}"
        self.conn.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, node_id, node_type, label, "
            "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'building','Wired Building','asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')", (T1, wc.RELEASE, self.ontology, zone))
        self.conn.execute(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, edge_type, src_node, dst_node, "
            "epistemic_class, provenance, attrs) SELECT DISTINCT n.tenant_id, %s, %s, 'contains', %s, hall, "
            "'asserted_fact', '{\"source_document\":\"plan.pdf\"}'::jsonb, '{}'::jsonb FROM spine.notices n "
            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id, "
            "unnest(s.seeds) AS hall WHERE n.tenant_id = %s AND n.notice_id = ANY(%s::uuid[])",
            (wc.RELEASE, self.ontology, zone, T1, list(notices)))
        activate_serious_event_mode(self.conn, tenant_id=T1, actor_ref=wc.SEAT, reason="a drill", now=self.wall(),
                                    ttl_minutes=120, scope_zone=zone)

    def test_a_live_event_lets_TWO_ordinary_notices_of_its_zone_through_a_beat_however_many_passes_run(self):
        """Two events, each with six ordinary notices approved in its zone, and one more notice of the first zone whose
        rows have waited since an earlier beat. While the reports are read two urgent notices are approved there, each
        with a pass of its own."""
        self.send_s = 1.0
        waiting, _ = self.approved(33, urgency="elevated")
        self.beat()
        self.assertEqual(self.states(waiting).count("queued"), 3)
        zones = [[self.approved(1, urgency="elevated") for _ in range(6)] for _ in range(2)]
        urgent = [self.drafted(1) for _ in range(2)]
        self.event(waiting, *(n for n, _ in zones[0] + urgent))
        self.event(*(n for n, _ in zones[1]))
        self.reports(3)
        for i, (notice, _) in enumerate(urgent):
            self.on_call[self.calls + i * CARD_CALLS + 1] = functools.partial(wc.approve, self.client, notice)
        before, began = len(self.sent), self.calls
        with mock.patch.object(worker, "_dispatch", wraps=worker._dispatch) as dispatch:
            out = self.beat()
        self.assertEqual(dispatch.call_count, 3)
        self.assertEqual(out["understanding"]["understood"], 3)
        at = {to: calls - began for to, _, calls in self.sent[before:]}

        def texted(notices):
            return [at[to] for _, phones in notices for to in phones.values() if to in at]
        self.assertEqual([len(texted(z)) for z in zones], [ORDINARY_MAX_PER_BEAT] * 2)
        self.assertEqual(set(texted(zones[0] + zones[1])), {3 * CARD_CALLS}, "an ordinary one went before the reading")
        self.assertEqual(texted(urgent), [CARD_CALLS, 2 * CARD_CALLS], "an urgent one waited")
        self.assertEqual(self.states(waiting), ["dispatched"] * 33)
        self.assertEqual(len(self.sent) - before, 3 + 2 * ORDINARY_MAX_PER_BEAT + 2)
        self.assertEqual(out["dispatch"]["serious_event_mode"]["deferred_ordinary"], 8)
        # and the next beat its own two
        self.beat()
        self.assertEqual([sum(self.states(n) == ["dispatched"] for n, _ in z) for z in zones],
                         [2 * ORDINARY_MAX_PER_BEAT] * 2)

    def test_what_is_counted_once_a_beat_runs_in_the_LAST_pass_alone(self):
        """The ride-back asks (at most so many a beat), the sweep, and the reconcile (one lookup a row a beat)."""
        self.approved(1)
        notice, _ = self.drafted(1)
        self.reports(3)
        self.on_call[1] = lambda: wc.approve(self.client, notice)
        ran = []

        def seen(name, real):
            return lambda *a, **kw: ran.append((name, self.calls)) or real(*a, **kw)
        with mock.patch.object(worker, "mark_ambiguous", seen("sweep", worker.mark_ambiguous)), \
                mock.patch.object(worker, "reconcile_ambiguous", seen("reconcile", worker.reconcile_ambiguous)), \
                mock.patch.object(worker.ride_back, "send_due", seen("asks", worker.ride_back.send_due)):
            self.beat()
        self.assertEqual([calls for _, _, calls in self.sent], [0, CARD_CALLS])
        self.assertEqual(ran, [(name, 3 * CARD_CALLS) for name in ("sweep", "reconcile", "asks")])

    # ── (5) an early pass yields, it does not fail ─────────────────────
    def test_an_early_pass_never_fails_a_row_this_beat_still_has_seconds_to_send(self):
        self.send_s = 1.0
        notice, _ = self.approved(60)
        self.beat()
        self.assertEqual(self.states(notice).count("dispatched"), 30)
        self.t += send_mod.NOT_ATTEMPTED_BOUND.total_seconds() + 60
        self.reports(1)
        self.beat()
        self.assertEqual(self.states(notice), ["dispatched"] * 60)
        self.assertEqual(len({to for to, _, _ in self.sent}), 60, "somebody was texted twice")
        self.assertEqual(len(self.sent), 60)

    def test_an_early_pass_never_fails_a_row_because_the_wire_is_down_this_beat_asks_it_again(self):
        """Three people have waited past the bound. The wire is still down when the beat begins, and back when the first
        report is read."""
        case, down = self, [True]

        class Wire:
            wire = "fake"

            def send(self, **kwargs):
                return case.send(**kwargs)

            def open_send(self, **kwargs):
                if down:
                    raise provider.SendNotAttempted("the wire cannot be reached")
                return provider._Later(case, kwargs)
        notice, _ = self.approved(3)
        beat = functools.partial(worker.beat, self.conn, tenant_id=T1, adapter=Wire(), understanding=self.mind)
        beat()
        self.assertEqual(self.states(notice), ["queued"] * 3)
        self.t += send_mod.NOT_ATTEMPTED_BOUND.total_seconds() + 60
        self.reports(1)
        self.on_call[1] = down.clear
        out = beat()
        self.assertEqual(self.states(notice), ["dispatched"] * 3)
        self.assertNotIn("dispatch", out["errors"])

    # ── (6) the notice's own clock ─────────────────────────────────────
    def test_an_early_pass_takes_no_notice_past_its_clock_and_the_expiry_runs_ONCE_before_the_last(self):
        self.send_s = 1.0
        over, _ = self.approved(40)
        self.beat()
        self.assertEqual(self.states(over).count("queued"), 10)
        self.conn.execute("UPDATE spine.notices SET expiry = clock_timestamp() WHERE tenant_id = %s AND notice_id = %s",
                          (T1, over))
        self.approved(1)
        self.reports(2)
        order, began, texts = [], self.calls, len(self.sent)

        def seen(name, real):
            return lambda *a, **kw: order.append((name, self.calls - began)) or real(*a, **kw)
        with mock.patch.object(worker, "_expire", seen("expire", worker._expire)), \
                mock.patch.object(worker, "_dispatch", seen("dispatch", worker._dispatch)):
            out = self.beat()
        self.assertEqual(order, [("dispatch", 0), ("expire", 2 * CARD_CALLS), ("dispatch", 2 * CARD_CALLS)])
        self.assertEqual([calls - began for _, _, calls in self.sent[texts:]], [0])
        self.assertEqual(out["lifecycle"]["expired"], 1)
        self.assertEqual(self._refusals(over), 0, "a pass before the expiry met it and sealed a refusal")

    def test_a_notice_whose_clock_runs_out_while_a_report_is_read_reaches_nobody_after_it(self):
        self.send_s = 1.0
        notice, _ = self.approved(40)
        self.reports(2)
        self.on_call[1] = lambda: self.conn.execute(
            "UPDATE spine.notices SET expiry = clock_timestamp() WHERE tenant_id = %s AND notice_id = %s",
            (T1, notice))
        out = self.beat()
        self.assertEqual(len(self.sent), EARLY_SEND_SECONDS / self.send_s)
        self.assertEqual(out["lifecycle"]["expired"], 1)
        self.assertNotIn("queued", self.states(notice))

    # ── (7) the freeze ─────────────────────────────────────────────────
    def _refusals(self, notice):
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND literal = 'delivery.release_refused' "
            "AND payload->>'notice_id' = %s", (T1, notice)).fetchone()[0]

    def test_a_freeze_holds_every_pass_and_is_sealed_ONCE_a_beat(self):
        self.send_s = 1.0
        half, _ = self.approved(40)
        self.beat()
        waiting, _ = self.approved(1)
        self.freeze(True)
        self.reports(2)
        before = len(self.sent)
        with mock.patch.object(worker, "_dispatch", wraps=worker._dispatch) as dispatch:
            out = self.beat()
        self.assertEqual(dispatch.call_count, 2, "a refused notice was tried again before the last pass")
        self.assertEqual(len(self.sent), before, "a pass sent under a freeze")
        self.assertEqual(self._refusals(half), 1)
        self.assertEqual(len(out["dispatch"]["refused"]), 1)
        self.assertEqual([r["notice_id"] for r in out["dispatch"]["released"]], [half])
        # lifted while a report is read: met on the same beat
        self.reports(1)
        self.on_call[self.calls + 1] = lambda: self.freeze(False)
        self.beat()
        self.assertEqual(self.states(half) + self.states(waiting), ["dispatched"] * 41)

    # ── (8) nothing to read ────────────────────────────────────────────
    def test_a_beat_with_nothing_to_read_sends_in_ONE_pass(self):
        notice, _ = self.approved(1)
        with mock.patch.object(worker, "_dispatch", wraps=worker._dispatch) as dispatch, \
                mock.patch.object(worker, "_expire", wraps=worker._expire) as expire, \
                mock.patch.object(worker, "_urgent_waiting", wraps=worker._urgent_waiting) as look:
            self.beat()
        self.assertEqual((dispatch.call_count, expire.call_count, look.call_count), (1, 1, 0))
        self.assertEqual(self.states(notice), ["dispatched"])

    def test_reports_with_nothing_URGENT_approved_cost_no_further_pass(self):
        notice, _ = self.approved(1, urgency="elevated")
        self.reports(4)
        with mock.patch.object(worker, "_dispatch", wraps=worker._dispatch) as dispatch:
            self.beat()
        self.assertEqual(dispatch.call_count, 1)
        self.assertEqual(self.states(notice), ["dispatched"])

    # ── (14) an ordinary notice ────────────────────────────────────────
    def test_an_early_pass_leaves_every_ORDINARY_notice_as_it_found_it(self):
        """One has people left over from an earlier beat, one was armed under a freeze and is refused since, one is new.
        An urgent notice goes out before the first report; when that report is read the three stand as they stood."""
        self.send_s = 1.0
        over, _ = self.approved(33, urgency="elevated")
        self.beat()
        self.assertEqual(self.states(over).count("queued"), 3)
        self.freeze(True)
        armed, _ = self.approved(1, urgency="elevated")
        self.beat()
        self.freeze(False)
        new, _ = self.approved(1, urgency="elevated")
        urgent, _ = self.approved(1, urgency="critical")
        self.reports(1)

        def stand():
            return self.conn.execute(
                "SELECT n.notice_id::text, n.state, n.expiry, (SELECT json_agg(o ORDER BY o.outbox_id) FROM spine.outbox o "
                "WHERE o.tenant_id = n.tenant_id AND o.payload_ref->>'notice_id' = n.notice_id::text), "
                "(SELECT json_agg(d ORDER BY d.delivery_id) FROM spine.delivery_projections d "
                "WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id) FROM spine.notices n "
                "WHERE n.tenant_id = %s AND n.notice_id = ANY(%s::uuid[]) ORDER BY 1", (T1, [over, armed, new])).fetchall()
        before, then = stand(), []
        self.on_call[self.calls + 1] = lambda: then.append((self.states(urgent), stand()))
        self.beat()
        self.assertEqual(then[0][0], ["dispatched"])
        self.assertEqual(then[0][1], before)
        self.assertEqual(self.states(over) + self.states(armed) + self.states(new), ["dispatched"] * 35)

    # ── (15) a row somebody else holds ─────────────────────────────────
    def test_a_notice_another_session_HOLDS_does_not_keep_the_reports_from_being_read(self):
        """Its row, then its card, held from before the beat until the first report is being read."""
        self.conn.execute("SET lock_timeout = '3s'")  # red instead of a hang
        for table, key in (("notices", "notice_id"), ("cards", "card_id")):
            with self.subTest(held=table):
                notice, _ = self.approved(1)
                row = self.conn.execute(f"SELECT {key} FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                                        (T1, notice)).fetchone()[0]
                other = psycopg.connect(db_util.DSN)
                self.addCleanup(other.close)
                other.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                other.execute(f"SELECT 1 FROM spine.{table} WHERE tenant_id = %s AND {key} = %s FOR UPDATE", (T1, row))
                self.reports(3)
                began, texts = self.calls, len(self.sent)
                self.on_call[began + 1] = other.rollback
                out = self.beat()
                self.assertEqual(out["understanding"]["understood"], 3)
                self.assertEqual([calls - began for _, _, calls in self.sent[texts:]], [CARD_CALLS],
                                 "it did not go out as soon as it was free")

    # ── (16) never ahead of one that waits ─────────────────────────────
    def test_the_next_notice_does_not_pass_one_REFUSED_just_before_the_freeze_was_lifted(self):
        """60 people and 100 others are 10 more than the day's cap. The freeze ends in the moment after the critical notice
        was refused, or while the first report is read if nobody has tried it by then (as with one pass a beat)."""
        critical, _ = self.approved(60, urgency="critical")
        self.approved(100)
        self.freeze(True)
        self.reports(2)
        lift = [lambda: self.freeze(False)]

        def tried(*a, **kw):
            try:
                return send_mod.run_send(*a, **kw)
            except send_mod.EpochStale:
                [f() for f in lift]
                lift.clear()
                raise
        self.on_call[1] = lambda: [f() for f in lift]
        with mock.patch.object(worker, "run_send", tried):
            out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 2)
        self.assertEqual(self.states(critical), ["dispatched"] * 60, out["dispatch"]["refused"])

    def test_the_next_notice_does_not_pass_one_BEGUN_and_refused_just_before_the_freeze_was_lifted(self):
        """The same for the people left over from an earlier beat: 15 of them, 1 s each, and 20 of the next notice."""
        self.send_s = 1.0
        critical, _ = self.approved(45, urgency="critical")
        self.beat()
        self.assertEqual(self.states(critical).count("queued"), 15)
        self.approved(20)
        self.freeze(True)
        self.reports(2)
        lift = [lambda: self.freeze(False)]

        def tried(*a, **kw):
            got = send_mod.release_deferred(*a, **kw)
            if any("epoch_refused" in entry for entry in got):
                [f() for f in lift]
                lift.clear()
            return got
        self.on_call[self.calls + 1] = lambda: [f() for f in lift]
        with mock.patch.object(worker, "release_deferred", tried):
            self.beat()
        self.assertEqual(self.states(critical), ["dispatched"] * 45)

    def test_the_next_notice_does_not_pass_one_whose_wire_came_back_a_moment_later(self):
        """The first try to reach the provider fails, the next would not. 60 people need 15 s, 80 others 20 s."""
        case, down = self, [True]

        class Wire:
            wire = "fake"

            def send(self, **kwargs):
                return case.send(**kwargs)

            def open_send(self, **kwargs):
                if down:
                    down.clear()
                    raise provider.SendNotAttempted("the wire cannot be reached")
                return provider._Later(case, kwargs)
        critical, _ = self.approved(60, urgency="critical")
        self.approved(80)
        self.reports(2)
        self.on_call[1] = down.clear
        worker.beat(self.conn, tenant_id=T1, adapter=Wire(), understanding=self.mind)
        self.assertEqual(self.states(critical), ["dispatched"] * 60)

    def test_what_ranks_before_a_HELD_notice_goes_early_and_what_ranks_with_it_or_behind_it_waits(self):
        """Another session holds the card of an urgent notice until the first report is being read."""
        kinds = {"held": "urgent", "critical": "critical", "with it": "urgent"}
        made = {name: self.approved(1, urgency=urgency) for name, urgency in kinds.items()}
        other = psycopg.connect(db_util.DSN)
        self.addCleanup(other.close)
        other.execute("SELECT 1 FROM spine.cards c JOIN spine.notices n USING (tenant_id, card_id) WHERE n.notice_id = %s "
                      "FOR UPDATE OF c", (made["held"][0],))
        self.reports(2)
        self.on_call[1] = other.rollback
        self.beat()
        at = {to: calls for to, _, calls in self.sent}
        self.assertEqual({name: at[next(iter(phones.values()))] for name, (_, phones) in made.items()},
                         {"critical": 0, "held": CARD_CALLS, "with it": CARD_CALLS})

    def _behind_a_held_one(self, table, key):
        """The critical notice is held from before the beat; then another, approved and held while the first report is read. The
        session lets go while the next report is read, so both go before the one after that, the critical one first."""
        self.conn.execute("SET lock_timeout = '3s'")  # red instead of a hang
        for middle in (0, 1):
            with self.subTest(middle=bool(middle)):
                made = {urgency: self.drafted(1, urgency=urgency) for urgency in ("urgent", "critical")}
                other = psycopg.connect(db_util.DSN)
                self.addCleanup(other.close)
                other.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

                def approve_and_hold():
                    [wc.approve(self.client, notice) for notice, _ in made.values()]
                    other.execute(f"SELECT 1 FROM spine.{table} WHERE tenant_id = %s AND {key} = (SELECT {key} FROM spine.notices "
                                  "WHERE tenant_id = %s AND notice_id = %s) FOR UPDATE", (T1, T1, made["critical"][0]))
                self.reports(3)
                began, texts = self.calls, len(self.sent)
                if middle:
                    self.on_call[began + 1] = approve_and_hold
                else:
                    approve_and_hold()
                self.on_call[began + middle * CARD_CALLS + 2] = other.rollback
                self.assertEqual(self.beat()["understanding"]["understood"], 3)
                to = {phone: urgency for urgency, (_, phones) in made.items() for phone in phones.values()}
                self.assertEqual([(to[phone], calls - began) for phone, _, calls in self.sent[texts:]],
                                 [(urgency, (middle + 1) * CARD_CALLS) for urgency in ("critical", "urgent")])

    def test_an_urgent_notice_waits_behind_a_critical_one_whose_ROW_is_held(self):
        self._behind_a_held_one("notices", "notice_id")

    def test_an_urgent_notice_waits_behind_a_critical_one_whose_CARD_is_held(self):
        self._behind_a_held_one("cards", "card_id")

    # ── (17) one that waits for a second signature ─────────────────────
    def test_one_that_waits_for_a_SECOND_signature_keeps_no_other_from_going_early(self):
        """A critical notice to 151 people, more than one signature may reach; then one whose people are too many for the day."""
        large, _ = self.approved(151, urgency="critical")
        first, _ = self.approved(100)
        self.reports(2)
        self.beat()
        too_many, _ = self.approved(60, urgency="critical")
        last, _ = self.approved(1)
        self.reports(2)
        self.beat()
        self.assertEqual([self.states(n) for n in (large, too_many)], [[], []])
        self.assertEqual(self.states(first) + self.states(last), ["dispatched"] * 101)
        self.assertEqual({calls for _, _, calls in self.sent}, {0, 2 * CARD_CALLS}, "it waited for the reading")

    # ── (18) met again and again ───────────────────────────────────────
    def test_a_refused_notice_that_every_further_pass_meets_again_is_written_and_sealed_ONCE(self):
        self.send_s = 1.0
        half, _ = self.approved(40, urgency="critical")
        self.beat()
        self.freeze(True)
        more = [self.drafted(1)[0] for _ in range(3)]
        self.reports(5)
        writes = []

        def row():
            writes.append(self.conn.execute("SELECT array_agg(xmin::text ORDER BY delivery_id) FROM spine.delivery_projections "
                                            "WHERE tenant_id = %s AND notice_id = %s", (T1, half)).fetchone()[0])
        for i, notice in enumerate(more):
            self.on_call[self.calls + i * CARD_CALLS + 1] = functools.partial(wc.approve, self.client, notice)
        for i in range(5):
            self.on_call[self.calls + (i + 1) * CARD_CALLS] = row
        with mock.patch.object(worker, "_dispatch", wraps=worker._dispatch) as dispatch:
            self.beat()
        self.assertEqual(dispatch.call_count, 5)
        self.assertEqual(self._refusals(half), 1)
        self.assertEqual(len({tuple(w) for w in writes}), 1, "a later pass wrote the refusal again")

    # ── (9) one report, one error ──────────────────────────────────────
    def test_a_pass_that_fails_the_same_way_is_told_once_and_the_reading_goes_on(self):
        self.reports(2)
        with mock.patch.object(worker, "_dispatch", side_effect=RuntimeError("the drive broke")), \
                mock.patch.object(worker, "_urgent_waiting", side_effect=RuntimeError("the look broke")):
            out = worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.assertEqual(out["understanding"]["understood"], 2)
        self.assertEqual(out["errors"]["dispatch"],
                         "urgent notices: RuntimeError: the look broke; RuntimeError: the drive broke")

    def test_an_early_pass_that_fails_is_told_once_beside_the_last_one_and_the_reading_goes_on(self):
        self.approved(1)
        self.reports(2)
        with mock.patch.object(worker, "_dispatch", side_effect=RuntimeError("the drive broke")) as dispatch:
            out = worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.assertEqual((dispatch.call_count, out["understanding"]["understood"]), (2, 2))
        self.assertEqual(out["errors"]["dispatch"], "RuntimeError: the drive broke")

    def test_a_connection_that_dies_in_an_early_pass_leaves_the_beat(self):
        self.approved(1)
        self.reports(1)
        with mock.patch.object(worker, "_dispatch", side_effect=psycopg.InterfaceError("gone")):
            with self.assertRaises(psycopg.InterfaceError):
                worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.assertEqual(self.calls, 0)
        # the next beat reads first; it comes back, so the one after it sends first again
        for at in (CARD_CALLS, 0):
            if at == 0:
                self.approved(1)
                self.reports(1)
            began = self.calls
            self.beat()
            self.assertEqual(self.sent[-1][2] - began, at)

    # ── (10) a stop ────────────────────────────────────────────────────
    def test_a_stop_asked_while_a_report_is_read_sends_nothing_more(self):
        notice, _ = self.drafted(1)
        self.reports(2)
        self.addCleanup(setattr, worker, "_STOPPING", False)

        def approve_then_stop():
            wc.approve(self.client, notice)
            worker._STOPPING = True
        self.on_call[1] = approve_then_stop
        out = self.beat()
        self.assertEqual(self.sent, [])
        self.assertEqual(out["stopped_before"][:3], ["lifecycle", "dispatch", "last_inch"])

    def test_a_stop_asked_DURING_an_early_pass_texts_nobody_further(self):
        notice, _ = self.approved(5)
        self.reports(1)
        self.addCleanup(setattr, worker, "_STOPPING", False)

        def stop_at_the_second_text():
            worker._STOPPING = worker._STOPPING or len(self.sent) == 2
        self.on_send = stop_at_the_second_text
        self.beat()
        self.assertEqual(self.states(notice), ["dispatched"] * 2 + ["queued"] * 3)


class OneReport(unittest.TestCase):
    """(9) `_merge_passes`, without a database."""

    def test_what_moved_adds_up_and_what_stands_is_the_later_pass(self):
        first = {"armed": 1, "dispatched": [{"notice_id": "a", "accepted": 1, "over_budget": 9}],
                 "refused": [{"outbox_id": "x", "refused": "frozen"}],
                 "released": [{"notice_id": "b", "accepted": 2, "over_budget": 5},
                              {"notice_id": "c", "epoch_refused": "frozen"}],
                 "over_budget": 4, "serious_event_mode": {"mode_id": "m", "deferred_ordinary": 6}}
        second = {"armed": 1, "dispatched": [], "refused": [{"outbox_id": "x", "refused": "expired"}],
                  "released": [{"notice_id": "b", "accepted": 3}, {"notice_id": "a", "accepted": 9}],
                  "swept": 1, "reconcile": {"resent": 0, "waiting": 2}, "ride_back": {"withdrawn": 1, "quiet_hours": 1},
                  "serious_event_mode": {"mode_id": "m", "deferred_ordinary": 4}}
        self.assertEqual(worker._merge_passes(first, second), {
            "armed": 2, "dispatched": [{"notice_id": "a", "accepted": 1}],
            "refused": [{"outbox_id": "x", "refused": "expired"}],
            "released": [{"notice_id": "b", "accepted": 5}, {"notice_id": "c", "epoch_refused": "frozen"},
                         {"notice_id": "a", "accepted": 9}],
            "swept": 1, "reconcile": {"resent": 0, "waiting": 2}, "ride_back": {"withdrawn": 1, "quiet_hours": 1},
            "serious_event_mode": {"mode_id": "m", "deferred_ordinary": 4}})

    def test_an_error_word_in_place_of_a_count_is_kept(self):
        first, second = {"operator_commands_expired": 2}, {"operator_commands_expired": {"error": "DataError"}}
        self.assertEqual(worker._merge_passes(first, second), second)


if __name__ == "__main__":
    unittest.main()
