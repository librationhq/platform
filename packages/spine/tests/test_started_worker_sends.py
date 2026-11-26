"""#502 slice 2: A STARTED WORKER PAGES AND TEXTS. The primary proof, read from the receiving side.

Three processes and nothing in-process between them: the API (`uvicorn` on a listener this test hands over), the
provider fake (`sms_provider_fake.py`, its own ledger), and the worker, started the supported way (`python -m
packages.spine.worker --once`) with nothing but the fake's PORT in its environment, beside the proxy variables that
must not move it. A signed-in seat sets the on-call roster and approves the notice over HTTP to the started API.
What happened is read where a stranger would read it: the fake's ledger (what the provider received, decided and
answered), the database's rows and seals, and the worker's own output.

The fixture is the shared fictional campus (`wired_campus.py`): the drafted notice (`assess_and_draft`, the
machine's own drafting step) and the owed page (the product's own stale and page sweeps) are seated in this
process, as every journey of this kind does.

**NO WAIT HERE MUST OUTLAST ANYTHING.** Each process is waited for by its exit, or for a STATE: the API's health
answer, the fake's "ready" line, a row in the fake's ledger. No sleep stands in for an event, and no assertion
depends on how fast this machine is.

Red on the tree before the wiring: the worker prints `wires unconfigured` and the fake's ledger is empty.
Fictional data only: area code 415 and `555 01xx` residents, an on-call under area code 617, a placeholder credential.
"""
import json
import os
import pathlib
import signal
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
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T1 = wc.T1
PORT_VARIABLE = "SPINE_SMS_FAKE_PORT"
PROXIES = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy")
WIRED = "worker: wires — sms (the loopback provider fake), email (no provider)"
NOT_REACHED = "not attempted: the provider could not be reached"


def _asm(*parts):
    return "".join(parts)


