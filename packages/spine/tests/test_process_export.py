"""G-J4-b — a real loopback API and worker end at the published CLI.

One received report, not a resolve journey: the mind and both wires stay
unconfigured. The unchanged worker first runs without an authority; the
route refuses its unanchored export (404). Configuring a fixture-only local
TSA lets the worker anchor, and the untouched HTTP bytes reach a separate
verifier process with the CA and independently read producer head pinned.

The missing-authority leg is a CONFIGURATION CONTROL, not a one-hunk
product sabotage, SIGNAL, or S2. E* admission needs a dated doctrine append
and an independent door; this module cannot admit itself. No external
provider, actual send, restricted app-role safety or deployment is proved.

Failure modes written before code: a simulated/dead API; a report absent
from the durable operator read; an absent authority mistaken for proof; a
worker that never folds/anchors; exported bytes failing the published CLI.
Only migration fixtures and the head read use SQL. All claimed actions use
HTTP and unchanged production subprocess entries, never TestClient, beat(),
folding, anchoring or export construction in this process.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import httpx
import psycopg

from packages.spine.tests import db_util
from packages.spine.tests.app_role_fixture import (install_app_login,
                                                   install_fold_login)

REPO = Path(__file__).resolve().parents[3]
VERIFIER = REPO / "verifier" / "verify_libration_export.py"


class ProcessExport(unittest.TestCase):
    def setUp(self):
        # Kept on success AND failure: HTTP bodies, exact argv, child logs,
        # public CA and export. Signing keys live in a separate cleaned dir.
        self.artifacts = Path(tempfile.mkdtemp(prefix="libration-process-export-"))
        print(f"process-export artifacts: {self.artifacts}", flush=True)
        self.env = {"PATH": os.environ["PATH"],
                    "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1"}
        self.docker_env = {**self.env, "DOCKER_HOST": "unix:///var/run/docker.sock"}
        self.commands = []
        self.addCleanup(self._record_commands)
        # Register removal before start_db can acquire its container/volume.
        self.addCleanup(self._stop_db)
        with mock.patch.object(db_util, "_run", self._db_command):
            # Its OWN container, so the loopback binding below is this
            # fixture's.
            db_util.remove_container()
            db_util.start_db()
        app_dsn = install_app_login(self)
        fold_dsn = install_fold_login(self)
        bound = self._db_command(
            "docker", "inspect", "--format", "{{json .HostConfig.PortBindings}}",
            db_util.CONTAINER)
        self.assertEqual(bound.returncode, 0, bound.stderr.decode())
        self.assertEqual(json.loads(bound.stdout)["5432/tcp"],
                         [{"HostIp": "127.0.0.1", "HostPort": str(db_util.PORT)}])
        self.env.update(SPINE_DATABASE_URL=app_dsn,
                        SPINE_TENANT_ID=db_util.TENANT,
                        SPINE_SESSION_SECRET="fictional-process-session-secret")
        self.worker_env = {**self.env, "SPINE_FOLD_DATABASE_URL": fold_dsn}

    def _record_commands(self):
        (self.artifacts / "commands.json").write_text(
            json.dumps(self.commands, indent=2), encoding="utf-8")

    def _db_command(self, *args, stdin=None, timeout=120):
        # The shared fixture publishes on every host interface. Narrow ONLY
        # that exact Docker argument; never substitute a product operation.
        args = list(args)
        if args[:2] == ["docker", "run"]:
            index = args.index("-p") + 1
            self.assertEqual(args[index], f"{db_util.PORT}:5432")
            args[index] = f"127.0.0.1:{db_util.PORT}:5432"
        result = subprocess.run(args, input=stdin, capture_output=True,
                                timeout=timeout, env=self.docker_env)
        self.commands.append({"argv": args, "exit": result.returncode,
                              "stdout": result.stdout.decode(errors="replace"),
                              "stderr": result.stderr.decode(errors="replace")})
        return result

    def _stop_db(self):
        with mock.patch.object(db_util, "_run", self._db_command):
            db_util.remove_container()
        gone = self._db_command("docker", "inspect", db_util.CONTAINER)
        self.assertNotEqual(gone.returncode, 0, "owned database still exists")
        self.assertIn("no such", gone.stderr.decode().lower())

    def _spawn(self, name, argv, *, env=None, pass_fds=()):
        child = None

        def reap():
            if child is not None:
                if child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait(timeout=10)
                self.commands.append({"reaped": name, "pid": child.pid,
                                      "exit": child.returncode})
        self.addCleanup(reap)  # before acquisition, including failed Popen
        output = self.enterContext((self.artifacts / f"{name}.stdout").open("wb"))
        errors = self.enterContext((self.artifacts / f"{name}.stderr").open("wb"))
        self.commands.append({"name": name, "argv": [str(x) for x in argv]})
        child = subprocess.Popen(argv, cwd=REPO, env=env or self.env,
                                 stdin=subprocess.DEVNULL, stdout=output,
                                 stderr=errors, pass_fds=pass_fds)
        return child

    def _said(self, name):
        return "\n".join((self.artifacts / f"{name}.{suffix}").read_text()
                         for suffix in ("stdout", "stderr"))

    def _wait(self, child, name):
        self.assertEqual(child.wait(timeout=120), 0, self._said(name))
        return self._said(name)

    def _get(self, client, path, name, status=200):
        response = client.get(path)
        (self.artifacts / name).write_bytes(response.content)
        self.assertEqual(response.status_code, status, response.text)
        return response

    def _worker(self, name, **authority):
        child = self._spawn(name, [sys.executable, "-m", "packages.spine.worker",
                                   "--once"], env={**self.worker_env, **authority})
        said = self._wait(child, name)
        beats = [json.loads(line.split("beat: ", 1)[1])
                 for line in said.splitlines() if line.startswith("beat: {")]
        self.assertEqual(len(beats), 1, said)
        self.assertEqual(beats[0].get("errors", {}), {}, said)
        self.assertIn("understanding: unconfigured", said)
        self.assertIn("wires unconfigured", said)
        return beats[0], said

    def test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict(self):
        # Reserve and retain the loopback socket through actual readiness.
        # --fd inherits ownership; no pick-free-port/close/rebind window.
        listener = self.enterContext(socket.socket())
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        port = listener.getsockname()[1]
        api = self._spawn("api", [sys.executable, "-m", "uvicorn",
                                 "packages.spine.api.app:app", "--fd",
                                 str(listener.fileno()), "--no-access-log"],
                          pass_fds=(listener.fileno(),))
        client = self.enterContext(httpx.Client(
            base_url=f"http://127.0.0.1:{port}", timeout=3, trust_env=False))
        deadline = time.monotonic() + 30
        while True:
            self.assertIsNone(api.poll(), self._said("api"))
            try:
                ready = client.get("/healthz")
                if ready.status_code == 200 and ready.json() == {"status": "up"}:
                    break
            except httpx.TransportError:
                pass
            self.assertLess(time.monotonic(), deadline, self._said("api"))
            time.sleep(0.05)
        self.assertIsNone(api.poll(), self._said("api"))
        listener.close()  # the serving child now owns the only open copy
        self.commands.append({"ready": api.pid, "health": ready.json(),
                              "address": f"127.0.0.1:{port}"})

        content = "The lights in the fictional Process Hall corridor are out."
        submitted = client.post("/api/reports", json={
            "reporter_ref": "process-reporter@example.edu", "content_text": content})
        self.assertEqual(submitted.status_code, 200, submitted.text)
        receipt = submitted.json()
        (self.artifacts / "receipt.json").write_bytes(submitted.content)
        self.assertEqual(receipt["disposition"], "admitted")
        card = receipt["card_id"]
        signed = client.post("/api/console/session/login", json={
            "handle": "dean-rivera", "password": "meridian-sandbox"})
        self.assertEqual(signed.status_code, 200, signed.text)
        queue = self._get(client, "/api/console/queue", "queue.json").json()
        [row] = [r for r in queue["rows"] if r["card_id"] == card]
        self.assertEqual((row["report_id"], row["content_text"], row["base"],
                          row["assist_state"]),
                         (receipt["report_id"], content, "received", "not_run"))
        health = self._get(client, "/api/console/health", "before.json").json()
        self.assertTrue(health["db_reachable"])
        self.assertIsNone(health["last_beat_at"])
        self.assertEqual(health["mind"], "unconfigured")

        # CONFIGURATION red control: unchanged worker, no signer. The HTTP
        # refusal is expected, so this is not a failing product regression.
        bare, said = self._worker("unconfigured-worker")
        self.assertIn("anchoring unconfigured", said)
        self.assertEqual(bare["chain"]["anchoring"], "unconfigured")
        self.assertEqual(bare["chain"]["anchored"], 0)
        self.assertGreater(bare["chain"]["sealed"], 0)
        first = self._get(client, "/api/console/health", "unconfigured-health.json").json()
        self.assertIsNotNone(first["last_beat_at"])
        refusal = self._get(client, f"/api/console/cards/{card}/export",
                            "unconfigured-export.json", status=404)
        self.assertIn("detail", refusal.json())
        print("configuration control: worker without authority -> HTTP 404", flush=True)

        # The local recipe runs under the same clean environment; even its
        # openssl children cannot inherit a model/provider credential.
        authority = self.enterContext(tempfile.TemporaryDirectory(prefix="process-tsa-"))
        generate = self._spawn("authority", [sys.executable, "-c",
            "from packages.spine.tests.local_tsa import _generate_local_tsa; "
            "import sys; _generate_local_tsa(sys.argv[1])", authority])
        self._wait(generate, "authority")
        ca = self.artifacts / "ca.crt"
        shutil.copyfile(Path(authority) / "ca.crt", ca)
        configured, _ = self._worker(
            "configured-worker", SPINE_LOCAL_TSA_DIR=authority, SPINE_TSA_CA=str(ca))
        self.assertEqual(configured["chain"]["anchoring"], "on")
        self.assertGreater(configured["chain"]["anchored"], 0)
        after = self._get(client, "/api/console/health", "configured-health.json").json()
        self.assertGreater(after["last_beat_at"], first["last_beat_at"])
        self.assertEqual(after["mind"], "unconfigured")
        # Both --once workers have exited: no concurrent producer can move
        # the chain between this independent SQL read and the HTTP export.
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            head_seq, head_hash = conn.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state WHERE tenant_id=%s",
                (db_util.TENANT,)).fetchone()
        head = f"{head_seq}:{bytes(head_hash).hex()}"
        served = self._get(client, f"/api/console/cards/{card}/export", "proof.json")
        proof = self.artifacts / "proof.json"
        self.assertEqual(proof.read_bytes(), served.content)
        (self.artifacts / "provenance.json").write_text(json.dumps({
            "source": f"GET /api/console/cards/{card}/export", "head": head,
            "bytes": len(served.content),
            "sha256": hashlib.sha256(served.content).hexdigest()}, indent=2))
        skeptic = self._spawn("verifier", [sys.executable, str(VERIFIER), str(proof),
                                          "--ca", str(ca), "--head", head])
        self._wait(skeptic, "verifier")
        verdict = (self.artifacts / "verifier.stdout").read_text()
        self.assertTrue(verdict.startswith("GREEN:"), verdict)
        self.assertIn("head pinned and reached", verdict)
        self.assertIsNone(api.poll(), self._said("api"))
        print(verdict.strip(), flush=True)


if __name__ == "__main__":
    unittest.main()
