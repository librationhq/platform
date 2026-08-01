"""The `ai_runs` envelope — every U-step's own record of itself (§5.1).

§5.1 requires each step to leave "an `ai_runs` row (model id+version,
prompt hash, input refs, output, confidence, tokens, latency)". That row
is not telemetry. It is what answers §6.6's question — "what did the
system know about card X at time T?" — mechanically and AS RECORDED,
which AC-9 makes a red line.

THE ATOMICITY LAW (§5.7) BINDS HERE: a domain mutation and its
proof-event staging row commit in ONE transaction. So the run and its
`understand.step_completed` — or `understand.abstained` — are written
together or not at all. A run without its event is a thing the system
did and cannot prove; an event without its run is a claim about work
that left no trace. The store has already paid for this lesson twice
(the intake seal, the deflection seal), and it is cheaper to obey than
to rediscover.

WHAT THE PAYLOAD MAY CARRY, and what it may not: the proof payload
carries the step, the run id and the model pin — never the model's
prose. §5.0 step 2's law is that only content HASHES enter the proof
log; the claim itself lives in the domain row, where the shield and the
retention clock can reach it.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from packages.spine.understand.contracts import Abstained, STEPS


#: The two literals this module may stage, as an explicit map rather
#: than an inline conditional. Explicit because the closed vocabulary is
#: the store's law (0002's FK), and because a test needs a seam to prove
#: the ATOMICITY of the pair — a failure on the SECOND statement is the
#: only schedule that can distinguish one transaction from two.
LITERALS = {False: "understand.step_completed",
            True: "understand.abstained"}


def prompt_hash(prompt: str) -> bytes:
    """The pin that makes a run reproducible without storing the prompt.

    A prompt can carry a member's words; the hash cannot. Storing the
    hash keeps "which prompt produced this?" answerable while keeping
    the sequestration law's side of the bargain.
    """
    return hashlib.sha256(prompt.encode("utf-8")).digest()


def record_run(conn, *, tenant_id: str, card_id: str, step: str,
               model_id: str, model_version: str, prompt: str,
               input_refs: list[str], output: Any,
               confidence: float | None = None,
               tokens_in: int | None = None, tokens_out: int | None = None,
               latency_ms: int | None = None,
               source_refs: list[str] | None = None) -> str:
    """Seal one U-step's run and its proof event in ONE transaction.

    `output` is a validated contract instance — a claim or an
    `Abstained`. It is never a raw model response: by the time it
    reaches here it has already passed the typed edge, which is the
    injection firewall E5.2 names.
    """
    if step not in STEPS:
        raise ValueError(f"unknown U-step {step!r}")
    abstained = isinstance(output, Abstained)
    literal = LITERALS[abstained]
    body = output.model_dump(mode="json")
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                "model_id, model_version, prompt_hash, input_refs, output, "
                "confidence, tokens_in, tokens_out, latency_ms, source_refs) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
                "RETURNING run_id",
                (tenant_id, card_id, step, model_id, model_version,
                 prompt_hash(prompt), json.dumps(input_refs),
                 json.dumps(body), confidence, tokens_in, tokens_out,
                 latency_ms, json.dumps(source_refs or [])))
            run_id = cur.fetchone()[0]
            # The proof payload names the run and the pin — never the
            # model's prose (§5.0 step 2: only hashes enter the log).
            payload = {"step": step, "ai_run_id": str(run_id),
                       "model": {"id": model_id, "version": model_version}}
            if abstained:
                payload["cause"] = output.cause
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps(payload)))
    return str(run_id)
