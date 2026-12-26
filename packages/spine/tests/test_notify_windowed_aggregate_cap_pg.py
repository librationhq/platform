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
import uuid
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker as worker_mod  # noqa: E402
from packages.spine.notify.aggregate_cap import (  # noqa: E402
    AggregateCapDecision,
    AggregateCapExceeded,
    THAW_LEASE_SECONDS,
    check_windowed_aggregate_cap,
    lock_tenant_aggregate_cap,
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
    clear_notice_thaw,
    current_epoch,
    proceed_to_wire,
    verify_hold_epoch,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    expire_due_notices,
    resolve_notice,
)
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    reconcile_ambiguous,
    record_dlr,
    record_endpoint_suppression,
    release_deferred,
    run_send,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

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

    def __init__(self, on_send=None):
        self.sent: list[tuple[str, str]] = []
        self._lock = threading.Lock()
        self._on_send = on_send

    def send(self, *, endpoint, body, client_ref):
        if self._on_send is not None:
            self._on_send(len(self.sent), endpoint, body, client_ref)
        with self._lock:
            self.sent.append((endpoint, client_ref))
        return f"SM-{client_ref[:8]}"


class AmbiguousSmsAdapter:
    wire = "fake"

    def __init__(self):
        self.attempted: list[tuple[str, str]] = []
        self._lock = threading.Lock()

    def send(self, *, endpoint, body, client_ref, subject=None):
        with self._lock:
            self.attempted.append((endpoint, client_ref))
        raise SendAmbiguous("transport dropped after bytes left the wire")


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
                seed_approver_cur(cur, tenant, APPROVER)
                seed_approver_cur(cur, tenant, SECOND_APPROVER)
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

    def _fresh_tenant(self, tag: str) -> str:
        """Create and return an isolated synthetic campus tenant for live
        DB-clock tests (`run_send` / `release_deferred` / `verify_hold_epoch`)."""
        tid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"agg-cap-{tag}.example.edu"))
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic, timezone) VALUES (%s, %s, %s, true, "
                "'America/New_York') ON CONFLICT (tenant_id) DO NOTHING",
                (tid, f"agg-cap-{tag}", f"Aggregate Cap Campus {tag}"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            seed_approver_cur(cur, tid, APPROVER)
            seed_approver_cur(cur, tid, SECOND_APPROVER)
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES "
                "(%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"655\"}') "
                "ON CONFLICT DO NOTHING",
                (tid, RELEASE_T1, self.ontology),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return tid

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
        release = RELEASE_T2 if tenant_id == T2 else RELEASE_T1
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
        # Part A: Two concurrent `run_send` workers racing on 80 + 80 people
        # with skewed Python send_clocks (T+1ms vs T) on a live DB clock:
        # Gate 6 uses PostgreSQL `clock_timestamp()` under pg_advisory_xact_lock
        # so skewed Python clocks can NEVER emit 160 in 1ms.
        tid_race = self._fresh_tenant("race-run")
        base = self._base_clock
        _, _, o_a = self._create_notice(
            tenant_id=tid_race, tag="race-a",
            members=[f"racea-{i:03d}" for i in range(80)],
            with_contacts=True)
        _, _, o_b = self._create_notice(
            tenant_id=tid_race, tag="race-b",
            members=[f"raceb-{i:03d}" for i in range(80)],
            with_contacts=True)

        barrier = threading.Barrier(2)
        adapter_a = FakeSmsAdapter()
        adapter_b = FakeSmsAdapter()
        outcomes: dict[str, object] = {}

        def worker(label: str, outbox_id: str, adapter: FakeSmsAdapter,
                   worker_clock: datetime):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (tid_race,))
                barrier.wait(timeout=10)
                outcomes[label] = run_send(
                    conn,
                    tenant_id=tid_race,
                    outbox_id=outbox_id,
                    claimant=f"w-{label}",
                    adapter=adapter,
                    send_clock=worker_clock,
                )
            except Exception as exc:  # noqa: BLE001 — captured as outcome
                outcomes[label] = exc
            finally:
                conn.close()

        t_a = threading.Thread(
            target=worker,
            args=("a", o_a, adapter_a, base + timedelta(milliseconds=1)))
        t_b = threading.Thread(
            target=worker,
            args=("b", o_b, adapter_b, base))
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
        tid_qh = self._fresh_tenant("qh-lower-cap")
        _, n_h1, o_h1 = self._create_notice(
            tenant_id=tid_qh, tag="hold-1",
            members=[f"hold1-{i:03d}" for i in range(60)],
            with_contacts=True, urgent=False)
        _, n_h2, o_h2 = self._create_notice(
            tenant_id=tid_qh, tag="hold-2",
            members=[f"hold2-{i:03d}" for i in range(60)],
            with_contacts=True, urgent=False)
        # Dispatch both at 23:30 campus-local so quiet hours (22:00-07:00) hold them.
        local_day = self._base_clock.astimezone(ZoneInfo("America/New_York"))
        night_local = local_day.replace(hour=23, minute=30, second=0, microsecond=0)
        if night_local < local_day:
            night_local += timedelta(days=1)
        night_clock = night_local.astimezone(timezone.utc)
        adapter = FakeSmsAdapter()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_qh,))
        run_send(self.conn, tenant_id=tid_qh, outbox_id=o_h1, claimant="w-h1",
                 adapter=adapter, send_clock=night_clock)
        run_send(self.conn, tenant_id=tid_qh, outbox_id=o_h2, claimant="w-h2",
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
                verify_hold_epoch(self.conn, tenant_id=tid_qh, notice_id=n_h1,
                                  window_clock=morning_clock)
            out = release_deferred(self.conn, tenant_id=tid_qh, adapter=adapter,
                                   send_clock=morning_clock)
        finally:
            self._restore_cap()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        # Under cap=100, two 60-person notices (120 combined > 100) cannot BOTH
        # release: n_h1 is refused & held on verify_hold_epoch, and under
        # R2-D4(b) its 60 unsent held rows do not deadlock n_h2 (60 <= 100).
        self.assertLessEqual(
            len(adapter.sent), 100,
            "lowered aggregate cap must prevent both 60-person notices releasing (120 > 100)",
        )
        self.assertEqual(len(adapter.sent), 60)
        refused_ids = {r["notice_id"] for r in out if r.get("epoch_refused")}
        self.assertIn(n_h1, refused_ids)
        self.assertNotIn(n_h2, refused_ids)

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
        tid_cr = self._fresh_tenant("canon-race")
        cr_hyphenless = tid_cr.replace("-", "")
        cr_uppercase = tid_cr.upper()
        _, _, o3 = self._create_notice(
            tenant_id=tid_cr, tag="canon-r1",
            members=[f"canonr1-{i:03d}" for i in range(80)],
            with_contacts=True)
        _, _, o4 = self._create_notice(
            tenant_id=tid_cr, tag="canon-r2",
            members=[f"canonr2-{i:03d}" for i in range(80)],
            with_contacts=True)

        barrier = threading.Barrier(2)
        adp1, adp2 = FakeSmsAdapter(), FakeSmsAdapter()
        race_out: dict[str, object] = {}

        def mixed_worker(label: str, tid: str, oid: str, adp: FakeSmsAdapter):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (tid_cr,))
                barrier.wait(timeout=10)
                race_out[label] = run_send(
                    conn, tenant_id=tid, outbox_id=oid, claimant=f"w-{label}",
                    adapter=adp)
            except Exception as exc:  # noqa: BLE001 — captured as outcome
                race_out[label] = exc
            finally:
                conn.close()

        th1 = threading.Thread(target=mixed_worker,
                               args=("hyphenless", cr_hyphenless, o3, adp1))
        th2 = threading.Thread(target=mixed_worker,
                               args=("uppercase", cr_uppercase, o4, adp2))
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

    def test_held_25h_notice_accepted_recently_blocks_5m_notice(self):
        # Side-Kick P0: A notice dispatched & minted 25h ago that was actually
        # accepted by the provider 5m ago (`accepted_at = t0 + 25h`) MUST count
        # toward the rolling 24h cap against a new 80-person notice at t0+25h+5m.
        tid = self._fresh_tenant("held-25h")
        t0 = self._fresh_clock()
        accepted_at = t0 + timedelta(hours=25)
        members_a = [f"h25a-{i:03d}" for i in range(80)]
        _, n_a, o_a = self._create_notice(
            tenant_id=tid, tag="h25-a", members=members_a)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o_a, claimant="w-h25-a", clock=t0)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (accepted_at, tid, n_a),
            )
            for idx, mref in enumerate(members_a):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, receipt_ref, created_at, updated_at, accepted_at) "
                    "VALUES (%s, %s, %s, 'sms', %s, 'dispatched', %s, %s, %s, %s)",
                    (
                        tid,
                        n_a,
                        mref,
                        "+1201" + f"55501{idx % 100:02d}",
                        f"SM-h25-{idx:03d}",
                        t0,
                        accepted_at,
                        accepted_at,
                    ),
                )
        _, _, o_b = self._create_notice(
            tenant_id=tid, tag="h25-b",
            members=[f"h25b-{i:03d}" for i in range(80)])
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
        try:
            with self.assertRaises(AggregateCapExceeded) as caught:
                claim_for_send(
                    self.conn, tenant_id=tid, outbox_id=o_b, claimant="w-h25-b",
                    lease_seconds=60,
                    window_clock=accepted_at + timedelta(minutes=5))
            self.assertEqual(caught.exception.decision.combined_distinct, 160)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_quiet_hours_backlog_cannot_burst_on_thaw_sequential_or_concurrent(self):
        # Side-Kick P0: Multiple 80-person notices dispatched >1h apart under a
        # 1h rolling window and deferred to morning thaw MUST NOT burst past 150
        # sequentially OR concurrently when thawing together.
        t0 = self._fresh_clock()
        thaw_clock = t0 + timedelta(hours=8)

        def seed_held_backlog(tid: str, count: int, prefix: str) -> list[str]:
            notice_ids: list[str] = []
            for k in range(count):
                dispatch_t = t0 + timedelta(hours=2 * k)
                members = [f"{prefix}-{k}-{i:03d}" for i in range(80)]
                _, nid, oid = self._create_notice(
                    tenant_id=tid, tag=f"{prefix}-{k}", members=members,
                    urgent=False)
                self._dispatch_fence(
                    tenant_id=tid, outbox_id=oid,
                    claimant=f"w-{prefix}-{k}", clock=dispatch_t)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                    cur.execute(
                        "UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = %s + interval '7 days' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (thaw_clock, tid, nid),
                    )
                    for idx, mref in enumerate(members):
                        cur.execute(
                            "INSERT INTO spine.delivery_projections "
                            "(tenant_id, notice_id, recipient_ref, channel, "
                            "endpoint, state, deferred_until, created_at, "
                            "updated_at) VALUES "
                            "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                            (
                                tid,
                                nid,
                                mref,
                                "+1201" + f"55501{idx % 100:02d}",
                                thaw_clock,
                                dispatch_t,
                                dispatch_t,
                            ),
                        )
                notice_ids.append(nid)
            return notice_ids

        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = "
                "'{\"cap\": 150, \"window_seconds\": 3600}' "
                "WHERE policy_key = 'blast_radius_cap'"
            )
        try:
            # Part A: Sequential thaw — 4 notices x 80 = 320 queued; only 1st passes!
            tid_seq = self._fresh_tenant("qh-burst-seq")
            nids = seed_held_backlog(tid_seq, 4, "qbs")
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_seq,))
            verify_hold_epoch(self.conn, tenant_id=tid_seq, notice_id=nids[0],
                              window_clock=thaw_clock)
            for later_nid in nids[1:]:
                with self.assertRaises(AggregateCapExceeded):
                    verify_hold_epoch(self.conn, tenant_id=tid_seq,
                                      notice_id=later_nid,
                                      window_clock=thaw_clock)

            # Part B: Concurrent thaw race — 2 workers wake on 80 + 80 simultaneously!
            tid_conc = self._fresh_tenant("qh-burst-conc")
            race_nids = seed_held_backlog(tid_conc, 2, "qbc")
            barrier = threading.Barrier(2)
            results: dict[str, object] = {}

            def thaw_worker(label: str, nid: str):
                conn = psycopg.connect(db_util.DSN, autocommit=True)
                try:
                    with conn.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                    (tid_conc,))
                    barrier.wait(timeout=10)
                    verify_hold_epoch(conn, tenant_id=tid_conc, notice_id=nid,
                                      window_clock=thaw_clock)
                    results[label] = "allowed"
                except Exception as exc:  # noqa: BLE001 — captured as outcome
                    results[label] = exc
                finally:
                    conn.close()

            t1 = threading.Thread(target=thaw_worker, args=("n0", race_nids[0]))
            t2 = threading.Thread(target=thaw_worker, args=("n1", race_nids[1]))
            t1.start()
            t2.start()
            t1.join(timeout=30)
            t2.join(timeout=30)
            allowed_n = sum(v == "allowed" for v in results.values())
            refused_n = sum(isinstance(v, AggregateCapExceeded)
                            for v in results.values())
            self.assertEqual((allowed_n, refused_n), (1, 1),
                             f"concurrent thaw race outcomes: {results!r}")
        finally:
            self._restore_cap()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_uppercase_notice_id_cannot_bypass_hold_outbox_claims_or_self_block(self):
        # Side-Kick P0: Uppercase UUID in outbox.payload_ref->>'notice_id' must
        # neither self-block (80 -> 160) nor skip prior dispatches/holds/claims.
        tid = self._fresh_tenant("upper-nid")
        t0 = self._fresh_clock()
        _, n_a, o_a = self._create_notice(
            tenant_id=tid, tag="upn-a",
            members=[f"upna-{i:03d}" for i in range(80)])
        _, n_b, o_b = self._create_notice(
            tenant_id=tid, tag="upn-b",
            members=[f"upnb-{i:03d}" for i in range(80)])
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            # Store UPPERCASE notice_id strings on both outbox rows.
            cur.execute(
                "UPDATE spine.outbox SET payload_ref = jsonb_build_object("
                "'notice_id', upper(payload_ref->>'notice_id')) "
                "WHERE tenant_id = %s AND outbox_id IN (%s, %s)",
                (tid, o_a, o_b),
            )
        try:
            # Notice A (80 people) with uppercase notice_id MUST NOT self-block!
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_a, claimant="w-upn-a", clock=t0)
            # Notice B (80 different people) with uppercase notice_id MUST see
            # Notice A (160 > 150) and record a sticky hold with approval_id.
            with self.assertRaises(AggregateCapExceeded) as caught:
                claim_for_send(
                    self.conn, tenant_id=tid, outbox_id=o_b, claimant="w-upn-b",
                    lease_seconds=60, window_clock=t0 + timedelta(minutes=5))
            self.assertEqual(caught.exception.decision.combined_distinct, 160)
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT payload_ref->'aggregate_cap_hold' FROM spine.outbox "
                    "WHERE outbox_id = %s",
                    (o_b,),
                )
                hold = cur.fetchone()[0]
            self.assertIsInstance(hold, dict)
            self.assertTrue(hold.get("held"))
            self.assertIsNotNone(hold.get("approval_id"))
            # After 25h, retrying Notice B via BOTH lowercase and uppercase
            # notice_id MUST still see the sticky hold (`held_prior=True`).
            later = t0 + timedelta(hours=25)
            for spelling in (n_b.lower(), n_b.upper()):
                with self.assertRaises(AggregateCapExceeded) as again:
                    current_epoch(self.conn, tenant_id=tid, notice_id=spelling,
                                  window_clock=later)
                self.assertTrue(again.exception.decision.held_prior)
            # Live in-flight claim with uppercase notice_id MUST block sibling.
            t1 = self._fresh_clock()
            _, n_c, o_c = self._create_notice(
                tenant_id=tid, tag="upn-c",
                members=[f"upnc-{i:03d}" for i in range(80)])
            _, _, o_d = self._create_notice(
                tenant_id=tid, tag="upn-d",
                members=[f"upnd-{i:03d}" for i in range(80)])
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.outbox SET payload_ref = jsonb_build_object("
                    "'notice_id', upper(payload_ref->>'notice_id')) "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (tid, o_c),
                )
            claim_for_send(self.conn, tenant_id=tid, outbox_id=o_c,
                           claimant="w-upn-c", lease_seconds=60,
                           window_clock=t1)
            with self.assertRaises(AggregateCapExceeded):
                claim_for_send(self.conn, tenant_id=tid, outbox_id=o_d,
                               claimant="w-upn-d", lease_seconds=60,
                               window_clock=t1)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_two_human_candidate_proceeds_and_hold_respects_claimant_lease(self):
        # Side-Kick P1: (1) A candidate notice approved by TWO DISTINCT humans
        # MUST proceed even when single-signature traffic saturated 150/150;
        # (2) stamp_aggregate_cap_hold respects claimant lease and pending state;
        # (3) endpoint_suppressed rows (valid 0070 state) are excluded from counts.
        tid = self._fresh_tenant("twoh-cand")
        t0 = self._fresh_clock()
        try:
            # Saturate single-signature cap (150/150).
            _, _, o_sat = self._create_notice(
                tenant_id=tid, tag="twohc-sat",
                members=[f"tsat-{i:03d}" for i in range(150)])
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_sat, claimant="w-tsat", clock=t0)

            # Build a candidate notice of 80 new people with TWO DISTINCT HUMANS
            # in `spine.approvals.artifact.second_approval`, pending on outbox.
            space = "space-agg-twohc-cand"
            members = [f"tcand-{i:03d}" for i in range(80)]
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'space', 'Two-Human Hall', "
                    "'asserted_fact', '{\"source_document\":\"fictional.pdf\"}') "
                    "ON CONFLICT DO NOTHING",
                    (tid, RELEASE_T1, self.ontology, space),
                )
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) "
                    "VALUES (%s, 'triaged') RETURNING card_id",
                    (tid,),
                )
                card_id = str(cur.fetchone()[0])
                for mref in members:
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, "
                        "entity_ref, relation, valid_from, source, as_of, "
                        "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                        "'sis.housing', %s, %s)",
                        (tid, mref, space, FIXTURE_AS_OF - timedelta(days=30),
                         FIXTURE_AS_OF - timedelta(hours=1), FIXTURE_AS_OF),
                    )
            drafted = assess_and_draft(
                self.conn, tenant_id=tid, card_id=card_id, entities=[space],
                owner_ref="ops-lead", now=FIXTURE_AS_OF)
            n_twoh = drafted["notice_id"]
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT snapshot_id FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY created_at DESC LIMIT 1",
                    (tid, card_id),
                )
                snap_id = str(cur.fetchone()[0])
            art = rendering_artifact(
                self.conn, tenant_id=tid, snapshot_id=snap_id, notice_id=n_twoh)
            art["second_approval"] = {"approver_ref": SECOND_APPROVER}
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, "
                    "approver_ref, reason, rendering_hash, artifact) VALUES "
                    "(%s, %s, %s, %s, %s, %s) RETURNING approval_id",
                    (tid, card_id, APPROVER, "two-human candidate approval",
                     artifact_hash(art), json.dumps(art)),
                )
                appr_id = cur.fetchone()[0]
                cur.execute(
                    "UPDATE spine.notices SET state = 'approved', "
                    "approval_id = %s WHERE tenant_id = %s AND notice_id = %s "
                    "AND state = 'draft'",
                    (appr_id, tid, n_twoh),
                )
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref) VALUES (%s, 'notice.dispatch', %s) "
                    "RETURNING outbox_id",
                    (tid, json.dumps({"notice_id": n_twoh})),
                )
                o_twoh = str(cur.fetchone()[0])

            # Two-human candidate MUST claim & proceed past 150 single-sig cap!
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_twoh, claimant="w-twoh-cand",
                clock=t0 + timedelta(minutes=2))
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                            (o_twoh,))
                self.assertEqual(cur.fetchone()[0], "executed")

            # Claimant-lease & pending guard on stamp_aggregate_cap_hold:
            t1 = self._fresh_clock()
            _, n_lease, o_lease = self._create_notice(
                tenant_id=tid, tag="lease-guard",
                members=[f"lg-{i:03d}" for i in range(5)])
            ep = claim_for_send(self.conn, tenant_id=tid, outbox_id=o_lease,
                                claimant="w-real-owner", lease_seconds=60,
                                window_clock=t1)
            synth = AggregateCapDecision(
                allowed=False, held_prior=False, cap=150, window_seconds=86400,
                prior_distinct=150, candidate_distinct=5, combined_distinct=155,
                in_flight_distinct=155, reason="lease guard probe")
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                # Wrong claimant AND expected_state='pending' MUST NOT stamp!
                stamp_aggregate_cap_hold(
                    cur, tenant_id=tid, outbox_id=o_lease, decision=synth,
                    held_at=t1, claimant="w-imposter",
                    approval_id=ep["approval"]["approval_id"])
                stamp_aggregate_cap_hold(
                    cur, tenant_id=tid, outbox_id=o_lease, decision=synth,
                    held_at=t1, expected_state="pending",
                    approval_id=ep["approval"]["approval_id"])
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_lease,))
                self.assertNotIn("aggregate_cap_hold", cur.fetchone()[0])
                # Real live lease-holder DOES stamp with approval_id!
                stamp_aggregate_cap_hold(
                    cur, tenant_id=tid, outbox_id=o_lease, decision=synth,
                    held_at=t1, claimant="w-real-owner",
                    approval_id=ep["approval"]["approval_id"])
                cur.execute("SELECT payload_ref->'aggregate_cap_hold' "
                            "FROM spine.outbox WHERE outbox_id = %s", (o_lease,))
                hold_row = cur.fetchone()[0]
                self.assertEqual(hold_row["approval_id"],
                                 ep["approval"]["approval_id"])
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_endpoint_suppressed_rows_excluded_and_valid_0070_states_counted(self):
        # Side-Kick P1: Source 2 queries valid migration 0070 states only
        # (`endpoint_suppressed` excluded; `dispatched` counted).
        tid = self._fresh_tenant("suppressed-0070")
        t0 = self._fresh_clock()
        try:
            # Seed a notice whose outbox stays pending (never executed) and
            # whose delivery_projections have 100 endpoint_suppressed rows and
            # 60 dispatched rows so Source 2 owns its accounting.
            _, n_mix, _ = self._create_notice(
                tenant_id=tid, tag="mix-0070",
                members=[f"m070-{i:03d}" for i in range(5)])
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = %s + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (t0, tid, n_mix),
                )
                for idx in range(100):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, "
                        "endpoint, state, detail, created_at, updated_at) "
                        "VALUES (%s, %s, %s, 'sms', %s, 'endpoint_suppressed', "
                        "'opted_out', %s, %s)",
                        (tid, n_mix, f"sup-{idx:03d}",
                         "+1201" + f"55501{idx % 100:02d}", t0, t0),
                    )
                for idx in range(60):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, "
                        "endpoint, state, receipt_ref, created_at, "
                        "updated_at, accepted_at) VALUES "
                        "(%s, %s, %s, 'sms', %s, 'dispatched', %s, %s, %s, %s)",
                        (tid, n_mix, f"dsp-{idx:03d}",
                         "+1201" + f"55501{idx % 100:02d}",
                         f"SM-070-{idx:03d}", t0, t0, t0),
                    )
            # 60 dispatched + 80 new = 140 <= 150 -> MUST SUCCEED (100 suppressed excluded)
            _, _, o_ok = self._create_notice(
                tenant_id=tid, tag="mix-ok",
                members=[f"mok-{i:03d}" for i in range(80)])
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_ok, claimant="w-mok",
                clock=t0 + timedelta(minutes=5))
            # 60 + 80 + 20 = 160 > 150 -> MUST FAIL (the 60 dispatched DID count)
            _, _, o_over = self._create_notice(
                tenant_id=tid, tag="mix-over",
                members=[f"mover-{i:03d}" for i in range(20)])
            with self.assertRaises(AggregateCapExceeded) as caught:
                claim_for_send(
                    self.conn, tenant_id=tid, outbox_id=o_over,
                    claimant="w-mover", lease_seconds=60,
                    window_clock=t0 + timedelta(minutes=6))
            self.assertEqual(caught.exception.decision.combined_distinct, 160)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_braced_whitespace_uuid_parity_and_urn_uuid_refused(self):
        # Attacker P0 Finding 1: space-padded + curly-braced UUIDs must match
        # identically in Python and PostgreSQL `::uuid`, while `urn:uuid:` is
        # rejected by both (zero divergence).
        tid = self._fresh_tenant("braced-uuid")
        t0 = self._fresh_clock()
        _, n_a, o_a = self._create_notice(
            tenant_id=tid, tag="br-a",
            members=[f"bra-{i:03d}" for i in range(80)])
        _, n_b, o_b = self._create_notice(
            tenant_id=tid, tag="br-b",
            members=[f"brb-{i:03d}" for i in range(80)])
        _, n_urn, o_urn = self._create_notice(
            tenant_id=tid, tag="br-urn",
            members=[f"brurn-{i:03d}" for i in range(5)])
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.outbox SET payload_ref = jsonb_build_object("
                "'notice_id', '  {' || upper(payload_ref->>'notice_id') || '}  ') "
                "WHERE tenant_id = %s AND outbox_id IN (%s, %s)",
                (tid, o_a, o_b),
            )
            cur.execute(
                "UPDATE spine.outbox SET payload_ref = jsonb_build_object("
                "'notice_id', 'urn:uuid:' || (payload_ref->>'notice_id')) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (tid, o_urn),
            )
        try:
            # Braced + space-padded Notice A dispatches cleanly (no self-block).
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_a, claimant="w-br-a", clock=t0)
            # Braced + space-padded Notice B sees Notice A -> 160 > 150 -> held.
            with self.assertRaises(AggregateCapExceeded) as caught:
                claim_for_send(
                    self.conn, tenant_id=tid, outbox_id=o_b, claimant="w-br-b",
                    lease_seconds=60, window_clock=t0 + timedelta(minutes=5))
            self.assertEqual(caught.exception.decision.combined_distinct, 160)
            # Sticky hold is still enforced 25h later under any valid spelling.
            later = t0 + timedelta(hours=25)
            for spelling in (n_b, f"  {{{n_b.upper()}}}  "):
                with self.assertRaises(AggregateCapExceeded) as again:
                    current_epoch(self.conn, tenant_id=tid, notice_id=spelling,
                                  window_clock=later)
                self.assertTrue(again.exception.decision.held_prior)
            # `urn:uuid:` is refused cleanly by `_notice_of` (no silent SQL NULL).
            with self.assertRaises(EpochStale):
                claim_for_send(
                    self.conn, tenant_id=tid, outbox_id=o_urn,
                    claimant="w-br-urn", lease_seconds=60, window_clock=later)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_lock_waiting_verify_hold_and_proceed_use_clock_timestamp(self):
        # Attacker P1 Finding 3: A transaction that begins BEFORE expiry /
        # lease_expires_at and waits behind `pg_advisory_xact_lock` until AFTER
        # the deadline MUST refuse using `clock_timestamp()`, never stale `now()`.
        import time

        tid = self._fresh_tenant("lock-clock")
        _, n_exp, o_exp = self._create_notice(
            tenant_id=tid, tag="lc-exp",
            members=[f"lce-{i:03d}" for i in range(5)])
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o_exp, claimant="w-lc-exp",
            clock=self._base_clock)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = clock_timestamp() + interval '500 milliseconds' "
                "WHERE tenant_id = %s AND notice_id = %s "
                "RETURNING expiry",
                (tid, n_exp),
            )
            exp_ts = cur.fetchone()[0]
        locked = threading.Event()
        release_lock = threading.Event()
        outcome: dict[str, object] = {}

        def holder():
            c = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with c.transaction(), c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                    lock_tenant_aggregate_cap(cur, tenant_id=tid)
                    locked.set()
                    release_lock.wait(timeout=10)
            finally:
                c.close()

        def waiter():
            c = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                verify_hold_epoch(c, tenant_id=tid, notice_id=n_exp)
                outcome["verify"] = "allowed"
            except Exception as exc:  # noqa: BLE001 — captured as outcome
                outcome["verify"] = exc
            finally:
                c.close()

        t_hold = threading.Thread(target=holder)
        t_hold.start()
        self.assertTrue(locked.wait(timeout=10))
        t_wait = threading.Thread(target=waiter)
        t_wait.start()
        # Wait deterministically until PG confirms waiter is blocked on the
        # advisory lock (so its transaction's `now()` is frozen) AND
        # `clock_timestamp()` has moved strictly past `exp_ts`.
        deadline = time.monotonic() + 5.0
        waiter_blocked = False
        while time.monotonic() < deadline:
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT EXISTS (SELECT 1 FROM pg_locks "
                    "               WHERE locktype = 'advisory' AND NOT granted), "
                    "       clock_timestamp() > %s",
                    (exp_ts,),
                )
                blocked, past = cur.fetchone()
            waiter_blocked = waiter_blocked or bool(blocked)
            if waiter_blocked and past:
                break
            time.sleep(0.02)
        release_lock.set()
        t_hold.join(timeout=10)
        t_wait.join(timeout=10)
        self.assertTrue(waiter_blocked, "waiter never blocked on advisory lock")
        self.assertIsInstance(
            outcome.get("verify"), EpochStale,
            f"verify_hold_epoch admitted an expired notice after waiting on lock: {outcome!r}",
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f1_deferred_notice_refused_at_thaw_stays_held_after_window_slides_on(self):
        # Side-Kick Round 1 P0 (PG-F1): A deferred/quiet-hours notice refused
        # for breaching the rolling aggregate cap at thaw MUST persist a durable
        # PII-free `aggregate_cap_hold` marker and MUST NOT auto-release when
        # `window_seconds + 1s` later the prior notice ages out of the window.
        tid = self._fresh_tenant("pg-f1-hold")
        t0 = self._fresh_clock()
        thaw_clock = t0 + timedelta(hours=8)
        nids: list[str] = []
        oids: list[str] = []
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = "
                "'{\"cap\": 150, \"window_seconds\": 3600}' "
                "WHERE policy_key = 'blast_radius_cap'"
            )
        try:
            for k in range(2):
                dispatch_t = t0 + timedelta(hours=2 * k)
                members = [f"f1m-{k}-{i:03d}" for i in range(80)]
                _, nid, oid = self._create_notice(
                    tenant_id=tid, tag=f"pg-f1-{k}", members=members, urgent=False)
                self._dispatch_fence(
                    tenant_id=tid, outbox_id=oid, claimant=f"w-f1-{k}",
                    clock=dispatch_t)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                    cur.execute(
                        "UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = %s + interval '7 days' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (thaw_clock, tid, nid),
                    )
                    for idx, mref in enumerate(members):
                        cur.execute(
                            "INSERT INTO spine.delivery_projections "
                            "(tenant_id, notice_id, recipient_ref, channel, "
                            "endpoint, state, deferred_until, created_at, "
                            "updated_at) VALUES "
                            "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                            (tid, nid, mref, "+1201" + f"55501{idx % 100:02d}",
                             thaw_clock, dispatch_t, dispatch_t),
                        )
                nids.append(nid)
                oids.append(oid)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            # N1 thaws (80 <= 150) and drives its rows onto the wire (dispatched,
            # accepted_at = thaw_clock — matching real release_deferred).
            verify_hold_epoch(self.conn, tenant_id=tid, notice_id=nids[0],
                              window_clock=thaw_clock)
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.delivery_projections SET state = 'sending', "
                    "updated_at = %s WHERE tenant_id = %s AND notice_id = %s "
                    "AND state = 'queued'",
                    (thaw_clock, tid, nids[0]),
                )
                cur.execute(
                    "UPDATE spine.delivery_projections SET state = 'dispatched', "
                    "receipt_ref = 'SM-f1-' || delivery_id::text, "
                    "updated_at = %s, accepted_at = %s "
                    "WHERE tenant_id = %s AND notice_id = %s AND state = 'sending'",
                    (thaw_clock, thaw_clock, tid, nids[0]),
                )
            # N2 breaches rolling cap at thaw (160 > 150) -> refused AND stamped!
            with self.assertRaises(AggregateCapExceeded) as refused:
                verify_hold_epoch(self.conn, tenant_id=tid, notice_id=nids[1],
                                  window_clock=thaw_clock)
            self.assertFalse(refused.exception.decision.held_prior)
            self.assertEqual(refused.exception.decision.combined_distinct, 160)

            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (oids[1],))
                payload = cur.fetchone()[0]
            hold = payload.get("aggregate_cap_hold")
            self.assertIsInstance(hold, dict,
                                  "PG-F1: N2 outbox row must persist aggregate_cap_hold")
            self.assertTrue(hold.get("held"))
            self.assertEqual(hold.get("combined_distinct"), 160)
            self.assertNotIn("f1m-1-000", json.dumps(payload))

            # Advance window_seconds + 1s: N1 has completely aged out, yet N2
            # MUST stay held (no auto-release without two-human approval!).
            after_window = thaw_clock + timedelta(seconds=3601)
            with self.assertRaises(AggregateCapExceeded) as still_held:
                verify_hold_epoch(self.conn, tenant_id=tid, notice_id=nids[1],
                                  window_clock=after_window)
            self.assertTrue(still_held.exception.decision.held_prior)
        finally:
            self._restore_cap()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f2_concurrent_thaw_of_outboxless_queued_notices_cannot_exceed_cap(self):
        # Side-Kick Round 1 P0 (PG-F2): Two concurrent 80-person thaws on
        # queued notices minted WITHOUT any spine.outbox row MUST serialize and
        # admit at most ONE (never 2x80 = 160 > 150).
        tid = self._fresh_tenant("pg-f2-outboxless")
        t0 = self._fresh_clock()
        thaw_clock = t0 + timedelta(hours=10)
        nids: list[str] = []
        for k in range(2):
            members = [f"f2m-{k}-{i:03d}" for i in range(80)]
            _, nid, oid = self._create_notice(
                tenant_id=tid, tag=f"pg-f2-{k}", members=members, urgent=False)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                # Delete the pending outbox row to produce an outbox-less queued notice.
                cur.execute("DELETE FROM spine.outbox WHERE tenant_id = %s "
                            "AND outbox_id = %s", (tid, oid))
                cur.execute(
                    "UPDATE spine.notices SET state = 'dispatching', "
                    "expiry = %s + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (thaw_clock, tid, nid),
                )
                for idx, mref in enumerate(members):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, "
                        "endpoint, state, deferred_until, created_at, "
                        "updated_at) VALUES "
                        "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                        (tid, nid, mref, "+1201" + f"55501{idx % 100:02d}",
                         thaw_clock, t0, t0),
                    )
            nids.append(nid)

        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = "
                "'{\"cap\": 150, \"window_seconds\": 3600}' "
                "WHERE policy_key = 'blast_radius_cap'"
            )
        try:
            barrier = threading.Barrier(2)
            results: dict[str, object] = {}

            def worker(label: str, nid: str):
                c = psycopg.connect(db_util.DSN, autocommit=True)
                try:
                    with c.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                    (tid,))
                    barrier.wait(timeout=10)
                    verify_hold_epoch(c, tenant_id=tid, notice_id=nid,
                                      window_clock=thaw_clock)
                    results[label] = "allowed"
                except Exception as exc:  # noqa: BLE001 — captured as outcome
                    results[label] = exc
                finally:
                    c.close()

            ta = threading.Thread(target=worker, args=("a", nids[0]))
            tb = threading.Thread(target=worker, args=("b", nids[1]))
            ta.start()
            tb.start()
            ta.join(timeout=30)
            tb.join(timeout=30)

            allowed_n = sum(v == "allowed" for v in results.values())
            refused_n = sum(isinstance(v, AggregateCapExceeded)
                            for v in results.values())
            self.assertEqual(
                (allowed_n, refused_n), (1, 1),
                f"PG-F2: outbox-less concurrent thaw must admit at most 1, got {results!r}",
            )
            # Once winner actually drives its rows onto the wire, retrying the
            # outbox-less loser stamps a durable sticky hold and stays held
            # even after window_seconds + 1s (F1+F2+R2-F1).
            winner_nid = nids[0] if results["a"] == "allowed" else nids[1]
            loser_nid = nids[1] if results["a"] == "allowed" else nids[0]
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "UPDATE spine.delivery_projections SET state = 'sending', "
                    "updated_at = %s WHERE tenant_id = %s AND notice_id = %s "
                    "AND state = 'queued'",
                    (thaw_clock, tid, winner_nid),
                )
                cur.execute(
                    "UPDATE spine.delivery_projections SET state = 'dispatched', "
                    "receipt_ref = 'SM-f2-' || delivery_id::text, "
                    "updated_at = %s, accepted_at = %s "
                    "WHERE tenant_id = %s AND notice_id = %s AND state = 'sending'",
                    (thaw_clock, thaw_clock, tid, winner_nid),
                )
            with self.assertRaises(AggregateCapExceeded) as stamped_hold:
                verify_hold_epoch(
                    self.conn, tenant_id=tid, notice_id=loser_nid,
                    window_clock=thaw_clock + timedelta(seconds=5))
            self.assertFalse(stamped_hold.exception.decision.held_prior)
            with self.assertRaises(AggregateCapExceeded) as still_held:
                verify_hold_epoch(
                    self.conn, tenant_id=tid, notice_id=loser_nid,
                    window_clock=thaw_clock + timedelta(seconds=3601))
            self.assertTrue(still_held.exception.decision.held_prior)
        finally:
            self._restore_cap()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f3_unroutable_and_unsendable_old_notices_do_not_permanently_exhaust_cap(self):
        # Side-Kick Round 1 P1 (PG-F3): A 30h-old notice with 100 unroutable
        # email rows MUST NOT refresh thaw_at on every release_deferred beat or
        # permanently consume cap slots; after the short THAW_LEASE_SECONDS lease
        # expires, a lawful 60-person urgent notice succeeds even after repeat beats.
        # And an unsendable (broken-seal) notice never stamps thaw_at at all.
        tid = self._fresh_tenant("pg-f3-dos")
        now_db = self._base_clock
        old_ts = now_db - timedelta(hours=30)
        old_members = [f"f3old-{i:03d}" for i in range(100)]
        _, n_old, o_old = self._create_notice(
            tenant_id=tid, tag="pg-f3-old", members=old_members, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o_old, claimant="w-f3-old", clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = clock_timestamp() + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tid, n_old),
            )
            for idx, mref in enumerate(old_members):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'email', %s, 'queued', %s, %s, %s)",
                    (tid, n_old, mref, f"f3old-{idx:03d}@example.edu",
                     old_ts + timedelta(hours=1), old_ts, old_ts),
                )
            # Also seed one aged-out dispatched SMS row on n_old so R2-F2 can
            # deliver a late passive DLR and verify thaw_fp does NOT move.
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                "state, receipt_ref, created_at, updated_at, accepted_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'dispatched', %s, %s, %s, %s)",
                (tid, n_old, "f3old-sms-000", "+12015550100",
                 "SM-f3-r2f2-000", old_ts, old_ts, old_ts),
            )
        try:
            adapter = FakeSmsAdapter()
            # Beat 1 (R2-D4a + F3): email_adapter=None -> accepted=0, unroutable=100,
            # 0 sent, AND ZERO thaw_at lease ever stamped!
            out1 = release_deferred(
                self.conn, tenant_id=tid, adapter=adapter, email_adapter=None,
                send_clock=now_db)
            rec1 = [r for r in out1 if r["notice_id"] == n_old]
            self.assertEqual(len(rec1), 1)
            self.assertEqual(rec1[0]["accepted"], 0)
            self.assertEqual(rec1[0]["unroutable"], 100)
            self.assertEqual(adapter.sent, [])

            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref->>'thaw_at' FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_old,))
                self.assertIsNone(
                    cur.fetchone()[0],
                    "R2-D4(a): unroutable notice must NEVER stamp thaw_at",
                )

            # R2-F2: Late passive DLR on the aged-out SMS row + Beat 2 still
            # stamps ZERO thaw_at!
            record_dlr(
                self.conn, tenant_id=tid, provider_ref="SM-f3-r2f2-000",
                status="delivered", channel="sms")
            out2 = release_deferred(
                self.conn, tenant_id=tid, adapter=adapter, email_adapter=None,
                send_clock=now_db + timedelta(minutes=1))
            self.assertEqual([r for r in out2 if r["notice_id"] == n_old][0]["unroutable"], 100)
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref->>'thaw_at' FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_old,))
                self.assertIsNone(cur.fetchone()[0])

            # R2-D4(a): Lawful 60-person urgent notice succeeds IMMEDIATELY (0s wait)!
            _, _, o_urgent = self._create_notice(
                tenant_id=tid, tag="pg-f3-urgent",
                members=[f"f3urg-{i:03d}" for i in range(60)], urgent=True)
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_urgent, claimant="w-f3-urg",
                clock=now_db)
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                            (o_urgent,))
                self.assertEqual(cur.fetchone()[0], "executed")

            # R2-F1: A live in-flight thaw_at lease refuses a concurrent urgent
            # notice transiently WITHOUT bricking it with a sticky hold, and once
            # cleared (or expired), that exact same notice succeeds cleanly!
            tid_r2f1 = self._fresh_tenant("pg-r2f1-lease")
            _, n_lease_old, o_lease_old = self._create_notice(
                tenant_id=tid_r2f1, tag="pg-r2f1-old",
                members=[f"r2f1o-{i:03d}" for i in range(100)], urgent=False)
            self._dispatch_fence(
                tenant_id=tid_r2f1, outbox_id=o_lease_old, claimant="w-r2f1-old",
                clock=old_ts)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_r2f1,))
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = clock_timestamp() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tid_r2f1, n_lease_old),
                )
                for idx in range(100):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                        "state, deferred_until, created_at, updated_at) VALUES "
                        "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                        (tid_r2f1, n_lease_old, f"r2f1o-{idx:03d}",
                         "+1201" + f"55501{idx % 100:02d}",
                         old_ts + timedelta(hours=1), old_ts, old_ts),
                    )
            lease_tok = verify_hold_epoch(
                self.conn, tenant_id=tid_r2f1, notice_id=n_lease_old,
                window_clock=now_db)
            self.assertIsNotNone(lease_tok)
            _, _, o_r2f1_urg = self._create_notice(
                tenant_id=tid_r2f1, tag="pg-r2f1-urg",
                members=[f"r2f1u-{i:03d}" for i in range(60)], urgent=True)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_r2f1,))
            with self.assertRaises(AggregateCapExceeded) as during_lease:
                claim_for_send(
                    self.conn, tenant_id=tid_r2f1, outbox_id=o_r2f1_urg,
                    claimant="w-r2f1-early", lease_seconds=60,
                    window_clock=now_db + timedelta(seconds=10))
            self.assertEqual(during_lease.exception.decision.prior_distinct, 0)
            self.assertEqual(during_lease.exception.decision.in_flight_distinct, 160)
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_r2f1_urg,))
                self.assertNotIn("aggregate_cap_hold", cur.fetchone()[0])
            clear_notice_thaw(
                self.conn, tenant_id=tid_r2f1, notice_id=n_lease_old,
                lease_id=lease_tok)
            self._dispatch_fence(
                tenant_id=tid_r2f1, outbox_id=o_r2f1_urg, claimant="w-r2f1-ok",
                clock=now_db + timedelta(seconds=11))

            # Part B: Unsendable (legacy/wordless seal) 30h-old notice with 100
            # queued rows NEVER stamps thaw_at -> immediate 0s pass for urgent!
            tid_uns = self._fresh_tenant("pg-f3-unsendable")
            uns_members = [f"f3u-{i:03d}" for i in range(100)]
            space_uns = "space-agg-pg-f3-uns"
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_uns,))
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'space', 'Legacy Hall', "
                    "'asserted_fact', '{\"source_document\":\"fictional.pdf\"}') "
                    "ON CONFLICT DO NOTHING",
                    (tid_uns, RELEASE_T1, self.ontology, space_uns),
                )
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) "
                    "VALUES (%s, 'triaged') RETURNING card_id",
                    (tid_uns,),
                )
                uns_card = str(cur.fetchone()[0])
                for mref in uns_members:
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, "
                        "entity_ref, relation, valid_from, source, as_of, "
                        "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                        "'sis.housing', %s, %s)",
                        (tid_uns, mref, space_uns,
                         FIXTURE_AS_OF - timedelta(days=30),
                         FIXTURE_AS_OF - timedelta(hours=1), FIXTURE_AS_OF),
                    )
            uns_draft = assess_and_draft(
                self.conn, tenant_id=tid_uns, card_id=uns_card,
                entities=[space_uns], owner_ref="ops-lead", now=FIXTURE_AS_OF)
            n_uns = uns_draft["notice_id"]
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_uns,))
                cur.execute(
                    "SELECT snapshot_id FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY created_at DESC LIMIT 1",
                    (tid_uns, uns_card),
                )
                uns_snap = str(cur.fetchone()[0])
                legacy_art = {"snapshot_id": uns_snap}
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, "
                    "approver_ref, reason, rendering_hash, artifact) VALUES "
                    "(%s, %s, %s, %s, %s, %s) RETURNING approval_id",
                    (tid_uns, uns_card, APPROVER, "legacy wordless seal",
                     b"\x11" * 32, json.dumps(legacy_art)),
                )
                uns_appr = cur.fetchone()[0]
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "approval_id = %s, expiry = clock_timestamp() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (uns_appr, tid_uns, n_uns),
                )
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref, state) VALUES (%s, 'notice.dispatch', %s, "
                    "'executed') RETURNING outbox_id",
                    (tid_uns, json.dumps({
                        "notice_id": n_uns,
                        "dispatched_at": old_ts.isoformat(),
                    })),
                )
                o_uns = str(cur.fetchone()[0])
                for idx, mref in enumerate(uns_members):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                        "state, deferred_until, created_at, updated_at) VALUES "
                        "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                        (tid_uns, n_uns, mref, "+1201" + f"55501{idx % 100:02d}",
                         old_ts + timedelta(hours=1), old_ts, old_ts),
                    )
            uns_adapter = FakeSmsAdapter()
            uns_out = release_deferred(
                self.conn, tenant_id=tid_uns, adapter=uns_adapter,
                send_clock=now_db)
            self.assertTrue(
                any(r.get("notice_id") == n_uns and r.get("words_refused") == "legacy"
                    for r in uns_out),
                f"expected words_refused='legacy' for unsendable notice, got {uns_out!r}",
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref->>'thaw_at' FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_uns,))
                self.assertIsNone(
                    cur.fetchone()[0],
                    "PG-F3: unsendable notice must NEVER stamp thaw_at",
                )
            # Immediate 60-person urgent notice succeeds with ZERO wait!
            _, _, o_uns_ok = self._create_notice(
                tenant_id=tid_uns, tag="pg-f3-uns-ok",
                members=[f"f3uok-{i:03d}" for i in range(60)], urgent=True)
            self._dispatch_fence(
                tenant_id=tid_uns, outbox_id=o_uns_ok, claimant="w-f3-uok",
                clock=now_db)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f4_real_run_send_all_endpoint_suppressed_counts_zero_toward_cap(self):
        # Side-Kick Round 1 P1 (PG-F4): On a real `run_send` where all 100
        # recipients are `endpoint_suppressed` (0 wire sends), `_resolve_notice_recipients`
        # must count ONLY counted delivery_projections (0) — NOT union snapshot
        # traces back in — so a subsequent lawful 60-person notice succeeds.
        tid = self._fresh_tenant("pg-f4-suppressed")
        sup_members = [f"f4sup-{i:03d}" for i in range(100)]
        # Routine notice honors member STOP opt-outs (urgent overrides STOP).
        _, n_sup, o_sup = self._create_notice(
            tenant_id=tid, tag="pg-f4-sup", members=sup_members,
            with_contacts=True, urgent=False)
        daytime_local = self._base_clock.astimezone(
            ZoneInfo("America/New_York")).replace(
                hour=14, minute=0, second=0, microsecond=0)
        daytime_clock = daytime_local.astimezone(timezone.utc)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            for idx in range(100):
                phone = "+1201" + f"55501{idx % 100:02d}"
                record_endpoint_suppression(
                    cur, tenant_id=tid, channel="sms", endpoint=phone,
                    suppressed=True, source="member_stop")
        try:
            adapter1 = FakeSmsAdapter()
            res1 = run_send(
                self.conn, tenant_id=tid, outbox_id=o_sup, claimant="w-f4-sup",
                adapter=adapter1, send_clock=daytime_clock)
            self.assertEqual(res1["suppressed"], 100)
            self.assertEqual(res1["accepted"], 0)
            self.assertEqual(len(adapter1.sent), 0)

            # Now create a lawful 60-person notice with distinct unsuppressed phones.
            ok_members = [f"f4ok-{i:03d}" for i in range(60)]
            _, _, o_ok = self._create_notice(
                tenant_id=tid, tag="pg-f4-ok", members=ok_members,
                with_contacts=False, urgent=True)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                for idx, mref in enumerate(ok_members):
                    phone = "+1617" + f"55501{idx % 100:02d}"
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s, %s, 'sms', %s, "
                        "'sis.contacts', %s, %s)",
                        (tid, mref, phone, FIXTURE_AS_OF - timedelta(hours=1),
                         FIXTURE_AS_OF),
                    )
            adapter2 = FakeSmsAdapter()
            res2 = run_send(
                self.conn, tenant_id=tid, outbox_id=o_ok, claimant="w-f4-ok",
                adapter=adapter2)
            self.assertEqual(res2["accepted"], 60)
            self.assertEqual(len(adapter2.sent), 60)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f5_late_dlr_receipts_do_not_resurrect_expired_notice_into_window(self):
        # Side-Kick Round 1 P1 (PG-F5): Late passive carrier DLRs via `record_dlr`
        # on a 30h-old 100-person notice (immutable accepted_at = T - 30h) MUST
        # NOT resurrect that aged-out notice back into the current 24h window.
        tid = self._fresh_tenant("pg-f5-dlr")
        old_ts = self._base_clock - timedelta(hours=30)
        old_members = [f"f5old-{i:03d}" for i in range(100)]
        _, n_old, o_old = self._create_notice(
            tenant_id=tid, tag="pg-f5-old", members=old_members, urgent=True)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o_old, claimant="w-f5-old", clock=old_ts)
        refs: list[str] = []
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = clock_timestamp() + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tid, n_old),
            )
            for idx, mref in enumerate(old_members):
                pref = f"SM-f5-{idx:03d}"
                refs.append(pref)
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, receipt_ref, created_at, updated_at, accepted_at) "
                    "VALUES (%s, %s, %s, 'sms', %s, 'dispatched', %s, %s, %s, %s)",
                    (tid, n_old, mref, "+1201" + f"55501{idx % 100:02d}",
                     pref, old_ts, old_ts, old_ts),
                )
        _, n_cand, o_cand = self._create_notice(
            tenant_id=tid, tag="pg-f5-cand",
            members=[f"f5c-{i:03d}" for i in range(60)], urgent=True)
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            # Before late DLRs: 30h-old notice aged out -> 60-person candidate allowed.
            current_epoch(self.conn, tenant_id=tid, notice_id=n_cand)

            # Deliver late passive carrier DLRs (updates updated_at to NOW,
            # while immutable accepted_at stays 30h ago!).
            for pref in refs:
                record_dlr(
                    self.conn, tenant_id=tid, provider_ref=pref,
                    status="delivered", channel="sms")

            # After late DLRs: 60-person notice MUST STILL dispatch cleanly!
            claim_for_send(
                self.conn, tenant_id=tid, outbox_id=o_cand, claimant="w-f5-c",
                lease_seconds=60)
            proceed_to_wire(
                self.conn, tenant_id=tid, outbox_id=o_cand, claimant="w-f5-c")
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                            (o_cand,))
                self.assertEqual(cur.fetchone()[0], "executed")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f6_cap_drop_does_not_brick_lone_notice_and_malformed_timestamps_do_not_crash(self):
        # Side-Kick Round 1 P2 (PG-F6a + PG-F6b):
        # (a) Temporary cap drop 150 -> 50 on a lone 80-person notice (prior_distinct == 0)
        #     MUST refuse without stamping a permanent sticky aggregate_cap_hold,
        #     so restoring cap -> 150 lets the notice dispatch cleanly.
        # (b) Malformed payload_ref->>'dispatched_at' / 'thaw_at' strings on a
        #     prior executed outbox row MUST NOT crash sends with InvalidDatetimeFormat.
        tid = self._fresh_tenant("pg-f6-defense")
        t0 = self._fresh_clock()
        _, _, o_lone = self._create_notice(
            tenant_id=tid, tag="pg-f6-lone",
            members=[f"f6lone-{i:03d}" for i in range(80)], urgent=True)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.send_policy SET value = '{\"cap\": 50}' "
                "WHERE policy_key = 'blast_radius_cap'"
            )
        try:
            with self.assertRaises(EpochStale):
                claim_for_send(
                    self.conn, tenant_id=tid, outbox_id=o_lone,
                    claimant="w-f6-drop", lease_seconds=60, window_clock=t0)
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_lone,))
                self.assertNotIn(
                    "aggregate_cap_hold", cur.fetchone()[0],
                    "PG-F6a: lone-notice cap-drop race must NOT brick notice with sticky hold",
                )
        finally:
            self._restore_cap()

        try:
            # Cap restored to 150 -> lone 80-person notice MUST now dispatch cleanly!
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_lone, claimant="w-f6-restored",
                clock=t0 + timedelta(minutes=1))

            # (b) Seed prior executed outbox rows with malformed & PG/psycopg
            # crasher timestamps (bad format, offset > ±15:59, >MAXDATELEN
            # fractional seconds, year 9999 UTC overflow, year 0001 BC underflow).
            crasher_pairs = (
                ("not-a-timestamp", "2026-02-30T99:99:99Z"),
                ("2026-08-06T14:00:00+16:00", "2026-08-06T14:00:00-23:59"),
                ("2026-08-06T14:00:00." + ("0" * 200) + "Z", "9999-12-31T23:59:59-01:00"),
                ("0001-01-01T00:00:00+01:00", "2026-08-06T14:00:00.1234567Z"),
            )
            for c_idx, (bad_disp, bad_thaw) in enumerate(crasher_pairs):
                _, _, o_bad_ts = self._create_notice(
                    tenant_id=tid, tag=f"pg-f6-badts-{c_idx}",
                    members=[f"f6bad-{c_idx}-{i:03d}" for i in range(2)],
                    urgent=True)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                    cur.execute(
                        "UPDATE spine.outbox SET state = 'executed', "
                        "payload_ref = payload_ref || %s::jsonb "
                        "WHERE tenant_id = %s AND outbox_id = %s",
                        (json.dumps({
                            "dispatched_at": bad_disp,
                            "thaw_at": bad_thaw,
                        }), tid, o_bad_ts),
                    )
            # Lawful 10-person notice in the same tenant MUST NOT crash on ::timestamptz!
            _, _, o_ok = self._create_notice(
                tenant_id=tid, tag="pg-f6-ok",
                members=[f"f6ok-{i:03d}" for i in range(10)], urgent=True)
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_ok, claimant="w-f6-ok",
                clock=t0 + timedelta(minutes=2))
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                            (o_ok,))
                self.assertEqual(cur.fetchone()[0], "executed")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_r2_f4_partial_thaw_of_aged_out_notice_excludes_already_delivered_rows(self):
        # Round 2 Attacker P1 (R2-F4): A 30h-old 100-person notice that already
        # delivered 90 rows >24h ago and still has 10 queued rows MUST count
        # only those 10 remaining queued rows during verify_hold_epoch
        # (`100 today + 10 remaining = 110 <= 150`, NOT `100 + 100 = 200`).
        # Conversely, if 60 of its delivered rows are still INSIDE the 24h window
        # plus 10 queued (= 70 in-window), `100 + 70 = 170 > 150` MUST refuse.
        tid = self._fresh_tenant("pg-r2-f4-partial")
        t_now = self._fresh_clock()
        t_old = t_now - timedelta(hours=30)
        partial_members = [f"r2f4p-{i:03d}" for i in range(100)]
        _, n_partial, o_partial = self._create_notice(
            tenant_id=tid, tag="r2f4-old", members=partial_members, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o_partial, claimant="w-r2f4-old",
            clock=t_old)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (t_now, tid, n_partial),
            )
            # 90 already delivered 30h ago (aged out of 24h window)
            for idx, mref in enumerate(partial_members[:90]):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, receipt_ref, created_at, updated_at, accepted_at) "
                    "VALUES (%s, %s, %s, 'sms', %s, 'dispatched', %s, %s, %s, %s)",
                    (tid, n_partial, mref, "+1201" + f"55501{idx % 100:02d}",
                     f"SM-r2f4-{idx:03d}", t_old, t_old, t_old),
                )
            # 10 still queued, ready to thaw now
            for idx, mref in enumerate(partial_members[90:], start=90):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n_partial, mref, "+1201" + f"55501{idx % 100:02d}",
                     t_now - timedelta(minutes=5), t_old, t_old),
                )

        # Today's notice reached 100 distinct new people (cap = 150).
        _, _, o_today = self._create_notice(
            tenant_id=tid, tag="r2f4-today",
            members=[f"r2f4t-{i:03d}" for i in range(100)], urgent=True)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o_today, claimant="w-r2f4-today",
            clock=t_now - timedelta(hours=1))
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            # 100 today + 10 remaining queued = 110 <= 150 -> MUST ALLOW!
            verify_hold_epoch(
                self.conn, tenant_id=tid, notice_id=n_partial,
                window_clock=t_now)
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_partial,))
                self.assertNotIn("aggregate_cap_hold", cur.fetchone()[0])

            # Negative leg: if 60 rows of another notice were accepted 2h ago
            # (INSIDE window) + 10 queued (= 70 in-window) with 100 today ->
            # 100 + 70 = 170 > 150 -> MUST REFUSE!
            recent_members = [f"r2f4r-{i:03d}" for i in range(70)]
            _, n_recent, o_recent = self._create_notice(
                tenant_id=tid, tag="r2f4-recent", members=recent_members,
                urgent=False)
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o_recent, claimant="w-r2f4-recent",
                clock=t_old - timedelta(hours=25))
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = %s + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (t_now, tid, n_recent),
                )
                for idx, mref in enumerate(recent_members[:60]):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                        "state, receipt_ref, created_at, updated_at, accepted_at) "
                        "VALUES (%s, %s, %s, 'sms', %s, 'dispatched', %s, %s, %s, %s)",
                        (tid, n_recent, mref, "+1201" + f"55501{idx % 100:02d}",
                         f"SM-r2f4r-{idx:03d}", t_old,
                         t_now - timedelta(hours=2),
                         t_now - timedelta(hours=2)),
                    )
                for idx, mref in enumerate(recent_members[60:], start=60):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                        "state, deferred_until, created_at, updated_at) VALUES "
                        "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                        (tid, n_recent, mref, "+1201" + f"55501{idx % 100:02d}",
                         t_now - timedelta(minutes=5), t_old, t_old),
                    )
            with self.assertRaises(AggregateCapExceeded) as caught:
                verify_hold_epoch(
                    self.conn, tenant_id=tid, notice_id=n_recent,
                    window_clock=t_now)
            self.assertEqual(caught.exception.decision.candidate_distinct, 70)
            self.assertEqual(caught.exception.decision.combined_distinct, 170)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_r2_d1_retry_beat_after_budget_exhaustion_reacquires_live_thaw_lease(self):
        # Side-Kick Round 2 P0 (PG-R2-D1): Beat 1 exhausts budget (0 rows sent);
        # Beat 2 MUST still acquire a fresh live thaw_at lease (NO thaw_fp
        # lockout!) so a concurrent 80-person dispatch N2 cannot race past N1
        # to emit 2x80 = 160 > 150.
        class SpentBudget:
            def spent(self):
                return True

        tid = self._fresh_tenant("pg-r2-d1-retry")
        now_db = self._base_clock
        old_ts = now_db - timedelta(hours=30)
        n1_members = [f"r2d1a-{i:03d}" for i in range(80)]
        _, n1, o1 = self._create_notice(
            tenant_id=tid, tag="r2d1-n1", members=n1_members,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-r2d1-n1", clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = clock_timestamp() + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tid, n1),
            )
            for idx, mref in enumerate(n1_members):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n1, mref, "+1201" + f"55501{idx % 100:02d}",
                     old_ts + timedelta(hours=1), old_ts, old_ts),
                )

        _, _, o2 = self._create_notice(
            tenant_id=tid, tag="r2d1-n2",
            members=[f"r2d1b-{i:03d}" for i in range(80)],
            with_contacts=True, urgent=True)
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            # Beat 1: budget already spent -> over_budget=80, 0 sent, no stale lease.
            adp1 = FakeSmsAdapter()
            out1 = release_deferred(
                self.conn, tenant_id=tid, adapter=adp1,
                send_clock=now_db, budget=SpentBudget())
            self.assertEqual(adp1.sent, [])
            self.assertEqual([r for r in out1 if r["notice_id"] == n1][0]["over_budget"], 80)

            # Also simulate an expired prior thaw_at (e.g. Beat 1 crashed >THAW_LEASE_SECONDS ago).
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.outbox SET payload_ref = payload_ref || %s::jsonb "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (json.dumps({
                        "thaw_at": (now_db - timedelta(seconds=THAW_LEASE_SECONDS + 5)).isoformat(),
                        "thaw_lease_id": "stale-beat1-lease",
                    }), tid, o1),
                )

            # Beat 2: N1 drives its 80 rows; right before row 0 hits the wire,
            # Worker B attempts to send 80-person N2 concurrently -> MUST refuse!
            n2_outcome: dict[str, object] = {}
            adp2 = FakeSmsAdapter()

            def _on_r2d1_send(_idx, _endpoint, _body, _client_ref):
                if not n2_outcome:
                    c2 = psycopg.connect(db_util.DSN, autocommit=True)
                    try:
                        with c2.cursor() as cur2:
                            cur2.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                        n2_outcome["result"] = run_send(
                            c2, tenant_id=tid, outbox_id=o2,
                            claimant="w-r2d1-n2", adapter=adp2,
                            send_clock=now_db)
                    except Exception as exc:  # noqa: BLE001
                        n2_outcome["result"] = exc
                    finally:
                        c2.close()

            probe_adp = FakeSmsAdapter(on_send=_on_r2d1_send)
            release_deferred(
                self.conn, tenant_id=tid, adapter=probe_adp, send_clock=now_db)
            self.assertIsInstance(
                n2_outcome.get("result"), AggregateCapExceeded,
                f"PG-R2-D1: Worker B must be refused on Beat 2, got {n2_outcome!r}",
            )
            self.assertEqual(len(probe_adp.sent), 80)
            self.assertEqual(len(adp2.sent), 0)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_r2_d2_slow_fanout_renews_thaw_lease_and_fences_expired_lease_mid_drive(self):
        # Side-Kick Round 2 P0 (PG-R2-D2):
        # (A) Mid-drive renewal keeps thaw_at live across >60s fan-outs so a
        #     concurrent 100-person N2 is refused (`total_wire_sent == 100 <= 150`).
        # (B) If a single row stalls >60s so thaw_at actually expires and N2
        #     lawfully enters (`40 + 100 = 140 <= 150`), renew_notice_thaw
        #     catches the breach before row 41 and halts N1 (`total == 140 <= 150`).
        now_db = self._base_clock
        old_ts = now_db - timedelta(hours=30)

        def seed_aged_100(tid: str, tag: str) -> tuple[str, str]:
            members = [f"{tag}-{i:03d}" for i in range(100)]
            _, nid, oid = self._create_notice(
                tenant_id=tid, tag=tag, members=members,
                with_contacts=True, urgent=False)
            self._dispatch_fence(
                tenant_id=tid, outbox_id=oid, claimant=f"w-{tag}", clock=old_ts)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = clock_timestamp() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tid, nid),
                )
                for idx, mref in enumerate(members):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                        "state, deferred_until, created_at, updated_at) VALUES "
                        "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                        (tid, nid, mref, "+1201" + f"55501{idx % 100:02d}",
                         old_ts + timedelta(hours=1), old_ts, old_ts),
                    )
            return nid, oid

        try:
            # Part A: Near-expiry (50s < THAW_LEASE_SECONDS=60s) backdate on row 40 ->
            # row 41 renews -> Worker B on row 42 is REFUSED!
            tid_a = self._fresh_tenant("pg-r2-d2-renew")
            _, o_a1 = seed_aged_100(tid_a, "r2d2a1")
            _, _, o_a2 = self._create_notice(
                tenant_id=tid_a, tag="r2d2a2",
                members=[f"r2d2a2-{i:03d}" for i in range(100)],
                with_contacts=True, urgent=True)
            a2_outcome: dict[str, object] = {}
            adp_a2 = FakeSmsAdapter()

            def _on_r2d2_renew(idx, _endpoint, _body, _client_ref):
                if idx == 39:
                    c = psycopg.connect(db_util.DSN, autocommit=True)
                    try:
                        with c.cursor() as cur:
                            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_a,))
                            cur.execute(
                                "UPDATE spine.outbox SET payload_ref = payload_ref || "
                                "jsonb_build_object('thaw_at', to_char((clock_timestamp() - interval '50 seconds') AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"+00:00\"')) "
                                "WHERE tenant_id = %s AND outbox_id = %s",
                                (tid_a, o_a1),
                            )
                    finally:
                        c.close()
                elif idx == 41 and not a2_outcome:
                    c = psycopg.connect(db_util.DSN, autocommit=True)
                    try:
                        with c.cursor() as cur:
                            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_a,))
                        a2_outcome["result"] = run_send(
                            c, tenant_id=tid_a, outbox_id=o_a2,
                            claimant="w-r2d2a2", adapter=adp_a2,
                            send_clock=now_db)
                    except Exception as exc:  # noqa: BLE001
                        a2_outcome["result"] = exc
                    finally:
                        c.close()

            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_a,))
            adp_a1 = FakeSmsAdapter(on_send=_on_r2d2_renew)
            release_deferred(
                self.conn, tenant_id=tid_a, adapter=adp_a1, send_clock=now_db)
            self.assertIsInstance(a2_outcome.get("result"), AggregateCapExceeded)
            self.assertEqual(len(adp_a1.sent), 100)
            self.assertEqual(len(adp_a2.sent), 0)

            # Part B: Full >60s lapse on row 40 -> N2 enters (40 + 100 = 140 <= 150) ->
            # N1 halts before row 41 (`total_wire_sent == 140 <= 150`, NEVER 200)!
            tid_b = self._fresh_tenant("pg-r2-d2-lapse")
            n_b1, o_b1 = seed_aged_100(tid_b, "r2d2b1")
            _, _, o_b2 = self._create_notice(
                tenant_id=tid_b, tag="r2d2b2",
                members=[f"r2d2b2-{i:03d}" for i in range(100)],
                with_contacts=True, urgent=True)
            b2_outcome: dict[str, object] = {}
            adp_b2 = FakeSmsAdapter()

            def _on_r2d2_lapse(idx, _endpoint, _body, _client_ref):
                if idx == 39 and not b2_outcome:
                    c = psycopg.connect(db_util.DSN, autocommit=True)
                    try:
                        with c.cursor() as cur:
                            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_b,))
                            cur.execute(
                                "UPDATE spine.outbox SET payload_ref = payload_ref || "
                                "jsonb_build_object('thaw_at', to_char((clock_timestamp() - interval '70 seconds') AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"+00:00\"')) "
                                "WHERE tenant_id = %s AND outbox_id = %s",
                                (tid_b, o_b1),
                            )
                        b2_outcome["result"] = run_send(
                            c, tenant_id=tid_b, outbox_id=o_b2,
                            claimant="w-r2d2b2", adapter=adp_b2,
                            send_clock=now_db)
                    except Exception as exc:  # noqa: BLE001
                        b2_outcome["result"] = exc
                    finally:
                        c.close()

            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_b,))
            adp_b1 = FakeSmsAdapter(on_send=_on_r2d2_lapse)
            out_b = release_deferred(
                self.conn, tenant_id=tid_b, adapter=adp_b1, send_clock=now_db)
            self.assertIsInstance(b2_outcome.get("result"), dict)
            self.assertEqual(len(adp_b2.sent), 100)
            self.assertEqual(len(adp_b1.sent), 40)
            self.assertLessEqual(len(adp_b1.sent) + len(adp_b2.sent), 150)
            self.assertTrue(
                any(r.get("notice_id") == n_b1 and r.get("epoch_refused")
                    for r in out_b),
                f"PG-R2-D2: N1 must halt with epoch_refused after lease lapse, got {out_b!r}",
            )
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_r2_d3_zero_new_people_correction_allowed_and_never_bricked_under_cap_drop(self):
        # Side-Kick Round 2 P1 (PG-R2-D3): After N1 sends 80 under cap=150 and
        # cap temporarily drops to 50:
        # (a) N2 to 40 already-told people (0 new people, 40 <= 50) SUCCEEDS;
        # (b) N3 to 60 already-told people (60 > 50) is refused WITHOUT stamping
        #     aggregate_cap_hold and SUCCEEDS once cap is restored to 150.
        tid = self._fresh_tenant("pg-r2-d3-corr")
        t0 = self._fresh_clock()
        told_80 = [f"r2d3-{i:03d}" for i in range(80)]
        _, _, o1 = self._create_notice(
            tenant_id=tid, tag="r2d3-n1", members=told_80, urgent=True)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-r2d3-n1", clock=t0)

        _, _, o2_40 = self._create_notice(
            tenant_id=tid, tag="r2d3-n2-40", members=told_80[:40], urgent=True)
        _, _, o3_60 = self._create_notice(
            tenant_id=tid, tag="r2d3-n3-60", members=told_80[:60], urgent=True)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.send_policy SET value = '{\"cap\": 50}' "
                "WHERE policy_key = 'blast_radius_cap'"
            )
        try:
            # (a) 40 already-told people (0 new, 40 <= 50) MUST SUCCEED!
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o2_40, claimant="w-r2d3-40",
                clock=t0 + timedelta(minutes=2))
            with self.conn.cursor() as cur:
                cur.execute("SELECT state, payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o2_40,))
                st, pref = cur.fetchone()
            self.assertEqual(st, "executed")
            self.assertNotIn("aggregate_cap_hold", pref)

            # (b) 60 already-told people (60 > 50) refused WITHOUT sticky hold!
            with self.assertRaises(EpochStale):
                claim_for_send(
                    self.conn, tenant_id=tid, outbox_id=o3_60,
                    claimant="w-r2d3-60-drop", lease_seconds=60,
                    window_clock=t0 + timedelta(minutes=3))
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o3_60,))
                self.assertNotIn("aggregate_cap_hold", cur.fetchone()[0])
        finally:
            self._restore_cap()

        try:
            # After cap restored to 150, N3 (60 already-told) MUST SUCCEED!
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o3_60, claimant="w-r2d3-60-ok",
                clock=t0 + timedelta(minutes=4))
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                            (o3_60,))
                self.assertEqual(cur.fetchone()[0], "executed")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_r2_d4b_held_notice_unsent_queued_rows_do_not_block_lawful_n3(self):
        # Side-Kick Round 2 P2 (PG-R2-D4b): When N1 (80 sent) + N2 (80 unsent
        # queued, base_in=True, stamped with aggregate_cap_hold) sit in the same
        # rolling window, N2's 80 unsent held rows MUST NOT block lawful N3 (70,
        # total 80 + 70 = 150 <= 150).
        tid = self._fresh_tenant("pg-r2-d4b-held")
        t0 = self._fresh_clock()
        m1 = [f"d4b1-{i:03d}" for i in range(80)]
        m2 = [f"d4b2-{i:03d}" for i in range(80)]
        m3 = [f"d4b3-{i:03d}" for i in range(70)]

        _, n1, o1 = self._create_notice(
            tenant_id=tid, tag="r2d4b-n1", members=m1, urgent=True)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-d4b-n1", clock=t0)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (t0, tid, n1),
            )
            for idx, mref in enumerate(m1):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, receipt_ref, created_at, updated_at, accepted_at) "
                    "VALUES (%s, %s, %s, 'sms', %s, 'dispatched', %s, %s, %s, %s)",
                    (tid, n1, mref, "+1201" + f"55501{idx % 100:02d}",
                     f"SM-d4b1-{idx:03d}", t0, t0, t0),
                )

        # N2 dispatched inside the same window (base_in=True), deferred queued,
        # then refused & stamped with aggregate_cap_hold at thaw (0 sent!).
        _, n2, o2 = self._create_notice(
            tenant_id=tid, tag="r2d4b-n2", members=m2, urgent=False)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed', "
                "payload_ref = payload_ref || %s::jsonb "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (json.dumps({"dispatched_at": t0.isoformat()}), tid, o2),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (t0, tid, n2),
            )
            for idx, mref in enumerate(m2):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n2, mref, "+1201" + f"55501{idx % 100:02d}",
                     t0 + timedelta(minutes=5), t0, t0),
                )

        try:
            with self.assertRaises(AggregateCapExceeded):
                verify_hold_epoch(
                    self.conn, tenant_id=tid, notice_id=n2,
                    window_clock=t0 + timedelta(minutes=5))
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref->'aggregate_cap_hold'->>'held' "
                            "FROM spine.outbox WHERE outbox_id = %s", (o2,))
                self.assertEqual(cur.fetchone()[0], "true")

            # Now lawful N3 (70 new people: 80 + 70 = 150 <= 150) MUST SUCCEED!
            _, _, o3 = self._create_notice(
                tenant_id=tid, tag="r2d4b-n3", members=m3, urgent=True)
            self._dispatch_fence(
                tenant_id=tid, outbox_id=o3, claimant="w-d4b-n3",
                clock=t0 + timedelta(minutes=10))
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                            (o3,))
                self.assertEqual(cur.fetchone()[0], "executed")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f_r3_1_concurrent_same_notice_thaw_refuses_lease_hijack(self):
        # F-R3-1 (P0): A second worker calling verify_hold_epoch on the SAME
        # notice while Worker A holds a live thaw lease MUST fail closed with
        # transient EpochStale (NOT AggregateCapExceeded, NO sticky hold) and
        # MUST leave Worker A's thaw_lease_id intact; takeover succeeds once
        # the lease expires.
        tid = self._fresh_tenant("pg-fr3-1-hijack")
        now_db = self._fresh_clock()
        old_ts = now_db - timedelta(hours=30)
        members = [f"fr31-{i:03d}" for i in range(100)]
        _, n1, o1 = self._create_notice(
            tenant_id=tid, tag="fr31-n1", members=members,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-fr31-n1", clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (now_db, tid, n1),
            )
            for idx, mref in enumerate(members):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n1, mref, "+1201" + f"55501{idx % 100:02d}",
                     old_ts + timedelta(hours=1), old_ts, old_ts),
                )
        try:
            lease_a = verify_hold_epoch(
                self.conn, tenant_id=tid, notice_id=n1, window_clock=now_db)
            self.assertIsNotNone(lease_a)

            # Worker B arrives 5s later on the SAME notice -> transient EpochStale!
            with self.assertRaises(EpochStale) as caught:
                verify_hold_epoch(
                    self.conn, tenant_id=tid, notice_id=n1,
                    window_clock=now_db + timedelta(seconds=5))
            self.assertNotIsInstance(caught.exception, AggregateCapExceeded)

            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o1,))
                pref = cur.fetchone()[0]
            self.assertEqual(pref.get("thaw_lease_id"), lease_a)
            self.assertNotIn("aggregate_cap_hold", pref)

            # Once Worker A's lease expires (> THAW_LEASE_SECONDS), takeover succeeds.
            lease_b = verify_hold_epoch(
                self.conn, tenant_id=tid, notice_id=n1,
                window_clock=now_db + timedelta(seconds=THAW_LEASE_SECONDS + 5))
            self.assertIsNotNone(lease_b)
            self.assertNotEqual(lease_b, lease_a)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f_r3_2_worker_resume_stranded_leaks_zero_lease_and_resumes_without_self_refusal(self):
        # F-R3-2 (P0): worker._resume_stranded pre-check passes stamp_thaw=False:
        # (a) with email_adapter=None on 100 email rows -> leaks ZERO thaw_at /
        #     thaw_lease_id so an urgent 60-person notice succeeds immediately;
        # (b) with a live SMS adapter -> resumes cleanly without self-refusing
        #     on F-R3-1 and clears its thaw lease on exit.
        tid_a = self._fresh_tenant("pg-fr3-2-unrout")
        now_db = self._base_clock
        old_ts = now_db - timedelta(hours=30)
        m_email = [f"fr32e-{i:03d}" for i in range(100)]
        _, n_em, o_em = self._create_notice(
            tenant_id=tid_a, tag="fr32-em", members=m_email, urgent=False)
        self._dispatch_fence(
            tenant_id=tid_a, outbox_id=o_em, claimant="w-fr32-em", clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_a,))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = clock_timestamp() + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tid_a, n_em),
            )
            for idx, mref in enumerate(m_email):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'email', %s, 'queued', %s, %s, %s)",
                    (tid_a, n_em, mref, f"fr32e-{idx:03d}@example.edu",
                     old_ts + timedelta(hours=1), old_ts, old_ts),
                )
        try:
            worker_mod._resume_stranded(
                self.conn, tenant_id=tid_a, adapter=FakeSmsAdapter(),
                email_adapter=None, send_clock=now_db)
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_em,))
                pref = cur.fetchone()[0]
            self.assertNotIn("thaw_at", pref)
            self.assertNotIn("thaw_lease_id", pref)

            # Part B: live SMS adapter resumes stranded dispatching notice cleanly
            tid_b = self._fresh_tenant("pg-fr3-2-sms")
            m_sms = [f"fr32s-{i:03d}" for i in range(10)]
            _, n_sm, o_sm = self._create_notice(
                tenant_id=tid_b, tag="fr32-sm", members=m_sms,
                with_contacts=True, urgent=True)
            self._dispatch_fence(
                tenant_id=tid_b, outbox_id=o_sm, claimant="w-fr32-sm",
                clock=old_ts)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_b,))
                cur.execute(
                    "UPDATE spine.notices SET state = 'dispatching', "
                    "expiry = clock_timestamp() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tid_b, n_sm),
                )
                for idx, mref in enumerate(m_sms):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                        "state, deferred_until, created_at, updated_at) VALUES "
                        "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                        (tid_b, n_sm, mref, "+1201" + f"55501{idx % 100:02d}",
                         old_ts + timedelta(hours=1), old_ts, old_ts),
                    )
            sms_adp = FakeSmsAdapter()
            res = worker_mod._resume_stranded(
                self.conn, tenant_id=tid_b, adapter=sms_adp,
                send_clock=now_db)
            self.assertEqual(res.get("resumed"), 1)
            self.assertEqual(len(sms_adp.sent), 10)
            with self.conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE outbox_id = %s", (o_sm,))
                pref_b = cur.fetchone()[0]
            self.assertNotIn("thaw_at", pref_b)
            self.assertNotIn("thaw_lease_id", pref_b)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_f_r3_3_clear_notice_thaw_is_noop_on_closed_connection(self):
        # F-R3-3 (P1): clear_notice_thaw on a closed PG connection returns
        # silently without raising ValueError so OperationalError propagates.
        c_dead = psycopg.connect(db_util.DSN, autocommit=True)
        c_dead.close()
        clear_notice_thaw(
            c_dead, tenant_id=T1,
            notice_id="550e8400-e29b-41d4-a716-4466554400e3",
            lease_id="lease-on-closed-conn")

    def _spine_app_conn(self, tenant_id: str):
        """Open a dedicated autocommit connection bound to `spine_app` (0116,
        NOSUPERUSER NOBYPASSRLS) with `FORCE RLS` verified on delivery/outbox."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with conn.cursor() as cur:
                cur.execute("SET ROLE spine_app")
                cur.execute("SELECT current_user")
                self.assertEqual(cur.fetchone()[0], "spine_app")
                cur.execute(
                    "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                    "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = 'spine' "
                    "  AND c.relname IN ('delivery_projections', 'outbox')"
                )
                rls_rows = cur.fetchall()
                self.assertEqual(len(rls_rows), 2)
                for relname, rls_on, force_rls in rls_rows:
                    self.assertTrue(
                        rls_on and force_rls,
                        f"expected FORCE RLS on spine.{relname}",
                    )
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,),
                )
            return conn
        except BaseException:
            conn.close()
            raise

    def test_v2_witness_a_reconcile_ambiguous_preserves_aged_out_wire_attempts_under_spine_app(self):
        # Side-Kick #2391 R3 P0 Witness A (200 > 150 in 20m — NO cap drop):
        # Aged-out quiet-hours notice N1 (100 people) -> release_deferred at
        # T - 20m -> SendAmbiguous (state='outcome_ambiguous', attempt_count=1)
        # -> real reconcile_ambiguous() at T (state='queued', attempt_count=1,
        # accepted_at IS NULL) -> run_send for N2 (100 new people) MUST BE
        # REFUSED (AggregateCapExceeded / EpochStale), NEVER letting 200 > 150
        # hit the wire under `spine_app` + `FORCE RLS`.
        # Also verifies the seam-audit follow-on: resolving N1 afterwards
        # (moving those 100 wire-attempted queued rows to endpoint_suppressed
        # with attempt_count=1) STILL keeps them in the rolling denominator!
        tid = self._fresh_tenant("pg-v2-witness-a")
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_db = cur.fetchone()[0]
        old_ts = now_db - timedelta(hours=30)
        t_thaw = now_db - timedelta(minutes=20)

        m_n1 = [f"v2wa1-{i:03d}" for i in range(100)]
        m_n2 = [f"v2wa2-{i:03d}" for i in range(100)]
        m_n2b = [f"v2wa2b-{i:03d}" for i in range(100)]

        _, n1, o1 = self._create_notice(
            tenant_id=tid, tag="v2-wa-n1", members=m_n1,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-v2-wa-n1", clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (now_db, tid, n1),
            )
            for idx, mref in enumerate(m_n1):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n1, mref, "+1201" + f"55501{idx % 100:02d}",
                     old_ts + timedelta(hours=1), old_ts, old_ts),
                )

        _, _, o2 = self._create_notice(
            tenant_id=tid, tag="v2-wa-n2", members=m_n2,
            with_contacts=True, urgent=True)
        _, _, o2b = self._create_notice(
            tenant_id=tid, tag="v2-wa-n2b", members=m_n2b,
            with_contacts=True, urgent=True)

        app_conn = self._spine_app_conn(tid)
        try:
            ambig_adp = AmbiguousSmsAdapter()
            rel = release_deferred(
                app_conn, tenant_id=tid, adapter=ambig_adp, send_clock=t_thaw)
            self.assertEqual(len(ambig_adp.attempted), 100)
            self.assertEqual(
                [r for r in rel if r["notice_id"] == n1][0]["ambiguous"], 100)

            with app_conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "  AND state = 'outcome_ambiguous' AND attempt_count = 1 "
                    "  AND accepted_at IS NULL",
                    (tid, n1),
                )
                self.assertEqual(cur.fetchone()[0], 100)

            # 20m later (> 15m RECONCILIATION_WINDOW): real reconcile_ambiguous
            # moves all 100 rows `outcome_ambiguous -> queued` (attempt_count=1).
            rec = reconcile_ambiguous(
                app_conn, tenant_id=tid, adapter=ambig_adp, now=now_db)
            self.assertEqual(rec["resent"], 100)

            with app_conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "  AND state = 'queued' AND attempt_count = 1 "
                    "  AND accepted_at IS NULL",
                    (tid, n1),
                )
                self.assertEqual(cur.fetchone()[0], 100)

            # Witness A: N2 (100 NEW people) MUST BE REFUSED (200 > 150)!
            n2_adp = FakeSmsAdapter()
            with self.assertRaises(AggregateCapExceeded) as refused:
                run_send(
                    app_conn, tenant_id=tid, outbox_id=o2,
                    claimant="w-v2-wa-n2", adapter=n2_adp, send_clock=now_db)
            self.assertIsInstance(refused.exception, EpochStale)
            self.assertEqual(refused.exception.decision.prior_distinct, 100)
            self.assertEqual(refused.exception.decision.combined_distinct, 200)
            self.assertEqual(len(n2_adp.sent), 0)

            # Seam-audit follow-on: resolving N1 withdraws those 100 resent
            # `queued` (attempt_count=1) rows to `endpoint_suppressed`
            # (attempt_count=1); N2b (100 NEW people) MUST STILL BE REFUSED!
            resolve_notice(
                app_conn, tenant_id=tid, notice_id=n1,
                actor_ref=APPROVER, reason="incident cleared after thaw")
            with app_conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "  AND state = 'endpoint_suppressed' AND attempt_count = 1 "
                    "  AND accepted_at IS NULL",
                    (tid, n1),
                )
                self.assertEqual(cur.fetchone()[0], 100)

            n2b_adp = FakeSmsAdapter()
            with self.assertRaises(AggregateCapExceeded) as refused_after_end:
                run_send(
                    app_conn, tenant_id=tid, outbox_id=o2b,
                    claimant="w-v2-wa-n2b", adapter=n2b_adp, send_clock=now_db)
            self.assertEqual(refused_after_end.exception.decision.prior_distinct, 100)
            self.assertEqual(refused_after_end.exception.decision.combined_distinct, 200)
            self.assertEqual(len(n2b_adp.sent), 0)
        finally:
            app_conn.close()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_v2_witness_b_reconcile_ambiguous_on_held_in_window_notice_blocks_n3_under_spine_app(self):
        # Side-Kick #2391 R3 P0 Witness B (230 > 150 in 20m — held notice +
        # reconcile_ambiguous):
        # Part A (Source 1, in-window base_in=True held notice):
        #   N1 (80 outcome_ambiguous + 20 deferred queued) + N2 (50 sent -> 130
        #   on wire) + aggregate_cap_hold stamped on N1 -> real
        #   reconcile_ambiguous() moves N1's 80 rows to state='queued'
        #   (attempt_count=1) -> run_send for N3 (100 new people) MUST BE
        #   REFUSED (prior_distinct=130, combined_distinct=230 > 150, 0 sent),
        #   while lawful N4 (20 new people -> 130 + 20 = 150 <= 150) SUCCEEDS
        #   (confirming N1's 20 truly unsent attempt_count=0 queued rows remain
        #   excluded on the held notice).
        # Part B (Source 2, aged-out base_in=False held notice):
        #   Same 80 + 50 + 100 = 230 > 150 scenario when N1's outbox/mint is
        #   30h old (`base_in=False`), proving Source 2's held-notice filter
        #   also retains `state='queued' AND attempt_count > 0` under
        #   `spine_app` + `FORCE RLS`.
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_db = cur.fetchone()[0]
        t_send = now_db - timedelta(minutes=20)
        old_ts = now_db - timedelta(hours=30)

        # ── Part A: In-window (`base_in=True`) held notice (Source 1 path) ──
        tid_a = self._fresh_tenant("pg-v2-witness-b-inwin")
        m_a1 = [f"v2wba1-{i:03d}" for i in range(100)]
        m_a2 = [f"v2wba2-{i:03d}" for i in range(50)]
        m_a3 = [f"v2wba3-{i:03d}" for i in range(100)]
        m_a4 = [f"v2wba4-{i:03d}" for i in range(20)]

        _, n_a1, o_a1 = self._create_notice(
            tenant_id=tid_a, tag="v2-wba-n1", members=m_a1,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid_a, outbox_id=o_a1, claimant="w-v2-wba-n1",
            clock=t_send)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_a,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (now_db, tid_a, n_a1),
            )
            for idx, mref in enumerate(m_a1):
                # First 80 due at t_send; last 20 deferred to future.
                due_at = (
                    t_send - timedelta(minutes=1)
                    if idx < 80
                    else now_db + timedelta(hours=4)
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid_a, n_a1, mref, "+1201" + f"55501{idx % 100:02d}",
                     due_at, t_send, t_send),
                )

        _, _, o_a2 = self._create_notice(
            tenant_id=tid_a, tag="v2-wba-n2", members=m_a2,
            with_contacts=True, urgent=True)
        _, _, o_a3 = self._create_notice(
            tenant_id=tid_a, tag="v2-wba-n3", members=m_a3,
            with_contacts=True, urgent=True)
        _, _, o_a4 = self._create_notice(
            tenant_id=tid_a, tag="v2-wba-n4", members=m_a4,
            with_contacts=True, urgent=True)

        app_a = self._spine_app_conn(tid_a)
        try:
            ambig_a = AmbiguousSmsAdapter()
            release_deferred(
                app_a, tenant_id=tid_a, adapter=ambig_a, send_clock=t_send)
            self.assertEqual(len(ambig_a.attempted), 80)

            n2_adp_a = FakeSmsAdapter()
            run_send(
                app_a, tenant_id=tid_a, outbox_id=o_a2,
                claimant="w-v2-wba-n2", adapter=n2_adp_a, send_clock=t_send)
            self.assertEqual(len(n2_adp_a.sent), 50)

            # Stamp aggregate_cap_hold on N1 while 20 deferred rows stay queued.
            hold_decision = AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap=150,
                window_seconds=86400,
                prior_distinct=130,
                candidate_distinct=20,
                combined_distinct=151,
                in_flight_distinct=151,
                reason="witness b hold",
            )
            with app_a.transaction(), app_a.cursor() as cur:
                stamp_aggregate_cap_hold(
                    cur, tenant_id=tid_a, notice_id=n_a1,
                    decision=hold_decision, held_at=t_send + timedelta(minutes=1),
                    expected_state="queued_hold")
            with app_a.cursor() as cur:
                cur.execute(
                    "SELECT payload_ref->'aggregate_cap_hold'->>'held' "
                    "FROM spine.outbox WHERE outbox_id = %s",
                    (o_a1,),
                )
                self.assertEqual(cur.fetchone()[0], "true")

            # Real reconcile_ambiguous moves N1's 80 ambiguous rows -> queued (attempt_count=1).
            rec_a = reconcile_ambiguous(
                app_a, tenant_id=tid_a, adapter=ambig_a, now=now_db)
            self.assertEqual(rec_a["resent"], 80)

            with app_a.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FILTER (WHERE state = 'queued' AND attempt_count = 1), "
                    "       count(*) FILTER (WHERE state = 'queued' AND attempt_count = 0) "
                    "FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tid_a, n_a1),
                )
                self.assertEqual(cur.fetchone(), (80, 20))

            # Witness B: N3 (100 NEW people) MUST BE REFUSED (130 + 100 = 230 > 150)!
            n3_adp_a = FakeSmsAdapter()
            with self.assertRaises(AggregateCapExceeded) as refused_a:
                run_send(
                    app_a, tenant_id=tid_a, outbox_id=o_a3,
                    claimant="w-v2-wba-n3", adapter=n3_adp_a, send_clock=now_db)
            self.assertIsInstance(refused_a.exception, EpochStale)
            self.assertEqual(refused_a.exception.decision.prior_distinct, 130)
            self.assertEqual(refused_a.exception.decision.combined_distinct, 230)
            self.assertEqual(len(n3_adp_a.sent), 0)

            # Precision: lawful N4 (20 NEW people: 130 + 20 = 150 <= 150) SUCCEEDS
            # because N1's 20 truly unsent queued rows (attempt_count=0) stay excluded!
            n4_adp_a = FakeSmsAdapter()
            run_send(
                app_a, tenant_id=tid_a, outbox_id=o_a4,
                claimant="w-v2-wba-n4", adapter=n4_adp_a, send_clock=now_db)
            self.assertEqual(len(n4_adp_a.sent), 20)
        finally:
            app_a.close()

        # ── Part B: Aged-out (`base_in=False`) held notice (Source 2 path) ──
        tid_b = self._fresh_tenant("pg-v2-witness-b-aged")
        m_b1 = [f"v2wbb1-{i:03d}" for i in range(100)]
        m_b2 = [f"v2wbb2-{i:03d}" for i in range(50)]
        m_b3 = [f"v2wbb3-{i:03d}" for i in range(100)]

        _, n_b1, o_b1 = self._create_notice(
            tenant_id=tid_b, tag="v2-wbb-n1", members=m_b1,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid_b, outbox_id=o_b1, claimant="w-v2-wbb-n1",
            clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_b,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (now_db, tid_b, n_b1),
            )
            for idx, mref in enumerate(m_b1):
                due_at = (
                    old_ts + timedelta(hours=1)
                    if idx < 80
                    else now_db + timedelta(hours=4)
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid_b, n_b1, mref, "+1201" + f"55501{idx % 100:02d}",
                     due_at, old_ts, old_ts),
                )

        _, _, o_b2 = self._create_notice(
            tenant_id=tid_b, tag="v2-wbb-n2", members=m_b2,
            with_contacts=True, urgent=True)
        _, _, o_b3 = self._create_notice(
            tenant_id=tid_b, tag="v2-wbb-n3", members=m_b3,
            with_contacts=True, urgent=True)

        app_b = self._spine_app_conn(tid_b)
        try:
            ambig_b = AmbiguousSmsAdapter()
            release_deferred(
                app_b, tenant_id=tid_b, adapter=ambig_b, send_clock=t_send)
            self.assertEqual(len(ambig_b.attempted), 80)

            n2_adp_b = FakeSmsAdapter()
            run_send(
                app_b, tenant_id=tid_b, outbox_id=o_b2,
                claimant="w-v2-wbb-n2", adapter=n2_adp_b, send_clock=t_send)
            self.assertEqual(len(n2_adp_b.sent), 50)

            hold_decision_b = AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap=150,
                window_seconds=86400,
                prior_distinct=130,
                candidate_distinct=20,
                combined_distinct=151,
                in_flight_distinct=151,
                reason="witness b aged hold",
            )
            with app_b.transaction(), app_b.cursor() as cur:
                stamp_aggregate_cap_hold(
                    cur, tenant_id=tid_b, notice_id=n_b1,
                    decision=hold_decision_b,
                    held_at=t_send + timedelta(minutes=1),
                    expected_state="queued_hold")

            rec_b = reconcile_ambiguous(
                app_b, tenant_id=tid_b, adapter=ambig_b, now=now_db)
            self.assertEqual(rec_b["resent"], 80)

            n3_adp_b = FakeSmsAdapter()
            with self.assertRaises(AggregateCapExceeded) as refused_b:
                run_send(
                    app_b, tenant_id=tid_b, outbox_id=o_b3,
                    claimant="w-v2-wbb-n3", adapter=n3_adp_b, send_clock=now_db)
            self.assertIsInstance(refused_b.exception, EpochStale)
            self.assertEqual(refused_b.exception.decision.prior_distinct, 130)
            self.assertEqual(refused_b.exception.decision.combined_distinct, 230)
            self.assertEqual(len(n3_adp_b.sent), 0)
        finally:
            app_b.close()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_v2_p0_repro_1a_7d_expiry_and_resolve_do_not_resurrect_aged_held_notice(self):
        # Local Attacker Finding 1A [P0]: A 7-day-old held notice whose 100
        # ambiguous rows were reconciled 7 days ago (`attempted_at = T - 7d + 1m`)
        # MUST NOT resurrect into today's 24h rolling window when
        # `expire_due_notices` (or `resolve_notice`) moves its queued rows to
        # `endpoint_suppressed` with `updated_at = now()` — a fresh urgent
        # 80-person notice MUST succeed with `prior_distinct = 0`,
        # `combined_distinct = 80`, and NO `aggregate_cap_hold` under
        # `spine_app` + `FORCE RLS`.
        tid = self._fresh_tenant("pg-v2-repro-1a")
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_db = cur.fetchone()[0]
        t_7d = now_db - timedelta(days=7)

        m_n1 = [f"v2r1a1-{i:03d}" for i in range(100)]
        m_n2 = [f"v2r1a2-{i:03d}" for i in range(80)]

        _, n1, o1 = self._create_notice(
            tenant_id=tid, tag="v2-r1a-n1", members=m_n1,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-v2-r1a-n1", clock=t_7d)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (now_db, tid, n1),
            )
            for idx, mref in enumerate(m_n1):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n1, mref, "+1201" + f"55501{idx % 100:02d}",
                     t_7d, t_7d, t_7d),
                )

        _, n2, o2 = self._create_notice(
            tenant_id=tid, tag="v2-r1a-n2", members=m_n2,
            with_contacts=True, urgent=True)

        app_conn = self._spine_app_conn(tid)
        try:
            ambig = AmbiguousSmsAdapter()
            release_deferred(
                app_conn, tenant_id=tid, adapter=ambig,
                send_clock=t_7d + timedelta(minutes=1))
            self.assertEqual(len(ambig.attempted), 100)

            rec = reconcile_ambiguous(
                app_conn, tenant_id=tid, adapter=ambig,
                now=t_7d + timedelta(minutes=20))
            self.assertEqual(rec["resent"], 100)

            # Stamp aggregate_cap_hold passing BOTH outbox_id & notice_id
            # (also live-verifies Finding 2 [P2] under PG18 + spine_app!).
            hold_dec = AggregateCapDecision(
                allowed=False, held_prior=False, cap=150, window_seconds=86400,
                prior_distinct=80, candidate_distinct=100,
                combined_distinct=180, in_flight_distinct=180,
                reason="repro 1a prior hold",
            )
            with app_conn.transaction(), app_conn.cursor() as cur:
                stamp_aggregate_cap_hold(
                    cur, tenant_id=tid, outbox_id=o1, notice_id=n1,
                    decision=hold_dec, held_at=t_7d + timedelta(minutes=21),
                    expected_state="queued_hold")

            # Expire N1 today (`expire_due_notices`), moving all 100 rows
            # `queued -> endpoint_suppressed` with `updated_at = now()`!
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "UPDATE spine.notices SET expiry = %s - interval '1 minute' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (now_db, tid, n1),
                )
            expired = expire_due_notices(app_conn, tenant_id=tid, now=now_db)
            self.assertTrue(any(e.get("notice_id") == n1 for e in expired))

            with app_conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "  AND state = 'endpoint_suppressed' AND attempt_count = 1 "
                    "  AND accepted_at IS NULL",
                    (tid, n1),
                )
                self.assertEqual(cur.fetchone()[0], 100)

                dec, _ = check_windowed_aggregate_cap(
                    cur, tenant_id=tid, notice_id=n2,
                    cap=150, window_seconds=86400)
                self.assertTrue(dec.allowed)
                self.assertEqual(dec.prior_distinct, 0)
                self.assertEqual(dec.combined_distinct, 80)

            n2_adp = FakeSmsAdapter()
            run_send(
                app_conn, tenant_id=tid, outbox_id=o2,
                claimant="w-v2-r1a-n2", adapter=n2_adp, send_clock=now_db)
            self.assertEqual(len(n2_adp.sent), 80)
            with app_conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE tenant_id = %s AND outbox_id = %s",
                            (tid, o2))
                self.assertNotIn("aggregate_cap_hold", cur.fetchone()[0])
        finally:
            app_conn.close()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_v2_p0_repro_1b_late_passive_sms_dlr_sibling_cancel_does_not_resurrect(self):
        # Local Attacker Finding 1B [P0]: On a 30h-old 2-channel notice whose
        # email leg (attempt_count=1, reconciled to queued 30h ago) is cancelled
        # today by a late passive SMS DLR (`record_dlr` -> `send.py:2376`,
        # `state='endpoint_suppressed'`, `updated_at = now()`), a fresh urgent
        # 80-person notice MUST succeed with `prior_distinct = 0` and no hold!
        tid = self._fresh_tenant("pg-v2-repro-1b")
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_db = cur.fetchone()[0]
        old_ts = now_db - timedelta(hours=30)

        m_n1 = [f"v2r1b1-{i:03d}" for i in range(100)]
        m_n2 = [f"v2r1b2-{i:03d}" for i in range(80)]

        _, n1, o1 = self._create_notice(
            tenant_id=tid, tag="v2-r1b-n1", members=m_n1,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-v2-r1b-n1", clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (now_db, tid, n1),
            )
            for idx, mref in enumerate(m_n1):
                email_addr = f"v2r1b1-{idx:03d}@example.edu"
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, 'email', %s, "
                    "'sis.contacts', %s, %s)",
                    (tid, mref, email_addr,
                     FIXTURE_AS_OF - timedelta(hours=1), FIXTURE_AS_OF),
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, receipt_ref, attempt_count, created_at, "
                    "updated_at, accepted_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'dispatched', %s, 1, %s, %s, %s)",
                    (tid, n1, mref, "+1201" + f"55501{idx % 100:02d}",
                     f"SM-r1b-{idx:03d}", old_ts, old_ts, old_ts),
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'email', %s, 'queued', %s, %s, %s)",
                    (tid, n1, mref, email_addr,
                     old_ts, old_ts, old_ts),
                )

        _, n2, o2 = self._create_notice(
            tenant_id=tid, tag="v2-r1b-n2", members=m_n2,
            with_contacts=True, urgent=True)

        app_conn = self._spine_app_conn(tid)
        try:
            ambig_email = AmbiguousSmsAdapter()
            release_deferred(
                app_conn, tenant_id=tid, adapter=FakeSmsAdapter(),
                email_adapter=ambig_email,
                send_clock=old_ts + timedelta(minutes=1))
            self.assertEqual(len(ambig_email.attempted), 100)

            rec = reconcile_ambiguous(
                app_conn, tenant_id=tid, adapter=FakeSmsAdapter(),
                email_adapter=ambig_email,
                now=old_ts + timedelta(minutes=20))
            self.assertEqual(rec["resent"], 100)

            # 30h later: late passive SMS DLRs cancel every queued email sibling!
            for idx in range(100):
                record_dlr(
                    app_conn, tenant_id=tid,
                    provider_ref=f"SM-r1b-{idx:03d}",
                    status="delivered", channel="sms")

            with app_conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "  AND channel = 'email' "
                    "  AND state = 'endpoint_suppressed' AND attempt_count = 1 "
                    "  AND accepted_at IS NULL",
                    (tid, n1),
                )
                self.assertEqual(cur.fetchone()[0], 100)

                dec, _ = check_windowed_aggregate_cap(
                    cur, tenant_id=tid, notice_id=n2,
                    cap=150, window_seconds=86400)
                self.assertTrue(dec.allowed)
                self.assertEqual(dec.prior_distinct, 0)
                self.assertEqual(dec.combined_distinct, 80)

            n2_adp = FakeSmsAdapter()
            run_send(
                app_conn, tenant_id=tid, outbox_id=o2,
                claimant="w-v2-r1b-n2", adapter=n2_adp, send_clock=now_db)
            self.assertEqual(len(n2_adp.sent), 80)
        finally:
            app_conn.close()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_v2_p0_repro_1c_thaw_only_opt_out_withhold_does_not_self_block(self):
        # Local Attacker Finding 1C [P0]: Aged-out N1 had 80 rows attempted >24h
        # ago (`attempt_count=1`, reconciled to `queued`), then withheld on opt-out
        # at `T - 1h` (`send.py:1449`, `state='endpoint_suppressed'`,
        # `updated_at = T - 1h`), plus 20 lawful queued rows due at T. Alongside
        # N2 (60 people sent today), `check_windowed_aggregate_cap(...,
        # thaw_only=True)` MUST return `allowed=True, candidate_distinct=20,
        # combined_distinct=80` (NOT 160 > 150) and `release_deferred` drives all
        # 20 lawful rows cleanly!
        tid = self._fresh_tenant("pg-v2-repro-1c")
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_db = cur.fetchone()[0]
        old_ts = now_db - timedelta(hours=30)
        t_withhold = now_db - timedelta(hours=1)

        m_n1 = [f"v2r1c1-{i:03d}" for i in range(100)]
        m_n2 = [f"v2r1c2-{i:03d}" for i in range(60)]

        _, n1, o1 = self._create_notice(
            tenant_id=tid, tag="v2-r1c-n1", members=m_n1,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-v2-r1c-n1", clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (now_db, tid, n1),
            )
            for idx, mref in enumerate(m_n1):
                due_at = old_ts + timedelta(minutes=1) if idx < 80 else now_db
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n1, mref, "+1201" + f"55501{idx % 100:02d}",
                     due_at, old_ts, old_ts),
                )

        _, _, o2 = self._create_notice(
            tenant_id=tid, tag="v2-r1c-n2", members=m_n2,
            with_contacts=True, urgent=True)

        app_conn = self._spine_app_conn(tid)
        try:
            # 30h ago: first 80 hit wire -> SendAmbiguous -> reconciled to queued.
            ambig = AmbiguousSmsAdapter()
            release_deferred(
                app_conn, tenant_id=tid, adapter=ambig,
                send_clock=old_ts + timedelta(minutes=2))
            self.assertEqual(len(ambig.attempted), 80)

            rec = reconcile_ambiguous(
                app_conn, tenant_id=tid, adapter=ambig,
                now=old_ts + timedelta(minutes=20))
            self.assertEqual(rec["resent"], 80)

            # Opt out those 80 endpoints; 1h ago drive withholds them
            # (`queued -> endpoint_suppressed`, `updated_at = t_withhold`).
            with app_conn.transaction(), app_conn.cursor() as cur:
                for idx in range(80):
                    record_endpoint_suppression(
                        cur, tenant_id=tid, channel="sms",
                        endpoint="+1201" + f"55501{idx % 100:02d}",
                        suppressed=True, source="stop")
            withhold_adp = FakeSmsAdapter()
            rel_w = release_deferred(
                app_conn, tenant_id=tid, adapter=withhold_adp,
                send_clock=t_withhold)
            self.assertEqual(
                [r for r in rel_w if r["notice_id"] == n1][0]["withheld"], 80)
            self.assertEqual(len(withhold_adp.sent), 0)

            # Today: N2 sends 60 new people.
            n2_adp = FakeSmsAdapter()
            run_send(
                app_conn, tenant_id=tid, outbox_id=o2,
                claimant="w-v2-r1c-n2", adapter=n2_adp, send_clock=now_db)
            self.assertEqual(len(n2_adp.sent), 60)

            # Thaw check for N1's 20 remaining lawful rows: 60 + 20 = 80 <= 150!
            with app_conn.cursor() as cur:
                dec, _ = check_windowed_aggregate_cap(
                    cur, tenant_id=tid, notice_id=n1,
                    cap=150, window_seconds=86400, thaw_only=True)
                self.assertTrue(dec.allowed)
                self.assertEqual(dec.prior_distinct, 60)
                self.assertEqual(dec.candidate_distinct, 20)
                self.assertEqual(dec.combined_distinct, 80)

            thaw_adp = FakeSmsAdapter()
            rel_ok = release_deferred(
                app_conn, tenant_id=tid, adapter=thaw_adp, send_clock=now_db)
            self.assertEqual(
                [r for r in rel_ok if r["notice_id"] == n1][0]["accepted"], 20)
            self.assertEqual(len(thaw_adp.sent), 20)
        finally:
            app_conn.close()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_v2_p0_repro_1d_delayed_reconcile_on_aged_held_notice_does_not_resurrect(self):
        # Local Attacker Finding 1D [P0]: Delayed `reconcile_ambiguous` (`send.py:2690`)
        # moving 30h-old `outcome_ambiguous` rows on an `aggregate_cap_hold`-held
        # notice to `queued` with `updated_at = T - 1m` (actual `queued -> sending`
        # attempt was 30h ago!) MUST NOT resurrect those rows into today's rolling
        # window — fresh urgent N2 (80 people) MUST succeed with `prior_distinct = 0`,
        # `combined_distinct = 80`, and NO `aggregate_cap_hold` under
        # `spine_app` + `FORCE RLS`.
        tid = self._fresh_tenant("pg-v2-repro-1d")
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_db = cur.fetchone()[0]
        old_ts = now_db - timedelta(hours=30)

        m_n1 = [f"v2r1d1-{i:03d}" for i in range(100)]
        m_n2 = [f"v2r1d2-{i:03d}" for i in range(80)]

        _, n1, o1 = self._create_notice(
            tenant_id=tid, tag="v2-r1d-n1", members=m_n1,
            with_contacts=True, urgent=False)
        self._dispatch_fence(
            tenant_id=tid, outbox_id=o1, claimant="w-v2-r1d-n1", clock=old_ts)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (now_db, tid, n1),
            )
            for idx, mref in enumerate(m_n1):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n1, mref, "+1201" + f"55501{idx % 100:02d}",
                     old_ts, old_ts, old_ts),
                )

        _, n2, o2 = self._create_notice(
            tenant_id=tid, tag="v2-r1d-n2", members=m_n2,
            with_contacts=True, urgent=True)

        app_conn = self._spine_app_conn(tid)
        try:
            # 30h ago: all 100 hit wire -> SendAmbiguous (`attempted_at = old_ts + 1m`).
            ambig = AmbiguousSmsAdapter()
            release_deferred(
                app_conn, tenant_id=tid, adapter=ambig,
                send_clock=old_ts + timedelta(minutes=1))
            self.assertEqual(len(ambig.attempted), 100)

            # Delayed reconcile runs 30h later (`T - 1m`), moving all 100 rows
            # `outcome_ambiguous -> queued` with `updated_at = T - 1m`!
            rec = reconcile_ambiguous(
                app_conn, tenant_id=tid, adapter=ambig,
                now=now_db - timedelta(minutes=1))
            self.assertEqual(rec["resent"], 100)

            # Stamp aggregate_cap_hold on N1 (testing both outbox_id + notice_id).
            hold_dec = AggregateCapDecision(
                allowed=False, held_prior=False, cap=150, window_seconds=86400,
                prior_distinct=80, candidate_distinct=100,
                combined_distinct=180, in_flight_distinct=180,
                reason="repro 1d held notice",
            )
            with app_conn.transaction(), app_conn.cursor() as cur:
                stamp_aggregate_cap_hold(
                    cur, tenant_id=tid, outbox_id=o1, notice_id=n1,
                    decision=hold_dec, held_at=now_db - timedelta(seconds=30),
                    expected_state="queued_hold")

                dec, _ = check_windowed_aggregate_cap(
                    cur, tenant_id=tid, notice_id=n2,
                    cap=150, window_seconds=86400)
                self.assertTrue(dec.allowed)
                self.assertEqual(dec.prior_distinct, 0)
                self.assertEqual(dec.combined_distinct, 80)

            n2_adp = FakeSmsAdapter()
            run_send(
                app_conn, tenant_id=tid, outbox_id=o2,
                claimant="w-v2-r1d-n2", adapter=n2_adp, send_clock=now_db)
            self.assertEqual(len(n2_adp.sent), 80)
            with app_conn.cursor() as cur:
                cur.execute("SELECT payload_ref FROM spine.outbox "
                            "WHERE tenant_id = %s AND outbox_id = %s",
                            (tid, o2))
                self.assertNotIn("aggregate_cap_hold", cur.fetchone()[0])
        finally:
            app_conn.close()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))


if __name__ == "__main__":
    unittest.main()
