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

NOT BUILT (named): the second named approval (3_Engineering.md, section 7) for an over-cap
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
            # "gonly"/"gleg" seat the 2026-08-14 isolating witnesses for the
            # PLATFORM switch — its own campus, because a witness borrowing
            # another test's space is a witness whose subject is not its own.
            for sfx in ("small", "big", "frz", "gfrz", "bnd", "flp", "leg",
                        "gonly", "gleg"):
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
        self._age_prior_dispatches()

    def _age_prior_dispatches(self):
        # Gate 6 (#655) counts distinct single-signature recipients across a
        # rolling window. Independent tests in this class (and the flip-flap
        # leg after the 150-person boundary test) isolate their windows so
        # prior fixture sends age past the rolling window without weakening
        # any cap assertion.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.outbox "
                "SET claimed_at = now() - interval '48 hours', "
                "    created_at = now() - interval '48 hours', "
                "    payload_ref = payload_ref || jsonb_build_object("
                "        'dispatched_at', "
                "        to_char((now() - interval '48 hours') "
                "                AT TIME ZONE 'UTC', "
                "                'YYYY-MM-DD\"T\"HH24:MI:SS.US\"+00:00\"')) "
                "WHERE tenant_id = %s "
                "  AND state IN ('executed', 'acknowledged')",
                (T1,))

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
        """**WHAT THIS ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION
        SWEEP (kept, annotated, never weakened):** it measures that the
        claim→wire WINDOW is closed against a global throw — and that
        property is held by the fence's OWN SQL leg
        (`NOT COALESCE((SELECT … 'global_send_freeze'), true)`), not by
        `current_epoch`'s Python read. Deleting the Python leg's global
        half (`if gfreeze["frozen"] or tfrozen:` → `if tfrozen:`) left
        this test GREEN. The TENANT sibling above does not have this hole
        because it calls `current_epoch` DIRECTLY; the global one only
        ever went through `proceed_to_wire`. The isolating twin is
        `test_a_GLOBAL_freeze_REFUSES_AT_THE_RECOMPUTE_ITSELF` below.
        """
        drafted, outbox = self._claimed_notice("gfrz", people=3)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-gfrz", lease_seconds=60)
        # the kill switch is thrown AFTER the claim — the wire must refuse.
        self._global_freeze(True)
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                            claimant="w-gfrz")

    def test_a_GLOBAL_freeze_REFUSES_AT_THE_RECOMPUTE_ITSELF(self):
        """**THE ISOLATING TWIN OF THE SIBLING ABOVE, and the asymmetry it
        closes was a real hole.** `current_epoch` refuses outright on a
        live freeze *at the claim AND at the wire* — this module's own
        header says so — and the CLAIM half has no fence behind it: a
        throw that lands before any worker claims is caught by this
        Python read or by nothing at all.

        So this drives the read DIRECTLY, with the TENANT switch verifiably
        OPEN, so the ONLY defect in the world it builds is the GLOBAL
        switch: the refusal must name GLOBAL, not merely "a freeze". Then
        the claim itself is asserted to fail closed — the door a held
        outbox row never reaches.

        RED-first (2026-08-14): with the global half of
        `if gfreeze["frozen"] or tfrozen:` removed, `current_epoch`
        returns an epoch and both `assertRaises` blocks fail.
        """
        drafted, outbox = self._claimed_notice("gonly", people=3)
        # the tenant switch is OPEN and said so, not assumed: setUp only
        # lowers a raised one, and a witness that cannot see the sibling
        # switch cannot claim to isolate this one.
        with self.conn.cursor() as cur:
            cur.execute("SELECT COALESCE(frozen, false) FROM "
                        "spine.tenant_send_freeze WHERE tenant_id = %s",
                        (T1,))
            row = cur.fetchone()
        self.assertFalse(row and row[0],
                         "the campus switch is thrown — this witness would "
                         "pass on the TENANT leg and prove nothing about "
                         "the GLOBAL one")
        self._global_freeze(True)
        with self.assertRaises(
                EpochStale,
                msg="`current_epoch` returned an epoch while the PLATFORM "
                    "kill switch was live: the read that refuses at the "
                    "CLAIM — where no fence stands behind it — does not "
                    "see the global switch at all") as caught:
            current_epoch(self.conn, tenant_id=T1,
                          notice_id=drafted["notice_id"])
        self.assertIn("GLOBAL", str(caught.exception),
                      "the refusal did not name the GLOBAL switch — either "
                      "some other leg refused, or the read named the wrong "
                      "kill switch to the operator reading it")
        # and the CLAIM fails closed on the same read: this is the half no
        # fence stands behind, because no claim exists yet to fence.
        with self.assertRaises(
                EpochStale,
                msg="an outbox item was CLAIMED under a live GLOBAL freeze "
                    "— the claim path has no fence behind it, so this read "
                    "is the only thing between the platform kill switch and "
                    "a pinned authorization"):
            claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                           claimant="w-gonly", lease_seconds=60)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id=%s",
                        (outbox,))
            self.assertEqual(cur.fetchone()[0], "pending",
                             "the item was claimed under a live GLOBAL "
                             "freeze — the switch did not stop the claim")

    def test_an_OVER_CAP_audience_is_REFUSED_naming_the_second_approval(self):
        drafted, outbox = self._claimed_notice("big", people=151)
        self.assertEqual(drafted["recipient_count"], 151)
        with self.assertRaises(EpochStale) as caught:
            claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                           claimant="w-big", lease_seconds=60)
        msg = str(caught.exception)
        self.assertIn("150", msg, "the refusal does not name the cap")
        self.assertIn("second", msg.lower(),
                      "the refusal does not name the second approval (3_Engineering.md, section 7)")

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
        alone must refuse — and release the claim.

        **THIS TEST THROWS THE *TENANT* SWITCH, SO IT WITNESSES EXACTLY ONE
        OF THE FENCE'S TWO FREEZE LEGS** (noted 2026-08-14, kept as it
        stands). Deleting the fence's GLOBAL leg left it GREEN — the
        platform switch's own leg had no witness at all. Its twin is
        `test_the_FENCE_ITSELF_refuses_a_GLOBAL_throw_the_recompute_missed`
        below."""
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

    def test_the_FENCE_ITSELF_refuses_a_GLOBAL_throw_the_recompute_missed(
            self):
        """**THE PLATFORM SWITCH'S OWN FENCE LEG, which had no witness.**
        The fence carries TWO freeze legs in its UPDATE's WHERE — one per
        switch — and the sibling above throws only the campus one.
        Measured 2026-08-14: replacing the GLOBAL leg with `AND true`
        left the whole suite GREEN. The platform switch is the one an
        operator throws when something is wrong EVERYWHERE, and it is the
        one whose in-fence leg nothing was checking.

        Same shape as its twin, and the isolation is the same: the
        recompute is pinned to the claim-time epoch (so the Python read
        cannot be what refuses — it is the check-then-hope window,
        simulated), the CAMPUS switch is verifiably OPEN, and the only
        moved fact in the world is the platform switch. The WHERE leg
        alone must refuse, and the claim must fail CLOSED back to
        `pending`.

        RED-first (2026-08-14): with the fence's global leg replaced by
        `AND true`, the UPDATE matches and `proceed_to_wire` returns
        instead of raising.
        """
        import packages.spine.notify.dispatch as dispatch_mod
        drafted, outbox = self._claimed_notice("gleg", people=3)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-gleg", lease_seconds=60)
        with self.conn.cursor() as cur:
            cur.execute("SELECT claimed_epoch FROM spine.outbox "
                        "WHERE outbox_id = %s", (outbox,))
            pinned = cur.fetchone()[0]
            cur.execute("SELECT COALESCE(frozen,false) FROM "
                        "spine.tenant_send_freeze WHERE tenant_id = %s",
                        (T1,))
            row = cur.fetchone()
        self.assertFalse(row and row[0],
                         "the campus switch is thrown — this witness would "
                         "ride the TENANT leg and prove nothing about the "
                         "GLOBAL one")
        self._global_freeze(True)
        with mock.patch.object(dispatch_mod, "current_epoch",
                               return_value=pinned):
            with self.assertRaises(
                    EpochStale,
                    msg="the fence's UPDATE matched with the PLATFORM freeze "
                        "live: a throw landing in the recompute→UPDATE "
                        "window is outrun, which is the check-then-hope §5.7 "
                        "calls 'a race, not a lock'"):
                proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                                claimant="w-gleg")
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
        self._age_prior_dispatches()
        # the flip-flap, on a fresh notice: thrown and lifted mid-claim.
        drafted2, outbox2 = self._claimed_notice("flp", people=3)
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox2,
                       claimant="w-flp", lease_seconds=60)
        self._tenant_freeze(True)
        self._tenant_freeze(False)     # lifted again — flags look identical
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox2,
                            claimant="w-flp")

    def test_BOTH_SWITCHES_BUMP_THEIR_OWN_VERSION_ON_A_REAL_FLIP(self):
        """**FOUND UNWITNESSED BY THE .SQL SWEEP (C4-4, 2026-08-14).**
        `send_policy_bump` and `tenant_send_freeze_bump` (0068) are what
        make `version` mean anything: the fence PINS a claim-time epoch
        and refuses a claimant whose epoch is no longer current, so a
        switch that moves without moving its version is a stale epoch
        that still validates — the check-then-hope race the fence test
        above exists to close, reopened underneath it.

        MEASURED: with `WHEN (false)` on both triggers — the objects,
        their names and their `ENABLE ALWAYS` flags all intact, so no
        catalog-name check could tell — the FULL ORACLE returned GREEN.
        `test_freeze` asserts the version does NOT move on a REFUSED
        write; nothing asserted it DOES move on an accepted one, which is
        the half the fence actually reads.
        """
        def _v(sql, *a):
            with self.conn.cursor() as cur:
                cur.execute(sql, a)
                return cur.fetchone()[0]

        with self.conn.cursor() as cur:
            # 0083: the gravest switch is never anonymous — the named
            # human rides these GUCs, not a column.
            cur.execute("SELECT set_config('app.freeze_actor','dean-rivera',"
                        "false), set_config('app.freeze_reason',"
                        "'the .sql sweep version-bump witness', false)")
        before = _v("SELECT version FROM spine.send_policy "
                    "WHERE policy_key = 'global_send_freeze'")
        try:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.send_policy SET value = "
                            "'{\"frozen\": true}' WHERE policy_key = "
                            "'global_send_freeze'")
            after = _v("SELECT version FROM spine.send_policy "
                       "WHERE policy_key = 'global_send_freeze'")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.send_policy SET value = "
                            "'{\"frozen\": false}' WHERE policy_key = "
                            "'global_send_freeze'")
        self.assertEqual(
            after, before + 1,
            "spine.send_policy.version did not move on a real flip — the "
            "epoch a claimant pins is no longer a fact about the switch, "
            "so a claim taken before the freeze still validates after it")

        # The campus store may hold no row yet — a rowless campus SEATED
        # OPEN is refused by name (0083), so a missing row is seated by a
        # real first throw. `version` is never named in any statement
        # below: this module's own `_tenant_freeze` helper hand-bumps it,
        # which is precisely why nothing here noticed the trigger off.
        with self.conn.cursor() as cur:
            cur.execute("SELECT frozen, version FROM spine.tenant_send_freeze"
                        " WHERE tenant_id = %s", (T1,))
            row = cur.fetchone()
            if row is None:
                cur.execute(
                    "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
                    " reason) VALUES (%s, true, 'sweep bump seat')", (T1,))
                cur.execute("SELECT frozen, version FROM "
                            "spine.tenant_send_freeze WHERE tenant_id = %s",
                            (T1,))
                row = cur.fetchone()
        was, before_t = row[0], row[1]
        try:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenant_send_freeze SET frozen = %s"
                            " WHERE tenant_id = %s", (not was, T1))
            after_t = _v("SELECT version FROM spine.tenant_send_freeze "
                         "WHERE tenant_id = %s", T1)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenant_send_freeze SET frozen = %s"
                            " WHERE tenant_id = %s", (was, T1))
        self.assertEqual(
            after_t, before_t + 1,
            "spine.tenant_send_freeze.version did not move on a real flip")


if __name__ == "__main__":
    unittest.main()
