"""#502, the email slice: A STARTED WORKER EMAILS. The primary proof, read from the receiving side.

Four processes and nothing in-process between them: the API (`uvicorn` on a listener this test hands over), the SMS
provider fake (`sms_provider_fake.py`), the email provider fake (`email_provider_fake.py`, its own ledger), and the
worker, started the supported way (`python -m packages.spine.worker --once`) with the two fakes' PORTS in its
environment and the session secret the API holds (a deploy hands both runtimes the same one; E17 starts it without). A signed-in seat approves the notice (and throws the freeze) over HTTP to the started API. What
happened is read where a stranger would read it: each fake's ledger, the database's rows and seals, and the worker's
own output. Where the point is one organ's rule rather than the process (the address wall, the campus enclosure, a
provider nothing answers for, a worker's successor), the witness drives `worker.beat` in this process with the
product's own `SesShapedEmail` against the same fake process.

The failures this slice names, each witnessed below:

- E1. A started worker sends no email: `main()` hands it no email seam, so no email row is minted.
- E2. An accept is recorded as more than `dispatched`, or without the fake's message id; an answer whose id is
  no id (here: the address itself) is kept as one; the record names a provider rather than the fake.
- E3. A refusal, a stall or a death leaks an address into a row's detail, a seal, or a log line.
- E4. A stall is recorded as anything but `outcome_ambiguous`. E5. So is the fake's death mid-call.
- E6. An address outside the fictional domains reaches the wire.
- E7. The email wire drives a campus that is not synthetic.
- E8. A provider nothing answers for moves her row to `sending`, which has no way back.
- E9. Under a standing freeze the worker connects to the email provider.
- E10. The email wire's deadline breaks the budget's inequality and the worker boots anyway.
- E11. With only the SMS port set, the boot line changes or an email row is minted.
- E12. An email port that is not a port, or an email port without the SMS port, boots silently.
- E13. A worker killed mid-email leaves her to be emailed twice by its successor.
- E14. A provider answering 5xx or 429 is taken as a refusal, a 307 as anything but one, or an address that is not
  one address (a comma pair) passes the wall.

Round two (the attacker's R1 to R5, each driven here WITH the deploy's session secret, so the email wire starts):

- E15. An email wire that is down keeps a text from a working SMS wire (R1), or an SMS wire that is down keeps an
  email from a working email wire (R4).
- E16. A stalling email provider spends the beat's budget before the texts (R2).
- E17. An emailed opt-out link is one the started API does not honour (R3), or, with no session secret, the email
  wire starts anyway.
- E18. A resident whose only leg is an email no pass can drive (the email wire taken away) is held without a human
  (R5).

**NO WAIT HERE MUST OUTLAST ANYTHING.** Each process is waited for by its exit or for a STATE (the API's health
answer, a fake's "ready" line, a row in a fake's ledger). The successor's clock is passed in.

Red on the tree before the wiring: the boot says `email (no provider)`, no email row is minted, the ledger is empty.
Fictional data only: `example.edu` residents (and one address built at run time under the reserved `.invalid`
domain, outside the register), area code 415 and `555 01xx` numbers, a placeholder credential.
"""
import json
import os
import pathlib
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import timedelta
from unittest import mock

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
SMS_WIRED = "worker: wires — sms (the loopback provider fake), email (no provider)"
BOTH_WIRED = "worker: wires — sms (the loopback provider fake), email (the loopback provider fake)"
OUTSIDE = "not sent: the address is outside the fictional domains"
REFUSED = "refused by the provider: HTTP 400"
DEADLINE = "no complete answer within the deadline"
ENDED = "the connection ended without a complete answer"
NOT_REACHED = "not attempted: the provider could not be reached"
NO_ID = "an accepting answer without a message id"
NO_SEAM = "not attempted: no wire for this channel was held for longer than the bound"
SESSION_SECRET = "SPINE_SESSION_SECRET"
KEY = "fictional-started-session-secret"
KEYLESS = ("worker: wires — sms (the loopback provider fake), email (not started: SPINE_SESSION_SECRET is unset, so "
           "the API could not honour the opt-out link each email carries)")
