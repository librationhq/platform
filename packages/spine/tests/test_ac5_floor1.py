"""AC5-FLOOR-1 — the next card of an onset must not wait behind the last one.

**THE FLOOR** (`exchange/MERGED_FLOORS_PROPOSAL.md`, AC-5's ratified row):
"≤5.0s maximum per report (the promise is to the individual) … zero silent
loss", timed "from durable intake receipt to the raw report becoming visible
and actionable in the operator queue" (`exchange/FLOOR-ENUMERATIONS.md`
§AC-5). The campaign of maker 5025 measured it RED: in every
extreme-latency episode every card after the first went over (144 of 144),
because the worker walks cards one at a time, the 4.5 s card clock is armed
at pass START, and a landed card's pass runs on to the 6.0 s first-progress
budget while the next card, received 3.2 s later, waits behind it.
Investigator 5091's design (C1b + C5) is what these witnesses judge.

**THE FAILURE MODES, WRITTEN BEFORE THE CODE** (the investigator's, in its
words where it gave them):

FM-1  "the next card of an onset waits behind the previous card's U1 tail":
      three cards 3.2 s apart through the standing worker with a hanging
      U1; each must be actionable in `console.queue` <= 5.0 s after
      `reports.received_at`. RED on main (card 2 measured 7.57-9.14 s by
      the campaign).
FM-2  "the clock starts at pass start, so pickup and setup spend the
      margin": the worker held 2 s after receipt; `understand.card_landed`
      must be staged <= receipt + 4.5 + epsilon. RED on main (about
      receipt + 6.5).
FM-3  a failure mode the cure itself introduces: the tail must still record
      exactly ONE breaker sample per U1 and stage `pipeline_degraded`, and
      the lease must still refuse a second pass while it runs — and (round
      2, door 5098 A1) the picker hands the card off the beat exactly ONCE,
      the single-picker invariant, not the lease, keeping it. TRUE ON MAIN
      (the pass is inline there); this is the witness that the cure keeps
      it, and its red is shown by sabotage on the cured code.
FM-4  a tail that raises after landing is named in the worker log with the
      card id and the exception type — and (round 2, door 5098 A2) never
      its message, which can carry row content. The first half is TRUE ON
      MAIN (the beat's `failures` carry it, `worker._understand`), the
      witness that moving the tail off the beat does not silence it; the
      second is not (those `failures` carry `Type: message`) and binds the
      tail's own line.
FM-5  a stop while a tail is in flight waits for it up to a bound, or
      counts the strand by card id. The waiting half is TRUE ON MAIN (a
      stop finishes the current organ, and the inline pass with it); the
      counting half has nothing to count on main.
FM-7  at the SHIPPED `BEAT_SECONDS` a card is picked up within the pickup
      cadence and is actionable <= 5.0 s, while the other organs keep the
      beat. RED on main (the card waits for the next 30 s beat).

Round 2 (doors 5097 and 5098, and the hand's decision on the C5 exposure):

FM-8  ~~a card ALREADY PAST the floor at pickup (received more than 4.5 s
      before the worker reaches it) keeps the full pass window: with a
      hanging mind it lands no earlier than pass start + 4.5 s, and with a
      mind that answers it is ROUTED, not landed. RED on `54f07d2a5`, where
      such a card landed as soon as its first round was on the wire.~~ —
      RESHAPED 2026-10-13 (round 2c, the hand's reversal on doors 5097 and
      5098's round-2 A1): a crash STRAND — a card found on `understanding`,
      the pass a dead worker left — keeps the full pass window: with a
      hanging mind it lands no earlier than pass start + 4.5 s (8a), and
      with a mind that answers it is ROUTED, not landed (8b). And (8c, door
      5097's worked example) an old card on `received` does not hold a
      young card of its fetch behind it: the old one lands at once, the
      young one at its own receipt + 4.5 s, inside the floor. 8c is RED on
      `f3f78b137`, which armed every old card at pass start.
FM-9  the off-beat path for a card whose pass FINISHES before its deadline
      (door 5097 A2): under `run_forever`, a mind that answers in about a
      second; the card is routed on the tail's connection and drafted on
      the beat's, both in the database, and the picker handed it off the
      beat once and got its result back. Its red is by sabotage (the beat
      dropping the tail's result); the path holds on `54f07d2a5`.
FM-10 a stop with a MIND at the shipped interval is prompt and drained
      (door 5098 B3 and A3): taken during the pickup wait, it returns within
      one 1 s stop slice (door 4588 A1) + the hold before a landing (a
      pickup holds until its card lands, at most 4.5 s) + the drain bound,
      and the landed card's pass has sealed by then; `--once` drains too.
      Not covered: the drain on a RAISE out of `run_forever`.
      CORRECTED 2026-10-13 (round 2c; door 5097's round-2 A2): "a pickup
      holds until its card lands, at most 4.5 s" is true of a card on
      `received` only; a strand on `understanding` holds its own setup +
      4.5 s from pass start, and the 1 s slice and a hold never stack (the
      slice runs only while no card is held). The bound stays the case of
      one card in flight; FM-10b drives the stop taken during a hold.
      FM-10b (round 2c, door 5097's round-2 A2 and A3): the stop taken
      DURING a hold — three strands in one fetch under a hanging mind, the
      stop asked as the first is handed off the beat — returns within the
      same one-card bound, because the organ checks for a stop between
      cards; the strands it did not reach stay on `understanding` for the
      next worker.
FM-11 the connection factory `run_forever` gives the mind never shows the
      credentialed DSN in the bundle's `repr` (door 5097 A4). RED on
      `54f07d2a5`, whose `functools.partial` printed it.
FM-12 an IDLE pickup writes no `beat:` line (door 5097 A5): about fourteen
      a beat at the shipped interval would bury the line that mattered.
      RED on `54f07d2a5`. And (round 2c, door 5098's round-2 A3) it is
      two-sided: a pickup that FAILED a card writes its line, naming the
      card — under PS-106 most passes run in pickups, and their per-card
      failures reach the log only through that line.

**WHY THERE IS NO FM-6.** The investigator's own words
(`exchange/session-2026-10-11-claude/floors/INV-AC5-FLOOR-1-5091.md:173`):
"**FM-6, for C3 only:** five simultaneous reports, all ≤ 5.0 s. Red on
main **and** red under C1b + C5. It is the witness that tells the two
designs apart." The design built is C1b + C5, which fails it by construction: one
card is in setup at a time, so in a burst of j simultaneous admitted reports
the j-th lands at about 4.5 + (j-1)(setup + landing) s and j >= 3 can pass
5.0 s (the investigator's estimate, unmeasured; the `ponytail:` in
`worker._off_the_beat`). Whether AC-5's per-report promise covers admitted
bursts is the hand's reading; C3 is the upgrade if it does.
That file is the campaign session's record of investigator 5091's report:
untracked in the repository when this was written, it lands with the
session's records, under the same path, so a reader of the repository alone
finds it there once they have landed.

**WHAT THIS DOES NOT PROVE.** It is not the AC-5 campaign: one host,
unpinned, three cards, an in-memory breaker. The floor's verdict is the
campaign re-run on the cured tip (three runs, worst graded), a later round.
The ordering clause (mechanism 2) is not touched here; it is the founder's.
"""
import json
import pathlib
import sys
import threading
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.console.queue import read_queue  # noqa: E402
from packages.spine.intake.damper import ADMISSION  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import _RATIFY_BASES  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

