"""#502 slice 2: the worker's beat on the wire, the adapter in this process and the provider fake in its own.

Each witness names a failure of the slice's failure-mode paper (F-numbers, on #502) and was red before the code that
greens it. Every act is a public entry: `worker.beat` (or its dispatch organ, `worker._dispatch`, where a second
worker or a virtual clock is the point), the console's routes through the in-process `TestClient`, and the provider
fake's own ledger, read after the fact (`sms_provider_fake.py`: the receiving side's truth). The adapter is the
product's own `TwilioShapedSms`, on short deadlines so a stall costs a second.

**NO WITNESS HERE DEPENDS ON CATCHING A SHORT WAIT.** A clock a witness needs is passed in through the product's
seams: the beat's send clock, and the send budget's own clock (`notify/budget.py`). The budget witnesses (F6, F7)
run on a virtual clock that the wire advances by the most a call may take, so what they measure is the inequality
itself, never the machine's speed.

Fictional data only: area code 415 and `555 01xx` residents, an on-call under area code 617, a placeholder credential.
"""
import json
import os
import pathlib
import socket
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify import twilio_shape  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.notify.wire_transport import SendNotAttempted  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# A module, not its class: a TestCase imported here would be run here too.
from packages.spine.tests import test_verification as tv  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

T1 = wc.T1
#: For a port nothing answers on, only: a black-holed connect costs half a second, not twenty.
#: A call to the live fake runs under the product's own deadlines, which no stall here comes near.
FAST = {"connect_seconds": 0.5, "total_seconds": 1.5}
NOT_REACHED = "not attempted: the provider could not be reached"


def _asm(*parts):
    """A shape assembled at run time, so the tree's fictional-number scan never sees it whole (`test_pii.py`)."""
    return "".join(parts)


class Scripted:
    """An in-process SMS seam (`sms.py`'s shape) for the witnesses whose point is the beat, not the bytes: it
    records each call, and runs `during(endpoint)` inside the call, as a provider that takes its time would."""

    wire = "fake"

    def __init__(self, during=None):
        self.sent, self.during = [], during

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        if self.during is not None:
            self.during(endpoint)
        return f"SM{len(self.sent):032x}"


