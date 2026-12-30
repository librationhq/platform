"""§5.1's execution DAG and its fast-fail breaker.

THE SHAPE (§5.1): "U1 gates everything; U2·U3·U4·U5 run in parallel
after U1; U6·U7·U8 run after those — three sequential rounds, so the
§8.1 p95 ≤ 60s budget holds at 10s-p95 steps with headroom."

**THE FIRST VERSION CLAIMED THAT PARALLELISM IN THREE PLACES AND HAD
NONE.** `_call_with_budgets` blocked on the future before returning, so
"submit then collect" was submit-and-wait, eight times over: peak
concurrency 1. A door measured both of §8.1's numbers breaking — 16.06s
to a raw card against a ≤5s promise, and 85s against a 60s ceiling once
scaled to §5.1's own 10s-p95 step. The law sizes its budget on THREE
ROUNDS; eight serial steps is a different machine.

So the ROUND is the unit: every step is SUBMITTED, then the round is
awaited against ONE SHARED deadline. That also closes an additive worst
case the door found — per step, `first_progress + hard_timeout` came to
34s against a law that says the hard timeout IS 30s.

THE FAILURE DISCIPLINE (§5.1, and X-12's finding): "every U-step call
carries a **first-progress budget (Registry seed: 4s)** — no first
token/streaming progress within it ⇒ the call aborts, the card lands raw
in `triage_review` inside the ≤5s promise, and the failure feeds the
breaker; a provider health state (rolling error + latency window) opens
the circuit *ahead of* per-step timeouts — breaker open ⇒ U-steps are
skipped immediately; **the 30s hard timeout is the per-call backstop,
never the detection mechanism**."

"IMMEDIATELY" IS PER STEP, NOT PER ROUND. The first version tested the
circuit once at the top of a round, so three more steps were called
after it had already opened — 12 of those 16 seconds. The check now sits
at the submit of every step.

THE SEAM: `call(step, prompt, on_progress)` — the client reports FIRST
PROGRESS through the callback, so the budget is on progress rather than
completion. A seam that only returned a finished response could not tell
"the provider is thinking" from "the provider is dead". It also means
every law here is witnessed today, with no credential, by a fake that
hangs, stalls, raises or refuses — the only honest way to witness a
breaker anyway.

NOTHING IS EVER LOST: every step yields a claim or an `Abstained`, every
one is sealed, and the caller receives everything gathered so far as
claims. §5.1: "the system degrades to a good inbox, never to silence."
"""
from __future__ import annotations

import contextlib
import copy
import json
import threading
import time
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any, Callable

from psycopg import pq
from packages.spine.route.apply import _intake_distress_engaged
from packages.spine.statespec.model import Base, Overlay, TERMINALS
from packages.spine.tenancy import (
    _canonical as _canonical_tenant_id, assert_session_tenant)

from packages.spine.understand.client import (
    ABORT_CAUSES, CallAborted, CallResult, ProviderStreamError,
    StreamTruncated)
from packages.spine.understand.contracts import (
    Abstained, CLAIM_TYPES, EvaluatedFields, MODEL_DECLINABLE_CAUSES,
    U2Classification, U3Resolution, U6MissingInfo,
)
from packages.spine.pii import addresses_a_person, assert_no_person_data
from packages.spine.understand.prompts import (
    campus_list, graph_release_in_force)
from packages.spine.understand.provider import chars_in_events
from packages.spine.understand.runs import Prompt, parse_response, record_step
from packages.spine.understand.spend import spend_ceiling_reached
from packages.spine.understand.taxonomy import load_release, routes_to_a_team

#: Abstention causes that reflect a healthy provider answer rather than a
#: provider health failure. `MODEL_DECLINABLE_CAUSES` (`low_confidence`) may
#: be returned by model JSON; `"refusal"` is accepted ONLY as a typed
#: `Abstained` constructed by a provider adapter from a native refusal signal
#: (model JSON claiming `"refusal"` is rejected by `parse_response` to
#: `"invalid_output"`, which still counts against the breaker).
_HEALTHY_ABSTENTION_CAUSES = MODEL_DECLINABLE_CAUSES | frozenset({"refusal"})

#: **"NOBODY HANDED ME ONE" IS NOT "THERE ISN'T ONE".** `None` is a real
#: answer here — an unseeded campus, which `graph_release_in_force` gives
#: and which U3/U8 must be SHOWN as an empty list — so a `None` default
#: could not tell a caller who said "no release" from a caller who said
#: nothing. This sentinel can.
_READ_THE_GRAPH_RELEASE = object()

#: §5.1: "every threshold is a Registry value proposed at eval-set
#: birth". **TWO KINDS LIVE HERE AND A DOOR WAS RIGHT THAT CALLING THEM
#: ALL "Registry seeds" WAS FLATTERY.** `hard_timeout_seconds` is
#: QUOTED FROM THE LAW — §5.1 names 30s in its own text.
#: `first_progress_seconds` was law-quoted 4.0 until 2026-08-26, when
#: the founder RAISED IT TO 6.0 at the D-135 sitting on the measured
#: DAG-shaped distribution (probe record
#: `evals/records/dag-probe-2026-08-26-023438.json`: p50 759 ms · p90
#: 1,640 ms · max 4,371 ms, the max in the parallel round; the three
#: tranche stops starved at 4.0 at a worse hour) — **the §5.1 sentence
#: still says 4s and its alignment is OWED BY HIS HAND; this comment is
#: the disclosed drift window, and the fix_plan D-135 banner carries
#: it.** Everything marked INVENTED below is a number I
#: chose to make the code runnable; it is a placeholder wearing a seed's
#: clothes until the Registry exists, and it is labelled so nobody reads
#: a ratified threshold where none was ever proposed.
BUDGETS = {
    "first_progress_seconds": 6.0,  # FOUNDER-RATIFIED 2026-08-26 (D-135);
                                    # §5.1 alignment owed by his hand
    #: DERIVED FROM RATIFIED AC-5 (D-135, the D-082 docket's per-card
    #: deadline, founder-ruled 2026-08-26): the floor is "raw report
    #: reaches the operator ≤ 5 s with the model down"; this is that
    #: floor minus margin for landing overhead and CI jitter (measured
    #: overhead ~0.06 s locally; shard machines are slower). The CARD's
    #: budget, not a step's: at its expiry the card LANDS
    #: `triage_review` (operator-visible, AC-5 kept) and — since D-137
    #: ruling 1 — the pass RUNS ON to its own budgets; the mind's
    #: verdict seals on arrival as enrichment on the landed card.
    "card_landing_seconds": 4.5,
    #: LAW-QUOTED (§5.1). THE BACKSTOP, and the ROUND's bound — not an
    #: extra 30s stacked on top of the first-progress wait, which is how
    #: it reached 34s against a law that says 30.
    "hard_timeout_seconds": 30.0,
    #: INVENTED. §5.1's table says "`unknown` or LOW CONFIDENCE →
    #: triage_review" and names no number. Routing to a person is the
    #: fail-safe direction, so an over-tight value costs an operator's
    #: attention rather than a reporter's safety.
    "min_confidence": 0.4,
    #: INVENTED. §5.1's U3 gate is "ambiguity above threshold → operator
    #: disambiguation; **never a guessed entity**" — a function of the
    #: top-1/top-2 gap, which `contracts.py` says in its own docstring
    #: "cannot be computed from the claim's single confidence".
    "min_candidate_gap": 0.15,
}

#: Four INVENTED, one FOUNDER-RATIFIED — §5.1 mandates a "rolling
#: error + latency window" and names no numbers for it; the latency
#: threshold below carries his word since the window-hour sitting.
BREAKER = {
    "window": 10,
    "error_rate_to_open": 0.5,
    #: A REAL SAMPLE FLOOR. At the old floor of two, one error was
    #: exactly 50%, so the SECOND call opened the circuit whatever it
    #: said, and one transient 503 cost a card its work-order packet,
    #: its clarify draft and its impact hypothesis.
    "min_samples": 4,
    "open_seconds": 30.0,
    #: §5.1's OWN WORDS ARE "a provider health state (rolling error +
    #: latency window) opens the circuit" — and until Movement 4 the
    #: latency half was recorded on every outcome and read by NOTHING
    #: (the reckoning's economist: a provider serving every call
    #: successfully but glacially never opened the circuit and burned
    #: 3-4x spend with no operator signal). A call slower than this
    #: threshold counts toward opening exactly as an error does, over the
    #: same window, floor and rate. 20s was INVENTED-DISCLOSED at M4 and
    #: is **FOUNDER-RATIFIED since 2026-08-28** (the window-hour sitting,
    #: in council: "Ratify 20 s" — the ruling's own words, committed in
    #: `evals/records/door-wh1-the-window-hour-2026-08-28.md` — between
    #: the measured healthy and degraded bands). The checkable ground (the M4 door re-cited this;
    #: the first cut said "D-137 measurements", whose record carries no
    #: latency figures): `evals/records/the-62-2026-08-25-fire2-airuns.csv`
    #: measures a healthy completion at 8,845 ms and a degraded one at
    #: 18,450 ms, and fix_plan's D-137 section records router TTFT swings
    #: to 21-23 s. The 30s hard cap is the per-call backstop §5.1 says
    #: must never be the detection mechanism.
    "latency_to_open_ms": 20000.0,
    #: THE PROBE LEASE. A half-open probe (`DbProviderHealth.admit`) marks
    #: `probing=true` before the wire call; only `record`/`release_probe`
    #: clear it. If the process that took the probe DIES mid-call (deploy,
    #: OOM, SIGKILL) or throws before it reports, `probing` was stranded
    #: DURABLY and every later `admit` refused forever — Understand dark
    #: fleet-wide until a human ran manual SQL (the reckoning's OPERATOR
    #: HIGH). A probe legitimately holds the token for AT MOST one U-step
    #: wire call, bounded by the 30s hard budget; a probe older than this
    #: lease is a dead holder, so `admit` re-takes it and the latch
    #: self-heals. 120s = 4x the hard cap: no live call runs that long.
    "probe_lease_seconds": 120.0,
}

#: §5.1's DAG, as data.
ROUNDS: tuple[tuple[str, ...], ...] = (
    ("u1",), ("u2", "u3", "u4", "u5"), ("u6", "u7", "u8"))

#: **THE STEPS THE SYSTEM CANNOT ASK — so it does not pay to ask them.**
#: Founder ruling C5-5 (`A40-PROMPT-RAT 2026-08-14`), on U5: *"There is no
#: pgvector search, no episodic store, no rule keys — so the step abstains
#: structurally with an honest seal ('no candidate list was available') and
#: costs NOTHING, rather than paying for a model call on a question the
#: system cannot ask. It turns on when recall lands."*
#:
#: MEASURED at this tip, not assumed: §5.1 gives U5 *"pgvector recall over
#: episodic store + rule keys (asset+type+window)"*, and `db/migrations/`
#: contains no vector column, no extension, no episodic store and no
#: rule-key path — nothing anywhere in the repo can hand U5 a candidate to
#: compare against. The step was still dispatched, and the only lawful
#: answer it could ever return was an empty list it had not been given the
#: means to fill.
#:
#: **A SET OF STEPS, NOT A BOOLEAN, AND THAT IS THE POINT.** A
#: `RECALL_EXISTS = False` flag can be flipped by a hand that has not built
#: anything; membership here is removed only by naming the step, and the
#: day recall lands the change is deleting `"u5"` — one edit, no half
#: state. A `recall=` seam on `run_pipeline` was measured and REFUSED: it
#: has zero producers, its shape would be invented rather than ruled, and
#: it would put a SECOND source of truth beside the prompt builder, which
#: is the only thing that can actually paste candidates in front of a
#: model. **What makes this un-rottable is not the constant but the pin**:
#: `test_pipeline` scans `db/` for a recall producer and REDS the day one
#: appears, naming this line. The switch cannot silently stay dark.
STEPS_WITHOUT_AN_INPUT: frozenset[str] = frozenset({"u5"})

#: The machine token the structural skip seals. **`failure_kind` AND NOT A
#: NEW `cause` — AND THAT PAIR IS NOW RULED SUFFICIENT, NOT RESIDUE.**
#:
#: Founder ruling **P-4**, `A40-PROMPT-RAT 2026-08-15`: the structural-skip
#: pair (`not_dispatched` + `no_recall_producer`) is RULED SUFFICIENT and is
#: pinned here as a RULING rather than as an owed word. No tenth `cause` is
#: minted. The sheet framed both shapes and he took this one, so what stood
#: here as *"flagged, not invented"* is now settled.
#:
#: The reasoning that earned it, kept because it is what the ruling ratified:
#: none of the ten causes means "we chose not to ask". `not_dispatched` is
#: the nearest — it says the step never left this process, it never feeds the
#: breaker, and it is honest that the failure is OURS and not the wire's —
#: but its own docstring says the only way to reach it is the OS refusing a
#: thread, so it carries the smell of a failure. `failure_kind` is by
#: construction "a word this repo chose", a model may never write one
#: (`parse_response` refuses that), and it SURVIVES the seal — so the
#: unerasable row is unambiguous today about which of the two
#: `not_dispatched` means.
#:
#: **WHAT THE RULING KEEPS, STATED SO IT IS NOT DISCOVERED LATER:** the
#: readers carry the discrimination. `_structurally_skipped` is consulted at
#: three call sites in this file, and `card_triage_signals` matches
#: `not_dispatched` inside §5.1a(iv)'s outage set — the exclusion the pair
#: needs. A minted word would have collapsed those into the vocabulary; his
#: ruling is that the exclusions are the acceptable price of not minting one.
NO_INPUT_KIND = "no_recall_producer"
#: His own sentence for the seal, from the ruling.
NO_INPUT_DETAIL = "no candidate list was available"

#: ONE DAEMON THREAD PER STEP. **NO POOL — and the pool is what two
#: doors kept finding harm in.**
#:
#: It was a shared process-wide executor of 8: rounds of four meant two
#: concurrent cards saturated it, and four cards against a provider
#: answering in 50ms got ZERO of eight calls through while the shared
#: circuit opened against a provider that was fine. Cured to one
#: executor per card — and a door then measured the cure's own claim
#: false at the exact numbers the commit cited: `shutdown(wait=False,
#: cancel_futures=True)` cancels QUEUED futures only, and
#: `ThreadPoolExecutor`'s workers are non-daemon, so
#: `threading._register_atexit` joins them at interpreter shutdown. A
#: card freed in 0.53s still held the PROCESS for 20.27s — a restart
#: that hangs during exactly the outage the breaker exists to survive.
#:
#: A pool was never the right primitive here. Its queue is what
#: manufactures head-of-line blocking, and its non-daemon threads are
#: what own the exit. A daemon thread per step has neither: nothing is
#: ever queued behind anything, and the interpreter never waits. This is
#: also less code than the pool it replaces.
#:
#: WHAT IT COSTS, named rather than hidden: a hung call leaks its thread
#: for the life of the process. The 30s backstop bounds OUR WAIT, never
#: the thread — only a socket deadline inside the client can do that,
#: and that belongs to the client seam. Docketed.


