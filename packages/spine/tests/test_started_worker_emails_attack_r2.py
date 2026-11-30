"""#502, the email slice, the attacker's confirm round: what the cure's order (every text of a pass before any email)
does to a resident whose ONLY reachable contact is an address, when the SMS provider stalls.

Every act is a public entry. The API is started as its own process (`uvicorn`, with the deploy's session secret); the
SMS provider fake and the email provider fake each run as their own process; the worker is started the supported way
(`python -m packages.spine.worker --once`) with the two fakes' ports AND the session secret the API holds, as the
change's description claims a deploy starts it. A seat approves the notice over HTTP. What happened is read from the
receiving side: the email fake's own ledger, and the follow-up the product opened for a human.

A provider that stalls is the SMS fake's own `stall` fate (it reads every request and never answers inside the
adapter's deadline): a state built before the run, never this machine's speed. Each stalled text spends the SMS
wire's whole deadline (`twilio_shape.SMS_TOTAL_SECONDS`, 20 s) out of the beat's send budget
(`budget.SEND_BUDGET_SECONDS`, 30 s), so two stalled texts spend it by construction.

Run against main's product bytes (38beff15's `notify/send.py`, `worker.py` and `notify/wires.py`, no
`notify/ses_shape.py`) beside this change's test helpers, the blocking witness passes: main ignores the email port,
and a resident with no number is left to a human on the beat. Fictional data only: `example.edu` residents, area
code 415 and `555 01xx` numbers, placeholder credentials.
"""
import os
import pathlib
import socket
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
from packages.spine.tests.email_provider_fake import FakeEmailProvider  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T1 = wc.T1
SMS_PORT, EMAIL_PORT = "SPINE_SMS_FAKE_PORT", "SPINE_EMAIL_FAKE_PORT"
SESSION_SECRET = "SPINE_SESSION_SECRET"
KEY = "fictional-started-session-secret"


class StartedWorkerEmailsAttackR2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.artifacts = pathlib.Path(tempfile.mkdtemp(prefix="started-worker-emails-attack-r2-"))
        cls.env = {"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1",
                   "SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": T1}
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.ontology = wc.open_release(cls.conn)
        cls.children = []
        cls.addClassCleanup(cls._reap_all)
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        port = listener.getsockname()[1]
        try:
            cls.api = cls._spawn("api", [sys.executable, "-m", "uvicorn", "packages.spine.api.app:app", "--fd",
                                         str(listener.fileno()), "--no-access-log"],
                                 env={**cls.env, SESSION_SECRET: KEY}, pass_fds=(listener.fileno(),))
            cls.client = httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=10, trust_env=False)
            cls.addClassCleanup(cls.client.close)
            deadline = time.monotonic() + 60
            while True:
                if cls.api.poll() is not None:
                    raise AssertionError(cls._said("api"))
                try:
                    if cls.client.get("/healthz").json() == {"status": "up"}:
                        break
                except (httpx.TransportError, ValueError):
                    pass
                if time.monotonic() > deadline:
                    raise AssertionError("the API never answered its health check")
                time.sleep(0.05)
        finally:
            listener.close()

    @classmethod
    def _spawn(cls, name, argv, *, env, pass_fds=()):
        out = (cls.artifacts / f"{name}.stdout").open("wb")
        err = (cls.artifacts / f"{name}.stderr").open("wb")
        child = subprocess.Popen(argv, cwd=REPO, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                 pass_fds=pass_fds)
        out.close()
        err.close()
        cls.children.append(child)
        return child

    @classmethod
    def _reap_all(cls):
        for child in cls.children:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=10)

    @classmethod
    def _said(cls, name):
        return "\n".join((cls.artifacts / f"{name}.{s}").read_text(errors="replace")
                         for s in ("stdout", "stderr") if (cls.artifacts / f"{name}.{s}").exists())

    def run_worker(self, name, ports):
        """The worker as the description says a deploy starts it: the two ports and the API's session secret."""
        env = {**self.env, SESSION_SECRET: KEY, **{k: str(v) for k, v in ports.items()}}
        child = self._spawn(name, [sys.executable, "-m", "packages.spine.worker", "--once"], env=env)
        status = child.wait(timeout=240)
        return status, self._said(name)

    def letters(self, name):
        return f"{name}-{wc.letters()}"

    # ── BLOCKING ─────────────────────────────────────────────────────
    def test_S1_a_STALLING_SMS_provider_never_keeps_an_EMAIL_ONLY_resident_from_both_her_email_and_her_human(self):
        """BLOCKING. One urgent notice: Amy and Ben each have a number; Bea has no number, only an address. The SMS
        provider stalls on every text; the email provider is healthy. On this one beat Bea must be emailed, or (as on
        main, where her missing number leaves her to a human) have an open follow-up for a human.

        The fault: the cure's order (`ORDER BY channel <> 'sms', recipient_ref, channel` in `_drive_queued`,
        packages/spine/notify/send.py) hands every text of the pass to the wire before any email, and the beat's one
        send budget is asked before each row (`budget.spent()`, the same function). Amy's stalled text (20 s) and
        Ben's (40 s) spend the 30 s budget, so Bea's email, her only leg, is counted `over_budget` and stays `queued`
        (never failed at the not-attempted bound: it was never offered); and restore_reach
        (packages/spine/notify/restore_reach.py) holds an ordinary person's follow-up while any leg of hers is
        `queued`. She has no email and no human on the beat, and on every later beat while texts are still owed
        (two stalled texts per beat: four kept her two beats with neither, and a hall of forty would keep her
        twenty). Round one's order (by recipient) emailed her after Amy's text; main asks her human on the beat."""
        amy, ben, bea = (self.letters(n) for n in ("amy", "ben", "bea"))
        notice, _ = wc.drafted(self.conn, self.ontology,
                               {amy: {}, ben: {}, bea: {"sms": False, "email": wc.email_of(bea)}})
        wc.approve(self.client, notice)
        sms = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                           default={"fate": "stall", "seconds": 120})
        self.addCleanup(sms.stop)
        inbox = FakeEmailProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.EMAIL_SENDER)
        self.addCleanup(inbox.stop)
        status, said = self.run_worker("sms-stalls", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port})
        self.assertEqual(status, 0, said)
        emailed = any(r["to_address"] == wc.email_of(bea) for r in inbox.rows())
        human = any(is_open for _, is_open in wc.tasks(self.conn, notice).get(bea, []))
        self.assertTrue(emailed or human,
                        "a stalling SMS provider kept an email-only resident from her email and from a human")


if __name__ == "__main__":
    unittest.main()
