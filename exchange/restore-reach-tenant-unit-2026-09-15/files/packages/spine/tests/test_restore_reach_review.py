"""Real PostgreSQL witnesses for the R6 last-inch HTTP precondition."""
import os
import threading
import time
import unittest
import uuid
from unittest.mock import patch

import psycopg

from packages.spine.api import session
from packages.spine.notify import restore_reach
from packages.spine.tests import db_util
from packages.spine.tests import test_console_escalations as fixtures
from packages.spine.tests.test_console_escalations import T1


class RestoreReachReview(unittest.TestCase):
    # Reuse real assess/approve/delivery/open fixtures without inheriting an
    # unrelated test population. No SQL outcome or authentication is mocked.
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        fixtures.prepare_escalations_fixture(cls)
    tearDownClass = classmethod(fixtures.Escalations.tearDownClass.__func__)
    _notice = fixtures.Escalations._notice
    _row = fixtures.Escalations._row
    _a_task_on_the_seat = fixtures.Escalations._a_task_on_the_seat
    _sign_in = fixtures.Escalations._sign_in
    _task_row = fixtures.Escalations._task_row
    _staged = fixtures.Escalations._staged

    def setUp(self):
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        self._sign_in()

    def _task(self):
        return self._a_task_on_the_seat("review-" + uuid.uuid4().hex)

    def _review(self, task, reason="Reached by the residence desk"):
        result = self.client.post(
            f"/api/console/escalations/{task}/resolve-review",
            json={"reason": reason})
        self.assertEqual(result.status_code, 200, result.text)
        return result.json()

    def _close(self, task, review, **changes):
        return self.client.post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": review["reason"],
                  "review_commitment": review["commitment"], **changes})

    def _unchanged(self, task):
        self.assertEqual(self._task_row(task), (None, None, None))
        self.assertEqual(self._staged(task), [])

    def test_review_is_read_only_and_unchanged_confirmation_closes_once(self):
        task = self._task()
        reviewed = self._review(task, "  Reached by the residence desk  ")
        self.assertEqual(set(reviewed), {"task", "actor", "reason", "commitment"})
        self.assertEqual(reviewed["actor"],
                         self.client.get("/api/console/session/whoami").json())
        listed = self.client.get("/api/console/escalations").json()["escalations"]
        self.assertEqual(reviewed["task"], next(t for t in listed if t["task_id"] == task))
        self.assertEqual(reviewed["reason"], "Reached by the residence desk")
        self._unchanged(task)
        result = self._close(task, reviewed)
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()["resolved_by"], reviewed["actor"]["handle"])
        events = self._staged(task)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["resolved_reason"], reviewed["reason"])
        second = self._close(task, reviewed)
        self.assertEqual(second.status_code, 409, second.text)
        self.assertIn("already closed", second.text)
        self.assertEqual(self._staged(task), events)

    def test_material_task_and_notice_changes_refuse_without_writing(self):
        for table, field, expression in (
                ("restore_reach_tasks", "high_need", "NOT high_need"),
                ("restore_reach_tasks", "member_ref", "member_ref || '-changed'"),
                ("notices", "owner_ref", "'r-okafor'"),
                ("notices", "urgency", "'critical'")):
            with self.subTest(field=field):
                task = self._task()
                reviewed = self._review(task)
                key = "task_id" if table == "restore_reach_tasks" else "notice_id"
                value = task if key == "task_id" else reviewed["task"]["notice_id"]
                with self.conn.cursor() as cur:
                    cur.execute(f"UPDATE spine.{table} SET {field} = {expression} "
                                f"WHERE tenant_id = %s AND {key} = %s", (T1, value))
                result = self._close(task, reviewed)
                self.assertEqual(result.status_code, 409, result.text)
                self.assertIn("This attempt did not close the task", result.text)
                self._unchanged(task)
                renewed = self._review(task)
                self.assertNotEqual(renewed["commitment"], reviewed["commitment"])
                self.assertEqual(self._close(task, renewed).status_code, 200)

    def test_changed_reason_task_or_forged_commitment_refuses(self):
        task, other = self._task(), self._task()
        reviewed = self._review(task)
        for target, changes in ((task, {"reason": "A different account"}),
                                (other, {}),
                                (task, {"review_commitment": "0" * 64})):
            with self.subTest(target=target, changes=changes):
                result = self._close(target, reviewed, **changes)
                self.assertEqual(result.status_code, 409, result.text)
                self._unchanged(target)

    def test_cookie_actor_change_is_not_silently_reattributed(self):
        task = self._task()
        reviewed = self._review(task)
        self._sign_in("ops-lead")
        result = self._close(task, reviewed)
        self.assertEqual(result.status_code, 409, result.text)
        self._unchanged(task)
        renewed = self._review(task)
        self.assertEqual(renewed["actor"]["handle"], "ops-lead")
        self.assertEqual(self._close(task, renewed).status_code, 200)

    def test_directory_change_and_key_rotation_invalidate_review(self):
        task = self._task()
        reviewed = self._review(task)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET display_name = 'Revised Seat' "
                        "WHERE tenant_id = %s AND handle = 'dean-rivera'", (T1,))
        try:
            self.assertEqual(self._close(task, reviewed).status_code, 409)
            self._unchanged(task)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.operators SET display_name = 'Dean Rivera' "
                            "WHERE tenant_id = %s AND handle = 'dean-rivera'", (T1,))
        os.environ["SPINE_SESSION_SECRET"] = "rotated-fictional-test-key"
        self._sign_in()
        self.assertEqual(self._close(task, reviewed).status_code, 409)
        self._unchanged(task)

    def test_same_principal_reauthentication_keeps_current_context_review(self):
        # This is a principal/context commitment, not a token-epoch grant.
        task = self._task()
        reviewed = self._review(task)
        replacement = session.mint_token(reviewed["actor"]["operator_id"], T1,
                                         now=int(time.time()) - 60)
        self.client.cookies.clear()
        self.client.cookies.set(session.SESSION_COOKIE, replacement)
        self.assertEqual(self._close(task, reviewed).status_code, 200)

    def test_authentication_expiry_and_disabled_seat_still_refuse(self):
        task = self._task()
        reviewed = self._review(task)
        self.client.cookies.clear()
        for route in ("resolve-review", "resolve"):
            response = self.client.post(
                f"/api/console/escalations/{task}/{route}",
                json={"reason": reviewed["reason"], **(
                    {"review_commitment": reviewed["commitment"]} if route == "resolve" else {})})
            self.assertEqual(response.status_code, 401, response.text)
        expired = session.mint_token(reviewed["actor"]["operator_id"], T1, now=1)
        self.client.cookies.set(session.SESSION_COOKIE, expired)
        self.assertEqual(self._close(task, reviewed).status_code, 401)
        self._sign_in()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET active = false WHERE "
                        "tenant_id = %s AND handle = 'dean-rivera'", (T1,))
        try:
            self.assertEqual(self._close(task, reviewed).status_code, 401)
            self._unchanged(task)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.operators SET active = true WHERE "
                            "tenant_id = %s AND handle = 'dean-rivera'", (T1,))

    def test_http_cannot_omit_review_or_supply_actor(self):
        task = self._task()
        reviewed = self._review(task)
        for body in ({"reason": reviewed["reason"]},
                     {"reason": reviewed["reason"], "review_commitment": reviewed["commitment"],
                      "resolver_ref": "ops-lead"}):
            response = self.client.post(
                f"/api/console/escalations/{task}/resolve", json=body)
            self.assertEqual(response.status_code, 422, response.text)
            self._unchanged(task)
        self.assertEqual(self.client.post(
            f"/api/console/escalations/{uuid.uuid4()}/resolve-review",
            json={"reason": reviewed["reason"]}).status_code, 404)

    def test_other_campus_target_has_same_flat_miss_and_no_effect(self):
        task = self._task()
        reviewed = self._review(task)
        other = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                        "VALUES (%s,%s,'Fictional Other Campus',true)", (other, "review-" + uuid.uuid4().hex))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "SELECT %s, handle, display_name, password_hash FROM spine.operators "
                        "WHERE tenant_id = %s AND handle = 'dean-rivera' RETURNING operator_id",
                        (other, T1))
            operator_id = str(cur.fetchone()[0])
        os.environ["SPINE_TENANT_ID"] = other
        self.client.cookies.clear()
        self.client.cookies.set(session.SESSION_COOKIE, session.mint_token(operator_id, other))
        try:
            for suffix in ("resolve-review", "resolve"):
                body = {"reason": reviewed["reason"]}
                if suffix == "resolve":
                    body["review_commitment"] = reviewed["commitment"]
                foreign = self.client.post(f"/api/console/escalations/{task}/{suffix}", json=body)
                missing = self.client.post(f"/api/console/escalations/{uuid.uuid4()}/{suffix}", json=body)
                self.assertEqual(foreign.status_code, 404, foreign.text)
                self.assertEqual(foreign.json(), missing.json())
                self.assertNotIn(reviewed["task"]["member_ref"], foreign.text)
            self._unchanged(task)
        finally:
            os.environ["SPINE_TENANT_ID"] = T1

    def test_event_failure_rolls_back_task_close(self):
        task = self._task()
        reviewed = self._review(task)
        with self.conn.cursor() as cur:
            cur.execute("CREATE FUNCTION pg_temp.refuse_review_event() RETURNS trigger "
                        "LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal = 'restore_reach.resolved' "
                        "THEN RAISE EXCEPTION 'fictional staging failure'; END IF; "
                        "RETURN NEW; END $$")
            cur.execute("CREATE TRIGGER review_event_failure BEFORE INSERT ON "
                        "spine.event_staging FOR EACH ROW EXECUTE FUNCTION "
                        "pg_temp.refuse_review_event()")
        try:
            with self.assertRaises(psycopg.errors.RaiseException):
                self._close(task, reviewed)
            self._unchanged(task)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DROP TRIGGER review_event_failure ON spine.event_staging")
        self.assertEqual(self._close(task, reviewed).status_code, 200)

    def test_input_locks_survive_verification_until_atomic_write(self):
        task = self._task()
        reviewed = self._review(task)
        held, release = threading.Event(), threading.Event()
        original = restore_reach.verify_restore_reach_review
        outcome = []

        def verified(*args, **kwargs):
            original(*args, **kwargs)
            held.set()
            if not release.wait(10):
                raise AssertionError("test did not release verification")

        def close():
            try:
                outcome.append(self._close(task, reviewed))
            except BaseException as error:
                outcome.append(error)

        with patch.object(restore_reach, "verify_restore_reach_review", verified):
            thread = threading.Thread(target=close)
            thread.start()
            try:
                self.assertTrue(held.wait(10), "confirmation never acquired review locks")
                with psycopg.connect(db_util.DSN, autocommit=True) as rival:
                    with rival.cursor() as cur:
                        cur.execute("SET lock_timeout = '150ms'")
                        for sql, values in (
                            ("UPDATE spine.restore_reach_tasks SET high_need = NOT high_need "
                             "WHERE task_id = %s", (task,)),
                            ("UPDATE spine.notices SET owner_ref = 'r-okafor' WHERE notice_id = %s",
                             (reviewed["task"]["notice_id"],)),
                            ("UPDATE spine.operators SET active = false WHERE operator_id = %s",
                             (reviewed["actor"]["operator_id"],))):
                            with self.assertRaises(psycopg.errors.LockNotAvailable):
                                cur.execute(sql, values)
            finally:
                release.set()
                thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(len(outcome), 1)
        if isinstance(outcome[0], BaseException):
            raise outcome[0]
        self.assertEqual(outcome[0].status_code, 200, outcome[0].text)
        self.assertEqual(len(self._staged(task)), 1)

    def test_session_expiring_during_actual_lock_wait_cannot_close(self):
        for expires in (False, True):
            with self.subTest(expires=expires):
                self._sign_in()
                task = self._task()
                reviewed = self._review(task)
                clock = [time.time()]
                admitted = threading.Event()
                original_verify = session._verify_token
                calls = []
                outcome = []

                def controlled_verify(token):
                    with patch.object(session.time, "time", return_value=clock[0]):
                        result = original_verify(token)
                    calls.append(result)
                    if len(calls) == 1:
                        admitted.set()
                    return result

                def close():
                    try:
                        outcome.append(self._close(task, reviewed))
                    except BaseException as error:
                        outcome.append(error)

                rival = psycopg.connect(db_util.DSN, autocommit=False)
                thread = threading.Thread(target=close)
                try:
                    with rival.cursor() as cur:
                        cur.execute("SELECT pg_backend_pid()")
                        holder = cur.fetchone()[0]
                        cur.execute("SELECT notice_id FROM spine.notices "
                                    "WHERE notice_id = %s FOR UPDATE",
                                    (reviewed["task"]["notice_id"],))
                    with patch.object(session, "_verify_token", controlled_verify):
                        thread.start()
                        self.assertTrue(admitted.wait(10), "request was never authenticated")
                        deadline = time.monotonic() + 10
                        blocked = False
                        while time.monotonic() < deadline:
                            with self.conn.cursor() as cur:
                                cur.execute("SELECT EXISTS (SELECT 1 FROM pg_stat_activity "
                                            "WHERE %s = ANY(pg_blocking_pids(pid)))", (holder,))
                                blocked = cur.fetchone()[0]
                            if blocked:
                                break
                            time.sleep(0.02)
                        self.assertTrue(blocked, "request never actually waited on the held input lock")
                        self.assertEqual(outcome, [])
                        if expires:
                            clock[0] += session.SESSION_TTL_SECONDS + 1
                        rival.rollback()
                        thread.join(10)
                    self.assertFalse(thread.is_alive())
                    self.assertEqual(len(outcome), 1)
                    if isinstance(outcome[0], BaseException):
                        raise outcome[0]
                    self.assertIsNotNone(calls[0], "request was already expired at entry")
                    self.assertGreaterEqual(len(calls), 2, "no authentication recheck after waiting")
                    self.assertEqual(outcome[0].status_code, 401 if expires else 200,
                                     outcome[0].text)
                    if expires:
                        self._unchanged(task)
                    else:
                        self.assertEqual(len(self._staged(task)), 1)
                finally:
                    rival.rollback()
                    rival.close()
                    if thread.ident is not None:
                        thread.join(10)


if __name__ == "__main__":
    unittest.main()
