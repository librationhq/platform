"""Fail-first zero-DB witnesses for #2118: worker._terminal() locked belt predicates.

Drives `worker.beat()` (public entry point) and `correction.issue_correction()`
against an in-memory transaction/lock-enforcing store double (no database) to
prove that every terminal committer (`reterminalize`, `reopen_verdict_error`,
`resolve_pending_proof`, `seal_proof`, `close_unverified`) re-verifies its
store-side hold predicate INSIDE `commit_action`'s transaction under the card
row lock, and that `issue_correction()` acquires the conflicting card row lock
before reading `spine.events` or staging.
"""
from __future__ import annotations

import json
import pathlib
import shutil
import tempfile
import unittest
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

from psycopg.pq import TransactionStatus

from packages.spine import page_delivery, ride_back, worker
from packages.spine.notify import correction
from packages.spine.proof import export as proof_export
from packages.spine.tests.local_tsa import _generate_local_tsa

TENANT = "00000000-0000-4000-8000-000000002118"
CARD = "00000000-0000-4000-8000-000000002119"
CORR_1 = "00000000-0000-4000-8000-00000000211a"
CORR_2 = "00000000-0000-4000-8000-00000000211b"
EVENT_1 = "00000000-0000-4000-8000-00000000211c"
NOTICE_1 = "00000000-0000-4000-8000-00000000211d"
ASK_1 = "00000000-0000-4000-8000-00000000211e"
ASK_2 = "00000000-0000-4000-8000-00000000211f"
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


