"""#502 slice 2, the attacker's round one: what the wired worker does to a person when the wire is slow or gone.

Every act is a public entry: `worker.beat` with the product's own seams for its clocks (`send_clock`, and the
send budget's clock, `send_budget`), the console's routes through the in-process `TestClient`, and the rows the
product writes, read after the fact. The wires are in-process seams whose calls advance the budget's VIRTUAL clock
by what a call would take, so what each witness measures is the product's rule, never this machine's speed.

Fictional data only: area code 415 and `555 01xx` residents, an on-call under area code 617.
"""
import os
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import twilio_shape  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.provider import SendNotAttempted  # noqa: E402
from packages.spine.notify.send import NOT_ATTEMPTED_BOUND  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1
NOT_REACHED = "not attempted: the provider could not be reached"


class VirtualClock:
    """The send budget's clock: it moves only when a wire says a call took time."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class SlowWire:
    """An SMS seam (`sms.py`'s shape) whose every accepted call takes `seconds` on the virtual clock: a provider
    under load, answering each text in its own time."""

    wire = "fake"

    def __init__(self, clock, seconds):
        self.clock, self.seconds, self.sent = clock, seconds, []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        self.clock.t += self.seconds
        return f"SM{len(self.sent):032x}"


class BlackHole:
    """A two-phase SMS seam (`provider.opened`'s shape) whose connect never completes: each try waits out the
    product's own connect deadline (`twilio_shape.SMS_CONNECT_SECONDS`) on the virtual clock and writes nothing,
    as a provider that black-holes its connections does (and as macOS does to a held, never-listening port)."""

    wire = "fake"

    def __init__(self, clock):
        self.clock, self.opens = clock, []

    def open_send(self, *, endpoint, body, client_ref):
        self.opens.append((endpoint, self.clock.t))
        self.clock.t += twilio_shape.SMS_CONNECT_SECONDS
        raise SendNotAttempted(NOT_REACHED)

    def send(self, *, endpoint, body, client_ref):
        self.open_send(endpoint=endpoint, body=body, client_ref=client_ref)


class _Campus(unittest.TestCase):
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

    def approved(self, people):
        notice, phones = wc.drafted(self.conn, self.ontology, people)
        wc.approve(self.client, notice)
        return notice, phones

    def beat(self, adapter, **kw):
        out = worker.beat(self.conn, tenant_id=T1, adapter=adapter, now=wc.NOW, **kw)
        for organ in ("lifecycle", "dispatch", "page_delivery", "last_inch"):
            self.assertNotIn(organ, out["errors"], sorted(out["errors"]))
        return out

    def letters(self, name):
        return f"{name}-{wc.letters()}"


class AStreamOfApprovals(_Campus):
    @unittest.expectedFailure
    def test_A1_an_OLDER_tail_is_texted_or_handed_to_a_human_while_NEW_approvals_keep_arriving(self):
        """EXPECTED_FAILURE: #945, within a beat the new approvals are driven before the release of older rows, the per-beat budget is need-blind, and a row the budget passes over is never failed by the not-attempted bound, so while each beat's new approvals spend the budget an older notice's tail stays queued with no text and no human
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/budget.py

        OPEN: the change states the limit ("a stream of approvals each beat is not witnessed") and nobody has said
        that load is supported: a provider slow enough that one new notice spends a whole beat's budget (here 10 s
        a text, three residents a notice), with a new approval before every beat. Built at the budget's own
        numbers on its virtual clock. An older hall of five is approved first; the budget texts three of them;
        then before each of four later beats one more hall of three is approved. The send clock advances three
        minutes a beat (the product's seam), so the last beat is twelve minutes on, past the change's own
        ten-minute bound for a person the wire never reached. Property: by then every resident of the older hall
        has been texted, or her row has failed and her follow-up is open. Run undecorated on a42e916f: her row is
        still `queued` and no task is open for the two residents at the tail, one of them high-need (ruling 202:
        "high-need and harmed people are never held"): neither is texted nor handed to a human, for as long as
        the stream lasts."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        start = wc.db_now(self.conn)
        # Named so the tail is the alphabet's end: the drive goes by `recipient_ref`.
        old_people = {f"a{i}-{wc.letters()}": {} for i in range(3)}
        tail_ordinary, tail_high = f"zy-{wc.letters()}", f"zz-{wc.letters()}"
        old_people[tail_ordinary] = {}
        old_people[tail_high] = {"high_need": True}
        old, _ = self.approved(old_people)
        self.beat(wire, send_clock=start, send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock))
        first = {who: r[0] for who, r in wc.rows(self.conn, old).items()}
        self.assertEqual(sorted(first.values()), ["dispatched"] * 3 + ["queued"] * 2, first)
        for k in range(1, 5):
            self.approved({self.letters(f"new{k}{n}"): {} for n in "abc"})
            self.beat(wire, send_clock=start + timedelta(minutes=3 * k),
                      send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock))
        self.assertGreater(timedelta(minutes=12), NOT_ATTEMPTED_BOUND)
        rows = wc.rows(self.conn, old)
        tasks = wc.tasks(self.conn, old)

        def handled(who):  # texted, or a human asked to reach her
            return rows[who][0] == "dispatched" or any(is_open for _, is_open in tasks.get(who, []))

        left = sorted(("high-need" if who == tail_high else "ordinary", rows[who][0])
                      for who in old_people if not handled(who))
        self.assertEqual(left, [], "twelve minutes on, residents of the older hall are neither texted nor handed "
                                   "to a human")


