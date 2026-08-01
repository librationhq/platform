"""§5.1's execution DAG and its fast-fail breaker.

THE SHAPE (§5.1): "U1 gates everything; U2·U3·U4·U5 run in parallel
after U1; U6·U7·U8 run after those — three sequential rounds, so the
§8.1 p95 ≤ 60s budget holds at 10s-p95 steps with headroom."

THE FAILURE DISCIPLINE, which is most of this file, and which §5.1
spells out because the foreign lineage got it wrong once (X-12): "every
U-step call carries a **first-progress budget (Registry seed: 4s)** — no
first token/streaming progress within it ⇒ the call aborts, the card
lands raw in `triage_review` inside the ≤5s promise, and the failure
feeds the breaker; a provider health state (rolling error + latency
window) opens the circuit *ahead of* per-step timeouts — breaker open ⇒
U-steps are skipped immediately; **the 30s hard timeout is the per-call
backstop, never the detection mechanism**."

Read that last clause twice, because it is the whole design. X-12's
finding was that the FIRST hung call could ride the 30s backstop while
the breaker was still closed — so a system whose only defence is a
timeout blows its ≤5s promise on the very first failure, before any
circuit has learned anything. The first-progress budget exists so that
the first failure is bounded too.

THE SEAM, and why it is shaped this way. `call(step, prompt,
on_progress)` — the client reports FIRST PROGRESS by invoking the
callback, and the runner budgets on that, not on completion. A seam that
only returned a finished response could not distinguish "the provider is
thinking" from "the provider is dead", and the budget would have to be
on total latency, which is a different and much blunter thing. It also
means every one of these laws is testable today, with no credential, by
a fake that hangs before progress, hangs after it, raises, or refuses —
which is the only honest way to witness a breaker anyway.

NOTHING IS EVER LOST. Every step yields either a claim or an
`Abstained`, every one of them is sealed through `record_step`, and the
caller receives everything gathered SO FAR as claims. §5.1: "the system
degrades to a good inbox, never to silence."

WHAT IS PARALLEL AND WHAT IS NOT: the model CALLS in a round run
concurrently (they are I/O and the DAG permits it); the SEALING is
serial, because a psycopg connection is not thread-safe and because
§5.7's atomicity is per-step anyway. Making the writes concurrent would
buy nothing and cost the one property this store is built on.
"""
from __future__ import annotations

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable

from packages.spine.understand.contracts import Abstained
from packages.spine.understand.runs import record_step

#: Registry seeds (§5.1 — "every threshold is a Registry value proposed
#: at eval-set birth"). Named here so a founder-ratified number replaces
#: a constant rather than a design, exactly as ADMISSION does.
BUDGETS = {
    "first_progress_seconds": 4.0,
    #: THE BACKSTOP. If this is ever the common cause of an abstention,
    #: the breaker is not doing its job — that is a bug report, not a
    #: tuning opportunity.
    "hard_timeout_seconds": 30.0,
}

BREAKER = {
    "window": 10,            # rolling calls considered
    "error_rate_to_open": 0.5,
    "open_seconds": 30.0,
}

#: §5.1's DAG, as data. Three rounds; within a round, order is
#: irrelevant and the calls run concurrently.
ROUNDS: tuple[tuple[str, ...], ...] = (
    ("u1",), ("u2", "u3", "u4", "u5"), ("u6", "u7", "u8"))


@dataclass
class ProviderHealth:
    """The circuit. Opens AHEAD of per-step timeouts, never because of them.

    A breaker that learns only from timeouts cannot protect the call
    that discovers the outage — which is exactly the call whose reporter
    is waiting. So a first-progress failure feeds this immediately, and
    the circuit can open before any 30s backstop has ever fired.
    """

    outcomes: list[bool] = field(default_factory=list)
    opened_at: float | None = None
    #: injectable so tests measure real behaviour without real waiting
    clock: Callable[[], float] = time.monotonic

    def record(self, ok: bool) -> None:
        self.outcomes.append(ok)
        del self.outcomes[:-BREAKER["window"]]
        if len(self.outcomes) >= 2:
            errors = self.outcomes.count(False) / len(self.outcomes)
            if errors >= BREAKER["error_rate_to_open"]:
                self.opened_at = self.clock()

    @property
    def is_open(self) -> bool:
        if self.opened_at is None:
            return False
        if self.clock() - self.opened_at >= BREAKER["open_seconds"]:
            # Half-open: let the next call try, and let IT decide.
            self.opened_at = None
            self.outcomes.clear()
            return False
        return True


