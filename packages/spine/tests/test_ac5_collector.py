"""AC-5 capture via tools/ac5_collector.py against the real ASGI router and fictional persistence."""
from __future__ import annotations

import os
import re
import sqlite3
import time
import unittest
import uuid
from collections import Counter, deque
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from importlib import import_module
from threading import Event, Lock, Thread
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from psycopg import pq

from packages.spine import roles
from packages.spine.console.queue import QueuePage
from packages.spine.intake.damper import priority_of
from packages.spine.understand.client import ProviderHTTPError
from packages.spine.understand.contracts import Abstained
from tools import ac5_collector, ac5_qualification as qualifier


api = import_module("packages.spine.api.app")
console_session = import_module("packages.spine.api.session")
TENANT = "00000000-0000-4000-8000-000000000001"
OPERATOR_ID = "00000000-0000-4000-8000-0000000000a5"


class FictionalCard(dict):
    """Advance the stored card revision independently of the queue projection."""
    revision = 1

    def __setitem__(self, key, value):
        if key == "base" and self.get(key) != value:
            self.revision += 1
        super().__setitem__(key, value)

    def update(self, *args, **values):
        for key, value in dict(*args, **values).items():
            self[key] = value


def _fake_conn(*, default_row=None, rows=None, tenant=None):
    """Fake psycopg connection honoring app.tenant_id binding and access seal writes."""
    pending = iter(rows) if rows is not None else None
    state = {"tenant": tenant, "next_row": None, "sealed": []}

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
            elif "SELECT EXISTS" in sql and "FROM spine.operator_roles" in sql:
                state["next_row"] = (False,)
            elif "INSERT INTO spine.event_staging" in sql:
                state["sealed"].append(params)
                state["next_row"] = None
            elif pending is not None:
                state["next_row"] = next(pending)
            else:
                state["next_row"] = default_row

        def fetchone(self):
            return state["next_row"]

    conn = MagicMock(autocommit=True, closed=False, broken=False)
    conn.info.transaction_status = pq.TransactionStatus.IDLE
    conn.cursor.side_effect = lambda *a, **kw: _Cur()
    return conn


def _relational_seat_conn(*, tenants, operators, operator_roles, tenant=TENANT):
    """In-memory SQLite-backed connection executing real SQL against spine.{tenants,operators,operator_roles}."""
    db = sqlite3.connect(":memory:", check_same_thread=False)
    db.execute("CREATE TABLE tenants (tenant_id TEXT PRIMARY KEY, synthetic INTEGER NOT NULL)")
    db.execute(
        "CREATE TABLE operators ("
        "tenant_id TEXT NOT NULL, operator_id TEXT NOT NULL, "
        "handle TEXT NOT NULL, active INTEGER NOT NULL)"
    )
    db.execute(
        "CREATE TABLE operator_roles ("
        "tenant_id TEXT NOT NULL, handle TEXT NOT NULL, role TEXT NOT NULL)"
    )
    db.executemany(
        "INSERT INTO tenants (tenant_id, synthetic) VALUES (?, ?)",
        [(tid, int(bool(synth))) for tid, synth in tenants],
    )
    db.executemany(
        "INSERT INTO operators (tenant_id, operator_id, handle, active) VALUES (?, ?, ?, ?)",
        [(tid, oid, handle, int(bool(active))) for tid, oid, handle, active in operators],
    )
    db.executemany(
        "INSERT INTO operator_roles (tenant_id, handle, role) VALUES (?, ?, ?)",
        operator_roles,
    )
    db.commit()
    state = {"tenant": tenant, "rows": [], "executed": []}

    class _Cur:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def execute(self, sql, params=()):
            state["executed"].append(sql)
            if "set_config('app.tenant_id'" in sql:
                state["tenant"] = params[0] if params else None
                state["rows"] = [(state["tenant"],)]
                return
            if "spine.current_tenant()" in sql or "current_setting('app.tenant_id'" in sql:
                state["rows"] = [(state["tenant"],)]
                return
            if "INSERT INTO spine.event_staging" in sql:
                state["rows"] = []
                return
            translated = sql.replace("spine.", "").replace("::text", "")
            if isinstance(params, dict):
                translated = re.sub(r"%\(([^)]+)\)s", r":\1", translated)
                rows = db.execute(translated, params).fetchall()
            else:
                translated = translated.replace("%s", "?")
                rows = db.execute(translated, params or ()).fetchall()
            if rows and (
                "SELECT synthetic" in sql or sql.lstrip().upper().startswith("SELECT EXISTS")
            ):
                rows = [(bool(rows[0][0]),)]
            state["rows"] = rows

        def fetchone(self):
            return state["rows"][0] if state["rows"] else None

        def fetchall(self):
            return list(state["rows"])

    class _Conn:
        executed = state["executed"]

        def cursor(self, *a, **kw):
            return _Cur()

        def close(self):
            db.close()

    return _Conn()


