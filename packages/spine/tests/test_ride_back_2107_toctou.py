"""Issue #2107 — `packages/spine/ride_back.py` unlocked `tenants.synthetic` TOCTOU.

Proves that `approve`, `_checked` (both passes of `_send_one` / `_send_open`),
`answer` (`yes`, `no`, `unsure`), and `_withdraw` all lock `spine.tenants`
`FOR SHARE` inside their committing transactions in the repository's canonical
`spine.cards` -> (`spine.ride_back_asks`) -> `spine.tenants` lock order:

  1. `FOR SHARE` (never `FOR KEY SHARE`, which does NOT conflict with
     `UPDATE spine.tenants SET synthetic = false`'s `FOR NO KEY UPDATE` lock)
     blocks and serializes against concurrent cutover flips;
  2. Locking `spine.cards` BEFORE `spine.tenants` matches `terminal_close_belt`
     and `triage/handoff`, preventing AB-BA deadlocks;
  3. Restricted non-superuser `spine_app` (NOBYPASSRLS, FORCE RLS) can acquire
     `FOR SHARE` on `spine.tenants` and complete the synthetic flow cleanly;
  4. When a concurrent cutover commits `synthetic = false`, `approve`,
     `_checked` / `send_due`, and `answer` (`yes`, `no`, `unsure`) refuse or
     withdraw cleanly with zero partial writes and zero wire transmissions.
"""
from __future__ import annotations

import os
import pathlib
import sys
import threading
import time
import unittest
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import ride_back  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
CARD = "00000000-0000-4000-8000-000000000102"
REPORT = "00000000-0000-4000-8000-000000000103"
APPROVAL = "00000000-0000-4000-8000-000000000104"
ASK = "00000000-0000-4000-8000-000000000105"
TOKEN = "00000000-0000-4000-8000-000000000106"
PHONE = "+12015550161"
PLACE = "Alder Hall north entrance"
HANDLE = "dean-rivera"
PW = "meridian-sandbox"
FIXED_NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)


