"""The per-process template database (part 2): stopped/foreign container reuse
and process-lifecycle cleanup witnesses (`test_g`, `test_i_a` through
`test_vii`), moved verbatim from `test_db_template.py` so each module stays
balanced in CI.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests.test_db_template import (
    _REPORT,
    _START,
    _container_id,
    _exists,
    _running,
)


class TemplateDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)

    def _connect(self, database="postgres"):
        conn = psycopg.connect(db_util.DSN.rsplit("/", 1)[0] + "/" + database,
                               autocommit=True)
        self.addCleanup(conn.close)
        return conn

    def test_g_a_STOPPED_container_is_NOT_reused(self):
        db_util.start_db()
        built = _container_id()
        subprocess.run(["docker", "stop", built],
                       capture_output=True, timeout=120, check=True)
        db_util.start_db()
        rebuilt = _container_id()
        self.assertNotEqual(rebuilt, built, "a stopped container was reused")
        self.assertEqual(self._connect().execute("SELECT 1").fetchone()[0], 1)
        db_util.remove_container()
        self.assertFalse(_exists("inspect", rebuilt), "remove_container left it")
        db_util.start_db()
        self.assertNotEqual(_container_id(), rebuilt)
        self.assertEqual(self._connect().execute(
            "SHOW max_connections").fetchone()[0], "150")

    def _spawn(self, *argv, **kwargs):
        child = subprocess.Popen(
            [sys.executable, *argv], cwd=db_util.REPO, text=True,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, **kwargs)
        self.addCleanup(child.stdout.close)
        self.addCleanup(child.stdin.close)
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        return child

    def _start(self, body=""):
        """A real child that starts a container and then runs `body`. Returns
        it with what it reported, after proving that container exists."""
        db_util.remove_container()
        child = self._spawn("-c", _START + body)
        return (child, *self._up(child))

    def _up(self, child):
        said = ""
        while line := child.stdout.readline():
            if line.startswith("UP "):
                container, *volumes = line.split()[1:]
                self.assertTrue(volumes, "this container has no volume to lose")
                self.assertEqual(_running(container), container)
                self.addCleanup(subprocess.run, ["docker", "rm", "-f", "-v", container],
                                capture_output=True, timeout=120)
                bindings = subprocess.run(
                    ["docker", "inspect", "--format", "{{json .HostConfig.PortBindings}}", container],
                    capture_output=True, text=True, check=True, timeout=60)
                self.assertEqual(json.loads(bindings.stdout), {
                    "5432/tcp": [{"HostIp": "127.0.0.1", "HostPort": str(db_util.PORT)}],
                })
                # Release this report only after observing its live container.
                child.stdin.write("\n")
                child.stdin.flush()
                return container, volumes
            said += line
        self.fail("the child never started a container:\n" + said)

    def _end(self, child):
        """Let the child end; its exit status and the rest of what it said."""
        child.stdin.close()
        said = child.stdout.read()
        return child.wait(timeout=300), said

    def _assert_gone(self, container, volumes):
        self.assertFalse(_exists("inspect", container), "the container stands")
        for volume in volumes:
            self.assertFalse(_exists("volume", "inspect", volume),
                             "the volume stands")

    def test_i_a_NORMAL_END_leaves_no_container_and_no_volume(self):
        child, container, volumes = self._start()
        status, said = self._end(child)
        self.assertEqual(status, 0, said)
        self._assert_gone(container, volumes)

    def test_i_b_UNITTEST_on_a_class_that_never_stops_leaves_nothing(self):
        """The real shape: `python -m unittest` on a module outside the test
        tree, whose class starts and does not stop."""
        scratch = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (scratch / "witness_i_scratch.py").write_text(
            "import subprocess, sys, unittest\n"
            "from packages.spine.tests import db_util\n"
            "class StartsAndDoesNotStop(unittest.TestCase):\n"
            "    @classmethod\n"
            "    def setUpClass(cls):\n"
            "        db_util.start_db()\n"
            "        cls.reported()\n"
            "    @staticmethod\n"
            "    def reported():\n"
            + "".join("        " + line + "\n"
                      for line in _REPORT.strip().splitlines())
            + "    def test_it_ran(self):\n"
            "        pass\n", encoding="utf-8")
        db_util.remove_container()
        child = self._spawn("-m", "unittest", "witness_i_scratch",
                            env=dict(os.environ, PYTHONPATH=str(scratch)))
        container, volumes = self._up(child)
        status, said = self._end(child)
        self.assertEqual(status, 0, said)
        self.assertIn("Ran 1 test", said)
        self._assert_gone(container, volumes)

    def test_ii_an_UNHANDLED_EXCEPTION_leaves_no_container_and_no_volume(self):
        child, container, volumes = self._start('raise RuntimeError("witness ii")\n')
        status, said = self._end(child)
        self.assertEqual(status, 1, said)
        self.assertIn("witness ii", said)
        self._assert_gone(container, volumes)

    def test_iii_a_child_that_NEVER_STARTED_leaves_the_parents_container(self):
        with mock.patch.object(db_util, "MIGRATIONS", db_util.MIGRATIONS[:1]):
            db_util.start_db()
        standing = _container_id()
        self.assertTrue(standing)
        self.assertEqual(_running(standing), standing)
        child = subprocess.run(
            [sys.executable, "-c",
             "from packages.spine.tests import db_util; print(db_util.CONTAINER)"],
            cwd=db_util.REPO, capture_output=True, text=True, timeout=120)
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(child.stdout.strip(), db_util.CONTAINER)
        self.assertEqual(_running(standing), standing, "a non-starter removed it")

    def test_iv_a_FORKED_child_leaves_it_and_the_STARTER_removes_it(self):
        child, container, volumes = self._start(
            "pid = os.fork()\n"
            "if pid == 0:\n"
            "    sys.exit(0)\n"
            "os.waitpid(pid, 0)\n"
            + _REPORT)
        again, _ = self._up(child)
        self.assertEqual(again, container, "the forked child's end removed it")
        status, said = self._end(child)
        self.assertEqual(status, 0, said)
        self._assert_gone(container, volumes)

    def test_v_a_container_it_DID_NOT_START_under_the_name_stands(self):
        child, container, volumes = self._start(
            'subprocess.run(["docker", "rm", "-f", "-v", db_util._started_id],\n'
            "               check=True, capture_output=True)\n"
            'print("FREE", flush=True)\n'
            "sys.stdin.readline()\n")
        self.assertEqual(child.stdout.readline().strip(), "FREE")
        self._assert_gone(container, volumes)
        theirs = subprocess.run(
            ["docker", "run", "-d", "--name", db_util.CONTAINER,
             *db_util._shard_labels(), "-e", "POSTGRES_PASSWORD=test", db_util.IMAGE],
            capture_output=True, text=True, timeout=300, check=True).stdout.strip()
        self.addCleanup(subprocess.run, ["docker", "rm", "-f", "-v", theirs],
                        capture_output=True, timeout=120)
        status, said = self._end(child)
        self.assertEqual(status, 0, said)
        self.assertEqual(_running(theirs), theirs, "the hook removed it by name")

    def test_vi_a_SIGKILLED_processs_leftover_is_reclaimed_never_reused(self):
        first, leftover, volumes = self._start("sys.stdin.readline()\n")
        first.kill()
        first.wait(timeout=60)
        self.assertEqual(_running(leftover), leftover, "SIGKILL left nothing to reclaim")
        for volume in volumes:
            self.assertTrue(_exists("volume", "inspect", volume))
        second, container, its_volumes = self._start("sys.stdin.readline()\n")
        self.assertNotEqual(container, leftover, "the leftover was reused")
        self._assert_gone(leftover, volumes)
        status, said = self._end(second)
        self.assertEqual(status, 0, said)
        self._assert_gone(container, its_volumes)

    def test_vii_a_FAILED_REMOVAL_is_reported_and_the_status_stands(self):
        for command in ('("false",)', '("/nonexistent/docker",)'):
            with self.subTest(command=command):
                child, container, _ = self._start(
                    f"db_util._RM = {command}\nsys.exit(7)\n")
                status, said = self._end(child)
                self.assertEqual(status, 7, said)
                self.assertIn(f"db_util: worker {db_util.WORKER}", said)
                self.assertIn(container, said, "the report names no container")
                self.assertEqual(_running(container), container)
                subprocess.run(["docker", "rm", "-f", "-v", container],
                               capture_output=True, check=True, timeout=120)


if __name__ == "__main__":
    unittest.main()