STOP_LINK = re.compile(r"/stop-email/([A-Za-z0-9_-]+)")
#: Short deadlines for the in-process adapter: a black-holed connect costs half a second, not five.
FAST = {"connect_seconds": 0.5, "total_seconds": 1.5}


def _asm(*parts):
    """A shape assembled at run time, so the tree's fictional-data scans never see it whole."""
    return "".join(parts)


def _dead_port() -> int:
    """A loopback port that was free a moment ago and that nothing listens on: a wire that is down."""
    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()
    return port


class Recording:
    """An in-process SMS seam beside the real email adapter: it records, and accepts. It declares no
    `fictional_only`, so the enclosure witness sees the email wire's own declaration alone."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM{len(self.sent):032x}"


class StartedWorkerEmails(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.artifacts = pathlib.Path(tempfile.mkdtemp(prefix="started-worker-emails-"))
        print(f"started-worker-emails artifacts: {cls.artifacts}", flush=True)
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
                                 env={**cls.env, SESSION_SECRET: KEY},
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
            listener.close()  # the serving child holds the only open copy now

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

    # ── helpers ──────────────────────────────────────────────────────
    def sms_fake(self):
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(fake.stop)
        return fake

    def mail_fake(self, fates=None):
        fake = FakeEmailProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.EMAIL_SENDER, fates=fates)
        self.addCleanup(fake.stop)
        return fake

    def adapter(self, port):
        from packages.spine.notify.ses_shape import SesShapedEmail
        return SesShapedEmail(port=port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.EMAIL_SENDER, **FAST)

    def start_worker(self, name, ports, *, key=True):
        """The worker with the fakes' ports and, as a deploy hands it to both runtimes, the API's session secret
        (`key=False`: without it)."""
        env = {**self.env, **({SESSION_SECRET: KEY} if key else {}), **{k: str(v) for k, v in ports.items()}}
        return self._spawn(name, [sys.executable, "-m", "packages.spine.worker", "--once"], env=env)

    def run_worker(self, name, ports, *, status=0, key=True):
        child = self.start_worker(name, ports, key=key)
        self.assertEqual(child.wait(timeout=180), status, self._said(name))
        said = self._said(name)
        beats = [json.loads(line.split("beat: ", 1)[1]) for line in said.splitlines()
                 if line.startswith("beat: {")]
        boot = [line for line in said.splitlines() if line.startswith("worker: wires")]
        return said, beats, boot

    def approved(self, people):
        notice, phones = wc.drafted(self.conn, self.ontology, people)
        wc.approve(self.client, notice)
        return notice, phones

    def letters(self, name):
        return f"{name}-{wc.letters()}"

    def beat(self, email_adapter, **kw):
        out = worker.beat(self.conn, tenant_id=T1, adapter=Recording(), email_adapter=email_adapter,
                          now=wc.NOW, **kw)
        for organ in ("lifecycle", "dispatch", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def page_tokens(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, page_token FROM spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s AND channel = 'email'", (T1, notice))
            return dict(cur.fetchall())

    def last_beat(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s", (T1,))
            return cur.fetchone()[0]

    # ── the witnesses ────────────────────────────────────────────────
    def test_a_a_STARTED_worker_EMAILS_each_resident_and_records_only_what_the_fake_holds(self):
        """E1-E6, started. Seven residents of one urgent notice (its channels fire in parallel): Ada has a number
        and an address; Bea, Dov, Eli and Fay an address only (their only reachable contact is email); Cal's
        email is refused; Dov's stalls; Eli's accept carries her address where its id should be; Eve's address is
        outside the fictional domains; the fake dies on Fay's.

        The receiving side: six requests, each with the placeholder credential and the configured sender,
        Eve's never (and six connections: hers was never opened). The rows: Ada and Bea `dispatched` with the
        fake's own message id, never more; Cal `failed` in fixed words; Dov, Eli and Fay `outcome_ambiguous`;
        Eve `failed` by the wall; every email move sealed as the fake's. What Ada's inbox received carries her
        own notice page's link and her opt-out link. Nowhere in the worker's or the API's output, a row's
        detail, a receipt or a seal is an address or the credential.

        First red (main): `([SMS_WIRED], 0, 0)`: the boot says `email (no provider)`, no email row, an empty
        ledger."""
        ada, bea, cal, dov, eli, eve, fay = (self.letters(n) for n in ("ada", "bea", "cal", "dov", "eli", "eve",
                                                                         "fay"))
        outside = _asm(eve, "@resident", ".invalid")
        mail = {who: wc.email_of(who) for who in (ada, bea, cal, dov, eli, fay)}
        notice, phone = self.approved({ada: {"email": mail[ada]}, bea: {"sms": False, "email": mail[bea]},
                                       cal: {"email": mail[cal]}, dov: {"sms": False, "email": mail[dov]},
                                       eli: {"sms": False, "email": mail[eli]},
                                       eve: {"email": outside}, fay: {"sms": False, "email": mail[fay]}})
        sms = self.sms_fake()
        inbox = self.mail_fake({mail[cal]: "refuse", mail[dov]: "stall", mail[eli]: "id_is_the_address",
                                mail[fay]: "die"})
        said, beats, boot = self.run_worker("emails", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port})
        rows = wc.rows(self.conn, notice, "email")
        ledger = inbox.rows()
        self.assertEqual((boot, len(rows), len(ledger)), ([BOTH_WIRED], 7, 6), said)
        self.assertEqual(len(beats), 1, said)
        self.assertEqual(beats[0].get("errors", {}), {}, said)

        self.assertEqual(sorted(r["to_address"] for r in ledger), sorted(mail.values()))
        self.assertEqual(inbox.connections(), 6)
        self.assertTrue(all(r["credential_ok"] == 1 and r["from_address"] == wc.EMAIL_SENDER for r in ledger))
        held = {r["to_address"]: r for r in ledger}
        self.assertEqual({who: held[mail[who]]["decision"] for who in mail},
                         {ada: "accepted", bea: "accepted", cal: "refused", dov: "stalled", eli: "accepted",
                          fay: None})
        self.assertEqual(rows[ada][:3], ("dispatched", "", held[mail[ada]]["message_id"]))
        self.assertEqual(rows[bea][:3], ("dispatched", "", held[mail[bea]]["message_id"]))
        self.assertIsNotNone(rows[ada][3])
        self.assertEqual(rows[cal][:2], ("failed", REFUSED))
        self.assertEqual(rows[dov][:2], ("outcome_ambiguous", DEADLINE))
        self.assertEqual(rows[eli][:3], ("outcome_ambiguous", NO_ID, None))
        self.assertEqual(rows[eve][:2], ("failed", OUTSIDE))
        self.assertEqual(rows[fay][:2], ("outcome_ambiguous", ENDED))
        tokens = self.page_tokens(notice)
        self.assertIn(f"/n/{tokens[ada]}", held[mail[ada]]["body"])
        self.assertTrue(held[mail[ada]]["subject"])
        # E17: every emailed opt-out link is one the started API honours (its confirm page), and Ada's stops.
        links = {r["to_address"]: STOP_LINK.findall(r["body"] or "") for r in ledger}
        self.assertEqual({len(found) for found in links.values()}, {1}, "an email without exactly one opt-out link")
        self.assertEqual({a: self.client.get(f"/stop-email/{found[0]}").status_code for a, found in links.items()},
                         dict.fromkeys(links, 200))
        self.assertEqual(self.client.post(f"/stop-email/{links[mail[ada]][0]}").status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT payload->>'wire' FROM spine.event_staging WHERE tenant_id = %s "
                        "AND literal = 'delivery.state_changed' AND payload->>'channel' = 'email'", (T1,))
            self.assertEqual(cur.fetchall(), [("fake",)])
        texted = wc.rows(self.conn, notice)
        self.assertEqual({w: texted[w][0] for w in phone}, dict.fromkeys(phone, "dispatched"))

        # THE SEARCH, and its failure names the place, never the value.
        texts = {"worker": said, "api": self._said("api"), "details": wc.details_text(self.conn),
                 "seals": wc.seals_text(self.conn)}
        for name, text in texts.items():
            self.assertFalse(any(n in text for n in wc.secret_needles()), f"the {name} output carries the "
                                                                          "credential")
            self.assertFalse(any(a in text for a in (*mail.values(), outside)),
                             f"the {name} output carries an address")
        cells = inbox.every_cell()
        self.assertTrue(mail[ada] in cells, "the ledger search does not read what it claims to")
        self.assertFalse(any(n in cells for n in wc.secret_needles()), "the fake's ledger carries the credential")

    def test_b_with_ONLY_the_SMS_port_the_boot_line_is_UNCHANGED_and_no_email_row_is_minted(self):
        """E11. An email fake listens, but only the SMS port is configured: the boot line is the SMS slice's,
        byte for byte; the resident is texted; no email row is minted and the email fake took no connection."""
        gus = self.letters("gus")
        notice, phone = self.approved({gus: {"email": wc.email_of(gus)}})
        sms, inbox = self.sms_fake(), self.mail_fake()
        said, beats, boot = self.run_worker("sms-only", {SMS_PORT: sms.port})
        self.assertEqual(boot, [SMS_WIRED], said)
        self.assertEqual(wc.rows(self.conn, notice, "email"), {})
        self.assertEqual((inbox.rows(), inbox.connections()), ([], 0))
        self.assertEqual(wc.rows(self.conn, notice)[gus][0], "dispatched")

    def test_c_an_email_PORT_that_is_not_a_port_or_without_the_SMS_port_refuses_the_boot(self):
        """E12. The email configuration is a port, as the SMS one is, and it rides behind the SMS seam: a value
        that is not a port is refused at boot naming the variable and never repeating the value; an email port
        with no SMS port is refused naming both. Neither touches the database.

        First red (main): the worker ignores the variable, boots and beats."""
        before = self.last_beat()
        sms = self.sms_fake()
        for i, value in enumerate((_asm("8080", "@", "evil", ".example"), "127.0.0.1:8080", "0", "65536",
                                   " 8080", "")):
            with self.subTest(value=value):
                said, beats, _ = self.run_worker(f"refused-{i}", {SMS_PORT: sms.port, EMAIL_PORT: value},
                                                 status=1)
                self.assertIn(EMAIL_PORT, said)
                if value.strip():
                    self.assertNotIn(value.strip(), said.replace(EMAIL_PORT, ""))
                self.assertEqual(beats, [])
        said, beats, _ = self.run_worker("email-alone", {EMAIL_PORT: "47123"}, status=1)
        self.assertIn(EMAIL_PORT, said)
        self.assertIn(SMS_PORT, said)
        self.assertEqual(beats, [])
        self.assertEqual(self.last_beat(), before)

    def test_c_b_the_email_wires_deadline_is_held_to_the_budgets_inequality(self):
        """E10. Thirty seconds of budget plus the email wire's whole call stays under the sixty after which a
        sweep calls a send unknown; an email total that broke it would refuse the boot, as the SMS one does."""
        from packages.spine.notify import budget, ses_shape, wires
        from packages.spine.notify.send import SEND_UNKNOWN_SECONDS
        self.assertLess(budget.SEND_BUDGET_SECONDS + ses_shape.EMAIL_TOTAL_SECONDS, SEND_UNKNOWN_SECONDS)
        env = {SMS_PORT: "47123", EMAIL_PORT: "47124", SESSION_SECRET: KEY}
        sms, email, line = wires.assemble(env)
        self.assertIsInstance(email, ses_shape.SesShapedEmail)
        with mock.patch.object(ses_shape, "EMAIL_TOTAL_SECONDS", 30.0), self.assertRaises(SystemExit) as no:
            wires.assemble(env)
        self.assertIn("SEND_UNKNOWN_SECONDS", str(no.exception))

    def test_d_a_the_ADDRESS_WALL_holds_before_a_byte_and_her_human_is_asked(self):
        """E6, at the beat. A resident whose only address is outside the fictional domains: the fake took no
        connection and holds no request; her row is the refusal in fixed words, and her follow-up opens."""
        hal = self.letters("hal")
        notice, _ = self.approved({hal: {"sms": False, "email": _asm(hal, "@resident", ".invalid")}})
        inbox = self.mail_fake()
        self.beat(self.adapter(inbox.port))
        self.assertEqual((inbox.rows(), inbox.connections()), ([], 0))
        self.assertEqual(wc.rows(self.conn, notice, "email")[hal][:2], ("failed", OUTSIDE))
        self.assertEqual(wc.tasks(self.conn, notice), {hal: [("channel_failed", True)]})

    def test_d_b_a_campus_that_is_NOT_FICTIONAL_is_refused_by_the_email_wire_itself(self):
        """E7. Beside an SMS seam that declares nothing, the email wire alone declares `fictional_only`: on a
        campus that is not synthetic nothing is armed or minted and the fake took no connection. Made synthetic
        again, the very next beat emails her: the enclosure was the only thing in the way."""
        ivy = self.letters("ivy")
        notice, _ = self.approved({ivy: {"sms": False, "email": wc.email_of(ivy)}})
        inbox = self.mail_fake()
        self.conn.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T1,))
        try:
            out = self.beat(self.adapter(inbox.port))
        finally:
            self.conn.execute("UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s", (T1,))
        self.assertEqual(out["dispatch"], {"enclosure": "not_fictional"})
        self.assertEqual((inbox.rows(), inbox.connections()), ([], 0))
        self.assertEqual(wc.notice_state(self.conn, notice), ("approved", 0))
        self.beat(self.adapter(inbox.port))
        self.assertEqual([r["to_address"] for r in inbox.rows()], [wc.email_of(ivy)])
        self.assertEqual(wc.rows(self.conn, notice, "email")[ivy][0], "dispatched")

    def test_d_c_a_provider_NOTHING_answers_for_leaves_her_row_QUEUED_not_sending(self):
        """E8. The email port is held and never listens: her row was never handed over, so it stays `queued`
        with why it waits, never `sending` (which has no way back) and never `outcome_ambiguous`."""
        jo = self.letters("jo")
        notice, _ = self.approved({jo: {"sms": False, "email": wc.email_of(jo)}})
        held = socket.socket()
        held.bind(("127.0.0.1", 0))
        self.addCleanup(held.close)
        self.beat(self.adapter(held.getsockname()[1]))
        self.assertEqual(wc.rows(self.conn, notice, "email")[jo][:2], ("queued", NOT_REACHED))

    def test_d_d_a_5xx_or_429_is_AMBIGUOUS_a_307_is_REFUSED_and_a_comma_pair_never_reaches_the_wire(self):
        """E14, at the beat. Mo's provider answers 500 after taking the request, Ned's 429, Oz's 307: a 500 and a
        429 may follow processing, so each is `outcome_ambiguous` (resent once after the window, never failed);
        a 307 is a refusal. Pia's contact is two fictional addresses joined by a comma: not ONE address, so the
        wall refuses it before a byte and the fake never sees it."""
        mo, ned, oz, pia = (self.letters(n) for n in ("mo", "ned", "oz", "pia"))
        pair = _asm(pia, "@example.edu,", pia, "@example.org")
        notice, _ = self.approved({mo: {"sms": False, "email": wc.email_of(mo)},
                                   ned: {"sms": False, "email": wc.email_of(ned)},
                                   oz: {"sms": False, "email": wc.email_of(oz)}, pia: {"sms": False, "email": pair}})
        inbox = self.mail_fake({wc.email_of(mo): "server_error", wc.email_of(ned): "throttle",
                                wc.email_of(oz): "redirect"})
        self.beat(self.adapter(inbox.port))
        rows = wc.rows(self.conn, notice, "email")
        self.assertEqual({who: rows[who][:2] for who in (mo, ned, oz, pia)},
                         {mo: ("outcome_ambiguous", "provider error after the request: HTTP 500"),
                          ned: ("outcome_ambiguous", "throttled by the provider, outcome not certain: HTTP 429"),
                          oz: ("failed", "refused by the provider: HTTP 307"), pia: ("failed", OUTSIDE)})
        received = [r["to_address"] or "" for r in inbox.rows()]
        self.assertEqual(sorted(a for a in received if a in (wc.email_of(mo), wc.email_of(ned), wc.email_of(oz))),
                         sorted((wc.email_of(mo), wc.email_of(ned), wc.email_of(oz))))
        self.assertFalse(any(pia in a for a in received), "the comma pair reached the wire")

    def test_e_a_worker_KILLED_mid_email_leaves_her_sending_and_its_successor_never_emails_her_twice(self):
        """E13. The fake holds her request unanswered; once its ledger shows it (a state, not a sleep), the
        started worker is killed. Her row is `sending`. A successor beat whose send clock is past the 60 s sweep
        calls it `outcome_ambiguous` and does not email her again. The fake received her once."""
        kim = self.letters("kim")
        notice, _ = self.approved({kim: {"sms": False, "email": wc.email_of(kim)}})
        sms, inbox = self.sms_fake(), self.mail_fake({wc.email_of(kim): "stall"})
        child = self.start_worker("killed", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port})
        deadline = time.monotonic() + 120
        while wc.email_of(kim) not in [r["to_address"] for r in inbox.rows()]:
            self.assertIsNone(child.poll(), self._said("killed"))
            self.assertLess(time.monotonic(), deadline, "her request never reached the fake")
            time.sleep(0.05)
        child.send_signal(signal.SIGKILL)
        child.wait(timeout=30)
        state, _, _, _, stamp = wc.rows(self.conn, notice, "email")[kim]
        self.assertEqual(state, "sending")
        out = self.beat(self.adapter(inbox.port), send_clock=stamp + timedelta(seconds=61))
        self.assertEqual(out["dispatch"].get("swept"), 1, out)
        self.assertEqual(wc.rows(self.conn, notice, "email")[kim][0], "outcome_ambiguous")
        self.assertEqual([r["to_address"] for r in inbox.rows()].count(wc.email_of(kim)), 1)

    def test_f_under_a_standing_FREEZE_the_worker_makes_NO_connection_to_the_email_fake(self):
        """E9. A seat throws the campus freeze over HTTP with an email-only resident's notice approved. The
        started worker reports the refusal by name, mints no email row, and neither fake took a connection
        (no page is owed on this campus). The freeze is lifted after, by the same route."""
        lou = self.letters("lou")
        notice, _ = self.approved({lou: {"sms": False, "email": wc.email_of(lou)}})
        thrown = self.client.post("/api/console/send-posture/freeze",
                                  json={"reason": "a burst main in the west quad: stop every send"})
        self.assertEqual(thrown.status_code, 200, thrown.text)
        self.addCleanup(self.client.post, "/api/console/send-posture/freeze/lift",
                        json={"reason": "the main is capped and the crews are clear"})
        sms, inbox = self.sms_fake(), self.mail_fake()
        said, beats, boot = self.run_worker("frozen", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port})
        self.assertEqual(boot, [BOTH_WIRED], said)
        self.assertIn("FREEZE", json.dumps(beats[0]["dispatch"]["refused"]), said)
        self.assertEqual(wc.rows(self.conn, notice, "email"), {})
        self.assertEqual((inbox.connections(), sms.connections()), (0, 0))

    # ── round two: the attacker's R1 to R5, with the session secret a deploy hands both runtimes ──
    def test_g_WITHOUT_the_session_secret_no_email_wire_starts_and_every_text_still_goes(self):
        """E17 (R3). The email port is set and the session secret is not: any opt-out link this worker signed
        would stop nothing, so it starts no email wire and its boot line names the variable. It still boots, and
        Gil is texted: a missing secret costs the email channel, never the texts. No email row is minted and the
        listening email fake took no connection."""
        gil = self.letters("gil")
        notice, _ = self.approved({gil: {"email": wc.email_of(gil)}})
        sms, inbox = self.sms_fake(), self.mail_fake()
        said, beats, boot = self.run_worker("keyless", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port}, key=False)
        self.assertEqual(boot, [KEYLESS], said)
        self.assertEqual(wc.rows(self.conn, notice)[gil][0], "dispatched")
        self.assertEqual(wc.rows(self.conn, notice, "email"), {})
        self.assertEqual((inbox.rows(), inbox.connections()), ([], 0))

    def test_h_a_wire_that_is_DOWN_never_holds_back_the_OTHER_channel(self):
        """E15 (R1, R4). First the email wire is down (a port nothing listens on): Amy (a number and an address)
        and Ben (a number) are both texted on the beat, and only Amy's email waits, `queued`, saying its own wire
        could not be reached. Then the SMS wire is down: Bea, whose only contact is an address, is emailed on the
        beat, and only Cy's text waits."""
        amy, ben, bea, cy = (self.letters(n) for n in ("amy", "ben", "bea", "cy"))
        notice, phones = self.approved({amy: {"email": wc.email_of(amy)}, ben: {}})
        sms = self.sms_fake()
        said, beats, boot = self.run_worker("email-down", {SMS_PORT: sms.port, EMAIL_PORT: _dead_port()})
        self.assertEqual(boot, [BOTH_WIRED], said)
        self.assertEqual(sorted(set(phones.values()) - {r["to_number"] for r in sms.rows()}), [])
        self.assertEqual(wc.rows(self.conn, notice, "email")[amy][:2], ("queued", NOT_REACHED))

        notice, _ = self.approved({cy: {}, bea: {"sms": False, "email": wc.email_of(bea)}})
        inbox = self.mail_fake()
        said, beats, boot = self.run_worker("sms-down", {SMS_PORT: _dead_port(), EMAIL_PORT: inbox.port})
        self.assertEqual(boot, [BOTH_WIRED], said)
        self.assertIn(wc.email_of(bea), [r["to_address"] for r in inbox.rows()])
        self.assertEqual(wc.rows(self.conn, notice, "email")[bea][0], "dispatched")
        self.assertEqual(wc.rows(self.conn, notice)[cy][:2], ("queued", NOT_REACHED))

    def test_i_a_STALLING_email_provider_never_keeps_a_text_out_of_the_beat(self):
        """E16 (R2). Amy, Ben and Cal each hold a number and an address; the email fake reads every request and
        never answers. Every text goes on this one beat: the pass hands every text to the wire before any email,
        so the stalled emails spend only what is left of the budget."""
        people = {who: {"email": wc.email_of(who)} for who in (self.letters(n) for n in ("amy", "ben", "cal"))}
        notice, phones = self.approved(people)
        sms = self.sms_fake()
        inbox = self.mail_fake({wc.email_of(who): "stall" for who in people})
        said, beats, boot = self.run_worker("email-stalls", {SMS_PORT: sms.port, EMAIL_PORT: inbox.port})
        self.assertEqual(boot, [BOTH_WIRED], said)
        self.assertEqual(sorted(set(phones.values()) - {r["to_number"] for r in sms.rows()}), [])

    def test_j_an_email_NO_pass_can_drive_fails_at_the_bound_and_her_human_is_asked(self):
        """E18 (R5). Eva's only contact is an address. A started worker with the email wire down mints her email
        row and leaves it `queued`. The email wire is then taken away (a worker with no email seam: here
        `worker.beat`, its clocks passed in, counted from her row). Five minutes on, her row is still owed; past
        the ten-minute bound it is failed in fixed words, no wire named, and her follow-up is open."""
        eva = self.letters("eva")
        notice, _ = self.approved({eva: {"sms": False, "email": wc.email_of(eva)}})
        sms = self.sms_fake()
        said, beats, boot = self.run_worker("email-owed", {SMS_PORT: sms.port, EMAIL_PORT: _dead_port()})
        self.assertEqual(boot, [BOTH_WIRED], said)
        born = wc.rows(self.conn, notice, "email")[eva][4]
        for minutes, expected in ((5, ("queued", NOT_REACHED)), (120, ("failed", NO_SEAM))):
            later = born + timedelta(minutes=minutes)
            out = worker.beat(self.conn, tenant_id=T1, adapter=Recording(), email_adapter=None, now=later,
                              send_clock=later)
            for organ in ("lifecycle", "dispatch", "last_inch"):
                self.assertNotIn(organ, out["errors"], out["errors"])
            self.assertEqual(wc.rows(self.conn, notice, "email")[eva][:2], expected, minutes)
        self.assertTrue(any(is_open for _, is_open in wc.tasks(self.conn, notice).get(eva, [])),
                        "past the bound she has no email and no open follow-up")


if __name__ == "__main__":
    unittest.main()