@dataclass
class _Slot:
    """One step's in-flight state. Timestamps, not just flags.

    `progress_at` is a MOMENT because a door proved a flag cannot carry
    this law: `Event.wait()` returns True instantly for an event already
    set, so asking "is it set now" measures nothing about WHEN the first
    token arrived. Five steps whose first token came at 20s against a 4s
    budget were accepted, and §8.1's 60s ceiling was measured breached
    at 75.1s with a spotless record — no degradation, no cause, eight
    clean claims.

    `last_progress_at` is a SECOND moment, and the two are not the same
    law. `progress_at` answers "did it start in time"; `last_progress_at`
    answers "is it STILL alive", which is what lets the window re-arm on
    proven life. Collapsing them would re-open the hole this pair exists
    to close: one token at 0.3s satisfied the whole budget and the call
    then rode to the 30s backstop.
    """

    started: float
    dispatched: threading.Event = field(default_factory=threading.Event)
    done: threading.Event = field(default_factory=threading.Event)
    progress_at: float | None = None
    last_progress_at: float | None = None
    done_at: float | None = None
    result: Any = None
    #: The provider's reported token usage, when the call returned a
    #: `CallResult`. Left `None` for a bare-output (fake) call — which
    #: seals as NULL tokens, exactly as every call did before piece 3.
    tokens_in: int | None = None
    tokens_out: int | None = None
    #: Q-40 (D-094, 0108): the model id the PROVIDER said served the call,
    #: read off the wire by `provider._assemble`. `None` for a bare-output
    #: fake and for a provider that echoed nothing — which seals NULL, never
    #: the requested id copied across.
    model_served: str | None = None
    #: H5 (Movement 4): the raw material for a TERMINATED call's estimate.
    #: `prompt_chars` is stamped at dispatch (the input we certainly paid
    #: for); `out_chars` is what the wire delivered before a truncation
    #: (counted by `provider.chars_in_events`, which owns frame shapes).
    #: The seal loop materializes these into flagged token estimates ONLY
    #: when the provider reported no usage — a vendor-actual count always
    #: wins.
    prompt_chars: int = 0
    out_chars: int = 0
    exc: BaseException | None = None
    wake: threading.Event | None = None  # shared by this round's collector


def _spawn(call, step: str, prompt: str, slot: _Slot) -> None:
    """Start the step. **DAEMON — the interpreter never joins it.**

    Its own function so the daemon flag has a seam a test can reach: a
    witness that constructs its own thread proves a property of Python,
    not of this file, and a door's mutation of the flag escaped exactly
    that way.
    """
    threading.Thread(target=_run_step, args=(call, step, prompt, slot),
                     name=f"u-step-{step}", daemon=True).start()


def _run_step(call, step: str, prompt: str, slot: _Slot) -> None:
    slot.dispatched.set()
    slot.prompt_chars = len(prompt)  # H5: the input we certainly paid for

    def on_progress() -> None:
        now = time.monotonic()
        if slot.progress_at is None:
            slot.progress_at = now
        slot.last_progress_at = now
        if slot.wake is not None:
            slot.wake.set()

    try:
        result = call(step, prompt, on_progress)
        # A real provider call returns `CallResult(output, tokens_in,
        # tokens_out)`; a fake returns the bare output. Unpack the one and
        # pass the other through — the parse path downstream sees `output`
        # either way, and the tokens ride the slot to the seal.
        if isinstance(result, CallResult):
            slot.result = result.output
            slot.tokens_in = result.tokens_in
            slot.tokens_out = result.tokens_out
            # Q-40 (D-094): the provider's own echo rides the slot to the
            # seal exactly as the tokens do. It was READ at the wire and
            # DROPPED here until 0108, so the record claimed a guard on the
            # served model while `ai_runs` carried only the caller's route.
            slot.model_served = result.model_served
        else:
            slot.result = result
    except BaseException as exc:            # noqa: BLE001 — recorded, not swallowed
        slot.exc = exc
        # H5: a truncated stream DELIVERED text before it died — count it
        # where the frame shapes are known, so the estimate prices what
        # actually crossed the wire.
        if isinstance(exc, StreamTruncated):
            try:
                slot.out_chars = chars_in_events(exc.events)
            except Exception:   # noqa: BLE001 — an estimate must not kill
                slot.out_chars = 0   # the recording of the failure itself
    finally:
        slot.done_at = time.monotonic()
        slot.done.set()
        if slot.wake is not None:
            slot.wake.set()


@dataclass
class ProviderHealth:
    """The circuit. Opens AHEAD of per-step timeouts, never because of them.

    **THE WINDOW IS EVALUATED ON EVERY RECORD, WHATEVER THAT RECORD
    SAYS** — and the previous version of this docstring claimed the
    opposite in bold ("A SUCCESS MAY NEVER OPEN IT"), which was false.
    There is no such guard and there should not be: three errors then
    one success is a window that is 75% bad, and a breaker that stayed
    shut because the most recent call happened to succeed would be
    reading noise instead of a rate. A door caught the claim, and it had
    also reached the commit message. **What actually protects a healthy
    provider is the SAMPLE FLOOR**, and only that: at the old floor of
    two, a single error was already 50% and the next call opened the
    circuit whatever it said.

    **RECOVERY CLOSES IT** — that part was true and is witnessed.

    Two readers, two methods, and the split is the P0 a door found. The
    first version made `is_open` a MUTATING property that took the
    half-open probe token, so any caller who read it without recording
    an outcome latched `probing` True forever — after which every step
    skipped, so `record` was never called again, so nothing could ever
    clear it. §5.1a(iv) *names* such a reader: the intake surface that
    "elevates the 911 line to a prominent interstitial" under an open
    breaker. That reader would have got the wrong answer AND killed
    Understand permanently. `is_open` is now a pure read; `admit` is the
    verb that spends the token.

    Latency is part of the law's window ("rolling error + latency") and
    is recorded here rather than quoted and dropped.
    """

    outcomes: list[tuple[bool, int | None]] = field(default_factory=list)
    opened_at: float | None = None
    probing: bool = False
    clock: Callable[[], float] = time.monotonic
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def record(self, ok: bool, latency_ms: int | None = None) -> None:
        with self._lock:
            self.outcomes.append((ok, latency_ms))
            # A floor ABOVE the window can never be reached, because the
            # trim caps the list at the window — 11 against 10 measured
            # 500 consecutive failures with the circuit still shut. Both
            # are ratifiable seeds, so the pair has to be safe for any
            # values the Registry hands down — INCLUDING zero. `window =
            # 0` used to skip the trim AND the clamp, so `outcomes` grew
            # without bound in a long-lived process and the "rolling"
            # rate quietly became an all-time one, which a provider that
            # started badly could never recover from. A window of zero
            # is not a rolling window; it is a missing one, so it reads
            # as one sample.
            window = max(1, BREAKER["window"])
            del self.outcomes[:-window]
            self.probing = False
            if len(self.outcomes) < min(BREAKER["min_samples"], window):
                return
            # §5.1's OWN WORDS: "rolling error + LATENCY window" — a call
            # slower than the threshold counts toward opening exactly as
            # an error does. The latencies were recorded on every outcome
            # and read by NOTHING until Movement 4 (the reckoning's
            # economist: a glacial-but-successful provider never opened
            # the circuit and burned 3-4x spend with no signal).
            slow_ms = BREAKER["latency_to_open_ms"]
            rate = (sum(1 for o, lat in self.outcomes
                        if not o or (lat is not None and lat >= slow_ms))
                    / len(self.outcomes))
            if rate >= BREAKER["error_rate_to_open"]:
                # RE-STAMPED, NOT SET-ONCE. Guarding this with `if
                # opened_at is None` meant the open window elapsed
                # exactly once per outage: after that every card paid a
                # full first-progress budget against a provider already
                # known dead, and ten probes went through in 10ms.
                # §5.1's "skipped immediately" died 30s into any outage.
                self.opened_at = self.clock()
            else:
                # RECOVERY CLOSES IT. A circuit only the wall clock can
                # close is an outage the system inflicts on itself.
                self.opened_at = None

    @property
    def is_open(self) -> bool:
        """PURE. The answer §5.1a(iv)'s intake surface reads."""
        with self._lock:
            return self.opened_at is not None

    def admit(self) -> tuple[bool, bool]:
        """`(may this step go, did it spend the half-open probe)`.

        **MUTATES** — which is why it is a verb, not a property, and why
        it reports whether it spent the token: only the step that TOOK a
        probe may give it back. A door showed an unowned
        `release_probe()` handing a second card's token away, so two
        probes crossed a circuit that admits exactly one.
        """
        with self._lock:
            if self.opened_at is None:
                return True, False
            if self.clock() - self.opened_at < BREAKER["open_seconds"]:
                return False, False
            # HALF-OPEN: exactly ONE probe goes through. Letting a whole
            # round through would stampede a provider that is probably
            # still dead.
            if self.probing:
                return False, False
            self.probing = True
            return True, True

    def release_probe(self) -> None:
        """Give back a token that was never spent ON THE WIRE.

        A `not_dispatched` step must not feed the breaker, so it never
        calls `record` — and `record` is what clears `probing`. Call it
        ONLY from the step whose `admit()` reported spending the probe.
        """
        with self._lock:
            self.probing = False


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _wait_alive(slot: _Slot, round_started: float,
                hard_deadline: float,
                wait_until: float | None = None) -> str | None:
    """Wait for one step, RE-ARMING the window each time the provider
    proves it is still alive. Returns the budget that expired, or None
    if the call completed.

    **A FIRST-PROGRESS BUDGET CANNOT BOUND A PROVIDER THAT MAKES FIRST
    PROGRESS.** This tested progress ONCE, against a deadline armed at
    the round's start; a provider that emitted a single token at 0.3s
    satisfied it and was then carried to the 30s backstop. An arbiter
    measured 30.06s end to end with the sealed cause reading
    `hard_timeout` — §5.1 says that backstop is "the per-call backstop,
    **never the detection mechanism**", and here it had become the only
    one, at the layer AC-5 is timed against.

    `client.py`'s `_deadline` already carried the right law — a
    resetting liveness window, `last_progress + first_progress`, capped
    by hard — with its own witness. **The hole was in the runner's belt,
    unreachable through the real streaming client and reachable through
    every other `call` implementation that exists.** This is that
    semantic, ported to the layer that was missing it.

    **ANY progress since the last anchor re-arms; the HARD CAP is what
    bounds total time.** The first version also required the progress to
    have landed at-or-before the deadline it had armed — which read
    correctly and RACED: progress posted in the gap between the wait
    expiring and this line reading the timestamp was judged late, the
    anchor froze, and a provider that was visibly still alive ended as
    `first_progress`. A dribbling witness caught it on its first run.

    **The door's property survives the relaxation, which is the only
    reason it is safe to make.** A first token at 20s against a 4s
    budget is still late: at the 4s deadline `last_progress_at` is
    None, so nothing re-arms and the call ends `first_progress`. What
    the `<= deadline` clause actually policed was not lateness but the
    scheduler's jitter.
    """
    anchor = round_started
    while True:
        live = anchor + BUDGETS["first_progress_seconds"]
        deadline = min(live, hard_deadline)
        if wait_until is not None:
            deadline = min(deadline, wait_until)
        if slot.done.wait(max(0.0, deadline - time.monotonic())):
            return None                      # a call that answered is an answer
        # **THE CARD'S PROMISE OUTRANKS A LIVE PROVIDER** (D-135, the
        # D-082 per-card deadline). Checked BEFORE the re-arm: a
        # provider dribbling progress at 4.4s is alive, and AC-5's
        # operator still must see the card at 5 — the pass abandons the
        # wait and the row says whose law ended it.
        if wait_until is not None and time.monotonic() >= wait_until:
            return "card_deadline"
        seen = slot.last_progress_at
        if seen is not None and seen > anchor:
            anchor = seen                    # it proved it is alive; re-arm
            continue
        # The TOTAL cap always wins; within it, silence is the failure.
        return "hard_timeout" if live >= hard_deadline else "first_progress"


