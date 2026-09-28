"""Fictional internal acquisition witnesses, never a production caller.

Actual ordinary assessment/approval plus in-process FakeAdapter create active
notices. Query observers execute real SQL before their barriers; none replace
rows. Explicit driver completion simulations are labeled separately. Existing
fixtures/tests are reused as helpers only and are never inherited or edited.
"""
import importlib
import json
import pickle
import threading
import unittest
from contextlib import contextmanager
from dataclasses import replace
from datetime import timedelta, timezone
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import patch

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.console.notice_read import read_notices
from packages.spine.notify.compose import NEWEST_SNAPSHOT
from packages.spine.notify.dispatch import current_epoch, EpochStale
from packages.spine.route.resolve import _release_in_force
from packages.spine.criteria.expand import expand
from packages.spine.tests import db_util, test_send_worker as fixture

T1, NOW, RELEASE = fixture.T1, fixture.NOW, fixture.RELEASE


def _fixture_suffix():
    """Unique label entropy without accidental phone-shaped digit runs."""
    return uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))


def api():
    return importlib.import_module("packages.spine.notify.living_candidate")


class ObservedConnection:
    """Observe completed real queries; the hook is test-side only."""
    def __init__(self, raw, hook):
        self.raw, self.hook = raw, hook

    def __getattr__(self, name):
        return getattr(self.raw, name)

    def execute(self, query, params=None, **kwargs):
        result = self.raw.execute(query, params, **kwargs)
        self.hook(self.raw, query)
        return result

    def cursor(self, *args, **kwargs):
        owner = self

        class Cursor:
            def __init__(self):
                self.raw = owner.raw.cursor(*args, **kwargs)

            def __getattr__(self, name):
                return getattr(self.raw, name)

            def __enter__(self):
                self.raw.__enter__()
                return self

            def __exit__(self, *exc):
                return self.raw.__exit__(*exc)

            def execute(self, query, params=None, **options):
                result = self.raw.execute(query, params, **options)
                owner.hook(owner.raw, query)
                return result

        return Cursor()


class LivingCandidateInputs(unittest.TestCase):
    def _args(self):
        return dict(tenant_id=str(uuid4()), card_id=str(uuid4()),
                    notice_id=str(uuid4()), seeds=["space-fixture"],
                    window_start=NOW, window_end=NOW+timedelta(days=1),
                    evaluation_at=NOW, depth_bound=0,
                    freshness_threshold=timedelta(seconds=1.5))

    def test_invalid_inputs_refuse_before_any_sql_without_values(self):
        class NoSQL:
            closed = False
            autocommit = True
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
            isolation_level = read_only = deferrable = None

            def cursor(self, *args, **kwargs):
                raise AssertionError("invalid input reached SQL")

            execute = cursor

        class Hostile:
            def __str__(self):
                raise AssertionError("untrusted input was stringified")
            __repr__ = __str__

        cases = [("tenant_id", Hostile()), ("card_id", "secret-invalid-card"),
                 ("notice_id", None), ("seeds", "secret-place"),
                 ("seeds", ["\u200b"]), ("seeds", [Hostile()]),
                 ("window_start", NOW.replace(tzinfo=None)),
                 ("window_end", NOW), ("evaluation_at", "secret-clock"),
                 ("depth_bound", True), ("depth_bound", -1),
                 ("freshness_threshold", timedelta(0)),
                 ("freshness_threshold", 1.5)]
        for field, value in cases:
            args = self._args(); args[field] = value
            with self.subTest(field=field):
                with self.assertRaises(api().CandidateUnavailable) as caught:
                    api().acquire_candidate(NoSQL(), **args)
                self.assertEqual(caught.exception.code, "invalid-input")
                self.assertEqual(caught.exception.field, field)
                self.assertIsNone(caught.exception.__cause__)
                self.assertIsNone(caught.exception.__context__)
                self.assertNotIn("secret", repr(caught.exception))

    def test_empty_seeds_are_a_named_refusal_before_sql(self):
        args = self._args(); args["seeds"] = []
        with self.assertRaises(api().CandidateUnavailable) as caught:
            api().acquire_candidate(object(), **args)
        self.assertEqual(caught.exception.code, "empty-seeds")


