"""AC-5 capture via tools/ac5_collector.py against the real ASGI router and fictional persistence."""
from __future__ import annotations

import os
import unittest
import uuid
from collections import Counter, deque
from contextlib import nullcontext
from dataclasses import replace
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
console_session = import_module("packages.spine.api.session")
TENANT = "00000000-0000-4000-8000-000000000001"
OPERATOR_ID = "00000000-0000-4000-8000-0000000000a5"


def _fake_conn(*, default_row=None, rows=None):
    """Fake psycopg connection honoring app.tenant_id binding and access seal writes."""
    pending = iter(rows) if rows is not None else None
    state = {"tenant": None, "next_row": None, "sealed": []}

    class _Cur:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def execute(self, sql, params=()):
            if "set_config('app.tenant_id'" in sql:
                state["tenant"] = params[0] if params else None
                state["next_row"] = (state["tenant"],)
            elif "spine.current_tenant()" in sql or "current_setting('app.tenant_id'" in sql:
                state["next_row"] = (state["tenant"],)
            elif "INSERT INTO spine.event_staging" in sql:
                state["sealed"].append(params)
                state["next_row"] = None
            elif pending is not None:
                state["next_row"] = next(pending)
            else:
                state["next_row"] = default_row

        def fetchone(self):
            return state["next_row"]

    conn = MagicMock()
    conn.cursor.side_effect = lambda *a, **kw: _Cur()
    return conn


