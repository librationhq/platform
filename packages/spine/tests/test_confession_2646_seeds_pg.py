"""Issue #2646 live PG18 end-to-end witnesses.

Proves against real PostgreSQL 18 (real `issue_correction`, real fold, real
`authorize_confession_send`, real `worker.beat`, real `restore_reach_tasks`,
and real Arm-3 `pages`):

1. Multi-hop confession-of-confession-of-confession (`N0 -> N1 -> N2 -> N3`):
   - Newly minted `N1` carries forward originating `seeds` (`[HALL]`) on its
     immutable `impact_snapshots` row (`harm_correction = True`).
   - Second-hop `N2` correcting `N1` and third-hop `N3` correcting `N2` both
     resolve declaration-only harmed member `DEC_ONLY` (#1107, no deadlock)
     AND preserve `high_need=True, declared=True` for dual membership+declared
     member `DUAL_STOP` (#560), opening a `high_need=True` `restore_reach_tasks`
     row and emitting an Arm-3 `restore_reach_high_need` on-call page on `N2`.
2. `reopened_for_correction` card deadlock resolved:
   - On a reopened terminal card, `N0 -> N1 -> N2` for declaration-only
     `DEC_ONLY` authorizes cleanly (200) instead of deadlocking forever.
3. Legacy pre-fix `seeds=NULL` multi-hop ancestor walk:
   - Two-hop legacy chain `N0(seeds=[HALL]) <- N1_LEG(seeds=NULL) <- N2_LEG(seeds=NULL)`
     sealed with `seeds=NULL`: confessing `N3_LEG` against `N2_LEG` walks the
     ancestor lineage back to `N0`, resolves `DEC_ONLY`, preserves `DUAL_STOP`
     `high_need=True` + Arm-3 paging, AND heals `N3_LEG` by sealing `seeds=[HALL]`.
4. Cross-tenant lineage isolation & cycle termination:
   - A `correction.issued` pointer targeting another tenant's approved notice
     never crosses `tenant_id` (declaration-only refuses; membership-only stays
     `seeds IS NULL`).
   - A real folded 2-cycle (`CYC_A -> CYC_B -> CYC_A`, both `seeds=NULL`)
     terminates immediately without looping (declaration-only refuses;
     membership-only stays `seeds IS NULL`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.criteria import people  # noqa: E402
from packages.spine.notify import confession  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    authorize_confession_send,
    compose_and_approve_confession,
    mint_correction_audience,
)
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402

T1 = loop.T1
T2 = "00000000-0000-4000-8000-000000002646"
NOW = loop.NOW
HALL = loop.HALL
LIFT = "asset-c2646-hall-lift"
ONCALL = "c2646-oncall"
EP_ONCALL = "+12015550166"
HIGH = "restore_reach_high_need"
#: Fixed far-future expiry; never derived from wall clock.
EXPIRY = datetime(2099, 1, 1, tzinfo=timezone.utc)

DEC_ONLY = "c2646-dec-only"    # declaration-only on LIFT (#1107)
DUAL_STOP = "c2646-dual-stop"  # membership on HALL + declaration on HALL + STOP (#560)
MEM_ONLY = "c2646-mem-only"    # membership-only on HALL
EP = {
    DEC_ONLY: "+12015550167",
    DUAL_STOP: "+12015550168",
    MEM_ONLY: "+12015550169",
}


class ConfessionSeeds2646PG(unittest.TestCase):
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _understanding = loop.LivingLoop._understanding

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        try:
            cls._walk(cls())
        except BaseException:
            cls.conn.close()
            db_util.stop_db()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _db_now(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _sql(self, query, args=()):
        with self.conn.cursor() as cur:
            cur.execute(query, args)
            return cur.fetchall() if cur.description else None

    def _beat(self, wire=None):
        out = worker.beat(
            self.conn,
            tenant_id=T1,
            adapter=wire or loop.FakeWire(),
            email_adapter=loop.FakeMail(),
            understanding=self._understanding(),
            window_at=lambda now: "business_hours",
            now=NOW,
            send_clock=self._db_now(),
        )
        assert out["errors"] == {}, out
        return out

    def _approve(self, notice):
        self._sign_in()
        r = self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the hall must be told"},
        )
        assert r.status_code == 200, r.text

    def _approved_event(self, card):
        return [
            e["event_id"]
            for e in self.client.get(
                f"/api/console/cards/{card}/ledger"
            ).json()["entries"]
            if e["literal"] == "notice.approved"
        ][0]

    def _authorizer(self):
        [(op_id,)] = self._sql(
            "SELECT operator_id::text FROM spine.operators "
            "WHERE tenant_id = %s AND handle = %s",
            (T1, loop.OTHER_SEAT),
        )
        return {"operator_id": op_id, "handle": loop.OTHER_SEAT}

    def _issue_and_fold_correction(
        self, card, corrects_event_id, corrects_notice_id, harmed, reason
    ):
        issue_correction(
            self.conn,
            tenant_id=T1,
            card_id=card,
            corrects_event_id=corrects_event_id,
            corrects_notice_id=corrects_notice_id,
            harmed_recipients=list(harmed),
            actor_ref=loop.SEAT,
            reason=reason,
        )
        self._beat()
        [(ev_id,)] = self._sql(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s "
            "  AND literal = 'correction.issued' "
            "  AND payload->>'corrects_notice_id' = %s "
            "  AND payload->>'reason' = %s "
            "ORDER BY seq DESC LIMIT 1",
            (T1, card, corrects_notice_id, reason),
        )
        return ev_id

    def _snapshot_meta(self, notice_id):
        [(snap_id, harm_corr, seeds)] = self._sql(
            "SELECT s.snapshot_id::text, s.harm_correction, s.seeds "
            "FROM spine.notices n "
            "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
            "  AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (T1, notice_id),
        )
        return snap_id, harm_corr, seeds

    def _traces_by_member(self, notice_id):
        by = {}
        for (trace,) in self._sql(
            "SELECT t FROM spine.notices n "
            "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
            "  AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "CROSS JOIN LATERAL jsonb_array_elements(s.inclusion_traces) t "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (T1, notice_id),
        ):
            [(member,)] = self._sql(
                "SELECT DISTINCT member_ref FROM ("
                "  SELECT membership_id AS ref, member_ref FROM spine.memberships "
                "  WHERE tenant_id = %(t)s "
                "  UNION ALL "
                "  SELECT dep_id, member_ref FROM spine.declared_dependencies "
                "  WHERE tenant_id = %(t)s"
                ") m WHERE m.ref = ANY(%(r)s::uuid[])",
                {"t": T1, "r": trace["reason_refs"]},
            )
            by[member] = trace
        return by

    def _tasks_and_pages(self, notice_id, member_ref):
        tasks = self._sql(
            "SELECT task_id::text, reason, high_need "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s "
            "ORDER BY task_id",
            (T1, notice_id, member_ref),
        )
        pages = self._sql(
            "SELECT p.subject_id::text, p.contact_ref "
            "FROM spine.pages p "
            "WHERE p.tenant_id = %s AND p.subject_kind = %s "
            "  AND p.subject_id::text = ANY(%s)",
            (T1, HIGH, [t[0] for t in tasks]),
        )
        return tasks, pages

    def _walk(self):
        cls = type(self)
        # Graph: HALL --contains--> LIFT
        self._sql(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'asset','Loop Hall lift',"
            "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
            (T1, loop.RELEASE, self.ontology, LIFT),
        )
        self._sql(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, "
            "ontology_release, edge_type, src_node, dst_node, epistemic_class, "
            "provenance, attrs) VALUES (%s,%s,%s,'contains',%s,%s,"
            "'asserted_fact','{\"source_document\":\"plan.pdf\"}','{}')",
            (T1, loop.RELEASE, self.ontology, HALL, LIFT),
        )
        for ref in (DUAL_STOP, MEM_ONLY):
            self._sql(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (
                    T1,
                    ref,
                    HALL,
                    NOW - timedelta(days=30),
                    NOW - timedelta(hours=1),
                    NOW,
                ),
            )
        for ref, endpoint in EP.items():
            self._sql(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                (T1, ref, endpoint, NOW - timedelta(hours=1), NOW),
            )
        for ref, target, kind in (
            (DEC_ONLY, LIFT, "asset"),
            (DUAL_STOP, HALL, "space"),
        ):
            self._sql(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,%s,'depends on the lift',%s)",
                (T1, ref, target, kind, NOW - timedelta(days=5)),
            )

        # Quiet hours placed away from send instants.
        local = self._db_now().astimezone(ZoneInfo(loop.CAMPUS_TZ))
        self._sql(
            "UPDATE spine.send_policy SET value = %s "
            "WHERE policy_key = 'quiet_hours'",
            (
                json.dumps(
                    {
                        "start": (local + timedelta(hours=3)).strftime("%H:%M"),
                        "end": (local + timedelta(hours=4)).strftime("%H:%M"),
                    }
                ),
            ),
        )

        # On-call roster for Arm-3 paging witness.
        self._sign_in()
        r = self.client.put(
            "/api/console/oncall/roster",
            json={"primary_ref": ONCALL, "primary_endpoint": EP_ONCALL},
        )
        assert r.status_code == 200, r.text

        # DUAL_STOP sends SMS STOP so confessions to DUAL_STOP are withheld -> task -> Arm-3 page.
        r = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": EP[DUAL_STOP], "body": "STOP"},
        )
        assert r.json()["disposition"] == "consent", r.text

        # Card 1: ordinary notice N0 sent on HALL (seeds=[HALL]).
        cls.card1 = self._report("Loop Hall lost power and the lift is out.")
        self._beat()
        cls.n0, _ = self._notice_of(cls.card1)
        self._approve(cls.n0)
        self._beat()
        cls.n0_approved_ev = self._approved_event(cls.card1)
        cls.auth = self._authorizer()

        # Set session tenant on self.conn for direct spine calls.
        self._sql("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # ── 1. Multi-hop post-fix chain: N0 -> N1 -> N2 -> N3 ──────────────
        cls.c1 = self._issue_and_fold_correction(
            cls.card1,
            cls.n0_approved_ev,
            cls.n0,
            [DEC_ONLY, DUAL_STOP],
            "c1 correcting N0",
        )
        cls.n1 = authorize_confession_send(
            self.conn,
            tenant_id=T1,
            card_id=cls.card1,
            correction_event_id=cls.c1,
            expiry=EXPIRY,
            authorizer=cls.auth,
        )
        self._beat()

        cls.c2 = self._issue_and_fold_correction(
            cls.card1,
            cls.n0_approved_ev,
            cls.n1,
            [DEC_ONLY, DUAL_STOP],
            "c2 correcting confession N1",
        )
        cls.n2 = authorize_confession_send(
            self.conn,
            tenant_id=T1,
            card_id=cls.card1,
            correction_event_id=cls.c2,
            expiry=EXPIRY,
            authorizer=cls.auth,
        )
        self._beat()

        cls.c3 = self._issue_and_fold_correction(
            cls.card1,
            cls.n0_approved_ev,
            cls.n2,
            [DEC_ONLY, DUAL_STOP],
            "c3 correcting confession N2",
        )
        cls.n3 = authorize_confession_send(
            self.conn,
            tenant_id=T1,
            card_id=cls.card1,
            correction_event_id=cls.c3,
            expiry=EXPIRY,
            authorizer=cls.auth,
        )
        self._beat()

        # ── 2. Reopened-for-correction card: N0 -> N1 -> N2 for DEC_ONLY ───
        cls.card2 = self._report("Loop Hall lift is out again on the second card.")
        self._beat()
        cls.reopen_n0, _ = self._notice_of(cls.card2)
        self._approve(cls.reopen_n0)
        self._beat()
        r = self.client.post(
            f"/api/console/notices/{cls.reopen_n0}/resolve",
            json={"reason": "outage ended"},
        )
        assert r.status_code == 200, r.text
        for (task,) in self._sql(
            "SELECT task_id::text FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND card_id = %s AND resolved_at IS NULL",
            (T1, cls.card2),
        ):
            r = self.client.post(
                f"/api/console/stale/{task}/resolve",
                json={"reason": "answered"},
            )
            assert r.status_code == 200, r.text
        self._sql(
            "UPDATE spine.cards SET base = 'resolved', resolve = 'verified_resolved' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, cls.card2),
        )
        r = self.client.post(
            f"/api/console/cards/{cls.card2}/reopen",
            json={"reason": "reopen to confess lift harm"},
        )
        assert r.status_code == 200, r.text
        reopen_ev = self._approved_event(cls.card2)
        reopen_c1 = self._issue_and_fold_correction(
            cls.card2, reopen_ev, cls.reopen_n0, [DEC_ONLY], "reopen c1 on N0"
        )
        cls.reopen_n1 = authorize_confession_send(
            self.conn,
            tenant_id=T1,
            card_id=cls.card2,
            correction_event_id=reopen_c1,
            expiry=EXPIRY,
            authorizer=cls.auth,
        )
        self._beat()
        reopen_c2 = self._issue_and_fold_correction(
            cls.card2, reopen_ev, cls.reopen_n1, [DEC_ONLY], "reopen c2 on N1"
        )
        cls.reopen_n2 = authorize_confession_send(
            self.conn,
            tenant_id=T1,
            card_id=cls.card2,
            correction_event_id=reopen_c2,
            expiry=EXPIRY,
            authorizer=cls.auth,
        )
        self._beat()

        # ── 3. Legacy 2-hop seeds=NULL chain: N0 <- N1_LEG(NULL) <- N2_LEG(NULL) ──
        real_seal = people.seal_assessment

        def seal_without_seeds(conn, **kwargs):
            kwargs["seeds"] = None
            return real_seal(conn, **kwargs)

        c1_leg = self._issue_and_fold_correction(
            cls.card1, cls.n0_approved_ev, cls.n0, [MEM_ONLY], "legacy c1"
        )
        with mock.patch.object(confession, "seal_assessment", side_effect=seal_without_seeds):
            cls.n1_leg = authorize_confession_send(
                self.conn,
                tenant_id=T1,
                card_id=cls.card1,
                correction_event_id=c1_leg,
                expiry=EXPIRY,
                authorizer=cls.auth,
            )
        self._beat()

        c2_leg = self._issue_and_fold_correction(
            cls.card1, cls.n0_approved_ev, cls.n1_leg, [MEM_ONLY], "legacy c2"
        )
        with mock.patch.object(confession, "seal_assessment", side_effect=seal_without_seeds):
            cls.n2_leg = authorize_confession_send(
                self.conn,
                tenant_id=T1,
                card_id=cls.card1,
                correction_event_id=c2_leg,
                expiry=EXPIRY,
                authorizer=cls.auth,
            )
        self._beat()

        # Now WITHOUT patch: confess N3_LEG correcting N2_LEG for [DEC_ONLY, DUAL_STOP].
        c3_leg = self._issue_and_fold_correction(
            cls.card1,
            cls.n0_approved_ev,
            cls.n2_leg,
            [DEC_ONLY, DUAL_STOP],
            "c3 healing legacy seeds=NULL chain",
        )
        cls.n3_leg = authorize_confession_send(
            self.conn,
            tenant_id=T1,
            card_id=cls.card1,
            correction_event_id=c3_leg,
            expiry=EXPIRY,
            authorizer=cls.auth,
        )
        self._beat()

        # ── 4a. Real folded 2-cycle of seeds=NULL notices: CYC_A <-> CYC_B ─
        with mock.patch.object(confession, "seal_assessment", side_effect=seal_without_seeds):
            snap_cyc_a = mint_correction_audience(
                self.conn,
                tenant_id=T1,
                card_id=cls.card1,
                corrected_notice_id=cls.n0,
                harmed_recipients=[MEM_ONLY],
            )
        cls.cyc_a = compose_and_approve_confession(
            self.conn,
            tenant_id=T1,
            card_id=cls.card1,
            confession_snapshot_id=snap_cyc_a,
            approver_ref=loop.SEAT,
            reason="cycle seed A",
            authorizer=cls.auth,
            expiry=EXPIRY,
            correction_event_id=None,
        )
        c_b_to_a = self._issue_and_fold_correction(
            cls.card1, cls.n0_approved_ev, cls.cyc_a, [MEM_ONLY], "cycle B -> A"
        )
        with mock.patch.object(confession, "seal_assessment", side_effect=seal_without_seeds):
            cls.cyc_b = authorize_confession_send(
                self.conn,
                tenant_id=T1,
                card_id=cls.card1,
                correction_event_id=c_b_to_a,
                expiry=EXPIRY,
                authorizer=cls.auth,
            )
        c_a_to_b = self._issue_and_fold_correction(
            cls.card1, cls.n0_approved_ev, cls.cyc_b, [MEM_ONLY], "cycle A -> B"
        )
        self._sql(
            "UPDATE spine.notices SET correction_event_id = %s "
            "WHERE tenant_id = %s AND notice_id = %s",
            (c_a_to_b, T1, cls.cyc_a),
        )

        # ── 4b. Cross-tenant lineage pointer injection ─────────────────────
        self._sql(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'c2646-other', 'Other Fictional College', true)",
            (T2,),
        )
        t2_card = "00000000-0000-4000-8000-00000000c202"
        t2_snap = "00000000-0000-4000-8000-000000005202"
        t2_appr = "00000000-0000-4000-8000-00000000a202"
        t2_notice = "00000000-0000-4000-8000-00000000f202"
        self._sql("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        self._sql(
            "INSERT INTO spine.cards (tenant_id, card_id, base, resolve, protect) "
            "VALUES (%s, %s, 'active', 'in_progress', 'guiding')",
            (T2, t2_card),
        )
        self._sql(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "VALUES (%s, %s, 0)",
            (T2, t2_card),
        )
        self._sql(
            "INSERT INTO spine.impact_snapshots (tenant_id, snapshot_id, card_id, "
            "criteria_version, graph_release_ref, memberships_digest, "
            "threshold_versions, recipient_count, inclusion_traces, "
            "harm_correction, seeds) "
            "SELECT %s, %s, %s, s.criteria_version, s.graph_release_ref, "
            "s.memberships_digest, s.threshold_versions, s.recipient_count, "
            "s.inclusion_traces, false, ARRAY[%s]::text[] "
            "FROM spine.impact_snapshots s WHERE s.tenant_id = %s AND s.card_id = %s "
            "AND NOT s.harm_correction LIMIT 1",
            (T2, t2_snap, t2_card, HALL, T1, cls.card1),
        )
        self._sql(
            "INSERT INTO spine.approvals (tenant_id, approval_id, card_id, "
            "approver_ref, reason, rendering_hash, artifact) "
            "VALUES (%s, %s, %s, %s, 'other campus notice', %s, %s::jsonb)",
            (
                T2,
                t2_appr,
                t2_card,
                loop.SEAT,
                b"\x01" * 32,
                json.dumps({"snapshot_id": t2_snap}),
            ),
        )
        self._sql(
            "INSERT INTO spine.notices (tenant_id, notice_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, urgency, safety_adjacent, harm_correction) "
            "VALUES (%s, %s, %s, 0, 'approved', %s, %s, 'urgent', true, false)",
            (T2, t2_notice, t2_card, loop.SEAT, t2_appr),
        )
        self._sql("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        # Stage and fold a correction.issued event in T1 pointing at T2's notice.
        self._sql(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
            "VALUES (%s, %s, 'correction.issued', %s::jsonb)",
            (
                T1,
                cls.card1,
                json.dumps(
                    {
                        "corrects_event_id": cls.n0_approved_ev,
                        "corrects_notice_id": t2_notice,
                        "reason": "cross-tenant pointer injection witness",
                        "harmed_recipients": [DEC_ONLY],
                        "_actor": {"type": "human", "ref": loop.SEAT},
                    }
                ),
            ),
        )
        self._beat()
        [(c_cross,)] = self._sql(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s "
            "  AND literal = 'correction.issued' "
            "  AND payload->>'corrects_notice_id' = %s "
            "ORDER BY seq DESC LIMIT 1",
            (T1, cls.card1, t2_notice),
        )
        with mock.patch.object(confession, "seal_assessment", side_effect=seal_without_seeds):
            snap_cross = mint_correction_audience(
                self.conn,
                tenant_id=T1,
                card_id=cls.card1,
                corrected_notice_id=cls.n0,
                harmed_recipients=[MEM_ONLY],
            )
        cls.cross_notice = compose_and_approve_confession(
            self.conn,
            tenant_id=T1,
            card_id=cls.card1,
            confession_snapshot_id=snap_cross,
            approver_ref=loop.SEAT,
            reason="cross-tenant legacy confession",
            authorizer=cls.auth,
            expiry=EXPIRY,
            correction_event_id=c_cross,
        )

    def test_multi_hop_confession_chain_preserves_seeds_decl_only_high_need_and_arm3_paging(
        self,
    ):
        """N0 -> N1 -> N2 -> N3 carries seeds=[HALL] on every confession snapshot,
        resolves declaration-only DEC_ONLY (#1107), preserves DUAL_STOP's
        high_need=True (#560), and triggers Arm-3 paging on N2."""
        for label, notice_id in (("N1", self.n1), ("N2", self.n2), ("N3", self.n3)):
            with self.subTest(hop=label):
                _snap, harm_corr, seeds = self._snapshot_meta(notice_id)
                self.assertTrue(harm_corr)
                self.assertEqual(seeds, [HALL])
                traces = self._traces_by_member(notice_id)
                self.assertEqual(sorted(traces), sorted([DEC_ONLY, DUAL_STOP]))
                self.assertTrue(traces[DEC_ONLY]["declared"])
                self.assertTrue(traces[DEC_ONLY]["high_need"])
                self.assertEqual(traces[DEC_ONLY]["edge_types"], ["contains"])
                self.assertTrue(traces[DUAL_STOP]["declared"])
                self.assertTrue(traces[DUAL_STOP]["high_need"])
                self.assertEqual(traces[DUAL_STOP]["reason_count"], 2)

        # Arm-3 on-call paging on confession-of-confession N2 for DUAL_STOP.
        tasks_n2, pages_n2 = self._tasks_and_pages(self.n2, DUAL_STOP)
        self.assertEqual([(r, hn) for _, r, hn in tasks_n2], [("endpoint_suppressed", True)])
        self.assertEqual(len(pages_n2), 1)
        self.assertEqual(pages_n2[0][1], ONCALL)

    def test_reopened_for_correction_confession_of_confession_does_not_deadlock(self):
        """On a reopened_for_correction card, N0 -> N1 -> N2 resolves decl-only
        DEC_ONLY instead of deadlocking forever."""
        for label, notice_id in (("reopen_N1", self.reopen_n1), ("reopen_N2", self.reopen_n2)):
            with self.subTest(hop=label):
                _snap, harm_corr, seeds = self._snapshot_meta(notice_id)
                self.assertTrue(harm_corr)
                self.assertEqual(seeds, [HALL])
                traces = self._traces_by_member(notice_id)
                self.assertEqual(sorted(traces), [DEC_ONLY])
                self.assertTrue(traces[DEC_ONLY]["declared"])
                self.assertTrue(traces[DEC_ONLY]["high_need"])

    def test_legacy_two_hop_seeds_null_chain_walks_to_origin_and_heals_snapshot(self):
        """Legacy N1_LEG(NULL) <- N2_LEG(NULL): N3_LEG walks back to N0, resolves
        DEC_ONLY, preserves DUAL_STOP high_need=True + Arm-3 page, and seals
        seeds=[HALL] onto N3_LEG."""
        self.assertIsNone(self._snapshot_meta(self.n1_leg)[2])
        self.assertIsNone(self._snapshot_meta(self.n2_leg)[2])

        _snap, harm_corr, seeds = self._snapshot_meta(self.n3_leg)
        self.assertTrue(harm_corr)
        self.assertEqual(seeds, [HALL])
        traces = self._traces_by_member(self.n3_leg)
        self.assertEqual(sorted(traces), sorted([DEC_ONLY, DUAL_STOP]))
        self.assertTrue(traces[DEC_ONLY]["declared"])
        self.assertTrue(traces[DEC_ONLY]["high_need"])
        self.assertTrue(traces[DUAL_STOP]["declared"])
        self.assertTrue(traces[DUAL_STOP]["high_need"])
        self.assertEqual(traces[DUAL_STOP]["reason_count"], 2)

        tasks_leg, pages_leg = self._tasks_and_pages(self.n3_leg, DUAL_STOP)
        self.assertEqual([(r, hn) for _, r, hn in tasks_leg], [("endpoint_suppressed", True)])
        self.assertEqual(len(pages_leg), 1)
        self.assertEqual(pages_leg[0][1], ONCALL)

    def test_folded_cycle_terminates_safely_without_infinite_loop(self):
        """A real folded 2-cycle of seeds=NULL notices terminates immediately."""
        self._sql("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        with self.assertRaises(ValueError):
            mint_correction_audience(
                self.conn,
                tenant_id=T1,
                card_id=self.card1,
                corrected_notice_id=self.cyc_a,
                harmed_recipients=[DEC_ONLY],
            )
        snap_id = mint_correction_audience(
            self.conn,
            tenant_id=T1,
            card_id=self.card1,
            corrected_notice_id=self.cyc_a,
            harmed_recipients=[MEM_ONLY],
        )
        [(seeds,)] = self._sql(
            "SELECT seeds FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND snapshot_id = %s",
            (T1, snap_id),
        )
        self.assertIsNone(seeds)

    def test_cross_tenant_lineage_pointer_never_reads_other_tenant_seeds(self):
        """A legacy seeds=NULL confession in T1 pointing at T2's notice never
        reads T2's seeds."""
        self._sql("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        with self.assertRaises(ValueError):
            mint_correction_audience(
                self.conn,
                tenant_id=T1,
                card_id=self.card1,
                corrected_notice_id=self.cross_notice,
                harmed_recipients=[DEC_ONLY],
            )
        snap_id = mint_correction_audience(
            self.conn,
            tenant_id=T1,
            card_id=self.card1,
            corrected_notice_id=self.cross_notice,
            harmed_recipients=[MEM_ONLY],
        )
        [(seeds,)] = self._sql(
            "SELECT seeds FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND snapshot_id = %s",
            (T1, snap_id),
        )
        self.assertIsNone(seeds)


if __name__ == "__main__":
    unittest.main()
