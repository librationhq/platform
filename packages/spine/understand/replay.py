"""Recorded-transcript replay — Q-8's CI half, made honest.

**THE COLLISION Q-8 NAMES.** AC-6 requires the eval harness to run a
first golden set in CI. AC-8 makes a gate command that is not found a
FAILURE. Both hold the moment CI has no model key — the gate must run,
and it cannot call a provider. Recorded replay is the resolution: the
gate always runs, against transcripts in CI and live locally/nightly.

**AND IT IS THE EASIEST THING IN THIS REPO TO MAKE DISHONEST.** A replay
harness has three ways to be green while testing nothing, and each one
reads as a kindness:

1. a MISSING recording that SKIPS — CI green, nothing exercised;
2. a STALE recording that replays anyway — green against yesterday's
   prompt, which is worse than untested because it looks tested;
3. a harness that replays through a COPY of the pipeline rather than the
   pipeline, so what CI proves is that the copy works.

All three are refused here. A missing recording raises. A prompt whose
hash does not match its recording raises — §5.1 seals `prompt_hash` into
`ai_runs` precisely because the prompt IS part of what was asked, so a
changed prompt makes the recording an answer to a different question.
And `replay_client` implements the SAME `call(step, prompt, on_progress)`
contract the real runner takes, so the pipeline under test is the real
one (§IX.10: assert the property, never a proxy).

**WHAT REPLAY DOES NOT WITNESS, said plainly:** timing. It returns
immediately and makes no attempt to simulate a provider's pace, so it
proves nothing about §5.1's first-progress budget, the hard timeout, or
the breaker. Those are witnessed against local servers that stall and
dribble (`test_client`) and against fakes that hang and refuse
(`test_pipeline`). Replay's job is SEMANTICS — given this report, does
the pipeline reach these claims — and a harness that quietly implied
otherwise would be the fourth dishonest kindness.

**THE RECORDINGS CARRY MODEL PARAPHRASES** (W5-1: "a model's paraphrase
is new bytes"), so every golden input is fictional register by
construction and the recordings live where the PII lint can see them.
"""
from __future__ import annotations

import json
import pathlib

from packages.spine.understand.runs import prompt_hash


class RecordingMissing(RuntimeError):
    """No transcript for this step. NEVER a skip.

    A harness that skipped here would report green for a golden set it
    never ran — the precise shape AC-8 calls a failure.
    """


class RecordingStale(RuntimeError):
    """The prompt changed since the transcript was recorded.

    Not a warning. §5.1 seals `prompt_hash` into `ai_runs` because the
    prompt is part of what was asked; replaying an old answer against a
    new question is a green light for a test that no longer exists.
    """


def prompt_fingerprint(prompt) -> str:
    """The same digest `runs.prompt_hash` seals, in hex.

    Deliberately the SAME function, not a second one that happens to
    agree today: a transcript keyed by a digest the store does not use
    could drift from the sealed record without either side noticing.

    **AND IT SAID THAT WHILE BEING A SECOND ONE.** This re-implemented
    `sha256(prompt.encode())` inline — agreeing with `runs.prompt_hash`
    by coincidence of two identical bodies, which is exactly the drift
    the sentence above forbids. The system turn (C5-3) is what turned
    the latent duplication into a real one: `prompt_hash` grew a
    two-turn form, this did not, and a `Prompt` here would have died on
    `.encode` — or worse, silently keyed a transcript to the person's
    words alone. It now CALLS the sealing function.
    """
    return prompt_hash(prompt).hex()


def load_transcript(path: pathlib.Path) -> dict:
    """{step: {"prompt_sha256": ..., "response": {...}}}"""
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{path} is not a transcript")
    return data


