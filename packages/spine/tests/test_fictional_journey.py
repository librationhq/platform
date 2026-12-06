"""One report through the fictional campus served by the development harness."""
from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import shlex
import socket
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from fastapi.testclient import TestClient

from packages.spine.tests import db_util


class JourneyDockerSelection(unittest.TestCase):
    def setUp(self):
        self.config = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, {
            "PATH": os.environ["PATH"], "DOCKER_CONFIG": str(self.config),
        }, clear=True))

    def test_selected_context_and_explicit_host_choose_the_same_local_socket(self):
        from tools import fictional_journey as journey

        path = self.config / "engine.sock"
        sock = self.enterContext(socket.socket(socket.AF_UNIX))
        sock.bind(str(path))
        host = "unix://" + str(path)
        subprocess.run(["docker", "context", "create", "fictional", "--docker", "host=" + host],
                       check=True, capture_output=True)
        subprocess.run(["docker", "context", "use", "fictional"], check=True, capture_output=True)
        self.assertEqual(journey.local_docker_host(), host)
        with patch.dict(os.environ, {"DOCKER_CONTEXT": "fictional"}):
            self.assertEqual(journey.local_docker_host(), host)
        with patch.dict(os.environ, {"DOCKER_HOST": host}):
            self.assertEqual(journey.local_docker_host(), host)

    def test_default_context_keeps_the_standard_socket_when_present(self):
        from tools import fictional_journey as journey

        with patch.object(Path, "is_socket", autospec=True, return_value=True) as present:
            self.assertEqual(journey.local_docker_host(), "unix:///var/run/docker.sock")
        present.assert_called_once_with(Path("/var/run/docker.sock"))

    def test_launcher_starts_docker_with_only_the_selected_socket_and_a_private_config(self):
        from tools import fictional_journey as journey

        sock = self.enterContext(socket.socket(socket.AF_UNIX))
        path = self.config / "engine.sock"
        sock.bind(str(path))
        host = "unix://" + str(path)
        run = subprocess.run
        starts = []

        def observe_start(command, **kwargs):
            if command[:3] == ["docker", "context", "inspect"]:
                return run(command, **kwargs)
            if command[0] == "npm":
                return subprocess.CompletedProcess(command, 0)
            if command[5] == "ps":
                self.assertEqual(command[-1], "label=" + starts[0][1])
                return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
            starts.append((command[:6], command[command.index("--label") + 1]))
            self.assertEqual(Path(command[2]).stat().st_mode & 0o777, 0o700)
            self.assertNotIn("DOCKER_HOST", os.environ)
            self.assertNotIn("DOCKER_CONFIG", os.environ)
            # Stop at the observed daemon boundary without touching an engine.
            raise subprocess.CalledProcessError(1, "docker run")

        with patch.dict(os.environ, {"DOCKER_HOST": host}), \
                patch.object(journey.shutil, "which", return_value="/fictional/tool"), \
                patch.object(subprocess, "run", side_effect=observe_start), \
                patch.object(sys, "argv", ["fictional_journey"]), patch("signal.signal"):
            self.assertEqual(journey.main(), 1)
        [(start, _label)] = starts
        config = Path(start[2])
        self.assertEqual(start, ["docker", "--config", str(config), "--host", host, "run"])
        self.assertNotEqual(config, self.config)
        self.assertFalse(config.exists())

    def test_unavailable_or_non_unix_selections_stop_before_build_or_daemon_commands(self):
        from tools import fictional_journey as journey

        # Docker context operations use only the temporary CLI metadata. The
        # test refuses every build and daemon command before it can execute.
        run = subprocess.run

        def metadata_only(command, **kwargs):
            self.assertEqual(command[:3], ["docker", "context", "inspect"])
            return run(command, **kwargs)

        missing = self.config / "missing.sock"
        run(["docker", "context", "create", "fictional-tcp", "--docker",
             "host=tcp://127.0.0.1:1"], capture_output=True, check=True)
        for selection in ({"DOCKER_HOST": "tcp://127.0.0.1:1"},
                          {"DOCKER_HOST": "unix://" + str(missing)},
                          {"DOCKER_CONTEXT": "fictional-tcp"},
                          {"DOCKER_CONTEXT": "fictional-missing"}):
            err = io.StringIO()
            with self.subTest(selection=selection), patch.dict(os.environ, selection), \
                    patch.object(journey.shutil, "which", return_value="/fictional/tool"), \
                    patch.object(subprocess, "run", side_effect=metadata_only), \
                    patch.object(sys, "argv", ["fictional_journey"]), patch("signal.signal"), \
                    redirect_stderr(err):
                self.assertEqual(journey.main(), 1)
            self.assertIn("fictional journey failed (RuntimeError)", err.getvalue())
            self.assertNotIn("requires ", err.getvalue())

    def test_launcher_and_host_rejection_work_without_node_or_npm_on_path(self):
        from tools import fictional_journey as journey

        sock = self.enterContext(socket.socket(socket.AF_UNIX))
        sock_path = self.config / "engine-no-node.sock"
        sock.bind(str(sock_path))
        host = "unix://" + str(sock_path)
        missing = self.config / "missing.sock"
        starts = []

        def fake_run(command, **kwargs):
            if command[:3] == ["docker", "context", "inspect"]:
                env = kwargs.get("env") or {}
                selected = env.get("DOCKER_HOST", "")
                if not selected:
                    return subprocess.CompletedProcess(command, 1, stdout="", stderr="no context")
                return subprocess.CompletedProcess(command, 0, stdout=selected + "\n", stderr="")
            if command[0] == "npm":
                return subprocess.CompletedProcess(command, 0)
            if command[5] == "ps":
                return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
            starts.append(command[:6])
            raise subprocess.CalledProcessError(1, "docker run")

        # Empty PATH: neither node, npm, nor npx exists on PATH; launcher still reaches docker run & rejects bad hosts.
        with patch.dict(os.environ, {"PATH": "", "DOCKER_HOST": host}), \
                patch.object(journey.shutil, "which", return_value="/fictional/tool"), \
                patch.object(subprocess, "run", side_effect=fake_run), \
                patch.object(sys, "argv", ["fictional_journey"]), patch("signal.signal"):
            self.assertEqual(journey.main(), 1)
        self.assertEqual(len(starts), 1)
        self.assertEqual(starts[0][:2], ["docker", "--config"])
        self.assertEqual(starts[0][3:], ["--host", host, "run"])

        for selection in ({"DOCKER_HOST": "tcp://127.0.0.1:1"},
                          {"DOCKER_HOST": "unix://" + str(missing)}):
            err = io.StringIO()
            with self.subTest(selection=selection), patch.dict(os.environ, {"PATH": "", **selection}), \
                    patch.object(journey.shutil, "which", return_value="/fictional/tool"), \
                    patch.object(subprocess, "run", side_effect=fake_run), \
                    patch.object(sys, "argv", ["fictional_journey"]), patch("signal.signal"), \
                    redirect_stderr(err):
                self.assertEqual(journey.main(), 1)
            self.assertIn("fictional journey failed (RuntimeError)", err.getvalue())
            self.assertNotIn("requires ", err.getvalue())