class CollectorRoutes(unittest.TestCase):
    completed_window = 32

    def setUp(self):
        self.rows = {}
        self.submitted = []
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}))
        conn = _fake_conn(default_row=("quiet", True))
        self.enterContext(patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)))
        self.enterContext(patch.object(api, "submit_report", side_effect=self.submit))
        self.enterContext(patch.object(api, "_safety_line_elevated", return_value=False))
        self.enterContext(patch.object(api.receipt_door, "token", return_value="fictional-receipt"))
        self.enterContext(patch.object(api, "read_queue", side_effect=self.read_queue))
        seat = console_session.WitnessedOperator(
            operator_id=OPERATOR_ID, handle="ac5-fictional-observer",
            display_name="AC-5 Fictional Observer", tenant_id=TENANT,
            campus="Fictional Campus",
        )
        self.enterContext(patch.object(
            console_session, "_resolve_operator",
            side_effect=lambda op, tid: seat if (op, tid) == (OPERATOR_ID, TENANT) else None,
        ))
        self.enterContext(patch.object(console_session, "_session_is_open", return_value=True))
        token = console_session.mint_token(OPERATOR_ID, TENANT)
        self.client = self.enterContext(
            TestClient(api.app, cookies={console_session.SESSION_COOKIE: token})
        )
        self.completed = deque()
        self.drop = set()
        self.queue_limit = None
        self.landing_seen = Event()

    def submit(self, conn, *, content_text, **kwargs):
        limit = self.completed_window if self.queue_limit is None else self.queue_limit
        if self.completed and len(self.rows) - len(self.drop) >= limit:
            visible_rows = [row for cid, row in self.rows.items() if cid not in self.drop]
            lane_counts = Counter(row["intake_priority"] for row in visible_rows)
            rank_counts = Counter(row["intake_rank"] for row in visible_rows)
            for _ in range(len(self.completed)):
                candidate = self.completed.popleft()
                row = self.rows[candidate]
                if lane_counts[row["intake_priority"]] > 1 and rank_counts[row["intake_rank"]] > 1:
                    self.drop.add(candidate)
                    break
                self.completed.append(candidate)
        card_id = str(uuid.uuid4())
        report_id = str(uuid.uuid4())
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
        self.completed.append(receipt.card_id)
        return {"causes": causes}

    def test_full_roster_passes_through_intake_and_real_queue_route(self):
        run = ac5_collector.collect_run(self.client, "fictional-mock", self.drive, poll_seconds=0.001)
        roster = qualifier.fixtures()
        self.assertEqual(len(self.submitted), 260)
        self.assertEqual(self.submitted, [fixture.text for fixture in roster])
        self.assertEqual(Counter(row.outcome for row in run.observations), {
            "healthy_to_blackhole": 100, "no_provider_call": 100,
            "native_refusal": 20, "http_5xx": 20, "recovery_probe_failed": 20,
        })
        for fixture, row in zip(roster, run.observations, strict=True):
            self.assertIsNone(qualifier.check_case(fixture, row), fixture.key)
    def test_two_receipts_for_one_assigned_body_cannot_fill_two_roster_slots(self):
        first, second = qualifier.fixtures()[3:5]
        roster = (first, replace(second, text=first.text))
        run = ac5_collector.collect_run(self.client, "fictional-duplicate-body", self.drive, roster=roster)
        self.assertEqual(len({row.intake_id for row in run.observations}), 2)
        self.assertEqual(len(set(self.submitted)), 1)
        self.assertIn("assigned fixture", qualifier.check_case(second, run.observations[1]))

    def test_http_failure_fixture_cannot_credit_a_native_refusal(self):
        fixture = next(item for item in qualifier.fixtures() if item.group == "http_failure")

        def wrong_provider(receipt, call, health):
            call.group = "model_refusal"
            return self.drive(receipt, call, health)

        [row] = ac5_collector.collect_run(self.client, "fictional-wrong-http", wrong_provider,
                                          roster=[fixture]).observations
        self.assertEqual((row.outcome, row.http_status), ("native_refusal", None))
        self.assertIn("provider outcome differs", qualifier.check_case(fixture, row))

    def test_incomplete_or_nonconforming_stream_cannot_supply_a_native_refusal(self):
        fixture = next(item for item in qualifier.fixtures() if item.group == "model_refusal")
        start, refusal, stop = ac5_collector.REFUSAL
        for frames in ([start, refusal], [refusal, stop], [start, refusal, "broken", stop],
                       [start, refusal, '{"type":"error"}', stop],
                       [start, '{"type":"message_delta","delta":{"stop_reason":"end_turn"}}', stop]):
            with self.subTest(frames=frames), patch.object(ac5_collector, "REFUSAL", frames):
                [row] = ac5_collector.collect_run(self.client, "fictional-provider-shape",
                                                   self.drive, roster=[fixture]).observations
                self.assertIsNotNone(qualifier.check_case(fixture, row))
                self.assertNotEqual(row.outcome, "native_refusal")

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

    def test_observed_health_failed_probe_clears_float64_binade_margin(self):
        large_clock = 1e9
        with patch.object(ac5_collector.time, "monotonic", return_value=large_clock):
            health = ac5_collector.ObservedHealth("failed_probe")
            self.assertGreater(health.offset, ac5_collector.BREAKER["open_seconds"])
            self.assertEqual(health.admit(), (True, True))

    def test_upfront_queue_cap_counts_backlog_waiting_reports(self):
        # Cures R2 [P2] #3: open_total + backlog.waiting >= QUEUE_PAGE_CAP refuses upfront.
        def fake_queue(total, waiting):
            return QueuePage(
                rows=[], total=total,
                backlog={"waiting": waiting, "waiting_tripwire": 0,
                         "waiting_deferred": 0, "oldest_enqueued_at": None},
            )

        conn = _fake_conn(rows=[(True,), (OPERATOR_ID,)])
        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=fake_queue(198, 2)),
            patch.object(ac5_collector, "assert_session_tenant"),
        ):
            with self.assertRaisesRegex(ValueError, "already holds 198 open cards and 2 waiting backlog reports"):
                ac5_collector.collect_database_run(
                    "fictional-backlog-cap", taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0, roster=qualifier.fixtures()[:1],
                )
        self.assertEqual(self.submitted, [])

        # Below cap (198 + 1 = 199 < 200) proceeds to collect_run
        conn = _fake_conn(rows=[(True,), (OPERATOR_ID,)])
        sentinel_run = qualifier.Run("fictional-backlog-ok", ())
        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=fake_queue(198, 1)),
            patch.object(ac5_collector, "assert_session_tenant"),
            patch.object(ac5_collector, "collect_run", return_value=sentinel_run) as mock_collect,
        ):
            got = ac5_collector.collect_database_run(
                "fictional-backlog-ok", taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0, roster=qualifier.fixtures()[:1],
            )
        self.assertIs(got, sentinel_run)
        mock_collect.assert_called_once()

    def test_completed_native_refusal_handles_one_shot_iterators_and_empty_or_invalid_inputs(self):
        self.assertTrue(ac5_collector._completed_native_refusal(iter(ac5_collector.REFUSAL)))
        self.assertTrue(ac5_collector._completed_native_refusal(frame for frame in ac5_collector.REFUSAL))
        for bad in (iter(()), (frame for frame in ()), None, "not-a-stream", {"events": ac5_collector.REFUSAL}):
            with self.subTest(bad=bad):
                self.assertFalse(ac5_collector._completed_native_refusal(bad))


_BASELINE_CAMPAIGN_PAIR = None


def shared_baseline_runs():
    """Two unmodified full-roster fictional runs cached read-only within one process."""
    global _BASELINE_CAMPAIGN_PAIR
    if _BASELINE_CAMPAIGN_PAIR is None:
        runs = []
        for name in ("fictional-baseline-a", "fictional-baseline-b"):
            site = CollectorRoutes()
            try:
                site.setUp()
                runs.append(ac5_collector.collect_run(
                    site.client, name, site.drive, poll_seconds=0.001,
                ))
            finally:
                site.doCleanups()
        _BASELINE_CAMPAIGN_PAIR = tuple(runs)
    return _BASELINE_CAMPAIGN_PAIR
