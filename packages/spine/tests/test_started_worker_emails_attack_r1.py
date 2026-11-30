"""#502, the email slice, attacked (round one): ONE FAILING WIRE HOLDS BACK THE OTHER CHANNEL.

Three findings. Finding 1 (BLOCKING) is A1 to A3: a wire that cannot be reached. Finding 2 (BLOCKING) is A4: a wire
that stalls. Finding 3 (OPEN, an expected failure with its condition) is A5: an email row owed when the worker is
restarted without its email port.

`notify/send.py::_drive_queued` keeps ONE `unreachable` marker for the whole pass, across channels (the marker at
`unreachable = None`, and `if unreachable is None:` before `opened`), and drives a notice's rows in
`recipient_ref, channel` order, so a resident's `email` row comes before her `sms` row. Main's started worker held
no email wire, so the marker could only ever be the SMS wire's. This change gives the started worker its email wire,
and from then on:

- A1 (started). The email provider cannot be reached; the SMS provider answers. Every row after the first email row
  is "not attempted: the provider could not be reached", so the residents after it are not texted, and the words
  are said of an SMS provider nobody asked. Main's started worker, given the same environment, texts all three.
- A2 (started). The SMS provider cannot be reached; the email provider answers. A resident whose only reachable
  contact is email, after any resident with a number, is not emailed: the slice's own gain fails under the very
  outage a second channel is for.
- A3 (the beat, past the bound). Ten minutes later the held SMS rows are FAILED "not attempted: the provider could
  not be reached for longer than the bound" while the SMS seam that would have accepted them was never called:
  she is never texted, and the record says a provider failed that never was asked.
- A4 (started; finding 2, a different fault). The email provider reads each request and never answers. Each email
  row spends the email wire's whole deadline (20 s) of the beat's one send budget (30 s, shared by every channel),
  and a resident's email row goes first, so after about two residents the budget is spent and every later text
  waits for a later beat. Main's started worker texts all three at once. A cure of finding 1 alone (one marker per
  channel) does not cure this one.

Each witness reads the receiving side (a fake's ledger, or the in-process SMS seam's own list) and the rows. The
state is held by construction: a port bound and never listened on refuses every connection, and the email fake's
`stall` fate reads a request and never answers. The send clock of the in-process beats is passed in.

Fictional data only: `example.edu` addresses, `555 01xx` numbers, the loopback placeholders.
"""
import json
import os
import pathlib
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


