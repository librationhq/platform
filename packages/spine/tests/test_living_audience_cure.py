"""Independent RA1 cure controls; no runtime result is claimed by this source.

The original seven witnesses remain in their original module. Import it only
as a namespace; inherit only its non-TestCase _Campus helper. PS-102/103 own
the exercise bounds/populations. Required reds target reviewed builder 767a9d4:
false withdrawal departure, missed threshold upgrade, and silent legacy reuse.
New callback/API absence is separately classified, never a behavioral red.
"""
import concurrent.futures
import hashlib
import inspect
import json
import pickle
import string
import threading
import unittest
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.tests import test_living_audience as incumbent
from packages.spine.notify import living_audience, living_candidate
from packages.spine.escalation import resolve_stale_task

# Literal inventory is also extracted inertly into MANIFEST.json.
CASE_INVENTORY = (
    ("WithdrawalRace.test_post_B_withdrawal", ("four", "twenty"), "F1_BEHAVIORAL_RED"),
    ("InstitutionalDeparture.test_real_departures", ("four", "twenty"), "POSITIVE"),
    ("DecisionTransition.test_upgrade_and_handled_identity", ("sequence",), "F2_BEHAVIORAL_RED"),
    ("LegacyIdentity.test_equal_legacy_refuses", ("within", "open", "answered", "unknown"), "LEGACY_BEHAVIORAL_RED"),
    ("LegacyIdentity.test_changed_legacy_establishes", ("changed",), "POSITIVE"),
    ("CandidateInterface.test_v1_without_reader", ("none",), "POSITIVE"),
    ("CandidateInterface.test_v2_real_baseline", ("provided",), "NEW_API_QUALIFICATION"),
    ("CandidateInterface.test_noncallable_before_BEGIN", ("integer",), "NEW_API_QUALIFICATION"),
    ("CandidateInterface.test_bad_reader_is_sanitized", (
        "missing", "extra", "not_dict", "noncanonical_id", "wrong_id",
        "list", "unordered", "duplicate", "empty_name", "invisible_name",
        "outside_signed", "wrong_withdrawn", "raised", "database_exception"),
     "NEW_API_QUALIFICATION"),
    ("CandidateInterface.test_callback_cancellation_cleans", ("cancelled",), "NEW_API_QUALIFICATION"),
    ("CandidateInterface.test_completion_and_cleanup_quarantine", ("rollback_failure", "commit_ack_failure"), "NEW_API_QUALIFICATION"),
)
V1_KEYS = {
    "spec_version", "context", "signed_context", "consumed_inputs", "execution",
    "capture", "reached", "people", "observed_count", "warnings", "limits",
}
BASELINE_KEYS = {"approval_id", "signed_snapshot_id", "signed", "members", "withdrawn"}


