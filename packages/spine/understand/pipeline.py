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

#: Registry seeds (§5.1: "every threshold is a Registry value proposed
#: at eval-set birth"). Named so a founder-ratified number replaces a
#: constant rather than a design.
BUDGETS = {
    "first_progress_seconds": 4.0,
    #: THE BACKSTOP, and the ROUND's bound — not an extra 30s stacked on
    #: top of the first-progress wait, which is how it reached 34s
    #: against a law that says 30.
    "hard_timeout_seconds": 30.0,
    #: §5.1's table: "`unknown` or LOW CONFIDENCE → triage_review".
    "min_confidence": 0.4,
}

BREAKER = {
    "window": 10,
    "error_rate_to_open": 0.5,
    #: A REAL SAMPLE FLOOR. At the old floor of two, one error was
    #: exactly 50%, so the SECOND call opened the circuit whatever it
    #: said — a healthy response could open it — and one transient 503
    #: cost a card its work-order packet, its clarify draft and its
    #: impact hypothesis.
    "min_samples": 4,
    "open_seconds": 30.0,
}

#: §5.1's DAG, as data.
ROUNDS: tuple[tuple[str, ...], ...] = (
    ("u1",), ("u2", "u3", "u4", "u5"), ("u6", "u7", "u8"))

#: ONE bounded pool for the process. Built per call, `max_workers` caps
#: nothing globally — a door measured 4 orphan threads per card and 49
#: live after twelve, during exactly the outage the breaker exists to
#: survive. A shared pool makes the bound mean what it says.
_POOL: ThreadPoolExecutor | None = None
_POOL_LOCK = threading.Lock()
POOL_WORKERS = 8


def _pool() -> ThreadPoolExecutor:
    global _POOL
    with _POOL_LOCK:
        if _POOL is None:
            _POOL = ThreadPoolExecutor(max_workers=POOL_WORKERS,
                                       thread_name_prefix="u-step")
        return _POOL