T = db_util.TENANT
#: The ratified floor, a MAXIMUM per report.
FLOOR_S = 5.0
#: The campaign's own pace (`evals/ac5_campaign.py` `PACE_S` on
#: `claude/ac5-model-down-5025`): the damper's admission ceiling with 1/15
#: headroom — 3.2 s between arrivals.
PACE_S = 60.0 / ADMISSION["unverified_per_window"] * 16 / 15
#: FM-2's slack over the card clock: the landing transaction's `now()` is
#: read at its BEGIN, so only the wake-up and the BEGIN fall inside it.
EPS_S = 0.3
#: A YOUNG strand's age at the worker's start (round 2d; door 5098's
#: round-2c B1): journey 4's restart card measured 1.727 s (round 2) and
#: 1.722 s (round 2c) old at the fetch — young enough that the receipt clock
#: and the pass-start clock tell different stories, which is the whole point.
YOUNG_STRAND_S = 1.7
#: What a lawful U1 answers (the shape `test_pipeline._claim` uses).
U1_OK = {"rationale": "because", "confidence": 0.8, "campus_relevant": True,
         "emergency_like": False, "person_implicating": False}


class TailBroke(Exception):
    """FM-4's own exception, so its name in a log line is unambiguous."""


#: FM-4's exception message: a stand-in for row content no log may carry.
TAIL_MESSAGE = "floor1: round two could not be built"


def _pickup_report(line: str) -> dict | None:
    """The understanding organ's report from a logged `beat:` line that
    carries that organ ALONE — a pickup's (a full beat's names every organ)
    — else None."""
    body = line.partition("beat: ")[2]
    try:
        out = json.loads(body)
    except ValueError:
        return None
    return out["understanding"] if set(out) == {"understanding"} else None


def _prompt(conn, card_id, step, card_so_far, **_releases):
    """P-1's seam shape, scripted: the witness keys nothing to his texts."""
    return f"floor1 prompt for {step}"


