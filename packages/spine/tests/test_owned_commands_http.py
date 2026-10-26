"""The owned command routes through the real app (`packages.spine.api.app`).

Witnesses W15-W28 of unit OC-1: the closed readiness, legacy serving beside
it, the lost response, the replay, tenancy, the failure answers, the guard
before the body, operator isolation, input refusals, the enumerated but
unbuilt operation, and the whitespace belts against legacy.
"""
import json
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from contextlib import contextmanager
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api import operator_commands as api  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_owned_commands import (  # noqa: E402
    CLOSED, RIVAL, TENANT, OwnedDb, _replace, seed)
from packages.spine.triage import operator_commands as oc  # noqa: E402

UNAVAILABLE = {"detail": "Command unavailable."}
NOWHERE = "postgresql://postgres:test@127.0.0.1:1/postgres"


@contextmanager
def tenant_env(tenant):
    before = os.environ["SPINE_TENANT_ID"]
    os.environ["SPINE_TENANT_ID"] = tenant
    try:
        yield
    finally:
        os.environ["SPINE_TENANT_ID"] = before


class OwnedRoutes(OwnedDb):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        seed(cls)

    def post(self, client, operation, body):
        return client.post(f"/api/console/commands/{operation}",
                           content=json.dumps(body).encode())

    def test_closed_readiness_404_before_any_command_read(self):
        """W15: with the command table held ACCESS EXCLUSIVE, a closed
        campus is refused within a second, by POST and by GET."""
        body = self.scenario("ratify", tenant=CLOSED)
        side = psycopg.connect(db_util.DSN, autocommit=True)
        side.execute("BEGIN")
        side.execute("LOCK TABLE spine.operator_commands IN ACCESS "
                     "EXCLUSIVE MODE")
        release = threading.Timer(3.0, lambda: side.execute("ROLLBACK"))
        release.start()
        try:
            with tenant_env(CLOSED):
                client = self.client("ops-casey")
                t0 = time.monotonic()
                r = self.post(client, "ratify", body)
                post_s = time.monotonic() - t0
                t0 = time.monotonic()
                g = client.get(f"/api/console/commands/{body['command_id']}")
                get_s = time.monotonic() - t0
        finally:
            release.join()
            side.close()
        self.assertEqual((r.status_code, r.json()), (404, UNAVAILABLE))
        self.assertEqual((g.status_code, g.json()), (404, UNAVAILABLE))
        self.assertLess(post_s, 1.0)
        self.assertLess(get_s, 1.0)

    def test_closed_readiness_404_for_non_synthetic_tenant(self):
        """W16: on a campus that is not synthetic both routes answer 404
        "Command unavailable." and nothing is written."""
        body = self.scenario("ratify", tenant=CLOSED)
        with tenant_env(CLOSED):
            client = self.client("ops-casey")
            r = self.post(client, "ratify", body)
            g = client.get(f"/api/console/commands/{body['command_id']}")
        self.assertEqual((r.status_code, r.json()), (404, UNAVAILABLE))
        self.assertEqual((g.status_code, g.json()), (404, UNAVAILABLE))
        self.assertEqual(self.commands(tenant=CLOSED), [])
        self.assertEqual(self.staged(body["card_id"], tenant=CLOSED), [])

    def test_legacy_routes_still_serve_while_owned_closed(self):
        """W17 (A5): with the owned path closed, all six legacy routes
        still act."""
        with tenant_env(CLOSED):
            client = self.client("ops-casey")
            for operation in sorted(oc._DISPATCH):
                body = self.scenario(operation, tenant=CLOSED)
                self.assertEqual(self.post(client, operation,
                                           body).status_code, 404)
                r = self.legacy(client, operation, body)
                self.assertEqual(r.status_code, 200, (operation, r.text))

    def test_lost_response_fresh_client_reads_outcome_once(self):
        """W18: after a lost response a fresh client reads the stored
        outcome, done or refused, and reading it acts on nothing."""
        refused = self.scenario("ratify", refused=True)
        done = self.scenario("notice-resolve")
        self.post(self.client(), "ratify", refused)
        self.post(self.client(), "notice-resolve", done)
        fresh = self.client()
        g = fresh.get(f"/api/console/commands/{refused['command_id']}")
        self.assertEqual(g.status_code, 200, g.text)
        self.assertEqual((g.json()["state"], g.json()["result"]["status"]),
                         ("refused", 409))
        g2 = fresh.get(f"/api/console/commands/{done['command_id']}")
        self.assertEqual((g2.status_code, g2.json()["state"]), (200, "done"))
        self.assertEqual(
            [r[0] for r in self.staged(done["card_id"])].count(
                "notice.resolved"), 1)

    def test_replay_same_command_id_acts_once_actor_from_session(self):
        """W19: a re-POST of one command answers the same 200 and acts
        once, in the session's name."""
        body = self.scenario("notice-resolve")
        client = self.client()
        r1 = self.post(client, "notice-resolve", body)
        r2 = self.post(client, "notice-resolve", body)
        self.assertEqual((r1.status_code, r2.status_code), (200, 200),
                         r2.text)
        self.assertEqual(r1.json(), r2.json())
        seals = [p for lit, p in self.staged(body["card_id"])
                 if lit == "notice.resolved"]
        self.assertEqual(len(seals), 1)
        self.assertIn("ops-avery", json.dumps(seals[0]))

    def test_cross_tenant_command_id_and_target_flat_404(self):
        """W20: another campus's command id, card and target are flat 404s
        that write no row; the outcome read filters on the tenant
        itself; every row written names its subject."""
        theirs = self.scenario("notice-resolve", tenant=RIVAL)
        got = self.submit("notice-resolve", theirs, handle="ops-rowan",
                          tenant=RIVAL)
        self.assertEqual(got.state, "done")
        client = self.client()
        g = client.get(f"/api/console/commands/{theirs['command_id']}")
        self.assertEqual((g.status_code, g.json()), (404, UNAVAILABLE))
        mine = self.scenario("notice-resolve")
        rival_card = self.card("active", tenant=RIVAL)
        self.audience(rival_card, tenant=RIVAL)
        r = self.post(client, "notice-resolve",
                      dict(mine, notice_id=self.notice(rival_card,
                                                       tenant=RIVAL)))
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (404, console_api._FLAT_MISS_NOTICE))
        r = self.post(client, "ratify", self.scenario("ratify") | {
            "card_id": self.card(tenant=RIVAL)})
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (404, console_api._FLAT_MISS))
        self.assertEqual(self.commands(command_id=mine["command_id"]), [])
        with self.open_conn() as c:
            self.assertIsNone(oc.outcome(
                c, tenant_id=TENANT, operator_id=self.ops["ops-rowan"]
                .operator_id, command_id=theirs["command_id"]))
        # the subject_kind arm
        r = self.post(client, "notice-resolve", mine)
        self.assertEqual(r.status_code, 200, r.text)
        row = self.commands(command_id=mine["command_id"])[0]
        self.assertEqual((row[3], str(row[4]), row[5]),
                         ("notice", mine["card_id"], mine["notice_id"]))

    def test_db_unavailable_503_not_done_cause_logged(self):
        """W21: a database that cannot be reached is 503 not done, never a
        500; the cause is chained and logged by class, no row value."""
        body = self.scenario("ratify", reason="Zq6648-w21-reason")

        @contextmanager
        def unreachable():
            with psycopg.connect(NOWHERE, connect_timeout=2) as c:
                yield c
        with mock.patch.object(api, "_conn", unreachable):
            r = self.post(self.client(), "ratify", body)
            request = oc.parse("ratify", json.dumps(body).encode())
            with self.assertLogs("packages.spine.triage.operator_commands",
                                 "WARNING") as logs:
                with self.assertRaises(oc.NotDone) as caught:
                    api._post("ratify", json.dumps(body).encode(),
                              self.ops["ops-avery"])
        self.assertIsNotNone(request)
        self.assertEqual((r.status_code, r.json()),
                         (503, {"detail": api.NOT_DONE}))
        self.assertIsInstance(caught.exception.__cause__,
                              psycopg.OperationalError)
        text = "\n".join(logs.output)
        self.assertIn("OperationalError", text)
        for value in (body["card_id"], body["command_id"], body["reason"]):
            self.assertNotIn(value, text)
        self.assertEqual(self.commands(command_id=body["command_id"]), [])

    def test_lock_timeout_or_deadlock_is_503_not_done_never_409(self):
        """W22: a lock timeout, a cancelled statement and a deadlock are
        503 not done, never a 409 refusal, and nothing is stored."""
        body = self.scenario("ratify")
        side = psycopg.connect(db_util.DSN, autocommit=True)
        side.execute("BEGIN")
        side.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                     "card_id = %s FOR UPDATE", (TENANT, body["card_id"]))
        try:
            r = self.post(self.client(), "ratify", body)
        finally:
            side.execute("ROLLBACK")
            side.close()
        self.assertEqual((r.status_code, r.json()),
                         (503, {"detail": api.NOT_DONE}))
        for cls in (psycopg.errors.DeadlockDetected,
                    psycopg.errors.QueryCanceled):
            other = self.scenario("ratify")

            def raising(conn, _cls=cls, **kw):
                raise _cls("injected")
            restore = _replace("ratify", write=raising)
            try:
                r = self.post(self.client(), "ratify", other)
            finally:
                restore()
            self.assertEqual(r.status_code, 503, (cls, r.text))
            self.assertEqual(self.commands(command_id=other["command_id"]),
                             [])
        self.assertEqual(self.commands(command_id=body["command_id"]), [])

    def test_every_owned_route_401_before_parse(self):
        """W23: without a session every owned route answers the guard's 401,
        whatever the operation or body."""
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        bare = TestClient(app)
        for operation in sorted(oc.ENUMERATED) + ["no-such-act"]:
            r = bare.post(f"/api/console/commands/{operation}",
                          content=b"{not json")
            self.assertEqual(r.status_code, 401, (operation, r.text))
        r = bare.get(f"/api/console/commands/{uuid.uuid4()}")
        self.assertEqual(r.status_code, 401)
        r = bare.get("/api/console/commands/not-a-uuid")
        self.assertEqual(r.status_code, 401)

    def test_other_operator_outcome_is_flat_404(self):
        """W24: another operator's command id is a flat 404 to GET and to a
        POST of the same body; nothing is written or disclosed."""
        body = self.scenario("ratify", refused=True)
        self.post(self.client("ops-avery"), "ratify", body)
        other = self.client("ops-blake")
        g = other.get(f"/api/console/commands/{body['command_id']}")
        r = self.post(other, "ratify", body)
        self.assertEqual((g.status_code, g.json()), (404, UNAVAILABLE))
        self.assertEqual((r.status_code, r.json()), (404, UNAVAILABLE))
        self.assertEqual(len(self.commands(command_id=body["command_id"])),
                         1)

    def test_body_actor_field_is_422(self):
        """W25: a body that names an actor is refused, nothing written."""
        client = self.client()
        for field in ("actor_ref", "operator_id", "handle"):
            body = self.scenario("ratify") | {field: "ops-blake"}
            r = self.post(client, "ratify", body)
            self.assertEqual((r.status_code, r.json()),
                             (422, {"detail": api.INVALID}), field)
            self.assertEqual(self.commands(command_id=body["command_id"]),
                             [])

    def test_bad_input_422_no_database_touch_no_store_headers(self):
        """W26: bad input is 422 "Invalid command input." before any
        connection (the database URL points nowhere), with no-store."""
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        app.dependency_overrides[require_operator] = \
            lambda: self.ops["ops-avery"]
        before = os.environ["SPINE_DATABASE_URL"]
        os.environ["SPINE_DATABASE_URL"] = NOWHERE
        try:
            client = TestClient(app)
            body = self.scenario("notice-resolve")
            dup = json.dumps(body)[:-1] + ', "reason": "again"}'
            for raw in (b"{", dup.encode(),
                        json.dumps(dict(body, card_id=5)).encode()):
                r = client.post("/api/console/commands/notice-resolve",
                                content=raw)
                self.assertEqual((r.status_code, r.json()),
                                 (422, {"detail": api.INVALID}), raw)
                self.assertEqual(r.headers.get("cache-control"), "no-store")
            g = client.get("/api/console/commands/not-a-uuid")
            self.assertEqual((g.status_code, g.json()),
                             (422, {"detail": api.INVALID}))
            self.assertEqual(g.headers.get("cache-control"), "no-store")
        finally:
            os.environ["SPINE_DATABASE_URL"] = before
            app.dependency_overrides.clear()

    def test_enumerated_operation_without_dispatch_is_404_command_unavailable_and_reads_nothing(self):  # noqa: E501
        """W27 (C-2): an operation the schema admits but nothing performs is
        404 "Command unavailable." before any connection."""
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        unbuilt = sorted(oc.ENUMERATED - set(oc._DISPATCH))
        self.assertEqual(len(unbuilt), 25)
        app.dependency_overrides[require_operator] = \
            lambda: self.ops["ops-avery"]
        before = os.environ["SPINE_DATABASE_URL"]
        os.environ["SPINE_DATABASE_URL"] = NOWHERE
        try:
            client = TestClient(app)
            body = self.scenario("ratify")
            for operation in unbuilt:
                r = self.post(client, operation, body)
                self.assertEqual((r.status_code, r.json()),
                                 (404, UNAVAILABLE), operation)
        finally:
            os.environ["SPINE_DATABASE_URL"] = before
            app.dependency_overrides.clear()

    def test_owned_422_belts_equal_legacy_for_the_same_body(self):
        """W28: a whitespace-only reason gets the same 422 sentence from the
        owned and the legacy discharge and notice-resolve."""
        client = self.client()
        for operation in ("audience-discharge", "notice-resolve"):
            body = self.scenario(operation, reason="   ")
            owned = self.post(client, operation, body)
            legacy = self.legacy(client, operation, body)
            self.assertEqual(legacy.status_code, 422, legacy.text)
            self.assertEqual((owned.status_code, owned.json()),
                             (422, legacy.json()), operation)
            self.assertEqual(self.commands(command_id=body["command_id"]),
                             [])


if __name__ == "__main__":
    unittest.main()