class _SyntheticLockStore:
    """In-memory cursor/connection double that records SQL, transaction status,
    lock order, unlocked `spine.tenants.synthetic` reads, and mutations."""

    def __init__(self, *, synthetic: bool = True, card_exists: bool = True,
                 ask_state: str = "approved", on_tenant_lock=None):
        self.synthetic = synthetic
        self.tenant = T
        self.card_exists = card_exists
        self.ask_state = ask_state
        self.ask_answer = None
        self.ask_why = None
        self.unsure_at = None
        self.on_tenant_lock = on_tenant_lock
        self.text = ride_back.SMS.replace("{place}", PLACE)
        self.rendering_hash = ride_back._hash(self.text)
        self.statements: list[tuple[bool, str]] = []
        self.order: list[str] = []
        self.unlocked_synthetic_reads: list[str] = []
        self.locked_synthetic_reads: list[str] = []
        self.writes: list[str] = []
        self.rows: list[tuple] = []
        self.rowcount = 0
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self._tenant_locked_in_tx = False

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            yield
            return
        self.info.transaction_status = TransactionStatus.INTRANS
        self._tenant_locked_in_tx = False
        self.order.append("begin")
        try:
            yield
        except BaseException:
            self.order.append("rollback")
            raise
        else:
            self.order.append("commit")
        finally:
            self.info.transaction_status = TransactionStatus.IDLE
            self._tenant_locked_in_tx = False

    def _ask_tuple(self):
        return (
            ASK, CARD, REPORT, APPROVAL, "access.entrance",
            self.ask_state, self.ask_answer, self.ask_why,
            FIXED_NOW - timedelta(minutes=5),
            FIXED_NOW + timedelta(hours=72),
            "fictional_sms", TOKEN,
        )

    def execute(self, sql, args=()):
        in_tx = self.info.transaction_status == TransactionStatus.INTRANS
        self.statements.append((in_tx, sql))
        self.rows = []
        self.rowcount = 0

        if sql == "SELECT spine.current_tenant()":
            self.rows = [(self.tenant,)]
        elif sql.startswith("SELECT synthetic FROM spine.tenants"):
            assert "FOR KEY SHARE" not in sql, (
                "FOR KEY SHARE does not conflict with UPDATE spine.tenants SET "
                "synthetic = false (FOR NO KEY UPDATE)"
            )
            if sql.endswith("FOR SHARE"):
                assert in_tx, "FOR SHARE on spine.tenants must run inside a transaction"
                if self.on_tenant_lock is not None:
                    self.on_tenant_lock(self)
                self._tenant_locked_in_tx = True
                self.locked_synthetic_reads.append(sql)
                self.order.append("tenant lock")
            else:
                self.unlocked_synthetic_reads.append(sql)
                self.order.append("tenant unlocked read")
            self.rows = [(self.synthetic,)]
        elif sql.startswith("SELECT 1 FROM spine.cards") and sql.endswith("FOR UPDATE"):
            assert in_tx, "card FOR UPDATE must run inside a transaction"
            self.order.append("card lock")
            self.rows = [(1,)] if self.card_exists else []
        elif sql.startswith("SELECT card_id FROM spine.ride_back_asks"):
            self.rows = [(CARD,)]
        elif sql.startswith("SELECT a.ask_id, a.card_id, a.report_id") and sql.endswith("FOR UPDATE"):
            assert in_tx, "ask FOR UPDATE must run inside a transaction"
            self.order.append("ask lock")
            self.rows = [self._ask_tuple()]
        elif sql.startswith("SELECT a.ask_id, a.card_id, a.report_id"):
            self.rows = []
        elif sql.startswith("SELECT base, resolve, overlay, protect FROM spine.cards"):
            self.rows = [("active", "work_done", "none", "protect_complete")] if self.card_exists else []
        elif sql.startswith("SELECT shield_level, source_channel, reporter_ref"):
            self.rows = [("default", "member_sms", PHONE, "true")]
        elif sql.startswith("SELECT report_id FROM spine.reports"):
            self.rows = [(REPORT,)]
        elif sql.startswith("SELECT reporter_ref FROM spine.reports"):
            self.rows = [(PHONE,)]
        elif sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self.rows = [(False,)]
        elif sql.startswith("SELECT rendering_hash FROM spine.approvals"):
            self.rows = [(self.rendering_hash,)]
        elif sql.startswith("SELECT now(), t.timezone"):
            self.rows = [(FIXED_NOW, "America/Los_Angeles", None)]
        elif sql.startswith("SELECT value FROM spine.verification_params"):
            self.rows = [("72",)]
        elif sql.startswith("SELECT a.ask_id, a.card_id, a.leaf FROM spine.ride_back_asks a"):
            # _LIVE_TOKEN fast-filter
            if self.synthetic and self.ask_state in ("sent", "outcome_ambiguous"):
                self.rows = [(ASK, CARD, "access.entrance")]
            else:
                self.rows = []
        elif sql.startswith("SELECT t.synthetic, a.state IN ('sent', 'outcome_ambiguous')"):
            if not self._tenant_locked_in_tx:
                self.unlocked_synthetic_reads.append(sql)
            live = self.ask_state in ("sent", "outcome_ambiguous")
            self.rows = [(self.synthetic, live, True, False)]
        elif sql.startswith("SELECT count(*) FROM spine.ride_back_asks"):
            self.rows = [(0,)]
        elif sql.startswith("INSERT INTO spine.approvals"):
            self.writes.append("approvals")
            self.order.append("write approval")
            self.rows = [(APPROVAL,)]
        elif sql.startswith("INSERT INTO spine.ride_back_asks"):
            self.writes.append("ride_back_asks")
            self.order.append("write ask")
            self.rows = [(ASK,)]
        elif sql.startswith("INSERT INTO spine.event_staging"):
            self.writes.append("event_staging")
            self.order.append("stage event")
        elif sql.startswith("UPDATE spine.ride_back_asks SET state = 'sending'"):
            self.ask_state = "sending"
            self.writes.append("ask:sending")
            self.order.append("write sending")
            self.rowcount = 1
        elif sql.startswith("UPDATE spine.ride_back_asks SET state = %s, why = %s"):
            self.ask_state, self.ask_why = args[0], args[1]
            self.writes.append(f"ask:{args[0]}:{args[1]}")
            self.order.append(f"write {args[0]}")
            self.rowcount = 1
        elif sql.startswith("UPDATE spine.ride_back_asks SET state = %s, provider_ref"):
            self.ask_state = args[0]
            self.writes.append(f"ask:{args[0]}")
            self.order.append(f"write {args[0]}")
            self.rows = [(FIXED_NOW + timedelta(hours=72),)]
            self.rowcount = 1
        elif sql.startswith("UPDATE spine.ride_back_asks SET unsure_at"):
            self.unsure_at = FIXED_NOW
            self.writes.append("ask:unsure")
            self.order.append("write unsure")
            self.rowcount = 1
        elif sql.startswith("UPDATE spine.ride_back_asks SET state = 'answered'"):
            self.ask_state = "answered"
            self.ask_answer = args[0]
            self.writes.append(f"ask:answered:{args[0]}")
            self.order.append(f"write answered:{args[0]}")
            self.rowcount = 1
        elif sql.startswith("SELECT a.ask_id FROM spine.ride_back_asks a WHERE"):
            self.rows = [(ASK,)]
        else:
            raise AssertionError(f"unexpected SQL in double: {sql}")

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return list(self.rows)


