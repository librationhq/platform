"""Gate-6 rolling-window aggregate send cap (#655) — live PG18 witnesses.

Drives the real PostgreSQL 18 schema and public notify/dispatch/send entry
points (`assess_and_draft`, `record_approval`, `current_epoch`,
`claim_for_send`, `proceed_to_wire`, `verify_hold_epoch`, `run_send`,
`release_deferred`) with injected clocks (never `time.sleep` or wall-clock
races) and fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import threading
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.aggregate_cap import (  # noqa: E402
    AggregateCapDecision,
    AggregateCapExceeded,
    stamp_aggregate_cap_hold,
)
from packages.spine.notify.compose import (  # noqa: E402
    artifact_hash,
    record_approval,
    rendering_artifact,
)
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession,
    mint_correction_audience,
)
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale,
    claim_for_send,
    current_epoch,
    proceed_to_wire,
    verify_hold_epoch,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import release_deferred, run_send  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000000b2"
RELEASE_T1 = "agg-cap-graph-t1/v1"
RELEASE_T2 = "agg-cap-graph-t2/v1"
APPROVER = "dean-rivera"
SECOND_APPROVER = "provost-chen"
FIXTURE_AS_OF = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
AUTHORIZER = {"operator_id": "00000000-0000-4000-8000-0000000000a1",
              "handle": "ops-lead"}


class FakeSmsAdapter:
    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str]] = []
        self._lock = threading.Lock()

    def send(self, *, endpoint, body, client_ref):
        with self._lock:
            self.sent.append((endpoint, client_ref))
        return f"SM-{client_ref[:8]}"


class WindowedAggregateCapPGTest(unittest.TestCase):
    _saved_cap: str | None = None
    _saved_t1_tz: str | None = None

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'blast_radius_cap'")
            cls._saved_cap = json.dumps(cur.fetchone()[0])

            cur.execute("SELECT timezone FROM spine.tenants "
                        "WHERE tenant_id = %s", (T1,))
            cls._saved_t1_tz = cur.fetchone()[0]
            if cls._saved_t1_tz is None:
                cur.execute(
                    "UPDATE spine.tenants SET timezone = 'America/New_York' "
                    "WHERE tenant_id = %s", (T1,))

            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]

            # Seed second fictional campus T2 for multi-tenant isolation.
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic, timezone) VALUES (%s, 'cedar-creek-agg', "
                "'Cedar Creek College', true, 'America/New_York') "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )

            for tenant, rel in ((T1, RELEASE_T1), (T2, RELEASE_T2)):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant,))
                cur.execute(
                    "INSERT INTO spine.releases (release_id, kind, "
                    "ratified_by, ratified_at, note) VALUES "
                    "(%s, 'graph', 'founder (Gate 6 #655)', '2026-08-06', "
                    "'windowed aggregate cap fixture') "
                    "ON CONFLICT (release_id) DO NOTHING",
                    (rel,),
                )
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES "
                    "(%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"655\"}') "
                    "ON CONFLICT DO NOTHING",
                    (tenant, rel, cls.ontology),
                )

            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT now()")
            cls._base_clock = cur.fetchone()[0]
        cls._clock_day = 0

    @classmethod
    def tearDownClass(cls):
        try:
            cls._restore_cap()
            with cls.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.tenants SET timezone = %s "
                    "WHERE tenant_id = %s", (cls._saved_t1_tz, T1))
        finally:
            cls.conn.close()
            db_util.stop_db()

    @classmethod
    def _restore_cap(cls):
        if cls._saved_cap is not None:
            with cls.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s "
                    "WHERE policy_key = 'blast_radius_cap'",
                    (cls._saved_cap,),
                )

    def _fresh_clock(self) -> datetime:
        """Advance each test into its own future 72-hour window so tests
        never depend on execution order or wall-clock sleeps."""
        type(self)._clock_day += 3
        return self._base_clock + timedelta(days=type(self)._clock_day)

    def _create_notice(
        self,
        *,
        tenant_id: str = T1,
        tag: str,
        members: list[str],
        with_contacts: bool = False,
        urgent: bool = True,
        approver_ref: str = APPROVER,
    ) -> tuple[str, str, str]:
        release = RELEASE_T1 if tenant_id == T1 else RELEASE_T2
        space = f"space-agg-{tag}"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                "'{\"source_document\":\"fictional.pdf\"}') "
                "ON CONFLICT DO NOTHING",
                (tenant_id, release, self.ontology, space, f"Hall {tag}"),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id",
                (tenant_id,),
            )
            card_id = str(cur.fetchone()[0])
            for idx, mref in enumerate(members):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                    "'sis.housing', %s, %s)",
                    (
                        tenant_id,
                        mref,
                        space,
                        FIXTURE_AS_OF - timedelta(days=30),
                        FIXTURE_AS_OF - timedelta(hours=1),
                        FIXTURE_AS_OF,
                    ),
                )
                if with_contacts:
                    phone = "+1201" + f"55501{idx % 100:02d}"
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s, %s, 'sms', %s, "
                        "'sis.contacts', %s, %s)",
                        (
                            tenant_id,
                            mref,
                            phone,
                            FIXTURE_AS_OF - timedelta(hours=1),
                            FIXTURE_AS_OF,
                        ),
                    )
        drafted = assess_and_draft(
            self.conn,
            tenant_id=tenant_id,
            card_id=card_id,
            entities=[space],
            owner_ref="ops-lead",
            now=FIXTURE_AS_OF,
        )
        notice_id = drafted["notice_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET urgency = %s, safety_adjacent = false "
                "WHERE tenant_id = %s AND notice_id = %s",
                ("urgent" if urgent else "routine", tenant_id, notice_id),
            )
        record_approval(
            self.conn,
            tenant_id=tenant_id,
            notice_id=notice_id,
            approver_ref=approver_ref,
            reason="fictional outage notice",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s, 'notice.dispatch', %s) "
                "RETURNING outbox_id",
                (tenant_id, json.dumps({"notice_id": notice_id})),
            )
            outbox_id = str(cur.fetchone()[0])
        return card_id, notice_id, outbox_id

    def _dispatch_fence(self, *, tenant_id: str = T1, outbox_id: str,
                        claimant: str, clock: datetime) -> None:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        claim_for_send(self.conn, tenant_id=tenant_id, outbox_id=outbox_id,
                       claimant=claimant, lease_seconds=60, window_clock=clock)
        proceed_to_wire(self.conn, tenant_id=tenant_id, outbox_id=outbox_id,
                        claimant=claimant, window_clock=clock)

    def test_normal_sends_within_rolling_window_cap_succeed(self):
        clock = self._fresh_clock()
        _, _, o1 = self._create_notice(
            tag="ok-a", members=[f"ok-a-{i:03d}" for i in range(80)])
        _, _, o2 = self._create_notice(
            tag="ok-b", members=[f"ok-b-{i:03d}" for i in range(70)])

        self._dispatch_fence(outbox_id=o1, claimant="w-ok-1", clock=clock)
        self._dispatch_fence(
            outbox_id=o2, claimant="w-ok-2",
            clock=clock + timedelta(minutes=10))

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.outbox WHERE outbox_id IN (%s, %s)",
                (o1, o2),
            )
            self.assertEqual([r[0] for r in cur.fetchall()],
                             ["executed", "executed"])

    def test_cap_splitting_2x80_and_4x50_are_blocked_with_pii_free_hold(self):
        # 2 x 80 = 160 > 150
        clock = self._fresh_clock()
        _, _, o1 = self._create_notice(
            tag="split-2a", members=[f"s2a-{i:03d}" for i in range(80)])
        _, n2, o2 = self._create_notice(
            tag="split-2b", members=[f"s2b-{i:03d}" for i in range(80)])

        self._dispatch_fence(outbox_id=o1, claimant="w-s2a", clock=clock)
        with self.assertRaises(AggregateCapExceeded) as caught:
            claim_for_send(
                self.conn, tenant_id=T1, outbox_id=o2, claimant="w-s2b",
                lease_seconds=60, window_clock=clock + timedelta(minutes=5))
        self.assertIsInstance(caught.exception, EpochStale)
        msg = str(caught.exception)
        self.assertIn("150", msg)
        self.assertIn("second", msg.lower())
        # Zero PII in refusal message
        self.assertNotIn("s2b-000", msg)
        self.assertNotIn("s2a-000", msg)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, payload_ref FROM spine.outbox "
                "WHERE outbox_id = %s",
                (o2,),
            )
            state, payload_ref = cur.fetchone()
        self.assertEqual(state, "pending")
        self.assertEqual(payload_ref["notice_id"], n2)
        hold = payload_ref.get("aggregate_cap_hold")
        self.assertIsInstance(hold, dict)
        self.assertTrue(hold["held"])
        self.assertEqual(hold["cap"], 150)
        self.assertEqual(hold["prior_distinct"], 80)
        self.assertEqual(hold["combined_distinct"], 160)
        self.assertNotIn("s2b-000", json.dumps(payload_ref))

        # 4 x 50: first 3 (= 150) succeed, 4th (= 200) blocked
        clock4 = self._fresh_clock()
        for k in range(3):
            _, _, ok_outbox = self._create_notice(
                tag=f"quad-{k}",
                members=[f"quad-{k}-{i:03d}" for i in range(50)])
            self._dispatch_fence(
                outbox_id=ok_outbox, claimant=f"w-quad-{k}",
                clock=clock4 + timedelta(minutes=k))
        _, _, o_quad4 = self._create_notice(
            tag="quad-3", members=[f"quad-3-{i:03d}" for i in range(50)])
        with self.assertRaises(AggregateCapExceeded):
            claim_for_send(
                self.conn, tenant_id=T1, outbox_id=o_quad4,
                claimant="w-quad-3", lease_seconds=60,
                window_clock=clock4 + timedelta(minutes=10))

    def test_same_100_people_and_partial_overlap_count_each_person_once(self):
        clock = self._fresh_clock()
        same_100 = [f"cedar-same-{i:03d}" for i in range(100)]
        card1, n1, o1 = self._create_notice(tag="same-1", members=same_100)
        _, _, o2 = self._create_notice(tag="same-2", members=same_100)

        self._dispatch_fence(outbox_id=o1, claimant="w-same-1", clock=clock)
        # Second notice to the exact same 100 people adds 0 new people -> allowed!
        self._dispatch_fence(
            outbox_id=o2, claimant="w-same-2",
            clock=clock + timedelta(minutes=5))

        # A harm_correction (confession) to people already told adds 0 new
        # people and is NOT held (#655).
        conf_snap = mint_correction_audience(
            self.conn,
            tenant_id=T1,
            card_id=card1,
            corrected_notice_id=n1,
            harmed_recipients=same_100,
        )
        conf_notice = compose_and_approve_confession(
            self.conn,
            tenant_id=T1,
            card_id=card1,
            confession_snapshot_id=conf_snap,
            approver_ref=APPROVER,
            reason="fictional correction to people already told",
            authorizer=AUTHORIZER,
            expiry=clock + timedelta(days=2),
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s, 'notice.dispatch', %s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": conf_notice})),
            )
            o_conf = str(cur.fetchone()[0])
        self._dispatch_fence(
            outbox_id=o_conf, claimant="w-same-conf",
            clock=clock + timedelta(minutes=7))

        # Partial overlap: 50 already reached + 30 new = 130 distinct <= 150 -> allowed!
        overlap_80 = same_100[:50] + [f"cedar-new-{i:03d}" for i in range(30)]
        _, _, o3 = self._create_notice(tag="same-overlap", members=overlap_80)
        self._dispatch_fence(
            outbox_id=o3, claimant="w-same-3",
            clock=clock + timedelta(minutes=10))

        # Adding 21 more distinct people -> 151 > 150 -> blocked!
        _, _, o4 = self._create_notice(
            tag="same-over",
            members=[f"cedar-over-{i:03d}" for i in range(21)])
        with self.assertRaises(AggregateCapExceeded):
            claim_for_send(
                self.conn, tenant_id=T1, outbox_id=o4, claimant="w-same-4",
                lease_seconds=60, window_clock=clock + timedelta(minutes=15))

    def _seed_executed_notice_with_second_approver(
        self,
        *,
        tag: str,
        members: list[str],
        second_approver_ref: str,
        clock: datetime,
    ) -> str:
        """Draft a notice and seat a two-human (or self-countersigned) approval
        row directly from `'draft'` (lawful under 0106's immutability trigger)
        plus an executed outbox row at `clock`."""
        space = f"space-agg-{tag}"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                "'{\"source_document\":\"fictional.pdf\"}') "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE_T1, self.ontology, space, f"Hall {tag}"),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id",
                (T1,),
            )
            card_id = str(cur.fetchone()[0])
            for mref in members:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                    "'sis.housing', %s, %s)",
                    (
                        T1,
                        mref,
                        space,
                        FIXTURE_AS_OF - timedelta(days=30),
                        FIXTURE_AS_OF - timedelta(hours=1),
                        FIXTURE_AS_OF,
                    ),
                )
        drafted = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[space],
            owner_ref="ops-lead",
            now=FIXTURE_AS_OF,
        )
        notice_id = drafted["notice_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT snapshot_id FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at DESC LIMIT 1",
                (T1, card_id),
            )
            snapshot_id = str(cur.fetchone()[0])
        art = rendering_artifact(
            self.conn,
            tenant_id=T1,
            snapshot_id=snapshot_id,
            notice_id=notice_id,
        )
        art["second_approval"] = {"approver_ref": second_approver_ref}
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) "
                "VALUES (%s, %s, %s, %s, %s, %s) RETURNING approval_id",
                (
                    T1,
                    card_id,
                    APPROVER,
                    "two-human fixture notice",
                    artifact_hash(art),
                    json.dumps(art),
                ),
            )
            appr_id = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                (appr_id, T1, notice_id),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref, state) VALUES (%s, 'notice.dispatch', %s, "
                "'executed')",
                (
                    T1,
                    json.dumps({
                        "notice_id": notice_id,
                        "dispatched_at": clock.isoformat(),
                    }),
                ),
            )
        return notice_id

    def test_two_human_signed_notice_is_excluded_while_self_countersign_is_counted(self):
        clock = self._fresh_clock()
        self._seed_executed_notice_with_second_approver(
            tag="two-human",
            members=[f"twoh-{i:03d}" for i in range(120)],
            second_approver_ref=SECOND_APPROVER,
            clock=clock,
        )

        # Single-signature 80 different people inside the SAME window MUST succeed!
        _, _, o_single = self._create_notice(
            tag="after-two-human",
            members=[f"after-twoh-{i:03d}" for i in range(80)])
        self._dispatch_fence(
            outbox_id=o_single, claimant="w-after-twoh",
            clock=clock + timedelta(minutes=5))

        # Self-countersign on a fresh window: same human twice is NOT two-human!
        clock2 = self._fresh_clock()
        self._seed_executed_notice_with_second_approver(
            tag="self-sign",
            members=[f"selfs-{i:03d}" for i in range(120)],
            second_approver_ref=APPROVER.upper(),
            clock=clock2,
        )

        _, _, o_blocked = self._create_notice(
            tag="after-self-sign",
            members=[f"after-selfs-{i:03d}" for i in range(80)])
        with self.assertRaises(AggregateCapExceeded):
            claim_for_send(
                self.conn, tenant_id=T1, outbox_id=o_blocked,
                claimant="w-after-selfs", lease_seconds=60,
                window_clock=clock2 + timedelta(minutes=5))

    def test_held_notice_stays_held_after_window_advances_while_new_notice_succeeds(self):
        t0 = self._fresh_clock()
        _, _, o_a = self._create_notice(
            tag="win-a", members=[f"wina-{i:03d}" for i in range(80)])
        _, n_b, o_b = self._create_notice(
            tag="win-b", members=[f"winb-{i:03d}" for i in range(80)])

        self._dispatch_fence(outbox_id=o_a, claimant="w-win-a", clock=t0)
        # Notice B breaches rolling window at t0 + 10m -> held!
        with self.assertRaises(AggregateCapExceeded) as first_refusal:
            claim_for_send(
                self.conn, tenant_id=T1, outbox_id=o_b, claimant="w-win-b",
                lease_seconds=60, window_clock=t0 + timedelta(minutes=10))
        self.assertFalse(first_refusal.exception.decision.held_prior)

        # Advance past the 24h rolling window (t0 + 25h).
        later = t0 + timedelta(hours=25)

        # Retrying the HELD Notice B MUST still be refused (not released merely
        # by the window moving on).
        with self.assertRaises(AggregateCapExceeded) as later_refusal:
            claim_for_send(
                self.conn, tenant_id=T1, outbox_id=o_b, claimant="w-win-b-2",
                lease_seconds=60, window_clock=later)
        self.assertTrue(later_refusal.exception.decision.held_prior)
        with self.assertRaises(AggregateCapExceeded):
            current_epoch(self.conn, tenant_id=T1, notice_id=n_b,
                          window_clock=later)

        # Meanwhile, a NEW Notice C drafted/dispatched after the window moved
        # past Notice A SUCCEEDS!
        _, _, o_c = self._create_notice(
            tag="win-c", members=[f"winc-{i:03d}" for i in range(80)])
        self._dispatch_fence(outbox_id=o_c, claimant="w-win-c", clock=later)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                        (o_c,))
            self.assertEqual(cur.fetchone()[0], "executed")

    def test_concurrent_dispatch_attempts_serialize_and_send_exactly_one(self):
        # Part A: Two concurrent `run_send` workers racing on 80 + 80 people.
        clock = self._fresh_clock()
        _, _, o_a = self._create_notice(
            tag="race-a", members=[f"racea-{i:03d}" for i in range(80)],
            with_contacts=True)
        _, _, o_b = self._create_notice(
            tag="race-b", members=[f"raceb-{i:03d}" for i in range(80)],
            with_contacts=True)

        barrier = threading.Barrier(2)
        adapter_a = FakeSmsAdapter()
        adapter_b = FakeSmsAdapter()
        outcomes: dict[str, object] = {}

        def worker(label: str, outbox_id: str, adapter: FakeSmsAdapter):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (T1,))
                barrier.wait(timeout=10)
                outcomes[label] = run_send(
                    conn,
                    tenant_id=T1,
                    outbox_id=outbox_id,
                    claimant=f"w-{label}",
                    adapter=adapter,
                    send_clock=clock,
                )
            except Exception as exc:  # noqa: BLE001 — captured as outcome
                outcomes[label] = exc
            finally:
                conn.close()

        t_a = threading.Thread(target=worker, args=("a", o_a, adapter_a))
        t_b = threading.Thread(target=worker, args=("b", o_b, adapter_b))
        t_a.start()
        t_b.start()
        t_a.join(timeout=30)
        t_b.join(timeout=30)

        succeeded = [k for k, v in outcomes.items() if isinstance(v, dict)]
        refused = [k for k, v in outcomes.items()
                   if isinstance(v, AggregateCapExceeded)]
        self.assertEqual(
            (len(succeeded), len(refused)),
            (1, 1),
            f"expected exactly 1 success and 1 AggregateCapExceeded, got {outcomes!r}",
        )
        self.assertEqual(len(adapter_a.sent) + len(adapter_b.sent), 80,
                         "total messages sent across both workers must be 80")

        # Part B: Two pre-claimed outbox items racing concurrently at `proceed_to_wire`.
        clock2 = self._fresh_clock()
        _, n_c, o_c = self._create_notice(
            tag="race-c", members=[f"racec-{i:03d}" for i in range(80)])
        _, n_d, o_d = self._create_notice(
            tag="race-d", members=[f"raced-{i:03d}" for i in range(80)])
        # Pre-claim both explicitly to exercise `proceed_to_wire`'s own lock.
        epoch_c = current_epoch(self.conn, tenant_id=T1, notice_id=n_c,
                                window_clock=clock2)
        epoch_d = current_epoch(self.conn, tenant_id=T1, notice_id=n_d,
                                window_clock=clock2)
        with self.conn.cursor() as cur:
            for oid, clm, ep in ((o_c, "w-pre-c", epoch_c),
                                 (o_d, "w-pre-d", epoch_d)):
                cur.execute(
                    "UPDATE spine.outbox SET state = 'claimed', claimant = %s, "
                    "claimed_at = now(), "
                    "lease_expires_at = now() + interval '60 seconds', "
                    "claimed_epoch = %s "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (clm, json.dumps(ep), T1, oid),
                )

        barrier2 = threading.Barrier(2)
        wire_out: dict[str, object] = {}

        def wire_worker(label: str, oid: str, clm: str):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (T1,))
                barrier2.wait(timeout=10)
                wire_out[label] = proceed_to_wire(
                    conn, tenant_id=T1, outbox_id=oid, claimant=clm,
                    window_clock=clock2)
            except Exception as exc:  # noqa: BLE001 — captured as outcome
                wire_out[label] = exc
            finally:
                conn.close()

        tc = threading.Thread(target=wire_worker, args=("c", o_c, "w-pre-c"))
        td = threading.Thread(target=wire_worker, args=("d", o_d, "w-pre-d"))
        tc.start()
        td.start()
        tc.join(timeout=30)
        td.join(timeout=30)

        w_ok = [k for k, v in wire_out.items() if isinstance(v, dict)]
        w_ref = [k for k, v in wire_out.items()
                 if isinstance(v, AggregateCapExceeded)]
        self.assertEqual((len(w_ok), len(w_ref)), (1, 1),
                         f"proceed_to_wire race outcomes: {wire_out!r}")

    def test_multi_tenant_isolation_campus_a_does_not_block_campus_b(self):
        clock = self._fresh_clock()
        # Campus T1 saturates its rolling window (150/150).
        _, _, o_t1 = self._create_notice(
            tenant_id=T1, tag="iso-t1",
            members=[f"isot1-{i:03d}" for i in range(150)])
        self._dispatch_fence(tenant_id=T1, outbox_id=o_t1, claimant="w-isot1",
                             clock=clock)

        # Campus T2 sends 80 distinct people in the exact same rolling window -> succeeds!
        _, _, o_t2 = self._create_notice(
            tenant_id=T2, tag="iso-t2",
            members=[f"isot2-{i:03d}" for i in range(80)])
        self._dispatch_fence(tenant_id=T2, outbox_id=o_t2, claimant="w-isot2",
                             clock=clock + timedelta(minutes=1))

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                        (o_t2,))
            self.assertEqual(cur.fetchone()[0], "executed")
            # Cross-tenant session guard refuses mismatched tenant_id.
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        with self.assertRaises(ValueError):
            claim_for_send(self.conn, tenant_id=T2, outbox_id=o_t2,
                           claimant="w-cross", lease_seconds=60,
                           window_clock=clock)

    def test_malformed_window_seconds_fails_closed_and_lowered_cap_stops_hold(self):
        clock = self._fresh_clock()
        _, n_bad, o_bad = self._create_notice(
            tag="bad-win", members=[f"badwin-{i:03d}" for i in range(3)])
        for bad_val in (
            '{"cap": 150, "window_seconds": 0}',
            '{"cap": 150, "window_seconds": 1000000000000}',
            '{"cap": 150, "window_seconds": true}',
        ):
            with self.subTest(bad_val=bad_val):
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = %s::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'",
                        (bad_val,),
                    )
                try:
                    with self.assertRaises(EpochStale):
                        current_epoch(self.conn, tenant_id=T1, notice_id=n_bad,
                                      window_clock=clock)
                    with self.assertRaises(EpochStale):
                        claim_for_send(self.conn, tenant_id=T1, outbox_id=o_bad,
                                       claimant="w-badwin", lease_seconds=60,
                                       window_clock=clock)
                finally:
                    self._restore_cap()

        # Lowering cap mid-hold so two 60-person notices (each <= 100 alone,
        # 120 combined > 100) are stopped by verify_hold_epoch / release_deferred.
        clock2 = self._fresh_clock()
        _, n_h1, o_h1 = self._create_notice(
            tag="hold-1", members=[f"hold1-{i:03d}" for i in range(60)],
            with_contacts=True, urgent=False)
        _, n_h2, o_h2 = self._create_notice(
            tag="hold-2", members=[f"hold2-{i:03d}" for i in range(60)],
            with_contacts=True, urgent=False)
        # Dispatch both at 23:30 campus-local so quiet hours (22:00-07:00) hold them.
        with self.conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants WHERE tenant_id = %s",
                        (T1,))
            tz_name = cur.fetchone()[0] or "UTC"
        local_day = clock2.astimezone(ZoneInfo(tz_name))
        night_local = local_day.replace(hour=23, minute=30, second=0, microsecond=0)
        if night_local < local_day:
            night_local += timedelta(days=1)
        night_clock = night_local.astimezone(timezone.utc)
        adapter = FakeSmsAdapter()
        run_send(self.conn, tenant_id=T1, outbox_id=o_h1, claimant="w-h1",
                 adapter=adapter, send_clock=night_clock)
        run_send(self.conn, tenant_id=T1, outbox_id=o_h2, claimant="w-h2",
                 adapter=adapter, send_clock=night_clock + timedelta(minutes=1))
        self.assertEqual(adapter.sent, [], "quiet hours should hold both notices")

        morning_clock = night_clock + timedelta(hours=10)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = '{\"cap\": 100}' "
                "WHERE policy_key = 'blast_radius_cap'"
            )
        try:
            with self.assertRaises(AggregateCapExceeded):
                verify_hold_epoch(self.conn, tenant_id=T1, notice_id=n_h1,
                                  window_clock=morning_clock)
            out = release_deferred(self.conn, tenant_id=T1, adapter=adapter,
                                   send_clock=morning_clock)
        finally:
            self._restore_cap()
        self.assertEqual(adapter.sent, [],
                         "lowered aggregate cap must stop quiet-hours release")
        refused_ids = {r["notice_id"] for r in out if r.get("epoch_refused")}
        self.assertIn(n_h1, refused_ids)
        self.assertIn(n_h2, refused_ids)

    def test_non_canonical_uuid_tenant_id_shares_advisory_lock_and_window(self):
        clock = self._fresh_clock()
        hyphenless = T1.replace("-", "")
        uppercase = T1.upper()
        _, _, o1 = self._create_notice(
            tag="canon-a", members=[f"canona-{i:03d}" for i in range(80)])
        _, _, o2 = self._create_notice(
            tag="canon-b", members=[f"canonb-{i:03d}" for i in range(80)])

        # Dispatch Notice 1 using hyphenless UUID spelling.
        claim_for_send(self.conn, tenant_id=hyphenless, outbox_id=o1,
                       claimant="w-canon-1", lease_seconds=60,
                       window_clock=clock)
        proceed_to_wire(self.conn, tenant_id=hyphenless, outbox_id=o1,
                        claimant="w-canon-1", window_clock=clock)

        # Notice 2 using uppercase hyphenated spelling MUST see Notice 1's 80
        # people in the same rolling window and refuse (160 > 150).
        with self.assertRaises(AggregateCapExceeded):
            claim_for_send(self.conn, tenant_id=uppercase, outbox_id=o2,
                           claimant="w-canon-2", lease_seconds=60,
                           window_clock=clock + timedelta(minutes=5))

        # Concurrent race using mixed hyphenless vs uppercase spellings MUST
        # share the exact same advisory lock and execute at most one.
        clock2 = self._fresh_clock()
        _, _, o3 = self._create_notice(
            tag="canon-r1", members=[f"canonr1-{i:03d}" for i in range(80)],
            with_contacts=True)
        _, _, o4 = self._create_notice(
            tag="canon-r2", members=[f"canonr2-{i:03d}" for i in range(80)],
            with_contacts=True)

        barrier = threading.Barrier(2)
        adp1, adp2 = FakeSmsAdapter(), FakeSmsAdapter()
        race_out: dict[str, object] = {}

        def mixed_worker(label: str, tid: str, oid: str, adp: FakeSmsAdapter):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (T1,))
                barrier.wait(timeout=10)
                race_out[label] = run_send(
                    conn, tenant_id=tid, outbox_id=oid, claimant=f"w-{label}",
                    adapter=adp, send_clock=clock2)
            except Exception as exc:  # noqa: BLE001 — captured as outcome
                race_out[label] = exc
            finally:
                conn.close()

        th1 = threading.Thread(target=mixed_worker,
                               args=("hyphenless", hyphenless, o3, adp1))
        th2 = threading.Thread(target=mixed_worker,
                               args=("uppercase", uppercase, o4, adp2))
        th1.start()
        th2.start()
        th1.join(timeout=30)
        th2.join(timeout=30)
        ok_n = sum(isinstance(v, dict) for v in race_out.values())
        ref_n = sum(isinstance(v, AggregateCapExceeded)
                    for v in race_out.values())
        self.assertEqual((ok_n, ref_n), (1, 1),
                         f"mixed UUID spelling race outcomes: {race_out!r}")
        self.assertEqual(len(adp1.sent) + len(adp2.sent), 80)

    def test_stamp_aggregate_cap_hold_does_not_stamp_already_executed_outbox(self):
        clock = self._fresh_clock()
        _, notice_id, outbox_id = self._create_notice(
            tag="exec-guard", members=[f"execg-{i:03d}" for i in range(5)])
        self._dispatch_fence(outbox_id=outbox_id, claimant="w-execg",
                             clock=clock)
        synthetic_decision = AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=86400,
            prior_distinct=100,
            candidate_distinct=60,
            combined_distinct=160,
            in_flight_distinct=160,
            reason="synthetic hold probe",
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            stamp_aggregate_cap_hold(
                cur, tenant_id=T1, outbox_id=outbox_id,
                decision=synthetic_decision, held_at=clock)
            stamp_aggregate_cap_hold(
                cur, tenant_id=T1, notice_id=notice_id,
                decision=synthetic_decision, held_at=clock)
            cur.execute("SELECT state, payload_ref FROM spine.outbox "
                        "WHERE outbox_id = %s", (outbox_id,))
            state, payload_ref = cur.fetchone()
        self.assertEqual(state, "executed")
        self.assertNotIn(
            "aggregate_cap_hold", payload_ref,
            "stamp_aggregate_cap_hold must never poison an already-executed row",
        )

    def test_future_window_dispatch_does_not_block_earlier_window(self):
        early_clock = self._fresh_clock()
        future_clock = self._fresh_clock()
        _, _, o_future = self._create_notice(
            tag="ub-future", members=[f"ubf-{i:03d}" for i in range(100)])
        self._dispatch_fence(outbox_id=o_future, claimant="w-ub-future",
                             clock=future_clock)
        # Dispatching 80 people in the earlier window MUST succeed because the
        # rolling window is strictly bounded above by `<= window_clock`.
        _, _, o_early = self._create_notice(
            tag="ub-early", members=[f"ube-{i:03d}" for i in range(80)])
        self._dispatch_fence(outbox_id=o_early, claimant="w-ub-early",
                             clock=early_clock)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                        (o_early,))
            self.assertEqual(cur.fetchone()[0], "executed")


if __name__ == "__main__":
    unittest.main()
