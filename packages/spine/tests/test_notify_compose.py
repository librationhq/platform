"""§5.6 composition + lock 2 — the canonical rendering artifact.

*"the hash of the evidence view as approved — which is a canonical
rendering artifact: the exact summary document the console displayed
(content, audience count and sample, criteria trace), stored with the
approval"*, shred-compatible per B-11 as *"a count + criteria trace +
a k-thresholded sample by person-reference … never inline names in one
hash-bound blob"*.
"""
import sys
import pathlib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import (  # noqa: E402
    K_THRESHOLD, compose_notice, record_approval, rendering_artifact)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "meridian-ridge-graph/v0"
APPROVER = "dean-rivera"


class Composition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card_with_snapshot(self, *, people=8):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (T1, card))
            traces = [{"reason_refs": [f"ref-{i}"], "reason_count": 1,
                       "high_need": i == 0, "under_doubt": False,
                       "stale": False, "declared": False,
                       "corroborated_by_one_reason": True,
                       "edge_types": ["contains"],
                       "member_ref": f"member-{i:02d}"}
                      for i in range(people)]
            import json
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces) "
                "VALUES (%s,%s,'criteria/v1',%s,%s,'{\"depth_bound\": 3}',"
                "%s,%s) RETURNING snapshot_id",
                (T1, card, RELEASE, bytes(range(32)), people,
                 json.dumps(traces)))
            return card, str(cur.fetchone()[0])

    # ── the artifact §5.6 names ──────────────────────────────────────
    def test_THE_ARTIFACT_HOLDS_NO_PERSON_INLINE_BEYOND_THE_SAMPLE(self):
        """B-11: *"never inline names in one hash-bound blob"* — the
        artifact is a COUNT, a criteria TRACE, and a k-thresholded
        sample BY PERSON-REFERENCE. §5.5's anti-locating guard extends
        here: no person may appear beside a place."""
        card, snapshot = self._card_with_snapshot()
        art = rendering_artifact(self.conn, tenant_id=T1,
                                 snapshot_id=snapshot)
        self.assertEqual(art["recipient_count"], 8)
        self.assertIn("criteria_trace", art)
        import json
        blob = json.dumps(art)
        self.assertNotIn("contains", blob.split('"criteria_trace"')[0],
                         "an edge type leaked outside the trace")
        for key in ("entity_ref", "entity_path", "member_ref"):
            self.assertNotIn(f'"{key}"', blob,
                             f"the artifact carries {key} inline — B-11 "
                             f"says refs and structure, never names")

    def test_THE_SAMPLE_IS_K_THRESHOLDED_AND_DETERMINISTIC(self):
        """GROUNDWORK §7d row 21 ratifies **k = 5**. The sample carries
        at most k references, and NONE at all below k — a sample of 3
        from an audience of 3 is the audience. And it is deterministic,
        because `rendering_hash` binds it."""
        self.assertEqual(K_THRESHOLD, 5, "k is ratified at 5 (§7d row 21)")
        card, big = self._card_with_snapshot(people=8)
        art = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=big)
        self.assertEqual(len(art["sample"]), K_THRESHOLD)
        # **ASSERT THE PROPERTY, NOT A PROXY.** The first version called
        # `rendering_artifact` twice and compared — and a sabotage
        # drawing the sample from a SET survived it, because set order
        # is stable within one process. Two agreeing calls prove nothing
        # about reproducibility across processes, which is what the
        # `rendering_hash` actually needs. The property is that the
        # sample is the SORTED refs, first k.
        self.assertEqual(art["sample"],
                         sorted(f"member-{i:02d}" for i in range(8))[:5],
                         "the sample is not the sorted first k — a hash "
                         "over it would not reproduce in another process")
        card2, small = self._card_with_snapshot(people=K_THRESHOLD - 1)
        thin = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=small)
        self.assertEqual(thin["sample"], [],
                         "an audience below k got a sample — which IS "
                         "the audience, not a k-thresholded view of it")
        self.assertEqual(thin["sample_suppressed"], "below_k")

    def test_A_NOTICE_CANNOT_BE_COMPOSED_AGAINST_ANOTHER_CARDS_AUDIENCE(self):
        """Composing across cards would seal an approval over people
        this card never assessed — the approver would be shown one
        card's evidence and bind another's audience."""
        card_a, snap_a = self._card_with_snapshot()
        card_b, snap_b = self._card_with_snapshot()
        with self.assertRaises(ValueError) as caught:
            compose_notice(self.conn, tenant_id=T1, card_id=card_a,
                           audience_idx=0, owner_ref="ops-lead",
                           snapshot_id=snap_b)
        self.assertIn("never assessed", str(caught.exception))

    def test_AN_APPROVAL_CARRIES_A_RECORDED_REASON(self):
        """§5.6: the approval row carries *"the recorded reason"*. A
        signature with nothing above it is the ceremony this whole
        invariant exists to prevent."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                snapshot_id=snapshot)
        for empty in ("", "   ", None):
            with self.assertRaises(ValueError) as caught:
                record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                approver_ref=APPROVER, reason=empty,
                                snapshot_id=snapshot)
            self.assertIn("RECORDED REASON", str(caught.exception))

    def test_A_NOTICE_IN_FLIGHT_CANNOT_BE_RE_APPROVED(self):
        """An approval is the act that MOVES a draft. Re-signing
        something already in flight would record a ceremony that did
        not happen — and would mint a second approval row for one
        notice, so which one the worker re-verifies becomes a race."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                snapshot_id=snapshot)
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=APPROVER, reason="the first signature",
                        snapshot_id=snapshot)
        with self.assertRaises(ValueError) as caught:
            record_approval(self.conn, tenant_id=T1, notice_id=notice,
                            approver_ref="someone-else",
                            reason="a second signature",
                            snapshot_id=snapshot)
        self.assertIn("did not happen", str(caught.exception))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "a second approval row exists for one notice")

    def test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT(self):
        """An unset session tenant makes RLS match nothing, so every
        read returns EMPTY — which a composing caller would read as "no
        audience" and a sealing one as "nothing to bind". The guard's
        OWN SENTENCE is asserted, not the word "tenant": in the token
        module a witness asserting the word was satisfied by RLS's own
        silent zero."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                snapshot_id=snapshot)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id','',false)")
        try:
            for call in (
                    lambda: rendering_artifact(self.conn, tenant_id=T1,
                                               snapshot_id=snapshot),
                    lambda: compose_notice(self.conn, tenant_id=T1,
                                           card_id=card, audience_idx=0,
                                           owner_ref="o",
                                           snapshot_id=snapshot),
                    lambda: record_approval(self.conn, tenant_id=T1,
                                            notice_id=notice,
                                            approver_ref=APPROVER,
                                            reason="r",
                                            snapshot_id=snapshot)):
                with self.assertRaises(Exception) as caught:
                    call()
                self.assertIn("row-level security matches nothing",
                              str(caught.exception),
                              "something refused, but not the tenancy "
                              "guard — the guard may be gone")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))

    # ── the binding, and F6's discharge ──────────────────────────────
    def test_COMPOSITION_BINDS_THE_SEALED_SNAPSHOT(self):
        """**F6's DISCHARGE.** `snapshot_commitment` had no caller and
        `approvals.snapshot_digest` was written by nothing, so the
        four-column composite existed and bound no approval. §5.6: the
        approval's hash includes the snapshot digest, *"from which the
        enumerated recipient set is byte-reproducible"*."""
        from packages.spine.notify.token import snapshot_commitment
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                snapshot_id=snapshot)
        approval = record_approval(
            self.conn, tenant_id=T1, notice_id=notice,
            approver_ref=APPROVER, reason="the floor below is affected",
            snapshot_id=snapshot)
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_digest, rendering_hash, "
                        "approver_ref FROM spine.approvals WHERE "
                        "approval_id = %s", (approval,))
            sealed, rendering, approver = cur.fetchone()
        self.assertEqual(
            bytes(sealed),
            snapshot_commitment(self.conn, tenant_id=T1,
                                snapshot_id=snapshot),
            "the approval does not bind the snapshot it was shown")
        self.assertEqual(len(bytes(rendering)), 32)
        self.assertEqual(approver, APPROVER)

    def test_THE_NOTICE_CANNOT_FLY_WITHOUT_ITS_APPROVAL(self):
        """**LOCK 2, the SCHEMA lock.** `0004`'s `approval_before_flight`
        CHECK: `state NOT IN ('approved','dispatching','notice_active')
        OR approval_id IS NOT NULL`. Composition drafts; only an
        approval may move it."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                snapshot_id=snapshot)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice,))
            state, approval_id = cur.fetchone()
        self.assertEqual(state, "draft")
        self.assertIsNone(approval_id)
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET state = 'approved' "
                            "WHERE notice_id = %s", (notice,))
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=APPROVER, reason="r",
                        snapshot_id=snapshot)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice,))
            state, approval_id = cur.fetchone()
        self.assertEqual(state, "approved")
        self.assertIsNotNone(approval_id)


if __name__ == "__main__":
    unittest.main()
