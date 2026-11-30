"""#502, the email slice, the attacker's round one: what the second wire does to the first, and to the link a
person is emailed to stop it.

Every act is a public entry. The API is started as its own process (`uvicorn`, with the deploy's session secret, as
the change's own witness starts it); the SMS provider fake and the email provider fake each run as their own
process; the worker is started the supported way (`python -m packages.spine.worker --once`) with the two fakes'
PORTS in its environment and nothing else new, as the change's description claims it. A seat approves each notice
over HTTP. What happened is read from the receiving side: each fake's own ledger, and the started API's answer to
the opt-out link a person was emailed.

A wire that is "down" is a loopback port nothing listens on (a connection to it is refused); a wire that stalls is
the email fake's own `stall` fate (it reads the request and never answers): each is a state built before the run,
never this machine's speed.

Run against main's product bytes (38beff15's `worker.py` and `notify/wires.py`, no `notify/ses_shape.py`) beside this
change's test helpers, every blocking witness here passes: main ignores the email port, so every text goes, no email
is sent, and a resident with no number is left to a human. Fictional data only: `example.edu` residents, area code
415 and `555 01xx` numbers, placeholder credentials.
"""
import os
import pathlib
import re
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests.email_provider_fake import FakeEmailProvider  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T1 = wc.T1
SMS_PORT, EMAIL_PORT = "SPINE_SMS_FAKE_PORT", "SPINE_EMAIL_FAKE_PORT"
BOTH_WIRED = "worker: wires — sms (the loopback provider fake), email (the loopback provider fake)"
SESSION_SECRET = "SPINE_SESSION_SECRET"
STOP_LINK = re.compile(r"/stop-email/([A-Za-z0-9_-]+)")