class Floor1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)  # even if database setup fails
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T,))

    # ── the campus's seams ───────────────────────────────────────────────
    def _report(self, text: str) -> str:
        """A member's report through the real intake: `reports.received_at`
        is the intake transaction's `now()`, the instant AC-5 times from."""
        return intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref=None, verification_tier="unverified",
            content_text=text,
            provenance={"source": "member_web", "chain": "direct"},
            intake_priority="normal")["card_id"]

    def _hang(self):
        """The campaign's extreme-latency double: no progress, no answer,
        until the test ends (`FaultDouble`'s `extreme_latency` shape)."""
        gone = threading.Event()
        self.addCleanup(gone.set)

        def call(step, prompt, on_progress):
            gone.wait(4 * P.BUDGETS["hard_timeout_seconds"])
            raise ConnectionAbortedError("floor1: the double was released")
        return call

    def _hang_timed(self):
        """`_hang`, and the monotonic instant of every call it receives (round
        2d; door 5098's round-2c A1 and A2). The first is the first U1 on the
        wire: a moment after its pass armed its card clock, so a landing
        measured from it is measured from pass start itself, not from the
        worker's start, which comes before the fetch and the setup."""
        hang, calls = self._hang(), []

        def call(step, prompt, on_progress):
            calls.append(time.monotonic())
            return hang(step, prompt, on_progress)
        return call, calls

    def _mind(self, call, health, prompts_for=_prompt):
        return worker.Understanding(
            call=call, prompts_for=prompts_for,
            model_for=lambda step: ("floor1-double", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours", health=health)

    def _watch(self):
        """The operator's view, polled the way the campaign polls it: on its
        own connection, `console.queue.read_queue` (the call
        `GET /api/console/queue` makes), then `clock_timestamp()` on the same
        connection — so a latency read here is an UPPER bound (poll interval
        + read time). `actionable`: receipt -> a ratify base, in seconds;
        `picked`: receipt -> off `received`. A method of this TestCase, not a
        class of its own, so the suite-integrity scan sees it inside the
        class that builds its database."""
        w = types.SimpleNamespace(halt=threading.Event(), actionable={},
                                  picked={})

        def poll():
            with psycopg.connect(db_util.DSN, autocommit=True) as c:
                c.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T,))
                while not w.halt.is_set():
                    page = read_queue(c, tenant_id=T)
                    seen = c.execute("SELECT clock_timestamp()").fetchone()[0]
                    for row in page.rows:
                        lag = (seen - row.received_at).total_seconds()
                        if row.base != "received":
                            w.picked.setdefault(row.card_id, lag)
                        if row.base in _RATIFY_BASES:
                            w.actionable.setdefault(row.card_id, lag)
                    time.sleep(0.05)
        th = threading.Thread(target=poll, name="floor1-watch", daemon=True)
        th.start()
        self.addCleanup(th.join, 10)
        self.addCleanup(w.halt.set)
        return w

    def _standing(self, mind, interval=0):
        """`worker.run_forever`, the product's heartbeat, on its own thread.
        Returns `stop()`: the flag the SIGTERM handler sets, then the join."""
        th = threading.Thread(
            target=worker.run_forever, args=(db_util.DSN,),
            kwargs={"tenant_id": T, "interval": interval,
                    "understanding": mind},
            name="floor1-standing", daemon=True)
        th.start()

        def stop():
            worker._STOPPING = True
            try:
                th.join(60)
            finally:
                worker._STOPPING = False
            self.assertFalse(th.is_alive(), "the standing worker never "
                                            "stopped")
        self.addCleanup(lambda: th.is_alive() and stop())
        return stop

    def _until(self, predicate, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if predicate():
                return True
            time.sleep(0.05)
        return predicate()

    def _staged(self, card_id, literal):
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = %s",
            (T, card_id, literal)).fetchone()[0]

    def _concluded(self, card_id, seconds=20):
        """Wait for the pass's own conclusion seal (the tail's last act)."""
        return self._until(lambda: self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal LIKE 'understand.pipeline%%'",
            (T, card_id)).fetchone()[0] > 0, seconds)

    def _stranded(self, text):
        """A crash strand at once: a report found on `understanding`, where a
        worker that died mid-pass left it (`enter_understanding`'s own
        compare-and-swap), its lease gone with its session."""
        card = self._report(text)
        moved = self.conn.execute(
            "UPDATE spine.cards SET base = 'understanding' WHERE tenant_id "
            "= %s AND card_id = %s AND base = 'received'", (T, card)).rowcount
        self.assertEqual(moved, 1, "the strand was not seated")
        return card

    def _mark(self):
        return self.conn.execute(
            "SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s",
            (T,)).fetchone()[0]

    # ── FM-1 ─────────────────────────────────────────────────────────────
    def test_FM1_the_NEXT_card_of_an_onset_does_not_WAIT_behind_the_last_ones_TAIL(  # noqa: E501
            self):
        health = P.ProviderHealth()
        watch = self._watch()
        stop = self._standing(self._mind(self._hang(), health))
        cards = []
        for i in range(3):
            if i:
                time.sleep(PACE_S)
            cards.append(self._report(
                f"floor1 onset card {i}: the east entrance door is jammed"))
        self._until(lambda: all(c in watch.actionable for c in cards),
                    3 * PACE_S + 20)
        stop()
        for c in cards:
            self._concluded(c)
        got = [watch.actionable.get(c) for c in cards]
        self.assertTrue(
            all(g is not None and g <= FLOOR_S for g in got),
            f"receipt -> actionable, per card, {PACE_S:.1f} s apart: "
            f"{[None if g is None else round(g, 3) for g in got]} against a "
            f"{FLOOR_S} s MAXIMUM — a card waited behind the one before it")

    # ── FM-2 ─────────────────────────────────────────────────────────────
    def test_FM2_the_card_clock_starts_at_RECEIPT_not_at_pass_start(self):
        card = self._report("floor1 held card: the north stairwell light "
                            "is out")
        time.sleep(2.0)            # the worker is elsewhere; the card waits
        worker.beat(self.conn, tenant_id=T,
                    understanding=self._mind(self._hang(),
                                             P.ProviderHealth()))
        lag = self.conn.execute(
            "SELECT extract(epoch FROM s.created_at - r.received_at)::float8 "
            "FROM spine.event_staging s JOIN spine.reports r "
            "  ON r.tenant_id = s.tenant_id AND r.card_id = s.card_id "
            "WHERE s.tenant_id = %s AND s.card_id = %s "
            "AND s.literal = 'understand.card_landed'", (T, card)).fetchall()
        bound = P.BUDGETS["card_landing_seconds"] + EPS_S
        self.assertEqual(len(lag), 1, "the held card never landed")
        self.assertLessEqual(
            lag[0][0], bound,
            f"`card_landed` staged {lag[0][0]:.3f} s after durable receipt, "
            f"against {bound} s: the card clock was armed at pass start, so "
            "the 2 s the card waited were spent from its promise")
        # AND FROM BELOW (door 5098 B1): `test_pipeline`'s AC-5 witness
        # reaches only the pass-start arming (`card_deadline_at=None`); this
        # is the standing worker's own expression, so it is bounded here on
        # both sides — a clock cut short lands every slow card for a human.
        floor = P.BUDGETS["card_landing_seconds"] - EPS_S
        self.assertGreaterEqual(
            lag[0][0], floor,
            f"`card_landed` staged {lag[0][0]:.3f} s after durable receipt, "
            f"against at least {floor} s: the worker's card clock was cut "
            "short of the ruled 4.5 s")

    # ── FM-3 ─────────────────────────────────────────────────────────────
    def test_FM3_the_TAIL_keeps_ONE_breaker_sample_its_DEGRADED_seal_and_its_LEASE(  # noqa: E501
            self):
        health = P.ProviderHealth()
        handed = []                   # every card the picker hands off-beat
        off_the_beat = worker._off_the_beat

        def counted(walk, connect, tenant_id, card_id):
            handed.append(card_id)
            return off_the_beat(walk, connect, tenant_id, card_id)
        self.enterContext(mock.patch.object(worker, "_off_the_beat",
                                            counted))
        watch = self._watch()
        stop = self._standing(self._mind(self._hang(), health))
        card = self._report("floor1 lease card: the loading dock lift is "
                            "stuck")
        self.assertTrue(self._until(lambda: card in watch.actionable, 15),
                        "the card never landed")
        # While its pass runs on, a second pass on the card is refused.
        with self.assertRaises(ValueError) as refused:
            P.run_pipeline(
                self.conn, tenant_id=T, card_id=card, call=self._hang(),
                prompts={s: f"prompt for {s}" for r in P.ROUNDS for s in r},
                input_refs=["report:floor1"],
                taxonomy_release="issue-taxonomy/v0",
                model_for=lambda step: ("floor1-double", "v0"),
                health=P.ProviderHealth())
        self.assertIn("already running", str(refused.exception))
        self.assertTrue(self._concluded(card), "the tail never sealed")
        stop()
        self.assertEqual(
            [ok for ok, _ms in health.outcomes], [False],
            "one hung U1 is ONE breaker sample, recorded at its own "
            "resolution (the D-137 door's law): none means the tail lost "
            "it, two means the landing sampled it as well")
        self.assertEqual(self._staged(card, "understand.pipeline_degraded"),
                         1, "the tail did not seal the degraded conclusion")
        self.assertEqual(self._staged(card, "understand.card_landed"), 1)
        self.assertEqual(
            handed.count(card), 1,
            f"the picker handed one card off the beat {handed.count(card)} "
            "times: it took the card again while its pass was in flight, "
            "and only the lease refused the second pass")

    # ── FM-4 ─────────────────────────────────────────────────────────────
    def test_FM4_a_TAIL_that_RAISES_after_landing_is_NAMED_in_the_log(self):
        def alive_then_answers(step, prompt, on_progress):
            # Alive past the card clock, then a lawful U1: the card lands,
            # U1 answers, and round two's prompt raises — after the landing.
            end = (time.monotonic() + P.BUDGETS["card_landing_seconds"]
                   + 1.0)
            while time.monotonic() < end:
                on_progress()
                time.sleep(0.2)
            return U1_OK

        def breaks_at_round_two(conn, card_id, step, card_so_far, **kw):
            if step == "u2":
                raise TailBroke(TAIL_MESSAGE)
            return _prompt(conn, card_id, step, card_so_far, **kw)

        watch = self._watch()
        with self.assertLogs("packages.spine.worker", level="INFO") as logs:
            stop = self._standing(self._mind(
                alive_then_answers, P.ProviderHealth(),
                prompts_for=breaks_at_round_two))
            card = self._report("floor1 broken tail: the main lobby doors "
                                "will not lock")
            self.assertTrue(self._until(lambda: card in watch.actionable,
                                        15), "the card never landed")
            self.assertTrue(self._concluded(card), "the tail never sealed")
            stop()
        self.assertTrue(
            any(card in line and "TailBroke" in line for line in logs.output),
            "a pass that raised after its card landed left no line naming "
            "the card and the exception type:\n"
            + "\n".join(logs.output[-5:]))
        self.assertFalse(
            any(TAIL_MESSAGE in line for line in logs.output),
            "the tail's log line carried the exception's MESSAGE, which can "
            "carry row content; the type is all a log may say")

    # ── FM-5 ─────────────────────────────────────────────────────────────
    def test_FM5_a_STOP_with_a_tail_in_flight_WAITS_for_it_or_COUNTS_the_strand(  # noqa: E501
            self):
        watch = self._watch()
        # The shipped bound: the stop waits, so the landed card's pass has
        # sealed its conclusion before the worker is gone.
        stop = self._standing(self._mind(self._hang(), P.ProviderHealth()))
        card = self._report("floor1 stop card: the laundry room door is "
                            "jammed")
        self.assertTrue(self._until(lambda: card in watch.actionable, 15),
                        "the card never landed")
        stop()
        self.assertEqual(
            self._staged(card, "understand.pipeline_degraded"), 1,
            "the stop returned while the landed card's pass was still in "
            "flight: its conclusion was never sealed")
        # A bound shorter than the tail: the strand is counted, by card id.
        with mock.patch.object(worker, "TAIL_DRAIN_SECONDS", 0), \
                self.assertLogs("packages.spine.worker",
                                level="INFO") as logs:
            stop = self._standing(self._mind(self._hang(),
                                             P.ProviderHealth()))
            strand = self._report("floor1 strand card: the study lounge "
                                  "door is jammed")
            self.assertTrue(self._until(lambda: strand in watch.actionable,
                                        15), "the card never landed")
            stop()
        self.assertTrue(self._concluded(strand), "the stranded tail never "
                                                 "finished on its own")
        self.assertTrue(
            any(strand in line and "in flight" in line
                for line in logs.output),
            "a stop that left a tail behind did not name it:\n"
            + "\n".join(logs.output[-5:]))

    # ── FM-7 ─────────────────────────────────────────────────────────────
    def test_FM7_at_the_SHIPPED_beat_a_card_is_picked_up_inside_the_pickup_cadence(  # noqa: E501
            self):
        watch = self._watch()
        # Every chain seal, timed (door 5098 B2): PS-11's "two `_seal` calls
        # per beat" holds only if a pickup runs NO organ but understanding.
        seals = []
        sealing = worker._seal

        def counted(*args, **kwargs):
            seals.append(time.monotonic())
            return sealing(*args, **kwargs)
        self.enterContext(mock.patch.object(worker, "_seal", counted))
        # And every pickup's own report (door 5098's round-2 A2): `_seal`
        # sees only the organs that seal; the keys see them all.
        pickups = []
        beating = worker.beat

        def reported(conn, **kwargs):
            out = beating(conn, **kwargs)
            if kwargs.get("only") is not None:
                pickups.append(sorted(out))
            return out
        self.enterContext(mock.patch.object(worker, "beat", reported))
        # And the organs themselves (round 2d; door 5098's round-2c A3): a
        # report can leave out an organ that ran; the organ's own call
        # cannot. (Dispatch, ratified, terminal and page have no seam here,
        # so no beat runs them; the six below run in every full beat.)
        organs = []
        for fn_name in ("_handoff", "_expire", "_dispatch", "_sweep",
                        "_terminal", "_route_ratified", "_draft_work_orders",
                        "sweep_stale", "sweep_pages"):
            def spied(*args, _real=getattr(worker, fn_name), _name=fn_name,
                      **kwargs):
                organs.append((time.monotonic(), _name))
                return _real(*args, **kwargs)
            self.enterContext(mock.patch.object(worker, fn_name, spied))
        before = self._mark()
        stop = self._standing(self._mind(self._hang(), P.ProviderHealth()),
                              interval=worker.BEAT_SECONDS)
        self.assertTrue(self._until(lambda: self._mark() != before, 60),
                        "the standing worker never beat")
        first = self._mark()
        opened = time.monotonic()        # after the first beat's own seal
        card = self._report("floor1 cadence card: the second floor lounge "
                            "door is jammed")
        self._until(lambda: card in watch.actionable, 10)
        still = self._mark()
        closed = time.monotonic()
        stop()
        self._concluded(card)
        got = watch.actionable.get(card)
        self.assertTrue(
            got is not None and got <= FLOOR_S,
            f"at the shipped {worker.BEAT_SECONDS} s beat the card was "
            f"actionable {got} s after receipt, against {FLOOR_S} s: it "
            "waited on `received` for the next beat")
        self.assertLessEqual(
            watch.picked[card], worker.UNDERSTAND_PICKUP_SECONDS + 1.0,
            "the card was not picked up inside the pickup cadence")
        self.assertEqual(still, first, "a FULL beat ran inside the interval: "
                                       "the other organs left their cadence")
        self.assertTrue(pickups, "no pickup ran inside the interval")
        strays = [keys for keys in pickups
                  if not set(keys) <= {"errors", "understanding"}]
        self.assertEqual(strays, [], "a pickup ran organs other than "
                                     "understanding")
        ran = sorted({name for t, name in organs if opened <= t <= closed})
        self.assertEqual(ran, [], "organs other than understanding ran "
                                  "inside the interval")
        inside = sum(opened <= t <= closed for t in seals)
        self.assertEqual(
            inside, 0,
            f"{inside} chain seal(s) inside the {closed - opened:.2f} s "
            "window after the first beat: a pickup ran organs other than "
            "understanding, and PS-11's two seals per beat no longer hold")


    # ── FM-8c ────────────────────────────────────────────────────────────
    def test_FM8c_an_OLD_received_card_does_not_HOLD_a_young_one_behind_it(
            self):
        old = self._report("floor1 old card: the loading dock door is jammed")
        time.sleep(P.BUDGETS["card_landing_seconds"] + 0.5)
        young = self._report("floor1 young card: the annex stair door is "
                             "jammed")
        time.sleep(1.0)               # one fetch: old first, young at ~1 s
        call, calls = self._hang_timed()
        started = self.conn.execute(
            "SELECT clock_timestamp()").fetchone()[0]
        begun = time.monotonic()          # the same instant, on this clock
        worker.run_forever(db_util.DSN, tenant_id=T, once=True,
                           understanding=self._mind(call, P.ProviderHealth()))
        rows = dict(self.conn.execute(
            "SELECT s.card_id::text, extract(epoch FROM s.created_at - "
            "r.received_at)::float8 FROM spine.event_staging s "
            "JOIN spine.reports r ON r.tenant_id = s.tenant_id "
            "AND r.card_id = s.card_id WHERE s.tenant_id = %s "
            "AND s.card_id = ANY(%s::uuid[]) "
            "AND s.literal = 'understand.card_landed'",
            (T, [old, young])).fetchall())
        old_at = self.conn.execute(
            "SELECT extract(epoch FROM created_at - %s)::float8 FROM "
            "spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'understand.card_landed'",
            (started, T, old)).fetchone()
        self.assertEqual(sorted(rows), sorted([old, young]),
                         "a card of the fetch never landed")
        card = P.BUDGETS["card_landing_seconds"]
        self.assertLessEqual(
            rows[young], card + EPS_S,
            f"the young card landed {rows[young]:.3f} s after its receipt "
            f"(the old one {rows[old]:.3f} s after its own): it waited behind "
            "the old card's hold and missed the floor")
        self.assertGreaterEqual(rows[young], card - EPS_S,
                                "the young card landed before its own clock")
        self.assertLess(old_at[0], card - EPS_S,
                        f"the old card landed {old_at[0]:.3f} s after the "
                        "worker started: it held the picker for a promise "
                        "already missed")
        # AT ONCE, measured from its own first round on the wire (round 2d;
        # door 5098's round-2c A2, door 5097's A5): the old card is fetched
        # first, so the first call is its U1; a past deadline lands it then.
        at_once = old_at[0] - (calls[0] - begun)
        self.assertLessEqual(
            at_once, EPS_S,
            f"the old card landed {at_once:.3f} s after its first round went "
            "on the wire: a card already past its deadline was not landed at "
            "once")

    # ── FM-10 ────────────────────────────────────────────────────────────
    def test_FM10_a_STOP_with_a_MIND_at_the_shipped_beat_is_PROMPT_and_DRAINED(  # noqa: E501
            self):
        bound = (1.0 + P.BUDGETS["card_landing_seconds"]
                 + worker.TAIL_DRAIN_SECONDS)
        # The grace PS-106 cites (door 5098's round-2 A7): the bound follows
        # the drain, so a drain raised past it would raise the bound too.
        self.assertLessEqual(bound, 10.0, f"the one-card stop bound is "
                             f"{bound} s, past `docker stop`'s 10 s grace")
        watch = self._watch()
        before = self._mark()
        stop = self._standing(self._mind(self._hang(), P.ProviderHealth()),
                              interval=worker.BEAT_SECONDS)
        self.assertTrue(self._until(lambda: self._mark() != before, 60),
                        "the standing worker never beat")
        card = self._report("floor1 mind-stop card: the main lobby door is "
                            "jammed")
        self.assertTrue(self._until(lambda: card in watch.actionable, 10),
                        "the card never landed")
        asked = time.monotonic()
        stop()                        # inside the pickup wait, a tail alive
        took = time.monotonic() - asked
        self.assertLessEqual(
            took, bound,
            f"a stop during the pickup wait took {took:.2f} s against "
            f"{bound} s (one 1 s slice + the hold before a landing + the "
            "drain): a supervisor's grace runs out first")
        self.assertEqual(
            self._staged(card, "understand.pipeline_degraded"), 1,
            "the stop during the pickup wait returned before the landed "
            "card's pass sealed: no drain on this path")
        # `--once`: one beat, then the same drain.
        once = self._report("floor1 once card: the north stairwell door is "
                            "jammed")
        worker.run_forever(db_util.DSN, tenant_id=T, once=True,
                           understanding=self._mind(self._hang(),
                                                    P.ProviderHealth()))
        self.assertEqual(
            self._staged(once, "understand.pipeline_degraded"), 1,
            "`--once` returned before the landed card's pass sealed: no "
            "drain on this path")

    def test_FM10b_a_STOP_during_a_HOLD_is_not_kept_waiting_by_the_REST_of_the_fetch(  # noqa: E501
            self):
        bound = (1.0 + P.BUDGETS["card_landing_seconds"]
                 + worker.TAIL_DRAIN_SECONDS)
        # The grace PS-106 cites (door 5098's round-2 A7): the bound follows
        # the drain, so a drain raised past it would raise the bound too.
        self.assertLessEqual(bound, 10.0, f"the one-card stop bound is "
                             f"{bound} s, past `docker stop`'s 10 s grace")
        handed = threading.Event()
        off_the_beat = worker._off_the_beat

        def signalled(walk, connect, tenant_id, card_id):
            handed.set()
            return off_the_beat(walk, connect, tenant_id, card_id)
        self.enterContext(mock.patch.object(worker, "_off_the_beat",
                                            signalled))
        strands = [self._stranded(f"floor1 strand {i}: the corridor door "
                                  "is jammed") for i in range(3)]
        stop = self._standing(self._mind(self._hang(), P.ProviderHealth()),
                              interval=worker.BEAT_SECONDS)
        self.assertTrue(handed.wait(30), "no card was handed off the beat")
        asked = time.monotonic()
        stop()                        # the first strand is held, two wait
        took = time.monotonic() - asked
        self.assertLessEqual(
            took, bound,
            f"a stop taken during a hold took {took:.2f} s against {bound} s: "
            "the organ went on holding the rest of its fetch")
        left = self.conn.execute(
            "SELECT count(*) FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = ANY(%s::uuid[]) AND base = 'understanding'",
            (T, strands)).fetchone()[0]
        self.assertGreaterEqual(left, 1, "the stop reached no card's turn")

        # The next worker takes them: a refusing mind concludes each at once.
        def refuses(step, prompt, on_progress):
            raise ConnectionRefusedError("floor1: the double refuses")
        worker.run_forever(db_util.DSN, tenant_id=T, once=True,
                           understanding=self._mind(refuses,
                                                    P.ProviderHealth()))
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = ANY(%s::uuid[]) AND base IN ('received', "
            "'understanding')", (T, strands)).fetchone()[0], 0,
            "a strand the stop left was not taken by the next worker")

    # ── FM-11 ────────────────────────────────────────────────────────────
    def test_FM11_the_credentialed_DSN_never_shows_in_the_MINDs_repr(self):
        dsn = "postgresql://floor1:not-a-secret@db.example.edu/floor1"
        seen = {}

        def a_beat(conn, **seams):          # no database: the bundle only
            seen.update(seams)
            return {"errors": {}}
        with mock.patch.object(worker, "_connect",
                               return_value=mock.MagicMock(closed=False)), \
                mock.patch.object(worker, "beat", a_beat):
            worker.run_forever(dsn, tenant_id=T, once=True,
                               understanding=self._mind(self._hang(),
                                                        P.ProviderHealth()))
        mind = seen["understanding"]
        self.assertIsNotNone(mind.connect, "run_forever gave the mind no "
                                           "connection factory")
        self.assertNotIn("not-a-secret", repr(mind),
                         "the bundle's repr prints the credentialed DSN: "
                         "one log line of it leaks the password")

    # ── FM-12 ────────────────────────────────────────────────────────────
    def test_FM12_an_IDLE_pickup_says_NOTHING(self):
        picked = []                   # every understanding organ that ran
        understand = worker._understand

        def counted(*args, **kwargs):
            picked.append(time.monotonic())
            return understand(*args, **kwargs)
        self.enterContext(mock.patch.object(worker, "_understand", counted))

        def breaks_at_round_one(conn, card_id, step, card_so_far, **kw):
            raise TailBroke(TAIL_MESSAGE)      # before any landing
        before = self._mark()
        with self.assertLogs("packages.spine.worker", level="INFO") as logs:
            stop = self._standing(self._mind(self._hang(), P.ProviderHealth(),
                                             prompts_for=breaks_at_round_one),
                                  interval=worker.BEAT_SECONDS)
            self.assertTrue(self._until(lambda: self._mark() != before, 60),
                            "the standing worker never beat")
            time.sleep(2 * worker.UNDERSTAND_PICKUP_SECONDS + 1.0)
            # Then a card the pickup fails: its line must be written.
            card = self._report("floor1 failing card: the east lounge door "
                                "is jammed")
            self._until(lambda: any(
                card in line for line in logs.output
                if _pickup_report(line) is not None), 10)
            stop()
        self.assertGreaterEqual(len(picked), 3, "fewer than two pickups ran "
                                                "after the beat: this "
                                                "witness saw nothing")
        reports = [r for r in map(_pickup_report, logs.output)
                   if r is not None]
        idle = [r for r in reports if not any(r.values())]
        self.assertEqual(idle, [], "an idle pickup logged a `beat:` line")
        failed = [r for r in reports
                  if any(f.get("card_id") == card for f in r["failures"])]
        self.assertTrue(failed, "a pickup that failed a card logged nothing")


