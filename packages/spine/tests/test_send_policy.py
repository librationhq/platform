"""Q-22's MECHANISM — the kill switch and the blast-radius cap become REAL.

The dispatch fence's `freeze_state` / `policy_cap` legs were honest
sentinels (`{"stored": False, ...}`) because no storage existed. The
founder ratified the ONE value that was his (E9.2's cap = 150, 2026-08-06)
and the mechanism is now stored and READ: `spine.send_policy` (GLOBAL —
platform policy rows: the cap, the global freeze; no tenant rows, no
person data) + `spine.tenant_send_freeze` (tenant-scoped, RLS'd). The
epoch carries the stored flags+versions (drift between claim and wire →
EpochStale), and `current_epoch` REFUSES OUTRIGHT while a freeze is live
or the signed audience exceeds the cap — at the claim AND at the wire,
because an epoch read that blessed a frozen world would be
presumed-vs-confirmed wearing a fence's clothes.

NOT BUILT (named): the E9.2 SECOND-approval ceremony for an over-cap
audience — refusing at the cap is the floor; the distinct re-approval
surface is unbuilt and the refusal names it. The kill-switch POLICY (who
throws it, when) stays the founder's — this is storage + honest reads.
"""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from unittest import mock  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale, claim_for_send, current_epoch, proceed_to_wire)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "send-policy-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class SendPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # 0083: the gravest switch refuses an ANONYMOUS flip, and
            # the freeze legs below are thrown by bare SQL — so the
            # fixture names itself, once, for the whole session.
            cur.execute("SELECT set_config('app.freeze_actor','test-"
                        "fixture',false), set_config('app.freeze_reason',"
                        "'fixture: the freeze legs under witness',false)")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (Q-22)',"
                "'2026-08-06','the send-policy campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"q22"}'))
            for sfx in ("small", "big", "frz", "gfrz", "bnd", "flp", "leg"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-q22-{sfx}",
                     f"Policy Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def setUp(self):
        # freezes OFF between tests (flags are mutable operational state,
        # not sealed history — unlike memberships, they may be updated).
        # BOTH legs carry their own state test, because 0083 REFUSES BY
        # NAME a write that puts a switch where it already is: seating a
        # world is asking, not asserting.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = "
                        "jsonb_set(value,'{frozen}','false'), "
                        "version = version + 1 "
                        "WHERE policy_key = 'global_send_freeze' "
                        "AND (value->>'frozen')::boolean")
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = false, "
                        "version = version + 1 WHERE tenant_id = %s "
                        "AND frozen", (T1,))

    def _claimed_notice(self, sfx, people):
        space = f"space-q22-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, f"q22-{sfx}-{i:03d}", space,
                     NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Policy Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        return drafted, outbox

    def _tenant_freeze(self, frozen):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen, "
                "reason) VALUES (%s,%s,'q22 witness') "
                "ON CONFLICT (tenant_id) DO UPDATE SET frozen = %s, "
                "version = spine.tenant_send_freeze.version + 1",
                (T1, frozen, frozen))

    def _global_freeze(self, frozen):
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = "
                "jsonb_set(value,'{frozen}',%s::jsonb), "
                "version = version + 1 "
                "WHERE policy_key = 'global_send_freeze'",
                (json.dumps(frozen),))

    def test_under_cap_unfrozen_PROCEEDS_and_the_cap_is_the_RATIFIED_150(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT value->>'cap', ratified_by FROM "
                        "spine.send_policy WHERE policy_key = "
                        "'blast_radius_cap'")
            cap, ratified_by = cur.fetchone()
        self.assertEqual(cap, "150", "the seated cap is not the ratified 150")
        self.assertIn("founder", ratified_by,
                      "the cap must carry the founder's ratification")
        drafted, outbox = self._claimed_notice("small", people=3)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-q22", lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                        claimant="w-q22")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id=%s",
                        (outbox,))
            self.assertEqual(cur.fetchone()[0], "executed")

    def test_a_TENANT_freeze_REFUSES_and_unfreeze_PROCEEDS_again(self):
        drafted, outbox = self._claimed_notice("frz", people=3)
        self._tenant_freeze(True)
        with self.assertRaises(EpochStale) as caught:
            current_epoch(self.conn, tenant_id=T1,
                          notice_id=drafted["notice_id"])
        self.assertIn("freeze", str(caught.exception).lower(),
                      "the refusal does not name the kill switch")
        # two-sided: lift it, and the wire opens.
        self._tenant_freeze(False)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-frz", lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                        claimant="w-frz")

    def test_a_GLOBAL_freeze_REFUSES_between_claim_and_wire(self):
        drafted, outbox = self._claimed_notice("gfrz", people=3)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-gfrz", lease_seconds=60)
        # the kill switch is thrown AFTER the claim — the wire must refuse.
        self._global_freeze(True)
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                            claimant="w-gfrz")

    def test_an_OVER_CAP_audience_is_REFUSED_naming_the_second_approval(self):
        drafted, outbox = self._claimed_notice("big", people=151)
        self.assertEqual(drafted["recipient_count"], 151)
        with self.assertRaises(EpochStale) as caught:
            claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                           claimant="w-big", lease_seconds=60)
        msg = str(caught.exception)
        self.assertIn("150", msg, "the refusal does not name the cap")
        self.assertIn("second", msg.lower(),
                      "the refusal does not name E9.2's second approval")

    # ── the door-cure witnesses (Q-22 door P0-1 / P0-2 / P2-2) ──

    def test_a_MISTYPED_switch_value_is_REFUSED_BY_THE_SCHEMA(self):
        """P0-1: `{"forzen": true}` — one typo throwing the switch at
        3am — read as UNFROZEN and the send flowed. 0068's CHECK makes
        the bad write impossible at the source; the reader's typed
        refusal is its belt-and-suspenders sibling."""
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.send_policy SET value = "
                            "'{\"forzen\": true}' WHERE policy_key = "
                            "'global_send_freeze'")

    def test_the_FENCE_ITSELF_refuses_a_throw_the_recompute_missed(self):
        """P0-2: the freeze legs are IN the fence's UPDATE WHERE, not
        only in the Python recompute — a throw landing in the
        recompute→UPDATE window was outrun (check-then-hope). The
        recompute is pinned here to the claim-time epoch (simulating the
        race's timing), the tenant switch is thrown, and the WHERE leg
        alone must refuse — and release the claim."""
        import packages.spine.notify.dispatch as dispatch_mod
        drafted, outbox = self._claimed_notice("leg", people=3)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-leg", lease_seconds=60)
        with self.conn.cursor() as cur:
            cur.execute("SELECT claimed_epoch FROM spine.outbox "
                        "WHERE outbox_id = %s", (outbox,))
            pinned = cur.fetchone()[0]
        self._tenant_freeze(True)
        with mock.patch.object(dispatch_mod, "current_epoch",
                               return_value=pinned):
            with self.assertRaises(EpochStale):
                proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                                claimant="w-leg")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id=%s",
                        (outbox,))
            self.assertEqual(cur.fetchone()[0], "pending",
                             "the refused claim was not released")

    def test_EXACTLY_150_proceeds_and_a_flip_flap_is_CAUGHT(self):
        """P2-2: the boundary is inclusive (exactly the ratified 150
        proceeds — the cap is 'more than 150 needs a second approval'),
        and a freeze thrown AND lifted between claim and wire — plain
        UPDATEs, no manual version bumps — is caught because 0068's
        trigger makes the version bump a SCHEMA property the canonical
        compare sees."""
        drafted, outbox = self._claimed_notice("bnd", people=150)
        self.assertEqual(drafted["recipient_count"], 150)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-bnd", lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                        claimant="w-bnd")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id=%s",
                        (outbox,))
            self.assertEqual(cur.fetchone()[0], "executed",
                             "exactly-at-cap must proceed on one approval")
        # the flip-flap, on a fresh notice: thrown and lifted mid-claim.
        drafted2, outbox2 = self._claimed_notice("flp", people=3)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox2,
                       claimant="w-flp", lease_seconds=60)
        self._tenant_freeze(True)
        self._tenant_freeze(False)     # lifted again — flags look identical
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox2,
                            claimant="w-flp")


if __name__ == "__main__":
    unittest.main()