def _await_round(pending: dict, health: ProviderHealth,
                 round_started: float, leaves: dict[str, bool],
                 wait_until: float | None = None) -> tuple[dict, dict]:
    """Await a whole round against ONE shared deadline. Never per-step.

    **THE BUDGET IS JUDGED ON A TIMESTAMP, NOT ON A FLAG.** This asked
    `progressed.wait(deadline - now)`, and an `Event` already set
    returns True instantly — so lateness was never measured, only
    "is it set by the time the collect loop reaches this step". An
    earlier step holding the loop granted its siblings unlimited slack:
    a door measured five of eight steps whose first token arrived at 20s
    against a 4s budget all ACCEPTED, the card taking 75.1s against
    §8.1's 60s ceiling, and the sealed record showing a clean eight-step
    completion with no degradation and no cause. §5.1 says the 30s
    backstop is "never the detection mechanism"; it had become the only
    one.

    **AND A CALL THAT ANSWERED IS AN ANSWER.** Waiting only on progress
    sealed `first_progress` with a fabricated ~4000ms latency for a
    client that raised `ConnectionRefusedError` at 0ms — the exception
    destroyed unread — and for a non-streaming client that returned a
    lawful claim in 10ms. Every ordinary provider failure (refused, 401,
    429, 500, DNS) took that path, so `refusal` was reachable only if
    the provider emitted a token and THEN failed. Completion inside the
    budget counts as progress, which is what makes the row true.
    """
    hard_deadline = round_started + BUDGETS["hard_timeout_seconds"]
    out: dict[str, tuple[Any, int | None]] = {}
    #: Steps still on the wire when the CARD deadline arrived (D-135;
    #: re-scoped by D-137's two-phase landing): they are NOT abandoned —
    #: the caller lands the card and RE-AWAITS them under their own
    #: budgets, so each records to the breaker exactly ONCE, at its own
    #: resolution. (D-135's sentinel-time silence-record is retired with
    #: the abandonment: it double-sampled a hung slot — once at the
    #: sentinel, once at its own expiry — a witness caught the pair. The
    #: probe-holder latch its door feared cannot form either: the holder
    #: resolves in the re-await and records normally.)
    abandoned: dict[str, Any] = {}
    for step, slot in pending.items():
        expired = _wait_alive(slot, round_started, hard_deadline,
                              wait_until=wait_until)
        if expired == "card_deadline":
            abandoned[step] = slot
            continue
        if expired is not None:
            # The latency is what WE waited, not what the call went on
            # to take: the law aborts at the budget, and a row claiming
            # 25s for a wait we ended at 4s is the same class of lie as
            # blaming the provider for our own queue.
            health.record(False, _ms(slot.started))
            out[step] = (Abstained(cause=expired), _ms(slot.started))
            continue
        latency = int((slot.done_at - slot.started) * 1000)
        if isinstance(slot.exc, CallAborted):
            # THE CLIENT ENDED IT, and it knows which budget ran out.
            # Flattening this to `transport_error` would blame the wire
            # for a deadline WE set — the same lie, one layer down, that
            # `not_dispatched` and `transport_error` exist to stop. The
            # runner's own deadlines are the belt; the client's are the
            # only ones that can actually end a call.
            health.record(False, latency)
            # CLAMPED AT THE SEAM. `CallAborted.cause` is typed by a
            # COMMENT, so an unmodelled string reached pydantic and
            # raised ValidationError out of the whole round: a door
            # measured `cause="connect_timeout"` sealing NO
            # `pipeline_degraded`, NO `pipeline_completed`, no route —
            # one `ai_runs` row and silence, against this module's own
            # "NOTHING IS EVER LOST". The card matters more than the
            # label, so an unknown cause degrades to the honest generic
            # rather than taking the card down with it.
            cause = slot.exc.cause
            # BELT AND BRACES, and unreachable through the constructor
            # now that `CallAborted` refuses an unmodelled cause at the
            # raise site. Kept because `.cause` is a plain attribute a
            # caller could still assign after construction — and said
            # plainly rather than left to read as a live guard.
            if cause not in ABORT_CAUSES:
                out[step] = (Abstained(cause="transport_error",
                                       detail=f"unmodelled:{cause}"[:200]),
                             latency)
                continue
            out[step] = (Abstained(cause=cause), latency)
            continue
        # WHAT THE CLIENT LEARNED MUST REACH THE ROW. `detail` was
        # `type(exc).__name__`, so a 529 the provider NAMED and a
        # half-answer both sealed `transport_error` /
        # "StreamTruncated" — indistinguishable in a table that forbids
        # repair, and floored identically because `transport_error` is
        # in §5.1a(iv)'s outage set. The client built the payload that
        # tells them apart; nothing read it.
        if isinstance(slot.exc, ProviderStreamError):
            health.record(False, latency)
            out[step] = (Abstained(cause="transport_error",
                                   failure_kind=slot.exc.kind[:64],
                                   detail=f"provider:{slot.exc.kind}"[:200]),
                         latency)
            continue
        if isinstance(slot.exc, StreamTruncated):
            health.record(False, latency)
            out[step] = (Abstained(
                cause="transport_error", failure_kind="truncated",
                detail=f"truncated after {len(slot.exc.events)} frame(s)"),
                latency)
            continue
        if slot.exc is not None:
            health.record(False, latency)
            # THE WIRE'S FAILURE, not the model's. This sealed
            # `refusal`, and §5.1a(iii) floors a refusal into the
            # protected triage lane on the strength of "safety refusals
            # correlate with exactly the most alarming content" — an
            # inference a connection error cannot support. A door
            # measured six routine `ConnectionRefusedError`s pushing an
            # understood GAS-LEAK card from first to LAST of seven.
            out[step] = (Abstained(cause="transport_error",
                                   detail=type(slot.exc).__name__), latency)
            continue
        # PARSE BEFORE RECORDING HEALTH: a provider that is up but
        # returning garbage is not healthy, and counting it a success
        # made a broken provider invisible to the circuit.
        #
        # **AN HONEST DECLINATION OR NATIVE SAFETY REFUSAL IS A HEALTHY
        # PROVIDER, and this line would have called it an outage.** Now
        # that a model may RETURN an abstention (`MODEL_DECLINABLE_CAUSES`)
        # or a provider seam may return a native safety refusal
        # (`Abstained(cause="refusal")` — model JSON claiming `refusal`
        # is still rejected to `invalid_output` by `parse_response`), a
        # bare `isinstance(parsed, Abstained)` scores "I don't know" or a
        # content-safety refusal as a provider failure: a few refusals or
        # low-signal reports in a row would open the circuit against a
        # provider answering perfectly, U-steps would be skipped for the
        # whole open window, and §5.1a(iv) would elevate the 911
        # interstitial on the intake surface for an outage that is not
        # happening. Both a model's declination and a native safety
        # refusal are ANSWERS from a healthy provider; only the wire's,
        # the runner's, invalid output, and the budget's abstentions are
        # provider health failures.
        parsed = parse_response(step, slot.result, leaves)
        answered = (not isinstance(parsed, Abstained)
                    or parsed.cause in _HEALTHY_ABSTENTION_CAUSES)
        health.record(answered, latency)
        out[step] = (parsed, latency)
    return out, abandoned


def _collect_round(pending, health, round_started, leaves, *, wake,
                   on_result, wait_until=None):
    """Give each slot to `on_result` once it resolves, without moving the
    deadline of any slot still running: that deadline is anchored at the
    later of the slot's own last progress and the round's start, and capped
    by a round bound computed once per call from the round's start.

    The incumbent classifier remains responsible for parsing and
    health. A card boundary returns only unresolved slots, without a
    health sample. Clear the wake before inspecting all slots so a completion
    between inspection and wait cannot disappear. The callback must retain
    its failures until started siblings have been collected.
    """
    remaining = dict(pending)
    out = {}
    hard_deadline = round_started + BUDGETS['hard_timeout_seconds']
    while remaining:
        wake.clear()
        now = time.monotonic()
        ready = [step for step, slot in remaining.items() if slot.done.is_set()]
        if not ready and wait_until is not None and now >= wait_until:
            return out, remaining
        deadlines = {
            step: min(hard_deadline,
                      max(round_started, slot.last_progress_at or round_started)
                      + BUDGETS['first_progress_seconds'])
            for step, slot in remaining.items()
        }
        if not ready:
            ready = [step for step, due in deadlines.items() if now >= due]
        if not ready:
            due = min(deadlines.values())
            if wait_until is not None:
                due = min(due, wait_until)
            wake.wait(max(0.0, due - time.monotonic()))
            continue
        for step in ready:
            slot = remaining[step]
            if slot.done.is_set():
                # The incumbent classifier cannot wait on a finished slot.
                result, handed = _await_round(
                    {step: slot}, health, round_started, leaves,
                    wait_until=wait_until)
                assert not handed
                value = result[step]
            else:
                # Recheck progress without entering a per-slot wait: progress
                # arriving after the scan must not block completed siblings.
                now = time.monotonic()
                if wait_until is not None and now >= wait_until:
                    return out, remaining
                live = max(round_started, slot.last_progress_at or round_started)
                live += BUDGETS['first_progress_seconds']
                if now < min(live, hard_deadline):
                    continue
                cause = 'hard_timeout' if live >= hard_deadline else 'first_progress'
                health.record(False, _ms(slot.started))
                value = (Abstained(cause=cause), _ms(slot.started))
            del remaining[step]
            out[step] = value
            on_result(step, value)
    return out, {}


def _structurally_skipped(claim) -> bool:
    """A step that was never asked because the system cannot ask it —
    told apart from a step that was asked and failed.

    **THE PAIR, NEVER THE CAUSE ALONE.** A real `not_dispatched` (the OS
    refused the thread) is an outage-class failure: it belongs in
    `degraded`, in the pipeline's `cause` list, and it must pull a human
    onto the card. A structural skip is none of those, and reading the
    cause alone would have swallowed the real one with it.
    """
    return (isinstance(claim, Abstained)
            and claim.cause == "not_dispatched"
            and claim.failure_kind == NO_INPUT_KIND)


def _needs_an_operator(claims: dict, leaves: dict[str, bool]) -> bool:
    """§5.1's routing rules, beyond abstention.

    The first version routed only on abstention, so a card whose U2 said
    `unknown`, whose U3 said `no_match`, or whose every step was 1%
    confident came back `continue` — reaching no operator at all.

    **THEN IT APPLIED A RULE THE LAW DOES NOT HAVE AND SKIPPED THE ONE
    IT DOES.** §5.1 gives the low-confidence gate to U2 alone; the sweep
    over every claim meant a hedged U5 duplicate guess or a cautious U8
    radius hypothesis pulled an operator onto a card nothing was wrong
    with — and an inbox that cries wolf is how the real card gets
    missed. Meanwhile §5.1's one NAMED U3 gate — "ambiguity above
    threshold → operator disambiguation task; **never a guessed
    entity**" — was not implemented at all: two candidates at 0.51 and
    0.50 sailed through as `continue`. `contracts.py` says in its own
    docstring that this gate "cannot be computed from the claim's single
    confidence", which is exactly what this function was doing.
    """
    for c in claims.values():
        if isinstance(c, Abstained):
            # **A STEP NOBODY ASKED IS NOT A STEP THAT FAILED** (C5-5).
            # Without this line U5's structural skip would route EVERY
            # card in the system to `triage_review` forever — the model
            # answering perfectly, the queue filling with cards nothing
            # is wrong with, and the §5.1a floor's inbox crying wolf on
            # every report. A REAL abstention still returns True on the
            # very next line; only the never-asked one is passed over.
            if _structurally_skipped(c):
                continue
            return True
        if isinstance(c, U2Classification):
            # ASKED OF THE RELEASE, not quoted from it. This read
            # `c.leaf == "unknown"` — a vocabulary hardcoded one file
            # after `contracts.py` had explicitly refused to hardcode it,
            # and deciding whether a card reaches a person. Taxonomy law
            # 3 says why `routing` is the column to ask: "owner is
            # downstream — the graph routes the class". A class the
            # graph cannot route has to reach somebody.
            if (not routes_to_a_team(leaves, c.leaf)
                    or c.confidence < BUDGETS["min_confidence"]):
                return True
        if isinstance(c, U3Resolution) and _ambiguous(c):
            return True
    return False


def _ambiguous(u3: U3Resolution) -> bool:
    """§5.1's U3 gate, computed from the RANKED candidates.

    `no_match` is the honest declination and routes. So does an EMPTY
    candidate list without `no_match`: a step that resolved nothing and
    would not say so is the "guessed entity" case read from the other
    side. Otherwise the gate is the top-1/top-2 gap.
    """
    if u3.no_match or not u3.candidates:
        return True
    ranked = sorted(u3.candidates, key=lambda c: c.rank)
    if len(ranked) == 1:
        return False
    return (ranked[0].score - ranked[1].score) < BUDGETS["min_candidate_gap"]


def _may_be_in_danger(claims: dict) -> bool:
    """C5-6's *"the person may be in danger"*, resolved from the claims
    U6's round ACTUALLY has — three ratified contract fields, no fourth
    predicate invented.

    **WHAT IT DECIDES CHANGED ON 2026-08-20; WHAT IT MEANS DID NOT**
    (council 6 ruling 1 + `A46-RAT 2026-08-20`). It used to decide
    whether U6's whole step was refused. It now decides whether the
    pass seals `clarify_responder_only` — the record's statement that
    the drafted question is the RESPONDER's and may never go back to the
    reporter. Every word below about WHERE THE LINE IS still governs,
    which is why the predicate is untouched: the danger set is the same
    set, and the argument for its edges is the same argument. Read the
    paragraphs about "silencing the clarify question" as the history
    they are — nothing is silenced now.

    U6 runs in round 3, so by the time it answers the card carries U1
    (round 1, or the pass would have gated) and U2·U3·U4·U5 (round 2).
    Exactly three of those fields are about danger, and each is quoted
    from the contract that defines it:

    * **`U1.emergency_like`** — `contracts.U1Relevance`: *"recall-biased
      toward 911 by §5.1a's floor"*. This IS the "someone is in danger
      now" determination; nothing else in the DAG is.
    * **`U4.urgency in {urgent, critical}`** — the ratified enum's top
      two bands. `critical` is someone in danger or cut off from where
      they must be, now; `urgent` is someone being harmed today —
      cannot get in, **cannot get out**. A stairwell is `urgent` before
      it is anything else.

    `urgency == "elevated"` is deliberately OUT: the enum's own meaning
    is "degrading someone's day and will get worse if it waits", which
    is not danger, and taking it would silence the clarify question on
    the ordinary majority of cards.

    **`U4.safety_adjacent` WAS IN THIS PREDICATE AND THE GOLDEN CASE
    THREW IT OUT.** It reads *"a person's safety is anywhere NEAR
    this"*, its own ratified instruction is *"lean toward true … when
    you cannot tell, mark it true"*, and it exists to answer a
    DIFFERENT question — Q-38's carve-out, whether a notice may override
    a member's routine opt-out. Taking it as danger looked defensible
    on the words ("may" is a doubt word) and was measured false in one
    run: `golden/aspen_elevator.json` is a stopped lift with a person
    in a wheelchair waiting, `safety_adjacent: true`, `urgency:
    elevated` — and it refused *"How long has the elevator been out?"*,
    which is a kind and useful question to a person who is not in a
    stairwell at all. The committed case routed `triage_review` against
    an expected `continue`. A predicate that silences the ratified
    clarify voice on most of the board is not the ruling; it is the
    ruling over-read. The line is danger, not proximity to safety.

    **AN ABSTAINED U4 READS AS "NOT DANGER", AND THAT IS A RULING NOW —
    NOT A RESIDUE.** Founder ruling **P-3**, `A40-PROMPT-RAT 2026-08-15`:
    the reading stays NARROW. `getattr` yields False for a step that
    never answered, so a pass whose U4 failed still permits a drafted
    question, and that is the settled behaviour rather than an unclosed
    fork.

    **WHY THE WIDE READING WAS REFUSED, in his own terms.** It would
    silence the clarify question on EVERY degraded pass — a behaviour
    nobody ruled, costing the reporter a useful question on exactly the
    cards where the machine is already weakest. The exposure of the
    narrow reading is bounded and measured: U1 abstaining gates the pass
    before U6 runs at all, so the only reachable case is U4 abstaining,
    which already marks the pass degraded and routes the card to a named
    human who sees the drafted question before it is ever approved.

    **AND THE `person_implicating` PRECEDENT IS NOT THE SAME SHAPE**,
    which is why it does not govern here. There, `None` decides a SHIELD
    with no human in the loop, so it must fail safe on its own; here a
    named human approves every clarify send, and the fail-safe is the
    person, not the predicate.
    """
    u1, u4 = claims.get("u1"), claims.get("u4")
    return bool(getattr(u1, "emergency_like", False)
                or getattr(u4, "urgency", None) in ("urgent", "critical"))


