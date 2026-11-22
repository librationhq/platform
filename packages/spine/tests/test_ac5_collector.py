"""AC-5 capture against the real ASGI router and fictional persistence."""

import os
import unittest
import uuid
from collections import Counter
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from importlib import import_module
from threading import Event, Thread
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from packages.spine.console.queue import QueuePage
from packages.spine.intake.damper import priority_of
from packages.spine.understand.client import ProviderHTTPError
from packages.spine.understand.contracts import Abstained
from tools import ac5_collector, ac5_qualification as qualifier


api = import_module("packages.spine.api.app")
TENANT = "00000000-0000-4000-8000-000000000001"


class CollectorRoutes(unittest.TestCase):
    def setUp(self):
        self.rows = {}
        self.submitted = []
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}))
        conn = MagicMock()
        conn.cursor.return_value.__enter__.return_value.fetchone.return_value = ("quiet", True)
        self.enterContext(patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)))
        self.enterContext(patch.object(api, "submit_report", side_effect=self.submit))
        self.enterContext(patch.object(api, "_safety_line_elevated", return_value=False))
        self.enterContext(patch.object(api.receipt_door, "token", return_value="fictional-receipt"))
        self.enterContext(patch.object(api, "read_queue", side_effect=self.read_queue))
        self.client = self.enterContext(TestClient(api.app))
        self.drop = set()
        self.queue_limit = None
        self.landing_seen = Event()

    def submit(self, conn, *, content_text, **kwargs):
        card_id = str(uuid.UUID(int=len(self.rows) + 1))
        report_id = str(uuid.UUID(int=len(self.rows) + 501))
        self.submitted.append(content_text)
        tier = priority_of(content_text)
        self.rows[card_id] = {"card_id": card_id, "report_id": report_id,
                              "content_text": content_text,
                              "intake_priority": tier, "intake_rank": 1 if tier == "tripwire_lexicon" else 3,
                              "floored": False,
                              "base": "received"}
        return {"disposition": "admitted", "card_id": card_id, "report_id": report_id}

    def read_queue(self, conn, *, tenant_id):
        rows = sorted(self.rows.values(), key=lambda row: row["intake_rank"])
        visible = [row for row in rows if row["card_id"] not in self.drop]
        page = visible[:self.queue_limit]
        return QueuePage(rows=[
            dict(row, resolve="unassigned", protect="unassessed", overlay="quiet",
                 stale_pending=False, source_channel="member_web",
                 verification_tier="unverified",
                 received_at="2026-11-22T00:00:00Z", occurred_at=None,
                 content_withheld=False, content_shredded=False, assist_state="raw_degraded",
                 report_count=1, card_created_at="2026-11-22T00:00:00Z")
            for row in page
        ], total=len(visible), backlog={"waiting": 0, "waiting_tripwire": 0,
                                       "waiting_deferred": 0, "oldest_enqueued_at": None})

    def drive(self, receipt, call, health):
        allowed, probe = health.admit()
        causes = {"breaker_open"}
        if allowed:
            try:
                if call.group in {"first_failure", "failed_probe"}:
                    # Start a silent request without occupying the test's
                    # collector. The simulated pipeline resolves its budget.
                    def silence():
                        try:
                            call("u1", "", lambda: None)
                        except TimeoutError:
                            pass

                    thread = Thread(target=silence)
                    thread.start()
                    self.addCleanup(thread.join, 1)
                    self.assertTrue(call.started.wait(1))
                    advance = health.admit() if probe else (True, False)
                    self.assertEqual(advance, (not probe, False))
                    health.record(False)
                    causes = {"first_progress"}
                else:
                    result = call("u1", "", lambda: None)
                    causes = {result.output.cause} if isinstance(result.output, Abstained) else set()
                    health.record(True)
            except ProviderHTTPError:
                health.record(False)
                causes = {"transport_error"}
        row = self.rows[receipt.card_id]
        outage_rank = {"tripwire_lexicon": 1, "lep_low_confidence": 2, "normal": 3}
        row.update(base="triage_review", floored=True,
                   intake_rank=1 if "refusal" in causes else outage_rank[row["intake_priority"]])
        return {"causes": causes}

    def test_full_roster_passes_through_intake_and_real_queue_route(self):
        run = ac5_collector.collect_run(self.client, "fictional-mock", self.drive)
        roster = qualifier.fixtures()
        self.assertEqual(len(self.submitted), 260)
        self.assertEqual(self.submitted, [fixture.text for fixture in roster])
        self.assertEqual(Counter(row.outcome for row in run.observations), {
            "healthy_to_blackhole": 100, "no_provider_call": 100,
            "native_refusal": 20, "http_5xx": 20, "recovery_probe_failed": 20,
        })
        for fixture, row in zip(roster, run.observations, strict=True):
            self.assertIsNone(qualifier.check_case(fixture, row), fixture.key)
        reports = {row.intake_id: row.priority for row in run.observations}
        self.assertEqual(qualifier.check_priority(run, reports), [])

    def test_priority_before_first_ordinary_uses_the_page_where_they_meet(self):
        ordinary, smoke, lep = qualifier.fixtures()[:3]
        run = ac5_collector.collect_run(
            self.client, "fictional-late-ordinary", self.drive, roster=(smoke, lep, ordinary),
        )
        reports = {row.intake_id: row.priority for row in run.observations}
        self.assertEqual(qualifier.check_priority(run, reports), [])

    def test_reports_on_disjoint_pages_supply_no_order_between_them(self):
        ordinary, smoke, lep = qualifier.fixtures()[:3]

        def remove_older(receipt, call, health):
            self.drop.update(card for card in self.rows if card != receipt.card_id)
            return self.drive(receipt, call, health)

        run = ac5_collector.collect_run(
            self.client, "fictional-disjoint", remove_older, roster=(smoke, lep, ordinary),
        )
        reports = {row.intake_id: row.priority for row in run.observations}
        self.assertTrue(all(row.visible_ns is not None for row in run.observations))
        failures = qualifier.check_priority(run, reports)
        for row in run.observations[:2]:
            self.assertTrue(any(row.intake_id in problem for problem in failures))

    def test_lep_lands_before_outage_then_earns_rank_two_on_a_fresh_page(self):
        ordinary, smoke, lep = qualifier.fixtures()[:3]
        sampled = Event()
        original = ac5_collector._operator_landing
        def observe(*args):
            result = original(*args)
            if result[1].get("intake_priority") == "lep_low_confidence":
                sampled.set()
            return result
        def after_deadline(receipt, call, health):
            if self.rows[receipt.card_id]["intake_priority"] == "lep_low_confidence":
                self.rows[receipt.card_id].update(base="triage_review", intake_rank=3, floored=False)
                self.assertTrue(sampled.wait(3))
            return self.drive(receipt, call, health)
        with patch.object(ac5_collector, "_operator_landing", side_effect=observe):
            run = ac5_collector.collect_run(self.client, "fictional-two-phase", after_deadline,
                                             roster=(ordinary, smoke, lep))
        row = run.observations[-1]
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[row.intake_id], 3)
        self.assertEqual(dict(row.after_pass)[row.intake_id], 2)
        self.assertEqual(qualifier.check_priority(run, {r.intake_id: r.priority for r in run.observations}), [])

    def test_correctly_sorted_but_unpromoted_native_refusal_is_reported(self):
        fixture = next(f for f in qualifier.fixtures() if f.group == "model_refusal")
        def serve_ordinary_rank(conn, *, tenant_id):
            page = self.read_queue(conn, tenant_id=tenant_id)
            for row in page.rows:
                row.intake_rank = 3
            return page
        with patch.object(api, "read_queue", side_effect=serve_ordinary_rank):
            run = ac5_collector.collect_run(self.client, "fictional-no-promotion",
                                             self.drive, roster=[fixture])
        row = run.observations[0]
        self.assertEqual(row.outcome, "native_refusal")
        failures = qualifier.check_priority(run, {row.intake_id: row.priority})
        self.assertTrue(any("expected effective rank 1" in reason for reason in failures))

    def test_native_refusal_fixture_cannot_credit_an_http_failure(self):
        fixture = next(item for item in qualifier.fixtures() if item.group == "model_refusal")

        def wrong_provider(receipt, call, health):
            call.group = "http_failure"
            return self.drive(receipt, call, health)

        run = ac5_collector.collect_run(
            self.client, "fictional-wrong-refusal", wrong_provider, roster=(fixture,),
        )
        with TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            ac5_collector.write_transcript(path, [run])
            [restored] = qualifier.transcript(path)
        [row] = restored.observations
        self.assertEqual((row.outcome, row.http_status), ("http_5xx", 503))
        self.assertEqual(row.operator_raw, fixture.text)
        self.assertIn("provider outcome differs", qualifier.check_case(fixture, row))

    def test_waits_for_the_operator_landing_while_the_pass_is_running(self):
        fixture = next(item for item in qualifier.fixtures() if item.group == "model_refusal")

        def drive_with_late_pass_end(receipt, call, health):
            facts = self.drive(receipt, call, health)
            self.assertTrue(self.landing_seen.wait(2))
            self.pass_end = ac5_collector.time.monotonic_ns()
            return facts

        observe = ac5_collector._operator_landing

        def capture(*args):
            observed = observe(*args)
            self.landing_seen.set()
            return observed

        with patch.object(ac5_collector, "_operator_landing", side_effect=capture):
            run = ac5_collector.collect_run(
                self.client, "fictional-early", drive_with_late_pass_end, roster=(fixture,),
            )
        [row] = run.observations
        self.assertLessEqual(row.visible_ns, self.pass_end)
        self.assertEqual(row.outcome, "native_refusal")

    def test_elapsed_probe_without_a_new_failure_record_cannot_count(self):
        fixture = qualifier.fixtures()[-1]

        def unretripped(receipt, call, health):
            self.assertEqual(health.admit(), (True, True))
            self.rows[receipt.card_id]["base"] = "triage_review"
            return {"causes": {"first_progress"}}

        [row] = ac5_collector.collect_run(
            self.client, "fictional-unretripped", unretripped, roster=(fixture,),
        ).observations
        self.assertEqual((row.breaker, row.disposition), ("half_open", "admitted"))
        self.assertNotEqual(row.outcome, "recovery_probe_failed")
        self.assertIsNotNone(qualifier.check_case(fixture, row))

    def test_queue_first_page_does_not_count_an_omitted_record_as_seen(self):
        self.queue_limit = 200
        fixture = qualifier.fixtures()[0]
        for index in range(self.queue_limit):
            response = self.client.post(
                "/api/reports", json={"content_text": f"{fixture.text} Earlier case {index}."},
            )
            self.rows[response.json()["card_id"]]["base"] = "triage_review"
        [row] = ac5_collector.collect_run(
            self.client, "fictional-window", self.drive, roster=(fixture,),
            observation_seconds=0.01, poll_seconds=0.001,
        ).observations
        page = self.client.get("/api/console/queue", params={"limit": 201, "after": 200}).json()
        self.assertEqual((page["total"], len(page["rows"])), (201, 200))
        self.assertIsNone(row.visible_ns)
        self.assertIsNotNone(qualifier.check_case(fixture, row))

    def test_missing_queue_row_and_misrouted_fault_stay_observed_as_failures(self):
        fixtures = (qualifier.fixtures()[0], qualifier.fixtures()[-1])

        def wrong_drive(receipt, call, health):
            self.drop.add(receipt.card_id)
            return {"causes": {"refusal"}}

        run = ac5_collector.collect_run(
            self.client, "fictional-missing", wrong_drive, roster=fixtures,
            observation_seconds=0.01, poll_seconds=0.001,
        )
        self.assertEqual(len(run.observations), 2)
        for fixture, row in zip(fixtures, run.observations, strict=True):
            self.assertIsNone(row.visible_ns)
            self.assertIsNone(row.operator_id)
            self.assertIsNotNone(qualifier.check_case(fixture, row))