class Accepting:
    """An in-process SMS seam that accepts every text: the worker's SMS wire, healthy."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM{len(self.sent):032x}"


def dead_port() -> int:
    """A loopback port that was free a moment ago and that nothing listens on: a wire that is down."""
    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()
    return port


class StartedWorkerEmailsAttackR1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.artifacts = pathlib.Path(tempfile.mkdtemp(prefix="started-worker-emails-attack-"))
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
                                 env={**cls.env, SESSION_SECRET: "fictional-started-session-secret"},
                                 pass_fds=(listener.fileno(),))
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

    def sms_fake(self):
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(fake.stop)
        return fake

    def mail_fake(self, fates=None):
        fake = FakeEmailProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.EMAIL_SENDER, fates=fates)
        self.addCleanup(fake.stop)
        return fake

    def run_worker(self, name, ports):
        """The worker, started as the description claims it: the two ports, nothing else new."""
        env = {**self.env, **{k: str(v) for k, v in ports.items()}}
        child = self._spawn(name, [sys.executable, "-m", "packages.spine.worker", "--once"], env=env)
        status = child.wait(timeout=240)
        said = self._said(name)
        boot = [line for line in said.splitlines() if line.startswith("worker: wires")]
        return status, said, boot

    def approved(self, people):
        notice, phones = wc.drafted(self.conn, self.ontology, people)
        wc.approve(self.client, notice)
        return notice, phones

    def letters(self, name):
        return f"{name}-{wc.letters()}"

    # ── BLOCKING ─────────────────────────────────────────────────────
    def test_R1_an_email_provider_that_is_DOWN_never_holds_back_a_TEXT_on_a_working_SMS_wire(self):
        """BLOCKING. One urgent notice: Amy has a number and an address, Ben a number only. The SMS fake is up;
        the email port names a wire that is down. Every text must still go on this beat, as it does on main
        (where the worker reads no email port at all).

        The fault: `_drive_queued` (packages/spine/notify/send.py, the `unreachable` marker set at the first
        `SendNotAttempted` and read before every later row) keeps ONE marker for the whole pass across channels,
        and the rows are ordered `recipient_ref, channel`, so `email` comes before `sms`. Amy's email finds the
        wire down, and from then on no row of the pass is offered to any wire: Amy's and Ben's texts stay
        `queued` "not attempted: the provider could not be reached" (untrue: the SMS provider was never asked),
        and past the ten-minute bound they are failed. A person in harm's way whose phone works is not warned
        because a second provider is down."""
        amy, ben = self.letters("amy"), self.letters("ben")
        notice, phones = self.approved({amy: {"email": wc.email_of(amy)}, ben: {}})
        sms = self.sms_fake()
        status, said, _ = self.run_worker("email-down", {SMS_PORT: sms.port, EMAIL_PORT: dead_port()})
        self.assertEqual(status, 0, said)
        texted = {r["to_number"] for r in sms.rows()}
        self.assertEqual(sorted(set(phones.values()) - texted), [],
                         "a working SMS wire was not offered these residents' texts while the email wire was down")

    def test_R2_an_email_provider_that_STALLS_never_keeps_a_TEXT_out_of_the_beat(self):
        """BLOCKING. One urgent notice to Amy, Ben and Cal, each with a number and an address. The SMS fake
        answers at once; the email fake reads every request and never answers (its `stall` fate). Every text must
        still go on this beat, as it does on main.

        The fault: the same pass drives each person's email BEFORE her text (`ORDER BY recipient_ref, channel`
        in `_drive_queued`, packages/spine/notify/send.py), and each stalled email spends the email wire's whole
        deadline (`ses_shape.EMAIL_TOTAL_SECONDS`, 20 s) out of the beat's 30 s send budget (`budget.py`). Amy's
        email (20 s), Amy's text, Ben's email (40 s): the budget is spent, and Ben's and Cal's texts stay
        `queued` for a later beat, where the next stalled emails spend it again. A hall's urgent texts trickle out
        one or two a beat because the secondary channel's provider is slow."""
        amy, ben, cal = (self.letters(n) for n in ("amy", "ben", "cal"))
        people = {who: {"email": wc.email_of(who)} for who in (amy, ben, cal)}
        notice, phones = self.approved(people)
        sms = self.sms_fake()
        inbox = self.mail_fake({wc.email_of(who): "stall" for who in (amy, ben, cal)})
        status, said, _ = self.run_worker("email-stalls", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port})
        self.assertEqual(status, 0, said)
        texted = {r["to_number"] for r in sms.rows()}
        self.assertEqual(sorted(set(phones.values()) - texted), [],
                         "these residents' texts were kept out of the beat by a stalling email provider")

    def test_R3_every_email_a_started_worker_sends_carries_an_OPT_OUT_link_the_started_API_honours(self):
        """BLOCKING. Ruling 116: every email carries its own opt-out link. Dee's only contact is an address. The
        API is started with the deploy's session secret; the worker is started as the description claims it,
        with the two ports and nothing else new. Either the worker refuses to boot the email wire without the
        key that signs the link (naming the variable, and sending nothing), or every link it emails is one the
        started API honours (the confirm page, HTTP 200).

        The fault: `send._stop_key` (packages/spine/notify/send.py) signs each link with `SPINE_SESSION_SECRET`,
        and with it unset with a per-process random key, which no other process can check; `wires.assemble`
        (packages/spine/notify/wires.py) boots the email wire without asking for the key. So every email the
        started worker sends tells its reader "To stop routine campus notices by email, open this link", and the
        API answers that link with "This link stops nothing". On main a started worker sends no email."""
        dee = self.letters("dee")
        self.approved({dee: {"sms": False, "email": wc.email_of(dee)}})
        sms, inbox = self.sms_fake(), self.mail_fake()
        status, said, boot = self.run_worker("opt-out", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port})
        if status != 0:
            self.assertIn(SESSION_SECRET, said)
            self.assertEqual((inbox.rows(), inbox.connections()), ([], 0))
            return
        if boot != [BOTH_WIRED]:
            return  # no email wire, so no email and no link (main's product)
        emailed = inbox.rows()
        self.assertTrue(any(r["to_address"] == wc.email_of(dee) for r in emailed), said)
        answers = []
        for row in emailed:
            links = STOP_LINK.findall(row["body"] or "")
            self.assertEqual(len(links), 1, "an email without exactly one opt-out link")
            answers.append(self.client.get(f"/stop-email/{links[0]}").status_code)
        self.assertEqual(answers, [200] * len(emailed),
                         "the started API refuses the opt-out links the started worker emailed")

    def test_R5_an_email_only_resident_owed_an_email_when_the_email_wire_is_REMOVED_still_gets_a_human(self):
        """BLOCKING. The description's undo: "with no SPINE_EMAIL_FAKE_PORT set the worker behaves exactly as
        before", and "there is no migration and no data". Eva's only contact is an address. A started worker with
        both ports, the email wire down, mints her email row and leaves it `queued`, not attempted. The worker then
        runs without the email port (the description's undo, or an email provider taken out of service): here
        `worker.beat` with a healthy SMS seam and no email seam, two hours on by the product's own clock seams
        (`now`, `send_clock`), counted from her own row. By then she must have been emailed or have an open
        follow-up for a human, as she has on main, where no email row is minted and her missing number leaves her
        to a human.

        The fault: `_drive_queued` (packages/spine/notify/send.py) skips a row whose channel has no seam
        (`unroutable`) BEFORE it asks the not-attempted bound, and restore_reach
        (packages/spine/notify/restore_reach.py) holds an ordinary person's task open while any leg of hers is
        `queued`. So her email leg is never failed and her task never opens until the notice itself ends (its
        expiry defaults to seven days): a person in harm's way with no email and no human."""
        eva = self.letters("eva")
        notice, _ = self.approved({eva: {"sms": False, "email": wc.email_of(eva)}})
        sms = self.sms_fake()
        status, said, _ = self.run_worker("email-owed", {SMS_PORT: sms.port, EMAIL_PORT: dead_port()})
        self.assertEqual(status, 0, said)
        later = wc.rows(self.conn, notice)[eva][4] + timedelta(hours=2)
        out = worker.beat(self.conn, tenant_id=T1, adapter=Accepting(), email_adapter=None, now=later,
                          send_clock=later)
        for organ in ("lifecycle", "dispatch", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        held = wc.tasks(self.conn, notice).get(eva, [])
        self.assertTrue(any(is_open for _, is_open in held),
                        "two hours after the email wire was removed she has no email and no open follow-up")

    # ── OPEN ─────────────────────────────────────────────────────────
    @unittest.expectedFailure
    def test_R4_an_SMS_provider_that_is_DOWN_never_holds_back_an_EMAIL_on_a_working_email_wire(self):
        """EXPECTED_FAILURE: #502, the shared not-attempted marker in _drive_queued: with the SMS wire down and the email wire up, a resident whose only reachable contact is email and who is ordered after any queued text is never offered to the email wire, and her row is recorded as "the provider could not be reached" though the email provider was never asked; nobody is worse off than main, where a started worker sends no email, but the second channel fails exactly when the first one is down
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py

        OPEN. One urgent notice: Amy has a number only, Bea an address only. The SMS port names a wire that is
        down; the email fake is up. Bea must be emailed on this beat: email is the second channel, and the SMS
        wire being down is when it matters. The same marker as R1 (`unreachable`, set at Amy's text) keeps Bea's
        email from the email wire."""
        amy, bea = self.letters("amy"), self.letters("bea")
        self.approved({amy: {}, bea: {"sms": False, "email": wc.email_of(bea)}})
        inbox = self.mail_fake()
        status, said, boot = self.run_worker("sms-down", {SMS_PORT: dead_port(), EMAIL_PORT: inbox.port})
        self.assertEqual((status, boot), (0, [BOTH_WIRED]), said)
        self.assertTrue(any(r["to_address"] == wc.email_of(bea) for r in inbox.rows()),
                        "a working email wire was not offered her email while the SMS wire was down")


if __name__ == "__main__":
    unittest.main()