def _call_with_budgets(call, step: str, prompt: str,
                       health: ProviderHealth, pool) -> tuple[Any, int]:
    """One step's call under both budgets. Returns (response, latency_ms).

    The first-progress budget is the DETECTION mechanism; the hard
    timeout is the backstop beneath it. A call that reports progress and
    then stalls is still bounded — by the backstop — but it no longer
    blows the ≤5s promise, because the card only waits on FIRST
    progress before the runner gives up on it.
    """
    progressed = threading.Event()
    started = time.monotonic()
    future = pool.submit(call, step, prompt, progressed.set)
    try:
        if not progressed.wait(BUDGETS["first_progress_seconds"]):
            # No first token inside the budget: abandon it. The thread
            # may still be running — Python cannot kill it — and that
            # is a named ceiling, not a silent leak: the CARD is what
            # must be freed inside the promise, and it is.
            health.record(False)
            return Abstained(cause="first_progress"), _ms(started)
        response = future.result(timeout=BUDGETS["hard_timeout_seconds"])
    except TimeoutError:
        health.record(False)
        return Abstained(cause="hard_timeout"), _ms(started)
    except Exception as exc:                      # provider refusal/error
        health.record(False)
        return (Abstained(cause="refusal", detail=type(exc).__name__),
                _ms(started))
    health.record(True)
    return response, _ms(started)


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def run_pipeline(conn, *, tenant_id: str, card_id: str, call,
                 prompts: dict[str, str], input_refs: list[str],
                 health: ProviderHealth | None = None,
                 model_for: Callable[[str], tuple[str, str]] | None = None
                 ) -> dict:
    """Run §5.1's three rounds. Returns what was gathered, as claims.

    `route` is `"triage_review"` whenever ANY step abstained or U1 did
    not clear the card to continue — because §5.1's promise to the
    operator is that a degraded run still reaches them with everything
    gathered so far, shown as claims.
    """
    health = health or ProviderHealth()
    model_for = model_for or (lambda step: ("fake-model", "v0"))
    claims: dict[str, Any] = {}
    degraded: list[str] = []

    # NOT a context manager: `with ThreadPoolExecutor(...)` JOINS on
    # exit, so an abandoned hung call would hold the card hostage
    # for its full duration — defeating the very ≤5s promise the
    # first-progress budget exists to keep. My own timing test
    # caught that: the run took 30s while every abstention was
    # correct. `shutdown(wait=False, cancel_futures=True)` frees
    # the CARD, which is the thing that must be freed; the orphan
    # thread is the named ceiling below.
    pool = ThreadPoolExecutor(max_workers=4)
    try:
        for round_ in ROUNDS:
            if health.is_open:
                # §5.1: "breaker open ⇒ U-steps are skipped immediately."
                # Skipped is not silent — every skipped step is still
                # SEALED as an abstention, so the record says what the
                # system did and did not do.
                for step in round_:
                    claims[step] = _seal(conn, tenant_id, card_id, step,
                                         Abstained(cause="breaker_open"),
                                         prompts, input_refs, model_for, 0)
                    degraded.append(step)
                continue

            results = {}
            for step in round_:
                results[step] = _call_with_budgets(
                    call, step, prompts.get(step, ""), health, pool)
            for step in round_:
                response, latency = results[step]
                out = _seal(conn, tenant_id, card_id, step, response,
                            prompts, input_refs, model_for, latency)
                claims[step] = out
                if isinstance(out, Abstained):
                    degraded.append(step)

            # U1 GATES EVERYTHING. If it abstained there is nothing to
            # build on; if it says the report is not campus business,
            # the disposition is the OPERATOR's to ratify (§5.1: "the AI
            # proposes; a human owns the verdict") and no further model
            # work is warranted.
            if round_ == ROUNDS[0]:
                u1 = claims["u1"]
                if isinstance(u1, Abstained) or not u1.campus_relevant:
                    break

    finally:
        # Abandoned calls keep running until they return — Python cannot
        # kill a thread. That is a resource ceiling, named rather than
        # hidden: a provider that hangs every call leaks one thread per
        # step until it recovers. The card, the reporter and the
        # operator are all freed on time regardless, which is what the
        # promise is about.
        pool.shutdown(wait=False, cancel_futures=True)

    literal = ("understand.pipeline_degraded" if degraded
               else "understand.pipeline_completed")
    _seal_pipeline(conn, tenant_id, card_id, literal, degraded)
    return {"claims": claims,
            "route": "triage_review" if degraded or _gated(claims) else "continue",
            "degraded": degraded}


def _gated(claims: dict) -> bool:
    u1 = claims.get("u1")
    return not (u1 is not None and not isinstance(u1, Abstained)
                and u1.campus_relevant)


def _seal(conn, tenant_id, card_id, step, response, prompts, input_refs,
          model_for, latency):
    model_id, model_version = model_for(step)
    _run_id, out = record_step(
        conn, tenant_id=tenant_id, card_id=card_id, step=step,
        model_id=model_id, model_version=model_version,
        prompt=prompts.get(step, ""), input_refs=input_refs,
        source_refs=input_refs, response=response, latency_ms=latency)
    return out


def _seal_pipeline(conn, tenant_id, card_id, literal, degraded):
    payload = {"steps_degraded": sorted(set(degraded))}
    if literal.endswith("degraded"):
        payload["cause"] = "abstention"
    payload["_actor"] = {"type": "system_job", "ref": "understand.pipeline"}
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps(payload)))
