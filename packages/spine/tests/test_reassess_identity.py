"""Approved-person identity, through real fictional assessment ceremonies.

Ordinary cases use actual graph, membership/declaration, seal, draft, approval
and reassessment producers. Malformed-reference cases explicitly enter at the
lower sealer boundary with an in-memory Audience; they are not normal graph
acquisition. No immutable row is rewritten. A wire control authorizes only the
fictional boundary; no provider is called. Incumbent Q-19 tests are unchanged.
"""
import json
import unittest
from dataclasses import replace
from datetime import timedelta
from uuid import uuid4

from packages.spine.criteria.people import dedupe, seal_assessment
from packages.spine.notify import reassess as product
from packages.spine.notify.compose import record_approval
from packages.spine.notify.dispatch import (
    EpochStale, claim_for_send, current_epoch, proceed_to_wire)
from packages.spine.notify.draft import (
    CRITERIA_VERSION, NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS,
    _assess, assess_and_draft)
from packages.spine.tests import db_util, test_reassess as fixture
from packages.spine.tests._approver_seed import seed_approver

T1, NOW, RELEASE = fixture.T1, fixture.NOW, fixture.RELEASE


class ReassessIdentity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        fixture.Reassess.setUpClass.__func__(cls)
        seed_approver(cls.conn, T1, "ops-lead")
        cls.addClassCleanup(cls.conn.close)
        cls.serial = 0

    def _member(self, space, ref, source="sis.housing"):
        return str(self.conn.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
            "relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s,%s,%s,'residence',%s,%s,%s,%s) RETURNING membership_id",
            (T1, ref, space, NOW-timedelta(days=30), source,
             NOW-timedelta(hours=1), NOW)).fetchone()[0])

    def _declare(self, space, ref):
        return str(self.conn.execute(
            "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
            "target_ref, target_kind, relation, placed_at) "
            "VALUES (%s,%s,%s,'space','I depend on this space',%s) RETURNING dep_id",
            (T1, ref, space, NOW-timedelta(days=5))).fetchone()[0])

    def _make(self, refs=("member-a", "member-b", "member-c"), *,
              declarations=False, approve=True):
        type(self).serial += 1
        space = f"space-identity-{self.serial}"
        self.conn.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space','Identity Hall',"
            "'asserted_fact',%s)",
            (T1, RELEASE, self.ontology, space, json.dumps({"source_document": "plan.pdf"})))
        card = str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id,base) VALUES (%s,'triaged') "
            "RETURNING card_id", (T1,)).fetchone()[0])
        insert = self._declare if declarations else self._member
        ids = {ref: insert(space, ref) for ref in refs}
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                  entities=[space], owner_ref="ops-lead", now=NOW)
        case = dict(card=card, space=space, notice=drafted["notice_id"], ids=ids)
        if approve:
            self._approve(case)
        return case

    def _approve(self, case):
        case["approval"] = record_approval(
            self.conn, tenant_id=T1, notice_id=case["notice"],
            approver_ref="ops-lead", reason="reviewed the fictional outage")
        case["artifact"] = self.conn.execute(
            "SELECT artifact FROM spine.approvals WHERE tenant_id=%s "
            "AND approval_id=%s", (T1, case["approval"])).fetchone()[0]
        case["snapshot"] = case["artifact"]["snapshot_id"]
        case["sealed"] = self._snapshot(case["snapshot"])

    def _snapshot(self, sid):
        return self.conn.execute(
            "SELECT recipient_count,inclusion_traces,memberships_digest "
            "FROM spine.impact_snapshots WHERE tenant_id=%s AND snapshot_id=%s",
            (T1, sid)).fetchone()

    def _supersede(self, case, ref):
        self.conn.execute("UPDATE spine.memberships SET superseded_at=%s "
                          "WHERE tenant_id=%s AND membership_id=%s",
                          (NOW, T1, case["ids"][ref]))

    def _reassess(self, case, **kwargs):
        return product.reassess_notice(
            self.conn, tenant_id=T1, card_id=case["card"],
            notice_id=case["notice"], entities=[case["space"]], now=NOW, **kwargs)

    def _sealed_people(self, sid):
        count, traces, _ = self._snapshot(sid)
        self.assertEqual(count, len(traces))
        people = set()
        for trace in traces:
            members = set()
            self.assertEqual(trace["reason_count"], len(trace["reason_refs"]))
            for ref in trace["reason_refs"]:
                rows = self.conn.execute(
                    "SELECT member_ref FROM spine.memberships "
                    "WHERE tenant_id=%s AND membership_id=%s UNION ALL "
                    "SELECT member_ref FROM spine.declared_dependencies "
                    "WHERE tenant_id=%s AND dep_id=%s", (T1, ref, T1, ref)).fetchall()
                self.assertEqual(len(rows), 1)
                members.add(rows[0][0])
            self.assertEqual(len(members), 1)
            people.update(members)
        self.assertEqual(count, len(people))
        return people

    def _assert_outcome(self, case, out, expected, classification="retouch"):
        self.assertEqual(set(out), {"classification", "snapshot_id",
                                   "recipient_count", "previous_count"})
        self.assertEqual(out["classification"], classification)
        self.assertEqual(out["recipient_count"], len(expected))
        self.assertEqual(out["previous_count"], case["sealed"][0])
        self.assertEqual(self._sealed_people(out["snapshot_id"]), set(expected))
        self.assertEqual(self._snapshot(case["snapshot"]), case["sealed"])
        self.assertEqual(self.conn.execute(
            "SELECT artifact FROM spine.approvals WHERE tenant_id=%s AND approval_id=%s",
            (T1, case["approval"])).fetchone()[0], case["artifact"])
        state, approval = self.conn.execute(
            "SELECT state,approval_id::text FROM spine.notices "
            "WHERE tenant_id=%s AND notice_id=%s", (T1, case["notice"])).fetchone()
        rows = self.conn.execute(
            "SELECT direction,ratified_by,delta FROM spine.impact_deltas "
            "WHERE tenant_id=%s AND card_id=%s", (T1, case["card"])).fetchall()
        if classification == "rides":
            self.assertEqual((state, approval), ("approved", str(case["approval"])))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][:2], ("addition", None))
            self.assertEqual(rows[0][2]["current"], len(expected))
        else:
            self.assertEqual((state, approval), ("pending_approval", None))
            self.assertEqual(rows, [])
        events = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal='impact.reassessed'", (T1, case["card"])).fetchall()
        self.assertEqual(len(events), 1)
        payload = events[0][0]
        self.assertEqual(payload["classification"], classification)
        self.assertEqual(payload["snapshot_id"], out["snapshot_id"])
        self.assertEqual(payload["recipient_count"], len(expected))
        self.assertTrue(all(ref not in json.dumps(payload) for ref in expected))

    def test_equal_count_swap_requires_a_new_approval(self):
        case = self._make()
        self._supersede(case, "member-c")
        self._member(case["space"], "member-d")
        out = self._reassess(case)
        self._assert_outcome(case, out, {"member-a", "member-b", "member-d"})

    def test_net_positive_swap_requires_a_new_approval(self):
        case = self._make()
        self._supersede(case, "member-c")
        for ref in ("member-d", "member-e"):
            self._member(case["space"], ref)
        self._assert_outcome(case, self._reassess(case),
                             {"member-a", "member-b", "member-d", "member-e"})

    def test_pure_removal_retouches_and_real_reapproval_reopens_wire_boundary(self):
        case = self._make()
        self._supersede(case, "member-c")
        out = self._reassess(case)
        self._assert_outcome(case, out, {"member-a", "member-b"})
        with self.assertRaises(EpochStale):
            current_epoch(self.conn, tenant_id=T1, notice_id=case["notice"])
        approval = record_approval(self.conn, tenant_id=T1, notice_id=case["notice"],
                                   approver_ref="ops-lead", reason="re-seen after removal")
        self.assertNotEqual(str(approval), str(case["approval"]))
        box = str(self.conn.execute(
            "INSERT INTO spine.outbox (tenant_id,side_effect_type,payload_ref) "
            "VALUES (%s,'notice.dispatch',%s) RETURNING outbox_id",
            (T1, json.dumps({"notice_id": case["notice"]}))).fetchone()[0])
        claim_for_send(self.conn, tenant_id=T1, outbox_id=box,
                       claimant="identity-worker", lease_seconds=60)
        epoch = proceed_to_wire(self.conn, tenant_id=T1, outbox_id=box,
                                claimant="identity-worker")
        self.assertEqual(epoch["approval"]["approval_id"], str(approval))
        self.assertEqual(epoch["approval"]["signed_snapshot_id"], out["snapshot_id"])

    def test_genuine_addition_rides_but_the_existing_send_fence_refuses(self):
        case = self._make()
        self._member(case["space"], "member-d")
        self._assert_outcome(case, self._reassess(case),
                             {"member-a", "member-b", "member-c", "member-d"}, "rides")
        box = str(self.conn.execute(
            "INSERT INTO spine.outbox (tenant_id,side_effect_type,payload_ref) "
            "VALUES (%s,'notice.dispatch',%s) RETURNING outbox_id",
            (T1, json.dumps({"notice_id": case["notice"]}))).fetchone()[0])
        claim_for_send(self.conn, tenant_id=T1, outbox_id=box,
                       claimant="identity-worker", lease_seconds=60)
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=box,
                            claimant="identity-worker")

    def test_same_person_new_reason_and_multiple_reasons_do_not_churn(self):
        case = self._make()
        self._supersede(case, "member-c")
        self._member(case["space"], "member-c", source="sis.registrar")
        self._member(case["space"], "member-a", source="sis.registrar")
        out = self._reassess(case)
        self._assert_outcome(case, out, {"member-a", "member-b", "member-c"}, "rides")
        self.assertIn(2, [t["reason_count"] for t in self._snapshot(out["snapshot_id"])[1]])

    def test_declaration_swap_recovers_the_revoked_approved_reference(self):
        case = self._make(declarations=True)
        self.conn.execute("UPDATE spine.declared_dependencies SET revoked_at=%s "
                          "WHERE tenant_id=%s AND dep_id=%s",
                          (NOW, T1, case["ids"]["member-c"]))
        self._declare(case["space"], "member-d")
        self._assert_outcome(case, self._reassess(case),
                             {"member-a", "member-b", "member-d"})

    def test_mixed_reasons_for_one_person_are_not_two_people(self):
        case = self._make(approve=False)
        self._declare(case["space"], "member-c")
        _assess(self.conn, tenant_id=T1, card_id=case["card"],
                entities=[case["space"]], now=NOW)
        self._approve(case)
        self.assertIn(2, [t["reason_count"] for t in case["sealed"][1]])
        self._supersede(case, "member-c")
        self._assert_outcome(case, self._reassess(case),
                             {"member-a", "member-b", "member-c"}, "rides")

    def test_known_empty_approval_keeps_the_existing_zero_baseline_band(self):
        # Lower producer ceremony: initial nonempty draft, then a real empty
        # assessment before its FIRST approval. assess_and_draft(0) drafts none.
        case = self._make(refs=("member-temporary",), approve=False)
        self._supersede(case, "member-temporary")
        empty = _assess(self.conn, tenant_id=T1, card_id=case["card"],
                        entities=[case["space"]], now=NOW)
        self.assertEqual(empty["recipient_count"], 0)
        self._approve(case)
        self.assertEqual(case["sealed"][:2], (0, []))
        for i in range(20):
            self._member(case["space"], f"member-new-{i}")
        self._assert_outcome(case, self._reassess(case),
                             {f"member-new-{i}" for i in range(20)}, "rides")

    def _malformed_reference_baseline(self):
        # Explicit malformed producer-input boundary. Real sealer/approval;
        # never pretend that the ordinary graph producer yielded this UUID.
        case = self._make(refs=("member-a",), approve=False)
        observed = _assess(self.conn, tenant_id=T1, card_id=case["card"],
                           entities=[case["space"]], now=NOW)["audience"]
        recipients = tuple(replace(r, membership_ref=str(uuid4()))
                           for r in observed.recipients)
        malformed = dedupe(replace(observed, recipients=recipients, people=None))
        seal_assessment(self.conn, audience=malformed, criteria_version=CRITERIA_VERSION,
                        registry_thresholds={"magnitude_seeds": NO_MAGNITUDE_SEEDS,
                                             "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING})
        self._approve(case)
        return case

    def test_unresolvable_approved_identity_refuses_without_a_success_fact(self):
        case = self._malformed_reference_baseline()
        before = self.conn.execute("SELECT count(*) FROM spine.impact_snapshots "
                                   "WHERE tenant_id=%s AND card_id=%s", (T1, case["card"])).fetchone()[0]
        with self.assertRaisesRegex(ValueError, "approved audience identity"):
            self._reassess(case)
        self.assertEqual(self.conn.execute(
            "SELECT state,approval_id::text FROM spine.notices WHERE tenant_id=%s "
            "AND notice_id=%s", (T1, case["notice"])).fetchone(),
            ("approved", str(case["approval"])))
        for relation, predicate in (("impact_deltas", ""),
                                     ("event_staging", " AND literal='impact.reassessed'")):
            self.assertEqual(self.conn.execute(
                f"SELECT count(*) FROM spine.{relation} WHERE tenant_id=%s AND card_id=%s"+predicate,
                (T1, case["card"])).fetchone()[0], 0)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.impact_snapshots "
                         "WHERE tenant_id=%s AND card_id=%s", (T1, case["card"])).fetchone()[0], before+1)

    def test_criteria_invalidation_precedes_even_unresolvable_identity(self):
        case = self._malformed_reference_baseline()
        self._supersede(case, "member-a")
        self._member(case["space"], "member-d")
        self._assert_outcome(case, self._reassess(case, criteria_version="criteria/identity-v2"),
                             {"member-d"}, "invalidated")

    def test_another_cards_approval_is_not_this_notices_baseline(self):
        import psycopg
        signed, other = self._make(), self._make()
        # The immutable-content guard forbids replacing an existing signature.
        # Keep that measured protection; never disable it to forge the fixture.
        with self.assertRaises(psycopg.errors.RaiseException):
            self.conn.execute("UPDATE spine.notices SET approval_id=%s WHERE "
                              "tenant_id=%s AND notice_id=%s",
                              (other["approval"], T1, signed["notice"]))
        # Malformed association at the mutable draft boundary, using an actual
        # other-card approval. This SQL fixture is not a normal approval act.
        case = self._make(approve=False)
        self.conn.execute("UPDATE spine.notices SET state='approved', approval_id=%s "
                          "WHERE tenant_id=%s AND notice_id=%s",
                          (other["approval"], T1, case["notice"]))
        before = self.conn.execute("SELECT count(*) FROM spine.impact_snapshots "
                                  "WHERE tenant_id=%s AND card_id=%s", (T1, case["card"])).fetchone()[0]
        with self.assertRaisesRegex(ValueError, "approved baseline binding"):
            self._reassess(case)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.impact_snapshots "
                         "WHERE tenant_id=%s AND card_id=%s", (T1, case["card"])).fetchone()[0], before)
        self.assertEqual(self.conn.execute("SELECT state,approval_id::text FROM spine.notices "
                         "WHERE tenant_id=%s AND notice_id=%s", (T1, case["notice"])).fetchone(),
                         ("approved", str(other["approval"])))