class CollectorRoutes(unittest.TestCase):
    completed_window = 200

    def setUp(self):
        self.rows = {}
        self.submitted = []
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}))
        conn = _fake_conn(default_row=("quiet", True))
        shield_conn = _fake_conn(tenant=TENANT)
        self.enterContext(patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)))
        self.enterContext(patch.object(
            api._console_api, "_shield_conn", side_effect=lambda: nullcontext(shield_conn),
        ))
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
        self.commit_lock = Lock()
        self.step_store = {}
        self.completed = deque()
        self.enterContext(patch.object(ac5_collector, "_unavailable_evidence", self.evidence_window))
        self.drop = set()
        self.queue_limit = None
        self.landing_seen = Event()

    @contextmanager
    def evidence_window(self, receipts):
        # This fictional store can hold a stable snapshot across the public GET.
        # The PostgreSQL driver samples independent read-committed transactions.
        with self.commit_lock:
            def steps():
                return {r.report_id: self.step_store.get(r.report_id, ("pending", None)) for r in receipts}

            def disposition(receipt):
                row = self.rows.get(receipt.card_id)
                if row and row["report_id"] == receipt.report_id:
                    return row["report_id"], row["card_id"], row["base"], str(row.revision)

            yield ac5_collector.SourceReader(steps, disposition)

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
        self.rows[card_id] = FictionalCard({"card_id": card_id, "report_id": report_id,
                              "content_text": content_text,
                              "intake_priority": tier, "intake_rank": 1 if tier == "tripwire_lexicon" else 3,
                              "floored": False,
                              "base": "received"})
        return {"disposition": "admitted", "card_id": card_id, "report_id": report_id}

    def read_queue(self, conn, *, tenant_id):
        rows = sorted(self.rows.values(), key=lambda row: row["intake_rank"])
        visible = [row for row in rows if row["card_id"] not in self.drop]
        page = visible[:200 if self.queue_limit is None else self.queue_limit]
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
                    self.assertTrue(call.started.wait(60))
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
        with self.commit_lock:
            source = "native_refusal" if "refusal" in causes else "outage"
            assigned = None
            if causes & {"refusal", "breaker_open", "first_progress", "transport_error"}:
                assigned = source, str(uuid.uuid4())
                self.step_store[receipt.report_id] = assigned
            row.update(base="triage_review", floored=True,
                       intake_rank=1 if "refusal" in causes else outage_rank[row["intake_priority"]])
            self.completed.append(receipt.card_id)
        return {"causes": causes, "assigned_evidence": assigned}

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

    def _absent_post_pass(self, *, close_before=False, during=None):
        ordinary, tripwire, lep = qualifier.fixtures()[:3]
        landed = []
        original = ac5_collector._operator_landing

        def observe_landing(*args):
            result = original(*args)
            row = result[1]
            if row.get("content_text") == lep.text:
                self.assertEqual(row["intake_rank"], 2)
                card = self.rows[row["card_id"]]
                landed.append(card)
                self.drop.add(row["card_id"])
                if close_before:
                    card["base"] = "closed_not_campus"
            return result

        def page(conn, *, tenant_id):
            data = self.read_queue(conn, tenant_id=tenant_id)
            if landed and during:
                during(landed[0])
            return data

        with (patch.object(ac5_collector, "_operator_landing", side_effect=observe_landing),
              patch.object(api, "read_queue", side_effect=page)):
            run = ac5_collector.collect_run(self.client, "fictional-departure", self.drive,
                                            roster=(ordinary, tripwire, lep))
        row = run.observations[-1]
        self.assertNotIn(row.intake_id, dict(row.after_pass))
        self.assertEqual(len(row.after_dispositions), 2)
        failures = qualifier.check_priority(run, {r.intake_id: r.priority for r in run.observations})
        return row, failures

    def test_disappearance_alone_does_not_prove_handling(self):
        row, failures = self._absent_post_pass()
        self.assertEqual([fact[2] for fact in row.after_dispositions], ["triage_review"] * 2)
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("unknown order, missing post-pass receipt", failures[0])

    def test_handling_overlapping_the_public_page_stays_unknown(self):
        row, failures = self._absent_post_pass(during=lambda card: card.update(base="closed_not_campus"))
        self.assertEqual([fact[2] for fact in row.after_dispositions], ["triage_review", "closed_not_campus"])
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("unknown order, card revision overlapped", failures[0])

    def test_reopened_and_reclosed_card_is_not_a_stable_departure(self):
        def reopen_and_close(card):
            card["base"] = "triage_review"
            card["base"] = "closed_not_campus"

        row, failures = self._absent_post_pass(close_before=True, during=reopen_and_close)
        self.assertEqual([fact[2] for fact in row.after_dispositions], ["closed_not_campus"] * 2)
        self.assertNotEqual(row.after_dispositions[0][3], row.after_dispositions[1][3])
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("unknown order, card revision overlapped", failures[0])

    def test_terminal_disposition_cannot_establish_an_unseen_effective_rank(self):
        ordinary, tripwire, lep = qualifier.fixtures()[:3]
        landing = Event()
        original = ac5_collector._operator_landing

        def observe(*args):
            result = original(*args)
            if result[1].get("content_text") == lep.text:
                self.assertEqual(result[1]["intake_rank"], 3)
                landing.set()
            return result

        def drive(receipt, call, health):
            card = self.rows[receipt.card_id]
            if card["content_text"] != lep.text:
                return self.drive(receipt, call, health)
            card.update(base="triage_review", intake_rank=3)
            self.assertTrue(landing.wait(3))
            facts = self.drive(receipt, call, health)
            card["base"] = "closed_not_campus"
            self.drop.add(receipt.card_id)
            return facts

        with patch.object(ac5_collector, "_operator_landing", side_effect=observe):
            run = ac5_collector.collect_run(self.client, "fictional-before-promotion", drive,
                                            roster=(ordinary, tripwire, lep))
        row = run.observations[-1]
        self.assertEqual(row.landing_evidence, (("pending", None), ("pending", None)))
        self.assertEqual([fact[2] for fact in row.after_dispositions], ["closed_not_campus"] * 2)
        failures = qualifier.check_priority(run, {r.intake_id: r.priority for r in run.observations})
        self.assertTrue(any("unknown order, missing post-pass receipt" in reason for reason in failures), failures)

    def _ratify_visible_lep(self, *, displayed_rank, promotion=None):
        ordinary, tripwire, lep = qualifier.fixtures()[:3]
        shown = []
        refusal = ("native_refusal", "fictional-later-refusal")

        @contextmanager
        def source(receipts):
            receipt = receipts[-1]
            if promotion == "before" and len(shown) == 1 and len(receipts) > 1:
                self.step_store[receipt.report_id] = refusal
            with self.evidence_window(receipts) as read:
                yield read

        def page(conn, *, tenant_id):
            result = self.read_queue(conn, tenant_id=tenant_id)
            target = next((r for r in result.rows if r.content_text == lep.text), None)
            if target is None or target.base != "triage_review":
                return result
            if shown:
                card = self.rows[str(target.card_id)]
                card["base"] = "triaged"
                if promotion == "during":
                    self.step_store[str(target.report_id)] = refusal
                # Keep the page sorted so the grade needs this receipt's actual obligation.
                target.intake_rank = displayed_rank
                result.rows.sort(key=lambda r: r.intake_rank)
            shown.append(target.intake_rank)
            return result

        with patch.object(api, "read_queue", side_effect=page):
            run = ac5_collector.collect_run(self.client, "fictional-ratification-rank", self.drive,
                                            roster=(ordinary, tripwire, lep), evidence_window=source)
        row = run.observations[-1]
        self.assertEqual(shown, [2, displayed_rank])
        self.assertEqual(dict(row.after_pass)[row.intake_id], displayed_rank)
        self.assertEqual([fact[2] for fact in row.after_dispositions], ["triage_review", "triaged"])
        self.assertNotEqual(row.after_dispositions[0][3], row.after_dispositions[1][3])
        return row, qualifier.check_priority(run, {r.intake_id: r.priority for r in run.observations})

    def test_visible_ratification_does_not_excuse_an_incorrect_rank(self):
        row, failures = self._ratify_visible_lep(displayed_rank=3)
        self.assertEqual(row.after_evidence, (row.final_evidence, row.final_evidence))
        self.assertEqual(len(failures), 1, failures)
        self.assertIn(f"expected effective rank 2 for {row.intake_id}, observed 3", failures[0])

    def test_visible_ratification_with_an_overlapping_promotion_leaves_rank_unknown(self):
        row, failures = self._ratify_visible_lep(displayed_rank=2, promotion="during")
        self.assertEqual([fact[0] for fact in row.after_evidence], ["outage", "native_refusal"])
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("unknown order, source commit overlapped", failures[0])

    def test_a_promotion_committed_before_the_post_pass_page_earns_rank_one(self):
        row, failures = self._ratify_visible_lep(displayed_rank=1, promotion="before")
        self.assertEqual(row.final_evidence[0], "outage")
        self.assertEqual([fact[0] for fact in row.after_evidence], ["native_refusal"] * 2)
        self.assertEqual(failures, [])

    def test_an_already_promoted_receipt_cannot_remain_at_rank_two(self):
        row, failures = self._ratify_visible_lep(displayed_rank=2, promotion="before")
        self.assertEqual([fact[0] for fact in row.after_evidence], ["native_refusal"] * 2)
        self.assertEqual(len(failures), 1, failures)
        self.assertIn(f"expected effective rank 1 for {row.intake_id}, observed 2", failures[0])

    def test_lep_lands_before_outage_then_earns_rank_two_on_a_fresh_page(self):
        # Ruling 264: an LEP card that lands on its deadline owes rank 2 from
        # its first actionable page onward; landing at rank 3 must fail.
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
        failures = qualifier.check_priority(run, {r.intake_id: r.priority for r in run.observations})
        self.assertEqual(failures, [
            f"{run.run_id}/{lep.key}: expected effective rank 2 for {row.intake_id}, observed 3",
        ])

    def test_committed_step_overlapping_the_exact_queue_get_leaves_order_unknown(self):
        first = qualifier.fixtures()[:3]
        refused = next(f for f in qualifier.fixtures() if f.group == "model_refusal")
        allowed, recorded, ready = Event(), Event(), Event()

        def drive(receipt, call, health):
            if call.group == "model_refusal":
                self.rows[receipt.card_id].update(base="triage_review", intake_rank=3)
                ready.set()
                self.assertTrue(allowed.wait(3))
            facts = self.drive(receipt, call, health)
            if call.group == "model_refusal":
                recorded.set()
            return facts

        def queue(conn, *, tenant_id):
            page = self.read_queue(conn, tenant_id=tenant_id)
            if ready.is_set() and not recorded.is_set():
                allowed.set()
                self.assertTrue(recorded.wait(3))
            return page

        @contextmanager
        def window(receipts):
            receipt = receipts[-1]
            if self.rows[receipt.card_id]["content_text"] != refused.text:
                with self.evidence_window(receipts) as read:
                    yield read
            else:
                self.assertTrue(ready.wait(3))

                def steps():
                    return {r.report_id: self.step_store.get(r.report_id, ("pending", None)) for r in receipts}

                def disposition(target):
                    row = self.rows.get(target.card_id)
                    if row and row["report_id"] == target.report_id:
                        return row["report_id"], row["card_id"], row["base"], str(row.revision)

                yield ac5_collector.SourceReader(steps, disposition)

        with patch.object(api, "read_queue", side_effect=queue):
            run = ac5_collector.collect_run(self.client, "fictional-overlap", drive,
                                            roster=(*first, refused), evidence_window=window)
        row = run.observations[-1]
        self.assertIsNone(qualifier.check_case(refused, row))
        self.assertEqual(row.landing_evidence, (("pending", None), row.final_evidence))
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[row.intake_id], 3)
        self.assertEqual(dict(row.after_pass)[row.intake_id], 1)
        failures = qualifier.check_priority(run, {r.intake_id: r.priority for r in run.observations})
        self.assertEqual(failures, [f"{run.run_id}/{refused.key}: unknown order, "
                                    "source commit overlapped the public page observation"])

    def test_a_newly_committed_refusal_on_a_waiting_receipt_changes_its_owed_rank(self):
        ordinary, smoke, lep = qualifier.fixtures()[:3]

        def drive(receipt, call, health):
            if self.rows[receipt.card_id]["content_text"] == lep.text:
                waiting = next(row for row in self.rows.values() if row["content_text"] == ordinary.text)
                with self.commit_lock:
                    # A separately committed step arrives on the older card.
                    # Its public projection still shows the earlier ordinary rank.
                    self.step_store[waiting["report_id"]] = ("native_refusal", str(uuid.uuid4()))
            return self.drive(receipt, call, health)

        run = ac5_collector.collect_run(self.client, "fictional-waiting-refusal", drive,
                                        roster=(ordinary, smoke, lep))
        first, _, last = run.observations
        self.assertEqual(first.final_evidence[0], "outage")
        self.assertEqual([side[0] for side in last.prior_sources[first.intake_id]], ["native_refusal", "native_refusal"])
        failures = qualifier.check_priority(run, {r.intake_id: r.priority for r in run.observations})
        self.assertTrue(any(f"expected effective rank 1 for {first.intake_id}, observed 3" in reason
                            for reason in failures))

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

    def test_split3_queue_order_adversarial_hardening(self):
        ordinary, smoke, lep = qualifier.fixtures()[:3]
        run = ac5_collector.collect_run(
            self.client, "fictional-split3-hardening", self.drive, roster=(ordinary, smoke, lep),
        )
        reports = {r.intake_id: r.priority for r in run.observations}
        self.assertEqual(qualifier.check_priority(run, reports), [])
        r0, r1, r2 = run.observations

        # Bool rank (True == 1), whitespace-padded receipt/card_id, case-dup receipt, malformed polling/priority.
        cases = {
            "bool_rank_in_landing": replace(run, observations=(
                r0, replace(r1, observed_ranks=tuple(True if rk == 1 else rk for rk in r1.observed_ranks)), r2,
            )),
            "whitespace_intake_card_id_on_terminal": replace(run, observations=(
                r0, r1, replace(r2, intake_card_id=" " + r2.intake_card_id, after_pass=()),
            )),
            "whitespace_disposition_base": replace(run, observations=(
                r0, r1, replace(r2, after_pass=(), after_dispositions=(
                    (r2.intake_id, r2.intake_card_id, "   ", "1"),
                    (r2.intake_id, r2.intake_card_id, "   ", "1"),
                )),
            )),
            "case_duplicate_receipt_in_after_pass": replace(run, observations=(
                r0, r1, replace(r2, after_pass=(*r2.after_pass, (r2.intake_id.upper(), 2))),
            )),
            "non_list_polling_pages": replace(run, observations=(
                replace(r0, polling_pages="bad"), r1, r2,
            )),
            "non_list_priority_pairs": replace(run, priority="bad"),
            "unhashable_priority_id": replace(run, priority=(
                qualifier.Priority("tripwire", [], r0.intake_id, r1.observed_queue),
            )),
        }
        for label, bad_run in cases.items():
            with self.subTest(adversarial=label):
                self.assertTrue(qualifier.check_priority(bad_run, reports), f"{label} must fail closed")

        # Malformed polling_pages / priority / NaN in transcript() raise ValueError cleanly.
        with TemporaryDirectory() as tmp:
            for label, raw in (
                ("nan_json", '{"runs":[{"run_id":"r","observations":[{"arrival_ns":NaN}]}]}'),
                ("bad_polling_type", '{"runs":[{"run_id":"r","observations":[{"polling_pages":"bad"}]}]}'),
                ("bad_poll_item", '{"runs":[{"run_id":"r","observations":[{"polling_pages":[123]}]}]}'),
                ("bad_priority_type", '{"runs":[{"run_id":"r","observations":[],"priority":"bad"}]}'),
                ("bad_priority_item", '{"runs":[{"run_id":"r","observations":[],"priority":[123]}]}'),
            ):
                with self.subTest(bad_json=label):
                    p = Path(tmp) / f"{label}.json"
                    p.write_text(raw, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        qualifier.transcript(p)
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

    def test_collect_database_run_excludes_shield_seats_when_shield_uuid_sorts_first(self):
        """Ruling 140: shield_officer/shield_backup with lower random UUIDs must never be
        picked for operational console routes, while same-handle shield grants on another
        tenant must not exclude this tenant's operational seat."""
        other_tenant = "00000000-0000-4000-8000-000000000002"
        shield_officer_id = "00000000-0000-4000-8000-000000000001"
        shield_backup_id = "00000000-0000-4000-8000-000000000002"
        inactive_ops_id = "00000000-0000-4000-8000-000000000003"
        ops_id = "00000000-0000-4000-8000-000000000099"
        conn = _relational_seat_conn(
            tenants=[(TENANT, True), (other_tenant, True)],
            operators=[
                (TENANT, shield_officer_id, "shield-officer", True),
                (TENANT, shield_backup_id, "shield-backup", True),
                (TENANT, inactive_ops_id, "retired-ops", False),
                (TENANT, ops_id, "dean-rivera", True),
            ],
            operator_roles=[
                (TENANT, "shield-officer", "shield_officer"),
                (TENANT, "shield-backup", "shield_backup"),
                (TENANT, "dean-rivera", "approver"),
                # Rival tenant shield grant on the same handle must not leak across tenants.
                (other_tenant, "dean-rivera", "shield_officer"),
            ],
        )
        self.addCleanup(conn.close)
        seats_by_id = {
            (shield_officer_id, TENANT): console_session.WitnessedOperator(
                operator_id=shield_officer_id, handle="shield-officer",
                display_name="Shield Officer (fictional)", tenant_id=TENANT,
                campus="Fictional Campus",
            ),
            (shield_backup_id, TENANT): console_session.WitnessedOperator(
                operator_id=shield_backup_id, handle="shield-backup",
                display_name="Shield Backup (fictional)", tenant_id=TENANT,
                campus="Fictional Campus",
            ),
            (ops_id, TENANT): console_session.WitnessedOperator(
                operator_id=ops_id, handle="dean-rivera",
                display_name="Dean Rivera (fictional)", tenant_id=TENANT,
                campus="Fictional Campus",
            ),
        }
        empty_queue = QueuePage(
            rows=[], total=0,
            backlog={"waiting": 0, "waiting_tripwire": 0,
                     "waiting_deferred": 0, "oldest_enqueued_at": None},
        )
        seen_clients = []
        sentinel_run = qualifier.Run("fictional-non-shield-seat", ())

        def capture_collect(client, _run_id, _drive, **_kwargs):
            seen_clients.append(client.cookies.get(console_session.SESSION_COOKIE))
            return sentinel_run

        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api._console_api, "_shield_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=empty_queue),
            patch.object(
                console_session, "_resolve_operator",
                side_effect=lambda op, tid: seats_by_id.get((op, tid)),
            ),
            patch.object(ac5_collector, "collect_run", side_effect=capture_collect) as mock_collect,
        ):
            got = ac5_collector.collect_database_run(
                "fictional-non-shield-seat", taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0, roster=qualifier.fixtures()[:1],
            )
        self.assertIs(got, sentinel_run)
        mock_collect.assert_called_once()
        self.assertEqual(len(seen_clients), 1)
        verified = console_session._verify_token(seen_clients[0])
        self.assertIsNotNone(verified)
        self.assertEqual((verified["op"], verified["tid"]), (ops_id, TENANT))
        seat_queries = [sql for sql in conn.executed if "FROM spine.operators" in sql]
        self.assertEqual(len(seat_queries), 1)
        self.assertIn(roles.SHIELD_SEATS_CORRELATED, seat_queries[0])

    def test_collect_database_run_refuses_shield_only_tenant_before_intake(self):
        """A fictional tenant with only active shield seats (and no active operational seat)
        must raise ValueError upfront before reading the queue or submitting any report."""
        shield_officer_id = "00000000-0000-4000-8000-000000000001"
        shield_backup_id = "00000000-0000-4000-8000-000000000002"
        inactive_ops_id = "00000000-0000-4000-8000-000000000099"
        conn = _relational_seat_conn(
            tenants=[(TENANT, True)],
            operators=[
                (TENANT, shield_officer_id, "shield-officer", True),
                (TENANT, shield_backup_id, "shield-backup", True),
                (TENANT, inactive_ops_id, "dean-rivera", False),
            ],
            operator_roles=[
                (TENANT, "shield-officer", "shield_officer"),
                (TENANT, "shield-backup", "shield_backup"),
                (TENANT, "dean-rivera", "approver"),
            ],
        )
        self.addCleanup(conn.close)
        seats_by_id = {
            (shield_officer_id, TENANT): console_session.WitnessedOperator(
                operator_id=shield_officer_id, handle="shield-officer",
                display_name="Shield Officer (fictional)", tenant_id=TENANT,
                campus="Fictional Campus",
            ),
            (shield_backup_id, TENANT): console_session.WitnessedOperator(
                operator_id=shield_backup_id, handle="shield-backup",
                display_name="Shield Backup (fictional)", tenant_id=TENANT,
                campus="Fictional Campus",
            ),
        }
        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api._console_api, "_shield_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(
                console_session, "_resolve_operator",
                side_effect=lambda op, tid: seats_by_id.get((op, tid)),
            ),
            patch.object(api, "read_queue", side_effect=AssertionError("queue must not be read")) as mock_queue,
            patch.object(ac5_collector, "collect_run", side_effect=AssertionError("collect_run must not run")) as mock_collect,
        ):
            with self.assertRaisesRegex(
                ValueError,
                "active non-shield operator seat on the fictional test tenant",
            ):
                ac5_collector.collect_database_run(
                    "fictional-shield-only", taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0, roster=qualifier.fixtures()[:1],
                )
        self.assertEqual(self.submitted, [])
        mock_queue.assert_not_called()
        mock_collect.assert_not_called()

    def test_source_chronology_cli_exits_nonzero_when_missing_reads_exist(self):
        import io
        from contextlib import redirect_stdout
        base_runs = list(shared_baseline_runs())
        third = ac5_collector.collect_run(self.client, "fictional-missing-read-cli", self.drive, poll_seconds=0.001)
        stripped = replace(third.observations[0], landing_evidence=(None, None))
        mutated = replace(third, observations=(stripped, *third.observations[1:]))
        with TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"
            ac5_collector.write_transcript(path, [*base_runs, mutated])
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = qualifier.main(["--observations", str(path), "--source-chronology"])
        self.assertEqual(rc, 1)
        payload = __import__("json").loads(buf.getvalue())
        self.assertGreater(payload["source_chronology"][-1]["missing_reads"], 0)

    def test_nonactionable_poll_and_sub_effective_rank_never_credit_comparisons(self):
        ordinary, tripwire, lep = qualifier.fixtures()[:3]
        refused_lep = next(f for f in qualifier.fixtures()
                           if f.group == "model_refusal" and f.priority == "lep")
        run = ac5_collector.collect_run(
            self.client, "fictional-comparison-bypasses", self.drive,
            roster=(ordinary, tripwire, lep, refused_lep), poll_seconds=0.001,
        )
        r0, r1, r2, r3 = run.observations
        reports = {r.intake_id: r.priority for r in run.observations}

        # (a) Tripwire shared with ordinary ONLY on a non-actionable received poll,
        # isolated on actionable landing and later pages -> must NOT credit comparison.
        poll = qualifier.PollPage(
            r1.arrival_ns,
            ((r1.intake_id, 1), (r0.intake_id, 3)),
            (("pending", None), ("pending", None)),
            {r0.intake_id: r0.landing_evidence},
            (r1.intake_id, r1.intake_card_id, "received", False),
        )
        isolated_tripwire = replace(
            r1, polling_pages=(poll,),
            observed_queue=(r1.intake_id,), observed_ranks=(1,), prior_sources={},
        )
        r2_no_t = replace(
            r2,
            observed_queue=tuple(k for k in r2.observed_queue if k != r1.intake_id),
            observed_ranks=tuple(rk for k, rk in zip(r2.observed_queue, r2.observed_ranks) if k != r1.intake_id),
            prior_sources={k: v for k, v in (r2.prior_sources or {}).items() if k != r1.intake_id},
            after_pass=tuple((k, rk) for k, rk in r2.after_pass if k != r1.intake_id),
            after_prior_sources={k: v for k, v in (r2.after_prior_sources or {}).items() if k != r1.intake_id},
        )
        r3_no_t = replace(
            r3,
            observed_queue=tuple(k for k in r3.observed_queue if k != r1.intake_id),
            observed_ranks=tuple(rk for k, rk in zip(r3.observed_queue, r3.observed_ranks) if k != r1.intake_id),
            prior_sources={k: v for k, v in (r3.prior_sources or {}).items() if k != r1.intake_id},
            after_pass=tuple((k, rk) for k, rk in r3.after_pass if k != r1.intake_id),
            after_prior_sources={k: v for k, v in (r3.after_prior_sources or {}).items() if k != r1.intake_id},
        )
        failures_a = qualifier.check_priority(
            replace(run, observations=(r0, isolated_tripwire, r2_no_t, r3_no_t), priority=()),
            reports,
        )
        self.assertTrue(
            any(f"missing priority comparison for {r1.intake_id}" in msg for msg in failures_a),
            failures_a,
        )

        # (b) model_refusal LEP (effective_rank=1) shown beside ordinary ONLY at outage
        # rank 2 on landing, isolated as a singleton at rank 1 on after_pass -> must fail.
        outage = ("outage", "fictional-early-outage-r3")
        r3_outage_then_singleton = replace(
            r3,
            polling_pages=(),
            observed_queue=(r1.intake_id, r3.intake_id, r2.intake_id, r0.intake_id),
            observed_ranks=(1, 2, 2, 3),
            landing_evidence=(outage, outage),
            after_pass=((r3.intake_id, 1),),
            after_prior_sources={},
        )
        failures_b = qualifier.check_priority(
            replace(run, observations=(r0, r1, r2, r3_outage_then_singleton), priority=()),
            reports,
        )
        self.assertTrue(
            any(f"missing priority comparison for {r3.intake_id}" in msg for msg in failures_b),
            failures_b,
        )

    def test_malformed_after_dispositions_unhashable_intake_forged_poll_base_and_bad_json_fail_closed(self):
        ordinary, tripwire, lep = qualifier.fixtures()[:3]
        run = ac5_collector.collect_run(
            self.client, "fictional-p1-3-p2", self.drive,
            roster=(ordinary, tripwire, lep), poll_seconds=0.001,
        )
        r0, r1, r2 = run.observations
        reports = {r.intake_id: r.priority for r in run.observations}

        # [P1]-3: malformed/missing/wrong-card after_dispositions & whitespace intake_card_id
        # fail closed even when own_ranks is non-empty on after_pass.
        for label, mutated_r2 in (
            ("missing_dispositions", replace(r2, after_dispositions=None)),
            ("empty_dispositions", replace(r2, after_dispositions=())),
            ("wrong_card_disposition", replace(r2, after_dispositions=(
                (r2.intake_id, "wrong-card", "triage_review", "1"),
                (r2.intake_id, "wrong-card", "triage_review", "1"),
            ))),
            ("whitespace_card_id", replace(r2, intake_card_id=" " + r2.intake_card_id)),
        ):
            with self.subTest(case=label):
                failures = qualifier.check_priority(
                    replace(run, observations=(r0, r1, mutated_r2), priority=()),
                    reports,
                )
                self.assertTrue(
                    any("missing or invalid post-pass card disposition" in msg for msg in failures),
                    failures,
                )

        # [P2]-1: unhashable row.intake_id with after_pass present fails closed without TypeError.
        bad_intake = replace(r2, intake_id=["unhashable-id"])
        failures_unhashable = qualifier.check_priority(
            replace(run, observations=(r0, r1, bad_intake), priority=()),
            reports,
        )
        self.assertTrue(failures_unhashable)

        # [P2]-2: forged actionable base in poll.current[2] fails closed.
        for forged_base in ("triage_review", "triaged", "closed_not_campus", "bogus_base"):
            with self.subTest(forged_base=forged_base):
                bad_poll = qualifier.PollPage(
                    r2.arrival_ns,
                    ((r2.intake_id, 3),),
                    (("pending", None), ("pending", None)),
                    {},
                    (r2.intake_id, r2.intake_card_id, forged_base, False),
                )
                failures_poll = qualifier.check_priority(
                    replace(run, observations=(r0, r1, replace(r2, polling_pages=(bad_poll,))), priority=()),
                    reports,
                )
                self.assertTrue(
                    any("earlier poll lacks a matching nonactionable receipt" in msg for msg in failures_poll),
                    failures_poll,
                )

        # [P2]-3: truncated/malformed HTTP 200 JSON in _sample_page does not raise JSONDecodeError.
        fake_response = MagicMock(is_success=True)
        fake_response.json.side_effect = __import__("json").JSONDecodeError("truncated", "{", 1)
        fake_client = MagicMock()
        fake_client.get.return_value = fake_response
        _at, rows, page, _ev, _prior = ac5_collector._sample_page(
            fake_client, [ac5_collector.Receipt("c-1", "r-1")], ac5_collector._unavailable_evidence,
        )
        self.assertEqual(rows, [])
        self.assertIsNone(page)

    def test_collect_database_run_retires_with_bounded_window_and_drains_on_exit(self):
        def fake_queue(total, waiting):
            return QueuePage(
                rows=[], total=total,
                backlog={"waiting": waiting, "waiting_tripwire": 0,
                         "waiting_deferred": 0, "oldest_enqueued_at": None},
            )

        retired = []

        def record_retire(_client, receipt, _intake, _row, *, require_fictional):
            require_fictional()
            retired.append(receipt.card_id)

        # Case 1: 0 pre-existing open cards, 3 observations stay open during the run
        # (so joint queue rank pairs are observed) and are drained in finally:.
        conn = _fake_conn(rows=[(True,), (OPERATOR_ID,), (True,), (True,), (True,)])
        mid_run_retired = []

        def fake_collect_3(_client, run_id, _drive, *, after_observation, **_kwargs):
            for idx in range(3):
                after_observation(ac5_collector.Receipt(f"c{idx}", f"r{idx}"), {}, {})
                mid_run_retired.append(list(retired))
            return qualifier.Run(run_id, ())

        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=fake_queue(0, 0)),
            patch.object(ac5_collector, "assert_session_tenant"),
            patch.object(ac5_collector, "_retire_card", side_effect=record_retire),
            patch.object(ac5_collector, "collect_run", side_effect=fake_collect_3),
        ):
            ac5_collector.collect_database_run(
                "fictional-window-clean", taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0, roster=qualifier.fixtures()[:3],
            )
        self.assertEqual(mid_run_retired, [[], [], []])
        self.assertEqual(retired, ["c0", "c1", "c2"])

        # Case 2: 197 pre-existing open cards (3 slots below 200 cap); 4 observations
        # retire FIFO as soon as open + unretired reaches 200, then drain remaining 2 on exit.
        retired.clear()
        mid_run_retired.clear()
        conn = _fake_conn(rows=[(True,), (OPERATOR_ID,), (True,), (True,), (True,), (True,)])

        def fake_collect_4(_client, run_id, _drive, *, after_observation, **_kwargs):
            for idx in range(4):
                after_observation(ac5_collector.Receipt(f"k{idx}", f"p{idx}"), {}, {})
                mid_run_retired.append(list(retired))
            return qualifier.Run(run_id, ())

        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=fake_queue(197, 0)),
            patch.object(ac5_collector, "assert_session_tenant"),
            patch.object(ac5_collector, "_retire_card", side_effect=record_retire),
            patch.object(ac5_collector, "collect_run", side_effect=fake_collect_4),
        ):
            ac5_collector.collect_database_run(
                "fictional-window-cap", taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0, roster=qualifier.fixtures()[:4],
            )
        self.assertEqual(mid_run_retired, [[], [], ["k0"], ["k0", "k1"]])
        self.assertEqual(retired, ["k0", "k1", "k2", "k3"])

        # Case 3: If the campus turns non-fictional before exit retirement, fail closed
        # and retire zero cards.
        retired.clear()
        conn = _fake_conn(rows=[(True,), (OPERATOR_ID,), (False,)])
        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=fake_queue(0, 0)),
            patch.object(ac5_collector, "assert_session_tenant"),
            patch.object(ac5_collector, "_retire_card", side_effect=record_retire),
            patch.object(ac5_collector, "collect_run", side_effect=fake_collect_3),
        ):
            with self.assertRaisesRegex(ValueError, "fictional test tenant"):
                ac5_collector.collect_database_run(
                    "fictional-window-real", taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0, roster=qualifier.fixtures()[:3],
                )
        self.assertEqual(retired, [])

    def test_collect_database_run_retire_failure_keeps_card_and_drains_past_transient_errors_until_wall1(self):
        def fake_queue(total, waiting):
            return QueuePage(
                rows=[], total=total,
                backlog={"waiting": waiting, "waiting_tripwire": 0,
                         "waiting_deferred": 0, "oldest_enqueued_at": None},
            )

        # Case 1: Transient RuntimeError in retire_if_needed must NOT drop the card
        # from the queue; finally: retries it and drains remaining buffered cards
        # past a transient RuntimeError on another card.
        attempts = []
        retired = []

        def flaky_retire(_client, receipt, _intake, _row, *, require_fictional):
            require_fictional()
            attempts.append(receipt.card_id)
            if receipt.card_id == "k0" and attempts.count("k0") == 1:
                raise RuntimeError("transient retire_if_needed failure")
            if receipt.card_id == "k1":
                raise RuntimeError("transient finally drain failure")
            retired.append(receipt.card_id)

        conn = _fake_conn(rows=[(True,), (OPERATOR_ID,), (True,), (True,), (True,), (True,)])

        def fake_collect_3_at_cap(_client, run_id, _drive, *, after_observation, **_kwargs):
            for idx in range(3):
                after_observation(ac5_collector.Receipt(f"k{idx}", f"p{idx}"), {}, {})
            return qualifier.Run(run_id, ())

        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=fake_queue(197, 0)),
            patch.object(ac5_collector, "assert_session_tenant"),
            patch.object(ac5_collector, "_retire_card", side_effect=flaky_retire),
            patch.object(ac5_collector, "collect_run", side_effect=fake_collect_3_at_cap),
        ):
            with self.assertRaisesRegex(RuntimeError, "transient retire_if_needed failure"):
                ac5_collector.collect_database_run(
                    "fictional-transient-retry", taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0, roster=qualifier.fixtures()[:3],
                )
        # k0 failed in retire_if_needed (index 2 hit cap=200), stayed in unretired,
        # was retried in finally: and succeeded; k1 raised transient RuntimeError in
        # finally: without preventing k2 from being drained.
        self.assertEqual(attempts, ["k0", "k0", "k1", "k2"])
        self.assertEqual(retired, ["k0", "k2"])

        # Case 2: When collect_run succeeds, a transient RuntimeError during finally:
        # still drains all remaining cards and then re-raises the RuntimeError.
        attempts.clear()
        retired.clear()
        conn = _fake_conn(rows=[(True,), (OPERATOR_ID,), (True,), (True,), (True,)])

        def fail_first_in_drain(_client, receipt, _intake, _row, *, require_fictional):
            require_fictional()
            attempts.append(receipt.card_id)
            if receipt.card_id == "s0":
                raise RuntimeError("transient post-success drain failure")
            retired.append(receipt.card_id)

        def fake_collect_3_clean(_client, run_id, _drive, *, after_observation, **_kwargs):
            for idx in range(3):
                after_observation(ac5_collector.Receipt(f"s{idx}", f"r{idx}"), {}, {})
            return qualifier.Run(run_id, ())

        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=fake_queue(0, 0)),
            patch.object(ac5_collector, "assert_session_tenant"),
            patch.object(ac5_collector, "_retire_card", side_effect=fail_first_in_drain),
            patch.object(ac5_collector, "collect_run", side_effect=fake_collect_3_clean),
        ):
            with self.assertRaisesRegex(RuntimeError, "transient post-success drain failure"):
                ac5_collector.collect_database_run(
                    "fictional-post-success-transient", taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0, roster=qualifier.fixtures()[:3],
                )
        self.assertEqual(attempts, ["s0", "s1", "s2"])
        self.assertEqual(retired, ["s1", "s2"])

        # Case 3: Wall-1 non-fictional tenant ValueError aborts the finally: drain
        # immediately without attempting remaining cards (even after an earlier failure).
        attempts.clear()
        retired.clear()
        conn = _fake_conn(rows=[(True,), (OPERATOR_ID,), (True,), (False,)])

        def record_before_wall1(_client, receipt, _intake, _row, *, require_fictional):
            attempts.append(receipt.card_id)
            require_fictional()
            retired.append(receipt.card_id)

        def fake_collect_then_fail(_client, run_id, _drive, *, after_observation, **_kwargs):
            for idx in range(3):
                after_observation(ac5_collector.Receipt(f"w{idx}", f"q{idx}"), {}, {})
            raise RuntimeError("body error before drain")

        with (
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=fake_queue(0, 0)),
            patch.object(ac5_collector, "assert_session_tenant"),
            patch.object(ac5_collector, "_retire_card", side_effect=record_before_wall1),
            patch.object(ac5_collector, "collect_run", side_effect=fake_collect_then_fail),
        ):
            with self.assertRaisesRegex(RuntimeError, "body error before drain"):
                ac5_collector.collect_database_run(
                    "fictional-wall1-abort", taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0, roster=qualifier.fixtures()[:3],
                )
        # w0 retired while fictional, w1 hit Wall-1 ValueError, w2 was NEVER attempted.
        self.assertEqual(attempts, ["w0", "w1"])
        self.assertEqual(retired, ["w0"])