class VirtualClock:
    """The budget's clock in the witnesses: it moves only when the wire says a call took time."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class _Wired(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.ontology = wc.open_release(cls.conn)
        wc.set_roster(cls.client)

    def fake(self, fates=None, **kw):
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, fates=fates, **kw)
        self.addCleanup(fake.stop)
        return fake

    def adapter(self, port, **deadlines):
        return TwilioShapedSms(port=port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, **deadlines)

    def held_port(self):
        """A port bound and held for the whole test, never listening: nothing answers on it, and no other process
        can take it. (Measured on this Mac: a connect to it waits out the connect deadline; on Linux it is
        refused at once. Either way no byte is written.)"""
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        self.addCleanup(probe.close)
        return probe.getsockname()[1]

    def approved(self, people, **kw):
        notice, phones = wc.drafted(self.conn, self.ontology, people, **kw)
        wc.approve(self.client, notice)
        return notice, phones

    def beat(self, adapter, **kw):
        out = worker.beat(self.conn, tenant_id=T1, adapter=adapter, now=wc.NOW, **kw)
        for organ in ("lifecycle", "dispatch", "page_delivery", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def second_connection(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        return conn

    def letters(self, name):
        return f"{name}-{wc.letters()}"


class PagesFirst(_Wired):
    def test_F2_a_page_OWED_at_the_beat_goes_out_BEFORE_any_resident_and_ONCE(self):
        """F2, F19. A page owed when the beat starts, and an approved notice to three residents. Read from the
        receiving side: the fake's first request is the page, and it holds the on-call's number exactly once
        although page delivery runs twice in the beat.

        First red: `'+14155550101' != '+16175550142'` (the residents went first)."""
        page = wc.breach_page(self.conn)
        notice, phone = self.approved({self.letters("ada"): {}, self.letters("bea"): {},
                                       self.letters("cal"): {}})
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        ledger = [r["to_number"] for r in fake.rows()]
        self.assertEqual(ledger[0], wc.EP_ONCALL, ledger)
        self.assertEqual(ledger.count(wc.EP_ONCALL), 1, ledger)
        self.assertEqual(sorted(ledger[1:]), sorted(phone.values()))
        [(slot, try_no, state, ref)] = wc.attempts(self.conn, page)
        self.assertEqual((slot, try_no, state), ("primary", 1, "accepted"))
        self.assertEqual(ref, fake.rows()[0]["sid"])
        self.assertEqual({who: r[0] for who, r in wc.rows(self.conn, notice).items()},
                         dict.fromkeys(phone, "dispatched"))

class TheBlip(_Wired):
    def test_F3_F4_a_BLIP_leaves_the_page_OWED_and_every_resident_QUEUED_then_the_next_beat_sends_each_ONCE(self):
        """F3, F4, F16 in process. Beat 1 hands the wire a port nothing listens on. Nothing provably left, so
        nothing is recorded as tried: no attempt row for the page (so no refusal it can never recover from), and
        every resident's row is still `queued`, carrying why it waits. Beat 2, thirty seconds later on the send
        clock, with the fake up: the primary is paged and each resident texted, each exactly once.

        First red: the page's attempt row exists (`submitting`, the wire raised an exception page delivery could
        not name), or the resident rows are stranded `sending`."""
        page = wc.breach_page(self.conn)
        notice, phone = self.approved({self.letters("dov"): {}, self.letters("eve"): {}})
        clock = wc.db_now(self.conn)
        out = self.beat(self.adapter(self.held_port(), **FAST), send_clock=clock)
        self.assertEqual(wc.attempts(self.conn, page), [], "the blip wrote an attempt for a page never sent")
        self.assertGreaterEqual(out["page_delivery"].get("not_attempted", 0), 1, out["page_delivery"])
        self.assertEqual({who: r[:2] for who, r in wc.rows(self.conn, notice).items()},
                         dict.fromkeys(phone, ("queued", NOT_REACHED)))
        fake = self.fake()
        self.beat(self.adapter(fake.port), send_clock=clock + timedelta(seconds=30))
        ledger = [r["to_number"] for r in fake.rows()]
        self.assertEqual(ledger.count(wc.EP_ONCALL), 1, ledger)
        self.assertEqual(sorted(t for t in ledger if t != wc.EP_ONCALL), sorted(phone.values()))
        [(_, _, state, _)] = wc.attempts(self.conn, page)
        self.assertEqual(state, "accepted")
        self.assertEqual({who: r[0] for who, r in wc.rows(self.conn, notice).items()},
                         dict.fromkeys(phone, "dispatched"))

    def test_F5_a_wire_unreachable_PAST_the_bound_fails_her_row_and_opens_her_follow_up(self):
        """F5. A `queued` row holds an ordinary person's follow-up open for as long as it waits. A row never
        attempted for longer than the provisional bound becomes `failed`, in fixed words, and the same beat's
        last-inch sweep opens her task at once (R6). Under the bound it stays queued.

        First red: the blip beat strands her row `sending` instead of `queued`."""
        fay = self.letters("fay")
        notice, phone = self.approved({fay: {}})
        clock = wc.db_now(self.conn)
        dead = self.adapter(self.held_port(), **FAST)
        self.beat(dead, send_clock=clock)
        self.assertEqual(wc.rows(self.conn, notice)[fay][:2], ("queued", NOT_REACHED))
        bound = send_mod.NOT_ATTEMPTED_BOUND
        self.beat(dead, send_clock=clock + bound - timedelta(seconds=1))
        self.assertEqual(wc.rows(self.conn, notice)[fay][0], "queued", "failed before the bound")
        self.assertEqual(wc.tasks(self.conn, notice), {})
        self.beat(dead, send_clock=clock + bound)
        state, detail = wc.rows(self.conn, notice)[fay][:2]
        self.assertEqual((state, detail), ("failed", send_mod.NOT_ATTEMPTED_PAST_BOUND))
        self.assertEqual(wc.tasks(self.conn, notice), {fay: [("channel_failed", True)]})

class ACutAnswer(_Wired):
    def test_F20_an_answer_CUT_after_the_request_left_is_UNKNOWN_never_not_attempted(self):
        """F20. Only a failure before the first byte is "not attempted". The fake accepts the page, then cuts its
        answer short of its length: the attempt is `unknown`, and earns its one re-send, as before this slice; the
        re-send now comes from the beat's second pass (one per pass), and there is never a third."""
        page = wc.breach_page(self.conn)
        fake = self.fake({wc.EP_ONCALL: {"fate": "close_mid_body"}})
        self.beat(self.adapter(fake.port))
        self.assertEqual([(s, n, st) for s, n, st, _ in wc.attempts(self.conn, page)],
                         [("primary", 1, "unknown"), ("primary", 2, "unknown")])
        self.beat(self.adapter(fake.port))
        self.assertEqual([r["decision"] for r in fake.rows()], ["accepted", "accepted"])


