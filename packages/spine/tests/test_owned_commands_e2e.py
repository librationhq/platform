"""The owned command path out of process: a uvicorn subprocess serving the real
app on the worker database, killed, terminated, cut off and restored.

Witnesses W29-W36 of unit OC-1. A crash is a real `pg_terminate_backend` of
the serving backend while it waits on a lock a side connection holds, or a
signal to the server process; a lost COMMIT acknowledgement is a stdlib TCP
proxy (`LossyProxy`, test-side only) that forwards the COMMIT and drops the
reply; the restore is `pg_dump` and `pg_restore` inside the worker container.
W29-W35 and W36's open-campus arm end by reading the database: the effect
and the command row exist together or not at all. W36's closed-campus arm
ends on its two 404 answers.
"""
import json
import os
import pathlib
import signal
import socket
import subprocess
import sys
import threading
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402

from packages.spine.api.session import (  # noqa: E402
    SESSION_COOKIE, mint_token)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_owned_commands import (  # noqa: E402
    CLOSED, PW, TENANT, OwnedDb, seed)

REPO = pathlib.Path(__file__).resolve().parents[3]
SECRET = "owned-commands-test-secret"


class LossyProxy:
    """A TCP proxy to PostgreSQL that, when armed, forwards the next client
    packet carrying COMMIT and then closes both sides without relaying the
    server's reply. Test-side only."""

    def __init__(self, upstream_port):
        self.upstream = ("127.0.0.1", upstream_port)
        self.listener = socket.socket()
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen(64)
        self.port = self.listener.getsockname()[1]
        self.armed = threading.Event()
        self.fired = threading.Event()
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            try:
                client, _ = self.listener.accept()
            except OSError:
                return
            server = socket.create_connection(self.upstream)
            cut = threading.Event()  # this connection's reply is dropped
            threading.Thread(target=self._pump,
                             args=(client, server, True, cut),
                             daemon=True).start()
            threading.Thread(target=self._pump,
                             args=(server, client, False, cut),
                             daemon=True).start()

    def _pump(self, src, dst, upward, cut):
        try:
            while True:
                data = src.recv(65536)
                if not data:
                    break
                if not upward and cut.is_set():
                    break  # the server's reply to COMMIT is never relayed
                if upward and self.armed.is_set() and b"COMMIT\x00" in data:
                    self.armed.clear()
                    cut.set()
                    self.fired.set()
                    dst.sendall(data)
                    time.sleep(0.5)  # the server commits; its reply is lost
                    break
                dst.sendall(data)
        except OSError:
            pass
        for s in (src, dst):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            s.close()

    def close(self):
        self.listener.close()


