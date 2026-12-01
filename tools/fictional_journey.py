"""Run Meridian Ridge locally with the real API, worker and console."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from uuid import UUID

import psycopg
import uvicorn

from db import bootstrap
from packages.spine import worker
from packages.spine.intake import worker as intake_worker
from packages.spine.notify.sms import SendRefused
from packages.spine.tests import db_util, local_tsa, test_walk_front
from packages.spine.understand.prompts import prompts_for


ROOT = Path(__file__).resolve().parents[1]
REPORT = "Aspen elevator 3 is out of service. The doors stay closed."
RECIPIENT = "+12015550152"  # loop-okafor in the fictional campus registry
ORIGIN = "http://127.0.0.1:8000"


def scripted_model(step, prompt, on_progress):
    on_progress()
    if f'  """\n  {REPORT}\n  """\n' not in prompt.user:
        return {"abstained": True, "cause": "low_confidence"}
    answer = test_walk_front._confident(step)
    if step == "u4":
        answer["urgency"] = "elevated"
    return answer


class FictionalSMS:
    wire = "fake"

    def __init__(self):
        self.messages = []

    def send(self, *, endpoint, body, client_ref):
        if endpoint != RECIPIENT:
            raise SendRefused("the fictional adapter accepts only the seeded recipient")
        self.messages.append((endpoint, body))
        return f"SM-{client_ref[:8]}"


class FictionalCampus:
    def __init__(self, dsn, directory):
        self.dsn = dsn
        self.api_environment = {
            "SPINE_DATABASE_URL": dsn,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": secrets.token_urlsafe(32),
            "SPINE_PAGE_BASE_URL": ORIGIN,
        }
        self.sms = FictionalSMS()
        self.ca_path = directory / "ca.crt"
        with worker._connect(dsn, db_util.TENANT) as conn:
            self.seed(conn)
            health = worker.durable_health(dsn, conn)

        local_tsa._generate_local_tsa(directory)
        self.sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": str(directory)})
        self.understanding = worker.Understanding(
            call=scripted_model,
            prompts_for=prompts_for,
            model_for=lambda _step: ("fictional-rehearsal", "v1"),
            taxonomy_release=test_walk_front.TAXONOMY,
            window_at=lambda _now: "business_hours",
            health=health,
        )

    @staticmethod
    def seed(conn):
        # The migrations supply the campus, seats, issue taxonomy and graph.
        # Add the registry's fictional contact and their dependency on the elevator.
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SELECT tenant_id, synthetic FROM spine.tenants")
            if cur.fetchall() != [(UUID(db_util.TENANT), True)]:
                raise RuntimeError("the rehearsal requires a fresh fictional database")
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'America/Los_Angeles' "
                "WHERE tenant_id = %s", (db_util.TENANT,),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, 'loop-okafor', 'sms', %s, 'sis.contacts', now(), now())",
                (db_util.TENANT, RECIPIENT),
            )
            cur.execute(
                "INSERT INTO spine.declared_dependencies "
                "(tenant_id, member_ref, target_ref, target_kind, relation) "
                "VALUES (%s, 'loop-okafor', 'asset-elev-aspen-3', 'asset', 'depends on it')",
                (db_util.TENANT,),
            )

    def beat(self):
        with worker._connect(self.dsn, db_util.TENANT) as conn:
            intake_worker.drain_tick(conn, tenant_id=db_util.TENANT)
            result = worker.beat(
                conn, tenant_id=db_util.TENANT, understanding=self.understanding,
                adapter=self.sms, sign=self.sign, trusted_ca_pem=self.sign.pin,
                window_at=self.understanding.window_at,
            )
        if result["errors"] or result["understanding"]["failures"]:
            raise RuntimeError(f"fictional worker beat failed: {result}")
        return result

    def proof_head(self):
        with worker._connect(self.dsn, db_util.TENANT) as conn:
            seq, digest = conn.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state WHERE tenant_id = %s",
                (db_util.TENANT,),
            ).fetchone()
        return f"{seq}:{bytes(digest).hex()}"


def apply_migrations(docker, container):
    captured = bootstrap.capture(db_util.MIGRATIONS, ledger_mode="placeholder")
    bridge = captured.bridge
    script = []
    for migration in captured.migrations:
        if migration.version == "0046" and bridge:
            script.append(bridge.source)
        if migration.version == "0047":
            script.append(bootstrap.PRE47)
        script.extend([f"\\echo applying {migration.name}".encode(), migration.source])
        if migration.version == "0046" and bridge:
            script.append(bootstrap.ledger_guard())

    applied = subprocess.run(
        [*docker, "exec", "-i", container, "psql", "-X", "-U", "postgres", "-d", "postgres",
         "-v", "ON_ERROR_STOP=1", "-qtA"],
        input=b"\n".join(script), capture_output=True, timeout=180,
    )
    if applied.returncode:
        last = applied.stdout.decode(errors="replace").splitlines()[-5:]
        raise RuntimeError("\n".join(last) + "\n" + applied.stderr.decode(errors="replace"))
    if bridge:
        bridge.checked_notice(applied.stderr)
        bridge.committed_receipt(applied.stdout)


def local_docker_host():
    # Context inspection reads CLI metadata without connecting to the engine.
    selectors = ("PATH", "HOME", "DOCKER_CONFIG", "DOCKER_CONTEXT", "DOCKER_HOST")
    inspected = subprocess.run(
        ["docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"],
        env={key: os.environ[key] for key in selectors if key in os.environ},
        capture_output=True, text=True, timeout=10,
    )
    if inspected.returncode:
        raise RuntimeError("could not resolve the selected Docker context")
    host = inspected.stdout.strip()
    if not host.startswith("unix:///") or not Path(host.removeprefix("unix://")).is_socket():
        raise RuntimeError("select a Docker context or DOCKER_HOST with an existing local Unix socket")
    return host


def cleanup_failure(directory, reason, command):
    # Keep the recovery command apart from the authority and database credentials.
    command = shlex.join(command)
    message = f"{reason}. Run: {command}"
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=directory.parent, delete=False,
                                         prefix="libration-stop-", suffix=".txt") as record:
            record.write(command + "\n")
        message += f"\nRecovery command saved in {record.name}"
    except OSError:
        pass  # The terminal still has the exact command if the file cannot be saved.
    return RuntimeError(message)


def stop_database(directory, docker, docker_host, label, *, interrupted_start=False):
    public_docker = ["docker", "--host", docker_host]

    def lookup(selector, *, expected=None, creation_pending=False):
        args = ["ps", "--all", "--quiet", "--no-trunc", "--filter", selector]
        try:
            result = subprocess.run([*docker, *args], capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                match = result.stdout.strip()
                if not match and not creation_pending:
                    return None
                if re.fullmatch(r"[0-9a-f]{64}", match) and (expected is None or match == expected):
                    return match
        except (OSError, subprocess.TimeoutExpired, KeyboardInterrupt):
            pass
        raise cleanup_failure(directory, "Could not confirm the fictional database container's state",
                              [*public_docker, *args])

    try:
        container = (directory / "container-id").read_text().strip()
    except OSError:
        container = ""
    if not re.fullmatch(r"[0-9a-f]{64}", container):
        # An empty snapshot during an interrupted create may precede the object.
        container = lookup(f"label={label}", creation_pending=interrupted_start)
        if container is None:
            return

    stop = ["stop", container]
    try:
        stopped = subprocess.run([*docker, *stop], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired, KeyboardInterrupt):
        stopped = None
    if stopped is None or (stopped.returncode and f"No such container: {container}" not in stopped.stderr):
        raise cleanup_failure(directory, "Could not confirm that the fictional database stopped",
                              [*public_docker, *stop])

    selector = f"id={container}"
    if lookup(selector, expected=container) is None:
        return
    # Docker acknowledges stop for a never-started object and leaves its
    # anonymous volumes behind. A non-forced removal also refuses a live process.
    remove = ["rm", "-v", container]
    try:
        subprocess.run([*docker, *remove], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired, KeyboardInterrupt):
        pass
    if lookup(selector, expected=container) is not None:
        raise cleanup_failure(directory, "The fictional database container still exists",
                              [*public_docker, *remove])


@contextmanager
def scratch_database(directory, docker_host):
    docker = ["docker", "--config", str(directory), "--host", docker_host]
    cidfile = directory / "container-id"
    password = secrets.token_urlsafe(24)
    label = "libration.fictional-journey=" + secrets.token_hex(16)
    created = False
    interrupted_start = False
    try:
        subprocess.run(
            [*docker, "run", "--detach", "--rm", "--cidfile", str(cidfile), "--label", label,
             "--publish", "127.0.0.1::5432", "--env", f"POSTGRES_PASSWORD={password}",
             db_util.IMAGE], check=True, stdout=subprocess.DEVNULL, timeout=600,
        )
        created = True
        container = cidfile.read_text().strip()
        binding = subprocess.check_output(
            [*docker, "port", container, "5432/tcp"], text=True, timeout=30,
        ).strip()
        host, port = binding.rsplit(":", 1)
        if host != "127.0.0.1" or not port.isdigit():
            raise RuntimeError("the fictional database requires an IPv4 loopback port")
        dsn = f"postgresql://postgres:{password}@{host}:{port}/postgres?connect_timeout=2"
        deadline = time.monotonic() + 60
        while True:
            try:
                with psycopg.connect(dsn):
                    break
            except psycopg.OperationalError:
                if time.monotonic() >= deadline:
                    raise RuntimeError("the fictional database never became ready") from None
                time.sleep(0.25)
        apply_migrations(docker, container)
        yield dsn
    except (KeyboardInterrupt, subprocess.TimeoutExpired):
        interrupted_start = not created
        raise
    finally:
        stop_database(directory, docker, docker_host, label, interrupted_start=interrupted_start)


def serve(campus):
    os.environ.update(campus.api_environment)
    from packages.spine.api.app import app

    class RehearsalServer(uvicorn.Server):
        async def main_loop(self):
            # Uvicorn enters the loop only after startup and binding have succeeded.
            thread.start()
            print(f"Member {ORIGIN}/   Console {ORIGIN}/console", flush=True)
            print(f"Report to try: {REPORT}", flush=True)
            print(f"Test authority CA: {campus.ca_path}", flush=True)
            await super().main_loop()

    server = RehearsalServer(uvicorn.Config(app, host="127.0.0.1", port=8000, access_log=False))
    stopping = threading.Event()
    failures = []

    def carry():
        try:
            printed = 0
            while not stopping.is_set():
                campus.beat()
                for _, body in campus.sms.messages[printed:]:
                    print(f"Fictional SMS\n{body}", flush=True)
                printed = len(campus.sms.messages)
                stopping.wait(1)
        except Exception as error:
            failures.append(error)
            server.should_exit = True

    thread = threading.Thread(target=carry)
    try:
        server.run()
    finally:
        stopping.set()
        if thread.ident is not None:
            thread.join()
    if failures:
        raise failures[0]


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    for command in ("docker", "npm", "openssl"):
        if shutil.which(command) is None:
            print(f"fictional journey requires {command} on PATH", file=sys.stderr)
            return 1

    # The app, Docker CLI and build run without any inherited provider, database
    # or account configuration. Use a fresh home and an explicit toolchain PATH.
    path = os.environ["PATH"]

    def terminate(_signum, _frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, terminate)
    try:
        host = local_docker_host()
        with tempfile.TemporaryDirectory(prefix="libration-fictional-") as scratch:
            directory = Path(scratch)
            os.environ.clear()
            os.environ.update(PATH=path, HOME=str(directory))
            subprocess.run(["npm", "--prefix", "web", "run", "build"], cwd=ROOT, check=True)
            with scratch_database(directory, host) as dsn:
                serve(FictionalCampus(dsn, directory))
    except KeyboardInterrupt:
        return 0
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"fictional journey failed ({type(error).__name__})", file=sys.stderr)
        if isinstance(error, RuntimeError):
            print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