class CollectorSqlContracts(unittest.TestCase):
    """Zero-DB SQL contract witnesses for #2635 items 2-4 in tools/ac5_collector.py."""

    _CANONICAL_UUID_REGEX = (
        r"\A([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
        r"|[0-9a-f]{32}"
        r"|\{[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\}"
        r"|\{[0-9a-f]{32}\})\Z"
    )

    @staticmethod
    def _compact_sql(sql: str) -> str:
        return " ".join(sql.split())

    def test_assigned_step_binds_not_dispatched_and_card_deadline(self):
        sql = self._compact_sql(ac5_collector._ASSIGNED_STEP)
        match = re.search(r"a\.output->>'cause'\s+IN\s*\(([^)]+)\)", sql)
        self.assertIsNotNone(match, "missing a.output->>'cause' IN (...) clause in _ASSIGNED_STEP")
        causes = set(re.findall(r"'([^']+)'", match.group(1)))
        self.assertEqual(
            causes,
            {
                "refusal",
                "breaker_open",
                "first_progress",
                "hard_timeout",
                "transport_error",
                "not_dispatched",
                "card_deadline",
            },
        )

    def test_assigned_step_excludes_quarantine_on_deg_and_s_and_orders_deterministically(self):
        sql = self._compact_sql(ac5_collector._ASSIGNED_STEP)
        lateral_end = sql.index(") d ON a.output->>'cause' <> 'refusal'")
        lateral_sql = sql[:lateral_end]
        outer_sql = sql[lateral_end:]

        for label, fragment, alias in (
            ("lateral deg", lateral_sql, "deg"),
            ("outer s", outer_sql, "s"),
        ):
            with self.subTest(scope=label):
                self.assertIn("NOT EXISTS ( SELECT 1 FROM spine.staging_quarantine q", fragment)
                self.assertIn(f"q.tenant_id = {alias}.tenant_id", fragment)
                self.assertIn(f"q.staging_row->>'staging_id' = {alias}.staging_id::text", fragment)
                self.assertIn(
                    f"CASE WHEN q.staging_row->>'staging_id' ~* '{self._CANONICAL_UUID_REGEX}' "
                    f"THEN (q.staging_row->>'staging_id')::uuid END ) = {alias}.staging_id",
                    fragment,
                )

        self.assertRegex(outer_sql, r"ORDER BY s\.staging_seq ASC\s+LIMIT 1\s*$")

    def test_committed_source_excludes_quarantine_and_orders_by_staging_seq_not_created_at(self):
        sql = self._compact_sql(ac5_collector._COMMITTED_SOURCE)
        self.assertIn("NOT EXISTS ( SELECT 1 FROM spine.staging_quarantine q", sql)
        self.assertIn("q.tenant_id = s.tenant_id", sql)
        self.assertIn("q.staging_row->>'staging_id' = s.staging_id::text", sql)
        self.assertIn(
            f"CASE WHEN q.staging_row->>'staging_id' ~* '{self._CANONICAL_UUID_REGEX}' "
            "THEN (q.staging_row->>'staging_id')::uuid END ) = s.staging_id",
            sql,
        )
        # Quarantine guard must apply outside the (abstained OR degraded) branch so both arms are covered.
        self.assertGreater(
            sql.index("NOT EXISTS ( SELECT 1 FROM spine.staging_quarantine q"),
            sql.index("jsonb_array_length(s.payload->'steps_degraded') >= 4"),
        )
        self.assertIn(
            "ORDER BY r.report_id, (s.literal = 'understand.abstained') DESC, s.staging_seq ASC, s.staging_id",
            sql,
        )
        self.assertNotIn("s.created_at", sql)

    def test_quarantine_uuid_regex_matches_canonical_forms_and_rejects_malformed_values(self):
        pattern = re.compile(self._CANONICAL_UUID_REGEX, re.IGNORECASE)
        sample = uuid.UUID("a1b2c3d4-e5f6-4789-8abc-def012345678")
        for valid in (
            str(sample),
            str(sample).upper(),
            sample.hex,
            sample.hex.upper(),
            f"{{{sample}}}",
            f"{{{str(sample).upper()}}}",
            f"{{{sample.hex}}}",
            f"{{{sample.hex.upper()}}}",
        ):
            with self.subTest(valid=valid):
                self.assertIsNotNone(pattern.search(valid))
        for invalid in (
            "",
            "not-a-uuid",
            f" {sample}",
            f"{sample} ",
            f"{sample}\n",
            f"{{{sample}",
            f"{sample}}}",
            "0" * 31,
            "0" * 33,
            "g" * 32,
        ):
            with self.subTest(invalid=invalid):
                self.assertIsNone(pattern.search(invalid))