class _DummyOpenWire:
    def __init__(self, on_open_hook=None):
        self.sent = []
        self.closed = False
        self._on_open_hook = on_open_hook

    def send(self):
        self.sent.append("sent")
        return "fake-provider-ref"

    def close(self):
        self.closed = True


class _DummyAdapter:
    wire = "fictional_sms"

    def __init__(self, on_open=None):
        self.opened = []
        self.wire_open = _DummyOpenWire()
        self._on_open = on_open

    def open(self, *, endpoint, body, client_ref):
        self.opened.append((endpoint, body, client_ref))
        if self._on_open is not None:
            self._on_open()
        return self.wire_open


class RideBackSyntheticToctouContract(unittest.TestCase):
    """Zero-DB contract & SQL-inspection tests for issue #2107."""

    def _askable_patches(self):
        return (
            patch.object(ride_back, "leaf_and_class",
                         return_value=("access.entrance", "machine", ride_back.RIDE_BACK_CLASS)),
            patch.object(ride_back, "leaf_class_and_source",
                         return_value=("access.entrance", "machine", ride_back.RIDE_BACK_CLASS,
                                       {"routing_event_id": "00000000-0000-4000-8000-000000000199"})),
            patch.object(ride_back, "_the_one_person", return_value="rb-e1"),
            patch.object(ride_back, "_consent_why", return_value={("rb-e1", "sms"): (True, None)}),
            patch.object(ride_back, "_place_of", return_value=PLACE),
            patch.object(ride_back, "stage_class_selection",
                         side_effect=lambda cur, *_a, **_kw: cur.writes.append("class_selected")),
            patch.object(ride_back, "send_frozen", return_value=[]),
            patch.object(ride_back, "_quiet", return_value=False),
        )

    def test_fictional_lock_uses_for_share_never_for_key_share(self):
        store = _SyntheticLockStore(synthetic=True)
        with store.transaction():
            with store.cursor() as cur:
                self.assertTrue(ride_back._fictional(cur, T, lock=True))
        self.assertEqual(
            store.locked_synthetic_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(store.unlocked_synthetic_reads, [])

    def test_approve_locks_tenant_for_share_in_tx_after_card_lock_zero_unlocked_reads(self):
        store = _SyntheticLockStore(synthetic=True)
        with (self._askable_patches()[0], self._askable_patches()[1],
              self._askable_patches()[2], self._askable_patches()[3],
              self._askable_patches()[4], self._askable_patches()[5]):
            out = ride_back.approve(
                store, tenant_id=T, card_id=CARD, approver_ref=HANDLE,
                reason="reporter can confirm the entrance fix",
            )
        self.assertEqual(out["state"], "approved")
        self.assertEqual(store.unlocked_synthetic_reads, [],
                         "approve must perform zero unlocked spine.tenants.synthetic reads")
        self.assertGreaterEqual(len(store.locked_synthetic_reads), 1,
                                "approve must lock spine.tenants FOR SHARE inside the transaction")
        self.assertEqual(store.order[:3], ["begin", "card lock", "tenant lock"],
                         f"approve must lock cards before tenants FOR SHARE, got {store.order}")
        self.assertLess(store.order.index("tenant lock"), store.order.index("write approval"))
        self.assertEqual(store.order[-1], "commit")

    def test_approve_refuses_mid_cutover_with_zero_writes_and_hides_missing_card(self):
        def flip_off(s):
            s.synthetic = False

        store = _SyntheticLockStore(synthetic=True, on_tenant_lock=flip_off)
        with (self._askable_patches()[0], self._askable_patches()[1],
              self._askable_patches()[2], self._askable_patches()[3],
              self._askable_patches()[4], self._askable_patches()[5]):
            with self.assertRaisesRegex(ValueError, "not_fictional"):
                ride_back.approve(
                    store, tenant_id=T, card_id=CARD, approver_ref=HANDLE,
                    reason="reporter can confirm the entrance fix",
                )
        self.assertEqual(store.writes, [], "refused approve wrote partial rows")
        self.assertEqual(store.unlocked_synthetic_reads, [])
        self.assertEqual(store.order, ["begin", "card lock", "tenant lock", "rollback"])

        missing = _SyntheticLockStore(synthetic=False, card_exists=False)
        with self.assertRaisesRegex(ValueError, "not_fictional"):
            ride_back.approve(
                missing, tenant_id=T, card_id=CARD, approver_ref=HANDLE,
                reason="reporter can confirm the entrance fix",
            )
        self.assertEqual(missing.unlocked_synthetic_reads, [])
        self.assertEqual(missing.writes, [])

    def test_checked_in_send_one_and_send_open_locks_tenant_for_share_and_withdraws_on_cutover(self):
        # 1. Positive send: BOTH T1a (before open) and T1b (_send_open) lock tenants FOR SHARE.
        store = _SyntheticLockStore(synthetic=True, ask_state="approved")
        adapter = _DummyAdapter()
        patches = self._askable_patches()
        with (patches[0], patches[2], patches[3], patches[4], patches[6], patches[7],
              patch.object(ride_back, "opened",
                           side_effect=lambda ad, **kw: ad.open(**kw))):
            outcome = ride_back._send_one(store, T, ASK, adapter, "worker-2107")
        self.assertEqual(outcome, "sent")
        self.assertEqual(store.unlocked_synthetic_reads, [],
                         "_checked must perform zero unlocked spine.tenants.synthetic reads")
        self.assertEqual(len(store.locked_synthetic_reads), 2,
                         "both T1a and T1b (_send_open) must lock spine.tenants FOR SHARE")
        # T1a: begin -> card lock -> ask lock -> tenant lock -> commit
        self.assertEqual(store.order[:5], ["begin", "card lock", "ask lock", "tenant lock", "commit"])
        # T1b: begin -> card lock -> ask lock -> tenant lock -> write sending -> commit
        self.assertEqual(store.order[5:11], [
            "begin", "card lock", "ask lock", "tenant lock", "write sending", "commit",
        ])

        # 2. Cutover flips synthetic = False between wire open (T1a) and T1b (_send_open):
        #    T1b must withdraw the ask and NEVER transition to 'sending' or call wire.send()!
        raced = _SyntheticLockStore(synthetic=True, ask_state="approved")
        raced_adapter = _DummyAdapter(on_open=lambda: setattr(raced, "synthetic", False))
        with (patches[0], patches[2], patches[3], patches[4], patches[6], patches[7],
              patch.object(ride_back, "opened",
                           side_effect=lambda ad, **kw: ad.open(**kw))):
            outcome = ride_back._send_one(raced, T, ASK, raced_adapter, "worker-2107")
        self.assertEqual(outcome, "withdrawn")
        self.assertEqual(raced.ask_state, "withdrawn")
        self.assertEqual(raced.ask_why, "not_fictional")
        self.assertEqual(raced_adapter.wire_open.sent, [],
                         "wire.send() must never run after cutover flips synthetic = false")
        self.assertTrue(raced_adapter.wire_open.closed)
        self.assertNotIn("ask:sending", raced.writes)
        self.assertEqual(raced.unlocked_synthetic_reads, [])

    def test_answer_locks_tenant_for_share_in_tx_for_all_three_words(self):
        patches = self._askable_patches()
        for word in ("unsure", "no", "yes"):
            with self.subTest(word=word):
                store = _SyntheticLockStore(synthetic=True, ask_state="sent")
                committed = []
                with (patches[0], patches[2], patches[3],
                      patch.object(ride_back, "commit_action",
                                   side_effect=lambda *_a, **_kw: committed.append(word))):
                    ok = ride_back.answer(store, tenant_id=T, token=TOKEN, word=word)
                self.assertTrue(ok)
                self.assertEqual(store.unlocked_synthetic_reads, [],
                                 f"answer({word!r}) must lock spine.tenants before receivable")
                self.assertGreaterEqual(len(store.locked_synthetic_reads), 1)
                self.assertEqual(
                    store.order[:4], ["begin", "card lock", "ask lock", "tenant lock"],
                    f"answer({word!r}) lock order wrong: {store.order}",
                )
                self.assertEqual(store.order[-1], "commit")
                if word == "unsure":
                    self.assertEqual(committed, [])
                    self.assertEqual(store.writes, ["ask:unsure"])
                else:
                    self.assertEqual(committed, [word])
                    self.assertEqual(store.writes, [f"ask:answered:{word}"])

    def test_answer_refuses_mid_cutover_with_zero_writes_for_yes_no_and_unsure(self):
        patches = self._askable_patches()
        for word in ("unsure", "no", "yes"):
            with self.subTest(word=word):
                def flip_off(s):
                    s.synthetic = False

                store = _SyntheticLockStore(synthetic=True, ask_state="sent",
                                            on_tenant_lock=flip_off)
                committed = []
                with (patches[0], patches[2], patches[3],
                      patch.object(ride_back, "commit_action",
                                   side_effect=lambda *_a, **_kw: committed.append(word))):
                    ok = ride_back.answer(store, tenant_id=T, token=TOKEN, word=word)
                self.assertFalse(ok, f"answer({word!r}) must refuse after cutover commits false")
                self.assertEqual(store.writes, [], f"answer({word!r}) wrote despite cutover refusal")
                self.assertEqual(committed, [])
                self.assertEqual(store.unlocked_synthetic_reads, [])
                self.assertEqual(store.order[:4], ["begin", "card lock", "ask lock", "tenant lock"])

    def test_withdraw_locks_tenant_for_share_in_tx_after_card_and_ask_lock(self):
        for state in ("approved", "sent"):
            with self.subTest(state=state):
                store = _SyntheticLockStore(synthetic=False, ask_state=state)
                report: dict = {}
                ride_back._withdraw(store, T, report)
                self.assertEqual(report, {"withdrawn": 1})
                self.assertEqual((store.ask_state, store.ask_why), ("withdrawn", "not_fictional"))
                self.assertEqual(store.unlocked_synthetic_reads, [])
                self.assertEqual(
                    store.order[:4], ["begin", "card lock", "ask lock", "tenant lock"],
                    f"_withdraw({state!r}) lock order wrong: {store.order}",
                )


class RideBackSyntheticToctouLivePG18(unittest.TestCase):
    """Live PG18 concurrency & restricted `spine_app` role proofs for #2107."""

    RELEASE = "ride-back-2107/v1"
    DESK = "seat-rb-2107-desk"
    STORY = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
    SLOTS = {
        "pos": ("entr-rb2107-pos", "Alder Hall north entrance", "rb2107-pos", "+12015550161"),
        "appr": ("entr-rb2107-appr", "Birch Hall east entrance", "rb2107-appr", "+12015550162"),
        "send": ("entr-rb2107-send", "Cedar Hall south entrance", "rb2107-send", "+12015550163"),
        "ans_u": ("entr-rb2107-ansu", "Dogwood Hall west entrance", "rb2107-ansu", "+12015550164"),
        "ans_n": ("entr-rb2107-ansn", "Elm Hall north entrance", "rb2107-ansn", "+12015550165"),
        "ans_y": ("entr-rb2107-ansy", "Fir Hall east entrance", "rb2107-ansy", "+12015550166"),
        "dead": ("entr-rb2107-dead", "Ginkgo Hall south entrance", "rb2107-dead", "+12015550167"),
    }

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"

        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        from packages.spine.tests import test_cascade_wire

        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.entity: dict[str, str] = {}
        cls.serial = 0

        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', %s, '2026-08-13', 'ride-back 2107 toctou campus')",
                (cls.RELEASE, "ride-back 2107 witness"),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s)",
                (T, cls.RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ride-back-2107"}'),
            )
            nodes = [(cls.DESK, "duty_seat", "Ride-back 2107 Facilities")] + [
                (e, "entrance", label) for e, label, _m, _p in cls.SLOTS.values()
            ]
            for node, kind, label in nodes:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, %s, %s, 'asserted_fact', '{\"source_document\":\"plan.pdf\"}')",
                    (T, cls.RELEASE, cls.ontology, node, kind, label),
                )
            for entrance, _label, member, phone in cls.SLOTS.values():
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                    "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) VALUES "
                    "(%s, %s, %s, 'route_to', %s, %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}', '{\"issue_class\":\"access.entrance\"}')",
                    (T, cls.RELEASE, cls.ontology, entrance, cls.DESK),
                )
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, %s, 'role', %s, 'sis.roles', %s, %s)",
                    (T, member, entrance, cls.STORY - timedelta(days=30),
                     cls.STORY - timedelta(hours=1), cls.STORY),
                )
                for channel, endpoint in (("sms", phone), ("email", f"{member}@example.edu")):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                        "endpoint, source, as_of, mirrored_at) VALUES "
                        "(%s, %s, %s, %s, 'sis.contacts', %s, %s)",
                        (T, member, channel, endpoint,
                         cls.STORY - timedelta(hours=1), cls.STORY),
                    )
            cur.execute("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                        ("America/Los_Angeles", T))
        test_cascade_wire.CascadeWire._set_quiet(cls, False)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else None

    def _set_synthetic(self, value: bool):
        self._q("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s", value, T)

    def _app_conn(self):
        """A connection bound to restricted non-superuser `spine_app` + tenant RLS."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles "
                "WHERE rolname = current_user"
            )
            role, is_super, bypass = cur.fetchone()
            self.assertEqual((role, is_super, bypass), ("spine_app", False, False))
        return conn

    def _wire(self):
        from packages.spine.tests import test_notice_page
        return test_notice_page.Adapter()

    def _mind(self):
        from packages.spine import worker
        from packages.spine.understand.health_store import DbProviderHealth

        entity, release = type(self).entity, type(self).RELEASE

        def prompts_for(_conn, card_id, step, _card_so_far, **_kw):
            return f"prompt for {step} :: {card_id}"

        def call(step, prompt, _on_progress):
            base = {"rationale": "because", "confidence": 0.9}
            where = entity[prompt.rsplit(" :: ", 1)[1]]
            return {
                "u1": {**base, "campus_relevant": True, "emergency_like": False,
                       "person_implicating": False},
                "u2": {**base, "leaf": "access.entrance"},
                "u3": {**base, "graph_release_ref": release,
                       "candidates": [{"entity_ref": where, "rank": 1, "score": 0.95}]},
                "u4": {**base, "urgency": "elevated", "safety_adjacent": False,
                       "person_implicating": False},
                "u5": {**base},
                "u6": {**base},
                "u7": {**base, "issue_description": "an entrance that will not open"},
                "u8": {**base},
            }[step]

        return worker.Understanding(
            call=call, prompts_for=prompts_for,
            model_for=lambda _step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda _now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)),
        )

    def _walk(self, *slots):
        from packages.spine import worker
        from packages.spine.intake.damper import ADMISSION, headroom

        cls = type(self)
        if headroom(self.conn, tenant_id=T, source_channel="member_sms") < len(slots):
            window = ADMISSION["window_seconds"]
            self._q(
                "UPDATE spine.reports SET received_at = received_at - make_interval(secs => %s) "
                "WHERE tenant_id = %s AND source_channel = 'member_sms' "
                "AND verification_tier = 'unverified' "
                "AND received_at > now() - make_interval(secs => %s)",
                window, T, window,
            )
        walked = []
        for slot in slots:
            entrance, label, _member, phone = self.SLOTS[slot]
            cls.serial += 1
            text = f"The {label} will not open for a wheelchair user (2107-{cls.serial})."
            r = self.client.post("/webhooks/sms/inbound", json={"from_number": phone, "body": text})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["disposition"], "admitted", r.text)
            card, report = self._q(
                "SELECT card_id::text, report_id::text FROM spine.reports "
                "WHERE tenant_id = %s AND content_text = %s", T, text,
            )[0]
            cls.entity[card] = entrance
            walked.append({"card": card, "report": report, "phone": phone, "slot": slot})

        out = worker.beat(self.conn, tenant_id=T, adapter=self._wire(),
                          understanding=self._mind(), now=self.STORY)
        self.assertEqual(out["errors"], {}, out)

        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": HANDLE, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

        notices = []
        for c in walked:
            drafts = self._q("SELECT notice_id::text FROM spine.notices "
                             "WHERE tenant_id = %s AND card_id = %s", T, c["card"])
            for (nid,) in drafts:
                notices.append(nid)
                r = self.client.post(f"/api/console/notices/{nid}/approve",
                                     json={"reason": "notify affected entrance users"})
                self.assertEqual(r.status_code, 200, r.text)
        if notices:
            out = worker.beat(self.conn, tenant_id=T, adapter=self._wire(), now=self.STORY)
            self.assertEqual(out["errors"], {}, out)
            for nid in notices:
                r = self.client.post(f"/api/console/notices/{nid}/resolve",
                                     json={"reason": "entrance fix finished"})
                self.assertEqual(r.status_code, 200, r.text)
        for c in walked:
            r = self.client.post(f"/api/console/cards/{c['card']}/assign",
                                 json={"assignee_ref": HANDLE, "ack_minutes": 30})
            self.assertEqual(r.status_code, 200, r.text)
            r = self.client.post(
                f"/api/console/assignments/{r.json()['assignment_id']}/acknowledge", json={},
            )
            self.assertEqual(r.status_code, 200, r.text)
            [(wo,)] = self._q("SELECT wo_id::text FROM spine.work_orders "
                              "WHERE tenant_id = %s AND card_id = %s", T, c["card"])
            r = self.client.post(f"/api/console/work-orders/{wo}/close", json={"cause": "done"})
            self.assertEqual(r.status_code, 200, r.text)
        cards = {c["card"] for c in walked}
        for task in self.client.get("/api/console/stale").json()["tasks"]:
            if task["card_id"] in cards:
                r = self.client.post(f"/api/console/stale/{task['task_id']}/resolve",
                                     json={"reason": "assigned and acknowledged at seat"})
                self.assertEqual(r.status_code, 200, r.text)
        return walked

    def _wait_for_lock(self, thread: threading.Thread, backend_pid: int,
                       timeout: float = 10.0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and thread.is_alive():
            rows = self._q(
                "SELECT wait_event_type FROM pg_stat_activity "
                "WHERE datname = current_database() AND pid = %s",
                backend_pid,
            )
            if rows and rows[0][0] == "Lock":
                return True
            time.sleep(0.02)
        return False

    def test_spine_app_positive_synthetic_lifecycle_approve_send_unsure_yes(self):
        [c] = self._walk("pos")
        card = c["card"]
        app_conn = self._app_conn()
        try:
            approved = ride_back.approve(
                app_conn, tenant_id=T, card_id=card, approver_ref=HANDLE,
                reason="reporter can confirm whether the entrance opens",
            )
            self.assertEqual(approved["state"], "approved")
            wire = self._wire()
            sent_report = ride_back.send_due(
                app_conn, tenant_id=T, adapter=wire, claimant="rb2107-worker", limit=5,
            )
            self.assertEqual(sent_report.get("sent"), 1, sent_report)
            self.assertEqual(len([s for s in wire.sent if s[0] == c["phone"]]), 1)
            [(token, state)] = self._q(
                "SELECT page_token::text, state FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s", T, approved["ask_id"],
            )
            self.assertEqual(state, "sent")
            self.assertTrue(ride_back.answer(app_conn, tenant_id=T, token=token, word="unsure"))
            self.assertTrue(ride_back.answer(app_conn, tenant_id=T, token=token, word="yes"))
            [(base, resolve)] = self._q(
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                T, card,
            )
            self.assertEqual((base, resolve), ("active", "verified_resolved"))
        finally:
            app_conn.close()

    def test_approve_serializes_against_concurrent_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        [c] = self._walk("appr")
        card = c["card"]
        before_approvals = self._q(
            "SELECT count(*) FROM spine.approvals WHERE tenant_id = %s AND card_id = %s", T, card,
        )[0][0]
        before_asks = self._q(
            "SELECT count(*) FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
            T, card,
        )[0][0]
        before_staged = self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
            T, card,
        )[0][0]

        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        app_conn = self._app_conn()
        result: dict = {}
        try:
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def run_approve():
                try:
                    result["value"] = ride_back.approve(
                        app_conn, tenant_id=T, card_id=card, approver_ref=HANDLE,
                        reason="cutover race witness for approve",
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=run_approve)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "approve did not block on spine.tenants FOR SHARE during cutover")
            self.assertNotIn("value", result, f"approve raced past cutover: {result}")
            self.assertIsInstance(result.get("error"), ValueError)
            self.assertIn("not_fictional", str(result["error"]))
            self.assertEqual(
                self._q("SELECT count(*) FROM spine.approvals WHERE tenant_id = %s AND card_id = %s",
                        T, card)[0][0],
                before_approvals,
            )
            self.assertEqual(
                self._q("SELECT count(*) FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
                        T, card)[0][0],
                before_asks,
            )
            self.assertEqual(
                self._q("SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
                        T, card)[0][0],
                before_staged,
            )
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_checked_send_due_serializes_against_concurrent_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        [c] = self._walk("send")
        card = c["card"]
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        result: dict = {}
        wire = self._wire()
        try:
            approved = ride_back.approve(
                app_conn, tenant_id=T, card_id=card, approver_ref=HANDLE,
                reason="cutover race witness for _checked / send_due",
            )
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def run_send():
                try:
                    result["value"] = ride_back.send_due(
                        app_conn, tenant_id=T, adapter=wire, claimant="rb2107-race", limit=10,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=run_send)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "_checked did not block on spine.tenants FOR SHARE during cutover")
            self.assertNotIn("error", result, f"send_due raised: {result}")
            self.assertEqual(result["value"].get("withdrawn"), 1, result["value"])
            self.assertEqual([s for s in wire.sent if s[0] == c["phone"]], [],
                             "non-fictional campus was texted during cutover race")
            [(state, why)] = self._q(
                "SELECT state, why FROM spine.ride_back_asks WHERE tenant_id = %s AND ask_id = %s",
                T, approved["ask_id"],
            )
            self.assertEqual((state, why), ("withdrawn", "not_fictional"))
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_answer_yes_no_and_unsure_serialize_against_concurrent_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        walked = self._walk("ans_u", "ans_n", "ans_y")
        cases = list(zip(("unsure", "no", "yes"), walked))
        for word, c in cases:
            with self.subTest(word=word):
                card = c["card"]
                app_conn = self._app_conn()
                cutover = psycopg.connect(db_util.DSN, autocommit=False)
                result: dict = {}
                try:
                    self._set_synthetic(True)
                    approved = ride_back.approve(
                        app_conn, tenant_id=T, card_id=card, approver_ref=HANDLE,
                        reason=f"cutover race witness for answer({word})",
                    )
                    wire = self._wire()
                    sent = ride_back.send_due(
                        app_conn, tenant_id=T, adapter=wire, claimant="rb2107-ans", limit=10,
                    )
                    self.assertEqual(sent.get("sent"), 1, sent)
                    [(token,)] = self._q(
                        "SELECT page_token::text FROM spine.ride_back_asks "
                        "WHERE tenant_id = %s AND ask_id = %s", T, approved["ask_id"],
                    )
                    before_staged = self._q(
                        "SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s", T, card,
                    )[0][0]
                    before_escalations = self._q(
                        "SELECT count(*) FROM spine.escalation_tasks "
                        "WHERE tenant_id = %s AND card_id = %s", T, card,
                    )[0][0]

                    with cutover.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                        cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
                                    (T,))

                    def run_answer():
                        try:
                            result["value"] = ride_back.answer(
                                app_conn, tenant_id=T, token=token, word=word,
                            )
                        except BaseException as exc:  # noqa: BLE001
                            result["error"] = exc

                    t = threading.Thread(target=run_answer)
                    t.start()
                    waited = self._wait_for_lock(t, app_conn.info.backend_pid)
                    cutover.commit()
                    t.join(15)

                    self.assertTrue(
                        waited,
                        f"answer({word!r}) did not block on spine.tenants FOR SHARE during cutover",
                    )
                    self.assertNotIn("error", result, f"answer({word!r}) raised: {result}")
                    self.assertFalse(result["value"], f"answer({word!r}) raced past cutover")
                    [(state, ans, unsure_at)] = self._q(
                        "SELECT state, answer, unsure_at FROM spine.ride_back_asks "
                        "WHERE tenant_id = %s AND ask_id = %s", T, approved["ask_id"],
                    )
                    self.assertEqual((state, ans, unsure_at), ("sent", None, None))
                    [(base, resolve)] = self._q(
                        "SELECT base, resolve FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s", T, card,
                    )
                    self.assertEqual((base, resolve), ("active", "work_done"))
                    self.assertEqual(
                        self._q("SELECT count(*) FROM spine.event_staging "
                                "WHERE tenant_id = %s AND card_id = %s", T, card)[0][0],
                        before_staged,
                    )
                    self.assertEqual(
                        self._q("SELECT count(*) FROM spine.escalation_tasks "
                                "WHERE tenant_id = %s AND card_id = %s", T, card)[0][0],
                        before_escalations,
                    )
                finally:
                    cutover.close()
                    app_conn.close()
                    self._set_synthetic(True)

    def test_approve_card_before_tenant_lock_order_avoids_abba_deadlock(self):
        """A holder taking `cards FOR UPDATE` -> `tenants FOR UPDATE` (matching
        `triage/handoff` and `terminal_close_belt`) must never deadlock with
        `ride_back.approve`."""
        self.addCleanup(self._set_synthetic, True)
        [c] = self._walk("dead")
        card = c["card"]
        holder = psycopg.connect(db_util.DSN, autocommit=False)
        app_conn = self._app_conn()
        result: dict = {}
        try:
            with holder.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s "
                            "FOR UPDATE", (T, card))

            def run_approve():
                try:
                    result["value"] = ride_back.approve(
                        app_conn, tenant_id=T, card_id=card, approver_ref=HANDLE,
                        reason="lock-order deadlock freedom witness",
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=run_approve)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            self.assertTrue(waited, "approve did not block on spine.cards FOR UPDATE")

            # Now holder locks spine.tenants FOR UPDATE (via UPDATE synthetic = false).
            # If approve had locked spine.tenants before spine.cards, PG would raise DeadlockDetected!
            with holder.cursor() as cur:
                cur.execute("SET LOCAL lock_timeout = '5s'")
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))
            holder.commit()
            t.join(15)

            self.assertNotIn("value", result)
            self.assertIsInstance(result.get("error"), ValueError)
            self.assertIn("not_fictional", str(result["error"]))
        finally:
            holder.close()
            app_conn.close()
            self._set_synthetic(True)


if __name__ == "__main__":
    unittest.main()