class OwnedProcess(OwnedDb):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        seed(cls)

    def serve(self, dsn=None, tenant=TENANT):
        """A uvicorn child on its own inherited socket; returns (child,
        base_url)."""
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        port = listener.getsockname()[1]
        env = dict(os.environ, SPINE_DATABASE_URL=dsn or db_util.DSN,
                   SPINE_TENANT_ID=tenant, SPINE_SESSION_SECRET=SECRET,
                   PYTHONPATH=str(REPO))
        child = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "packages.spine.api.app:app",
             "--fd", str(listener.fileno()), "--no-access-log"],
            cwd=REPO, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            pass_fds=(listener.fileno(),))
        self.addCleanup(self.reap, child)
        base = f"http://127.0.0.1:{port}"
        deadline = time.monotonic() + 30
        while True:
            self.assertIsNone(child.poll())
            try:
                if httpx.get(base + "/healthz", timeout=2).status_code == 200:
                    break
            except httpx.TransportError:
                pass
            self.assertLess(time.monotonic(), deadline)
            time.sleep(0.05)
        listener.close()
        return child, base

    @staticmethod
    def reap(child):
        if child.poll() is None:
            child.kill()
            child.wait(10)

    def http(self, base, handle="ops-avery", timeout=10):
        op = self.ops[handle]
        c = httpx.Client(base_url=base, timeout=timeout, trust_env=False)
        c.cookies.set(SESSION_COOKIE, mint_token(op.operator_id,
                                                 op.tenant_id))
        self.addCleanup(c.close)
        return c

    def post(self, client, operation, body):
        return client.post(f"/api/console/commands/{operation}",
                           content=json.dumps(body).encode())

    def terminate_waiter(self, side, needle, budget=5.0):
        """Terminates the backend that waits on a lock and whose query
        carries `needle`; True when one was terminated."""
        deadline = time.monotonic() + budget
        while time.monotonic() < deadline:
            row = side.execute(
                "SELECT pid FROM pg_stat_activity WHERE wait_event_type = "
                "'Lock' AND query LIKE %s AND pid <> pg_backend_pid()",
                (f"%{needle}%",)).fetchone()
            if row:
                return side.execute("SELECT pg_terminate_backend(%s)",
                                    (row[0],)).fetchone()[0]
            time.sleep(0.002)
        return False

    def effect_and_row(self, body, literal):
        rows = self.commands(command_id=body["command_id"])
        sealed = [r[0] for r in self.staged(body["card_id"])].count(literal)
        return len(rows), sealed

    def crash_while(self, lock_sql, params, needle, body, base,
                    operation="ratify"):
        side = psycopg.connect(db_util.DSN, autocommit=True)
        killer = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            side.execute("BEGIN")
            side.execute(lock_sql, params)
            answer = []
            t = threading.Thread(target=lambda: answer.append(
                self.post(self.http(base), operation, body)))
            t.start()
            terminated = self.terminate_waiter(killer, needle)
            t.join(20)
        finally:
            side.execute("ROLLBACK")
            side.close()
            killer.close()
        return terminated, answer

    def test_crash_before_claim_leaves_nothing(self):
        """W29: the backend dies waiting for the command's advisory lock:
        nothing exists, and the retry acts once."""
        child, base = self.serve()
        body = self.scenario("ratify")
        key = f"operator-command:{TENANT}:{body['command_id']}"
        terminated, _ = self.crash_while(
            "SELECT pg_advisory_xact_lock(hashtext(%s))", (key,),
            "pg_advisory_xact_lock", body, base)
        self.assertTrue(terminated)
        self.assertEqual(self.effect_and_row(body, "claim.ratified"), (0, 0))
        r = self.post(self.http(base), "ratify", body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.effect_and_row(body, "claim.ratified"), (1, 1))

    def test_crash_after_claim_before_domain_write_leaves_nothing(self):
        """W30: the backend dies holding the claim, waiting on the card:
        nothing exists, and the retry acts once."""
        child, base = self.serve()
        body = self.scenario("ratify")
        terminated, _ = self.crash_while(
            "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s "
            "FOR UPDATE", (TENANT, body["card_id"]), "spine.cards", body,
            base)
        self.assertTrue(terminated)
        self.assertEqual(self.effect_and_row(body, "claim.ratified"), (0, 0))
        r = self.post(self.http(base), "ratify", body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.effect_and_row(body, "claim.ratified"), (1, 1))

    def test_crash_after_domain_write_before_outcome_leaves_nothing(self):
        """W31: the backend dies after the writer staged its seal, waiting to
        write the outcome: neither exists, and the retry acts once."""
        child, base = self.serve()
        body = self.scenario("ratify")
        terminated, _ = self.crash_while(
            "LOCK TABLE spine.operator_commands IN SHARE MODE", (),
            "INSERT INTO spine.operator_commands", body, base)
        self.assertTrue(terminated)
        self.assertEqual(self.effect_and_row(body, "claim.ratified"), (0, 0))
        r = self.post(self.http(base), "ratify", body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.effect_and_row(body, "claim.ratified"), (1, 1))

    def test_lost_commit_ack_503_unknown_then_get_resolves(self):
        """W32: COMMIT reaches the server and its reply is lost: the answer
        is 503 outcome unknown, and GET then reads the committed outcome."""
        proxy = LossyProxy(db_util.PORT)
        self.addCleanup(proxy.close)
        dsn = db_util.DSN.replace(f":{db_util.PORT}/", f":{proxy.port}/")
        child, base = self.serve(dsn=dsn)
        body = self.scenario("notice-resolve")
        client = self.http(base)
        proxy.armed.set()
        r = self.post(client, "notice-resolve", body)
        self.assertTrue(proxy.fired.is_set())
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()["detail"], "Command outcome unknown. Check "
                         "this command's outcome before acting again.")
        g = client.get(f"/api/console/commands/{body['command_id']}")
        self.assertEqual((g.status_code, g.json()["state"]), (200, "done"),
                         g.text)
        self.assertEqual(self.effect_and_row(body, "notice.resolved"),
                         (1, 1))

    def test_shutdown_mid_command_completes_or_aborts_whole_then_retry_once(
            self):
        """W33: SIGTERM and SIGKILL reach the server while a command waits on
        its card: it completes or aborts whole, and the retry acts once."""
        for sig in (signal.SIGTERM, signal.SIGKILL):
            child, base = self.serve()
            body = self.scenario("ratify")
            side = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                side.execute("BEGIN")
                side.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                             "AND card_id = %s FOR UPDATE",
                             (TENANT, body["card_id"]))
                t = threading.Thread(target=lambda: self._swallow(
                    self.post, self.http(base, timeout=5), "ratify", body))
                t.start()
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline and not side.execute(
                        "SELECT 1 FROM pg_stat_activity WHERE "
                        "wait_event_type = 'Lock' AND query LIKE "
                        "'%%spine.cards%%'").fetchone():
                    time.sleep(0.002)
                child.send_signal(sig)
                child.wait(15)
                t.join(15)
            finally:
                side.execute("ROLLBACK")
                side.close()
            rows, sealed = self.effect_and_row(body, "claim.ratified")
            self.assertEqual(rows, sealed, sig)
            self.assertIn(rows, (0, 1), sig)
            child2, base2 = self.serve()
            r = self.post(self.http(base2), "ratify", body)
            self.assertEqual(r.status_code, 200, (sig, r.text))
            self.assertEqual(self.effect_and_row(body, "claim.ratified"),
                             (1, 1), sig)
            self.reap(child2)

    @staticmethod
    def _swallow(fn, *args):
        try:
            fn(*args)
        except httpx.HTTPError:
            pass

    def test_client_disconnect_mid_command_commits_or_aborts_whole(self):
        """W34: the client gives up while the command waits to write its
        outcome, then that backend dies: the effect and the outcome row
        exist together or not at all, and the retry acts once."""
        child, base = self.serve()
        body = self.scenario("ratify")
        side = psycopg.connect(db_util.DSN, autocommit=True)
        killer = psycopg.connect(db_util.DSN, autocommit=True)
        gave_up = []
        try:
            side.execute("BEGIN")
            side.execute("LOCK TABLE spine.operator_commands IN SHARE MODE")

            def press():
                try:
                    self.post(self.http(base, timeout=0.1), "ratify", body)
                except httpx.TimeoutException:
                    gave_up.append(True)
            t = threading.Thread(target=press)
            t.start()
            t.join(10)  # the client has given up; the server still runs
            self.terminate_waiter(killer, "INSERT INTO spine.operator_commands",
                                  budget=1.0)
        finally:
            side.execute("ROLLBACK")
            side.close()
            killer.close()
        time.sleep(0.5)
        self.assertEqual(gave_up, [True])
        rows, sealed = self.effect_and_row(body, "claim.ratified")
        self.assertEqual(rows, sealed)
        r = self.post(self.http(base), "ratify", body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.effect_and_row(body, "claim.ratified"), (1, 1))

    def test_restore_then_replay_acts_at_most_once(self):
        """W35: dump after command A, run B, restore the dump into a fresh
        database, replay A (stored, no new seal) and B (acts once)."""
        child, base = self.serve()
        a = self.scenario("ratify")
        b = dict(a, command_id=str(uuid.uuid4()))
        client = self.http(base)
        self.assertEqual(self.post(client, "ratify", a).status_code, 200)
        dump = subprocess.run(
            ["docker", "exec", db_util.CONTAINER, "pg_dump", "-U",
             "postgres", "-Fc", "postgres"], capture_output=True, timeout=300)
        self.assertEqual(dump.returncode, 0, dump.stderr[-500:])
        self.assertEqual(self.post(client, "ratify", b).status_code, 200)
        name = f"restored_{uuid.uuid4().hex[:8]}"
        made = subprocess.run(["docker", "exec", db_util.CONTAINER,
                               "createdb", "-U", "postgres", name],
                              capture_output=True, timeout=60)
        self.assertEqual(made.returncode, 0, made.stderr)
        subprocess.run(["docker", "exec", "-i", db_util.CONTAINER,
                        "pg_restore", "-U", "postgres", "-d", name],
                       input=dump.stdout, capture_output=True, timeout=300)
        dsn = db_util.DSN.rsplit("/", 1)[0] + "/" + name
        child2, base2 = self.serve(dsn=dsn)
        again = self.http(base2)
        ra = self.post(again, "ratify", a)
        rb = self.post(again, "ratify", b)
        self.assertEqual((ra.status_code, rb.status_code), (200, 200),
                         rb.text)
        with psycopg.connect(dsn, autocommit=True) as r:
            literals = [x[0] for x in r.execute(
                "SELECT literal FROM spine.event_staging WHERE tenant_id = "
                "%s AND card_id = %s", (TENANT, a["card_id"])).fetchall()]
            rows = r.execute("SELECT count(*) FROM spine.operator_commands "
                             "WHERE tenant_id = %s AND card_id = %s",
                             (TENANT, a["card_id"])).fetchone()[0]
        self.assertEqual(literals.count("claim.ratified"), 1, literals)
        self.assertEqual(literals.count("claim.reratified"), 1, literals)
        self.assertEqual(rows, 2)

    def test_documented_flow_stranger_on_the_fictional_campus(self):
        """W36: the documented flow through the real server: sign in on the
        synthetic campus, resolve a notice, replay it, read it; on a campus
        that is not synthetic both routes answer 404."""
        child, base = self.serve()
        c = httpx.Client(base_url=base, timeout=10, trust_env=False)
        self.addCleanup(c.close)
        login = c.post("/api/console/session/login",
                       json={"handle": "ops-avery", "password": PW})
        self.assertEqual(login.status_code, 200, login.text)
        body = self.scenario("notice-resolve")
        r1 = self.post(c, "notice-resolve", body)
        r2 = self.post(c, "notice-resolve", body)
        self.assertEqual((r1.status_code, r2.status_code), (200, 200))
        self.assertEqual(r1.json(), r2.json())
        g = c.get(f"/api/console/commands/{body['command_id']}")
        self.assertEqual((g.status_code, g.json()), (200, r1.json()))
        self.assertEqual(self.effect_and_row(body, "notice.resolved"),
                         (1, 1))
        closed_child, closed_base = self.serve(tenant=CLOSED)
        k = httpx.Client(base_url=closed_base, timeout=10, trust_env=False)
        self.addCleanup(k.close)
        self.assertEqual(k.post("/api/console/session/login", json={
            "handle": "ops-casey", "password": PW}).status_code, 200)
        shut = self.scenario("notice-resolve", tenant=CLOSED)
        r = self.post(k, "notice-resolve", shut)
        g = k.get(f"/api/console/commands/{shut['command_id']}")
        for answer in (r, g):
            self.assertEqual((answer.status_code, answer.json()),
                             (404, {"detail": "Command unavailable."}))


if __name__ == "__main__":
    unittest.main()