class JourneyShutdown(unittest.TestCase):
    def test_a_failed_start_still_stops_only_the_container_it_created(self):
        from tools import fictional_journey as journey

        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            cid = "a" * 64
            host = "unix:///fictional-engine.sock"
            calls = []

            def partial_start(args, **kwargs):
                calls.append(args)
                if "run" in args:
                    (directory / "container-id").write_text(cid)
                    raise subprocess.CalledProcessError(1, "docker run")
                return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

            with patch.object(subprocess, "run", side_effect=partial_start), \
                    self.assertRaises(subprocess.CalledProcessError), \
                    journey.scratch_database(directory, host):
                self.fail("the failed database startup yielded a campus")
            docker = ["docker", "--config", root, "--host", host]
            self.assertEqual(calls[1:], [
                [*docker, "stop", cid],
                [*docker, "ps", "--all", "--quiet", "--no-trunc", "--filter", "id=" + cid],
            ])

    def test_interrupted_creation_before_cidfile_recovers_only_its_labeled_container(self):
        from tools import fictional_journey as journey

        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            cid = "c" * 64
            label = None
            stopped = []

            def interrupt_before_id(args, **kwargs):
                nonlocal label
                if "run" in args:
                    label = args[args.index("--label") + 1]
                    self.assertRegex(label, r"^libration\.fictional-journey=[0-9a-f]{32}$")
                    raise KeyboardInterrupt
                if "ps" in args:
                    self.assertIn("--no-trunc", args)
                    selector = "id=" + cid if stopped else "label=" + label
                    self.assertEqual(args[-2:], ["--filter", selector])
                    return subprocess.CompletedProcess(args, 0, stdout="" if stopped else cid + "\n", stderr="")
                stopped.append(args[-2:])
                return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

            with patch.object(subprocess, "run", side_effect=interrupt_before_id), \
                    self.assertRaises(KeyboardInterrupt), \
                    journey.scratch_database(directory, "unix:///fictional-engine.sock"):
                self.fail("the interrupted database startup yielded a campus")
            self.assertEqual(stopped, [["stop", cid]])

    def test_refused_or_timed_out_stop_leaves_a_private_recovery_command(self):
        from tools import fictional_journey as journey

        cid = "b" * 64
        host = "unix:///fictional engine.sock"
        for timed_out in (False, True):
            with self.subTest(timed_out=timed_out), tempfile.TemporaryDirectory() as root:
                with tempfile.TemporaryDirectory(dir=root) as scratch:
                    directory = Path(scratch)

                    def interrupt_then_refuse(args, **kwargs):
                        if "run" in args:
                            (directory / "container-id").write_text(cid)
                            (directory / "private-fixture").write_text("ephemeral")
                            raise KeyboardInterrupt
                        self.assertEqual(args[-2:], ["stop", cid])
                        if timed_out:
                            raise subprocess.TimeoutExpired("docker stop", 30)
                        return subprocess.CompletedProcess(args, 1, stdout="", stderr="refused")

                    with patch.object(subprocess, "run", side_effect=interrupt_then_refuse), \
                            self.assertRaisesRegex(RuntimeError, cid) as failure, \
                            journey.scratch_database(directory, host):
                        self.fail("the interrupted database startup yielded a campus")
                [record] = Path(root).iterdir()
                self.assertIn(str(record), str(failure.exception))
                self.assertEqual(record.stat().st_mode & 0o777, 0o600)
                self.assertEqual(shlex.split(record.read_text()), ["docker", "--host", host, "stop", cid])

    def test_cleanup_checks_the_owned_id_after_stop_and_after_volume_removal(self):
        from tools import fictional_journey as journey

        cid = "e" * 64
        host = "unix:///fictional-engine.sock"
        for remains in (False, True):
            with self.subTest(after_removal=remains), tempfile.TemporaryDirectory() as root:
                directory = Path(root) / "scratch"
                directory.mkdir()
                (directory / "container-id").write_text(cid)
                docker = ["docker", "--config", str(directory), "--host", host]
                steps = []
                lookup = ["ps", "--all", "--quiet", "--no-trunc", "--filter", "id=" + cid]

                def engine(args, **kwargs):
                    act = args[len(docker):]
                    steps.append(act)
                    output = cid if act == lookup and (len(steps) == 2 or remains) else ""
                    return subprocess.CompletedProcess(args, 0, stdout=output, stderr="")

                with patch.object(subprocess, "run", side_effect=engine):
                    if remains:
                        with self.assertRaisesRegex(RuntimeError, cid):
                            journey.stop_database(directory, docker, host, "unused")
                        [record] = Path(root).glob("libration-stop-*.txt")
                        self.assertEqual(shlex.split(record.read_text()),
                                         ["docker", "--host", host, "rm", "-v", cid])
                    else:
                        journey.stop_database(directory, docker, host, "unused")
                self.assertEqual(steps, [["stop", cid], lookup, ["rm", "-v", cid], lookup])

    def test_an_ambiguous_or_unreadable_label_lookup_never_removes_a_container(self):
        from tools import fictional_journey as journey

        label = "libration.fictional-journey=" + "1" * 32
        host = "unix:///fictional-engine.sock"
        for output, status in (("a" * 64 + "\n" + "b" * 64, 0), ("", 1), ("short", 0)):
            with self.subTest(status=status, matches=len(output.splitlines())), \
                    tempfile.TemporaryDirectory() as root:
                directory = Path(root) / "scratch"
                directory.mkdir()
                docker = ["docker", "--config", str(directory), "--host", host]
                lookup = ["ps", "--all", "--quiet", "--no-trunc", "--filter", "label=" + label]
                with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess(
                        [], status, stdout=output, stderr="")) as called, self.assertRaises(RuntimeError):
                    journey.stop_database(directory, docker, host, label)
                self.assertEqual([c.args[0] for c in called.call_args_list], [docker + lookup])
                [record] = Path(root).glob("libration-stop-*.txt")
                self.assertEqual(shlex.split(record.read_text()), ["docker", "--host", host, *lookup])

    def test_interrupt_before_creation_is_visible_keeps_a_run_scoped_lookup(self):
        from tools import fictional_journey as journey

        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / "scratch"
            directory.mkdir()
            host = "unix:///fictional-engine.sock"
            label = None

            def delayed_create(args, **kwargs):
                nonlocal label
                if "run" in args:
                    label = args[args.index("--label") + 1]
                    raise KeyboardInterrupt
                self.assertEqual(args[-2:], ["--filter", "label=" + label])
                return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

            with patch.object(subprocess, "run", side_effect=delayed_create), \
                    self.assertRaises(RuntimeError), journey.scratch_database(directory, host):
                self.fail("the interrupted create yielded a database")
            [record] = Path(root).glob("libration-stop-*.txt")
            self.assertEqual(shlex.split(record.read_text()), [
                "docker", "--host", host, "ps", "--all", "--quiet", "--no-trunc", "--filter",
                "label=" + label,
            ])

    def test_after_stop_an_unreadable_or_inconsistent_listing_cannot_confirm_removal(self):
        from tools import fictional_journey as journey

        cid = "a" * 64
        host = "unix:///fictional-engine.sock"
        for output, status in (("b" * 64, 0), (cid + "\n" + "b" * 64, 0), ("", 1)):
            with self.subTest(status=status, matches=len(output.splitlines())), \
                    tempfile.TemporaryDirectory() as root:
                directory = Path(root) / "scratch"
                directory.mkdir()
                (directory / "container-id").write_text(cid)
                docker = ["docker", "--config", str(directory), "--host", host]
                lookup = ["ps", "--all", "--quiet", "--no-trunc", "--filter", "id=" + cid]
                answers = [subprocess.CompletedProcess([], 0, stdout=cid, stderr=""),
                           subprocess.CompletedProcess([], status, stdout=output, stderr="")]
                with patch.object(subprocess, "run", side_effect=answers) as called, \
                        self.assertRaises(RuntimeError):
                    journey.stop_database(directory, docker, host, "unused")
                self.assertEqual([c.args[0] for c in called.call_args_list],
                                 [docker + ["stop", cid], docker + lookup])
                [record] = Path(root).glob("libration-stop-*.txt")
                self.assertEqual(shlex.split(record.read_text()), ["docker", "--host", host, *lookup])

    def test_an_occupied_address_never_announces_a_member_or_console_link(self):
        from tools import fictional_journey as journey

        with socket.create_server(("127.0.0.1", 0)) as occupied:
            port = occupied.getsockname()[1]
            config = journey.uvicorn.Config

            def use_occupied(app, **kwargs):
                return config(app, **{**kwargs, "port": port})

            campus = SimpleNamespace(api_environment={}, beat=lambda: None,
                                     sms=SimpleNamespace(messages=[]), ca_path=Path("fictional-ca"))
            out = io.StringIO()
            with patch.object(journey.uvicorn, "Config", side_effect=use_occupied), \
                    redirect_stdout(out), self.assertRaises(SystemExit):
                journey.serve(campus)
            self.assertNotIn("Member http", out.getvalue())
            self.assertNotIn("Console http", out.getvalue())


