"""THE SHIPPED COMMAND KEEPS NO PERSON'S LINK (issue #1196).

`/r/{receipt}`, `/n/{token}` and `/ask/{token}` are capabilities: whoever holds the path opens that person's page,
and a receipt also files a contest in her name. The server's access log printed every request's path, so the
process's output kept a working copy of each.

The API is started twice on one fictional campus: once with the argv the Dockerfile's own CMD declares, only the
host and the port swapped, and once with that argv and the access log forced on (the CONTROL: it shows that this
read finds a link when one is written, and what the pages were before). A member opens her page and contests
through it, a recipient opens a notice, a stranger opens an answer to a question; then the links are read again
while the database refuses connections. Everything the process wrote is read after it has exited: its standard
output, its standard error, and any file under the only folder it is told to write in.

NOT COVERED: what a proxy or a hosting platform in front of the process keeps; a capability passed to the
product's own logger as a route (issue #2953). Fictional campus, people and words only.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
ASK_LINK = re.compile(r'href="/ask/([A-Za-z0-9_-]{43})"')
LISTENING = re.compile(r"running on http://127\.0\.0\.1:(\d+)")
HELD = "You said this was wrong. A named human holds that."
HEALTH_CHECKS = 20


def shipped_argv():
    """The image's CMD with only the host and the port swapped (port 0: the system picks a free one)."""
    [cmd] = re.findall(r"(?m)^CMD (.+)$", (REPO / "Dockerfile").read_text(encoding="utf-8"))
    argv = json.loads(cmd)
    argv[argv.index("--host") + 1] = "127.0.0.1"
    argv[argv.index("--port") + 1] = "0"
    return argv


class Started:
    """One API process and everything it writes."""

    def __init__(self, case, argv, database):
        self.folder = pathlib.Path(case.enterContext(tempfile.TemporaryDirectory(prefix="shipped-command-")))
        with (self.folder / "stdout").open("wb") as out, (self.folder / "stderr").open("wb") as err:
            self.child = subprocess.Popen(argv, cwd=REPO, stdin=subprocess.DEVNULL, stdout=out, stderr=err, env={
                # the interpreter's own folder first: `uvicorn` is the installed command, as in the image
                "PATH": os.pathsep.join((str(pathlib.Path(sys.executable).parent), os.environ["PATH"])),
                "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1",
                "HOME": str(self.folder), "TMPDIR": str(self.folder),
                "SPINE_DATABASE_URL": database, "SPINE_TENANT_ID": wc.T1,
                "SPINE_SESSION_SECRET": "fictional-shipped-command-secret"})
        case.addCleanup(self.stop)
        deadline = time.monotonic() + 120
        while not (listening := LISTENING.search(self.said())):
            case.assertIsNone(self.child.poll(), self.said())
            case.assertLess(time.monotonic(), deadline, "the API never listened: " + self.said())
            time.sleep(0.05)
        self.client = case.enterContext(httpx.Client(base_url=f"http://127.0.0.1:{listening[1]}", timeout=60,
                                                     trust_env=False))

    def said(self):
        return "\n".join(p.read_text(encoding="utf-8", errors="replace")
                         for p in sorted(self.folder.rglob("*")) if p.is_file())

    def stop(self):
        if self.child.poll() is None:
            self.child.terminate()
            try:
                self.child.wait(timeout=30)
            except subprocess.TimeoutExpired:
                self.child.kill()
                self.child.wait(timeout=30)
        return self.said()


