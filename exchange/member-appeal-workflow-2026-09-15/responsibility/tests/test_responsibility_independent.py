"""Independent structural-storage contracts; no execution on import.

Only fictional fixtures enter the root-owned PostgreSQL worker. Human UUIDs are
staged claims, not authenticated actors. Fixture policy tokens are explicitly
unvalidated syntax samples: they assert no operative clock or routing policy.
No protected reference, member/case authorization, proof, send or fulfillment is
simulated. Actual PostgreSQL transactions, locks, JSONB and constraints are used.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.pq import TransactionStatus
import appeal_responsibility as responsibility
from packages.spine.tenancy import assert_tenant_transaction, tenant_transaction


_CONFIG = None
_DEFAULT = object()
ROUTE = "fixture:unvalidated-route"
CLOCK = "fixture:unvalidated-clock"
LEDGER_COLUMNS = ("tenant_id", "appeal_id", "duty_kind", "revision", "waiting_since",
                  "origin_staging_id", "revision_staging_id", "revision_source_digest",
                  "recorded_at", "owner_operator_id", "clock_policy_ref", "due_at",
                  "route_policy_ref", "phase", "recorded_by_operator_id", "action_staging_id")


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user in [(admin_dsn, "postgres"), (app_dsn, "responsibility_candidate")]:
        parsed = urlparse(dsn)
        if (parsed.scheme not in {"postgres", "postgresql"}
                or parsed.hostname != "127.0.0.1" or parsed.port != 9837
                or parsed.username != user or parsed.path != "/postgres" or parsed.fragment
                or any(k != "connect_timeout" or v != "3"
                       for k, v in parse_qsl(parsed.query, keep_blank_values=True))):
            raise ValueError("Use only root's worker 4336, port 9837, named-role fixture")
    _CONFIG = admin_dsn, app_dsn


@dataclass(frozen=True)
class AppealFixture:
    tenant: str
    appeal: str
    card: str | None
    member: str
    concerns: dict
    born: object


@dataclass(frozen=True)
class Transition:
    appeal: AppealFixture
    staging: str
    staged_at: object
    kind: str
    expected: dict
    duties: dict
    recorded_by: str | None
    payload: dict


class RollbackFixture(Exception):
    pass


class DatabaseJob:
    """One connection and tenant owner remain within their creating thread."""
    def __init__(self, connect, dsn, operation):
        self.ready, self.done = threading.Event(), threading.Event()
        self.connection = self.pid = self.result = self.error = None

        def run():
            try:
                self.connection = connect(dsn)
                self.pid = self.connection.info.backend_pid
                self.ready.set()
                self.result = operation(self.connection)
            except BaseException as exc:
                self.error = exc
            finally:
                self.ready.set()
                if self.connection is not None:
                    self.connection.close()
                self.done.set()

        self.thread = threading.Thread(target=run, name="fictional-responsibility", daemon=False)
        self.thread.start()


class ResponsibilityContract(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError("Use the separately reviewed owned PostgreSQL harness")
        self.admin_dsn, self.app_dsn = _CONFIG
        self.jobs = []
        for name, dsn in [("admin", self.admin_dsn), ("observer", self.admin_dsn), ("app", self.app_dsn)]:
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        self.assertEqual(self.app.execute(
            "SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user"
        ).fetchone(), ("responsibility_candidate", False, False))
        self.tenant = self.new_tenant()
        self.operator = self.new_operator()
        self.other_operator = self.new_operator()

    @staticmethod
    def connect(dsn):
        conn = psycopg.connect(dsn, autocommit=True, connect_timeout=3)
        try:
            conn.execute("SET statement_timeout='16s'")
            conn.execute("SET lock_timeout='13s'")
            return conn
        except BaseException:
            conn.close()
            raise

    def cleanup_jobs(self):
        unfinished = []
        for job in self.jobs:
            job.thread.join(timeout=2)
            if job.thread.is_alive() and job.connection is not None:
                try:
                    job.connection.cancel()
                except psycopg.Error:
                    pass
                job.thread.join(timeout=3)
            if job.thread.is_alive():
                unfinished.append(job.pid)
        self.assertEqual(unfinished, [], "Owned database threads did not finish after cancellation")

    def start(self, operation, *, admin=False):
        job = DatabaseJob(self.connect, self.admin_dsn if admin else self.app_dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3), "Owned connection did not become ready")
        self.assertIsNotNone(job.pid, "Owned connection failed before obtaining a backend")
        return job

    def finish(self, job, *, error=None):
        self.assertTrue(job.done.wait(timeout=4), "Operation did not finish after its blocker was released")
        job.thread.join(timeout=1)
        if error is not None:
            self.assertIsInstance(job.error, error)
        elif job.error is not None:
            raise job.error
        return job.result

    def wait_blocked(self, job, blocker):
        deadline, throttle = time.monotonic() + 3, threading.Event()
        while time.monotonic() < deadline:
            if self.observer.execute("SELECT %s=ANY(pg_blocking_pids(%s))",
                                     (blocker.info.backend_pid, job.pid)).fetchone()[0]:
                return
            self.assertFalse(job.done.is_set(), "Required lock wait was not observed")
            throttle.wait(.02)  # Throttle only; pg_blocking_pids is the witness.
        self.fail("Required blocker was not reported by PostgreSQL")

    def new_tenant(self):
        tenant = str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                               "VALUES(%s,%s,'Fictional responsibility campus',true)",
                               (tenant, "fictional-duty-" + tenant))
        return tenant

    def new_operator(self, *, tenant=None):
        tenant, operator = tenant or self.tenant, str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute("INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) "
                               "VALUES(%s,%s,%s,'Fictional Operator',crypt('fictional-only',gen_salt('bf')))",
                               (tenant, operator, "fixture-" + UUID(operator).hex))
        return operator

    def new_appeal(self, *, tenant=None, linked=False, member=None, concerns=None):
        tenant, appeal, member = tenant or self.tenant, str(uuid4()), member or str(uuid4())
        concerns = {} if concerns is None else concerns
        with tenant_transaction(self.admin, tenant_id=tenant):
            card = str(self.admin.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triaged') "
                                          "RETURNING card_id", (tenant,)).fetchone()[0]) if linked else None
            born = self.admin.execute(
                "INSERT INTO spine.appeals(tenant_id,appeal_id,card_id,opened_by,concerns,created_at) "
                "VALUES(%s,%s,%s,%s,%s,clock_timestamp()-interval '1 hour') RETURNING created_at",
                (tenant, appeal, card, member, json.dumps(concerns))).fetchone()[0]
        return AppealFixture(tenant, appeal, card, member, concerns, born)

    def transition(self, appeal, *, kind="opened", expected=None, duties=None, by=None,
                   outcome=None, payload_changes=None, card=_DEFAULT, literal=None):
        expected = {"answer": 0} if expected is None else expected
        duties = {"answer": responsibility.Duty()} if duties is None else duties
        metadata = responsibility.transition_metadata(kind=kind, expected_revisions=expected,
                                                      duties=duties, recorded_by_operator_id=by)
        actor = appeal.member if kind == "opened" else by or self.operator
        payload = {"_actor": {"type": "human", "ref": actor}, "appeal_id": appeal.appeal,
                   "responsibility": metadata}
        if kind == "opened":
            payload.update(by=appeal.member, concerns=appeal.concerns)
        elif kind == "routed":
            payload["to"] = next(iter(duties.values())).owner_operator_id
        else:
            payload.update(by=by, outcome=outcome)
        payload.update(payload_changes or {})
        with tenant_transaction(self.admin, tenant_id=appeal.tenant):
            stage, staged_at = self.admin.execute(
                "INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
                "VALUES(%s,%s,%s,%s) RETURNING staging_id,created_at",
                (appeal.tenant, appeal.card if card is _DEFAULT else card,
                 literal or "appeal." + kind, json.dumps(payload))).fetchone()
        return Transition(appeal, str(stage), staged_at, kind, expected, duties, by, payload)

    def apply(self, conn, transition, **overrides):
        arguments = dict(tenant_id=transition.appeal.tenant, appeal_id=transition.appeal.appeal,
                         revision_staging_id=transition.staging, kind=transition.kind,
                         expected_revisions=transition.expected, duties=transition.duties,
                         recorded_by_operator_id=transition.recorded_by)
        arguments.update(overrides)
        return responsibility.append_responsibility_transition(conn, **arguments)

    def commit(self, transition, *, conn=None):
        conn = conn or self.app
        with tenant_transaction(conn, tenant_id=transition.appeal.tenant):
            return self.apply(conn, transition)

    def opened(self, appeal):
        transition = self.transition(appeal)
        return transition, self.commit(transition)["revisions"][0]

    def routed(self, appeal, revision, *, owner=None, duty="answer", settings=None):
        settings = settings or responsibility.Duty(owner_operator_id=owner or self.operator,
                                                  route_policy_ref=ROUTE)
        return self.transition(appeal, kind="routed", expected={duty: revision}, duties={duty: settings})

    def decide(self, appeal, outcome, *, by=None):
        # Trusted fixture setup only; the app has no parent-decision privilege.
        with tenant_transaction(self.admin, tenant_id=appeal.tenant):
            self.admin.execute("UPDATE spine.appeals SET state='answered',answer_class=%s,answered_by=%s "
                               "WHERE tenant_id=%s AND appeal_id=%s",
                               (outcome, by or self.operator, appeal.tenant, appeal.appeal))

    def history(self, appeal, *, conn=None):
        conn = conn or self.observer
        with tenant_transaction(conn, tenant_id=appeal.tenant):
            return conn.execute("SELECT " + ",".join(LEDGER_COLUMNS) +
                                " FROM spine.appeal_responsibility_revisions "
                                "WHERE tenant_id=%s AND appeal_id=%s ORDER BY duty_kind,revision",
                                (appeal.tenant, appeal.appeal)).fetchall()

    def latest(self, appeal, *, conn=None):
        conn = conn or self.app
        with tenant_transaction(conn, tenant_id=appeal.tenant):
            return responsibility.read_responsibility(conn, tenant_id=appeal.tenant, appeal_id=appeal.appeal)

    def source_update(self, transition, *, payload=None, timestamp=False):
        with tenant_transaction(self.admin, tenant_id=transition.appeal.tenant):
            if timestamp:
                self.admin.execute("UPDATE spine.event_staging SET created_at=created_at+interval '1 second' "
                                   "WHERE tenant_id=%s AND staging_id=%s",
                                   (transition.appeal.tenant, transition.staging))
            if payload is not None:
                self.admin.execute("UPDATE spine.event_staging SET payload=%s "
                                   "WHERE tenant_id=%s AND staging_id=%s",
                                   (json.dumps(payload), transition.appeal.tenant, transition.staging))

    def assert_sql_refused(self, conn, statement, parameters=(), *, states):
        # Even an unexpected success is rolled back by the assertion failure.
        with conn.transaction():
            with self.assertRaises(psycopg.Error) as caught:
                with conn.transaction():
                    conn.execute(statement, parameters)
            self.assertIn(caught.exception.sqlstate, states)

    def insert_clone(self, conn, row, **changes):
        row = {**row, **changes}
        return conn.execute("INSERT INTO spine.appeal_responsibility_revisions (" +
                            ",".join(LEDGER_COLUMNS) + ") VALUES(" + ",".join(["%s"] * 16) + ")",
                            tuple(row[column] for column in LEDGER_COLUMNS))

    def test_linked_and_null_card_openings_are_unassigned_outstanding_and_do_not_mutate_parent(self):
        for linked in (False, True):
            with self.subTest(linked=linked):
                appeal = self.new_appeal(linked=linked)
                with tenant_transaction(self.admin, tenant_id=self.tenant):
                    before = self.admin.execute("SELECT * FROM spine.appeals WHERE appeal_id=%s", (appeal.appeal,)).fetchone()
                source, row = self.opened(appeal)
                self.assertEqual((row["revision"], row["waiting_since"], row["origin_staging_id"]),
                                 (1, appeal.born, UUID(source.staging)))
                view = self.latest(appeal)
                self.assertEqual(len(view), 1)
                self.assertEqual((view[0]["phase"], view[0]["outstanding"], view[0]["proof_status"]),
                                 ("awaiting_action", True, "not_evaluated"))
                for name in ("owner_operator_id", "clock_policy_ref", "due_at", "route_policy_ref",
                             "recorded_by_operator_id", "action_staging_id"):
                    self.assertIsNone(view[0][name], name)
                with tenant_transaction(self.admin, tenant_id=self.tenant):
                    self.assertEqual(self.admin.execute("SELECT * FROM spine.appeals WHERE appeal_id=%s",
                                                       (appeal.appeal,)).fetchone(), before)
                    self.assertEqual(self.admin.execute("SELECT card_id,folded FROM spine.event_staging "
                                                       "WHERE staging_id=%s", (source.staging,)).fetchone(),
                                     (UUID(appeal.card) if linked else None, False))
                    for relation in ("events", "outbox", "checkpoints", "escalation_tasks", "notices"):
                        self.assertEqual(self.admin.execute("SELECT count(*) FROM spine." + relation +
                                                           " WHERE tenant_id=%s", (self.tenant,)).fetchone()[0], 0)

    def test_routing_appends_history_preserves_origin_and_refuses_unassignment_or_clock_postponement(self):
        appeal = self.new_appeal()
        opening, first = self.opened(appeal)
        initial = self.history(appeal)
        second = self.commit(self.routed(appeal, 1))["revisions"][0]
        settings = responsibility.Duty(owner_operator_id=self.other_operator, route_policy_ref=ROUTE,
                                       clock_policy_ref=CLOCK, due_at=appeal.born + timedelta(days=2))
        third = self.commit(self.routed(appeal, 2, settings=settings))["revisions"][0]
        self.assertEqual((second["revision"], third["revision"]), (2, 3))
        self.assertEqual(self.history(appeal)[:1], initial)
        current = self.latest(appeal)[0]
        self.assertEqual((current["owner_operator_id"], current["waiting_since"], current["origin_staging_id"]),
                         (UUID(self.other_operator), appeal.born, UUID(opening.staging)))
        for settings, error in [
            (responsibility.Duty(route_policy_ref=ROUTE), responsibility.ResponsibilitySourceError),
            (responsibility.Duty(owner_operator_id=self.operator), responsibility.ResponsibilitySourceError),
            (responsibility.Duty(owner_operator_id=self.operator, route_policy_ref=ROUTE), psycopg.Error),
            (responsibility.Duty(owner_operator_id=self.operator, route_policy_ref=ROUTE,
                                 clock_policy_ref=CLOCK, due_at=appeal.born + timedelta(days=3)), psycopg.Error)]:
            with self.subTest(settings=settings):
                source = self.routed(appeal, 3, settings=settings)
                with self.assertRaises(error) as caught:
                    self.commit(source)
                if error is psycopg.Error:
                    self.assertEqual(caught.exception.sqlstate, "P0001")
        self.assertEqual(self.latest(appeal)[0], current)
        unborn = self.new_appeal()
        with self.assertRaises(responsibility.ResponsibilityConflict):
            self.commit(self.routed(unborn, 0))

    def test_human_decision_is_recorded_while_answer_and_needed_correction_remain_outstanding(self):
        for outcome in ("covered", "should_have_been", "correctly_not_covered", "record_expired"):
            with self.subTest(outcome=outcome):
                appeal = self.new_appeal(linked=outcome == "covered")
                opening, _ = self.opened(appeal)
                self.decide(appeal, outcome)
                duties, expected = {"answer": responsibility.Duty()}, {"answer": 1}
                if outcome == "should_have_been":
                    duties["correction"], expected["correction"] = responsibility.Duty(), 0
                source = self.transition(appeal, kind="answered", expected=expected, duties=duties,
                                         by=self.operator, outcome=outcome)
                result = self.commit(source)
                self.assertFalse(result["replayed"])
                rows = {row["duty_kind"]: row for row in self.latest(appeal)}
                self.assertEqual(set(rows), set(duties))
                answer = rows["answer"]
                self.assertEqual((answer["phase"], answer["recorded_by_operator_id"], answer["action_staging_id"]),
                                 ("action_recorded", UUID(self.operator), UUID(source.staging)))
                self.assertEqual((answer["waiting_since"], answer["origin_staging_id"]),
                                 (appeal.born, UUID(opening.staging)))
                for row in rows.values():
                    self.assertTrue(row["outstanding"])
                    self.assertEqual(row["proof_status"], "not_evaluated")
                if "correction" in rows:
                    correction = rows["correction"]
                    self.assertEqual((correction["phase"], correction["revision"], correction["waiting_since"],
                                      correction["origin_staging_id"], correction["recorded_by_operator_id"]),
                                     ("awaiting_action", 1, source.staged_at, UUID(source.staging), None))
                    self.commit(self.routed(appeal, 1, duty="correction"))
                    current_correction = {row["duty_kind"]: row for row in self.latest(appeal)}["correction"]
                    self.assertEqual((current_correction["revision"], current_correction["waiting_since"],
                                      current_correction["origin_staging_id"], current_correction["phase"]),
                                     (2, source.staged_at, UUID(source.staging), "awaiting_action"))
                # A fresh decision source cannot demand or record a second answer.
                duplicate = self.transition(appeal, kind="answered", expected={"answer": 2, **(
                    {"correction": 0} if "correction" in duties else {})}, duties=duties,
                    by=self.operator, outcome=outcome)
                with self.assertRaises(responsibility.ResponsibilityConflict):
                    self.commit(duplicate)
                # Routing the proof debt preserves the human decision witness.
                self.commit(self.routed(appeal, 2))
                current = {row["duty_kind"]: row for row in self.latest(appeal)}["answer"]
                self.assertEqual((current["phase"], current["action_staging_id"], current["waiting_since"]),
                                 ("action_recorded", UUID(source.staging), appeal.born))

    def test_sources_require_exact_parent_jsonb_actor_card_and_decision_agreement(self):
        appeal = self.new_appeal(linked=True, concerns={"nested": [{"value": 1}]})
        cases = [({"concerns": {"nested": [{"value": True}]}}, {}, "nested bool is not number"),
                 ({"by": str(uuid4())}, {}, "opening by mismatch"),
                 ({"_actor": {"type": "human", "ref": str(uuid4())}}, {}, "actor mismatch"),
                 ({"appeal_id": str(uuid4())}, {}, "appeal mismatch"),
                 ({"responsibility": {}}, {}, "metadata mismatch"),
                 ({}, {"card": None}, "card mismatch"),
                 ({}, {"literal": "appeal.routed"}, "literal mismatch")]
        for payload, options, label in cases:
            with self.subTest(label=label):
                source = self.transition(appeal, payload_changes=payload, **options)
                with self.assertRaises(responsibility.ResponsibilitySourceError):
                    self.commit(source)
                self.assertEqual(self.history(appeal), [])
        opening, _ = self.opened(appeal)
        route = self.routed(appeal, 1)
        self.source_update(route, payload={**route.payload, "to": self.other_operator})
        with self.assertRaises(responsibility.ResponsibilitySourceError):
            self.commit(route)
        answer = self.transition(appeal, kind="answered", expected={"answer": 1},
                                 by=self.operator, outcome="covered")
        with self.assertRaises(responsibility.ResponsibilitySourceError):
            self.commit(answer)  # Staged claim alone cannot make the parent answered.
        self.decide(appeal, "correctly_not_covered")
        with self.assertRaises(responsibility.ResponsibilitySourceError):
            self.commit(answer)
        self.assertEqual(len(self.history(appeal)), 1)

    def test_same_appeal_cas_serializes_and_loser_must_reread_then_stage_a_new_retry(self):
        appeal = self.new_appeal()
        self.opened(appeal)
        first, losing = self.routed(appeal, 1), self.routed(appeal, 1, owner=self.other_operator)
        independent = self.new_appeal()
        independent_source = self.transition(independent)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            winner = self.apply(self.app, first)
            job = self.start(lambda conn: self.commit(losing, conn=conn))
            self.wait_blocked(job, self.app)
            other = self.start(lambda conn: self.commit(independent_source, conn=conn))
            self.assertFalse(self.finish(other)["replayed"])
            self.assertEqual(len(self.history(appeal)), 1)  # No implicit commit.
        self.finish(job, error=responsibility.ResponsibilityConflict)
        self.assertEqual(winner["revisions"][0]["revision"], 2)
        self.assertEqual(len(self.history(appeal)), 2)
        seen = self.latest(appeal)[0]["revision"]
        retry = self.routed(appeal, seen, owner=self.other_operator)
        self.assertEqual(self.commit(retry)["revisions"][0]["revision"], 3)
        self.assertEqual([row[3] for row in self.history(appeal)], [1, 2, 3])

    def test_local_savepoint_and_outer_rollback_preserve_atomic_ledger_writes(self):
        appeal = self.new_appeal()
        opening = self.transition(appeal)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(RollbackFixture):
                with self.app.transaction():
                    self.apply(self.app, opening)
                    raise RollbackFixture()
            with self.app.cursor() as cur:
                assert_tenant_transaction(cur, self.tenant)
            self.assertEqual(responsibility.read_responsibility(
                self.app, tenant_id=self.tenant, appeal_id=appeal.appeal), [])
            job = self.start(lambda conn: self.commit(opening, conn=conn))
            self.assertFalse(self.finish(job)["replayed"])  # Rollback released locks.
        before = self.history(appeal)
        route = self.routed(appeal, 1)
        with self.assertRaises(RollbackFixture):
            with tenant_transaction(self.app, tenant_id=self.tenant):
                self.apply(self.app, route)
                self.assertEqual(self.history(appeal), before)
                raise RollbackFixture()
        self.assertEqual(self.history(appeal), before)
        foreign = self.new_operator(tenant=self.new_tenant())
        self.decide(appeal, "should_have_been")
        answer = self.transition(appeal, kind="answered", expected={"answer": 1, "correction": 0},
                                 duties={"answer": responsibility.Duty(),
                                         "correction": responsibility.Duty(owner_operator_id=foreign)},
                                 by=self.operator, outcome="should_have_been")
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(psycopg.Error) as caught:
                self.apply(self.app, answer)
            self.assertEqual(caught.exception.sqlstate, "23503")
            self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
            rows = responsibility.read_responsibility(self.app, tenant_id=self.tenant, appeal_id=appeal.appeal)
            self.assertEqual([(r["duty_kind"], r["revision"], r["phase"]) for r in rows],
                             [("answer", 1, "awaiting_action")])
        self.assertEqual(self.history(appeal), before)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.assertEqual(self.admin.execute("SELECT state FROM spine.appeals WHERE appeal_id=%s",
                                               (appeal.appeal,)).fetchone()[0], "answered")
        # The committed fixture decision remains: caller-prefix rollback is not
        # promised by the helper's local savepoint. A real producer must abort.

    def test_schema_is_append_only_even_with_mutation_grants_and_replica_mode(self):
        appeal = self.new_appeal()
        _, first = self.opened(appeal)
        before = self.history(appeal)
        for conn, replica in [(self.app, False), (self.admin, True)]:
            with self.subTest(replica=replica):
                with tenant_transaction(conn, tenant_id=self.tenant):
                    if replica:
                        conn.execute("SET LOCAL session_replication_role=replica")
                    for statement in (
                        "UPDATE spine.appeal_responsibility_revisions SET revision=revision+1 WHERE appeal_id=%s",
                        "DELETE FROM spine.appeal_responsibility_revisions WHERE appeal_id=%s",
                        "TRUNCATE spine.appeal_responsibility_revisions"):
                        self.assert_sql_refused(conn, statement, () if statement.startswith("TRUNCATE") else (appeal.appeal,),
                                                states={"P0001"})
                    for changes in ({"revision": 3}, {"revision": 2, "waiting_since": appeal.born + timedelta(seconds=1)},
                                    {"revision": 2, "origin_staging_id": uuid4()}):
                        with self.assertRaises(psycopg.Error) as caught:
                            with conn.transaction():
                                self.insert_clone(conn, first, **changes)
                        self.assertEqual(caught.exception.sqlstate, "P0001")
        self.assertEqual(self.history(appeal), before)
        self.decide(appeal, "covered")
        answer = self.transition(appeal, kind="answered", expected={"answer": 1}, by=self.operator, outcome="covered")
        answered = self.commit(answer)["revisions"][0]
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(psycopg.Error) as caught:
                with self.app.transaction():
                    self.insert_clone(self.app, answered, revision=3, phase="awaiting_action",
                                      recorded_by_operator_id=None, action_staging_id=None)
            self.assertEqual(caught.exception.sqlstate, "P0001")

    def test_owner_rls_and_composite_tenant_edges_refuse_without_granting_case_authority(self):
        appeal = self.new_appeal()
        source = self.transition(appeal)
        for call in (lambda: self.apply(self.app, source), lambda: responsibility.read_responsibility(
                self.app, tenant_id=self.tenant, appeal_id=appeal.appeal)):
            with self.assertRaises(ValueError):
                call()
        with self.app.transaction():
            self.app.execute("SELECT set_config('app.tenant_id',%s,true)", (self.tenant,))
            with self.assertRaises(ValueError):
                self.apply(self.app, source)
        foreign_tenant = self.new_tenant()
        foreign_appeal = self.new_appeal(tenant=foreign_tenant)
        foreign_operator = self.new_operator(tenant=foreign_tenant)
        foreign_source, foreign_first = self.opened(foreign_appeal)
        own_first = self.commit(source)["revisions"][0]
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(ValueError):
                self.apply(self.app, foreign_source)
            self.assertEqual(responsibility.read_responsibility(
                self.app, tenant_id=self.tenant, appeal_id=foreign_appeal.appeal), [])
            for relation in ("appeal_responsibility_revisions", "appeal_responsibility_latest", "appeals", "operators"):
                self.assertEqual(self.app.execute("SELECT count(*) FROM spine." + relation + " WHERE tenant_id=%s",
                                                 (foreign_tenant,)).fetchone()[0], 0)
            with self.assertRaises(responsibility.ResponsibilitySourceError):
                self.apply(self.app, source, appeal_id=foreign_appeal.appeal)
            for changes, states in [({"revision": 2, "owner_operator_id": foreign_operator}, {"23503"}),
                                    ({"revision": 2, "phase": "action_recorded", "recorded_by_operator_id": foreign_operator,
                                      "action_staging_id": UUID(source.staging)}, {"23503"}),
                                    ({"appeal_id": UUID(foreign_appeal.appeal)}, {"P0001", "23503"}),
                                    ({"tenant_id": UUID(foreign_tenant)}, {"P0001", "42501"})]:
                with self.subTest(changes=tuple(changes)):
                    with self.assertRaises(psycopg.Error) as caught:
                        with self.app.transaction():
                            self.insert_clone(self.app, own_first, **changes)
                    self.assertIn(caught.exception.sqlstate, states)
            self.assertEqual(self.app.execute(
                "SELECT has_column_privilege(current_user,'spine.appeals','appeal_id','UPDATE'), "
                "has_column_privilege(current_user,'spine.appeals','answer_class','UPDATE'), "
                "has_table_privilege(current_user,'spine.appeals','INSERT')").fetchone(), (True, False, False))
            self.assert_sql_refused(self.app, "UPDATE spine.appeals SET appeal_id=%s WHERE appeal_id=%s",
                                    (str(uuid4()), appeal.appeal), states={"P0001"})

    def test_replays_bind_timestamp_metadata_and_one_appeal_even_after_later_revisions(self):
        appeal = self.new_appeal()
        opening, first = self.opened(appeal)
        self.commit(self.routed(appeal, 1))
        history = self.history(appeal)
        replay = self.commit(opening)
        self.assertTrue(replay["replayed"])
        self.assertEqual(replay["revisions"], [first])
        self.assertEqual(self.history(appeal), history)
        self.source_update(opening, timestamp=True)
        with self.assertRaises(responsibility.ResponsibilityConflict):
            self.commit(opening)
        self.assertEqual(self.history(appeal), history)

        another = self.new_appeal()
        route_opening, _ = self.opened(another)
        routed = self.routed(another, 1)
        self.commit(routed)
        history = self.history(another)
        new_duties = {"answer": responsibility.Duty(owner_operator_id=self.other_operator, route_policy_ref=ROUTE)}
        metadata = responsibility.transition_metadata(kind="routed", expected_revisions={"answer": 1}, duties=new_duties)
        self.source_update(routed, payload={**routed.payload, "to": self.other_operator, "responsibility": metadata})
        with self.assertRaises(responsibility.ResponsibilitySourceError):
            self.commit(routed)  # Original arguments no longer match staged metadata.
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(responsibility.ResponsibilityConflict):
                self.apply(self.app, routed, duties=new_duties)
        self.assertEqual(self.history(another), history)

        # One mutable, unanchored source cannot be rebound to another parent.
        origin = self.new_appeal()
        consumed, _ = self.opened(origin)
        destination = self.new_appeal(member=origin.member, concerns=origin.concerns)
        self.source_update(consumed, payload={**consumed.payload, "appeal_id": destination.appeal})
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(responsibility.ResponsibilityConflict):
                self.apply(self.app, consumed, appeal_id=destination.appeal)
        self.assertEqual(len(self.history(origin)), 1)
        self.assertEqual(self.history(destination), [])

    def test_source_share_lock_survives_successful_savepoint_release_until_outer_commit(self):
        appeal = self.new_appeal()
        source = self.transition(appeal)

        def mutate(conn):
            with tenant_transaction(conn, tenant_id=self.tenant):
                return conn.execute("UPDATE spine.event_staging SET created_at=created_at+interval '1 second' "
                                    "WHERE tenant_id=%s AND staging_id=%s", (self.tenant, source.staging)).rowcount

        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.app.transaction():
                self.apply(self.app, source)
            job = self.start(mutate, admin=True)
            self.wait_blocked(job, self.app)
            self.assertEqual(self.history(appeal), [])
        self.assertEqual(self.finish(job), 1)
        with self.assertRaises(responsibility.ResponsibilityConflict):
            self.commit(source)
        self.assertEqual(len(self.history(appeal)), 1)


if __name__ == "__main__":
    raise SystemExit("Prepared only: use the root-reviewed owned PostgreSQL harness")