class FictionalJourney(unittest.TestCase):
    def read(self, response):
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_member_reports_the_desk_gets_it_a_recipient_gets_guidance_and_proof_verifies(self):
        from tools.fictional_journey import FictionalCampus

        with tempfile.TemporaryDirectory() as directory:
            workdir = Path(directory)
            campus = FictionalCampus(db_util.DSN, workdir)
            environment = {"PATH": os.environ["PATH"], "HOME": directory, **campus.api_environment}
            with patch.dict(os.environ, environment, clear=True):
                from packages.spine.api.app import app

                with TestClient(app) as member, TestClient(app) as operator:
                    self.walk(campus, workdir, member, operator)

    def walk(self, campus, workdir, member, operator):
        # The member keeps the receipt returned by the same endpoint the form uses.
        report = self.read(member.post("/api/reports", json={
            "reporter_ref": "member-demo@example.edu",
            "content_text": "Aspen elevator 3 is out of service. The doors stay closed.",
        }))
        self.assertEqual(report["disposition"], "admitted")
        self.assertIsNotNone(report["receipt"])
        receipt = f"/r/{report['receipt']}"
        pending = member.get(receipt)
        self.assertEqual(pending.status_code, 200, pending.text)
        self.assertIn("We have your report.", pending.text)

        self.read(operator.post("/api/console/session/login", json={
            "handle": "dean-rivera", "password": "meridian-sandbox",
        }))
        card_id = report["card_id"]
        card = f"/api/console/cards/{card_id}"
        queue = self.read(operator.get("/api/console/queue"))["rows"]
        [row] = [r for r in queue if r["report_id"] == report["report_id"]]
        self.assertEqual((row["card_id"], row["base"]), (card_id, "received"))

        # Run the same beat used by the launcher, then observe its work from both doors.
        campus.beat()
        routed = member.get(receipt)
        self.assertEqual(routed.status_code, 200, routed.text)
        self.assertIn("Aspen elevator 3", routed.text)
        self.assertIn("Vertical transport duty desk", routed.text)
        [draft] = self.read(operator.get(f"{card}/notices"))["notices"]
        self.assertEqual(draft["owner_ref"], "seat-vertical-transport")
        self.assertEqual(draft["state"], "draft")
        self.assertEqual(draft["recipient_count"], 1)
        self.assertEqual(campus.sms.messages, [])

        notice = f"/api/console/notices/{draft['notice_id']}"
        approval = self.read(operator.post(f"{notice}/approve", json={
            "reason": "The elevator is out of service for the affected resident.",
        }))
        self.assertEqual(approval["approved_by"], "dean-rivera")
        campus.beat()

        [sent] = self.read(operator.get(f"{card}/notices"))["notices"]
        self.assertEqual(sent["notice_id"], draft["notice_id"])
        self.assertEqual(sent["state"], "notice_active")
        self.assertEqual(sent["approval"]["approver_ref"], "dean-rivera")
        [delivery] = [r for r in sent["deliveries"] if r["channel"] == "sms"]
        self.assertEqual((delivery["state"], delivery["count"], delivery["claims_read"]),
                         ("dispatched", 1, False))
        [(recipient, body)] = campus.sms.messages
        self.assertEqual(recipient, "+12015550152")
        signed_words, link = body.rsplit("\n", 1)
        self.assertEqual(signed_words, sent["words"]["body"])
        self.assertIn("Aspen elevator 3", signed_words)
        path = urlsplit(link).path
        self.assertTrue(path.startswith("/n/"), path)
        guidance = member.get(path)
        self.assertEqual(guidance.status_code, 200, guidance.text)
        self.assertIn("Owner: seat-vertical-transport.", guidance.text)
        self.assertIn("Approved by dean-rivera", guidance.text)

        # The stranger pins the test CA and the store's head independently of the export.
        proof = operator.get(f"{card}/export")
        bundle = self.read(proof)
        self.assertEqual({event["tenant_id"] for event in bundle["events"]},
                         {db_util.TENANT})
        artifact = workdir / "proof.json"
        artifact.write_bytes(proof.content)
        verdict = subprocess.run(
            [sys.executable, "verifier/verify_libration_export.py", str(artifact),
             "--ca", str(campus.ca_path), "--head", campus.proof_head()],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(verdict.returncode, 0, verdict.stdout + verdict.stderr)
        self.assertIn("head pinned and reached", verdict.stdout)

        events = [event for event in bundle["events"] if event["card_id"] == card_id]
        milestones = ("report.received", "route.resolved", "notice.approved",
                      "notice.dispatched")
        self.assertEqual([event["literal"] for event in events
                          if event["literal"] in milestones], list(milestones))
        [dispatched] = [event for event in events if event["literal"] == "notice.dispatched"]
        self.assertEqual(dispatched["payload"]["notice_id"], draft["notice_id"])
        self.assertEqual(dispatched["payload"]["recipient_count"], 1)
        [delivered_dispatch] = [
            event for event in events
            if event["literal"] == "delivery.state_changed"
            and event["payload"].get("to") == "dispatched"
        ]
        self.assertGreater(delivered_dispatch["seq"], dispatched["seq"])