class TheProductsOwnWalls(_Wired):
    def test_F13_a_number_OUTSIDE_the_fictional_register_never_reaches_the_wire_and_she_is_followed_up(self):
        """F13. A resident whose number is outside the fictional register (built at run time: the tree holds no
        such literal). The product's adapter refuses before any byte: the fake took no connection and holds no
        request; her row is the refusal in its fixed words, so her human follow-up opens at once. Green at birth
        on slice 1's adapter wall; the break "the fictional-number wall removed" turns it red."""
        gus, hal = self.letters("gus"), self.letters("hal")
        outside = _asm("+1415", "555", "12", "34")
        notice, phone = self.approved({gus: {"endpoint": outside}, hal: {}})
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        self.assertEqual([r["to_number"] for r in fake.rows()], [phone[hal]])
        self.assertEqual(fake.connections(), 1)
        rows = wc.rows(self.conn, notice)
        self.assertEqual(rows[gus][:2], ("failed", twilio_shape.OUTSIDE_REGISTER))
        self.assertEqual(rows[hal][0], "dispatched")
        self.assertEqual(wc.tasks(self.conn, notice), {gus: [("channel_failed", True)]})

    def test_F14_a_campus_that_is_NOT_FICTIONAL_writes_nothing_and_reaches_no_wire(self):
        """F14. The loopback wire on a campus that is not synthetic. The notice drive refuses before it arms,
        claims or mints anything: the notice is still `approved` with no outbox item and no row, the fake took
        no connection, and the beat says why. Page delivery and the ride-back already refused such a campus.

        First red: the fake's ledger holds the resident."""
        ivy = self.letters("ivy")
        notice, _ = self.approved({ivy: {}})
        fake = self.fake()
        self.conn.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T1,))
        try:
            out = self.beat(self.adapter(fake.port))
        finally:
            self.conn.execute("UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s", (T1,))
        self.assertEqual(out["dispatch"], {"enclosure": "not_fictional"})
        self.assertEqual((fake.rows(), fake.connections()), ([], 0))
        self.assertEqual(wc.notice_state(self.conn, notice), ("approved", 0))
        self.assertEqual(wc.rows(self.conn, notice), {})

    def test_F10_a_fake_ACCEPT_is_dispatched_below_the_reached_bar_and_the_SMS_clock_RUNS(self):
        """F10, ruling 161. The fake accepts a high-need resident's text: her row is `dispatched` with the id the
        fake's ledger holds and its accept moment stamped, never `gateway_accepted`. With the accept 31 minutes old
        on the send clock, the same beat's sweep opens her follow-up: the ratified 30-minute SMS clock timed her.
        Green at birth on #885; the break "accept recorded at gateway_accepted" turns it red."""
        jo = self.letters("jo")
        notice, _ = self.approved({jo: {"high_need": True}})
        fake = self.fake()
        clock = wc.db_now(self.conn) - timedelta(minutes=31)
        self.beat(self.adapter(fake.port), send_clock=clock)
        [row] = fake.rows()
        state, _, receipt, accepted_at, _ = wc.rows(self.conn, notice)[jo]
        self.assertEqual((state, receipt, accepted_at), ("dispatched", row["sid"], clock))
        self.assertEqual(wc.tasks(self.conn, notice), {jo: [("unreached_timeout", True)]})

    def test_the_loopback_wires_placeholders_are_the_ones_this_fixture_configures_the_fake_with(self):
        from packages.spine.notify import wires
        self.assertEqual((wires.FAKE_ACCOUNT, wires.FAKE_CREDENTIAL, wires.FAKE_SENDER),
                         (wc.ACCOUNT, wc.SECRET, wc.SENDER))


def _budget(clock):
    """The product's budget class on the witness's clock (F6, F7)."""
    from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget
    return SendBudget(SEND_BUDGET_SECONDS, clock=clock)