class LockedTerminalStore:
    """In-memory connection/cursor double enforcing transaction and card-lock order."""

    def __init__(self, state):
        self.tenant = TENANT
        self.synthetic = True
        self.state = state  # (base, resolve, protect, overlay, prior_terminal)
        self.audiences = []  # [(idx, status), ...]
        self.notices = []    # [(state, idx), ...]
        self.dispatched_notice = False
        self.ask_id = ASK_1
        self.ask_state = "lapsed"
        self.machine_selection = None
        self.event_exists = True
        self.events = []
        self.staged_sqls = []
        self.order = []
        self.rows = []
        self.rowcount = 0
        self.closed = False
        self.card_locked = False
        self.connection = self
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            state, events = self.state, self.events[:]
            try:
                yield
            except BaseException:
                self.state, self.events = state, events
                raise
            return
        self.info.transaction_status = TransactionStatus.INTRANS
        state, events = self.state, self.events[:]
        self.order.append("begin")
        try:
            yield
        except BaseException:
            self.state, self.events = state, events
            self.order.append("rollback")
            raise
        else:
            self.order.append("commit")
        finally:
            self.info.transaction_status = TransactionStatus.IDLE
            self.card_locked = False

    def execute(self, sql, args=()):
        self.rows = []
        if sql == "SELECT spine.current_tenant()":
            self.rows = [(self.tenant,)]
        elif sql.startswith("SELECT synthetic FROM spine.tenants"):
            if sql.endswith("FOR SHARE"):
                if self.info.transaction_status != TransactionStatus.INTRANS:
                    raise AssertionError("tenant lock outside transaction")
                self.order.append("tenant lock")
            self.rows = [(self.synthetic,)]
        elif sql.startswith("SELECT card_id::text, base FROM spine.cards"):
            if (self.state[0] in ("active", "resolved_pending_proof")
                    and self.state[1] == "verified_resolved"
                    and self.state[2] == "protect_complete"):
                self.rows = [(CARD, self.state[0])]
        elif sql.startswith("SELECT c.card_id::text, n.ask_id::text"):
            if (self.state[:3] == ("active", "work_done", "protect_complete")
                    and self.ask_state == "lapsed"):
                self.rows = [(CARD, self.ask_id)]
        elif sql.startswith("SELECT a.ask_id, a.card_id, a.report_id"):
            if self.info.transaction_status == TransactionStatus.INTRANS:
                self.order.append("newest_ask belt")
            self.rows = [(
                self.ask_id, CARD, EVENT_1, EVENT_1, "access.entrance",
                self.ask_state, None, None, NOW, NOW, "fake", "token-1",
            )]
        elif sql.startswith("SELECT card_id::text FROM spine.cards WHERE tenant_id = %s AND base = 'reopened_for_correction'"):
            if self.state[0] == "reopened_for_correction":
                self.rows = [(CARD,)]
        elif sql.startswith("SELECT c.card_id::text FROM spine.cards c WHERE c.tenant_id = %s AND c.base = 'reopened_for_correction'"):
            if (self.state[0] == "reopened_for_correction"
                    and self.state[4] == "closed_not_campus"
                    and not self.dispatched_notice):
                self.rows = [(CARD,)]
        elif sql.startswith("SELECT 1 FROM spine.cards c WHERE c.tenant_id = %s AND c.card_id = %s AND c.base = 'reopened_for_correction'"):
            if self.info.transaction_status != TransactionStatus.INTRANS or not self.card_locked:
                raise AssertionError("BACK_TO_TRIAGE belt ran without card lock in transaction")
            self.order.append("back_to_triage belt")
            if (self.state[0] == "reopened_for_correction"
                    and self.state[4] == "closed_not_campus"
                    and not self.dispatched_notice):
                self.rows = [(1,)]
        elif sql.startswith("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR "):
            if self.info.transaction_status != TransactionStatus.INTRANS:
                raise AssertionError("card lock outside transaction")
            self.card_locked = True
            self.order.append("card lock")
            self.rows = [(1,)]
        elif sql.startswith("SELECT event_id, card_id FROM spine.events WHERE event_id = %s"):
            self.order.append("event exists")
            if self.event_exists:
                self.rows = [(EVENT_1, CARD)]
        elif sql.startswith("SELECT notice_id FROM spine.notices WHERE notice_id = %s"):
            self.order.append("notice exists")
            self.rows = [(NOTICE_1,)]
        elif sql.startswith("SELECT s.graph_release_ref"):
            if not self.card_locked:
                raise AssertionError("the notice's approval was read without the card lock")
            self.order.append("notice approved")
            self.rows = [("fictional-graph/v1", "criteria/v1", {}, None)]
        elif sql.startswith("SELECT CASE WHEN payload->>'leaf_source'"):
            if self.info.transaction_status == TransactionStatus.INTRANS:
                self.order.append("source belt")
            self.rows = [(self.machine_selection,)]
        elif sql.startswith("SELECT base, resolve, protect, overlay"):
            if self.info.transaction_status != TransactionStatus.INTRANS:
                raise AssertionError("card lock outside transaction")
            self.card_locked = True
            self.order.append("card lock")
            self.rows = [self.state + (False,)]
        elif sql.startswith("SELECT audience_idx, status"):
            self.rows = list(self.audiences)
        elif sql.startswith("SELECT state, audience_idx"):
            self.rows = list(self.notices)
        elif sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self.rows = [(False,)]
        elif sql.startswith("SELECT pg_try_advisory_xact_lock_shared("):
            self.rows = [(True,)]
        elif sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self.rows = [(False,)]
        elif sql.startswith("UPDATE spine.cards SET base"):
            self.order.append("write card")
            self.state = args[:5]
            self.rowcount = 1
        elif sql.startswith("INSERT INTO spine.event_staging"):
            self.order.append("stage event")
            self.staged_sqls.append(sql)
            self.events.append((args[2] if len(args) >= 4 else "correction.issued",
                                json.loads(args[-1] if args[-1] is not None else args[-2])))
        else:
            raise AssertionError(f"unrecognized statement: {sql}")

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return self.rows[:]


class WorkerTerminalToctouTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tsa_dir = tempfile.mkdtemp(prefix="libration-toctou-unit-")
        cls.addClassCleanup(shutil.rmtree, cls._tsa_dir, True)
        _generate_local_tsa(cls._tsa_dir)
        cls.ca_pem = pathlib.Path(cls._tsa_dir, "ca.crt").read_bytes()

    def _stub_non_terminal_organs(self):
        for name, result in (
            ("_handoff", {}), ("_expire", {}), ("_sweep", {}), ("_seal", {}),
            ("_draft_work_orders", {}), ("sweep_stale", {}), ("_mark_beat", None),
            ("_appeal_clock", {}), ("_record_request_clock", {}),
            ("_retention_clock", {}), ("_expire_serious_event_modes", []),
            ("_page_lane", {"unconfigured": "calendar_window (the page fires after hours)"}),
            ("complete_recalls", 0), ("active_correction_holds", []),
            ("_stop_requested", False),
        ):
            self.enterContext(patch.object(worker, name, return_value=result))
        self.enterContext(patch.object(page_delivery, "beat", return_value={}))
        self.verify = self.enterContext(patch.object(
            proof_export, "verify_export",
            return_value=worker.VerifyResult(True, None, "GREEN"),
        ))

        def _fake_terminal_seal(conn, *, tenant_id, card_id, trusted_ca_pem=None):
            verdict = proof_export.verify_export(
                {"events": [], "card_merkle": [], "checkpoints": []},
                trusted_ca_pem=trusted_ca_pem,
            )
            return verdict, "0" * 64, set()

        self.export = self.enterContext(patch.object(
            worker, "verify_export_for_terminal_seal",
            side_effect=_fake_terminal_seal,
        ))
        self.checkpoint = self.enterContext(patch.object(
            worker, "_checkpoint_over", return_value="fictional-checkpoint",
        ))

    def _beat(self, store):
        out = worker.beat(
            store, tenant_id=TENANT, sign=lambda v: v,
            trusted_ca_pem=self.ca_pem, now=NOW,
        )
        self.assertEqual(out["errors"], {}, out)
        return out["terminal"]

    def test_reterminalize_refuses_when_issue_correction_arrives_during_export(self):
        """Concurrent issue_correction() during export/verify MUST hold reterminalize."""
        store = LockedTerminalStore(
            ("reopened_for_correction", "verified_resolved", "protect_complete", "none", "resolved"),
        )
        self._stub_non_terminal_organs()
        holds_state = {"corrections": [CORR_1], "holds": []}
        belt_seen = []

        def fake_correction_holds(conn, *, tenant_id, card_id):
            if conn.info.transaction_status == TransactionStatus.INTRANS:
                self.assertTrue(conn.card_locked, "correction_holds belt ran without card lock")
                belt_seen.append("locked")
                store.order.append("correction_holds belt")
            return list(holds_state["corrections"]), list(holds_state["holds"])

        def concurrent_issue_correction(*args, **kwargs):
            holds_state["holds"] = [{
                "correction_event_id": None, "notice_id": None,
                "reason": "correction_not_sealed", "people": 1,
            }]
            return worker.VerifyResult(True, None, "GREEN")

        self.enterContext(patch.object(worker, "correction_holds", side_effect=fake_correction_holds))
        self.verify.side_effect = concurrent_issue_correction

        out = self._beat(store)
        self.assertEqual(out["returned"], 0, "reterminalize closed card with unconfessed harm")
        self.assertEqual(out["held"], [
            {"card_id": CARD, "layer": "guard", "detail": "reterminalize"},
        ])
        self.assertEqual(store.state[0], "reopened_for_correction")
        self.assertEqual(store.events, [])
        self.assertEqual(belt_seen, ["locked"])
        self.checkpoint.assert_not_called()

    def test_reterminalize_refreshes_from_correction_under_lock(self):
        """Happy path checks correction_holds under the card lock and seals locked correction ids."""
        store = LockedTerminalStore(
            ("reopened_for_correction", "verified_resolved", "protect_complete", "none", "resolved"),
        )
        self._stub_non_terminal_organs()
        holds_state = {"corrections": [CORR_1], "holds": []}

        def fake_correction_holds(conn, *, tenant_id, card_id):
            if conn.info.transaction_status == TransactionStatus.INTRANS:
                self.assertTrue(conn.card_locked)
                store.order.append("correction_holds belt")
            return list(holds_state["corrections"]), list(holds_state["holds"])

        def second_confession_completes(*args, **kwargs):
            holds_state["corrections"] = [CORR_1, CORR_2]
            return worker.VerifyResult(True, None, "GREEN")

        self.enterContext(patch.object(worker, "correction_holds", side_effect=fake_correction_holds))
        self.verify.side_effect = second_confession_completes

        out = self._beat(store)
        self.assertEqual(out["returned"], 1)
        self.assertEqual(out["held"], [])
        self.assertEqual(store.state[0], "resolved")
        [(word, payload)] = store.events
        self.assertEqual(word, "card.reterminalized")
        self.assertEqual(payload["from_correction"], [CORR_1, CORR_2])
        self.assertLess(store.order.index("card lock"), store.order.index("correction_holds belt"))
        self.assertLess(store.order.index("correction_holds belt"), store.order.index("write card"))

    def test_reopen_verdict_error_refuses_when_notice_dispatches_during_export(self):
        """Concurrent notice dispatch during export invalidates BACK_TO_TRIAGE under lock."""
        store = LockedTerminalStore(
            ("reopened_for_correction", "in_progress", "protect_complete", "none", "closed_not_campus"),
        )
        self._stub_non_terminal_organs()
        self.enterContext(patch.object(worker, "_corrected", return_value={}))

        def dispatch_during_export(*args, **kwargs):
            # Notice dispatched and already ended (not live_notice), invalidating BACK_TO_TRIAGE.
            store.dispatched_notice = True
            return worker.VerifyResult(True, None, "GREEN")

        self.verify.side_effect = dispatch_during_export

        out = self._beat(store)
        self.assertEqual(out["returned"], 0)
        self.assertEqual(out["held"], [
            {"card_id": CARD, "layer": "guard", "detail": "reopen_verdict_error"},
        ])
        self.assertEqual(store.state[0], "reopened_for_correction")
        self.assertEqual(store.events, [])
        self.assertIn("back_to_triage belt", store.order)
        self.assertLess(store.order.index("card lock"), store.order.index("back_to_triage belt"))
        self.checkpoint.assert_not_called()

    def test_resolve_pending_proof_refuses_when_rest_hold_arrives_under_lock(self):
        """Concurrent draft_armed / recall_in_flight arriving before card lock holds at rest."""
        store = LockedTerminalStore(
            ("active", "verified_resolved", "protect_complete", "none", None),
        )
        self._stub_non_terminal_organs()
        self.enterContext(patch.object(worker, "_corrected", return_value={}))
        self.enterContext(patch.object(worker, "_verdict_errors", return_value=[]))
        locked_calls = []

        def racing_rest_holds(cur, *, tenant_id, card_id):
            if cur.info.transaction_status == TransactionStatus.INTRANS:
                self.assertTrue(cur.card_locked, "rest_holds belt ran without card lock")
                locked_calls.append("locked")
                store.order.append("rest_holds belt")
                return [{"notice_id": NOTICE_1, "state": "pending_approval", "reason": "draft_armed"}]
            return []

        self.enterContext(patch.object(worker, "rest_holds", side_effect=racing_rest_holds))

        out = self._beat(store)
        self.assertEqual(out["resolved"], 0)
        self.assertEqual(out["held"], [
            {"card_id": CARD, "layer": "rest", "detail": f"draft_armed {NOTICE_1}"},
        ])
        self.assertEqual(store.state[0], "active")
        self.assertEqual(store.events, [])
        self.assertEqual(locked_calls, ["locked"])
        self.assertLess(store.order.index("card lock"), store.order.index("rest_holds belt"))

    def test_close_unverified_refuses_when_lapsed_ask_superseded_during_export(self):
        """Concurrent newer/non-lapsed ride-back ask during export holds close_unverified."""
        store = LockedTerminalStore(
            ("active", "work_done", "protect_complete", "none", None),
        )
        self._stub_non_terminal_organs()
        self.enterContext(patch.object(worker, "_corrected", return_value={}))
        self.enterContext(patch.object(worker, "_verdict_errors", return_value=[]))
        self.enterContext(patch.object(worker, "rest_holds", return_value=[]))

        def newer_ask_during_export(*args, **kwargs):
            store.ask_id = ASK_2
            store.ask_state = "withdrawn"
            return worker.VerifyResult(True, None, "GREEN")

        self.verify.side_effect = newer_ask_during_export

        out = self._beat(store)
        self.assertNotIn("closed", out)
        self.assertEqual(out["held"], [
            {"card_id": CARD, "layer": "guard", "detail": "close_unverified"},
        ])
        self.assertEqual(store.state[0], "active")
        self.assertEqual(store.events, [])
        self.assertIn("newest_ask belt", store.order)
        self.assertLess(store.order.index("card lock"), store.order.index("newest_ask belt"))
        self.checkpoint.assert_not_called()

    def test_issue_correction_locks_card_row_before_staging(self):
        """issue_correction() must lock spine.cards before reading spine.events or staging."""
        store = LockedTerminalStore(
            ("reopened_for_correction", "verified_resolved", "protect_complete", "none", "resolved"),
        )
        is_harm = correction.issue_correction(
            store, tenant_id=TENANT, card_id=CARD, corrects_event_id=EVENT_1,
            reason="fictional guidance misdirected residents",
            actor_ref="fictional-operator",
            harmed_recipients=["fictional-member-1"],
            corrects_notice_id=NOTICE_1,
        )
        self.assertTrue(is_harm)
        self.assertEqual(store.order, [
            "begin", "card lock", "event exists", "notice exists",
            "notice approved", "stage event", "commit",
        ])
        self.assertEqual(len(store.staged_sqls), 1)
        self.assertIn("created_at", store.staged_sqls[0])
        self.assertIn("clock_timestamp()", store.staged_sqls[0])

    def test_belts_fail_closed_outside_transaction(self):
        """Every terminal belt helper must fail closed if called outside a transaction."""
        store = LockedTerminalStore(
            ("reopened_for_correction", "verified_resolved", "protect_complete", "none", "resolved"),
        )
        with self.assertRaises(RuntimeError):
            worker._rest_belt(store, TENANT, CARD, None)
        with self.assertRaises(RuntimeError):
            worker._reterminalize_belt(store, TENANT, CARD, [], None)
        with self.assertRaises(RuntimeError):
            worker._verdict_error_belt(store, TENANT, CARD, None)
        with self.assertRaises(RuntimeError):
            worker._close_unverified_belt(store, TENANT, CARD, ASK_1, set(), None)
        with self.assertRaises(RuntimeError):
            worker._source_belt(store, TENANT, CARD, set(), None)
        with self.assertRaises(RuntimeError):
            worker._active_correction_belt(store, TENANT, CARD, None)

    def test_seal_proof_checks_machine_selection_source_under_lock(self):
        """An unproved machine verification selection arriving before commit holds at source."""
        store = LockedTerminalStore(
            ("resolved_pending_proof", "verified_resolved", "protect_complete", "none", None),
        )
        self._stub_non_terminal_organs()
        self.enterContext(patch.object(worker, "_corrected", return_value={}))
        self.enterContext(patch.object(worker, "_verdict_errors", return_value=[]))
        self.enterContext(patch.object(worker, "rest_holds", return_value=[]))

        def unproved_selection_arrives(*args, **kwargs):
            store.machine_selection = EVENT_1
            return worker.VerifyResult(True, None, "GREEN")

        self.verify.side_effect = unproved_selection_arrives

        out = self._beat(store)
        self.assertEqual(out["resolved"], 0)
        self.assertEqual(out["held"], [{
            "card_id": CARD, "layer": "source",
            "detail": "the verification selection has no source proof in this export",
        }])
        self.assertEqual(store.state[0], "resolved_pending_proof")
        self.assertEqual(store.events, [])
        self.assertIn("source belt", store.order)
        self.assertLess(store.order.index("card lock"), store.order.index("source belt"))
        self.checkpoint.assert_not_called()


if __name__ == "__main__":
    unittest.main()