def _no_question_when_they_may_be_in_danger(claims: dict) -> bool:
    """**THE SUCCESSION, AND THE OLD RULING IS KEPT WHOLE AS HISTORY.**

    *THE RULING THIS SEAM WAS BUILT FOR (C5-6, `A40-PROMPT-RAT
    2026-08-14`), verbatim:* **"one question or none; and `null` — ask
    nothing — when the person may be in danger. A clarifying question is
    the wrong act for someone in a stairwell."** Under it this function
    ABSTAINED THE WHOLE U6 STEP — `invalid_output`,
    `failure_kind="clarify_under_danger"` — whenever a `drafted_question`
    came back on a card carrying a danger signal.

    **SUPERSEDED by THE SIXTH COUNCIL's ruling 1 + `A46-RAT 2026-08-20`**
    (vault records `1_Truth/decisions/2026-08-20-council-6-the-stop-
    resolved.md` and `.../2026-08-20-A46-two-sentences.md`). His ratified
    sentence, now seated in U6's prompt text: *"Always draft the single
    most useful clarifying question for the responder's packet — even
    when danger means it must never be sent to the reporter. The question
    travels with the card to the human who is coming; it never goes back
    to the person who may be in danger."*

    **SO THE REFUSAL INVERTS.** A drafted question on a danger-carrying
    card is now LAWFUL AND REQUIRED: the human walking toward a stairwell
    should arrive knowing what to ask. Refusing the step would throw away
    the very thing the ruling exists to produce — and it threw the
    `missing` list away with it. What danger forbids is one specific act,
    and it is not this layer's: **the SEND back to the reporter.**

    **WHAT THIS FUNCTION DOES NOW, AND WHY IT IS A FACT AND NOT A
    REFUSAL.** It answers one question about a finished pass — *does this
    card carry a question that may never go back to the person who
    reported it?* — and `_seal_pipeline` writes the answer into the
    pass's own unerasable event as `clarify_responder_only`. The claim is
    untouched: the machine never rewrites the mind's answer, which was
    always this seam's own law (nulling the field would have the operator
    reading a U6 claim that looks like the model had nothing to ask — a
    different and false statement).

    **THE NAME IS KEPT ON PURPOSE.** Four corpus cases and the
    ratification sheet cite this function BY NAME, and under the new law
    it still reads true — no question goes to them when they may be in
    danger. Only the layer that enforces it moved.

    **AND THE BOUNDARY IS WITNESSED WHERE IT CAN ACTUALLY BE CROSSED.**
    No send, notify or compose path consumes `drafted_question` today —
    measured, not assumed — and
    `test_pipeline.test_NO_SEND_PATH_MAY_CONSUME_the_drafted_question`
    holds that true. The day a clarify send is built, that witness reds
    and its builder meets this law before the wire does.
    """
    u6 = claims.get("u6")
    return bool(getattr(u6, "drafted_question", None)
                and _may_be_in_danger(claims))


def _the_graph_release_must_be_the_one_in_force(step, output, in_force):
    """F-8's one line at the U3 seam, and it closes an UNVERIFIED ECHO.

    `U3Resolution.graph_release_ref` exists because §5.1 says *"resolution
    records the graph version used"* — and until now nothing compared it to
    anything. The committed golden case echoed
    `synthetic-campus-ontology/v0` (the ONTOLOGY id) while the graph
    release in force was `meridian-ridge-graph/v0`, and every gate was
    green: an unerasable row recording which graph a resolution was made
    against, recording the wrong one.

    **THE REFUSAL SHAPE IS THE NEIGHBOURS', NOT A NEW ONE.**
    `parse_response` already refuses a U2 leaf outside the ratified release
    with `invalid_output`, and `_no_question_when_they_may_be_in_danger`
    refused a U6 answer the same way until council 6 ruling 1 inverted it
    (`A46-RAT 2026-08-20` — the sibling now records a fact instead). Both
    were verdicts ON THE ANSWER — not facts about the wire, the runner or
    the budget — and both are excluded BY NAME from §5.1a(iv)'s outage
    set, which is right here too: a model naming the wrong release is not
    a provider outage and must not floor an LEP card.

    **THE ECHOED VALUE IS NOT REPEATED INTO `detail`**, for the reason
    `parse_response` gives when it refuses an invented leaf: those are
    model-authored bytes ~~and this module has nowhere shreddable to keep
    them~~. **THE SECOND CLAUSE IS STALE AND IS STRUCK RATHER THAN LEFT
    TO AGE:** 0124 built the shreddable home, and `detail` reaches it
    whenever a run's ancestry resolves to one slice. `parse_response`
    carries the reason that survives — a model-chosen string would be
    present or gone depending on an ancestry the operator cannot see. The
    release IN FORCE is ours and is named instead, which is the half an
    operator actually needs.

    **`in_force is None` SKIPS, and that is not a hole.** An unseeded
    campus has no graph to verify against; `spend.py`'s law for a missing
    ceiling row is the same one — *"the absence of a rule is not a rule"*
    — and the campus list U3 was shown was empty, so the pass reaches an
    operator through §5.1's ambiguity gate anyway.
    """
    if step != "u3" or isinstance(output, Abstained) or in_force is None:
        return output
    if output.graph_release_ref == in_force:
        return output
    return Abstained(
        cause="invalid_output", failure_kind="graph_release_mismatch",
        detail="U3 named a graph release that is not the one in force "
               f"({in_force!r}); a resolved entity is only meaningful "
               "against the release it was resolved in")


def _an_identifier_must_be_on_the_list(step, output, on_the_list):
    """F-3's one line at the U8 AND U3 seams — the SECOND unverified echo.

    His ratified U8 text (A40-PROMPT-RAT 2026-08-15) is unambiguous:
    *"affected_entities — identifiers from the campus list given to you
    above, copied exactly … **Never an identifier that is not on the
    list.**"* `U8ImpactHypothesis.affected_entities` is a bare
    `list[str]`, so until this seam existed the ruling was a WISH: a
    model could seal `bldg-phantom` into `spine.ai_runs` — a row that
    forbids repair — with every gate green.

    **U3 CARRIES THE SAME WOUND UNDER WORDS EVEN PLAINER, AND IT IS
    GRAVER — SO IT IS THE SAME FUNCTION, NOT A SECOND ONE.** His U3 text,
    ratified in the same sitting: *"'entity_ref' copied CHARACTER FOR
    CHARACTER from the list … **NEVER INVENT AN IDENTIFIER.** If the
    report names something that is not on the list … that thing does not
    exist for you … A wrong identifier here sends real people the wrong
    instructions about the wrong place."* `EntityCandidate.entity_ref` is
    a bare `str(min_length=1)`, and F-8 verified U3's RELEASE while
    leaving U3's ENTITIES unchecked one field over. **THE ASYMMETRY RUNS
    THE WRONG WAY:** U8's radius is bounded (nothing routes on it), but
    `walk.py` hands U3's TOP-RANKED `entity_ref` straight to
    `route_card`, where — `corpus_harness.phantom_entities` measured this
    and said it in these words — a phantom "matches NO edge, finds NO
    people … a routing exception or an empty audience". Silence, on the
    step that decides who is told. One law, one home: the two steps
    differ only in WHICH FIELD holds the ids, and a second function would
    be a second place for the law to drift from itself.

    **THE 17 WITNESSES THAT STOOD ON PLACES THAT DO NOT EXIST.** This arm
    was built, driven and BACKED OUT once under E19.7, because it turns
    **17 existing tests across `test_pipeline`, `test_taxonomy`,
    `test_provider` and `test_walk_front`** red: their shared fixtures
    resolved U3 to ids migration 0032 never seeded —
    `asset-elev-aspen-2`, `building:aspen-hall`, `building:aspen-annex`,
    and the bare placeholders `a` and `b` in two rank-ordering witnesses
    (the seeded pair is `bldg-aspen` / `bldg-cedar`; the seeded lift is
    `asset-elev-aspen-3`). `test_walk_front`'s own docstring called its
    fixture *"MATCHED to the seeded campus"*; it was not, and every gate
    was green over it for weeks. That is the corpus campaign's cured
    defect — *"the three phantom node ids → 0032's real nodes, and NOT
    hygiene"* — living on OUTSIDE `corpus/`, which is exactly where its
    guards could not look. The dedicated pass that followed repaired the
    fixtures to seeded ids and touched NO assertion: all 17 failures were
    `route`/`degraded`/`causes` verdicts, and not one assertion had ever
    pinned a phantom id — so nothing was loosened, deleted or skipped,
    which is what E19.7 was holding the line for. Two of the repairs were
    load-bearing in the other direction: `near_tie` and
    `answers_but_declines` need U3 to ANSWER and decline to resolve, and
    a phantom pair makes it ABSTAIN instead — green for the wrong reason,
    witnessing nothing.

    **THE LIST IS THE ONE THE MODEL WAS SHOWN, NOT "THE DATABASE".** The
    comparison is against `prompts.campus_list` read for the same release
    `run_pipeline` already holds for F-8, which is the same module and the
    same reader that pastes those ids into U3's slot and U8's list — so
    the ids the model is given and the ids the seam demands back can never
    be two different answers (F-8's own rule, applied one step over). It is
    also the quarantine-filtered `graph.nodes` VIEW rather than the base
    table, so a quarantined node the model was never shown cannot be
    smuggled back in as lawful.

    **U3's RELEASE IS CHECKED FIRST, AND THE ORDER IS LOAD-BEARING.**
    `_the_graph_release_must_be_the_one_in_force` runs one line above, so
    a U3 that resolved against the WRONG release abstains under
    `graph_release_mismatch` and never reaches this test. That is the
    honest word for it: ids checked against a list built from a release
    the model was not answering in would be a membership verdict on the
    wrong campus.

    **AND THERE IS NO `is None` SKIP HERE, WHICH IS THE ONE PLACE THIS
    PARTS FROM F-8.** F-8 skips an unseeded campus because a missing
    release gives it *nothing to compare against*. This has something: an
    EMPTY list is a real answer, the model was shown it, and his text's
    rule against it is exact — nothing is on an empty list, so the honest
    reply is `[]`. Skipping would leave the phantom hole wide open on
    precisely the campus least able to notice.

    **SHAPE DECIDES FIRST; MEMBERSHIP DECIDES THE REST — AND THE ORDER
    WAS THE OTHER WAY ROUND, WHICH WAS A HOLE** (the re-door's b47667c
    F1, LIVE on main until 0111). This paragraph used to read *"an
    address or a telephone number is refused by the membership test alone
    — neither is on any campus list"*, and that sentence was FALSE.
    `graph_nodes.node_id`'s only law was `^[!-~]{1,64}$` (0045), so
    `mallory.witness@example.edu` and `+1-555-0142` were LAWFUL node ids;
    releases are DOCUMENT-DERIVED (0032's provenance is a facilities-plan
    PDF), so one arriving in a release is not a fantasy. Seeded in the
    release in force, such an id renders into the U3/U8 prompts, the
    model echoes it back as rank 1, **membership PASSES**, and the shape
    test — running over `unknown` only — never looked at it. The pass
    sealed `route='continue'` and a way to reach a person reached
    `route_card` as a claim in a table that forbids repair.

    So the shape is asked FIRST and of EVERY ref the model handed back.
    **Membership cannot launder a person.** What it costs is a lawful
    node id that happens to look like an address, and after 0111 the
    graph refuses to hold one: its CHECK refuses `@`, the phone shape
    family, `555-01xx` and the dialling schemes (`tel:` `sms:` `mailto:`
    `callto:`) at the source. The two laws are written to agree, and
    the agreement is not assumed here: this seam refuses the shape
    whatever the graph holds, so a release that predates 0111 — or any
    shape the CHECK's regexes miss that `pii.addresses_a_person` names —
    is caught at the answer even when it was lawful at the source. The
    WORD still matters —
    `unknown_entity` reads as a resolution miss, and a record that files
    §5.1's *"never a recipient list"* under "typo" is how nobody learns
    the door is open.

    **THE FICTIONAL EXEMPTION IS DELIBERATELY NOT APPLIED**, and that is
    why this reads `pii.addresses_a_person` (the shape — `PHONE`, the
    `tel:`/`sms:` schemes and the register's own seven-digit form) rather
    than `pii.non_fictional_pii` (the shape MINUS the register).
    `@example.edu`
    and `555-01xx` are the only person-shapes this system may hold, so
    they are the only ones its own corpus and its own model runs can
    produce; a check that exempted them would be a check that can never
    fire. `_groups_are_not_people` refuses the fictional register on the
    sibling field for the same reason — its own witness is
    `j.okonkwo@example.edu`. `affected_entities` cannot borrow the REST of
    that validator: its digit-and-hyphen clause exists because a GROUP
    must never read like an identifier, and here an identifier is the
    lawful content — `asset-elev-aspen-3` is the answer, not the offence.
    On U3 the same word carries further: `entity_ref` is one step from
    `route_card`, so an address there is a way to reach a person sitting
    in the field that decides who is reached.

    **AND IT CANNOT LIVE IN THE CONTRACT, FOR TWO MEASURED REASONS.**
    `contracts.py` is db-blind — it never sees a campus list — so the
    membership half is not expressible there at all (`_no_question_when_
    they_may_be_in_danger` gives the same reason for the same seam). And
    `parse_response` collapses EVERY `ValidationError` to
    `Abstained(cause="invalid_output", detail="N field(s) off contract")`
    with **`failure_kind=None`** — so a validator raise seals a law-
    refusal as an anonymous schema failure, which is the exact thing
    `failure_kind` was minted to prevent ("what keeps the unerasable row
    from reading like an ordinary schema failure"). One home, two named
    kinds, both written where a kind can be written at all.

    The refusal shape is the neighbours': `invalid_output` +
    `failure_kind`, a verdict ON THE ANSWER — excluded BY NAME from
    §5.1a(iv)'s outage set, which is right here too: a model naming a
    place that does not exist is not a provider outage and must not floor
    an LEP card.

    **AND THE CAVEAT ON THAT SENTENCE, STATED RATHER THAN LEFT TO BE
    DISCOVERED** (the re-door's b47667c F3). `invalid_output` is excluded
    from the outage set BY CAUSE — `card_triage_signals` (0018) matches
    causes, and this is not one of them — but the abstention still COUNTS
    in `steps_degraded`, and that count has its own §5.1a(iv) floor at
    FOUR. So three transport failures plus one phantom-id refusal do
    floor an LEP card, on a pass where only three steps met a provider.
    **The count is left alone deliberately, and the maker names why**:
    the two directions are not symmetric. Over-counting floors a card —
    it reaches a NAMED HUMAN sooner, which is the direction §5.1a fails
    toward on purpose. Under-counting would leave a card whose model
    answered four steps badly sitting in the automatic lane, and a pass
    with four refused steps IS a degraded pass whatever refused them. The
    `steps_degraded` list is also SEALED into the pipeline event, so
    thinning it would change what an unerasable row says about a pass
    that really did degrade. The honest cure for a false floor is the
    floor's own reading, and that is 0018's to make, not this seam's.

    **The offending ids are NOT echoed into `detail`** —
    model-authored bytes ~~, and this module has nowhere shreddable to
    keep them~~ (`parse_response`'s rule for an invented leaf, whose
    second clause 0124 retired: the home exists, and the reason that
    survives is that a model-chosen string would be present or gone
    depending on an ancestry the operator cannot see). The SIZE of the
    list we showed is ours and is named instead, which is the half an
    operator actually needs: `0` says the campus was never seeded, and
    any other number says the model was shown a list and went outside it.
    """
    if step not in ("u3", "u8") or isinstance(output, Abstained):
        return output
    refs = ([c.entity_ref for c in output.candidates] if step == "u3"
            else output.affected_entities)
    # **THE SHAPE TEST RUNS OVER EVERY REF, NOT OVER THE REFUSED ONES.**
    # It read `unknown` alone, on the premise one line up that an address
    # is refused by membership anyway — and that premise was FALSE:
    # `graph_nodes.node_id`'s only law was `^[!-~]{1,64}$` (0045), so
    # `mallory.witness@example.edu` was a LAWFUL node id, and a release is
    # document-derived (0032's provenance is a facilities-plan PDF). Seed
    # one, have the model echo it back, and membership PASSED — the shape
    # half never ran, the pass sealed `route='continue'`, and a way to
    # reach a person rode into `route_card` as a CLAIM. **MEMBERSHIP
    # CANNOT LAUNDER A PERSON**, so the shape is asked first and of
    # everything. 0111 refuses these ids at the graph's own source; this
    # is the same law where the model's answer arrives.
    person = [e for e in refs if addresses_a_person(e)]
    if person:
        return Abstained(
            cause="invalid_output", failure_kind="entity_addresses_a_person",
            detail=f"{step.upper()} named {len(set(person))} identifier(s) "
                   "shaped like a way to REACH A PERSON — an address, a "
                   "telephone number or a dialling URI. §5.1: a U-step "
                   "claim is never a recipient list, and `entity_ref` is "
                   "one step from `route_card`; being ON the campus list "
                   "does not make one lawful")
    unknown = [e for e in refs if e not in on_the_list]
    if not unknown:
        return output
    return Abstained(
        cause="invalid_output",
        failure_kind="unknown_entity",
        # `len(set(...))` and not `len(...)`: a model that echoed one
        # phantom three times put "3 identifiers" into a row that can
        # never be repaired, and an operator reads that as three places
        # (f89d4c7 F-3).
        detail=f"{step.upper()} named {len(set(unknown))} identifier(s) that "
               f"are not on the campus list it was shown ({len(on_the_list)} "
               "places and things); an entity this campus does not have "
               "resolves to no edge and no people")