class ShippedCommand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.ontology = wc.open_release(cls.conn)

    def _database_answers(self, yes):
        with psycopg.connect(db_util._ADMIN_DSN, autocommit=True) as admin:
            admin.execute(f"ALTER DATABASE postgres WITH ALLOW_CONNECTIONS {'true' if yes else 'false'}")

    def _links(self, client):
        """Her receipt and a stranger's question, each through its public door; and the link of a notice a seat
        approved, its text already sent an hour ago (past the window in which a fetch is taken for a preview)."""
        r = client.post("/api/reports", json={"reporter_ref": f"{wc.letters()}@example.edu",
                                              "content_text": "The fictional Loop Hall corridor light is out."})
        self.assertEqual((r.status_code, r.json().get("disposition")), (200, "admitted"), r.text)
        report, receipt = r.json()["report_id"], r.json()["receipt"]
        r = client.post("/ask", data={"words": "What does the campus hold about me? I lived in fictional Loop Hall."})
        self.assertEqual(r.status_code, 200)
        [asked] = ASK_LINK.findall(r.text)
        ada = f"ada-{wc.letters()}"
        notice, phones = wc.drafted(self.conn, self.ontology, {ada: {}})
        wc.approve(client, notice)
        client.cookies.clear()
        [(noticed,)] = self.conn.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, recipient_ref, channel, endpoint, state, "
            "accepted_at) VALUES (%s, %s, %s, 'sms', %s, 'dispatched', now() - interval '61 minutes') "
            "RETURNING page_token::text", (wc.T1, notice, ada, phones[ada])).fetchall()
        return report, {"receipt": f"/r/{receipt}", "notice": f"/n/{noticed}", "ask": f"/ask/{asked}"}

    def _contests(self, report):
        return self.conn.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id = %s "
                                 "AND concerns->>'report_id' = %s", (wc.T1, report)).fetchone()[0]

    def test_no_link_a_person_opens_is_in_anything_the_shipped_command_writes(self):
        """Red before the cure: `the shipped command wrote the receipt link`, the same for the notice and the ask
        link, and one line for every health check."""
        shipped = Started(self, shipped_argv(), db_util.DSN)
        logged = [*(a for a in shipped_argv() if a != "--no-access-log"), "--access-log"]
        control = Started(self, logged, db_util.DSN)

        before = len(shipped.said())
        for _ in range(HEALTH_CHECKS):
            self.assertEqual(shipped.client.get("/healthz").json(), {"status": "up"})
        health_bytes = len(shipped.said()) - before

        report, links = self._links(shipped.client)
        self.assertEqual(shipped.client.get(links["receipt"]).status_code, 200)
        contest = shipped.client.post(links["receipt"], data={"why": "Nobody told me the fictional hall was shut."})
        self.assertEqual(contest.status_code, 200)
        self.assertIn(HELD, contest.text)
        self.assertEqual(self._contests(report), 1, "her contest was not filed")

        absent = {"receipt": "/r/x", "notice": "/n/00000000-0000-4000-8000-00000000dead", "ask": "/ask/" + "x" * 43}

        def read(paths):
            """Each page as each process serves it: the same status and bytes, whatever the log does."""
            statuses = {}
            for door, path in paths.items():
                ours, theirs = shipped.client.get(path), control.client.get(path)
                self.assertEqual((ours.status_code, ours.content), (theirs.status_code, theirs.content), door)
                statuses[door] = ours.status_code
            return statuses

        self.assertEqual(read(links), dict.fromkeys(links, 200))
        self.assertEqual(read(absent), dict.fromkeys(absent, 404))
        self.addCleanup(self._database_answers, True)
        self._database_answers(False)
        outage = read(links)
        self._database_answers(True)
        self.assertEqual((outage["receipt"], outage["ask"]), (503, 503))

        wrote, control_wrote = shipped.stop(), control.stop()
        # The failure names the door and never the link: a test that printed it would copy it into a log.
        for door, path in links.items():
            capability = path.rsplit("/", 1)[1]
            self.assertTrue(capability in control_wrote, f"the read cannot see a written {door} link")
            with self.subTest(door=door):
                self.assertFalse(capability in wrote, f"the shipped command wrote the {door} link")
        with self.subTest(door="health"):
            self.assertEqual(health_bytes, 0, f"{HEALTH_CHECKS} health checks were written to the log")


if __name__ == "__main__":
    unittest.main()