class Recording:
    """An in-process SMS seam that records and accepts."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM{len(self.sent):032x}"


class OneDownWireHoldsBackTheOther(unittest.TestCase):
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
                                 env={**cls.env, "SPINE_SESSION_SECRET": "fictional-attack-session-secret"},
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
                    raise AssertionError("the API never answered its health check: " + cls._said("api"))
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

    def held_port(self):
        """A loopback port bound and never listened on: every connection to it is refused, nothing is written."""
        held = socket.socket()
        held.bind(("127.0.0.1", 0))
        self.addCleanup(held.close)
        return held.getsockname()[1]

    def run_worker(self, name, ports):
        env = {**self.env, **{k: str(v) for k, v in ports.items()}}
        child = self._spawn(name, [sys.executable, "-m", "packages.spine.worker", "--once"], env=env)
        self.assertEqual(child.wait(timeout=180), 0, self._said(name))
        beats = [json.loads(line.split("beat: ", 1)[1]) for line in self._said(name).splitlines()
                 if line.startswith("beat: {")]
        self.assertEqual(len(beats), 1, "the started worker did not beat once")
        return beats[0]

    def approved(self, people):
        notice, phones = wc.drafted(self.conn, self.ontology, people)
        wc.approve(self.client, notice)
        return notice, phones

    def test_a1_with_the_EMAIL_wire_down_a_started_worker_still_TEXTS_every_resident_with_a_number(self):
        """A1. Abe has a number and an address; Bob and Cid a number only. The SMS fake listens; the email port
        refuses every connection. Every one of the three numbers is texted on that beat and each SMS row is
        `dispatched`, as main's started worker does with the same environment."""
        abe, bob, cid = (f"{n}-{wc.letters()}" for n in ("abe", "bob", "cid"))
        notice, phone = self.approved({abe: {"email": wc.email_of(abe)}, bob: {}, cid: {}})
        sms = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(sms.stop)
        self.run_worker("email-down", {SMS_PORT: sms.port, EMAIL_PORT: self.held_port()})
        texted = [r["to_number"] for r in sms.rows()]
        rows = wc.rows(self.conn, notice)
        self.assertEqual(({who: texted.count(number) for who, number in phone.items()},
                          {who: rows[who][:2] for who in phone}),
                         (dict.fromkeys(phone, 1), {who: ("dispatched", "") for who in phone}),
                         "with the email wire down, residents with a working SMS wire were not texted")

    def test_a2_with_the_SMS_wire_down_a_started_worker_still_EMAILS_the_resident_who_has_only_an_address(self):
        """A2. Ann has a number only; Bea an address only. The email fake listens; the SMS port refuses every
        connection. Bea, whose only reachable contact is email, is emailed on that beat and her row is
        `dispatched`."""
        ann, bea = (f"{n}-{wc.letters()}" for n in ("ann", "bea"))
        notice, _ = self.approved({ann: {}, bea: {"sms": False, "email": wc.email_of(bea)}})
        inbox = FakeEmailProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.EMAIL_SENDER)
        self.addCleanup(inbox.stop)
        self.run_worker("sms-down", {SMS_PORT: self.held_port(), EMAIL_PORT: inbox.port})
        emailed = [r["to_address"] for r in inbox.rows()]
        self.assertEqual((emailed.count(wc.email_of(bea)), wc.rows(self.conn, notice, "email")[bea][:2]),
                         (1, ("dispatched", "")),
                         "with the SMS wire down, the resident whose only contact is email was not emailed")

    def test_a3_past_the_bound_an_SMS_row_is_never_FAILED_as_unreachable_while_its_seam_was_never_called(self):
        """A3. The beat, with the product's email adapter on a port that refuses every connection and an SMS
        seam that accepts. Two beats, the second eleven minutes after the first (past the ten-minute bound).
        Abe (number and address) and Bob (number only) are each texted once, and no SMS row is failed with
        words that say a provider could not be reached."""
        from packages.spine.notify.ses_shape import SesShapedEmail
        abe, bob = (f"{n}-{wc.letters()}" for n in ("abe", "bob"))
        notice, phone = self.approved({abe: {"email": wc.email_of(abe)}, bob: {}})
        sms = Recording()
        email = SesShapedEmail(port=self.held_port(), account=wc.ACCOUNT, secret=wc.SECRET,
                               sender=wc.EMAIL_SENDER, connect_seconds=0.5, total_seconds=1.5)
        first = wc.db_now(self.conn)
        for clock in (first, first + timedelta(minutes=11)):
            out = worker.beat(self.conn, tenant_id=T1, adapter=sms, email_adapter=email, now=wc.NOW,
                              send_clock=clock)
            self.assertNotIn("dispatch", out["errors"], out["errors"])
        rows = wc.rows(self.conn, notice)
        self.assertEqual(({who: sms.sent.count(number) for who, number in phone.items()},
                          {who: rows[who][:2] for who in phone}),
                         (dict.fromkeys(phone, 1), {who: ("dispatched", "") for who in phone}),
                         "an SMS row was failed as unreachable although its seam was never called")

    def test_a4_a_STALLING_email_provider_does_not_hold_back_the_TEXTS_of_one_urgent_notice(self):
        """A4 (finding 2). Abe, Bob and Cid each have a number and an address. The SMS fake answers at once; the
        email fake reads every request and never answers, so each email row costs the email wire's whole deadline
        (`ses_shape.EMAIL_TOTAL_SECONDS`, 20 s) out of the beat's send budget (`budget.SEND_BUDGET_SECONDS`, 30 s),
        and a resident's email row is driven before her SMS row. Every number is texted on that one beat, as
        main's started worker does with the same environment."""
        people = [f"{n}-{wc.letters()}" for n in ("abe", "bob", "cid")]
        notice, phone = self.approved({who: {"email": wc.email_of(who)} for who in people})
        sms = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(sms.stop)
        inbox = FakeEmailProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.EMAIL_SENDER,
                                  fates={wc.email_of(who): "stall" for who in people})
        self.addCleanup(inbox.stop)
        self.run_worker("email-stalls", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port})
        texted = [r["to_number"] for r in sms.rows()]
        rows = wc.rows(self.conn, notice)
        self.assertEqual(({who: texted.count(number) for who, number in phone.items()},
                          {who: rows[who][0] for who in phone}),
                         (dict.fromkeys(phone, 1), dict.fromkeys(phone, "dispatched")),
                         "a stalling email provider held back texts the SMS provider would have accepted")

    @unittest.expectedFailure
    def test_a5_an_email_row_OWED_when_the_email_port_is_withdrawn_still_reaches_a_HUMAN_past_the_bound(self):
        """EXPECTED_FAILURE: #502 email slice, a row whose channel has no seam on a pass is skipped as unroutable before the not-attempted bound is asked, so once a worker is restarted without SPINE_EMAIL_FAKE_PORT an email row it owed stays queued for ever, and a queued leg holds an ordinary person's follow-up open, so no human is ever asked
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/wires.py
        EXPECTED_FAILURE_PATH: packages/spine/worker.py

        OPEN (finding 3): the condition is a configuration that changes while an episode is open, which nobody has
        said is supported: the worker restarted without the email port while an email row is owed. Dee has an
        address and no number. A started worker with both ports, the email port refusing every connection, leaves
        her email row queued (not attempted). A started worker with the SMS port only counts it unroutable. A beat
        eleven minutes on (past the ten-minute bound), still without an email seam. Property: by then her row is no
        longer an owed leg that nothing drives (it is failed, or she has an open follow-up task). On main, whose
        started worker ignores the email port, her only row is the SMS leg withheld `no_endpoint`, which the
        follow-up keeps owed."""
        dee = f"dee-{wc.letters()}"
        notice, _ = self.approved({dee: {"sms": False, "email": wc.email_of(dee)}})
        sms = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(sms.stop)
        self.run_worker("email-owed", {SMS_PORT: sms.port, EMAIL_PORT: self.held_port()})
        self.run_worker("email-withdrawn", {SMS_PORT: sms.port})
        with self.conn.cursor() as cur:
            cur.execute("SELECT max(created_at) FROM spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            minted = cur.fetchone()[0]
        out = worker.beat(self.conn, tenant_id=T1, adapter=Recording(), now=wc.NOW,
                          send_clock=minted + timedelta(minutes=11))
        self.assertNotIn("dispatch", out["errors"], out["errors"])
        email = wc.rows(self.conn, notice, "email").get(dee, ("",))[0]
        tasks = wc.tasks(self.conn, notice).get(dee, [])
        self.assertTrue(email != "queued" or any(is_open for _, is_open in tasks),
                        "an email row owed with no seam to drive it held her follow-up past the bound")


if __name__ == "__main__":
    unittest.main()
