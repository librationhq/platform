"""Fictional lapsed-ask terminal behavior through the worker and state engine."""

import json
import pathlib
import shutil
import tempfile
import unittest
from contextlib import contextmanager, nullcontext
from types import SimpleNamespace
from unittest.mock import patch

from psycopg.pq import TransactionStatus

from packages.spine import page_delivery, ride_back, worker
from packages.spine.proof import export as proof_export
from packages.spine.tests.local_tsa import _generate_local_tsa

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-000000000002"
ASK = "00000000-0000-4000-8000-000000000003"
ACTIVE = ("active", "work_done", "protect_complete", "none", None)
CLOSED = ("closed_unverified", "closed_unverified", "protect_complete", "none", None)


class FictionalStore:
    """A cursor double for one already-lapsed fictional follow-up."""

    def __init__(self):
        self.synthetic = True
        self.tenant = TENANT
        self.state = ACTIVE
        self.ask_state = "lapsed"
        self.events = []
        self.order = []
        self.rows = []
        self.rowcount = 0
        self.closed = False
        # #690 slice one: the waiting-alarm read's two answers, and whether
        # the act's transaction-level try on the web door's lock is held
        self.alarm_waits = False
        self.door_busy = False
        self.door_held = False
        self.connection = self
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            # a savepoint inside the open transaction (#690: the seal's
            # payload is computed in one before the door's lock is tried)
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
            # a transaction-level lock goes with its transaction (#690)
            self.door_held = False

    def execute(self, sql, args=()):
        self.rows = []
        if sql == "SELECT spine.current_tenant()":
            self.rows = [(self.tenant,)]
        elif sql.startswith("SELECT synthetic FROM spine.tenants"):
            if args != (TENANT,):
                raise AssertionError(f"eligibility used the wrong scope: {args}")
            if sql.endswith("FOR SHARE"):
                if self.info.transaction_status != TransactionStatus.INTRANS:
                    raise AssertionError("the eligibility lock is outside the write transaction")
                self.order.append("tenant lock")
            self.rows = [(self.synthetic,)]
        elif sql.startswith("SELECT card_id::text, base FROM spine.cards"):
            if self.state[:3] == ("active", "verified_resolved", "protect_complete"):
                self.rows = [(CARD, "active")]
        elif sql.startswith("SELECT c.card_id::text, n.ask_id::text"):
            if self.state == ACTIVE and self.ask_state == "lapsed":
                self.rows = [(CARD, ASK)]
        elif sql.startswith("SELECT c.card_id::text FROM spine.cards c"):
            # which of these cards has an event that waits for the fold:
            # `_seal` is stubbed, so whatever this store holds still waits
            self.rows = [(CARD,)] if self.events else []
        elif sql.startswith("SELECT a.ask_id, a.card_id, a.report_id"):
            if self.info.transaction_status != TransactionStatus.INTRANS:
                raise AssertionError("newest ask recheck is outside the write transaction")
            self.rows = [(
                ASK, CARD, CARD, CARD, "access.entrance",
                self.ask_state, None, None, None, None, "fake", "token",
            )]
        elif sql.startswith("SELECT CASE WHEN payload->>'leaf_source'"):
            if args != (TENANT, CARD):
                raise AssertionError(f"selection used the wrong scope: {args}")
            # This fixture predates the routing-source proof, so it owes no link.
            self.rows = [(None,)]
        elif sql.startswith("SELECT base, resolve, protect, overlay"):
            self.order.append("card lock")
            self.rows = [self.state + (False,)]
        elif sql.startswith(("SELECT audience_idx, status", "SELECT state, audience_idx")):
            return
        elif sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self.rows = [(False,)]
        elif sql.startswith("SELECT pg_try_advisory_xact_lock_shared("):
            # #690 slice one: the act's try on the web door's channel lock,
            # inside the write transaction, never a wait
            if self.info.transaction_status != TransactionStatus.INTRANS:
                raise AssertionError("the door's lock is tried outside the act's transaction")
            self.order.append("door try")
            self.door_held = not self.door_busy
            self.rows = [(self.door_held,)]
        elif sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            if not self.door_held:
                raise AssertionError("the queue is read without the door's lock")
            self.order.append("alarm read")
            self.rows = [(self.alarm_waits,)]
        elif sql.startswith("UPDATE spine.cards SET base"):
            self.order.append("write card")
            self.state = args[:5]
            self.rowcount = 1
        elif sql.startswith("INSERT INTO spine.event_staging"):
            self.order.append("stage proof")
            self.events.append((args[2], json.loads(args[3])))
        else:
            raise AssertionError(f"unrecognized statement: {sql}")

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return self.rows[:]


class FictionalTerminalEligibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tsa_dir = tempfile.mkdtemp(prefix="libration-rb-elig-")
        cls.addClassCleanup(shutil.rmtree, cls._tsa_dir, True)
        _generate_local_tsa(cls._tsa_dir)
        cls.ca_pem = pathlib.Path(cls._tsa_dir, "ca.crt").read_bytes()

    def setUp(self):
        if not hasattr(self, "ca_pem"):
            tsa_dir = tempfile.mkdtemp(prefix="libration-rb-elig-")
            self.addCleanup(shutil.rmtree, tsa_dir, True)
            _generate_local_tsa(tsa_dir)
            self.ca_pem = pathlib.Path(tsa_dir, "ca.crt").read_bytes()
        self.store = FictionalStore()
        for name, result in (
            ("_handoff", {}), ("_expire", {}), ("_sweep", {}), ("_seal", {}),
            ("_draft_work_orders", {}), ("sweep_stale", {}), ("_mark_beat", None),
            # issue #634: the appeal clock's organ, stubbed like its siblings
            ("_appeal_clock", {}),
            # issue #528: the record request's clock organ, the same
            ("_record_request_clock", {}),
            # issue #854: the institutional retention organ, the same
            ("_retention_clock", {}),
            # Phase 3 [P1]: serious-event TTL expiry organ, the same
            ("_expire_serious_event_modes", []),
            # 3_Engineering.md §8 (harm-risk paging): the page lane runs any-hour harm-risk checks, the same
            ("_page_lane", {}),
            ("complete_recalls", 0), ("_corrected", {}), ("_verdict_errors", []),
            ("rest_holds", []), ("active_correction_holds", []),
            ("_stop_requested", False),
        ):
            self.enterContext(patch.object(worker, name, return_value=result))
        self.enterContext(patch.object(page_delivery, "beat", return_value={}))
        self.verify = self.enterContext(
            patch.object(proof_export, "verify_export", return_value=worker.VerifyResult(True, None, "GREEN")))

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
        self.checkpoint = self.enterContext(
            patch.object(worker, "_checkpoint_over", return_value="fictional-checkpoint"))

    def beat(self):
        out = worker.beat(self.store, tenant_id=TENANT, sign=lambda value: value,
                          trusted_ca_pem=self.ca_pem)
        self.assertEqual(out["errors"], {})
        return out["terminal"]

    def test_configured_off_keeps_the_lapsed_ask_then_restoration_closes_it_once(self):
        self.assertEqual(ride_back.closable(self.store, TENANT), {CARD: ASK})
        self.store.synthetic = False
        held = self.beat()
        self.assertEqual(self.store.state, ACTIVE)
        self.assertEqual(ride_back.closable(self.store, TENANT), {})
        self.assertEqual(held.get("enclosure"), "not_fictional")
        self.assertEqual(self.store.ask_state, "lapsed")
        self.assertEqual(self.store.events, [])
        self.export.assert_not_called()
        self.checkpoint.assert_not_called()

        self.store.synthetic = True
        restored = self.beat()
        self.assertEqual(restored.get("closed"), 1)
        self.assertNotIn("enclosure", restored)
        self.assertEqual(self.store.state, CLOSED)
        self.assertEqual(self.store.ask_state, "lapsed")
        [(word, payload)] = self.store.events
        self.assertEqual((word, payload["ask_id"]), ("verification.unobtainable", ASK))
        self.assertEqual(self.store.order, [
            "begin", "card lock", "tenant lock", "door try", "alarm read", "write card",
            "stage proof", "commit",
        ])
        # #690 slice one: the try's lock went with the act's transaction
        self.assertFalse(self.store.door_held)
        self.assertEqual(self.beat(), {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(len(self.store.events), 1)
        self.checkpoint.assert_called_once()

    def test_setting_withdrawn_between_selection_and_close_holds_before_proof(self):
        def finish_export(*args, **kwargs):
            self.store.synthetic = False
            return worker.VerifyResult(True, None, "GREEN")

        self.verify.side_effect = finish_export
        self.assertEqual(self.beat()["held"], [
            {"card_id": CARD, "layer": "enclosure", "detail": "not_fictional"},
        ])
        self.checkpoint.assert_not_called()
        self.assertEqual((self.store.state, self.store.ask_state, self.store.events),
                         (ACTIVE, "lapsed", []))
        self.assertEqual(self.store.order, ["begin", "card lock", "tenant lock", "rollback"])

    def test_unrelated_verified_terminal_still_finishes_while_ride_back_is_off(self):
        self.store.synthetic = False
        self.store.state = ("active", "verified_resolved", "protect_complete", "none", None)
        out = self.beat()
        self.assertEqual(out["resolved"], 1)
        self.assertEqual(self.store.state[:2], ("resolved", "verified_resolved"))
        self.assertEqual(out.get("enclosure"), "not_fictional")
        self.assertNotIn("tenant lock", self.store.order)

    def test_selector_requires_the_normal_tenant_context(self):
        self.store.tenant = None
        with self.assertRaisesRegex(ValueError, "no tenant context"):
            ride_back.closable(self.store, TENANT)