@contextmanager
def ticking_clock():
    """The collector's clock, a microsecond on at every reading: arrivals and landings keep their order, and how slow
    this machine is never enters a measured time. A landing looked for in vain for 60 real seconds is given up."""
    lock = Lock()
    state = {"ns": 10**12, "sought_since": time.monotonic(), "slept": False}

    def monotonic_ns():
        with lock:
            state["ns"] += 1000
            if not state["slept"]:
                state["sought_since"] = time.monotonic()
            state["slept"] = False
            return state["ns"]

    def monotonic():
        with lock:
            state["ns"] += 1000
            if time.monotonic() - state["sought_since"] > 60:
                state["ns"] += 60 * 10**9
            return state["ns"] / 10**9

    def sleep(seconds):
        time.sleep(seconds)
        with lock:
            state["slept"] = True

    with patch.object(ac5_collector, "time", SimpleNamespace(
            monotonic=monotonic, monotonic_ns=monotonic_ns, sleep=sleep)):
        yield


_BASELINE_CAMPAIGN_PAIR = None


def shared_baseline_runs():
    """Two unmodified full-roster fictional runs cached read-only within one process."""
    global _BASELINE_CAMPAIGN_PAIR
    if _BASELINE_CAMPAIGN_PAIR is None:
        runs = []
        for name in ("fictional-baseline-a", "fictional-baseline-b"):
            site = CollectorRoutes()
            site.completed_window = 10
            try:
                site.setUp()
                with ticking_clock():
                    runs.append(ac5_collector.collect_run(
                        site.client, name, site.drive, poll_seconds=0.001,
                    ))
            finally:
                site.doCleanups()
        _BASELINE_CAMPAIGN_PAIR = tuple(runs)
    return _BASELINE_CAMPAIGN_PAIR