class TheSecondWorker(_Wired):
    def test_F6_a_SECOND_WORKER_never_steals_a_live_call(self):
        """F6, the attacker's P-STEAL at the real numbers, by construction. Worker A drives four residents; every
        call takes the whole provisional total (20 s on the budget's virtual clock), and midway through each call
        worker B, on its own connection, sweeps with its send clock at A's true elapsed time. Without the budget
        A moves the fourth row 60 s after its organ began, and B calls her live call ambiguous: the accept is
        lost and she would be texted again at 15 minutes. With it, no live row is swept, every accept lands on
        its row, and the rows past the budget wait, `queued`, for the next beat."""
        people = {self.letters(n): {} for n in ("kai", "lee", "max", "ned")}
        notice, _ = self.approved(people)
        clock = VirtualClock()
        start = wc.db_now(self.conn)
        b = self.second_connection()
        stolen = []

        def mid_call(endpoint):
            clock.t += twilio_shape.SMS_TOTAL_SECONDS / 2
            stolen.append(send_mod.mark_ambiguous(
                b, tenant_id=T1, older_than_seconds=send_mod.SEND_UNKNOWN_SECONDS,
                send_clock=start + timedelta(seconds=clock.t - 1000.0)))
            clock.t += twilio_shape.SMS_TOTAL_SECONDS / 2

        wire = Scripted(during=mid_call)
        worker._dispatch(self.conn, tenant_id=T1, adapter=wire, claimant="worker-a", send_clock=start,
                         budget=_budget(clock))
        self.assertEqual(sum(stolen), 0, f"worker B swept {sum(stolen)} live call(s)")
        rows = wc.rows(self.conn, notice)
        self.assertEqual(sorted(r[0] for r in rows.values() if r[0] != "queued"),
                         ["dispatched"] * len(wire.sent))
        self.assertTrue(all(r[2] for r in rows.values() if r[0] == "dispatched"))

class TheTail(_Wired):
    def test_F7_an_audience_LARGER_than_a_beats_budget_is_sent_whole_across_beats_each_ONCE(self):
        """F7. Five residents and a budget a call of 10 s spends in three: the first beat moves three and leaves
        two `queued` (counted, not failed); the next beat sends the two. Each is texted once; none failed.

        First red: the first beat sends all five."""
        people = {self.letters(n): {} for n in ("oda", "pia", "quin", "rae", "sol")}
        notice, _ = self.approved(people)
        clock = VirtualClock()

        def ten_seconds(endpoint):
            clock.t += 10.0

        wire = Scripted(during=ten_seconds)
        start = wc.db_now(self.conn)
        first = worker._dispatch(self.conn, tenant_id=T1, adapter=wire, claimant="worker-a", send_clock=start,
                                 budget=_budget(clock))
        states = [r[0] for r in wc.rows(self.conn, notice).values()]
        self.assertEqual(sorted(states), ["dispatched"] * 3 + ["queued"] * 2)
        self.assertEqual(first["dispatched"][0].get("over_budget"), 2, first)
        worker._dispatch(self.conn, tenant_id=T1, adapter=wire, claimant="worker-a",
                         send_clock=start + timedelta(seconds=30), budget=_budget(clock))
        self.assertEqual(sorted(r[0] for r in wc.rows(self.conn, notice).values()), ["dispatched"] * 5)
        self.assertEqual(sorted(wire.sent), sorted(set(wire.sent)))
        self.assertEqual(len(wire.sent), 5)

class TheInequality(unittest.TestCase):
    def test_F8_the_budget_plus_one_calls_total_stays_under_the_sweep_and_the_boot_refuses_otherwise(self):
        """F8. The inequality, with its numbers: 30 s of budget plus a 20 s call is 50 s, under the 60 s after
        which a sweep calls a send unknown. A configuration whose total would break it refuses the boot."""
        from packages.spine.notify import budget, wires
        self.assertEqual((budget.SEND_BUDGET_SECONDS, twilio_shape.SMS_TOTAL_SECONDS,
                          send_mod.SEND_UNKNOWN_SECONDS), (30.0, 20.0, 60))
        self.assertLess(budget.SEND_BUDGET_SECONDS + twilio_shape.SMS_TOTAL_SECONDS,
                        send_mod.SEND_UNKNOWN_SECONDS)
        sms, line = wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
        self.assertIsInstance(sms, TwilioShapedSms)
        from unittest import mock
        with mock.patch.object(twilio_shape, "SMS_TOTAL_SECONDS", 30.0), self.assertRaises(SystemExit) as no:
            wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
        self.assertIn("SEND_UNKNOWN_SECONDS", str(no.exception))

class TheStop(_Wired):
    def test_F9_a_STOP_asked_mid_fan_out_moves_no_further_row(self):
        """F9. SIGTERM is honoured between organs; the budget reads the same flag between rows, so a stop asked
        during the first resident's call moves nobody after her. The rest stay `queued` for the next worker.

        First red: all three are texted."""
        people = {self.letters(n): {} for n in ("tam", "uma", "val")}
        notice, _ = self.approved(people)

        def stop(endpoint):
            worker._STOPPING = True

        wire = Scripted(during=stop)
        try:
            out = self.beat(wire)
        finally:
            worker._STOPPING = False
        self.assertEqual(len(wire.sent), 1, wire.sent)
        self.assertEqual(sorted(r[0] for r in wc.rows(self.conn, notice).values()),
                         ["dispatched", "queued", "queued"])
        self.assertIn("last_inch", out.get("stopped_before", []))