@dataclass
class ProviderHealth:
    """The circuit. Opens AHEAD of per-step timeouts, never because of them.

    **A SUCCESS MAY NEVER OPEN IT, AND RECOVERY MUST CLOSE IT.** The
    first version did both wrong: at a sample floor of two, one error
    was exactly the threshold, so the next call — even a healthy one —
    opened the circuit; and `record` only ever SET `opened_at`, so
    twenty consecutive successes left it open and only the wall clock
    could clear it. With a shared health state that meant the next
    card's eight steps skipped against a provider that was fine.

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
            if len(self.outcomes) < BREAKER["min_samples"]:
                return
            rate = (sum(1 for o, _ in self.outcomes if not o)
                    / len(self.outcomes))
            if rate >= BREAKER["error_rate_to_open"]:
                if self.opened_at is None:
                    self.opened_at = self.clock()
            else:
                # RECOVERY CLOSES IT. A circuit only the wall clock can
                # close is an outage the system inflicts on itself.
                self.opened_at = None

    @property
    def is_open(self) -> bool:
        with self._lock:
            if self.opened_at is None:
                return False
            if self.clock() - self.opened_at < BREAKER["open_seconds"]:
                return True
            # HALF-OPEN: exactly ONE probe goes through. Letting a whole
            # round through would stampede a provider that is probably
            # still dead — harmless while nothing ran in parallel, and
            # live the moment it does.
            if self.probing:
                return True
            self.probing = True
            return False


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _await_round(pending: dict, health: ProviderHealth,
                 round_started: float) -> dict:
    """Await a whole round against ONE shared deadline. Never per-step."""
    first_deadline = round_started + BUDGETS["first_progress_seconds"]
    hard_deadline = round_started + BUDGETS["hard_timeout_seconds"]
    out: dict[str, tuple[Any, int | None]] = {}
    for step, (future, progressed, started) in pending.items():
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
        parsed = parse_response(step, response)
        health.record(not isinstance(parsed, Abstained), _ms(started))
        out[step] = (parsed, _ms(started))
    return out


def _needs_an_operator(claims: dict) -> bool:
    """§5.1's routing rules, beyond abstention.

    The first version routed only on abstention, so a card whose U2 said
    `unknown`, whose U3 said `no_match`, or whose every step was 1%
    confident came back `continue` — reaching no operator at all.
    §5.1's table: "`unknown` or low confidence → triage_review" and
    "Ambiguity above threshold → operator disambiguation task; **never a
    guessed entity**".
    """
    for c in claims.values():
        if isinstance(c, Abstained):
            return True
        if getattr(c, "confidence", 1.0) < BUDGETS["min_confidence"]:
            return True
        if isinstance(c, U2Classification) and c.leaf == "unknown":
            return True
        if isinstance(c, U3Resolution) and c.no_match:
            return True
    return False


def _gated(claims: dict) -> bool:
    u1 = claims.get("u1")
    return not (u1 is not None and not isinstance(u1, Abstained)
                and u1.campus_relevant)


def run_pipeline(conn, *, tenant_id: str, card_id: str, call,
                 prompts: dict[str, str], input_refs: list[str],
                 model_for: Callable[[str], tuple[str, str]],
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
    pool = _pool()

    for round_ in ROUNDS:
        round_started = time.monotonic()
        pending: dict[str, tuple] = {}
        skipped: dict[str, Abstained] = {}
        for step in round_:
            # The circuit is read per STEP, and an honest note about
            # what that currently buys: once a round submits all its
            # calls before awaiting any, no result can arrive mid-submit,
            # so within a round this cannot fire. It is the ROUND
            # BOUNDARY that "immediately" actually protects here — and
            # that is real: the first version called three more steps
            # after the circuit had opened. The per-step read is kept
            # because it is free and because a staggered round would
            # need it, not because a test witnesses it — no test can,
            # while the condition cannot occur.
            if health.is_open:
                skipped[step] = Abstained(cause="breaker_open")
                continue
            if step not in prompts:
                raise ValueError(f"no prompt for step {step!r}")
            progressed = threading.Event()
            pending[step] = (pool.submit(call, step, prompts[step],
                                         progressed.set),
                             progressed, time.monotonic())
        results = _await_round(pending, health, round_started) if pending else {}
        for step in round_:
            # A SKIPPED step never reached the provider, so it seals NO
            # latency — recording 0 made an outage look like an
            # improvement in §8.1's time-to-understand.
            output, latency = results.get(step) or (skipped[step], None)
            claims[step] = _seal(conn, tenant_id, card_id, step, output,
                                 prompts, input_refs, model_for, latency)
            if isinstance(claims[step], Abstained):
                degraded.append(step)
        # U1 GATES EVERYTHING — hoisted OUT of the healthy path. It used
        # to sit after a `continue`, so a breaker-skipped round 1 jumped
        # past it and seven steps ran on a report U1 exists to stop,
        # manufacturing seven unerasable rows including a work-order
        # packet.
        if round_ is ROUNDS[0] and _gated(claims):
            break

    causes = sorted({c.cause for c in claims.values()
                     if isinstance(c, Abstained)})
    literal = ("understand.pipeline_degraded" if degraded
               else "understand.pipeline_completed")
    _seal_pipeline(conn, tenant_id, card_id, literal, degraded, causes,
                   gated=_gated(claims))
    return {"claims": claims,
            "route": ("triage_review"
                      if _needs_an_operator(claims) or _gated(claims)
                      else "continue"),
            "degraded": degraded, "causes": causes}


def _seal(conn, tenant_id, card_id, step, response, prompts, input_refs,
          model_for, latency):
    model_id, model_version = model_for(step)
    _run_id, out = record_step(
        conn, tenant_id=tenant_id, card_id=card_id, step=step,
        model_id=model_id, model_version=model_version,
        prompt=prompts[step], input_refs=input_refs,
        source_refs=input_refs, response=response, latency_ms=latency)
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
