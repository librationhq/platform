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

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable

from packages.spine.understand.contracts import (
    Abstained, U2Classification, U3Resolution,
)
from packages.spine.understand.runs import parse_response, record_step
from packages.spine.understand.taxonomy import load_release, routes_to_a_team

#: §5.1: "every threshold is a Registry value proposed at eval-set
#: birth". **TWO KINDS LIVE HERE AND A DOOR WAS RIGHT THAT CALLING THEM
#: ALL "Registry seeds" WAS FLATTERY.** `first_progress_seconds` and
#: `hard_timeout_seconds` are QUOTED FROM THE LAW — §5.1 names 4s and
#: 30s in its own text. Everything marked INVENTED below is a number I
#: chose to make the code runnable; it is a placeholder wearing a seed's
#: clothes until the Registry exists, and it is labelled so nobody reads
#: a ratified threshold where none was ever proposed.
BUDGETS = {
    "first_progress_seconds": 4.0,          # LAW-QUOTED (§5.1)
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

#: All four INVENTED — §5.1 mandates a "rolling error + latency window"
#: and names no numbers for it.
BREAKER = {
    "window": 10,
    "error_rate_to_open": 0.5,
    #: A REAL SAMPLE FLOOR. At the old floor of two, one error was
    #: exactly 50%, so the SECOND call opened the circuit whatever it
    #: said, and one transient 503 cost a card its work-order packet,
    #: its clarify draft and its impact hypothesis.
    "min_samples": 4,
    "open_seconds": 30.0,
}

#: §5.1's DAG, as data.
ROUNDS: tuple[tuple[str, ...], ...] = (
    ("u1",), ("u2", "u3", "u4", "u5"), ("u6", "u7", "u8"))

#: ONE POOL PER CARD, sized to the DAG's widest round.
#:
#: **THIS WAS A SHARED PROCESS-WIDE POOL OF 8, AND A DOOR MEASURED THAT
#: CURE DOING WORSE HARM THAN THE ONE IT FIXED.** Rounds of four mean
#: exactly two concurrent cards saturate eight workers. Four cards
#: against a provider answering in **50 ms** got **zero of eight calls
#: through** — 4.05s each, every card to `triage_review` with only `u1`
#: — and the shared circuit then opened against a provider that was
#: perfectly healthy: the very P0 the shared pool was introduced to
#: cure, re-entered through the queue. The same scenario on a per-card
#: pool: 0.53s per card, 8/8 calls through, circuit closed.
#:
#: What the shared pool bought was a bound on orphan threads (a door
#: counted 49 live after twelve cards during an outage). That is real,
#: and it is a P2 against a P0 — head-of-line blocking silently
#: converted one provider stall into a queue-wide outage AND sealed
#: unerasable rows blaming the provider for it. So the bound comes back
#: to where it can be enforced without starving anyone: this pool is
#: per-card and shut down without waiting, and the ceiling on
#: CONCURRENT CARDS belongs to the standing worker that dispatches them
#: — docketed, and it is the only place that can size it honestly.
POOL_WORKERS = max(len(r) for r in ROUNDS)


def _pool() -> ThreadPoolExecutor:
    return ThreadPoolExecutor(max_workers=POOL_WORKERS,
                              thread_name_prefix="u-step")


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
            if BREAKER["window"] > 0:
                del self.outcomes[:-BREAKER["window"]]
            self.probing = False
            # A floor ABOVE the window can never be reached, because the
            # trim above caps the list at the window — 11 against 10
            # measured 500 consecutive failures with the circuit still
            # shut. Both are ratifiable seeds, so the pair has to be
            # safe for any values the Registry hands down.
            floor = BREAKER["min_samples"]
            if BREAKER["window"] > 0:
                floor = min(floor, BREAKER["window"])
            if len(self.outcomes) < floor:
                return
            rate = (sum(1 for o, _ in self.outcomes if not o)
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

    def admit(self) -> bool:
        """May a step go through? **MUTATES** — it spends the half-open
        probe token, which is why it is a verb and not a property."""
        with self._lock:
            if self.opened_at is None:
                return True
            if self.clock() - self.opened_at < BREAKER["open_seconds"]:
                return False
            # HALF-OPEN: exactly ONE probe goes through. Letting a whole
            # round through would stampede a provider that is probably
            # still dead.
            if self.probing:
                return False
            self.probing = True
            return True

    def release_probe(self) -> None:
        """Give back a token that was never spent ON THE WIRE.

        A `not_dispatched` step must not feed the breaker, so it never
        calls `record` — and `record` is what clears `probing`. Without
        this the half-open token would latch on exactly the path the
        pool-saturation cure introduced.
        """
        with self._lock:
            self.probing = False


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _dispatch(call, step, prompt, on_progress, dispatched):
    """Mark the moment the work actually left the queue, then do it.

    `Future.running()` cannot answer this without a race, and the answer
    is what separates our failure from the provider's.
    """
    dispatched.set()
    return call(step, prompt, on_progress)


def _await_round(pending: dict, health: ProviderHealth,
                 round_started: float, leaves: dict[str, bool]) -> dict:
    """Await a whole round against ONE shared deadline. Never per-step."""
    first_deadline = round_started + BUDGETS["first_progress_seconds"]
    hard_deadline = round_started + BUDGETS["hard_timeout_seconds"]
    out: dict[str, tuple[Any, int | None]] = {}
    for step, (future, dispatched, progressed, started) in pending.items():
        # DID THIS EVER LEAVE THE PROCESS? Every other cause below is a
        # claim about the wire. A step still queued in our own pool was
        # never asked of anybody, and sealing that as `first_progress`
        # with a latency and a pinned model id put a lie in a row that
        # can never be corrected.
        if not dispatched.wait(max(0.0, first_deadline - time.monotonic())):
            future.cancel()
            health.release_probe()
            out[step] = (Abstained(cause="not_dispatched"), None)
            continue
        if not progressed.wait(max(0.0, first_deadline - time.monotonic())):
            health.record(False, _ms(started))
            out[step] = (Abstained(cause="first_progress"), _ms(started))
            continue
        try:
            response = future.result(
                timeout=max(0.0, hard_deadline - time.monotonic()))
        except TimeoutError:
            # `concurrent.futures.TimeoutError IS TimeoutError`, and so
            # is `socket.timeout` — so a provider raising one in 0ms was
            # reported as "the 30s backstop fired", which this file's
            # own docstring calls a bug report. Only OUR deadline may
            # claim the backstop.
            cause = ("hard_timeout" if time.monotonic() >= hard_deadline
                     else "refusal")
            health.record(False, _ms(started))
            out[step] = (Abstained(cause=cause,
                                   detail=None if cause == "hard_timeout"
                                   else "TimeoutError"), _ms(started))
            continue
        except Exception as exc:
            health.record(False, _ms(started))
            out[step] = (Abstained(cause="refusal",
                                   detail=type(exc).__name__), _ms(started))
            continue
        # PARSE BEFORE RECORDING HEALTH: a provider that is up but
        # returning garbage is not healthy, and counting it a success
        # made a broken provider invisible to the circuit.
        parsed = parse_response(step, response, leaves)
        health.record(not isinstance(parsed, Abstained), _ms(started))
        out[step] = (parsed, _ms(started))
    return out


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


def _gated(claims: dict) -> bool:
    u1 = claims.get("u1")
    return not (u1 is not None and not isinstance(u1, Abstained)
                and u1.campus_relevant)


def run_pipeline(conn, *, tenant_id: str, card_id: str, call,
                 prompts: dict[str, str], input_refs: list[str],
                 model_for: Callable[[str], tuple[str, str]],
                 taxonomy_release: str,
                 health: ProviderHealth | None = None) -> dict:
    """Run §5.1's three rounds. Returns what was gathered, as claims.

    `model_for` is REQUIRED and every step's prompt must exist. Both had
    silent defaults, which wrote `("fake-model","v0")` and
    `sha256(b"")` into `spine.ai_runs` — a table that is
    immutable-at-rest, so a caller who forgot either sealed a permanent
    falsehood into the row §6.6 and AC-9 make the answer to "what did
    the system know about card X at time T?".
    """
    health = health or ProviderHealth()
    claims: dict[str, Any] = {}
    degraded: list[str] = []
    # EVERY PROMPT UP FRONT. This check used to sit inside the submit
    # loop, so a missing prompt raised only after earlier steps of the
    # same round had already been submitted and — worse — after `admit`
    # had spent the half-open probe token, orphaning both.
    missing = [s for r in ROUNDS for s in r if s not in prompts]
    if missing:
        raise ValueError(f"no prompt for step(s) {missing!r}")
    # BEFORE ANY MODEL CALL. A release nobody ratified must fail while
    # the card is still untouched, not after seven unerasable rows exist.
    leaves = load_release(conn, taxonomy_release)
    pool = _pool()
    try:
        for round_ in ROUNDS:
            round_started = time.monotonic()
            pending: dict[str, tuple] = {}
            skipped: dict[str, Abstained] = {}
            for step in round_:
                # THE CIRCUIT IS ASKED PER STEP, and it genuinely fires
                # within a round: `admit` spends the half-open probe
                # token, so the first step of a half-open round goes and
                # its siblings are skipped. The previous version of this
                # comment claimed the opposite — that no test could
                # witness a per-step skip because health only changes
                # when a result arrives. A door disproved it in a
                # single-threaded run: reading the circuit changed it.
                if not health.admit():
                    skipped[step] = Abstained(cause="breaker_open")
                    continue
                dispatched, progressed = threading.Event(), threading.Event()
                pending[step] = (pool.submit(_dispatch, call, step,
                                             prompts[step], progressed.set,
                                             dispatched),
                                 dispatched, progressed, time.monotonic())
            results = (_await_round(pending, health, round_started, leaves)
                       if pending else {})
            for step in round_:
                # A SKIPPED step never reached the provider, so it seals
                # NO latency — recording 0 made an outage look like an
                # improvement in §8.1's time-to-understand.
                output, latency = results.get(step) or (skipped[step], None)
                claims[step] = _seal(conn, tenant_id, card_id, step, output,
                                     prompts, input_refs, model_for, latency,
                                     leaves, taxonomy_release)
                if isinstance(claims[step], Abstained):
                    degraded.append(step)
            # U1 GATES EVERYTHING — hoisted OUT of the healthy path. It
            # used to sit after a `continue`, so a breaker-skipped round
            # 1 jumped past it and seven steps ran on a report U1 exists
            # to stop, manufacturing seven unerasable rows including a
            # work-order packet.
            if round_ is ROUNDS[0] and _gated(claims):
                break
    finally:
        # NEVER WAIT. A hung provider must not hold the interpreter
        # open: the shared pool was never shut down at all, and a door
        # measured a card freed in 0.55s while the PROCESS took 20.25s
        # to exit — a restart that hangs during exactly the outage the
        # breaker exists to survive.
        pool.shutdown(wait=False, cancel_futures=True)

    causes = sorted({c.cause for c in claims.values()
                     if isinstance(c, Abstained)})
    literal = ("understand.pipeline_degraded" if degraded
               else "understand.pipeline_completed")
    _seal_pipeline(conn, tenant_id, card_id, literal, degraded, causes,
                   gated=_gated(claims))
    return {"claims": claims,
            "route": ("triage_review"
                      if _needs_an_operator(claims, leaves) or _gated(claims)
                      else "continue"),
            "degraded": degraded, "causes": causes}


def _seal(conn, tenant_id, card_id, step, response, prompts, input_refs,
          model_for, latency, leaves, taxonomy_release):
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
    _run_id, out = record_step(
        conn, tenant_id=tenant_id, card_id=card_id, step=step,
        model_id=model_id, model_version=model_version,
        prompt=prompts[step], input_refs=step_inputs,
        source_refs=input_refs, response=response, latency_ms=latency,
        leaves=leaves)
    return out


def _seal_pipeline(conn, tenant_id, card_id, literal, degraded, causes,
                   gated):
    # §5.1 created `{cause}` to carry THE CAUSE. The first version wrote
    # the constant "abstention" — "the pipeline degraded because a step
    # abstained" — a tautology in the one slot that matters: §5.1a(iv)
    # changes the REPORTER-FACING intake surface when the breaker is
    # open, and nothing reading that payload could tell a breaker from
    # one model emitting bad JSON.
    payload = {"steps_degraded": sorted(set(degraded)),
               "gated_at_u1": gated,
               "_actor": {"type": "system_job", "ref": "understand.pipeline"}}
    if causes:
        payload["cause"] = causes
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps(payload)))
