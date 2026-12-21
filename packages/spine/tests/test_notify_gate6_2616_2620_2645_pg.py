"""Gate-6 notify core fixes (#2617, #2618, #2619, #2645 Part 1) —
live PG18 witnesses.

Drives real PostgreSQL 18 schema and public notify/dispatch/send entry points
with injected clocks and fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.aggregate_cap import (  # noqa: E402
    AggregateCapExceeded,
)
from packages.spine.notify.compose import (  # noqa: E402
    artifact_hash,
    record_approval,
)
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession,
    mint_correction_audience,
)
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale,
    claim_for_send,
    clear_notice_thaw,
    prepare_proceed_to_wire,
    renew_notice_thaw,
    verify_hold_epoch,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    reconcile_ambiguous,
    release_deferred,
    run_send,
)
from packages.spine.notify.serious_event import (  # noqa: E402
    order_pending_outbox_items,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T1 = db_util.TENANT
RELEASE_T1 = "gate6-core-graph-t1/v1"
APPROVER = "dean-rivera"
AUTHORIZER = {
    "operator_id": "00000000-0000-4000-8000-0000000000a1",
    "handle": "ops-lead",
}
FIXTURE_AS_OF = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class _FakeSmsAdapter:
    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, client_ref))
        return f"SM-{client_ref[:8]}"


class _AmbiguousSmsAdapter:
    wire = "fake"

    def __init__(self):
        self.attempted: list[tuple[str, str]] = []

    def send(self, *, endpoint, body, client_ref, subject=None):
        self.attempted.append((endpoint, client_ref))
        raise SendAmbiguous("transport dropped after bytes left the wire")


class Gate6NotifyCorePGTest(unittest.TestCase):
    _saved_cap: str | None = None
    _saved_t1_tz: str | None = None

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT value FROM spine.send_policy "
                "WHERE policy_key = 'blast_radius_cap'"
            )
            cls._saved_cap = json.dumps(cur.fetchone()[0])

            cur.execute(
                "SELECT timezone FROM spine.tenants WHERE tenant_id = %s",
                (T1,),
            )
            cls._saved_t1_tz = cur.fetchone()[0]
            if cls._saved_t1_tz is None:
                cur.execute(
                    "UPDATE spine.tenants SET timezone = 'America/New_York' "
                    "WHERE tenant_id = %s",
                    (T1,),
                )

            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]

            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, "
                "ratified_by, ratified_at, note) VALUES "
                "(%s, 'graph', 'founder (Gate 6)', '2026-08-06', "
                "'gate6 notify core fixture') "
                "ON CONFLICT (release_id) DO NOTHING",
                (RELEASE_T1,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES "
                "(%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"gate6-core\"}') "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE_T1, cls.ontology),
            )

    @classmethod
    def tearDownClass(cls):
        try:
            cls._restore_cap()
            with cls.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.tenants SET timezone = %s "
                    "WHERE tenant_id = %s",
                    (cls._saved_t1_tz, T1),
                )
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

    def _now_db(self) -> datetime:
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            return cur.fetchone()[0]

    def _fresh_tenant(self, tag: str) -> str:
        tid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"gate6-core-{tag}.example.edu"))
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic, timezone) VALUES (%s, %s, %s, true, "
                "'America/New_York') ON CONFLICT (tenant_id) DO NOTHING",
                (tid, f"gate6-core-{tag}", f"Gate6 Core Campus {tag}"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            seed_approver_cur(cur, tid, APPROVER)
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES "
                "(%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"gate6-core\"}') "
                "ON CONFLICT DO NOTHING",
                (tid, RELEASE_T1, self.ontology),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return tid

    def _create_notice(
        self,
        *,
        tenant_id: str,
        tag: str,
        members: list[str],
        with_contacts: bool = True,
        urgent: bool = True,
        approver_ref: str = APPROVER,
    ) -> tuple[str, str, str]:
        space = f"space-g6-{tag}"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                "'{\"source_document\":\"fictional.pdf\"}') "
                "ON CONFLICT DO NOTHING",
                (tenant_id, RELEASE_T1, self.ontology, space, f"Hall {tag}"),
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
                        "INSERT INTO spine.member_contacts "
                        "(tenant_id, member_ref, channel, endpoint, "
                        "source, as_of, mirrored_at) VALUES "
                        "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s) "
                        "ON CONFLICT DO NOTHING",
                        (
                            tenant_id,
                            mref,
                            phone,
                            FIXTURE_AS_OF - timedelta(hours=1),
                            FIXTURE_AS_OF,
                        ),
                    )
                    cur.execute(
                        "INSERT INTO spine.member_contacts "
                        "(tenant_id, member_ref, channel, endpoint, "
                        "source, as_of, mirrored_at) VALUES "
                        "(%s, %s, 'email', %s, 'sis.contacts', %s, %s) "
                        "ON CONFLICT DO NOTHING",
                        (
                            tenant_id,
                            mref,
                            f"{mref}@example.edu",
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
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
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
            reason=f"fictional approval {tag}",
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

    def _seed_aged_split_notice(
        self,
        *,
        tenant_id: str,
        tag: str,
        members: list[str],
        old_ts: datetime,
        now_db: datetime,
        queued_channel: str = "sms",
    ) -> tuple[str, str]:
        """Seed an aged-out notice (30h old) with 10 queued rows (due at
        `now_db - 5m`) and 90 genuinely wire-attempted `outcome_ambiguous` SMS
        rows driven at `old_ts + 1m` through `release_deferred` +
        `_AmbiguousSmsAdapter`."""
        _, nid, oid = self._create_notice(
            tenant_id=tenant_id, tag=tag, members=members, urgent=False
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed', "
                "claimed_at = %s, created_at = %s, "
                "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (old_ts, old_ts, old_ts.isoformat(), tenant_id, oid),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                (now_db + timedelta(days=5), tenant_id, nid),
            )
            for idx, mref in enumerate(members):
                if idx < 10:
                    ep = (
                        f"{mref}@example.edu"
                        if queued_channel == "email"
                        else "+1201" + f"55501{idx % 100:02d}"
                    )
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                        "state, deferred_until, created_at, updated_at) VALUES "
                        "(%s, %s, %s, %s, %s, 'queued', %s, %s, %s)",
                        (
                            tenant_id,
                            nid,
                            mref,
                            queued_channel,
                            ep,
                            now_db - timedelta(minutes=5),
                            old_ts,
                            old_ts,
                        ),
                    )
                else:
                    phone = "+1201" + f"55501{idx % 100:02d}"
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                        "state, deferred_until, created_at, updated_at) VALUES "
                        "(%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                        (tenant_id, nid, mref, phone, old_ts, old_ts, old_ts),
                    )
        # Drive the 90 due rows at old_ts + 1m -> outcome_ambiguous (the 10 rows
        # deferred until now_db - 5m stay queued untouched!).
        ambig = _AmbiguousSmsAdapter()
        release_deferred(
            self.conn,
            tenant_id=tenant_id,
            adapter=ambig,
            send_clock=old_ts + timedelta(minutes=1),
        )
        self.assertEqual(len(ambig.attempted), 90)
        return nid, oid

    def test_2619_pg_thaw_audience_expansion_toctou_cannot_bypass_rolling_cap(self):
        """#2619 (P0): Concurrent reconcile_ambiguous() expanding queued rows
        after verify_hold_epoch(thaw_only=True) commits MUST NOT let _drive_queued()
        or renew_notice_thaw() push past E9.2's rolling-window cap — whether
        thaw_lease_id is set OR None."""
        now_db = self._now_db()
        old_ts = now_db - timedelta(hours=30)
        real_verify = send_mod.verify_hold_epoch

        try:
            # Part A: release_deferred() TOCTOU with live thaw_lease_id.
            tid_a = self._fresh_tenant("2619-toctou-a")
            self._seed_aged_split_notice(
                tenant_id=tid_a,
                tag="2619a-n0",
                members=[f"g2619a-n0-{i:03d}" for i in range(100)],
                old_ts=old_ts,
                now_db=now_db,
                queued_channel="sms",
            )
            _, _, oa1 = self._create_notice(
                tenant_id=tid_a,
                tag="2619a-n1",
                members=[f"g2619a-n1-{i:03d}" for i in range(140)],
                urgent=True,
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_a,))
            sms_n1 = _FakeSmsAdapter()
            run_send(
                self.conn,
                tenant_id=tid_a,
                outbox_id=oa1,
                claimant="w-2619a-n1",
                adapter=sms_n1,
                send_clock=now_db,
            )
            self.assertEqual(len(sms_n1.sent), 140)

            reconciled_a = {"done": False}

            def racing_verify_a(*args, **kwargs):
                res = real_verify(*args, **kwargs)
                if not reconciled_a["done"]:
                    reconciled_a["done"] = True
                    rec = reconcile_ambiguous(
                        self.conn,
                        tenant_id=tid_a,
                        adapter=_FakeSmsAdapter(),
                        now=now_db,
                    )
                    self.assertEqual(rec["resent"], 90)
                return res

            sms_rel_a = _FakeSmsAdapter()
            with mock.patch.object(send_mod, "verify_hold_epoch", side_effect=racing_verify_a):
                release_deferred(
                    self.conn,
                    tenant_id=tid_a,
                    adapter=sms_rel_a,
                    send_clock=now_db,
                )
            self.assertLessEqual(
                len(sms_rel_a.sent),
                10,
                f"TOCTOU bypassed cap: sent {len(sms_rel_a.sent)} after 140 already sent",
            )
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT count(DISTINCT recipient_ref) "
                    "FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND state = 'dispatched'",
                    (tid_a,),
                )
                self.assertLessEqual(cur.fetchone()[0], 150)

            # Part B: Direct renew_notice_thaw() fast-path guard — live lease
            # acquired when 10 rows are queued MUST NOT silently renew after
            # reconcile_ambiguous() expands queued rows by 90 past cap!
            tid_b = self._fresh_tenant("2619-toctou-b")
            nb0, _ = self._seed_aged_split_notice(
                tenant_id=tid_b,
                tag="2619b-n0",
                members=[f"g2619b-n0-{i:03d}" for i in range(100)],
                old_ts=old_ts,
                now_db=now_db,
                queued_channel="sms",
            )
            _, _, ob1 = self._create_notice(
                tenant_id=tid_b,
                tag="2619b-n1",
                members=[f"g2619b-n1-{i:03d}" for i in range(140)],
                urgent=True,
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_b,))
            run_send(
                self.conn,
                tenant_id=tid_b,
                outbox_id=ob1,
                claimant="w-2619b-n1",
                adapter=_FakeSmsAdapter(),
                send_clock=now_db,
            )
            lease_b = verify_hold_epoch(
                self.conn, tenant_id=tid_b, notice_id=nb0, window_clock=now_db
            )
            self.assertIsInstance(lease_b, str)
            rec_b = reconcile_ambiguous(
                self.conn, tenant_id=tid_b, adapter=_FakeSmsAdapter(), now=now_db
            )
            self.assertEqual(rec_b["resent"], 90)
            with self.assertRaises(AggregateCapExceeded):
                renew_notice_thaw(
                    self.conn,
                    tenant_id=tid_b,
                    notice_id=nb0,
                    lease_id=lease_b,
                    window_clock=now_db + timedelta(seconds=5),
                )
            clear_notice_thaw(
                self.conn, tenant_id=tid_b, notice_id=nb0, lease_id=lease_b
            )

            # Part C: thaw_lease_id is None path (10 unroutable email rows + 90
            # aged-out SMS outcome_ambiguous rows requeued after verify_hold_epoch).
            tid_c = self._fresh_tenant("2619-toctou-c")
            self._seed_aged_split_notice(
                tenant_id=tid_c,
                tag="2619c-n0",
                members=[f"g2619c-n0-{i:03d}" for i in range(100)],
                old_ts=old_ts,
                now_db=now_db,
                queued_channel="email",
            )
            _, _, oc1 = self._create_notice(
                tenant_id=tid_c,
                tag="2619c-n1",
                members=[f"g2619c-n1-{i:03d}" for i in range(140)],
                urgent=True,
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_c,))
            run_send(
                self.conn,
                tenant_id=tid_c,
                outbox_id=oc1,
                claimant="w-2619c-n1",
                adapter=_FakeSmsAdapter(),
                send_clock=now_db,
            )
            reconciled_c = {"done": False}

            def racing_verify_c(*args, **kwargs):
                res = real_verify(*args, **kwargs)
                if not reconciled_c["done"]:
                    reconciled_c["done"] = True
                    rec = reconcile_ambiguous(
                        self.conn,
                        tenant_id=tid_c,
                        adapter=_FakeSmsAdapter(),
                        now=now_db,
                    )
                    self.assertEqual(rec["resent"], 90)
                return res

            sms_c = _FakeSmsAdapter()
            with mock.patch.object(send_mod, "verify_hold_epoch", side_effect=racing_verify_c):
                release_deferred(
                    self.conn,
                    tenant_id=tid_c,
                    adapter=sms_c,
                    email_adapter=None,
                    send_clock=now_db,
                )
            self.assertEqual(
                len(sms_c.sent),
                0,
                f"thaw_lease_id=None TOCTOU sent {len(sms_c.sent)} unvetted SMS rows",
            )
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_2645_pg_aged_out_harm_confession_dispatches_past_full_rolling_cap_and_prior_hold(self):
        """#2645 Part 1 (P0): Aged-out harmful notice N0 + full rolling cap N1
        MUST NOT block single-human confession N2 or stamp sticky aggregate_cap_hold,
        and a prior aggregate_cap_hold MUST NOT block a verified confession,
        while ordinary notices and spoofed notices.harm_correction stay blocked."""
        tid = self._fresh_tenant("2645-confession")
        now_db = self._now_db()
        old_ts = now_db - timedelta(hours=30)

        n0_members = [f"g2645-n0-{i:03d}" for i in range(80)]
        card0, n0, o0 = self._create_notice(
            tenant_id=tid, tag="2645-n0", members=n0_members, urgent=True
        )
        n1_members = [f"g2645-n1-{i:03d}" for i in range(150)]
        _, _, o1 = self._create_notice(
            tenant_id=tid, tag="2645-n1", members=n1_members, urgent=True
        )

        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            run_send(
                self.conn,
                tenant_id=tid,
                outbox_id=o0,
                claimant="w-2645-n0",
                adapter=_FakeSmsAdapter(),
                send_clock=old_ts,
            )
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.outbox SET "
                    "claimed_at = %s, created_at = %s, "
                    "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (old_ts, old_ts, old_ts.isoformat(), tid, o0),
                )

            # Dispatch unrelated N1 (150 distinct people) today -> rolling cap is 100% full!
            run_send(
                self.conn,
                tenant_id=tid,
                outbox_id=o1,
                claimant="w-2645-n1",
                adapter=_FakeSmsAdapter(),
                send_clock=now_db,
            )

            # Authorize single-human confession N2 for N0's 80 harmed people.
            conf_snap = mint_correction_audience(
                self.conn,
                tenant_id=tid,
                card_id=card0,
                corrected_notice_id=n0,
                harmed_recipients=n0_members,
            )
            n2 = compose_and_approve_confession(
                self.conn,
                tenant_id=tid,
                card_id=card0,
                confession_snapshot_id=conf_snap,
                approver_ref=APPROVER,
                reason="fictional confession past full rolling cap",
                authorizer=AUTHORIZER,
                expiry=now_db + timedelta(days=2),
            )
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref) VALUES (%s, 'notice.dispatch', %s) "
                    "RETURNING outbox_id",
                    (
                        tid,
                        json.dumps({
                            "notice_id": n2,
                            "aggregate_cap_hold": {
                                "held": True,
                                "cap": 150,
                                "window_seconds": 86400,
                                "prior_distinct": 150,
                                "candidate_distinct": 80,
                                "combined_distinct": 230,
                            },
                        }),
                    ),
                )
                o2 = str(cur.fetchone()[0])

            sms_conf = _FakeSmsAdapter()
            res = run_send(
                self.conn,
                tenant_id=tid,
                outbox_id=o2,
                claimant="w-2645-n2",
                adapter=sms_conf,
                send_clock=now_db,
            )
            self.assertEqual(res["accepted"], 80)
            self.assertEqual(len(sms_conf.sent), 80)

            # Ordinary notice (10 new people) MUST still be blocked with sticky hold!
            _, _, o_ord = self._create_notice(
                tenant_id=tid,
                tag="2645-ord",
                members=[f"g2645-ord-{i:03d}" for i in range(10)],
                urgent=True,
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            with self.assertRaises(AggregateCapExceeded):
                run_send(
                    self.conn,
                    tenant_id=tid,
                    outbox_id=o_ord,
                    claimant="w-2645-ord",
                    adapter=_FakeSmsAdapter(),
                    send_clock=now_db,
                )

            # Spoofing mutable `notices.harm_correction = true` on an ordinary
            # notice whose immutable `impact_snapshots.harm_correction` is false
            # MUST still fail closed (never exempt!).
            _, n_spoof, o_spoof = self._create_notice(
                tenant_id=tid,
                tag="2645-spoof",
                members=[f"g2645-spoof-{i:03d}" for i in range(10)],
                urgent=True,
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "UPDATE spine.notices SET harm_correction = true "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tid, n_spoof),
                )
            with self.assertRaises(AggregateCapExceeded):
                claim_for_send(
                    self.conn,
                    tenant_id=tid,
                    outbox_id=o_spoof,
                    claimant="w-2645-spoof",
                    lease_seconds=60,
                    window_clock=now_db,
                )
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_2618_pg_claim_and_prepare_recheck_under_lock_before_stamping_hold(self):
        """#2618 (P1): claim_for_send() and prepare_proceed_to_wire() MUST
        re-verify notice state, policy cap, and aggregate cap inside
        lock_tenant_aggregate_cap() before stamping any sticky hold."""
        tid = self._fresh_tenant("2618-lock-recheck")
        now_db = self._now_db()

        _, _, o1 = self._create_notice(
            tenant_id=tid,
            tag="2618-n1",
            members=[f"g2618-n1-{i:03d}" for i in range(100)],
            urgent=True,
        )
        _, _, o2 = self._create_notice(
            tenant_id=tid,
            tag="2618-n2",
            members=[f"g2618-n2-{i:03d}" for i in range(80)],
            urgent=True,
        )
        _, n3, o3 = self._create_notice(
            tenant_id=tid,
            tag="2618-n3",
            members=[f"g2618-n3-{i:03d}" for i in range(80)],
            urgent=True,
        )
        _, _, o4 = self._create_notice(
            tenant_id=tid,
            tag="2618-n4",
            members=[f"g2618-n4-{i:03d}" for i in range(80)],
            urgent=True,
        )

        other_conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))

            # Dispatch N1 (100 people today -> 100 + 80 = 180 > 150).
            run_send(
                self.conn,
                tenant_id=tid,
                outbox_id=o1,
                claimant="w-2618-n1",
                adapter=_FakeSmsAdapter(),
                send_clock=now_db,
            )

            # Part A: In claim_for_send(N2), cap rises to 200 right before
            # lock_tenant_aggregate_cap() runs -> ZERO sticky hold stamped, claim succeeds!
            real_lock = dispatch_mod.lock_tenant_aggregate_cap
            raised_once = {"done": False}

            def lock_after_cap_raise(cur, *, tenant_id):
                if not raised_once["done"]:
                    raised_once["done"] = True
                    with other_conn.cursor() as ocur:
                        ocur.execute(
                            "UPDATE spine.send_policy SET value = '{\"cap\": 200}', "
                            "version = version + 1 WHERE policy_key = 'blast_radius_cap'"
                        )
                return real_lock(cur, tenant_id=tenant_id)

            with mock.patch.object(
                dispatch_mod, "lock_tenant_aggregate_cap", side_effect=lock_after_cap_raise
            ):
                ep2 = claim_for_send(
                    self.conn,
                    tenant_id=tid,
                    outbox_id=o2,
                    claimant="w-2618-n2",
                    lease_seconds=60,
                    window_clock=now_db,
                )
            self.assertEqual(ep2["policy_cap"]["cap"], 200)
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT state, payload_ref FROM spine.outbox WHERE outbox_id = %s",
                    (o2,),
                )
                st2, pref2 = cur.fetchone()
            self.assertEqual(st2, "claimed")
            self.assertNotIn("aggregate_cap_hold", pref2)

            # Release o2's claim so it does not contend with Part C, then claim
            # o4 lawfully while cap=200 before restoring cap=150 for Parts B & C.
            dispatch_mod._release(self.conn, tid, o2, "w-2618-n2")
            claim_for_send(
                self.conn,
                tenant_id=tid,
                outbox_id=o4,
                claimant="w-2618-n4",
                lease_seconds=60,
                window_clock=now_db,
            )

            self._restore_cap()

            # Part B: In claim_for_send(N3), notice is withdrawn right before
            # lock_tenant_aggregate_cap() -> EpochStale, ZERO sticky hold stamped!
            withdrawn_once = {"done": False}

            def lock_after_withdraw(cur, *, tenant_id):
                if not withdrawn_once["done"]:
                    withdrawn_once["done"] = True
                    with other_conn.cursor() as ocur:
                        ocur.execute(
                            "SELECT set_config('app.tenant_id', %s, false)", (tid,)
                        )
                        ocur.execute(
                            "UPDATE spine.notices SET state = 'withdrawn' "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (tid, n3),
                        )
                return real_lock(cur, tenant_id=tenant_id)

            with mock.patch.object(
                dispatch_mod, "lock_tenant_aggregate_cap", side_effect=lock_after_withdraw
            ):
                with self.assertRaises(EpochStale) as caught_b:
                    claim_for_send(
                        self.conn,
                        tenant_id=tid,
                        outbox_id=o3,
                        claimant="w-2618-n3",
                        lease_seconds=60,
                        window_clock=now_db,
                    )
            self.assertNotIsInstance(caught_b.exception, AggregateCapExceeded)
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT payload_ref FROM spine.outbox WHERE outbox_id = %s",
                    (o3,),
                )
                self.assertNotIn("aggregate_cap_hold", cur.fetchone()[0])

            # Part C: In prepare_proceed_to_wire(N4), cap rises to 200 right
            # before lock_tenant_aggregate_cap() -> ZERO sticky hold stamped!
            raised_c = {"done": False}

            def lock_after_cap_raise_c(cur, *, tenant_id):
                if not raised_c["done"]:
                    raised_c["done"] = True
                    with other_conn.cursor() as ocur:
                        ocur.execute(
                            "UPDATE spine.send_policy SET value = '{\"cap\": 200}', "
                            "version = version + 1 WHERE policy_key = 'blast_radius_cap'"
                        )
                return real_lock(cur, tenant_id=tenant_id)

            with mock.patch.object(
                dispatch_mod, "lock_tenant_aggregate_cap", side_effect=lock_after_cap_raise_c
            ):
                with self.assertRaises(EpochStale) as caught_c:
                    prepare_proceed_to_wire(
                        self.conn,
                        tenant_id=tid,
                        outbox_id=o4,
                        claimant="w-2618-n4",
                        window_clock=now_db,
                    )
            self.assertNotIsInstance(caught_c.exception, AggregateCapExceeded)
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT state, payload_ref FROM spine.outbox WHERE outbox_id = %s",
                    (o4,),
                )
                st4, pref4 = cur.fetchone()
            self.assertEqual(st4, "pending")
            self.assertNotIn("aggregate_cap_hold", pref4)
        finally:
            self._restore_cap()
            other_conn.close()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_2617_pg_malformed_inclusion_traces_does_not_starve_sibling_lawful_notice(self):
        """#2617 (P1): A notice carrying malformed inclusion_traces JSONB
        (`[{"reason_refs": null}]`) MUST fail closed in release_deferred()
        without raising uncaught or starving a sibling lawful notice."""
        tid = self._fresh_tenant("2617-malformed-traces")
        now_db = self._now_db()
        due_bad = now_db - timedelta(minutes=10)
        due_good = now_db - timedelta(minutes=5)

        bad_card, n_template, _ = self._create_notice(
            tenant_id=tid,
            tag="2617-bad-template",
            members=["g2617-bad-001"],
            urgent=True,
        )
        _, n_good, o_good = self._create_notice(
            tenant_id=tid,
            tag="2617-good",
            members=["g2617-good-001"],
            urgent=True,
        )

        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                # Activate n_good with a queued due row.
                cur.execute(
                    "UPDATE spine.outbox SET state = 'executed', "
                    "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (due_good.isoformat(), tid, o_good),
                )
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                    (now_db + timedelta(days=5), tid, n_good),
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, 'g2617-good-001', 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n_good, "+12015550199", due_good, due_good, due_good),
                )

                # Create a notice bound to a snapshot carrying malformed
                # inclusion_traces (`[{"reason_refs": null}]`), ordered BEFORE n_good.
                cur.execute(
                    "INSERT INTO spine.impact_snapshots "
                    "(tenant_id, card_id, criteria_version, graph_release_ref, "
                    "memberships_digest, threshold_versions, recipient_count, "
                    "inclusion_traces) VALUES "
                    "(%s, %s, 'criteria/v1', %s, %s, '{}'::jsonb, 1, %s::jsonb) "
                    "RETURNING snapshot_id",
                    (
                        tid,
                        bad_card,
                        RELEASE_T1,
                        b"\x00" * 32,
                        json.dumps([{"reason_refs": None}]),
                    ),
                )
                malformed_sid = str(cur.fetchone()[0])

                cur.execute(
                    "SELECT a.artifact, n.template_release, n.template_id, "
                    "       n.template_slots, n.instruction "
                    "FROM spine.notices n "
                    "JOIN spine.approvals a ON a.approval_id = n.approval_id "
                    "WHERE n.tenant_id = %s AND n.notice_id = %s",
                    (tid, n_template),
                )
                orig_art, t_rel, t_id, t_slots, instr = cur.fetchone()
                malformed_art = dict(orig_art)
                malformed_art["snapshot_id"] = malformed_sid
                malformed_hash = artifact_hash(malformed_art)

                cur.execute(
                    "INSERT INTO spine.audiences "
                    "(tenant_id, card_id, audience_idx, status) "
                    "VALUES (%s, %s, 99, 'served')",
                    (tid, bad_card),
                )
                cur.execute(
                    "INSERT INTO spine.approvals "
                    "(tenant_id, card_id, approver_ref, reason, artifact, rendering_hash) "
                    "VALUES (%s, %s, %s, 'malformed trace fixture', %s::jsonb, %s) "
                    "RETURNING approval_id",
                    (tid, bad_card, APPROVER, json.dumps(malformed_art), malformed_hash),
                )
                new_aid = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.notices "
                    "(tenant_id, card_id, audience_idx, state, owner_ref, "
                    "urgency, safety_adjacent, approval_id, expiry, "
                    "template_release, template_id, template_slots, instruction) "
                    "VALUES (%s, %s, 99, 'notice_active', %s, 'urgent', true, "
                    "%s, %s, %s, %s, %s::jsonb, %s) RETURNING notice_id",
                    (
                        tid,
                        bad_card,
                        APPROVER,
                        new_aid,
                        now_db + timedelta(days=5),
                        t_rel,
                        t_id,
                        json.dumps(t_slots) if t_slots is not None else None,
                        instr,
                    ),
                )
                n_bad_m = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref, state) VALUES (%s, 'notice.dispatch', %s::jsonb, 'executed')",
                    (
                        tid,
                        json.dumps({
                            "notice_id": n_bad_m,
                            "dispatched_at": due_bad.isoformat(),
                        }),
                    ),
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, deferred_until, created_at, updated_at) VALUES "
                    "(%s, %s, 'g2617-bad-001', 'sms', %s, 'queued', %s, %s, %s)",
                    (tid, n_bad_m, "+12015550198", due_bad, due_bad, due_bad),
                )

            sms = _FakeSmsAdapter()
            released = release_deferred(
                self.conn,
                tenant_id=tid,
                adapter=sms,
                send_clock=now_db,
            )
            by_nid = {r["notice_id"]: r for r in released}
            self.assertIn(n_bad_m, by_nid)
            self.assertEqual(by_nid[n_bad_m].get("words_refused"), "no_reason_refs")
            self.assertIn(n_good, by_nid)
            self.assertEqual(by_nid[n_good].get("accepted"), 1)
            self.assertEqual(len(sms.sent), 1)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_2645_pg_order_pending_outbox_items_schedules_verified_confession_and_drops_forged(self):
        """#2645 Part 1 scheduler parity (P1): `order_pending_outbox_items()`
        MUST schedule a verified `harm_correction=True` (`n.harm_correction AND
        s.harm_correction` on `n.card_id`) pending outbox row even when it
        carries a pre-existing `aggregate_cap_hold`, while STILL dropping a
        forged `n.harm_correction=True` whose immutable snapshot has
        `s.harm_correction=False`."""
        tid = self._fresh_tenant("2645-scheduler-parity")
        now_db = self._now_db()
        old_ts = now_db - timedelta(hours=30)

        n0_members = [f"g2645s-n0-{i:03d}" for i in range(5)]
        card0, n0, o0 = self._create_notice(
            tenant_id=tid, tag="2645s-n0", members=n0_members, urgent=True
        )
        _, n_forged, o_forged = self._create_notice(
            tenant_id=tid,
            tag="2645s-forged",
            members=[f"g2645s-f-{i:03d}" for i in range(5)],
            urgent=False,
        )

        hold_stamp = {
            "held": True,
            "cap": 150,
            "window_seconds": 86400,
            "prior_distinct": 150,
            "candidate_distinct": 5,
            "combined_distinct": 155,
        }

        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            # Dispatch N0 first so mint_correction_audience can target it.
            run_send(
                self.conn,
                tenant_id=tid,
                outbox_id=o0,
                claimant="w-2645s-n0",
                adapter=_FakeSmsAdapter(),
                send_clock=old_ts,
            )

            # Create verified confession N_conf (both n.harm_correction and
            # impact_snapshots.harm_correction are True on card0) with a
            # pre-existing aggregate_cap_hold stamp on its pending outbox row.
            conf_snap = mint_correction_audience(
                self.conn,
                tenant_id=tid,
                card_id=card0,
                corrected_notice_id=n0,
                harmed_recipients=n0_members,
            )
            n_conf = compose_and_approve_confession(
                self.conn,
                tenant_id=tid,
                card_id=card0,
                confession_snapshot_id=conf_snap,
                approver_ref=APPROVER,
                reason="fictional scheduler parity confession",
                authorizer=AUTHORIZER,
                expiry=now_db + timedelta(days=2),
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref) VALUES (%s, 'notice.dispatch', %s) "
                    "RETURNING outbox_id",
                    (
                        tid,
                        json.dumps({
                            "notice_id": n_conf,
                            "aggregate_cap_hold": hold_stamp,
                        }),
                    ),
                )
                o_conf = str(cur.fetchone()[0])

                # Forge mutable notices.harm_correction = true on n_forged
                # (whose immutable impact_snapshots.harm_correction is false)
                # and stamp aggregate_cap_hold on its pending outbox row.
                cur.execute(
                    "UPDATE spine.notices SET harm_correction = true "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tid, n_forged),
                )
                cur.execute(
                    "UPDATE spine.outbox "
                    "SET payload_ref = payload_ref || jsonb_build_object('aggregate_cap_hold', %s::jsonb) "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (json.dumps(hold_stamp), tid, o_forged),
                )

            batch = order_pending_outbox_items(
                self.conn,
                tenant_id=tid,
                now=now_db,
            )
            scheduled_outbox_ids = [it.outbox_id for it in batch.scheduled]
            self.assertIn(o_conf, scheduled_outbox_ids)
            self.assertNotIn(o_forged, scheduled_outbox_ids)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))


if __name__ == "__main__":
    unittest.main()