class LivingCandidateAcquisition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id',%s,false), "
                         "set_config('app.freeze_actor','candidate-fixture',false), "
                         "set_config('app.freeze_reason','fictional fixture',false)", (T1,))
        cls.ontology = cls.conn.execute(
            "SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1").fetchone()[0]
        cls.conn.execute(
            "INSERT INTO spine.releases (release_id,kind,ratified_by,ratified_at,note) "
            "VALUES (%s,'graph','fixture-owner','2026-08-06','fictional candidate fixture')",
            (RELEASE,))
        cls.conn.execute(
            "INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from) "
            "VALUES (%s,%s,%s,'{\"source\":\"fictional candidate fixture\"}')",
            (T1,RELEASE,cls.ontology))

    setUp = fixture.SendWorker.setUp
    _authorized = fixture.SendWorker._authorized

    def _connection(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        return conn

    def _case(self, *, people=2, active=True):
        suffix = "candidate-"+_fixture_suffix()
        space = "space-d1-"+suffix
        with self.conn.cursor() as cur:
            graph, ontology = _release_in_force(cur, T1)
        self.conn.execute(
            "INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,"
            "node_id,node_type,label,epistemic_class,provenance) VALUES "
            "(%s,%s,%s,%s,'space','Candidate Hall','asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')",
            (T1, graph, ontology, space))
        card, notice, outbox = self._authorized(suffix, people=people)
        if active:
            adapter = fixture.FakeAdapter()
            result = fixture.run_send(self.conn, tenant_id=T1,
                outbox_id=outbox, claimant="candidate-fixture", adapter=adapter)
            self.assertEqual(result["accepted"], people)
            self.assertEqual(len(adapter.sent), people)
            self.assertEqual(self.conn.execute(
                "SELECT state FROM spine.notices WHERE tenant_id=%s AND notice_id=%s",
                (T1, notice)).fetchone()[0], "notice_active")
        members = tuple(f"d1-{suffix}-{i:02d}" for i in range(people))
        return dict(card=card, notice=notice, space=space, members=members,
                    graph=graph, ontology=ontology)

    def _args(self, case):
        return dict(tenant_id=T1, card_id=case["card"], notice_id=case["notice"],
                    seeds=[case["space"]], window_start=NOW-timedelta(days=1),
                    window_end=NOW+timedelta(days=7), evaluation_at=NOW,
                    depth_bound=4, freshness_threshold=timedelta(days=7))

    def _acquire(self, case, conn=None, **overrides):
        args = self._args(case); args.update(overrides)
        return api().acquire_candidate(self.conn if conn is None else conn, **args)

    def _member(self, case, ref, *, as_of=None, start=None, conn=None):
        conn = self.conn if conn is None else conn
        return str(conn.execute(
            "INSERT INTO spine.memberships (tenant_id,member_ref,entity_ref,relation,"
            "valid_from,source,as_of,mirrored_at) VALUES "
            "(%s,%s,%s,'residence',%s,'sis.housing',%s,%s) RETURNING membership_id",
            (T1, ref, case["space"], NOW-timedelta(days=30) if start is None else start,
             NOW-timedelta(hours=1) if as_of is None else as_of, NOW)).fetchone()[0])

    def _declare(self, case, ref, *, conn=None):
        conn = self.conn if conn is None else conn
        return str(conn.execute(
            "INSERT INTO spine.declared_dependencies (tenant_id,member_ref,target_ref,"
            "target_kind,relation,placed_at) VALUES "
            "(%s,%s,%s,'space','I depend on this space',%s) RETURNING dep_id",
            (T1, ref, case["space"], NOW-timedelta(days=365))).fetchone()[0])

    def _supersede(self, case, ref, conn=None):
        conn = self.conn if conn is None else conn
        conn.execute("UPDATE spine.memberships SET superseded_at=%s "
                     "WHERE tenant_id=%s AND member_ref=%s AND entity_ref=%s "
                     "AND superseded_at IS NULL", (NOW, T1, ref, case["space"]))

    @staticmethod
    def _identities(result):
        return {person["member_ref"] for person in result["people"]}

    def _conserved(self, case):
        # Whole rows catch unexpected writes outside the anticipated columns.
        tables = ("impact_snapshots", "event_staging", "approvals", "notices",
                  "audiences", "outbox", "approval_tokens", "legal_holds")
        rows = {}
        for table in tables:
            rows[table] = self.conn.execute(
                "SELECT to_jsonb(t) FROM spine."+table+
                " t WHERE tenant_id=%s ORDER BY to_jsonb(t)::text", (T1,)).fetchall()
        rows["newest"] = self.conn.execute(
            NEWEST_SNAPSHOT, (T1, case["card"], False)).fetchone()
        rows["console"] = read_notices(self.conn, tenant_id=T1, card_id=case["card"])
        with self.assertRaises(EpochStale):
            current_epoch(self.conn, tenant_id=T1, notice_id=case["notice"])
        return rows

    def test_changed_identities_and_reasons_leave_signed_newest_console_unchanged(self):
        case = self._case()
        self._supersede(case, case["members"][0])
        self._member(case, "candidate-added")
        declaration = self._declare(case, case["members"][1])
        before = self._conserved(case)
        result = self._acquire(case)
        self.assertEqual(self._identities(result), {case["members"][1], "candidate-added"})
        self.assertEqual(result["observed_count"], 2)
        person = next(p for p in result["people"] if p["member_ref"] == case["members"][1])
        self.assertEqual(len(person["reasons"]), 2)
        self.assertEqual({r["origin_kind"] for r in person["reasons"]}, {"membership", "declaration"})
        self.assertIn(declaration, {r["origin_ref"] for r in person["reasons"]})
        self.assertEqual(self._conserved(case), before)
        self.assertEqual(result["signed_context"]["graph_release_ref"], case["graph"])
        self.assertEqual(result["capture"]["current_at_return"], "unknown")
        self.assertEqual(result["limits"]["live_purpose_audit_custody"], "unresolved")
        self.assertEqual(result["limits"]["b2"], "unevaluated")
        self.assertEqual(result["limits"]["b5"], "unevaluated")

    def test_fractional_freshness_keeps_actual_precision_and_declaration_rule(self):
        case = self._case()
        self._member(case, "candidate-fractional", as_of=NOW-timedelta(seconds=1.25))
        self._declare(case, "candidate-old-declaration")
        result = self._acquire(case, freshness_threshold=timedelta(seconds=1.5))
        self.assertEqual(result["consumed_inputs"]["freshness_microseconds"], 1500000)
        self.assertEqual(result["execution"]["engine_reported_freshness_seconds"], 1)
        people = {p["member_ref"]: p for p in result["people"]}
        self.assertFalse(people["candidate-fractional"]["stale"])
        self.assertFalse(people["candidate-old-declaration"]["stale"])
        self.assertTrue(people[case["members"][0]]["stale"])

    def test_unknown_mixed_and_observed_empty_are_distinct(self):
        case = self._case()
        with self.assertRaises(api().CandidateUnavailable) as caught:
            self._acquire(case, seeds=["absent-candidate-seed"])
        self.assertEqual(caught.exception.code, "no-reached-entity")
        mixed = self._acquire(case, seeds=[case["space"], "absent-candidate-seed"])
        self.assertEqual(tuple(mixed["warnings"]["unknown_seeds"]), ("absent-candidate-seed",))
        for ref in case["members"]:
            self._supersede(case, ref)
        empty = self._acquire(case)
        self.assertEqual(empty["observed_count"], 0)
        self.assertEqual(len(empty["people"]), 0)
        self.assertIn(case["space"], empty["warnings"]["entities_whose_people_were_all_excluded"])
        self.assertNotIn(case["space"], empty["warnings"]["entities_without_people"])
        self.assertEqual(empty["limits"]["source_batch_completeness"], "unknown")

    def test_exact_case_and_multiple_reasons_remain_visible(self):
        case = self._case()
        self._member(case, "Candidate-Case")
        self._declare(case, "candidate-case")
        result = self._acquire(case)
        self.assertTrue({"Candidate-Case", "candidate-case"} <= self._identities(result))
        self.assertEqual(set(result["warnings"]["possible_member_ref_case_mismatch"]),
                         {"Candidate-Case", "candidate-case"})

    def test_window_is_consumed_explicitly(self):
        case = self._case()
        self._member(case, "candidate-future", start=NOW+timedelta(days=10))
        narrow = self._acquire(case)
        wide = self._acquire(case, window_end=NOW+timedelta(days=20))
        self.assertNotIn("candidate-future", self._identities(narrow))
        self.assertIn("candidate-future", self._identities(wide))
        self.assertEqual(wide["consumed_inputs"]["window_end"], NOW+timedelta(days=20))
        self.assertEqual(wide["limits"]["input_ratification_continuity"], "unknown")

    def test_real_repeatable_read_view_survives_a_second_connection_commit(self):
        case = self._case(); reader = self._connection(); writer = self._connection()
        reached, release = threading.Event(), threading.Event()
        facts, box = {}, {}
        def observe(raw, sql):
            if "spine.notices" in str(sql) and not reached.is_set():
                facts["isolation"] = raw.execute("SHOW transaction_isolation").fetchone()[0]
                facts["read_only"] = raw.execute("SHOW transaction_read_only").fetchone()[0]
                reached.set()
                if not release.wait(8):
                    raise AssertionError("candidate view barrier not released")
        def run():
            try:
                box["value"] = self._acquire(case, ObservedConnection(reader, observe))
            except BaseException as exc:
                box["error"] = exc
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        try:
            self.assertTrue(reached.wait(8), "actual context SELECT not completed")
            with writer.transaction():
                self._supersede(case, case["members"][0], writer)
                self._member(case, "candidate-race-new", conn=writer)
                self._declare(case, "candidate-race-declaration", conn=writer)
        finally:
            release.set(); thread.join(10)
        self.assertFalse(thread.is_alive(), "owned reader thread not reaped")
        self.assertNotIn("error", box)
        self.assertEqual(facts, {"isolation": "repeatable read", "read_only": "on"})
        self.assertEqual(self._identities(box["value"]), set(case["members"]))
        self.assertEqual(self._identities(self._acquire(case)),
            {case["members"][1], "candidate-race-new", "candidate-race-declaration"})

    def test_actual_read_only_write_refusal_rolls_back_owned_transaction(self):
        case = self._case(); conn = self._connection(); facts = {}
        self._member(case, "candidate-write-positive", conn=conn)
        def observe(raw, sql):
            if "spine.notices" in str(sql) and not facts:
                facts["attempted"] = True
                try:
                    self._member(case, "candidate-write-refused", conn=raw)
                except psycopg.Error as exc:
                    facts["sqlstate"] = exc.sqlstate
                    raise
        with self.assertRaises(api().CandidateUnavailable) as caught:
            self._acquire(case, ObservedConnection(conn, observe))
        self.assertEqual(facts["sqlstate"], "25006")
        self.assertEqual(caught.exception.code, "acquisition-failed")
        self.assertIsNone(caught.exception.__context__)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(conn.autocommit)
        self.assertEqual(conn.execute("SELECT count(*) FROM spine.memberships "
            "WHERE tenant_id=%s AND member_ref='candidate-write-refused'", (T1,)).fetchone()[0], 0)

    def test_inherited_work_and_failed_transaction_are_never_cleaned_by_reader(self):
        case = self._case()
        for mode in ("idle", "intrans", "inerror"):
            conn = self._connection(); conn.autocommit = False
            uncommitted = "candidate-inherited-"+_fixture_suffix()
            if mode != "idle":
                self._member(case, uncommitted, conn=conn)
            if mode == "inerror":
                with self.assertRaises(psycopg.Error):
                    conn.execute("SELECT 1/0")
            before = conn.info.transaction_status
            def forbidden(raw, sql):
                self.fail("reader issued SQL over inherited work")
            with self.subTest(mode=mode), self.assertRaises(api().CandidateUnavailable) as caught:
                self._acquire(case, ObservedConnection(conn, forbidden))
            self.assertEqual(caught.exception.code, "connection-precondition")
            self.assertEqual(conn.info.transaction_status, before)
            self.assertFalse(conn.closed)
            self.assertEqual(self.conn.execute(
                "SELECT count(*) FROM spine.memberships WHERE tenant_id=%s AND member_ref=%s",
                (T1, uncommitted)).fetchone()[0], 0,
                "reader committed inherited work")
            conn.rollback()  # fixture owner, after verifying reader preservation

    def test_healthy_success_preserves_connection_defaults(self):
        case = self._case(); conn = self._connection()
        before = (conn.autocommit, conn.isolation_level, conn.read_only, conn.deferrable)
        result = self._acquire(case, conn)
        self.assertEqual(result["capture"]["completion"], "acknowledged")
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual((conn.autocommit, conn.isolation_level, conn.read_only, conn.deferrable), before)

    def test_actual_disconnect_never_returns_a_candidate_or_driver_values(self):
        case = self._case(); conn = self._connection(); fired = []
        def observe(raw, sql):
            if "spine.notices" in str(sql) and not fired:
                fired.append(True); raw.close()
        with self.assertRaises(api().CandidateUnavailable) as caught:
            self._acquire(case, ObservedConnection(conn, observe))
        self.assertEqual(fired, [True])
        self.assertEqual(caught.exception.code, "connection-unusable")
        self.assertIsNone(caught.exception.__context__)
        self.assertTrue(conn.closed)

    def test_wrong_context_refuses_before_people_resolution(self):
        case = self._case(); other = self._case(active=False)
        for changes in ({"card_id": other["card"]}, {"notice_id": str(uuid4())},
                        {"notice_id": other["notice"], "card_id": other["card"]}):
            with self.subTest(changes=changes), patch.object(api(), "resolve_people",
                    side_effect=AssertionError("wrong context read people")) as people:
                with self.assertRaises(api().CandidateUnavailable) as caught:
                    self._acquire(case, **changes)
                self.assertEqual(caught.exception.code, "context-unavailable")
                people.assert_not_called()
        conn = self._connection()
        conn.execute("SELECT set_config('app.tenant_id','malformed',false)")
        with self.assertRaises(api().CandidateUnavailable) as caught:
            self._acquire(case, conn)
        self.assertEqual(caught.exception.code, "tenant-context-unavailable")
        self.assertIsNone(caught.exception.__context__)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_nested_evidence_is_immutable_opaque_and_input_copy_is_independent(self):
        case = self._case(); seeds = [case["space"]]
        result = self._acquire(case, seeds=seeds); seeds.append("later-input-change")
        person = result["people"][0]; reason = person["reasons"][0]
        nested = [result, result["people"], result["people"][:1], person,
                  person["reasons"], reason, reason["entity_path"],
                  result["warnings"], result["warnings"]["coverage_gap"],
                  result["execution"]["rules_considered"]]
        for value in nested:
            self.assertEqual(repr(value), "<confidential living candidate>")
            self.assertEqual(str(value), "<confidential living candidate>")
            for encode in (json.dumps, pickle.dumps):
                with self.assertRaises(TypeError) as caught:
                    encode(value)
                self.assertNotIn(case["space"], str(caught.exception))
                self.assertNotIn(case["members"][0], str(caught.exception))
            for change in (lambda v: setattr(v, "_items", ()),
                           lambda v: delattr(v, "_items")):
                with self.assertRaises((TypeError, AttributeError)):
                    change(value)
            for slot in getattr(type(value), "__slots__", ()):
                if slot != "__weakref__":
                    with self.assertRaises((TypeError, AttributeError)):
                        delattr(value, slot)
        with self.assertRaises(TypeError):
            reason["source"] = "changed"
        self.assertEqual(tuple(result["consumed_inputs"]["seeds"]), (case["space"],))
        self.assertEqual(self._identities(result), set(case["members"]))
        self.assertEqual(result["limits"]["signed_to_executed_criteria_continuity"], "unknown")

    def test_pinned_graph_survives_a_newer_ratification(self):
        case = self._case(); newer = "candidate-graph/"+_fixture_suffix()
        extra = "candidate-new-graph-space-"+_fixture_suffix()
        self.conn.execute(
            "INSERT INTO spine.releases (release_id,kind,ratified_by,ratified_at,note) "
            "VALUES (%s,'graph','fixture-owner',now(),'fictional newer candidate graph')",
            (newer,))
        self.conn.execute(
            "INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from) "
            "VALUES (%s,%s,%s,'{\"source\":\"fictional candidate fixture\"}')",
            (T1, newer, case["ontology"]))
        for node in (case["space"], extra):
            self.conn.execute(
                "INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,"
                "node_type,label,epistemic_class,provenance) VALUES "
                "(%s,%s,%s,%s,'space','Candidate Annex','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')", (T1,newer,case["ontology"],node))
        self.conn.execute(
            "INSERT INTO spine.graph_edges (tenant_id,release_id,ontology_release,edge_type,"
            "src_node,dst_node,epistemic_class,provenance) VALUES "
            "(%s,%s,%s,'contains',%s,%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
            (T1,newer,case["ontology"],case["space"],extra))
        self._member(dict(case, space=extra), "candidate-new-graph-member")
        with self.conn.cursor() as cur:
            self.assertEqual(_release_in_force(cur,T1)[0], newer)
            control = expand(cur, tenant_id=T1,release_id=newer,ontology_release=case["ontology"],
                             seeds=[case["space"]],max_depth=4)
        self.assertIn(extra, control.nodes)
        result = self._acquire(case)
        self.assertEqual(result["signed_context"]["graph_release_ref"], case["graph"])
        self.assertNotIn(extra, {r["node"] for r in result["reached"]})
        self.assertNotIn("candidate-new-graph-member", self._identities(result))

    def test_zero_depth_reports_truncation_and_keeps_stored_edge_direction(self):
        case = self._case(); extra = "candidate-edge-space-"+_fixture_suffix()
        self.conn.execute(
            "INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,"
            "node_type,label,epistemic_class,provenance) VALUES "
            "(%s,%s,%s,%s,'space','Candidate Edge','asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')", (T1,case["graph"],case["ontology"],extra))
        self.conn.execute(
            "INSERT INTO spine.graph_edges (tenant_id,release_id,ontology_release,edge_type,"
            "src_node,dst_node,epistemic_class,provenance) VALUES "
            "(%s,%s,%s,'contains',%s,%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
            (T1,case["graph"],case["ontology"],case["space"],extra))
        self._member(dict(case,space=extra), "candidate-edge-member")
        zero = self._acquire(case,depth_bound=0)
        self.assertTrue(zero["warnings"]["truncated_at_depth"])
        self.assertNotIn("candidate-edge-member",self._identities(zero))
        deep = self._acquire(case,depth_bound=1)
        reached = next(r for r in deep["reached"] if r["node"]==extra)
        self.assertEqual(tuple(tuple(edge) for edge in reached["path"]),
                         ((case["space"],"contains",extra),))
        self.assertIn("candidate-edge-member",self._identities(deep))

    def test_known_unpopulated_entity_differs_from_revoked_declarations(self):
        case = self._case(); empty = "candidate-empty-space-"+_fixture_suffix()
        self.conn.execute(
            "INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,"
            "node_type,label,epistemic_class,provenance) VALUES "
            "(%s,%s,%s,%s,'space','Candidate Empty Hall','asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')", (T1,case["graph"],case["ontology"],empty))
        first = self._acquire(case,seeds=[empty])
        self.assertEqual(first["observed_count"],0)
        self.assertIn(empty,first["warnings"]["entities_without_people"])
        self.assertNotIn(empty,first["warnings"]["entities_whose_people_were_all_excluded"])
        dep = self._declare(dict(case,space=empty),"candidate-revoked-declaration")
        self.conn.execute("UPDATE spine.declared_dependencies SET revoked_at=%s "
                          "WHERE tenant_id=%s AND dep_id=%s",(NOW,T1,dep))
        later = self._acquire(case,seeds=[empty])
        self.assertEqual(later["observed_count"],0)
        self.assertIn(empty,later["warnings"]["entities_whose_declarations_were_all_revoked"])
        self.assertGreater(len(later["warnings"]["coverage_gap"]),0)

    def test_changed_primitive_threshold_contract_refuses_instead_of_dropping_it(self):
        case = self._case(); original = api().expand
        def changed(*args,**kwargs):
            observed = original(*args,**kwargs)
            return replace(observed,thresholds=dict(observed.thresholds,unsupported_threshold=1))
        # Deliberately malformed producer result, after the real expansion.
        with patch.object(api(),"expand",side_effect=changed):
            with self.assertRaises(api().CandidateUnavailable) as caught:
                self._acquire(case)
        self.assertEqual(caught.exception.code,"computation-unavailable")
        self.assertEqual(self.conn.info.transaction_status,TransactionStatus.IDLE)

    def test_simulated_lost_completion_ack_discards_candidate_and_closes_owned_connection(self):
        case = self._case(); conn = self._connection(); facts = []
        def after_sql(raw,sql):
            if str(sql).strip().upper()=="COMMIT":
                facts.append("real-commit-then-simulated-driver-loss")
                raise psycopg.OperationalError("fictional-sensitive-driver-detail")
        class LostAcknowledgment(ObservedConnection):
            def commit(self):
                self.raw.commit()
                after_sql(self.raw,"COMMIT")
            @contextmanager
            def transaction(self,*args,**kwargs):
                with self.raw.transaction(*args,**kwargs):
                    yield
                after_sql(self.raw,"COMMIT")
        with self.assertRaises(api().CandidateUnavailable) as caught:
            self._acquire(case,LostAcknowledgment(conn,after_sql))
        self.assertEqual(facts,["real-commit-then-simulated-driver-loss"])
        self.assertEqual(caught.exception.code,"completion-uncertain")
        self.assertIsNone(caught.exception.__context__)
        self.assertIsNone(caught.exception.__cause__)
        self.assertNotIn("fictional-sensitive",str(caught.exception))
        self.assertTrue(conn.closed)

    def test_cancellation_rolls_back_owned_work_without_returning_a_candidate(self):
        case = self._case(); conn = self._connection(); fired = []
        def interrupt(raw,sql):
            if "spine.notices" in str(sql) and not fired:
                fired.append(True)
                raise KeyboardInterrupt("fictional-sensitive-cancellation")
        with self.assertRaises(KeyboardInterrupt) as caught:
            self._acquire(case,ObservedConnection(conn,interrupt))
        self.assertEqual(fired,[True])
        self.assertEqual(str(caught.exception),"candidate acquisition cancelled")
        self.assertIsNone(caught.exception.__context__)
        self.assertEqual(conn.info.transaction_status,TransactionStatus.IDLE)

    def test_union_cannot_remove_membership_reasons_already_observed(self):
        case = self._case(); original = api().union_declared_dependencies
        observed = []
        def lose_reasons(*args, **kwargs):
            value = original(*args, **kwargs)
            observed.append(tuple(r.member_ref for r in value.recipients))
            return replace(value, recipients=())
        before = self._conserved(case)
        # Inject a malformed return after the actual union's database reads.
        with patch.object(api(), "union_declared_dependencies", side_effect=lose_reasons):
            with self.assertRaises(api().CandidateUnavailable) as caught:
                self._acquire(case)
        self.assertEqual(set(observed[0]), set(case["members"]))
        self.assertEqual(caught.exception.code, "computation-unavailable")
        self.assertIsNone(caught.exception.__context__)
        self.assertEqual(self.conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._conserved(case), before)

    def test_union_cannot_drop_a_previously_observed_stale_source_warning(self):
        case = self._case(); original = api().union_declared_dependencies
        observed = []
        def lose_warning(*args, **kwargs):
            value = original(*args, **kwargs)
            observed.append(value.stale_sources)
            return replace(value, stale_sources=())
        with patch.object(api(), "union_declared_dependencies", side_effect=lose_warning):
            with self.assertRaises(api().CandidateUnavailable) as caught:
                self._acquire(case, freshness_threshold=timedelta(seconds=1))
        self.assertEqual(observed, [("sis.housing",)])
        self.assertEqual(caught.exception.code, "computation-unavailable")
        self.assertIsNone(caught.exception.__context__)
        self.assertEqual(self.conn.info.transaction_status, TransactionStatus.IDLE)

    def test_person_summary_cannot_contradict_its_preserved_reasons(self):
        case = self._case(); original = api().dedupe
        observed = []
        def contradict_reasons(audience):
            value = original(audience)
            person = value.people[0]
            observed.append((person.stale, tuple(r.stale for r in person.reasons)))
            return replace(value, people=(replace(person, stale=False),) + value.people[1:])
        with patch.object(api(), "dedupe", side_effect=contradict_reasons):
            with self.assertRaises(api().CandidateUnavailable) as caught:
                self._acquire(case, freshness_threshold=timedelta(seconds=1))
        self.assertEqual(observed, [(True, (True,))])
        self.assertEqual(caught.exception.code, "computation-unavailable")
        self.assertIsNone(caught.exception.__context__)
        self.assertEqual(self.conn.info.transaction_status, TransactionStatus.IDLE)