def verify_transcript(transcript: dict, prompts: dict) -> None:
    """PREFLIGHT. Raise before a single step runs.

    **The per-call check alone is not enough, and a golden test proved
    it.** `run_pipeline` catches whatever `call` raises and turns it into
    an abstention — that is exactly right for a provider that failed,
    and exactly wrong for a STALE TRANSCRIPT, which is our bug and not
    the model's. Swallowed that way, a stale golden case surfaces as a
    routing surprise ("why is this card in triage?") instead of the one
    sentence that would fix it. So staleness is settled before the run,
    where nothing can convert it into a claim about the model.
    """
    for step, prompt in prompts.items():
        entry = transcript.get(step)
        if entry is None:
            raise RecordingMissing(
                f"no recording for step {step!r} — a golden set with a "
                "missing transcript is not a passing run (AC-8)")
        # SHAPE, not just digest. A door passed
        # `{"prompt_sha256": <correct>}` with no `response`: the
        # preflight waved it through, `call` raised `KeyError`, and
        # `run_pipeline` converted that into `Abstained(transport_error)`
        # — our own broken transcript sealed as a claim about the model,
        # which is the exact dishonest kindness this module refuses.
        #
        # **AND THE FIRST FIX TESTED KEY PRESENCE, NOT VALUE**, which
        # sealed something WORSE than what it cured: `"response": null`
        # (or a string, a list, a number) passed, and the pipeline then
        # sealed `invalid_output` — a positive claim that THE MODEL
        # emitted non-conforming output. Worse than `transport_error`
        # twice over, because `invalid_output` is excluded BY NAME from
        # §5.1a(iv)'s outage set ("the model answered, just badly"), so
        # our broken transcript also silently reordered triage.
        if not isinstance(entry, dict) \
                or not isinstance(entry.get("response"), dict) \
                or "prompt_sha256" not in entry:
            raise RecordingMissing(
                f"step {step!r}: the transcript entry is not a recording "
                "(needs `prompt_sha256` and `response`)")
        if entry["prompt_sha256"] != prompt_fingerprint(prompt):
            raise RecordingStale(
                f"step {step!r}: the prompt changed since this transcript "
                "was recorded. Re-record against a live model; replaying "
                "the old answer would test a question nobody is asking "
                "any more.")


def replay_pipeline(conn, *, transcript: dict, prompts: dict, **kwargs):
    """Preflight, THEN run THE pipeline. The only entry that cannot skip
    either.

    `verify_transcript` was opt-in, so "staleness is settled before a
    single step runs" was a property of one test's helper rather than of
    this module. And the first version took `run_pipeline` as an
    ARGUMENT — so the module that names "a harness that replays through
    a COPY of the pipeline rather than the pipeline" as its third
    dishonest kindness made the pipeline caller-supplied. No cycle
    forced it: `pipeline.py` does not import this module. Imported
    directly now; deleting the possibility beats documenting it.
    """
    from packages.spine.understand.pipeline import run_pipeline
    verify_transcript(transcript, prompts)
    return run_pipeline(conn, call=_replay_client(transcript),
                        prompts=prompts, **kwargs)


def _replay_client(transcript: dict):
    """A `call(step, prompt, on_progress)` over a recorded transcript.

    **PRIVATE, because public was the possibility this module claimed to
    delete and only documented.** A door reached it directly and drove a
    STALE transcript through the real pipeline with no exception at all:
    route `triage_review`, `causes=['transport_error']` — our bug sealed
    as the model's. Worse than the docstring admitted: `transport_error`
    is in §5.1a(iv)'s outage trigger set, so a stale transcript of ours
    also floored LEP cards into the protected lane. `replay_pipeline` is
    the entry point; the underscore is the honest signal.

    Reports progress before returning, because the real contract does —
    a replay that skipped `on_progress` would exercise a path the live
    client never takes, and the runner would judge every replayed step
    as `first_progress`.
    """
    def call(step: str, prompt: str, on_progress):
        entry = transcript.get(step)
        if entry is None:
            raise RecordingMissing(
                f"no recording for step {step!r} — a golden set with a "
                "missing transcript is not a passing run (AC-8)")
        want = entry["prompt_sha256"]
        got = prompt_fingerprint(prompt)
        if want != got:
            raise RecordingStale(
                f"step {step!r}: the prompt changed since this transcript "
                f"was recorded (recorded {want[:12]}…, now {got[:12]}…). "
                "Re-record against a live model; replaying the old answer "
                "would test a question nobody is asking any more.")
        on_progress()
        return entry["response"]
    return call