class _Fixture(incumbent._Campus):
    """No TestCase/test methods here: each concrete class owns one existing DB."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(incumbent.db_util.stop_db)
        incumbent.db_util.start_db()
        incumbent._open_campus(cls)

    def _fresh(self, tag, n=4, declarations=("x",)):
        place = "space-cure-" + tag
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"fictional-plan.pdf\"}')",
                (incumbent.T1, incumbent.loop.RELEASE, self.ontology, place,
                 "Cure Hall " + tag))
        institutional = tuple("cure-" + tag + "-member-" + c
                              for c in string.ascii_lowercase[:n - len(declarations)])
        for ref in institutional:
            incumbent._member(self.conn, ref, place)
        declared = {}
        for letter in declarations:
            ref = "cure-" + tag + "-decl-" + letter
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, placed_at) "
                    "VALUES (%s,%s,%s,'space','depends on it',%s) RETURNING dep_id",
                    (incumbent.T1, ref, place,
                     incumbent.NOW - incumbent.timedelta(days=5)))
                declared[letter] = (ref, str(cur.fetchone()[0]))
        # Reuse the existing actual producer/approval/worker pattern, not a mirror.
        card, notice = incumbent.LivingAudienceEdges._own_notice(self, place)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.approval_id::text, a.artifact->>'snapshot_id', "
                "s.recipient_count, s.inclusion_traces FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id=n.tenant_id "
                "AND a.approval_id=n.approval_id "
                "JOIN spine.impact_snapshots s ON s.tenant_id=n.tenant_id "
                "AND s.snapshot_id=(a.artifact->>'snapshot_id')::uuid "
                "WHERE n.tenant_id=%s AND n.notice_id=%s",
                (incumbent.T1, notice))
            approval, snapshot, count, traces = cur.fetchone()
        self.assertEqual(count, n, "SETUP: signed fixture population differs")
        self.assertEqual(len(traces), n, "SETUP: signed trace belt differs")
        return dict(place=place, card=card, notice=notice, approval=approval,
                    snapshot=snapshot, institutional=institutional,
                    declared=declared, refs=set(institutional) |
                    {r for r, _ in declared.values()})

    def _connection(self):
        return incumbent.LivingAudienceEdges._connection(self)

    def _withdraw(self, f, letter, conn=None):
        connection = conn if conn is not None else self.conn
        ref, dep = f["declared"][letter]
        with connection.cursor() as cur:
            cur.execute(
                "UPDATE spine.declared_dependencies SET revoked_at=now() "
                "WHERE tenant_id=%s AND dep_id=%s AND member_ref=%s "
                "AND target_ref=%s AND revoked_at IS NULL",
                (incumbent.T1, dep, ref, f["place"]))
            self.assertEqual(cur.rowcount, 1, "SETUP: withdrawal did not affect one row")
        self.assertEqual(connection.info.transaction_status, TransactionStatus.IDLE,
                         "SETUP: withdrawal has not committed")
        # Confirm through the committed writer, outside the observer RR snapshot.
        with connection.cursor() as cur:
            cur.execute(
                "SELECT revoked_at IS NOT NULL FROM spine.declared_dependencies "
                "WHERE tenant_id=%s AND dep_id=%s", (incumbent.T1, dep))
            self.assertIs(cur.fetchone()[0], True, "SETUP: withdrawal not visible")

    def _add(self, f, letter):
        ref = "cure-new-" + letter + "-" + f["place"]
        incumbent._member(self.conn, ref, f["place"])
        f["refs"].add(ref)
        return ref

    def _observe(self, f, conn=None):
        out = living_audience.observe_standing_notices(
            self.conn if conn is None else conn, tenant_id=incumbent.T1,
            now=incumbent.NOW)
        self.assertEqual([e for e in out["errors"] if e["notice_id"] == f["notice"]],
                         [], "SETUP/PRODUCT ERROR: observer did not compare")
        return out

    def _clean(self, f, out):
        self.assertEqual([e for e in out["unobservable"]
                          if e["notice_id"] == f["notice"]], [],
                         "UNEXPECTED REFUSAL: not the required successful comparison")

    def _axis(self, f):
        with self.conn.cursor() as cur:
            cur.execute("SELECT stale_pending FROM spine.cards "
                        "WHERE tenant_id=%s AND card_id=%s",
                        (incumbent.T1, f["card"]))
            return cur.fetchone()[0]

    def _history(self, f):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, card_id::text, approval_id::text, audience_idx, "
                "harm_correction, living_delta_digest FROM spine.notices "
                "WHERE tenant_id=%s AND notice_id=%s", (incumbent.T1, f["notice"]))
            notice = cur.fetchone()
            cur.execute("SELECT count(*) FROM spine.impact_snapshots "
                        "WHERE tenant_id=%s AND card_id=%s", (incumbent.T1, f["card"]))
            snapshots = cur.fetchone()[0]
            cur.execute(
                "SELECT task_id::text, resolved_at, resolved_by, resolution_note "
                "FROM spine.escalation_tasks WHERE tenant_id=%s AND card_id=%s "
                "AND kind=%s ORDER BY opened_at,task_id",
                (incumbent.T1, f["card"], incumbent.PARK_KIND))
            answers = cur.fetchall()
        return dict(identity=notice[:5], digest=bytes(notice[5]) if notice[5] else None,
                    snapshots=snapshots, seals=self._seals(f["notice"]),
                    parks=self._parks(f["card"]), answers=answers, axis=self._axis(f))

    def _seal(self, f, count, classification, added, dropped, owed, observed):
        seals = self._seals(f["notice"])
        self.assertEqual(len(seals), count, "BEHAVIOR: wrong observation count")
        actor, payload = seals[-1]
        self.assertEqual(actor, incumbent.ACTOR[0])
        self.assertEqual(sorted(payload), incumbent.SEAL_KEYS)
        self.assertEqual(payload["notice_id"], f["notice"])
        self.assertEqual(payload["approval_id"], f["approval"])
        self.assertEqual(payload["classification"], classification)
        self.assertEqual(payload["delta"], {"added": added, "dropped": dropped})
        self.assertEqual(payload["approved_count"], owed)
        self.assertEqual(payload["observed_count"], observed)
        self.assertEqual(payload["cause"], incumbent._cause(added, dropped, owed))
        self._no_leak(f, payload)
        return payload

    def _no_leak(self, f, value):
        text = json.dumps(value)
        self.assertFalse(any(ref in text for ref in f["refs"]),
                         "BEHAVIOR: a fictional person escaped counts-only evidence")
        self.assertNotIn(f["place"], text, "BEHAVIOR: audience place escaped evidence")
        self.assertNotIn("living_delta_digest", text)

    def _real_baseline(self, f):
        with self.conn.cursor() as cur:
            living_audience.assert_session_tenant(cur, incumbent.T1)
            incumbent.people.assert_active_card(cur, incumbent.T1, f["card"])
            cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                        "WHERE tenant_id=%s AND card_id=%s AND snapshot_id=%s",
                        (incumbent.T1, f["card"], f["snapshot"]))
            return living_audience._signed_audience(
                cur, tenant_id=incumbent.T1, traces=cur.fetchone()[0])

    def _preserved_identity(self, f, before):
        after = self._history(f)
        self.assertEqual(after["identity"], before["identity"],
                         "BEHAVIOR: observer applied a notice/approval change")
        self.assertEqual(after["snapshots"], before["snapshots"],
                         "BEHAVIOR: observer sealed another assessment")
        return after

    def _has_bit(self):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT data_type,is_nullable FROM information_schema.columns "
                "WHERE table_schema='spine' AND table_name='notices' "
                "AND column_name='living_delta_parked'")
            rows = cur.fetchall()
        self.assertIn(rows, ([], [("boolean", "YES")]),
                      "SETUP: unreviewed handled-state schema")
        return bool(rows)

    def _bit(self, f):
        with self.conn.cursor() as cur:
            cur.execute("SELECT living_delta_parked FROM spine.notices "
                        "WHERE tenant_id=%s AND notice_id=%s",
                        (incumbent.T1, f["notice"]))
            return cur.fetchone()[0]

    def _legacy(self, f, added, dropped=(), unknown=False):
        # Fixture-vintage definition only; never replaces production computation.
        digest = hashlib.sha256(json.dumps(
            [f["approval"], sorted(added), sorted(dropped)],
            separators=(",", ":")).encode()).digest()
        if unknown:
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET living_delta_digest=%s "
                            "WHERE tenant_id=%s AND notice_id=%s",
                            (digest, incumbent.T1, f["notice"]))
                self.assertEqual(cur.rowcount, 1, "SETUP: legacy metadata row missing")
        else:
            self.assertTrue(self._history(f)["digest"] == digest,
                            "SETUP: real observation is not this legacy identity")
        present = self._has_bit()
        if present:
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET living_delta_parked=NULL "
                            "WHERE tenant_id=%s AND notice_id=%s",
                            (incumbent.T1, f["notice"]))
                self.assertEqual(cur.rowcount, 1, "SETUP: legacy bit row missing")
        self.assertEqual(self.conn.info.transaction_status, TransactionStatus.IDLE)
        return present

    def _resolve(self, f, task):
        resolve_stale_task(self.conn, tenant_id=incumbent.T1, task_id=task,
                           actor_ref=incumbent.loop.SEAT,
                           reason="checked the fictional housing feed")
        rows = self._history(f)["answers"]
        target = [r for r in rows if r[0] == task]
        self.assertEqual(len(target), 1, "SETUP: answer row missing")
        self.assertIsNotNone(target[0][1])
        self.assertEqual(target[0][2], incumbent.loop.SEAT)
        self.assertEqual(target[0][3], "checked the fictional housing feed")


class WithdrawalRace(_Fixture, unittest.TestCase):
    def test_post_B_withdrawal(self):
        for tag, n in (("four", 4), ("twenty", 20)):
            with self.subTest(case=tag):
                f = self._fresh("race-" + tag, n)
                before = self._history(f)
                writer = self._connection()
                real = living_audience._signed_audience
                seen = []
                dep = f["declared"]["x"][1]

                def after_B(cur, **kwargs):
                    answer = real(cur, **kwargs)
                    refs = {r for t in kwargs["traces"] for r in t.get("reason_refs", ())}
                    if kwargs["tenant_id"] == incumbent.T1 and dep in refs and not seen:
                        self.assertTrue(f["declared"]["x"][0] in answer[1],
                                        "SETUP: X was not live in the real B read")
                        self._withdraw(f, "x", writer)
                        seen.append(True)
                    return answer

                with mock.patch.object(living_audience, "_signed_audience", after_B):
                    out = self._observe(f)
                self.assertEqual(seen, [True], "SETUP: target post-B commit not reached")
                self._clean(f, out)
                self.assertEqual(self._seals(f["notice"]), [],
                                 "F1 BEHAVIOR: withdrawal manufactured departure")
                self.assertEqual(self._parks(f["card"]), [],
                                 "F1 BEHAVIOR: withdrawal manufactured a park")
                self.assertEqual(self._axis(f), before["axis"])
                self._preserved_identity(f, before)
                self.assertTrue(self._history(f) == before,
                                "F1 BEHAVIOR: post-B comparison changed durable history")
                out = self._observe(f)
                self._clean(f, out)
                self.assertEqual(self._seals(f["notice"]), [])
                self.assertEqual(self._parks(f["card"]), [])
                self.assertTrue(self._history(f) == before,
                                "F1 BEHAVIOR: coherent comparison changed durable history")
                self._no_leak(f, out)
                signed, members, withdrawn = self._real_baseline(f)
                x = f["declared"]["x"][0]
                self.assertEqual(len(signed), n)
                self.assertEqual(len(members), n - 1)
                self.assertTrue(x not in members and x in withdrawn)
                candidate = CandidateInterface._candidate(self, f)
                self.assertEqual(candidate["observed_count"], n - 1)
                self.assertFalse(any(p["member_ref"] == x for p in candidate["people"]))
                # The real committed revocation persists after the coherent retry.
                with self.conn.cursor() as cur:
                    cur.execute("SELECT revoked_at IS NOT NULL FROM "
                                "spine.declared_dependencies WHERE tenant_id=%s "
                                "AND dep_id=%s", (incumbent.T1, dep))
                    self.assertIs(cur.fetchone()[0], True)


class InstitutionalDeparture(_Fixture, unittest.TestCase):
    def test_real_departures(self):
        for tag, n, classification in (("four", 4, "parked"),
                                        ("twenty", 20, "within_guard")):
            with self.subTest(case=tag):
                f = self._fresh("institution-" + tag, n, declarations=())
                before = self._history(f)
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.memberships SET superseded_at=now() "
                        "WHERE tenant_id=%s AND entity_ref=%s AND member_ref=%s "
                        "AND superseded_at IS NULL",
                        (incumbent.T1, f["place"], f["institutional"][0]))
                    self.assertEqual(cur.rowcount, 1, "SETUP: departure row missing")
                signed, members, withdrawn = self._real_baseline(f)
                self.assertEqual((len(signed), len(members), len(withdrawn)), (n, n, 0))
                out = self._observe(f)
                self._clean(f, out)
                seal = self._seal(f, 1, classification, 0, 1, n, n - 1)
                if classification == "parked":
                    self.assertIsNotNone(seal["task_id"])
                    self.assertEqual(self._parks(f["card"]), [(seal["task_id"], True)])
                    self.assertIs(self._axis(f), True)
                else:
                    self.assertIsNone(seal["task_id"])
                    self.assertEqual(self._parks(f["card"]), [])
                self._preserved_identity(f, before)
                stable = self._history(f)
                self._clean(f, self._observe(f))
                self.assertTrue(self._history(f) == stable,
                                "BEHAVIOR: repeated departure duplicated work")


class DecisionTransition(_Fixture, unittest.TestCase):
    def test_upgrade_and_handled_identity(self):
        f = self._fresh("transition", 20, ("x", "z", "v"))
        before = self._history(f)
        self._add(f, "y")
        self._clean(f, self._observe(f))
        first = self._seal(f, 1, "within_guard", 1, 0, 20, 21)
        self.assertIsNone(first["task_id"])
        self.assertEqual(self._parks(f["card"]), [])
        stable = self._history(f)
        self._clean(f, self._observe(f))
        self.assertTrue(self._history(f) == stable)
        self._withdraw(f, "x")
        barrier = threading.Barrier(2)
        passed = []
        guard = threading.Lock()
        real = living_audience.acquire_candidate

        def together(*args, **kwargs):
            result = real(*args, **kwargs)
            if (kwargs["tenant_id"], kwargs["notice_id"]) == (incumbent.T1, f["notice"]):
                barrier.wait(timeout=10)
                with guard:
                    passed.append(True)
            return result

        connections = [self._connection(), self._connection()]
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            with mock.patch.object(living_audience, "acquire_candidate", together):
                futures = [pool.submit(living_audience.observe_standing_notices,
                                       conn, tenant_id=incumbent.T1, now=incumbent.NOW)
                           for conn in connections]
                results = [future.result(timeout=30) for future in futures]
        self.assertEqual(len(passed), 2, "SETUP: both real target acquisitions not reached")
        for out in results:
            self.assertEqual(out["observed"], 1,
                             "SETUP: concurrent counter oracle is not isolated")
            # Either outcome of the record lock race: no error, or this observer
            # yielded the lock (LockNotAvailable) and recorded and parked nothing.
            self.assertIn(out["errors"], ([], [{"notice_id": f["notice"], "error": "LockNotAvailable"}]),
                          "SETUP/PRODUCT: failed concurrent record")
            if out["errors"]:
                self.assertEqual((out["recorded"], out["parked"]), (0, 0),
                                 "PRODUCT: a yielding observer wrote")
            if (len(results) == 2 and out is results[1]
                    and not any(o["recorded"] for o in results)):
                results.append(self._observe(f))  # both yielded: a later pass records it
            self._clean(f, out)
            self._no_leak(f, out)
        second = self._seal(f, 2, "parked", 1, 0, 19, 20)
        task = second["task_id"]
        self.assertIsNotNone(task, "F2 BEHAVIOR: threshold upgrade opened no task")
        self.assertEqual(sum(out["recorded"] for out in results), 1)
        self.assertEqual(sum(out["parked"] for out in results), 1)
        self.assertEqual(self._parks(f["card"]), [(task, True)])
        self.assertIs(self._axis(f), True)
        self._preserved_identity(f, before)
        stable = self._history(f)
        self._clean(f, self._observe(f))
        self.assertTrue(self._history(f) == stable)
        self._withdraw(f, "z")
        self._clean(f, self._observe(f))
        self.assertTrue(self._history(f) == stable,
                        "BEHAVIOR: raw count change reopened an open handled identity")
        self._resolve(f, task)
        self.assertIs(self._axis(f), False)
        answered = self._history(f)
        self._withdraw(f, "v")
        for _ in range(2):
            self._clean(f, self._observe(f))
            self.assertTrue(self._history(f) == answered,
                            "BEHAVIOR: count change reopened an answered identity")
        self._add(f, "distinct")
        self._clean(f, self._observe(f))
        third = self._seal(f, 3, "parked", 2, 0, 17, 19)
        self.assertIsNotNone(third["task_id"])
        self.assertNotEqual(third["task_id"], task)
        self.assertEqual(self._parks(f["card"]),
                         [(task, False), (third["task_id"], True)])
        if self._has_bit():
            self.assertIs(self._bit(f), True)
        wire = incumbent.loop.FakeWire()
        stable = self._history(f)
        beat = self._beat(wire=wire, understanding=False)
        self.assertEqual(beat["errors"], {}, "PRODUCT: real worker last-inch failed")
        self.assertEqual(wire.sent, [], "BEHAVIOR: observer introduced a send")
        self.assertTrue(self._history(f) == stable)


class LegacyIdentity(_Fixture, unittest.TestCase):
    def test_equal_legacy_refuses(self):
        for mode in ("within", "open", "answered", "unknown"):
            with self.subTest(case=mode):
                n = 4 if mode in ("open", "answered") else 20
                declarations = ("x",) if n == 4 else ("x", "z", "v")
                f = self._fresh("legacy-" + mode, n, declarations)
                y = self._add(f, "y")
                if mode != "unknown":
                    self._clean(f, self._observe(f))
                    classification = "parked" if n == 4 else "within_guard"
                    seal = self._seal(f, 1, classification, 1, 0, n, n + 1)
                    if mode == "answered":
                        self._resolve(f, seal["task_id"])
                else:
                    self.assertEqual(self._seals(f["notice"]), [])
                    self.assertEqual(self._parks(f["card"]), [])
                present = self._legacy(f, [y], unknown=mode == "unknown")
                before = self._history(f)
                out = self._observe(f)
                # Same oracle on old and new: never branch acceptance by schema.
                self.assertEqual(
                    [e for e in out["unobservable"] if e["notice_id"] == f["notice"]],
                    [{"notice_id": f["notice"], "code": "legacy_digest_state_unavailable"}],
                    "LEGACY BEHAVIOR: silent unchanged/inferred history is not truthful unknown")
                self.assertTrue(self._history(f) == before,
                                "BEHAVIOR: legacy refusal wrote or revised history")
                if present:
                    self.assertIsNone(self._bit(f))
                self._no_leak(f, out)

    def test_changed_legacy_establishes(self):
        f = self._fresh("legacy-changed", 20, ("x", "z", "v"))
        y = self._add(f, "y")
        self._clean(f, self._observe(f))
        self._seal(f, 1, "within_guard", 1, 0, 20, 21)
        present = self._legacy(f, [y])
        before = self._history(f)
        self._add(f, "distinct")
        self._clean(f, self._observe(f))
        seal = self._seal(f, 2, "parked", 2, 0, 20, 22)
        self.assertEqual(self._seals(f["notice"])[:1], before["seals"])
        self.assertEqual(self._parks(f["card"]), [(seal["task_id"], True)])
        self.assertTrue(self._history(f)["digest"] != before["digest"])
        if present:
            self.assertIs(self._bit(f), True)
        stable = self._history(f)
        self._clean(f, self._observe(f))
        self.assertTrue(self._history(f) == stable)


class CandidateInterface(_Fixture, unittest.TestCase):
    def _require_extension(self):
        self.assertIn("approved_baseline_reader",
                      inspect.signature(living_candidate.acquire_candidate).parameters,
                      "NEW_API_ABSENCE: separate qualification, not F1/F2 behavioral red")

    def _candidate(self, f, connection=None, **options):
        return living_candidate.acquire_candidate(
            self.conn if connection is None else connection, tenant_id=incumbent.T1, card_id=f["card"], notice_id=f["notice"],
            seeds=[f["place"]], window_start=incumbent.NOW - incumbent.draft.IMPACT_WINDOW[0],
            window_end=incumbent.NOW + incumbent.draft.IMPACT_WINDOW[1],
            evaluation_at=incumbent.NOW, depth_bound=incumbent.draft.DEPTH_BOUND,
            freshness_threshold=incumbent.draft.FRESHNESS_THRESHOLD, **options)

    def _defaults(self):
        return (self.conn.autocommit, self.conn.isolation_level,
                self.conn.read_only, self.conn.deferrable)

    def _ready(self, defaults):
        self.assertFalse(self.conn.closed, "BEHAVIOR: ordinary failure quarantined usable connection")
        self.assertEqual(self.conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._defaults(), defaults)

    def _reader(self, f, calls):
        def reader(cur, *, context):
            calls.append(True)
            self.assertEqual(cur.connection.info.transaction_status, TransactionStatus.INTRANS)
            cur.execute("SHOW transaction_isolation")
            self.assertEqual(cur.fetchone()[0], "repeatable read")
            cur.execute("SHOW transaction_read_only")
            self.assertEqual(cur.fetchone()[0], "on")
            self.assertEqual(context["approval_id"], f["approval"])
            self.assertEqual(context["signed_snapshot_id"], f["snapshot"])
            with self.assertRaises(TypeError):
                context["card_id"] = "not-mutable"
            cur.execute(
                "SELECT inclusion_traces FROM spine.impact_snapshots "
                "WHERE tenant_id=%s AND card_id=%s AND snapshot_id=%s",
                (incumbent.T1, f["card"], context["signed_snapshot_id"]))
            signed, members, withdrawn = living_audience._signed_audience(
                cur, tenant_id=incumbent.T1, traces=cur.fetchone()[0])
            return dict(approval_id=context["approval_id"],
                        signed_snapshot_id=context["signed_snapshot_id"],
                        signed=tuple(sorted(signed)), members=tuple(sorted(members)),
                        withdrawn=tuple(sorted(withdrawn)))
        return reader

    def test_v1_without_reader(self):
        f = self._fresh("interface-vone")
        defaults, before = self._defaults(), self._history(f)
        candidate = self._candidate(f)
        self.assertEqual(set(candidate), V1_KEYS)
        self.assertEqual(candidate["spec_version"], "living-candidate-observation-v1")
        self.assertEqual(candidate["limits"]["B"], "unprovided")
        self.assertNotIn("approved_baseline", candidate)
        self.assertEqual(candidate["capture"]["current_at_return"], "unknown")
        self._ready(defaults)
        self.assertTrue(self._history(f) == before)

    def test_v2_real_baseline(self):
        self._require_extension()
        f = self._fresh("interface-vtwo")
        defaults, before, calls = self._defaults(), self._history(f), []
        old = self._candidate(f)
        candidate = self._candidate(f, approved_baseline_reader=self._reader(f, calls))
        self.assertEqual(calls, [True])
        self.assertEqual(set(candidate), V1_KEYS | {"approved_baseline"})
        self.assertEqual(candidate["spec_version"], "living-candidate-observation-v2")
        self.assertEqual(candidate["limits"]["B"], "provided-approved-members-same-snapshot")
        for key in old["limits"]:
            if key != "B":
                self.assertEqual(candidate["limits"][key], old["limits"][key])
        self.assertEqual(candidate["capture"]["current_at_return"], "unknown")
        baseline = candidate["approved_baseline"]
        self.assertEqual(set(baseline), BASELINE_KEYS)
        self.assertEqual(baseline["approval_id"], f["approval"])
        self.assertEqual(baseline["signed_snapshot_id"], f["snapshot"])
        self.assertTrue(set(baseline["signed"]) == f["refs"])
        self.assertTrue(set(baseline["members"]) == f["refs"])
        self.assertEqual(len(baseline["withdrawn"]), 0)
        for obj in (candidate, baseline, baseline["members"]):
            self.assertFalse(any(ref in repr(obj) or ref in str(obj) for ref in f["refs"]))
            with self.assertRaises(TypeError):
                pickle.dumps(obj)
            with self.assertRaises(TypeError):
                obj["fixture-write"] = "refused"
        self._ready(defaults)
        self.assertTrue(self._history(f) == before)

    def test_noncallable_before_BEGIN(self):
        self._require_extension()
        f = self._fresh("interface-input")
        defaults, before = self._defaults(), self._history(f)
        operations = []
        cls, real_execute = type(self.conn), type(self.conn).execute

        def track(conn, query, *args, **kwargs):
            if conn is self.conn:
                operations.append(str(query))
            return real_execute(conn, query, *args, **kwargs)

        with mock.patch.object(cls, "execute", track):
            with self.assertRaises(living_candidate.CandidateUnavailable) as caught:
                self._candidate(f, approved_baseline_reader=7)
        self.assertEqual(operations, [], "BEHAVIOR: noncallable input reached BEGIN")
        self.assertEqual((caught.exception.code, caught.exception.field),
                         ("invalid-input", "approved_baseline_reader"))
        self._ready(defaults)
        self.assertTrue(self._history(f) == before)

    def test_bad_reader_is_sanitized(self):
        self._require_extension()
        f = self._fresh("interface-bad")
        defaults, before = self._defaults(), self._history(f)
        modes = CASE_INVENTORY[8][1]
        for mode in modes:
            with self.subTest(case=mode):
                calls = []
                real = self._reader(f, calls)

                def bad(cur, *, context):
                    baseline = real(cur, context=context)
                    members = baseline["members"]
                    if mode == "missing":
                        baseline.pop("withdrawn")
                    elif mode == "extra":
                        baseline["traces"] = "not-lawful"
                    elif mode == "not_dict":
                        return tuple(baseline.items())
                    elif mode == "noncanonical_id":
                        baseline["approval_id"] = "{" + baseline["approval_id"] + "}"
                    elif mode == "wrong_id":
                        baseline["approval_id"] = str(incumbent.uuid.uuid4())
                    elif mode == "list":
                        baseline["members"] = list(members)
                    elif mode == "unordered":
                        baseline["signed"] = tuple(reversed(baseline["signed"]))
                    elif mode == "duplicate":
                        baseline["signed"] = tuple(sorted((*baseline["signed"], members[0])))
                    elif mode == "empty_name":
                        baseline["signed"] = ("",)
                    elif mode == "invisible_name":
                        baseline["signed"] = (" ",)
                    elif mode == "outside_signed":
                        baseline["members"] = ("cure-outside-baseline",)
                    elif mode == "wrong_withdrawn":
                        baseline["withdrawn"] = members
                    elif mode == "raised":
                        raise ValueError("cure-confidential-reader-value")
                    elif mode == "database_exception":
                        raise psycopg.Error("cure-confidential-reader-value")
                    return baseline

                with self.assertRaises(living_candidate.CandidateUnavailable) as caught:
                    self._candidate(f, approved_baseline_reader=bad)
                exc = caught.exception
                self.assertEqual((exc.code, exc.field), ("approved-baseline-unavailable", None))
                self.assertNotIn("cure-confidential-reader-value", str(exc))
                self.assertIsNone(exc.__cause__)
                self.assertIsNone(exc.__context__)
                self.assertEqual(calls, [True])
                self._ready(defaults)
                self.assertTrue(self._history(f) == before)
                self._candidate(f)  # real v1 read proves ordinary failure remains usable
                self._ready(defaults)

    def test_callback_cancellation_cleans(self):
        self._require_extension()
        f = self._fresh("interface-cancel")
        defaults, before = self._defaults(), self._history(f)

        def cancel(cur, *, context):
            raise KeyboardInterrupt("cure-confidential-reader-value")

        with self.assertRaises(KeyboardInterrupt) as caught:
            self._candidate(f, approved_baseline_reader=cancel)
        self.assertEqual(str(caught.exception), "candidate acquisition cancelled")
        self.assertIsNone(caught.exception.__cause__)
        self.assertIsNone(caught.exception.__context__)
        self._ready(defaults)
        self.assertTrue(self._history(f) == before)

    def test_completion_and_cleanup_quarantine(self):
        self._require_extension()
        f = self._fresh("interface-quarantine")
        before = self._history(f)
        for mode in ("rollback_failure", "commit_ack_failure"):
            with self.subTest(case=mode):
                owned = self._connection()
                cls, real_execute = type(owned), type(owned).execute
                seen, calls = [], []
                real_reader = self._reader(f, calls)

                def reader(cur, *, context):
                    answer = real_reader(cur, context=context)
                    if mode == "rollback_failure":
                        raise ValueError("cure-confidential-reader-value")
                    return answer

                def fault(conn, query, *args, **kwargs):
                    if conn is owned and str(query) == "ROLLBACK" and mode == "rollback_failure":
                        seen.append("rollback_failure")
                        raise psycopg.Error("cure-confidential-reader-value")
                    result = real_execute(conn, query, *args, **kwargs)
                    if conn is owned and str(query) == "COMMIT" and mode == "commit_ack_failure":
                        seen.append("commit_ack_failure")
                        raise psycopg.Error("cure-confidential-reader-value")
                    return result

                with mock.patch.object(cls, "execute", fault):
                    with self.assertRaises(living_candidate.CandidateUnavailable) as caught:
                        self._candidate(f, connection=owned, approved_baseline_reader=reader)
                expected = ("connection-unusable" if mode == "rollback_failure"
                            else "completion-uncertain")
                self.assertEqual((caught.exception.code, caught.exception.field), (expected, None))
                self.assertIsNone(caught.exception.__cause__)
                self.assertIsNone(caught.exception.__context__)
                self.assertEqual(seen, [mode], "SETUP: real cleanup/completion seam not reached")
                self.assertEqual(calls, [True])
                self.assertTrue(owned.closed, "BEHAVIOR: uncertain connection not quarantined")
                self.assertNotIn("cure-confidential-reader-value", str(caught.exception))
                self.assertTrue(self._history(f) == before,
                                "BEHAVIOR: read acquisition changed durable history")


# Outside r2's literal inventory: added by this re-cut for the cure
# plan's seventh transition row (a handled bit with no digest), which no r2
# case covers. r2's CASE_INVENTORY and every r2 byte above are unchanged.
class InvalidHandledState(_Fixture, unittest.TestCase):
    def test_bit_without_digest_refuses(self):
        self.assertTrue(self._has_bit(), "SETUP: handled-state column absent")
        f = self._fresh("invalid-state", 4)
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET living_delta_parked=false "
                        "WHERE tenant_id=%s AND notice_id=%s "
                        "AND living_delta_digest IS NULL",
                        (incumbent.T1, f["notice"]))
            self.assertEqual(cur.rowcount, 1, "SETUP: invalid-state row missing")
        before = self._history(f)
        out = self._observe(f)
        self.assertEqual(
            [e for e in out["unobservable"] if e["notice_id"] == f["notice"]],
            [{"notice_id": f["notice"], "code": "living_delta_state_invalid"}],
            "BEHAVIOR: a bit with no digest was not refused visibly")
        self.assertTrue(self._history(f) == before,
                        "BEHAVIOR: invalid-state refusal wrote history")
        self.assertIs(self._bit(f), False)
        self._no_leak(f, out)

    def test_a_fault_inside_the_record_leaves_nothing(self):
        # Each leg lets one write of the record reach the database, then raises.
        legs = (("seal", "INSERT INTO spine.event_staging"),
                ("task", "INSERT INTO spine.escalation_tasks"),
                ("digest", "UPDATE spine.notices SET living_delta_digest"),
                ("axis", "UPDATE spine.cards SET stale_pending"))
        for leg, statement in legs:
            with self.subTest(leg=leg):
                f = self._fresh("record-fault-" + leg, 4)
                self._add(f, "y")
                before, bit = self._history(f), self._bit(f)
                cls = self.conn.cursor_factory
                real, seen = cls.execute, []

                def fault(cur, query, params=None, *args, **kwargs):
                    result = real(cur, query, params, *args, **kwargs)
                    if (str(query).startswith(statement) and not seen
                            and {f["notice"], f["card"]} & {str(p) for p in params or ()}):
                        seen.append(leg)
                        raise RuntimeError("planted fault after the statement")
                    return result

                with mock.patch.object(cls, "execute", fault):
                    out = living_audience.observe_standing_notices(
                        self.conn, tenant_id=incumbent.T1, now=incumbent.NOW)
                self.assertEqual(seen, [leg], "SETUP: the record's statement was not reached")
                self.assertEqual([e for e in out["errors"] if e["notice_id"] == f["notice"]],
                                 [{"notice_id": f["notice"], "error": "RuntimeError"}],
                                 "SETUP: the faulted record was not reported under errors")
                self.assertEqual(self._parks(f["card"]), before["parks"],
                                 "BEHAVIOR: a park task stands from a faulted record")
                self.assertIs(self._axis(f), before["axis"],
                              "BEHAVIOR: the card is held by a faulted record")
                self.assertEqual(self._seals(f["notice"]), [],
                                 "BEHAVIOR: a seal stands from a faulted record")
                self.assertEqual(self._history(f)["digest"], before["digest"],
                                 "BEHAVIOR: the digest stands from a faulted record")
                self.assertIs(self._bit(f), bit, "BEHAVIOR: the bit stands from a faulted record")
                self.assertTrue(self._history(f) == before,
                                "BEHAVIOR: a faulted record wrote history")
                out = self._observe(f)
                self._clean(f, out)
                seal = self._seal(f, 1, "parked", 1, 0, 4, 5)
                self.assertIsNotNone(seal["task_id"], "BEHAVIOR: the next pass opened no task")
                self.assertEqual(self._parks(f["card"]), [(seal["task_id"], True)])
                self.assertIs(self._axis(f), True)
                self.assertIs(self._bit(f), True)
                stable = self._history(f)
                self._clean(f, self._observe(f))
                self.assertTrue(self._history(f) == stable,
                                "BEHAVIOR: a third pass recorded again")


if __name__ == "__main__":
    unittest.main()