def _gated(claims: dict) -> bool:
    u1 = claims.get("u1")
    return not (u1 is not None and not isinstance(u1, Abstained)
                and u1.campus_relevant)


@contextlib.contextmanager
def _card_lease(conn, tenant_id: str, card_id: str):
    """§5.3's create LEASE, applied to the understand pass: **one writer
    per card, ACROSS CONNECTIONS.**

    **THE SCOPE IS SAID EXACTLY, BECAUSE "EVER" WAS TOO STRONG.** A door
    measured it: `pg_try_advisory_lock` is SESSION-scoped and
    **re-entrant**, so two threads sharing ONE connection are both
    granted, and a nested lease's inner release frees nothing. The
    witness uses two connections, so that shape is unwitnessed here — it
    is named instead of implied. Two passes on one connection would in
    any case interleave their statements on a psycopg connection that
    serialises them, which is a larger problem than this lock: the lease
    excludes CALLERS, and a caller that hands one connection to two
    passes has already lost the ordering this exists to protect.

    A door measured what its absence costs: two `run_pipeline` calls on
    one card, separate connections, both ran to completion — **sixteen
    provider calls and TWO sealed outcomes for one card**, in a store
    that forbids repair. The CAS in `enter_understanding` is atomic for
    the TRANSITION and provides no mutual exclusion; the `FOR UPDATE` it
    replaced at least serialised a transactional caller, and the cure
    removed the lock without replacing what it was doing.

    **SESSION-SCOPED, NOT TRANSACTION-SCOPED.** `pg_advisory_xact_lock`
    would hold a transaction open across all eight model calls — the
    exact cost a door measured against the old `FOR UPDATE`, and the
    reason it went. This lock lives on the connection and is released in
    a `finally`.

    **TRY, NEVER WAIT** — `worker.py`'s rule, and it binds harder here.
    A pass may legitimately run 30s+ per step, so a waiter has no bound;
    a client that died mid-pass would freeze every later attempt on that
    card behind an untimed lock. Refusing loudly is the honest failure.

    **`hashtextextended`, NOT `hashtext`, and the difference matters.**
    `damper.py` uses `hashtext` (int4) and says collisions are "harmless
    to correctness" — true THERE, because it WAITS, so a collision costs
    two unrelated keys a serialisation. Here the semantics are TRY, so a
    collision would REFUSE a pass on an unrelated card. Sixty-four bits
    make that vanishing rather than merely unlikely. Copying the
    neighbouring idiom without its precondition would have imported a
    spurious-refusal bug on the safety path.

    Sequential re-runs are unaffected: the lease excludes CONCURRENT
    passes only, so a degraded run followed by a re-run still works.
    """
    # **AUTOCOMMIT IS A PRECONDITION, ENFORCED AT THE DOOR.** A door
    # measured what happens without it, on psycopg3's DEFAULT
    # (non-autocommit) connection: the acquire opens an implicit
    # transaction, any SQL error inside the pass poisons it, and the
    # `finally`'s unlock then raises — the lock LEAKS and **every later
    # lawful pass on that card from any other connection is refused
    # forever**, which is the exact freeze TRY-not-WAIT was chosen to
    # avoid. Only closing the connection recovers; a pooled connection
    # carries it.
    #
    # The obvious cure — roll back before unlocking — DOES NOT WORK, and
    # I measured that too: psycopg raises `Explicit rollback() forbidden
    # within a Transaction context` as the exception unwinds through
    # `_seal_pipeline`'s own `conn.transaction()`, so the unlock still
    # never runs. Rather than fight that bookkeeping with a raw
    # `ROLLBACK` — which desynchronises psycopg's own state on a
    # connection the caller keeps — the precondition is stated and
    # enforced, the way `read_queue` refuses a non-IDLE connection.
    #
    # This costs a caller nothing real: the pass manages its own
    # transactions explicitly (§5.7's atomic seal is a `conn.
    # transaction()` block), which is the autocommit pattern, and every
    # caller in this repo already connects that way.
    # **BOTH LEGS, AND THE SECOND ONE ALMOST REPLACED THE FIRST.** The
    # original check tested `conn.autocommit` alone, and a door measured
    # that this is not the WHOLE hazard: an AUTOCOMMIT connection whose
    # caller has opened a transaction passes it, poisons on the first
    # error, leaks the lock (1 held), and then refuses every later lawful
    # pass on that card from any connection until it is closed — verbatim
    # the freeze this comment says the precondition prevents. The comment
    # even named the right model — "the way `read_queue` refuses a
    # non-IDLE connection" — and `_refuse_a_busy_connection` was factored
    # out in the SAME COMMIT, one file over. The lease had copied the
    # intent and not the check.
    #
    # **MY FIRST CURE THEN SWAPPED ONE FOR THE OTHER, WHICH IS THE SAME
    # DEFECT WEARING THE CURE'S CLOTHES.** `transaction_status != IDLE`
    # alone lets a NON-autocommit connection through while it is still
    # idle — and the paragraph above records, from measurement, exactly
    # what that connection then does: the acquire opens the implicit
    # transaction, the first error poisons it, the `finally`'s unlock
    # raises, the lock leaks. The existing witness for that caught me;
    # under v1.20 taking it green by deleting it would have been a
    # campaign P0. **Neither leg implies the other**, so both are asserted
    # and each is named in the message it raises.
    # One spelling: PostgreSQL reads a UUID in capitals as the same card.
    tenant_id, card_id = map(_canonical_tenant_id, (tenant_id, card_id))
    busy = conn.info.transaction_status != pq.TransactionStatus.IDLE
    if not conn.autocommit or busy:
        raise ValueError(
            "the understand pass needs an AUTOCOMMIT, IDLE connection "
            f"(autocommit={conn.autocommit}, idle={not busy}): it manages "
            "its own transactions (§5.7), and EITHER an implicit "
            "transaction opened by a non-autocommit connection OR one the "
            "caller opened makes the card LEASE unreleasable on error — "
            "the lock would survive and refuse every later pass on this "
            "card until the connection is closed")
    key = f"understand:{tenant_id}:{card_id}"
    with conn.cursor() as cur:
        cur.execute("SELECT pg_try_advisory_lock(hashtextextended(%s, 0))",
                    (key,))
        if not cur.fetchone()[0]:
            raise ValueError(
                f"an understand pass is already running on card {card_id!r} "
                "— §5.3's create LEASE is one writer per card, ever; a "
                "second concurrent pass would seal a second outcome into a "
                "store that cannot repair it")
    try:
        yield
    finally:
        # The connection is autocommit by precondition (checked above),
        # so this unlock cannot be stranded behind a poisoned
        # transaction. That precondition is the cure; a rollback here is
        # not, and the comment above the check records why.
        with conn.cursor() as cur:
            cur.execute(
                "SELECT pg_advisory_unlock(hashtextextended(%s, 0))", (key,))


def _round_prompts(prompts, steps, claims: dict) -> dict[str, str]:
    """The prompts for ONE round, PII-checked before any of them moves.

    **§5.1'S INPUT COLUMN NAMES THE CARD, NOT THE REPORT.** U6 takes
    *"Card so far"*, U7 *"Card + graph slice"*, U8 *"Card + dependency
    edges"* — and the seam could not deliver the first of those. All
    eight prompts were built before U1 ran (the missing-prompt check and
    the PII precondition both wanted the whole dict up front), so round
    3 was STRUCTURALLY BLIND: a model drafting the work-order packet
    could not see what the classification found, and one asked to
    hypothesise impact could not see which entity was resolved. No
    prompt text can cure that; the seam has to carry it.

    So a prompt source may be a CALLABLE `(step, card_so_far) -> str`,
    asked at the top of each round with every claim the PRIOR ROUNDS
    committed. **Prior ROUNDS, never siblings** — §5.1's DAG runs
    U2·U3·U4·U5 in parallel, so no step in a round can see another's
    answer, and a seam that implied otherwise would be describing a
    different machine. A plain `{step: prompt}` dict is the older shape
    and stays lawful: it is read, never asked.

    **THE PII PRECONDITION MOVES WITH THE BUILD AND LOSES NOTHING.**
    `assert_no_person_data` exists so no prompt reaches `call` carrying
    real person-data, and a prompt built FROM A PRIOR STEP'S OUTPUT can
    carry it forward — a model's paraphrase of a report is new bytes
    (W5-1), and no up-front check could ever have seen them. So the
    check fires HERE, on every prompt of the round, immediately before
    that round is submitted. A dict source is checked here too, on top
    of its own up-front precondition: one line is the wall, rather than
    two call sites that have to keep agreeing.

    **THE RESIDUE'S HISTORY, TOLD STRAIGHT (the R-1 door's B1).** For a
    dict source the precondition still raises before
    `enter_understanding` and the card never leaves `received`
    (`test_pii`'s load-bearing witness). For a CALLABLE source, a dirty
    prompt built in round 2 or 3 raises mid-pass — which STRANDED the
    card when this paragraph was first written (the third door's P2-1),
    was CURED 2026-08-15 by F-11 (`run_pipeline`'s except-BaseException
    lands every in-pass raise in `triage_review`, witnessed by
    test_pii's later-round leg), and a first R-1 cut then re-told the
    stale version as if this arc had cured it. What R-1 actually covers
    is the CRASH-strand — process death where no except runs, a failed
    best-effort landing, the seal/advance gap (recovered narrowly per
    walk.py's own ruling) — retried or recovered by the beat and timed
    by the waiting clock. What is NOT traded away is the thing the
    guard is for — no prompt reaches the model unchecked.
    """
    if callable(prompts):
        built = {}
        for step in steps:
            # **A DEEP COPY, NOT `dict(claims)` (the re-door's c9f0232 F6,
            # 2026-08-21).** `dict()` is a SHALLOW copy: the builder got the
            # very objects the seal was taken from and the route is computed
            # from afterwards, so a buggy or hostile builder could make the
            # ROUTE disagree with the unerasable RECORD — mutate `u1`'s
            # `campus_relevant` and the card walks to `continue` while the
            # sealed row says a human was owed it. The models are `frozen`
            # now, which refuses the rebinding; this refuses the reach
            # itself, including into a claim's LIST fields (`u3.candidates`,
            # which `_ambiguous` ranks). A builder may read the round's
            # claims; it may not hold them.
            text = prompts(step, copy.deepcopy(claims))
            if not isinstance(text, (str, Prompt)) or not text:
                raise ValueError(f"no prompt for step(s) {[step]!r}")
            built[step] = text
    else:
        missing = [s for s in steps if s not in prompts]
        if missing:
            raise ValueError(f"no prompt for step(s) {missing!r}")
        built = {s: prompts[s] for s in steps}
    assert_no_person_data(_pii_view(built), [])
    return built


def _pii_view(prompts) -> dict[str, str]:
    """Every STRING a prompt source would put on the wire, labelled.

    **THE SYSTEM TURN IS COVERED TOO, AND THAT IS NOT AUTOMATIC.**
    `assert_no_person_data` walks a `{label: str}` map; a `Prompt` is a
    two-string tuple, so the split would have handed it an object with
    no `.encode` — and the shape that raises loudly at least fails
    honestly, while a `str()` of it would have "checked" a repr and
    passed anything. Both halves are checked, under labels that name
    WHICH half, so the exception still says where without ever echoing
    the value.

    ONE flattening, read by both checks — `_run_pass`'s up-front
    precondition on a dict source and this per-round one — rather than
    two that have to keep agreeing about what a prompt is.
    """
    flat: dict[str, str] = {}
    for step, text in prompts.items():
        if isinstance(text, Prompt):
            flat[f"{step}.system"] = text.system
            flat[f"{step}.user"] = text.user
        else:
            flat[step] = text
    return flat


def run_pipeline(conn, *, tenant_id: str, card_id: str, call,
                 prompts: dict[str, str] | Callable[[str, dict], str],
                 input_refs: list[str],
                 model_for: Callable[[str], tuple[str, str]],
                 taxonomy_release: str,
                 health: ProviderHealth | None = None,
                 provider: str | None = None,
                 graph_release: str | None = _READ_THE_GRAPH_RELEASE) -> dict:
    """Run §5.1's three rounds under the card's LEASE. Returns what was
    gathered, as claims.

    `model_for` is REQUIRED and every step's prompt must exist. Both had
    silent defaults, which wrote `("fake-model","v0")` and
    `sha256(b"")` into `spine.ai_runs` — a table that is
    immutable-at-rest, so a caller who forgot either sealed a permanent
    falsehood into the row §6.6 and AC-9 make the answer to "what did
    the system know about card X at time T?".

    `prompts` is EITHER the whole `{step: prompt}` dict (built before the
    pass, blind by construction) OR a callable `(step, card_so_far) ->
    str` asked at the top of each round — §5.1's "Card so far".
    `_round_prompts` carries both, and the PII precondition that binds
    them.

    `provider` (0105, D-094) is the `router.PROVIDERS` key `call` was built
    for, sealed into `ai_runs.provider` on every step of the pass. It
    travels BESIDE `model_for` rather than inside it because it is a fact
    about the CALL, not about a step: one `build_call` serves the whole
    pass, and `model_for` keeps the `(model_id, model_version)` shape every
    caller and `_seal`'s loud unpack rely on. `None` seals NULL — the
    legacy/history shape — and is never back-filled.

    Each returned claim records its evaluated fields, including defaults.
    A U6 draft is observed only if the answer supplied the field.
    """
    with _card_lease(conn, tenant_id, card_id):
        pass_state: dict[str, Any] = {
            "intake_distress": False,
            "landed": False,
            "claims": {},
        }
        try:
            result = _run_pass(conn, tenant_id=tenant_id, card_id=card_id,
                               call=call, prompts=prompts,
                               input_refs=input_refs, model_for=model_for,
                               taxonomy_release=taxonomy_release, health=health,
                               provider=provider, graph_release=graph_release,
                               _pass_state=pass_state)
        except BaseException as exc:      # noqa: BLE001 — landed, then re-raised
            _land_for_a_human(
                conn, tenant_id, card_id, type(exc).__name__,
                intake_distress=pass_state["intake_distress"],
                landed=bool(pass_state.get("landed")),
                claims=pass_state["claims"])
            raise
    # Sealed, routed and released. The annotation changes no field, no JSON
    # and no comparison; it lets a copy of this result say what a compact
    # record of it cannot. It goes on this pass's own copy: a claim can be
    # the very value the caller's provider returned, and an earlier
    # observation of that value must keep meaning what it meant.
    for step, claim in list(result["claims"].items()):
        if isinstance(claim, (Abstained, *CLAIM_TYPES.values())):
            claim = claim.model_copy(deep=True)
            fields = type(claim).model_fields.keys()
            if isinstance(claim, U6MissingInfo) and "drafted_question" not in claim.model_fields_set:
                fields = fields - {"drafted_question"}
            claim._evaluated_fields = EvaluatedFields(fields)
            result["claims"][step] = claim
    return result