class IdentityEvidenceBoundary(unittest.TestCase):
    """Pure malformed-input contracts; explicit rows, not organic acquisition.

    The row fixture keeps duplicate source rows. Real SQL tenant/card behavior
    is exercised separately above; this fixture does not prove database RLS.
    """
    A = "00000000-0000-4000-8000-000000001001"
    B = "00000000-0000-4000-8000-000000001002"

    class Rows:
        def __init__(self, rows, tenant=T1):
            self.rows = rows
            self.tenant = tenant
            self.queries = []
            self._one = None

        def execute(self, query, params=None):
            if query == "SELECT spine.current_tenant()":
                self._one = (self.tenant,)
                return
            self.queries.append((query, params))

        def fetchone(self):
            return self._one

        def fetchall(self):
            return self.rows

    def _trace(self, *refs):
        return {"reason_refs": list(refs), "reason_count": len(refs)}

    def test_ambiguous_missing_and_inconsistent_history_cannot_be_a_known_set(self):
        good = self._trace(self.A)
        cases = [
            (None, 1, [(self.A, "member-a")]),
            ([], 1, []),
            ([good], True, [(self.A, "member-a")]),
            ([good], -1, [(self.A, "member-a")]),
            ([{}], 1, []),
            ([self._trace()], 1, []),
            ([self._trace("not-a-uuid")], 1, []),
            ([{"reason_refs": [self.A], "reason_count": True}], 1, []),
            ([{"reason_refs": [self.A], "reason_count": 2}], 1, []),
            ([good], 1, []),  # missing or foreign-only reference
            ([good], 1, [(self.A, "member-a"), (self.A, "member-a")]),
            ([good], 1, [(self.A, "member-a"), (self.A, "member-b")]),
            ([self._trace(self.A, self.B)], 1,
             [(self.A, "member-a"), (self.B, "member-b")]),
            ([good, self._trace(self.B)], 2,
             [(self.A, "member-a"), (self.B, "member-a")]),
            ([good], 1, [(self.A, "")]),
        ]
        for idx, (traces, count, rows) in enumerate(cases):
            with self.subTest(case=idx), self.assertRaisesRegex(
                    ValueError, "approved audience identity"):
                product._approved_people(self.Rows(rows), tenant_id=T1,
                                         traces=traces, count=count)

    def test_known_empty_repeated_reasons_and_exact_case_keep_their_meanings(self):
        empty = self.Rows([])
        self.assertEqual(product._approved_people(empty, tenant_id=T1, traces=[], count=0), set())
        self.assertEqual(empty.queries, [])
        rows = self.Rows([(self.A, "Member-a"), (self.B, "Member-a")])
        self.assertEqual(product._approved_people(
            rows, tenant_id=T1, traces=[self._trace(self.A, self.A, self.B)], count=1),
            {"Member-a"})
        self.assertEqual(product._approved_people(
            self.Rows([(self.A, "Member-a"), (self.B, "member-a")]), tenant_id=T1,
            traces=[self._trace(self.A), self._trace(self.B)], count=2),
            {"Member-a", "member-a"})

    def test_candidate_unknown_duplicates_and_wrong_counts_refuse(self):
        from types import SimpleNamespace
        person = lambda ref: SimpleNamespace(member_ref=ref)
        for people, count in ((None, 0), ((person("a"),), True),
                              ((person("a"),), 2), ((person("a"), person("a")), 2),
                              ((person(""),), 1), ((person(1),), 1)):
            with self.subTest(count=count, people=people), self.assertRaisesRegex(
                    ValueError, "candidate audience identity"):
                product._candidate_people({"audience": SimpleNamespace(people=people),
                                           "recipient_count": count})
        self.assertEqual(product._candidate_people(
            {"audience": SimpleNamespace(people=()), "recipient_count": 0}), set())
        self.assertEqual(product._candidate_people(
            {"audience": SimpleNamespace(people=(person("A"), person("a"))),
             "recipient_count": 2}), {"A", "a"})