class Floor1Campus(unittest.TestCase):
    """The living loop's campus — a graph, a route, members and contacts —
    for the witnesses whose card must be ROUTED and DRAFTED, not only
    landed. Its database is its own (`start_db` here, explicit for the
    suite-integrity scan); the campus is `prepare_living_campus`, and the
    seams and reads are the living loop's, borrowed whole, never re-typed."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)  # even if database setup fails
        db_util.start_db()
        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)

    setUp = loop.LivingLoop.setUp                      # a closed breaker
    _close_the_circuit = loop.LivingLoop._close_the_circuit
    _understanding = loop.LivingLoop._understanding    # the instant mind
    _report = loop.LivingLoop._report                  # the member's API
    _notice_of = loop.LivingLoop._notice_of
    _card_state = loop.LivingLoop._card_state
    _watch = Floor1._watch
    _staged = Floor1._staged
    _hang = Floor1._hang
    _hang_timed = Floor1._hang_timed

    def _strand(self, text, age=None):
        """A crash strand, journey 4's shape: a report the worker reaches only
        after its 4.5 s have run out, found on `understanding` — where a
        worker that died mid-pass left it, its lease gone with its session
        (the move is `enter_understanding`'s own compare-and-swap).
        CORRECTED 2026-10-13 (round 2d; door 5098's round-2c B1): journey 4's
        restart card is YOUNG — 1.72 s at the fetch — so the shape above, old
        past the floor, is the crash-AFTER-the-floor shape, not journey 4's.
        `age` seats either: `YOUNG_STRAND_S` for journey 4's, the default
        (4.5 + 0.5 s) for the old one."""
        card = self._report(text)
        time.sleep(P.BUDGETS["card_landing_seconds"] + 0.5 if age is None
                   else age)
        moved = self.conn.execute(
            "UPDATE spine.cards SET base = 'understanding' WHERE tenant_id "
            "= %s AND card_id = %s AND base = 'received'", (T, card)).rowcount
        self.assertEqual(moved, 1, "the strand was not seated")
        return card

    # ── FM-8 ─────────────────────────────────────────────────────────────
    def test_FM8a_a_STRAND_with_a_HANGING_mind_lands_at_pass_start_plus_the_card_clock(  # noqa: E501
            self):
        # YOUNG first (round 2d, door 5098's round-2c B1): journey 4's own
        # case, where arming by base and arming by age disagree; then OLD.
        for age, shape in ((YOUNG_STRAND_S, "a YOUNG strand (journey 4's)"),
                           (None, "an OLD strand (a crash after the floor)")):
            card = self._strand("The Loop Hall east entrance door is jammed "
                                f"shut ({shape}).", age)
            call, calls = self._hang_timed()
            started = self.conn.execute(
                "SELECT clock_timestamp()").fetchone()[0]
            begun = time.monotonic()      # the same instant, on this clock
            worker.run_forever(
                db_util.DSN, tenant_id=T, once=True,
                understanding=self._understanding()._replace(
                    call=call, health=P.ProviderHealth()))
            # The pass starts no earlier than the worker, so a landing at pass
            # start + 4.5 s is at least 4.5 s after `started`.
            landed = self.conn.execute(
                "SELECT extract(epoch FROM created_at - %s)::float8 FROM "
                "spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'understand.card_landed'",
                (started, T, card)).fetchall()
            self.assertEqual(len(landed), 1, f"{shape} never landed")
            held = landed[0][0]
            self.assertGreaterEqual(
                held, P.BUDGETS["card_landing_seconds"] - EPS_S,
                f"{shape} landed {held:.3f} s after the worker started: the "
                "re-run of a dead worker's pass was not given the window the "
                "dead pass had")
            # AND FROM PASS START ITSELF (round 2d; door 5098's round-2c A1):
            # the worker's start comes before the fetch and the setup, so the
            # bound above is loose by that gap; the first U1 call is not.
            on_wire = calls[0] - begun
            self.assertGreaterEqual(
                held - on_wire, P.BUDGETS["card_landing_seconds"] - EPS_S,
                f"{shape} landed {held - on_wire:.3f} s after its first round "
                f"went on the wire ({on_wire:.3f} s after the worker started): "
                "its card clock was not armed at pass start")

    def test_FM8b_a_STRAND_whose_mind_ANSWERS_is_ROUTED_not_landed(self):
        card = self._strand("The Loop Hall laundry room has no power at all.")
        mind = self._understanding()

        def answers_in_a_fifth(step, prompt, on_progress):
            time.sleep(0.2)              # not instant: no thread race decides
            return mind.call(step, prompt, on_progress)
        worker.run_forever(db_util.DSN, tenant_id=T, once=True,
                           understanding=mind._replace(
                               call=answers_in_a_fifth))
        self.assertEqual(self._staged(card, "understand.card_landed"), 0,
                         "the strand was LANDED, so the machine never "
                         "routed it and organ 1 drafted nothing")
        self.assertEqual(self._card_state(card)[1], "owner_assigned",
                         f"not routed: {self._card_state(card)}")

    # ── FM-9 ─────────────────────────────────────────────────────────────
    def test_FM9_a_card_whose_pass_FINISHES_off_the_beat_is_ROUTED_and_DRAFTED(  # noqa: E501
            self):
        mind = self._understanding()

        def answers_in_a_third(step, prompt, on_progress):
            time.sleep(0.3)              # three rounds: about a second
            return mind.call(step, prompt, on_progress)
        handed = []
        off_the_beat = worker._off_the_beat

        def counted(walk, connect, tenant_id, card_id):
            walked = off_the_beat(walk, connect, tenant_id, card_id)
            handed.append((card_id, walked is not None))
            return walked
        self.enterContext(mock.patch.object(worker, "_off_the_beat",
                                            counted))
        card = self._report("The Loop Annex corridor lights went out.")
        worker.run_forever(db_util.DSN, tenant_id=T, once=True,
                           understanding=mind._replace(
                               call=answers_in_a_third))
        self.assertEqual([h for h in handed if h[0] == card], [(card, True)],
                         "the picker did not hand the card off the beat "
                         "once and take its result back")
        self.assertEqual(self._staged(card, "understand.card_landed"), 0,
                         "a pass of about a second landed its card")
        self.assertEqual(self._card_state(card)[1], "owner_assigned",
                         f"not routed: {self._card_state(card)}")
        drafted = self._notice_of(card)
        self.assertIsNotNone(drafted, "routed off the beat, but organ 1 "
                                      "drafted no notice on the beat")
        self.assertEqual(drafted[1], "draft")


if __name__ == "__main__":
    unittest.main()