def _land_for_a_human(conn, tenant_id, card_id, why: str,
                      *, intake_distress: bool = False,
                      landed: bool = False,
                      claims: dict[str, Any] | None = None) -> dict:
    """**A PASS THAT DIED MID-FLIGHT MUST NOT LEAVE THE CARD STRANDED.**

    F-11, and the third door's P2-1 with it — ONE guard, because both are
    the same defect reached by different doors. `enter_understanding`
    commits the card to `understanding` (autocommit) before anything below
    it can fail, and two things below it can:

      * `load_release` on an unratified release — *"off its start state,
        never in `triage_review`, absent from the §5.1a floor queue, with
        no event and no signal"*, this module's own words, measured by a
        door and open since;
      * `_round_prompts` on a CARD-SO-FAR source — the PII precondition
        cannot run up front when a prompt does not exist until its round,
        so a dirty prompt raises mid-pass. `test_pii` pinned that stranding
        as a named residue rather than a cure.

    A stranded card is the worst state this pipeline can produce: it is not
    on `received`, so nothing re-runs it; it is not in `triage_review`, so
    `triage_order` — the §5.1a floor's queue — has never heard of it. The
    report reached us and then left the board. **Silently**, which is the
    part that makes it a safety defect rather than a bug.

    **THE CURE IS THE SHAPE THE SPEND GATE ALREADY USES**, named in its own
    comment fifty lines down (*"the seal below moves it on to
    `triage_review` rather than stranding it in `understanding` — the very
    trap the unratified-release line above still falls into"*): seal
    `pipeline_degraded`, move the card, put it in front of a person. Not a
    new mechanism — the one that was already right, applied where it was
    missing.

    **AND THE RAISE STILL HAPPENS.** This lands the CARD; the caller still
    receives the exception, because a prompt carrying real person-data is
    *"a bug to fix loudly"* and swallowing it here would trade a stranded
    card for a silent breach. `worker._understand` already catches per card
    and carries the reason out in the beat.

    **BEST-EFFORT BY CONSTRUCTION, AND IT CANNOT LIE.** Suppressed because
    the original exception is the one worth having, and because the landing
    is a compare-and-swap on `understanding`: a card that never left
    `received` (every DICT-source caller, whose precondition raises before
    `enter_understanding`) matches no row, `_seal_pipeline` raises, and the
    whole transaction — the staged event included — rolls back. Nothing is
    recorded about a pass that never started.

    **WHAT IS NOT MINTED HERE.** No `cause` word: all ten mean *the wire
    failed*, *the runner failed* or *a budget stopped us* (the card's own
    landing budget included, since D-135 minted `card_deadline`), and none
    of them means *this pass could not be assembled*. That is P-4's shape
    exactly, and minting the word is HIS act — so the payload names the
    exception's TYPE under its own key and the `cause` list stays empty.
    **FLAGGED, not guessed.** The type name only: an exception's MESSAGE
    can carry row content, and `PersonalDataInPrompt` is value-free by
    design precisely because the rest are not.
    """
    distress = bool(intake_distress)
    sealed_claims = claims or {}
    has_drafted_question = bool(
        getattr(sealed_claims.get("u6"), "drafted_question", None)
    )
    clarify_responder_only = (
        _no_question_when_they_may_be_in_danger(sealed_claims)
        or (distress and has_drafted_question)
    )
    with contextlib.suppress(Exception):
        # Fail-safe under §5.1a (#2471) and A46-RAT: when a pass dies
        # mid-flight after U6 already sealed a drafted question, honor both
        # model-flagged danger (U1/U4) and deterministic intake distress
        # (re-checked under `spine.cards FOR UPDATE` inside `_seal_pipeline`),
        # while never sealing `clarify_responder_only` if U6 drafted nothing.
        sealed_distress = _seal_pipeline(
            conn, tenant_id, card_id,
            "understand.pipeline_degraded", [], [],
            gated=False, route="triage_review",
            clarify_responder_only=clarify_responder_only,
            build_failed=why,
            landed=landed,
            has_drafted_question=has_drafted_question)
        if sealed_distress is True:
            distress = True
    return {"intake_distress": distress}


#: What `conclude_half_read` writes in the place of an exception's type: there
#: was none to catch. By this word it knows its own conclusions.
NOT_CONCLUDED = "ReadingNotConcluded"
#: Card `c` is HALF READ (#3981): a reading put it in front of staff, at the
#: card deadline or by a refusal; no reading left a conclusion of its own, and
#: no person has closed it. `conclude_half_read`'s own conclusion counts until
#: a later reading seals anything after it. By `staging_seq`, never by a clock:
#: whatever the conclusion saw has a lower one, so nothing is concluded twice.
#: Scalar subqueries and not EXISTS, on purpose: each stays a look into
#: `event_staging_card_literal` for this one card, and never becomes a walk
#: over every conclusion of the campus.
HALF_READ = (
    "c.base <> ALL (ARRAY["
    + ", ".join(f"'{b.value}'" for b in sorted(
        TERMINALS | {Base.RECEIVED, Base.UNDERSTANDING},
        key=lambda b: b.value))
    + "]) AND (SELECT 1 FROM spine.event_staging f "
    "WHERE f.tenant_id = c.tenant_id AND f.card_id = c.card_id "
    "AND f.literal IN ('understand.pipeline_completed', "
    "'understand.pipeline_degraded') AND f.payload->>'build_failed' "
    f"IS DISTINCT FROM '{NOT_CONCLUDED}' LIMIT 1) IS NULL "
    "AND (SELECT 1 FROM spine.event_staging l "
    "WHERE l.tenant_id = c.tenant_id AND l.card_id = c.card_id "
    "AND l.literal IN ('understand.card_landed', 'understand.abstained') "
    "AND (l.literal = 'understand.card_landed' "
    "OR l.payload->>'cause' = 'refusal') LIMIT 1) IS NOT NULL "
    "AND (SELECT 1 FROM spine.event_staging n "
    "WHERE n.tenant_id = c.tenant_id AND n.card_id = c.card_id "
    "AND n.literal IN ('understand.card_landed', "
    "'understand.step_completed', 'understand.abstained') "
    "AND n.staging_seq > COALESCE((SELECT max(o.staging_seq) "
    "FROM spine.event_staging o WHERE o.tenant_id = c.tenant_id "
    "AND o.card_id = c.card_id "
    "AND o.literal = 'understand.pipeline_degraded'), 0) "
    "LIMIT 1) IS NOT NULL")


def conclude_half_read(conn, *, tenant_id: str, card_id: str) -> bool:
    """THE CONCLUSION A READING COULD NOT WRITE, BECAUSE ITS WORKER ENDED
    (#3981). True when it was written.

    It says what `_land_for_a_human` says of a pass that died: the machine did
    not answer for this card and a person is needed; no step and no `cause` is
    named. No model is asked, and the card stays where the landing or a person
    put it.

    **THE LEASE SAYS WHETHER A READING IS OVER, NEVER A CLOCK.** A pass holds
    it from before its first step until after its conclusion, however slow the
    model is, and the server frees it when that pass's connection ends. Here it
    is only looked at, never kept, so a reading that begins now is not refused.

    **THE CARD'S ROW IS TAKEN FIRST, AND THAT MAKES THE LOOK HOLD.** No pass
    seals a step or a conclusion without this row. So what a pass concluded
    before is seen by the question below, a pass that runs still has its lease,
    and one that begins now waits these few statements and seals behind them.

    **AND THIS WAITS FOR NO READING AND FOR NO PERSON.** A card whose reading
    still runs, or whose row somebody is writing at this moment, is left for a
    later look."""
    tenant_id, card_id = map(_canonical_tenant_id, (tenant_id, card_id))
    if not (conn.autocommit and conn.info.transaction_status
            == pq.TransactionStatus.IDLE):
        raise ValueError(
            "a half-read card is concluded on an AUTOCOMMIT, IDLE connection: "
            "its row is let go when this transaction ends, not the caller's")
    key = f"understand:{tenant_id}:{card_id}"         # as `_card_lease` has it
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s FOR UPDATE SKIP LOCKED",
                    (tenant_id, card_id))
        if cur.fetchone() is None:
            return False
        cur.execute("SELECT CASE WHEN pg_try_advisory_lock(hashtextextended("
                    "%s, 0)) THEN pg_advisory_unlock(hashtextextended(%s, 0)) "
                    "END", (key, key))
        if not cur.fetchone()[0]:
            return False
        cur.execute("SELECT 1 FROM spine.cards c WHERE c.tenant_id = %s "
                    "AND c.card_id = %s AND " + HALF_READ,
                    (tenant_id, card_id))
        if cur.fetchone() is None:
            return False
        # What the steps that did answer left on record, for one fact: a
        # question drafted for a person who may be in danger is the
        # responder's, and never goes back. A run only ever adds to either
        # half, so what an earlier pass left stands. An `output` may have
        # any form (the database picks the fields), and a U6 answer whose
        # words were erased or never kept counts as a question.
        cur.execute(
            "SELECT a.step, a.output->>'emergency_like' = 'true', "
            "a.output->>'urgency', COALESCE((SELECT "
            "COALESCE(p.prose->>'drafted_question', '') <> '' FROM "
            "spine.ai_prose p WHERE p.tenant_id = a.tenant_id "
            "AND p.run_id = a.run_id AND p.prose ? 'drafted_question'), "
            "a.output->'_prose_withheld' ? 'drafted_question') "
            "FROM spine.ai_runs a WHERE a.tenant_id = %s "
            "AND a.card_id = %s", (tenant_id, card_id))
        asks = danger = False
        for step, emergency, urgency, drafted in cur.fetchall():
            asks = asks or bool(drafted)
            danger = danger or _may_be_in_danger({step: SimpleNamespace(
                emergency_like=emergency, urgency=urgency)})
        _seal_pipeline(
            conn, tenant_id, card_id, "understand.pipeline_degraded",
            [], [], gated=False, route="triage_review", landed=True,
            clarify_responder_only=asks and danger,
            has_drafted_question=asks,
            build_failed=NOT_CONCLUDED)
        return True