class Secrets(_Wired):
    def test_F15_no_row_seal_or_log_line_carries_the_credential_or_a_number(self):
        """F15 in process: refusals, a server error and an accept through the real adapter. Every beat report,
        log line, row detail and seal is searched for the credential raw and as Basic auth carries it, and for
        each number digits-only and `%2B`-encoded; the fake's ledger is searched for the credential."""
        who = {self.letters(n): {} for n in ("wes", "xia", "yun", "zed")}
        notice, phone = self.approved(who)
        wes, xia, yun, zed = who
        fake = self.fake({phone[wes]: {"fate": "refuse"}, phone[xia]: {"fate": "refuse_string_code"},
                          phone[yun]: {"fate": "server_error"}})
        with self.assertLogs("packages.spine.worker", level="INFO") as logs:
            out = self.beat(self.adapter(fake.port))
            worker._log_beat(out)
        texts = {"beat": json.dumps(out, default=str), "log": "\n".join(logs.output),
                 "details": wc.details_text(self.conn), "seals": wc.seals_text(self.conn)}
        self.assertEqual({w: r[0] for w, r in wc.rows(self.conn, notice).items()},
                         {wes: "failed", xia: "failed", yun: "outcome_ambiguous", zed: "dispatched"})
        # The failure names the place, never the value (a printed leak is a second leak).
        for name, text in texts.items():
            self.assertFalse(any(n in text for n in wc.secret_needles()), f"the {name} carries the credential")
            self.assertFalse(any(n in text for p in phone.values() for n in wc.needles(p)),
                             f"the {name} carries a number")
        ledger = fake.every_cell()
        self.assertTrue(phone[zed] in ledger, "the ledger search does not read what it claims to")
        self.assertFalse(any(n in ledger for n in wc.secret_needles()), "the fake's ledger carries the credential")


class Unreachable:
    """A two-phase SMS seam whose provider cannot be reached: nothing is ever written. Its one-phase `send` says
    the same, as the product's adapter does."""

    wire = "fake"

    def __init__(self):
        self.tried = []

    def open_send(self, *, endpoint, body, client_ref):
        self.tried.append(client_ref)
        raise SendNotAttempted(NOT_REACHED)

    def send(self, *, endpoint, body, client_ref):
        self.tried.append(client_ref)
        raise SendNotAttempted(NOT_REACHED)


class TheRideBackBlip(tv.RideBack):
    """F22: the ride-back ask, the third consumer of the SMS seam, on a blip. The apparatus is `RideBack`'s,
    borrowed by inheritance (`RideBackWindowsEnd`'s precedent); its witnesses are not: each inherited `test_*`
    is bound to `None` below, so only this class's witness is collected here."""

    SLOTS = {"blip": ("entr-rb-blip", "Quince Hall north entrance", "rb-blip", "+12015550198")}
    locals().update(dict.fromkeys(name for name in vars(tv.RideBack) if name.startswith("test_")))

    def test_F22_an_ask_whose_send_NEVER_LEFT_stays_APPROVED_and_the_next_beat_sends_it_ONCE(self):
        """An approved ask meets a provider that cannot be reached: it stays `approved` (the housekeeping's own
        unsent bound still ends it if the wire never returns), and is counted `not_attempted`. The next beat,
        with a wire, texts it once.

        First red: the ask is stranded `sending`."""
        [c] = self._walk("blip")
        r = self._approve(c["card"])
        self.assertEqual(r.status_code, 200, r.text)
        [ask] = self._asks(c["card"])
        dead = Unreachable()
        out = self._beat(dead)
        self.assertEqual(dead.tried, [ask["ask_id"]])
        self.assertEqual(self._asks(c["card"])[0]["state"], "approved")
        self.assertEqual(self._counted(out, "dispatch", "not_attempted"), 1, out["dispatch"])
        wire = self._wire()
        self._beat(wire)
        self.assertEqual([ref for _to, _b, ref in wire.sent if ref == ask["ask_id"]], [ask["ask_id"]])
        self.assertEqual(self._asks(c["card"])[0]["state"], "sent")


if __name__ == "__main__":
    unittest.main()