class PagesTheWireCannotReach(_Campus):
    def test_A2_owed_pages_the_wire_cannot_reach_cost_a_beat_a_BOUNDED_wait(self):
        """#946, cured by #1530 (a down provider bounds the on-call's page tries: one finding per round). Page
        delivery, which the budget does not hold, tried the wire once for every owed page in each of its two
        passes, so with the wire black-holed a beat waited out the connect deadline twice for every owed page, and
        the residents' sends, the human clocks and a stop all waited behind it. The test now holds the cure: on a
        black-holed wire one beat waits out the connect deadline at most once per pass for owed pages, and no
        owed page gets an attempt row.

        Was OPEN: the condition is a wire whose connect black-holes (macOS's held, never-listening port, which the
        change's own F16 witness uses as "nothing listens"; a real provider's outage at #550); on Linux a refused
        connect costs nothing. Four pages are owed and the wire's every connect waits out the product's 5 s connect
        deadline (on the budget's virtual clock), writing nothing. The notice drive keeps its own rule: once the
        wire could not be reached, the rest of a notice's rows are not tried again in that pass. Property: page
        delivery keeps a bound of the same kind, at most one connect deadline per pass on a wire it has found
        unreachable. Run undecorated on a42e916f: eight tries in one beat (two passes of four), the resident's
        first try 20 s after the beat began on the virtual clock, behind four page tries that could not leave;
        every page created while the wire was down stayed owed and added two more waits to every later beat."""
        clock = VirtualClock()
        wire = BlackHole(clock)
        pages = [wc.breach_page(self.conn) for _ in range(4)]
        self.approved({self.letters("ora"): {}})
        began = clock.t
        out = self.beat(wire, send_clock=wc.db_now(self.conn),
                        send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock))
        self.assertEqual([wc.attempts(self.conn, p) for p in pages], [[]] * 4)
        page_tries = [at for to, at in wire.opens if to == wc.EP_ONCALL]
        resident_first = min(at for to, at in wire.opens if to != wc.EP_ONCALL) - began
        self.assertLessEqual(
            len(page_tries), 2,
            f"one beat waited out the connect deadline {len(page_tries)} times for pages the wire could not "
            f"reach; the resident's first try came {resident_first:.0f} s after the beat began; "
            f"page_delivery={out['page_delivery']}")


if __name__ == "__main__":
    unittest.main()