def _land_the_card(conn, tenant_id, card_id, deadline_s: float) -> None:
    """**THE TWO-PHASE LANDING (D-137 ruling 1).** At the card deadline
    the card becomes operator-visible — AC-5's five seconds kept — while
    the pass runs on to its own budgets and the mind's verdict seals on
    arrival. §5.7's shape verbatim: the move and its proof event commit
    in ONE transaction. The move is the same tolerant CAS the conclusion
    uses (understanding → triage_review; already-there accepted; anywhere
    else raises loudly). The event wears the landing's OWN literal
    (0114); `cause: card_deadline` — the founder-minted tenth word — is
    the EVENT's name now, never a per-step abstention: steps abstain only
    for their own causes again."""
    payload = {"cause": "card_deadline",
               "card_landing_seconds": deadline_s,
               "_actor": {"type": "system_job",
                          "ref": "understand.pipeline"}}
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, "understand.card_landed",
                 json.dumps(payload)))
            cur.execute(
                "UPDATE spine.cards SET base = 'triage_review' "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND base = 'understanding'", (tenant_id, card_id))
            if cur.rowcount == 0:
                cur.execute("SELECT base FROM spine.cards WHERE "
                            "tenant_id = %s AND card_id = %s",
                            (tenant_id, card_id))
                now = cur.fetchone()[0]
                if now != "triage_review":
                    raise ValueError(
                        f"the landing found the card in {now!r}, not "
                        "`understanding` — the deadline promise did NOT "
                        "reach the operator")


def _run_pass(conn, *, tenant_id: str, card_id: str, call,
              prompts: dict[str, str] | Callable[[str, dict], str],
              input_refs: list[str],
              model_for: Callable[[str], tuple[str, str]],
              taxonomy_release: str,
              health: ProviderHealth | None = None,
              provider: str | None = None,
              graph_release: str | None = _READ_THE_GRAPH_RELEASE,
              _pass_state: dict | None = None) -> dict:
    """The pass itself. Separated from `run_pipeline` ONLY so the lease
    is the outermost thing a reader sees — wrapping the body in place
    would have buried a mutual-exclusion law inside a hundred-line
    re-indent."""
    health = health or ProviderHealth()
    claims: dict[str, Any] = (
        _pass_state["claims"]
        if _pass_state is not None and "claims" in _pass_state
        else {}
    )
    #: The `spine.ai_runs` row id each step sealed, BY STEP — the same
    #: keys `claims` carries, so a reader who has `claims["u2"]` has
    #: `runs["u2"]` beside it. `_seal` always had this value and threw it
    #: away (`_run_id, out = record_step(...)`); F-010 (A) needs U2's,
    #: because the founder ruled that routing seals the run that chose
    #: the leaf so a backfill is provable, and a value recovered by a
    #: later SELECT would be a second source of truth about a row this
    #: pass already holds in its hand.
    runs: dict[str, str] = {}
    degraded: list[str] = []
    #: Q-40 (D-094, 0108): steps whose provider answered under a DIFFERENT
    #: model id than the route asked for. A FACT, kept apart from `degraded`
    #: on purpose — whether a mismatch must degrade the card is the
    #: founder's fork, and folding it in here would decide it silently.
    served_mismatch: list[str] = []
    #: Every prompt this pass actually built, by step — what `_seal`
    #: hashes into the unerasable row. A dict source fills it up front; a
    #: card-so-far source fills it one round at a time.
    built: dict[str, str] = {}
    # EVERY PROMPT UP FRONT — **WHEN THE SOURCE HAS THEM.** This check
    # used to sit inside the submit loop, so a missing prompt raised only
    # after earlier steps of the same round had already been submitted
    # and — worse — after `admit` had spent the half-open probe token,
    # orphaning both. `_round_prompts` keeps that property at the
    # granularity the harm has: a whole round is built before any step of
    # it is submitted, so no sibling is ever orphaned.
    lazy = callable(prompts)
    if not lazy:
        missing = [s for r in ROUNDS for s in r if s not in prompts]
        if missing:
            raise ValueError(f"no prompt for step(s) {missing!r}")
    # NO REAL PERSON-DATA REACHES THE MODEL (D5 piece 2). This is a
    # fictional-only system; a prompt or input-ref carrying a real-looking
    # email or phone is a data-integrity breach, not an operational
    # condition — so it RAISES here, a PRECONDITION beside the missing-
    # prompt check, BEFORE `enter_understanding`, while the card is still
    # UNTOUCHED on `received`. That is the deliberate difference from the
    # spend and release gates below, which move the card first and abstain
    # it to a human: a budget or an unratified release is something an
    # operator resolves, but real person-data in an outbound prompt is a
    # bug to fix loudly, and the card must not advance a single state on
    # it. The raise names the step and the KIND, never the value — echoing
    # the PII into a traceback would commit the very leak it prevents.
    #
    # **THE INPUT REFS ARE KNOWN UP FRONT WHATEVER SHAPE THE PROMPTS
    # TAKE**, so they are checked here either way. The prompts are checked
    # here too when the source is a dict — which is what keeps the card
    # UNTOUCHED on `received` for every caller that exists today — and
    # again, per round, in `_round_prompts`, which is the only place a
    # card-so-far prompt can be seen at all.
    assert_no_person_data({} if lazy else _pii_view(prompts),
                          input_refs)
    # §5.9's u_pipeline_start, BEFORE any step runs — so a card whose
    # first call hangs is already off `received` and visibly in flight,
    # rather than looking untouched for the whole hard-timeout budget.
    # Also captures §5.1a's deterministic intake distress state (live overlay
    # or `tripwire_lexicon` report) before any model call runs (#2471).
    intake_distress = (
        enter_understanding(conn, tenant_id=tenant_id, card_id=card_id) is True
    )
    if _pass_state is not None:
        _pass_state["intake_distress"] = intake_distress
    # BEFORE ANY MODEL CALL: a release nobody ratified must fail before
    # seven unerasable `ai_runs` rows exist, not after.
    #
    # **THE EARLIER WORDING HERE WAS FALSE AND A DOOR CAUGHT IT.** It
    # said this fails "while the card is still UNTOUCHED" — but
    # `enter_understanding` on the line above has already moved the card
    # off `received` AND COMMITTED (autocommit). ~~"So an unratified
    # release strands the card in `understanding`… still open"~~ —
    # RETIRED 2026-08-28 (the R-1 door's #6): that was true when written
    # and F-11 (2026-08-15) cured the whole family — this raise, like
    # every in-pass raise, is caught by `run_pipeline`'s
    # except-BaseException and the card LANDS in `triage_review` with
    # its degraded seal. What this line buys is the `ai_runs` rows,
    # which is real and is all it buys.
    leaves = load_release(conn, taxonomy_release)
    # F-8: the release U3 will be SHOWN, read ONCE, so the seam can hold its
    # echo to it. Read from the same module that pastes the campus list into
    # the prompt — one reader, so the id the model is given and the id the
    # seam demands back can never be two different answers.
    # **AND IT IS THE CALLER'S IF THE CALLER HAS ONE** (the re-door's
    # WAVE-3 f89d4c7 F-1). A production caller reads the release ONCE when
    # it assembles the mind and binds that value into BOTH the prompt
    # builder and this pass, exactly as it already does for
    # `taxonomy_release` — so the list pasted into the prompt and the list
    # this seam demands back come from one read, not two. The sentinel
    # default keeps every witness that never mentioned a graph release on
    # the behaviour it has always had: read it here, once, for the pass.
    if graph_release is _READ_THE_GRAPH_RELEASE:
        graph_release = graph_release_in_force(conn)
    # F-3: the ids U3 and U8 will be SHOWN, from the same reader, keyed to
    # the same release id the line above holds — so the list pasted into the
    # prompt and the list the seam demands back are one answer, not two.
    on_the_list = {n for n, _ in campus_list(conn, graph_release)}

    # BEFORE ANY MODEL CALL — THE SPEND CEILING. A pass that would push
    # this tenant's calendar-month model spend to or past the ratified
    # ceiling (0080, slate I) does not run: it abstains WHOLE, every step
    # `Abstained(cause="spend_ceiling")`, sealed `pipeline_degraded` and
    # routed to a named human — the exact shape the provider-health
    # breaker uses, for the same reason (the machine binds its own power,
    # then tells a person). Checked ONCE: a monthly total does not cross
    # the ceiling between one step of a single pass and the next, and the
    # abstained rows carry NO tokens, so they add nothing to the sum that
    # gates the next pass. This gate sits AFTER `enter_understanding`, so
    # the card is already off `received`; the seal below moves it on to
    # `triage_review` rather than stranding it in `understanding` — the
    # very trap the unratified-release line above still falls into.
    if spend_ceiling_reached(conn, tenant_id=tenant_id):
        # `ai_runs.prompt_hash` is NOT NULL, so even a step that was
        # never called seals the prompt it would have been asked. With a
        # card-so-far source that means asking the builder for all eight
        # against an EMPTY card — which is the truth: no step ran, so no
        # step had a card so far.
        built = _round_prompts(prompts, [s for r in ROUNDS for s in r], {})
        for step in (s for r in ROUNDS for s in r):
            runs[step], claims[step] = _seal(
                conn, tenant_id, card_id, step,
                Abstained(cause="spend_ceiling"),
                built, input_refs, model_for, None,
                leaves, taxonomy_release, provider=provider)
            degraded.append(step)
        sealed_distress = _seal_pipeline(
            conn, tenant_id, card_id,
            "understand.pipeline_degraded", degraded,
            ["spend_ceiling"], gated=False, route="triage_review")
        if sealed_distress is True:
            intake_distress = True
        return {"claims": claims, "runs": runs, "route": "triage_review",
                "degraded": degraded, "causes": ["spend_ceiling"],
                "intake_distress": intake_distress}

    # THE CARD'S OWN CLOCK (D-135; TWO-PHASE since D-137): one deadline
    # for the whole pass, armed at pass start. At its expiry the card
    # LANDS (operator-visible, AC-5 kept) and the pass RUNS ON — the
    # conclude-early law of D-135 is retired by D-137 ruling 1, because
    # it graded the wire (K3's measured 1.6s-reasoning/9.9s-answer
    # shape, and the router's 1.6s→23s TTFT swings), never the mind.
    card_deadline_at = time.monotonic() + BUDGETS["card_landing_seconds"]
    landed = False
    for round_ in ROUNDS:
        # **BUILT BEFORE THE CLOCK STARTS.** §5.1's budgets time the
        # PROVIDER; a builder that reads the card so far is our own work,
        # and stamping `round_started` first would spend the round's
        # first-progress budget on it.
        built.update(_round_prompts(prompts, round_, claims))
        round_started = time.monotonic()
        pending: dict[str, _Slot] = {}
        wake = threading.Event()
        skipped: dict[str, Abstained] = {}
        probe_holder = None
        for step in round_:
            # **NOT ASKED, NOT PAID FOR** (C5-5). BEFORE `admit()`, and
            # the order decides what the unerasable ROW SAYS: placed
            # after it, a skipped step takes the CIRCUIT's answer
            # instead of its own, so on a half-open or open round U5
            # seals `breaker_open` — a word in `card_triage_signals`'
            # §5.1a(iv) OUTAGE set — for a step nobody was ever going to
            # ask. Driven, not assumed.
            #
            # **THE PROBE-ORPHAN HAZARD IS NOT CONSTRUCTIBLE HERE, AND
            # SAYING SO IS THE POINT.** `admit` also SPENDS the single
            # half-open token, and a token stranded on a step that never
            # reached the wire is exactly the harm `release_probe`
            # exists to undo — but U5 is the LAST member of round 2, so
            # `u2` always reaches `admit` first and U5 can never be the
            # step holding the probe. This comment claimed that harm
            # before it was measured; the claim is corrected rather than
            # left to read as a live hazard.
            #
            # No thread, no socket, no tokens — and the row still seals
            # the `prompt_hash` of the prompt it WOULD have been asked,
            # exactly as the spend-ceiling gate above does.
            if step in STEPS_WITHOUT_AN_INPUT:
                skipped[step] = Abstained(cause="not_dispatched",
                                          failure_kind=NO_INPUT_KIND,
                                          detail=NO_INPUT_DETAIL)
                continue
            # THE CIRCUIT IS ASKED PER STEP, and it genuinely fires
            # within a round: `admit` spends the half-open probe token,
            # so the first step of a half-open round goes and its
            # siblings are skipped. An earlier version of this comment
            # claimed the opposite — that no test could witness a
            # per-step skip because health only changes when a result
            # arrives. A door disproved it single-threaded: READING the
            # circuit changed it.
            allowed, probe = health.admit()
            if not allowed:
                skipped[step] = Abstained(cause="breaker_open")
                continue
            if probe:
                probe_holder = step
            slot = _Slot(started=time.monotonic(), wake=wake)
            try:
                _spawn(call, step, built[step], slot)
            except RuntimeError:
                # The ONLY way a step is never dispatched now that there
                # is no queue: the OS refused the thread. Still ours,
                # never the provider's — so it does not feed the breaker
                # and it hands back any probe it took.
                if probe_holder == step:
                    health.release_probe()
                    probe_holder = None
                skipped[step] = Abstained(cause="not_dispatched")
                continue
            pending[step] = slot
        seal_failures = []

        def seal_result(step, result):
            nonlocal landed
            try:
                output, latency = result
                # C5-6's REFUSAL STOOD HERE until 2026-08-20 and it refuses
                # nothing now: council 6 ruling 1 + A46-RAT make the drafted
                # question lawful on a danger-carrying card, so U6's answer
                # passes through this loop WHOLE and the law is recorded at
                # the seal instead (`clarify_responder_only`, below).
                # F-8, at the same seam and for the same reason: this is the
                # last point before the row is sealed, and the row cannot be
                # repaired.
                output = _the_graph_release_must_be_the_one_in_force(
                    step, output, graph_release)
                # F-3, the same seam and the same reason: the identifiers U3
                # and U8 hand back are the other unverified echo, and this is
                # the last point before a row that can never be repaired.
                output = _an_identifier_must_be_on_the_list(
                    step, output, on_the_list)
                # The dispatched step's slot is still in `pending` and carries
                # the provider's token usage; a skipped/abstained step has no
                # slot and no tokens (NULL). This is what makes the spend
                # breaker (piece 1) see real money — the usage the real call
                # read out reaches `ai_runs` here.
                slot = pending.get(step)
                served = slot.model_served if slot else None
                # H5 (ruling ②: ONE METER, ESTIMATES FLAGGED). A dispatched
                # step whose provider reported no usage was TERMINATED — by
                # our budget, a truncation, or a provider error — and the
                # vendor billed its input plus whatever crossed the wire.
                # Sealing NULL priced that traffic at $0.00, so the ceiling
                # undercounted in exactly the storm hours it exists for. The
                # estimate: chars/4 for the input we certainly sent, chars/4
                # for the ANSWER text that reached us — which is counted ONLY
                # on a truncation (StreamTruncated carries its frames). TWO
                # residuals, both under-counts, both named: the server-side
                # reasoning a cut call generated unseen (0117's header), and
                # the frames a hard-timeout ABORT saw but the client discards
                # at the raise (CallAborted carries no events — fire2's u2
                # had deltas flowing at 18.4s and they are not in this
                # estimate). A vendor-actual count always wins; only its
                # absence estimates.
                #
                # AND THE BRANCH IS WIDER THAN "TERMINATED", disclosed (the
                # door's #4): a bare-output FAKE call and a completed real
                # call whose stream carried no usage frames also land here —
                # witness ledgers gain flagged noise-scale estimates
                # (~prompt/4 tokens), filterable by the flag, priced honestly
                # rather than $0.00.
                #
                # A nanosecond sliver (the door's #7): an expired-but-alive
                # thread completing between these two attribute reads can
                # tear actual-in/NULL-out sealing unflagged — disclosed
                # rather than locked; the flag stays true of the sealed
                # values and no money direction survives the window.
                tin = slot.tokens_in if slot else None
                tout = slot.tokens_out if slot else None
                testim = False
                if slot is not None and slot.dispatched.is_set() and tin is None:
                    tin = max(1, slot.prompt_chars // 4)
                    if tout is None:
                        tout = slot.out_chars // 4
                    testim = True
                runs[step], claims[step] = _seal(
                    conn, tenant_id, card_id, step, output, built, input_refs,
                    model_for, latency, leaves, taxonomy_release,
                    tokens_in=tin, tokens_out=tout,
                    tokens_estimated=testim,
                    provider=provider, model_served=served)
                # Q-40's mismatch, MEASURED HERE against the very id `_seal`
                # sealed — `model_for(step)` is what the call was built with
                # (`worker.assemble_understanding` hands `build_call` the same
                # `model[0]`), so this compares the request to the answer and
                # nothing in between. A provider that echoed nothing (`None`)
                # disagrees with nobody.
                if served is not None and served != model_for(step)[0]:
                    served_mismatch.append(step)
                # A NEVER-ASKED STEP IS NOT A DEGRADED PASS (C5-5). Left in,
                # `degraded` would be non-empty on every card in the system:
                # the literal would read `understand.pipeline_degraded`
                # forever, `pipeline_completed` would become unreachable, and
                # the console could no longer tell a healthy pass from a
                # broken one. Worse at the margin — `card_triage_signals`
                # floors an LEP card when `steps_degraded` reaches FOUR, so a
                # free +1 on every card would push three real failures over
                # §5.1a(iv)'s outage line.
                if (isinstance(claims[step], Abstained)
                        and not _structurally_skipped(claims[step])):
                    degraded.append(step)
                if isinstance(claims[step], Abstained) and claims[step].cause == 'refusal':
                    landed = True
                    if _pass_state is not None:
                        _pass_state["landed"] = True
            except BaseException as exc:
                # An early seal can fail while sibling calls are still live.
                # Retain the failure, collect those calls, then raise it.
                seal_failures.append(exc)

        _, at_deadline = _collect_round(
            pending, health, round_started, leaves, wake=wake,
            on_result=seal_result,
            wait_until=None if landed else card_deadline_at)
        if at_deadline:
            if not landed:
                try:
                    _land_the_card(conn, tenant_id, card_id,
                                   BUDGETS["card_landing_seconds"])
                    landed = True
                    if _pass_state is not None:
                        _pass_state["landed"] = True
                except BaseException as exc:
                    seal_failures.append(exc)
            # The same unresolved calls retain their own budgets and
            # contribute exactly one eventual health/accounting result.
            _, none_left = _collect_round(
                at_deadline, health, round_started, leaves,
                wake=wake, on_result=seal_result)
            assert not none_left
        for step, output in skipped.items():
            seal_result(step, (output, None))
        if seal_failures:
            first, *later = seal_failures
            if later:
                raise first from BaseExceptionGroup('later step sealing failures', later)
            raise first
        # U1 GATES EVERYTHING — hoisted OUT of the healthy path. It used
        # to sit after a `continue`, so a breaker-skipped round 1 jumped
        # past it and seven steps ran on a report U1 exists to stop,
        # manufacturing seven unerasable rows including a work-order
        # packet.
        if round_ is ROUNDS[0] and _gated(claims):
            break
        # (D-135's conclude-early break stood here; RETIRED by D-137
        # ruling 1 — the landing above keeps AC-5's promise while the
        # pass runs to its own budgets and the mind gets graded.)

    # THE SAME EXCLUSION, AND THIS IS THE ONE THE §5.1a FLOOR READS.
    # `card_triage_signals` (0018) matches `not_dispatched` inside this
    # very list; a structural skip publishing it on every card would put
    # an outage word in the record of every healthy pass.
    causes = sorted({c.cause for c in claims.values()
                     if isinstance(c, Abstained)
                     and not _structurally_skipped(c)})
    literal = ("understand.pipeline_degraded" if degraded
               else "understand.pipeline_completed")
    # THE ROUTE IS DECIDED BEFORE THE SEAL, because the seal and the card
    # move are now ONE transaction (§5.7) and the move needs to know.
    # §5.1a distress floor (#2471): tracks continue when U2/U3 are confident
    # (ARCHITECTURE.md:258, 1505), while a live emergency overlay or
    # `tripwire_lexicon` report forces `clarify_responder_only: true` whenever
    # U6 drafted a question and propagates `intake_distress` to `walk.py`.
    has_drafted_question = bool(
        getattr(claims.get("u6"), "drafted_question", None)
    )
    route = ("triage_review"
             if _needs_an_operator(claims, leaves) or _gated(claims)
             else "continue")
    clarify_responder_only = (
        _no_question_when_they_may_be_in_danger(claims)
        or (intake_distress and has_drafted_question)
    )
    sealed_distress = _seal_pipeline(
        conn, tenant_id, card_id, literal, degraded, causes,
        gated=_gated(claims), route=route,
        clarify_responder_only=clarify_responder_only,
        served_mismatch=served_mismatch, landed=landed,
        has_drafted_question=has_drafted_question)
    if sealed_distress is True:
        intake_distress = True
    return {"claims": claims, "runs": runs, "route": route,
            "landed": landed, "degraded": degraded, "causes": causes,
            "intake_distress": intake_distress}


def _seal(conn, tenant_id, card_id, step, response, built, input_refs,
          model_for, latency, leaves, taxonomy_release,
          tokens_in=None, tokens_out=None, tokens_estimated=False,
          provider=None, model_served=None):
    """Seal one step. Returns `(run_id, claim)` — the `spine.ai_runs`
    row id beside the parsed claim. ~~It returned the claim alone and
    named the id `_run_id`~~ — AMENDED 2026-09-13 for F-010 (A): the
    caller now keeps the id, because the founder's ruling seals the run
    that chose U2's leaf beside the leaf itself.

    `built` is the prompt this pass ACTUALLY sent (or would have) —
    never the caller's source, which may be a callable that has to be
    asked. The hash sealed into an unerasable row must be of the string
    the model saw. `provider` (0105) is the allowlist key the pass's call
    was built for — sealed beside the model pair, NULL when the caller
    carried none. `model_served` (0108, Q-40 under D-094) is the model id
    the PROVIDER echoed back, sealed VERBATIM beside the one this pass
    asked for; NULL means the provider did not say, never the request
    copied across as agreement."""
    model_id, model_version = model_for(step)
    # THE RELEASE IS AN INPUT TO U2 — §5.1's U3 row calls the graph
    # release slice an input in exactly the same way — AND IT IS NOT AN
    # ANCESTOR. `source_refs` is X-2's shield ancestry, resolved at READ
    # time from every ancestor's CURRENT level, and a release id has no
    # shield level to resolve. These two lists were the same object
    # until this piece gave them different content, which is the only
    # reason the distinction could go unnoticed.
    step_inputs = (input_refs + [f"taxonomy:{taxonomy_release}"]
                   if step == "u2" else input_refs)
    terminal_conflict = False
    with conn.transaction():
        run_id, out = record_step(
            conn, tenant_id=tenant_id, card_id=card_id, step=step,
            model_id=model_id, model_version=model_version,
            prompt=built[step], input_refs=step_inputs,
            source_refs=input_refs, response=response, latency_ms=latency,
            tokens_in=tokens_in, tokens_out=tokens_out,
            tokens_estimated=tokens_estimated, leaves=leaves,
            provider=provider, model_served=model_served)
        if isinstance(out, Abstained) and out.cause == 'refusal':
            terminal_conflict = not _engage_native_refusal(conn, tenant_id, card_id)
    if terminal_conflict:
        # The call happened, but the human terminal decision wins. The
        # production card lease requires an AUTOCOMMIT, IDLE connection,
        # so this transaction has committed, not merely released a savepoint.
        # Raise here to retain sibling draining and prevent a false landed
        # flag, another round or a successful pipeline conclusion. Other
        # engagement/storage failures still raise inside the atomic seal.
        raise ValueError('native refusal cannot reopen a terminal card; call recorded')
    return run_id, out


def _engage_native_refusal(conn, tenant_id, card_id) -> bool:
    """The trusted step seal is the cause; rendering/contact remain separate.

    Its one caller runs it within record_step's own transaction. Contact,
    confirmation and every parallel work axis are left as they were. A
    human who advanced the base after an early landing is never moved back
    into the queue.
    False means only that a locked terminal card refused the effect; the
    caller commits the completed call facts before raising that conflict.
    Missing/invalid state and genuine storage failures still raise here.
    """
    with conn.cursor() as cur:
        cur.execute('SELECT base,overlay FROM spine.cards '
                    'WHERE tenant_id=%s AND card_id=%s FOR UPDATE',
                    (tenant_id, card_id))
        row = cur.fetchone()
        if row is None:
            raise ValueError('native refusal has no card in this tenant')
        base, overlay = Base(row[0]), Overlay(row[1])
        if base in TERMINALS:
            return False
        if base is Base.RECEIVED:
            raise ValueError('native refusal precedes entry into understanding')
        cur.execute('UPDATE spine.cards SET base=%s,overlay=%s '
                    'WHERE tenant_id=%s AND card_id=%s',
                    (Base.TRIAGE_REVIEW.value if base is Base.UNDERSTANDING else base.value,
                     Overlay.ENGAGED.value if overlay is Overlay.NONE else overlay.value,
                     tenant_id, card_id))
    return True


#: §5.9's `u_pipeline_start` — received → understanding. The model lists
#: it among the actions that seal NOTHING of their own ("intake already
#: sealed report.received"), so this move rides no event and needs none.
#: A re-run finds the card already moved and leaves it; any OTHER state
#: means something else has taken the card and the pipeline must not
#: quietly write over it.
_MAY_START = ("received", "understanding", "triage_review")
# `_intake_distress_engaged` is imported from `packages.spine.route.apply`
# above so understand, route, worker, and notify share one canonical §5.1a
# distress check including waiting `spine.intake_overflow` alarms (#2581).


def enter_understanding(conn, *, tenant_id: str, card_id: str) -> bool:
    """Move the card off `received` when the pipeline begins and return
    whether §5.1a deterministic intake distress is engaged on the card.

    **NOTHING IN PRODUCTION HAS EVER SET `cards.base` UNTIL THIS.** G-4
    built the executable state machine, G-12 the intake, G-13 the damper
    and G-14 this pipeline — and no card had ever left `received`, so
    §5.9's "orchestrator's single truth" was a truth nothing spoke and
    `triage_order`, which filters on `triage_review`, returned empty in
    production forever.
    """
    # **COMPARE-AND-SWAP, NOT SELECT-THEN-UPDATE.** The first version
    # took `SELECT … FOR UPDATE` and then updated unconditionally, and a
    # door measured what that costs: on an AUTOCOMMIT connection — which
    # is what the API and every test use — each statement is its own
    # transaction, so the row lock is released before the UPDATE runs. A
    # concurrent writer moved the card to `triage_review` between the two
    # statements and this function DRAGGED IT BACK to `understanding` —
    # out of `triage_order`, which is the §5.1a floor queue. A card
    # silently removed from the safety queue is the "quiet morning" this
    # slice has now been warned about twice.
    #
    # On a TRANSACTIONAL caller the same line was wrong the other way:
    # the door measured the lock held for the caller's whole transaction
    # — all eight model calls — while nothing declared which mode was
    # required. The CAS needs neither: one atomic statement, and if it
    # matches nothing we ask why rather than assuming.
    #
    # `_seal_pipeline` fifty lines below already carried this discipline
    # (`AND base = 'understanding'`). It was present in one half of the
    # commit and absent in the other.
    with conn.cursor() as cur:
        cur.execute("UPDATE spine.cards SET base = 'understanding' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND base = 'received'", (tenant_id, card_id))
        if cur.rowcount == 1:
            return _intake_distress_engaged(cur, tenant_id, card_id)
        cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s", (tenant_id, card_id))
        row = cur.fetchone()
        if row is None:
            raise ValueError(f"no card {card_id!r} in this tenant")
        if row[0] not in _MAY_START:
            raise ValueError(
                f"the pipeline will not start on a card in {row[0]!r}: "
                "§5.9 runs u_pipeline_start from `received`, and a card "
                "further along belongs to whatever moved it")
        return _intake_distress_engaged(cur, tenant_id, card_id)


def _seal_pipeline(conn, tenant_id, card_id, literal, degraded, causes,
                   gated, route, build_failed: str | None = None,
                   clarify_responder_only: bool = False,
                   served_mismatch: list[str] | None = None,
                   landed: bool = False,
                   has_drafted_question: bool = False) -> bool:
    # §5.7 ATOMICITY: the domain mutation and its proof-event staging row
    # commit in ONE transaction. A card that moved with no event is an
    # unexplained state change in an append-only system; an event for a
    # move that did not happen is a record of something that is not so.
    # Both are worse than neither.
    seal_distress = False
    tenant_id = _canonical_tenant_id(tenant_id)
    with conn.transaction():
        with conn.cursor() as cur:
            # Re-verify §5.1a intake distress under the card lock so a
            # mid-pass overlay engagement (repeat alarm, native refusal, or
            # tripwire report) cannot slip between `enter_understanding` and
            # the seal (#2471).
            seal_distress = _intake_distress_engaged(
                cur, tenant_id, card_id, lock=True)
            if seal_distress and has_drafted_question:
                clarify_responder_only = True
            # §5.1 created `{cause}` to carry THE CAUSE. The first version wrote
            # the constant "abstention" — "the pipeline degraded because a step
            # abstained" — a tautology in the one slot that matters: §5.1a(iv)
            # changes the REPORTER-FACING intake surface when the breaker is
            # open, and nothing reading that payload could tell a breaker from
            # one model emitting bad JSON.
            payload = {
                "steps_degraded": sorted(set(degraded)),
                "gated_at_u1": gated,
                # **THE MODEL ASKED FOR A HUMAN, AND NOTHING RECORDED IT.**
                # A door measured three runs that sealed
                # `pipeline_completed` with nothing degraded — U2 under
                # the confidence floor, U3 declaring `no_match`, U1
                # gating the card so seven steps never ran — and the
                # console reported all three as `understood`. The model
                # had explicitly declined to resolve; the record could
                # not say so, because `route` was computed and thrown
                # away. Sealing it is what lets the console tell
                # "answered" from "declined to answer".
                "needs_operator": route == "triage_review",
                "_actor": {"type": "system_job", "ref": "understand.pipeline"},
            }
            if causes:
                payload["cause"] = causes
            if clarify_responder_only:
                # **THE MACHINE-FACT COUNCIL 6's RULING 1 LEAVES BEHIND** (cite
                # `A46-RAT 2026-08-20`). This pass drafted a clarifying question
                # AND carries a danger signal, so the question is the responder's
                # — it travels with the card to the human who is coming and never
                # goes back to the person who reported it. Written only when it
                # is TRUE: a key present on every pass would say nothing, and a
                # `false` on the ordinary majority would read as a determination
                # nobody made. It is a FACT, not a permission: nothing consumes
                # `drafted_question` today, and the day something does, this row
                # is what the send layer must read before it addresses anyone.
                payload["clarify_responder_only"] = True
            if served_mismatch:
                # **Q-40's MISMATCH, SURFACED IN THE PASS'S OWN SEAL** (D-094,
                # migration 0108). One or more steps came back from a provider
                # answering under a DIFFERENT model id than the route asked for.
                # Written on `clarify_responder_only`'s precedent — only when TRUE,
                # because a key on every pass would say nothing and a `false` on the
                # ordinary majority would read as a determination nobody made.
                # **IT IS A FACT, NOT A REFUSAL AND NOT A DEGRADATION.** It is
                # deliberately NOT in `steps_degraded`: whether a served/requested
                # mismatch must degrade a card is the founder's, and the refusal
                # that exists today is the router's, at build time, on an unruled
                # (provider, model) pair. The per-step row carries both ids
                # (`ai_runs.model_served` beside `model_id`); this names the steps
                # so the chain says it without a join.
                payload["model_served_mismatch"] = sorted(set(served_mismatch))
            if build_failed:
                # `_land_for_a_human`'s only word: the pass could not be assembled.
                # An exception TYPE, never its message, and never a `cause` — the
                # ten causes all mean something ELSE went wrong (the tenth,
                # `card_deadline`, was HIS mint — D-135, 2026-08-26 — exactly
                # P-4's shape taken lawfully), and minting an eleventh is his.
                payload["build_failed"] = build_failed
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps(payload)))
            if route == "triage_review":
                # §5.9's `pipeline_abstain`: understanding → triage_review
                # (abstention/timeout/breaker) — §5.8's "U-steps time out
                # → cards to `triage_review` raw within seconds". THE ONLY
                # transition this piece builds; the rest of the machine is
                # the orchestrator's, and inventing it inside a read-path
                # goal would be the scope creep G-15's header forbids.
                cur.execute(
                    "UPDATE spine.cards SET base = 'triage_review' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND base = 'understanding'", (tenant_id, card_id))
                if cur.rowcount == 0:
                    cur.execute("SELECT base FROM spine.cards WHERE "
                                "tenant_id = %s AND card_id = %s",
                                (tenant_id, card_id))
                    now = cur.fetchone()[0]
                    # A committed early landing may already have been taken
                    # forward by a human. Keep that work; never rewind it.
                    advanced = (landed and Base(now) not in TERMINALS
                                and Base(now) not in {Base.RECEIVED, Base.UNDERSTANDING})
                    if now != "triage_review" and not advanced:
                        # NOT a silent no-op. A degraded run whose card
                        # did not land is the §5.1a floor's queue quietly
                        # missing the card it exists for.
                        raise ValueError(
                            f"the degraded landing found the card in "
                            f"{now!r}, not `understanding` — the card did "
                            "NOT reach triage_review")
    return seal_distress