class Recording:
    """An in-process SMS seam for the successor worker of F17: it records, and accepts."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM{len(self.sent):032x}"


class StartedProduct(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.artifacts = pathlib.Path(tempfile.mkdtemp(prefix="started-worker-"))
        print(f"started-worker artifacts: {cls.artifacts}", flush=True)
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
                                 env={**cls.env, "SPINE_SESSION_SECRET": "fictional-started-session-secret"},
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
        wc.set_roster(cls.client)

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
    def fake(self, fates=None):
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, fates=fates)
        self.addCleanup(fake.stop)
        return fake

    def proxy(self):
        """A listener every proxy variable of the worker points at. It must receive nothing."""
        proxy = socket.socket()
        proxy.bind(("127.0.0.1", 0))
        proxy.listen(8)
        proxy.setblocking(False)
        self.addCleanup(proxy.close)
        return proxy, f"http://127.0.0.1:{proxy.getsockname()[1]}"

    def start_worker(self, name, port, extra=None):
        env = {**self.env, **({} if port is None else {PORT_VARIABLE: str(port)}), **(extra or {})}
        return self._spawn(name, [sys.executable, "-m", "packages.spine.worker", "--once"], env=env)

    def run_worker(self, name, port, extra=None, *, status=0):
        child = self.start_worker(name, port, extra)
        self.assertEqual(child.wait(timeout=180), status, self._said(name))
        said = self._said(name)
        beats = [json.loads(line.split("beat: ", 1)[1]) for line in said.splitlines()
                 if line.startswith("beat: {")]
        return said, beats

    def approved(self, people):
        notice, phones = wc.drafted(self.conn, self.ontology, people)
        wc.approve(self.client, notice)
        return notice, phones

    def letters(self, name):
        return f"{name}-{wc.letters()}"

    # ── the witnesses ────────────────────────────────────────────────
    def test_a_a_STARTED_worker_PAGES_FIRST_then_texts_each_resident_once_and_nothing_leaks(self):
        """F1, F2, F10, F11, F15, F19. The roster is set and the notice approved by a seat over HTTP; a page is
        owed. The worker is started with the fake's port and every proxy variable pointed at a listener.

        The receiving side: the fake's first request is the page; then one request per resident, each with the
        credential; nothing reached the proxy. The database: the page's attempt `accepted` with the fake's id;
        Ada `dispatched` with hers (below the reached bar: ruling 161); Bea `failed` in the provider's code alone;
        Cal `outcome_ambiguous`. Nowhere in the worker's or the API's output, the rows or the seals is the
        credential, raw or as Basic auth carries it, or a number, digits-only or `%2B`-encoded.

        First red: `'worker: wires — sms ...' not found` in a boot that says `wires unconfigured`; the ledger
        empty."""
        ada, bea, cal = self.letters("ada"), self.letters("bea"), self.letters("cal")
        page = wc.breach_page(self.conn)
        notice, phone = self.approved({ada: {}, bea: {}, cal: {}})
        fake = self.fake({phone[bea]: {"fate": "refuse"}, phone[cal]: {"fate": "server_error"}})
        proxy, where = self.proxy()
        said, beats = self.run_worker("wired", fake.port, dict.fromkeys(PROXIES, where))
        self.assertNotIn("wires unconfigured", said)
        self.assertIn(WIRED, said)
        self.assertEqual(len(beats), 1, said)
        self.assertEqual(beats[0].get("errors", {}), {}, said)

        ledger = fake.rows()
        order = [r["to_number"] for r in ledger]
        self.assertEqual(order[0], wc.EP_ONCALL, order)
        self.assertEqual(sorted(order), sorted([wc.EP_ONCALL, *phone.values()]), order)
        self.assertTrue(all(r["credential_ok"] == 1 and r["from_number"] == wc.SENDER for r in ledger))
        decided = {r["to_number"]: (r["decision"], r["sid"]) for r in ledger}
        self.assertEqual(decided[wc.EP_ONCALL][0], "accepted")
        self.assertEqual(decided[phone[ada]][0], "accepted")
        self.assertEqual(decided[phone[bea]][0], "refused")
        with self.assertRaises(BlockingIOError):
            proxy.accept()

        # THE SEARCH FIRST, and its failure names the place, never the value: a test that printed a leaked
        # credential would copy the leak into every log that quotes the run.
        texts = {"worker": said, "api": self._said("api"), "details": wc.details_text(self.conn),
                 "seals": wc.seals_text(self.conn)}
        endpoints = [wc.EP_ONCALL, *phone.values()]
        for name, text in texts.items():
            self.assertFalse(any(n in text for n in wc.secret_needles()),
                             f"the {name} output carries the credential")
            self.assertFalse(any(n in text for e in endpoints for n in wc.needles(e)),
                             f"the {name} output carries a number")
        cells = fake.every_cell()
        self.assertTrue(phone[ada] in cells, "the ledger search does not read what it claims to")
        self.assertFalse(any(n in cells for n in wc.secret_needles()), "the fake's ledger carries the credential")

        [(slot, try_no, state, ref)] = wc.attempts(self.conn, page)
        self.assertEqual((slot, try_no, state, ref), ("primary", 1, "accepted", decided[wc.EP_ONCALL][1]))
        rows = wc.rows(self.conn, notice)
        self.assertEqual(rows[ada][:3], ("dispatched", "", decided[phone[ada]][1]))
        self.assertIsNotNone(rows[ada][3])
        self.assertEqual(rows[bea][:2], ("failed", "refused by the provider: HTTP 400, code 21211"))
        self.assertEqual(rows[cal][:2], ("outcome_ambiguous", "provider error after the request: HTTP 500"))

    def test_b_a_worker_on_a_port_NOTHING_listens_on_leaves_everyone_OWED_then_the_fake_sends_each_ONCE(self):
        """F3, F4, F16, started. The first worker's port is held by this test and never listens: it boots
        wired, writes no attempt for the page, and leaves both residents `queued` with why they wait. A second
        worker, on the fake's port, pages the primary and texts each resident, each exactly once.

        First red: the first worker says `wires unconfigured`."""
        dov, eve = self.letters("dov"), self.letters("eve")
        page = wc.breach_page(self.conn)
        notice, phone = self.approved({dov: {}, eve: {}})
        held = socket.socket()
        held.bind(("127.0.0.1", 0))
        self.addCleanup(held.close)
        said, beats = self.run_worker("unreachable", held.getsockname()[1])
        self.assertIn(WIRED, said)
        self.assertEqual(beats[0].get("errors", {}), {}, said)
        self.assertGreaterEqual(beats[0]["page_delivery"].get("not_attempted", 0), 1, said)
        self.assertEqual(wc.attempts(self.conn, page), [])
        self.assertEqual({w: r[:2] for w, r in wc.rows(self.conn, notice).items()},
                         dict.fromkeys(phone, ("queued", NOT_REACHED)))

        fake = self.fake()
        said, beats = self.run_worker("recovered", fake.port)
        order = [r["to_number"] for r in fake.rows()]
        self.assertEqual(order[0], wc.EP_ONCALL, order)
        self.assertEqual(sorted(order), sorted([wc.EP_ONCALL, *phone.values()]), order)
        self.assertEqual([s for _, _, s, _ in wc.attempts(self.conn, page)], ["accepted"])
        self.assertEqual({w: r[0] for w, r in wc.rows(self.conn, notice).items()},
                         dict.fromkeys(phone, "dispatched"))

    def test_c_a_PORT_that_is_not_a_port_refuses_the_boot_and_moves_nothing(self):
        """F12. The configuration is a port and nothing else: a URL, a host and port, a port with a host smuggled
        after it, out of range, signed, padded, or in other digits is refused at boot, naming the variable and
        never repeating the value, before the worker touches the database.

        First red: the worker boots unconfigured and runs its beat."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s", (T1,))
            before = cur.fetchone()[0]
        for i, value in enumerate((_asm("8080", "@", "evil", ".example"), _asm("http://127.0.0.1", ":8080"),
                                   "127.0.0.1:8080", "0", "65536", "+8080", " 8080", "8080 ", "٨٠",
                                   "")):
            with self.subTest(value=value):
                said, beats = self.run_worker(f"refused-{i}", None, {PORT_VARIABLE: value}, status=1)
                self.assertIn(PORT_VARIABLE, said)
                if value.strip():
                    self.assertNotIn(value.strip(), said.replace(PORT_VARIABLE, ""))
                self.assertEqual(beats, [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s", (T1,))
            self.assertEqual(cur.fetchone()[0], before)

    def test_d_a_worker_KILLED_mid_send_leaves_her_sending_and_its_successor_never_texts_her_twice(self):
        """F17. The fake holds her request unanswered. Once its ledger shows the request (a state, not a
        sleep), the worker is killed. Her row is `sending`, stamped with the dead worker's send clock. A successor
        whose send clock is past the 60 s sweep calls it `outcome_ambiguous`, and does not text her again: the
        15-minute window decides that, later. The fake received her once.

        First red: the worker never sends (it boots unconfigured), so her request never reaches the fake."""
        flo = self.letters("flo")
        notice, phone = self.approved({flo: {}})
        fake = self.fake({phone[flo]: {"fate": "stall", "seconds": 120}})
        child = self.start_worker("killed", fake.port)
        deadline = time.monotonic() + 120
        while not [r for r in fake.rows() if r["to_number"] == phone[flo]]:
            self.assertIsNone(child.poll(), self._said("killed"))
            self.assertLess(time.monotonic(), deadline, "her request never reached the fake")
            time.sleep(0.05)
        child.send_signal(signal.SIGKILL)
        child.wait(timeout=30)
        state, _, _, _, stamp = wc.rows(self.conn, notice)[flo]
        self.assertEqual(state, "sending")
        wire = Recording()
        out = worker._dispatch(self.conn, tenant_id=T1, adapter=wire, claimant="successor",
                               send_clock=stamp + timedelta(seconds=61))
        self.assertEqual(out.get("swept"), 1, out)
        self.assertEqual(wc.rows(self.conn, notice)[flo][0], "outcome_ambiguous")
        self.assertNotIn(phone[flo], wire.sent)
        self.assertEqual([r["to_number"] for r in fake.rows()].count(phone[flo]), 1)


if __name__ == "__main__":
    unittest.main()
