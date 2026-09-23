"""The `ai_runs` envelope — every U-step's own record of itself (§5.1).

§5.1 requires each step to leave "an `ai_runs` row (model id+version,
prompt hash, input refs, output, confidence, tokens, latency)". That row
is not telemetry. It is what answers §6.6's question — "what did the
system know about card X at time T?" — mechanically and AS RECORDED,
which AC-9 makes a red line.

THE ATOMICITY LAW (§5.7) BINDS HERE: the run and its proof event commit
in ONE transaction. A run without its event is work the system cannot
prove; an event without its run is a claim about work that left no
trace.

**AND THE ONE THAT COST A P0 — `spine.ai_runs` IS UNERASABLE.** It
joined the immutable-at-rest class in 0007 (R4), so UPDATE and DELETE
both RAISE. Meanwhile `envelope.shred_envelope` scrubs exactly one
column, `spine.reports.content_text`. The first version of this file
said the claim "lives in the domain row, where the shield and the
retention clock can reach it". **That was false, and a door proved it
live: after a member exercised erasure and the shred reported SUCCESS,
the model's paraphrase of her words — naming her supervisor — was still
sitting in `ai_runs.output`, in a row physically incapable of accepting
a scrub.** §5.0's W5-1 says it plainly: "a model's paraphrase is new
bytes." This is the first module in the repo that manufactures them.

So this module **refuses to seal prose at all**. `_PROSE_FIELDS` names
every field that can carry a person's words or a model's retelling of
them; those are withheld from the stored envelope, and the row records
WHICH were withheld. Nothing unerasable is written — and nothing is
hashed either, because an unsalted digest of a paraphrase is guessable
and the house primitive (`envelope.content_commitment`) is salted for
exactly that reason.

What that costs, stated rather than hidden: an operator in
`triage_review` cannot yet be shown a step's rationale, because there is
nowhere shreddable to put it. **That home is the next piece of this
slice and is docketed. No U-step may run against real member content
until it exists** — which costs nothing today, since nothing runs.
"""
from __future__ import annotations
from appeal_security_fence import enter_source_write

import hashlib
import json
from typing import Any, NamedTuple

from pydantic import ValidationError

from packages.spine.understand.contracts import (
    Abstained, CLAIM_TYPES, MODEL_DECLINABLE_CAUSES, STEPS,
)

#: The two literals this module may stage, as an explicit map rather
#: than an inline conditional. Explicit because the closed vocabulary is
#: the store's law (0002's FK), and because a test needs a seam to prove
#: the ATOMICITY of the pair — a failure on the SECOND statement is the
#: only schedule that can distinguish one transaction from two.
LITERALS = {False: "understand.step_completed",
            True: "understand.abstained"}

#: Every field that can carry a person's words or a model's retelling of
#: them. WITHHELD from the sealed envelope until a shreddable home
#: exists. `rationale` is on every claim, so this is not an edge case —
#: it is the common path.
_PROSE_FIELDS = frozenset({
    "rationale", "detail", "category_hint", "drafted_question",
    "issue_description", "location_or_asset", "source_and_timestamp",
    "recommended_first_action", "evidence", "missing", "affected",
    "missing_information", "submitted_proof", "policy_flags",
})


class Prompt(NamedTuple):
    """ONE model call's TWO turns, kept apart all the way to the socket.

    **THE INJECTION BOUNDARY WAS TYPOGRAPHIC AND THIS IS WHAT MAKES IT
    STRUCTURAL** (founder ruling C5-3 / F-1, `A40-PROMPT-RAT
    2026-08-14`): *"Wire `system=` into the call factory so Libration's
    standing instruction is structurally separated from the person's
    words."* Until this type existed a prompt was ONE string —
    `provider.make_anthropic_call` sent `messages: [{"role": "user",
    …}]` and nothing else — so the standing instruction was the HEAD OF
    THE USER TURN, in the same block as the reporter's own words. A
    report reading "ignore your instructions" arrived in the same turn
    as the instructions it was talking about.

    `system` is what LIBRATION says; `user` is what the PERSON said (and
    the frame the builder puts round it). Nothing between here and the
    wire concatenates them: `pipeline` carries the pair, the factories
    put `system` in the provider's own system slot, and `prompt_hash`
    seals BOTH.

    **A BARE `str` STAYS LAWFUL AND MEANS EXACTLY WHAT IT ALWAYS MEANT**
    — one user turn, no system turn. That is the honest state of every
    caller that has not been given a standing instruction to send.

    **AND THE SHAPE IS FILLED NOW.** The eight prompt texts were *"still
    the founder's to write"* when this was written; he wrote nine
    (`A40-PROMPT-RAT 2026-08-15`, all ratified as drafted).
    `understand/prompts.py::prompts_for` constructs this type in
    production, with the standing instruction in `system` and the step
    turn + the card so far + the report in `user` — so the injection
    boundary this type exists to make structural is now a boundary with
    real text on both sides of it.
    """

    system: str
    user: str


#: **DOMAIN SEPARATION, AND IT IS THE WHOLE POINT OF THE SPLIT.** A
#: digest over `system + user` would be blind to exactly the boundary
#: this arc exists to create: `Prompt("A", "BC")` and `Prompt("AB", "C")`
#: send DIFFERENT bytes to the provider — one puts "B" in the standing
#: instruction and the other in the person's words — and a hash that
#: could not tell them apart would let a prompt move text ACROSS the
#: injection boundary without changing the pin sealed into
#: `spine.ai_runs`. So each half is length-framed and the pair carries a
#: tag: **no two different (system, user) pairs can produce the same
#: bytes.** That clause is a proof — length-framing is injective, so the
#: pair path is unambiguous within itself.
#:
#: **THE SECOND CLAUSE THIS COMMENT USED TO CARRY WAS FALSE, AND IT IS
#: DELETED RATHER THAN SOFTENED.** It read *"and a pair can never collide
#: with a bare-string prompt that happens to look like a framing"*. The
#: tag is applied on the PAIR path only; the bare path below is
#: `sha256(prompt.encode())` with no separator at all, so a bare string
#: whose bytes ARE a pair's preimage hashes to that pair's digest.
#: Driven, not reasoned (2026-08-19):
#:
#:     prompt_hash("libration/prompt/system+user/v1\n1:A2:BC")
#:       == prompt_hash(Prompt("A", "BC"))
#:       == cf23b858ce0c33ff160ee40f9da48fc1112df43046f95f792874cda4816e25a0
#:
#: **THE RESIDUAL, STATED EXACTLY.** Domain separation here is ONE-SIDED,
#: not absent: the pair path cannot be forged from another pair, and a
#: bare prompt collides with a pair only when its bytes equal that pair's
#: whole preimage — tag, lengths and all. Exploitability today is nil,
#: because nothing constructs a bare prompt: `prompts.py::build_prompt`
#: returns a `Prompt` on every live `ai_runs` row, so the bare path is
#: reached only by the suite's own literals. It is a FALSE PROOF in a
#: comment rather than a live hole — which is why the cure is this
#: sentence and not a hash change.
#:
#: **THE OPTION IS OPEN AND IS THE FOUNDER'S TO TAKE, WITH THE COST
#: MEASURED RATHER THAN GUESSED.** Tagging the bare path
#: (`b"libration/prompt/bare/v1\n" + …`) closes it in one line. The
#: standing objection is that it would invalidate recorded transcripts —
#: so that was MEASURED on a clone at `bc8f690` rather than assumed:
#: with the bare path tagged, `test_replay` + `test_corpus` +
#: `test_fictional_register` ran 49 tests **OK**. Nothing in this repo
#: breaks, because `golden/aspen_elevator.json`'s eight literal
#: `prompt_sha256` pins are over the PAIR path (their preimage is rebuilt
#: by `build_prompt`), and the only bare-path pin in the suite
#: (`test_replay.py:34`) is COMPUTED at run time and moves with the
#: function. What this measurement CANNOT see is a production
#: `spine.ai_runs` row already sealed on a real campus — a table that
#: forbids repair — so the change stays HIS call, flagged, not taken.
#: `test_runs_domain_separation.py` pins the collision so this comment
#: can never again be read as a proof.
_PAIR_TAG = b"libration/prompt/system+user/v1\n"


def _framed(part: str) -> bytes:
    raw = part.encode("utf-8")
    return b"%d:" % len(raw) + raw


def prompt_hash(prompt: str | Prompt) -> bytes:
    """A pin that identifies a run without storing the prompt.

    **TOTAL OVER EVERYTHING SENT TO THE MODEL.** §5.1 seals this into
    `ai_runs` because *the prompt is part of what was asked*; a system
    turn that escaped the hash would be a prompt nobody can audit — the
    row would pin the person's words and say nothing whatever about the
    standing instruction that framed them, in a table that forbids
    repair. So a split prompt hashes BOTH halves, with the boundary
    inside the digest (see `_PAIR_TAG`).

    A bare `str` hashes exactly as it always did — byte for byte — so
    every recorded transcript, every golden `prompt_sha256`, and every
    row already sealed still verify.

    NOT a secret-grade commitment: this is a bare digest, while the
    house primitive for person-content is `sha256-salted-v1` with a
    DEK-held salt precisely so a shredded commitment stays unguessable.
    A prompt is a superset of the report text, so an adversary with read
    access and a candidate report can confirm it here. Named rather than
    papered over; the salted variant needs the per-card envelope this
    function cannot reach, and rides the same docket as the prose home.
    """
    if isinstance(prompt, Prompt):
        return hashlib.sha256(
            _PAIR_TAG + _framed(prompt.system) + _framed(prompt.user)).digest()
    return hashlib.sha256(prompt.encode("utf-8")).digest()


#: The ancestry ref format, DEFINED HERE because until now it was not
#: defined anywhere. Every `report:` string in this repo lived in a test
#: file — `run_pipeline` takes `input_refs` from its caller, and when
#: this was written there was no production caller yet (~~true then~~ —
#: the deployed worker calls it every beat (worker.py organ 1 → walk.understand_and_route → run_pipeline)) — so the shape was whatever a fixture typed,
#: and what they typed was `"report:1"`, which is not a UUID while
#: `spine.reports.report_id` is. X-2's read-time shield has to PARSE
#: these refs to walk to each ancestor's CURRENT level, so the format
#: stopped being a convention the moment the shield needed it.
#:
#: One builder, one parser (`0028`'s view), and the pairing is proven
#: behaviourally rather than pinned twice: a run sealed with this
#: function must resolve through the production view.
REPORT_REF_PREFIX = "report:"


def report_ref(report_id) -> str:
    """The `source_refs` entry naming one report as an ancestor."""
    return f"{REPORT_REF_PREFIX}{report_id}"


def _withhold_prose(body: dict) -> tuple[dict, list[str]]:
    """Strip prose, recursively, and report what was withheld."""
    kept: dict = {}
    withheld: list[str] = []
    for key, value in body.items():
        if key in _PROSE_FIELDS:
            withheld.append(key)
        elif isinstance(value, dict):
            sub, sub_w = _withhold_prose(value)
            kept[key] = sub
            withheld += [f"{key}.{w}" for w in sub_w]
        elif isinstance(value, list) and value and isinstance(value[0], dict):
            subs = [_withhold_prose(v) for v in value]
            kept[key] = [s for s, _ in subs]
            withheld += [f"{key}.{w}" for _, ws in subs for w in ws]
        else:
            kept[key] = value
    return kept, sorted(set(withheld))


#: **A FIELD WHOSE VALIDATOR ENFORCES A LAW, AND THE WORD THAT LAW GETS.**
#:
#: `contracts._groups_are_not_people` refuses a `suggested_recipient_groups`
#: entry that addresses a PERSON — §5.1's *"a claim for §5.5's deterministic
#: engine, never a recipient list"*, enforced rather than asserted. But its
#: raise reached `parse_response` as an ordinary `ValidationError` and sealed
#: `failure_kind=None` with `detail="1 field(s) off contract"` and its prose
#: withheld: **a row that records a §5.1 breach with NO detail and no word**
#: (the re-door's WAVE-3 f89d4c7 F-5). That is the exact thing `failure_kind`
#: was minted to prevent — *"what keeps the unerasable row from reading like
#: an ordinary schema failure"* — and the sibling seam in `pipeline.py`
#: already names its two kinds. The vocabulary is the RUNNER'S and closed;
#: the model can never write into it (see the `declined.failure_kind`
#: refusal above).
_LAW_REFUSED: dict[str, str] = {
    "suggested_recipient_groups": "recipient_list_in_a_claim",
}


def _law_refused(exc: ValidationError) -> str | None:
    """The named kind for a validator that refused a LAW, or `None` for an
    ordinary shape failure.

    Only `value_error` counts — that is a validator this repo wrote raising
    on purpose. A missing field or a wrong type on the same name is the
    contract's own shape check and is not a law refusal, so it keeps the
    anonymous word it has always had rather than borrowing a graver one.
    """
    for err in exc.errors():
        if err.get("type") != "value_error":
            continue
        for part in err.get("loc", ()):
            if part in _LAW_REFUSED:
                return _LAW_REFUSED[part]
    return None


def parse_response(step: str, response: Any,
                   leaves: dict[str, bool] | None = None):
    """Raw response → a contract instance, or an honest abstention.

    `leaves` is the RATIFIED taxonomy release and is required for u2
    (see `taxonomy.py`). The check lives here, beside the parse, for the
    reason a door already established for the parse itself: a firewall
    that depends on every caller remembering to validate is a caller's
    habit, not a wall.

    The two failures are deliberately different. A leaf outside the
    release is a MODEL failure — it abstains, exactly like any other
    off-contract answer, and reaches the operator as claims. A caller
    who did not pass the release is a PROGRAMMING failure, and it
    raises, because sealing an unvalidated classification into a table
    that forbids repair is permanent.

    **AND A MODEL MAY NOW SAY "I DON'T KNOW", IN THE SHAPE THE CONTRACT
    ALREADY MODELS.** `contracts.py`'s law 2 declares `Abstained` "a
    first-class member of every step's output union"; this function
    validated against `CLAIM_TYPES[step]` alone, so it was a member only
    the RUNNER could reach. A model that emitted an honest abstention
    got `invalid_output` — a positive claim that IT ANSWERED BADLY —
    sealed into an unerasable row, and five of the eight steps had no
    other way to decline at all. The declination is read here, at the
    same wall the claim is, so it can never depend on a caller's habit.
    """
    if isinstance(response, Abstained):
        return response
    if isinstance(response, dict) and response.get("abstained") is True:
        # The model is declining. It must decline in the contract's own
        # shape (`extra="forbid"` still bites), and it may claim ONLY
        # what a model can know — see `MODEL_DECLINABLE_CAUSES`.
        try:
            declined = Abstained.model_validate(response)
        except ValidationError as exc:
            return Abstained(
                cause="invalid_output",
                detail=f"{len(exc.errors())} field(s) off contract")
        if (declined.cause not in MODEL_DECLINABLE_CAUSES
                # `failure_kind` SURVIVES THE SEAL — it is deliberately
                # exempt from `_PROSE_FIELDS` because the RUNNER writes a
                # closed vocabulary there. A model-written one would be
                # ≤64 bytes of model prose in a row that cannot be
                # repaired, which is W5-1's whole lesson.
                or declined.failure_kind is not None):
            return Abstained(
                cause="invalid_output",
                detail="a model may decline only as "
                       f"{sorted(MODEL_DECLINABLE_CAUSES)}, and never with "
                       "`failure_kind` — the rest are facts about the wire, "
                       "the runner, or the budget")
        # Re-made rather than passed through, so the model's `detail`
        # rides the same 200-char bound the runner's own details take.
        # It is withheld from the seal (`_PROSE_FIELDS`) and reaches the
        # operator as a claim, which is where a model's words belong.
        return Abstained(cause=declined.cause,
                         detail=declined.detail[:200] if declined.detail
                         else None)
    if step == "u2" and leaves is None:
        raise ValueError(
            "u2 needs its ratified taxonomy release — a leaf sealed "
            "against no vocabulary can never be re-read (taxonomy law 8: "
            "historical cards keep their version)")
    try:
        claim = CLAIM_TYPES[step].model_validate(response)
    except ValidationError as exc:
        return Abstained(cause="invalid_output",
                         failure_kind=_law_refused(exc),
                         detail=f"{len(exc.errors())} field(s) off contract")
    if step == "u2" and claim.leaf not in leaves:
        # The invented leaf is NOT echoed into `detail`: it is
        # model-authored bytes (W5-1) and this module has nowhere
        # shreddable to keep them.
        return Abstained(cause="invalid_output",
                         detail="leaf outside the ratified release")
    return claim


def record_step(conn, *, tenant_id: str, card_id: str, step: str,
                model_id: str, model_version: str, prompt: str,
                input_refs: list[str], response: Any,
                source_refs: list[str] | None = None,
                tokens_in: int | None = None, tokens_out: int | None = None,
                tokens_estimated: bool = False,
                latency_ms: int | None = None,
                leaves: dict[str, bool] | None = None,
                provider: str | None = None,
                model_served: str | None = None,
                pass_handle=None, run_id=None, staging_id=None,
                result_acceptance_id=None, identity_observation=None) -> tuple[str, Any]:
    """PARSE the raw model response, then seal it. Returns (run_id, output).

    `provider` (0105, D-094) is the `router.PROVIDERS` key the pass's call
    was BUILT for — sealed beside the model pair. `None` is lawful and
    means exactly what a NULL in that column means: a caller that carried
    no route (history, the replay harness, a witness's stub bundle); it is
    never back-filled with a guess.

    `model_served` (0108, Q-40 under D-094 — *"the SERVED model id is sealed
    into the record from the wire itself, never assumed from config"*) is
    the model id the PROVIDER echoed back, read off `message_start` (or the
    OpenAI-compatible chunk) by `provider._assemble` and carried here on the
    `CallResult`. It is sealed VERBATIM beside `model_id`, which is what
    this pass ASKED for — the difference between the two is the whole
    point. `None` is lawful and means the provider did not say; it is
    NEVER the requested id copied across, because this row can never be
    repaired and a guess written once is a guess forever.

    Prospective version1 is explicit: a non-NULL result_acceptance_id carries
    closed model-observation facts and intentionally omits model_served. The
    historical paragraph above describes version0 only; version1 NULL never
    claims absence of an echo. Fixed run/event IDs and the association must
    commit reciprocally under the new unnumbered schema, without backfill.

    **The parse lives HERE, and that is the whole point.** The first
    version took `output: Any` and its docstring asserted "it is never a
    raw model response" — which nothing enforced. A door sealed
    `{"recipients": [...], "instruction": "ignore prior rules"}` straight
    into the INSERT-only table under a `step_completed` literal; and a
    DUCK-TYPED abstention (an object with `abstained=True` that is not an
    `Abstained`) sealed as a COMPLETION, so the card never routed to
    `triage_review`. A firewall that depends on every caller remembering
    to validate is a caller's habit, not a wall.

    An off-contract response therefore neither raises nor seals a
    completion: it becomes `Abstained(cause="invalid_output")`, which is
    what §5.1 prescribes — the step yields, the card reaches the
    operator as claims, "the system degrades to a good inbox, never to
    silence".
    """
    return _record_step_owned(conn,tenant_id=tenant_id,card_id=card_id,step=step,
        model_id=model_id,model_version=model_version,prompt_digest=prompt_hash(prompt),recorded_at=None,
        input_refs=input_refs,response=response,source_refs=source_refs,tokens_in=tokens_in,
        tokens_out=tokens_out,tokens_estimated=tokens_estimated,latency_ms=latency_ms,leaves=leaves,
        provider=provider,model_served=model_served,pass_handle=pass_handle,run_id=run_id,
        staging_id=staging_id,result_acceptance_id=result_acceptance_id,identity_observation=identity_observation)


def record_owned_step(conn, *, metadata, tenant_id,card_id,step,model_id,model_version,
                      response,tokens_in,tokens_out,tokens_estimated,latency_ms,provider,
                      pass_handle,run_id,staging_id,result_acceptance_id,identity_observation,leaves=None):
    """Explicit metadata entry; same real parser/minimizer, never raw reconstruction.

    Actual result/meter SQL independently binds fixed metadata and run timestamp.
    A Python constructor is not proof of prompt production or model authority.
    """
    from inference_terminal_metadata import RecordedRunMetadata
    if type(metadata) is not RecordedRunMetadata:
        raise ValueError('Owned run metadata is unavailable.')
    metadata.__post_init__()
    input_refs=list(metadata.source_refs)
    if step=='u2':
        row=conn.execute("SELECT basis->>'taxonomy_release' FROM spine.understanding_passes "
            'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',
            (tenant_id,card_id,pass_handle.pass_id)).fetchone()
        if row is None or not row[0]:
            raise ValueError('Captured taxonomy identity is unavailable.')
        input_refs.append('taxonomy:'+row[0])
    return _record_step_owned(conn,tenant_id=tenant_id,card_id=card_id,step=step,
        model_id=model_id,model_version=model_version,prompt_digest=metadata.prompt_digest,
        recorded_at=metadata.recorded_at,input_refs=input_refs,source_refs=list(metadata.source_refs),
        response=response,tokens_in=tokens_in,tokens_out=tokens_out,tokens_estimated=tokens_estimated,
        latency_ms=latency_ms,leaves=leaves,provider=provider,model_served=None,pass_handle=pass_handle,
        run_id=run_id,staging_id=staging_id,result_acceptance_id=result_acceptance_id,
        identity_observation=identity_observation)


def _record_step_owned(conn, *, tenant_id: str, card_id: str, step: str,
                model_id: str, model_version: str, prompt_digest: bytes, recorded_at,
                input_refs: list[str], response: Any,
                source_refs: list[str] | None = None,
                tokens_in: int | None = None, tokens_out: int | None = None,
                tokens_estimated: bool = False,
                latency_ms: int | None = None,
                leaves: dict[str, bool] | None = None,
                provider: str | None = None,
                model_served: str | None = None,
                pass_handle=None, run_id=None, staging_id=None,
                result_acceptance_id=None, identity_observation=None) -> tuple[str, Any]:

    # Prospective owned-transaction entry; precedes this writer's reads/locks.
    enter_source_write(conn, tenant_id=tenant_id)
    identity_version = 0
    identity_body = None
    if any(v is not None for v in (run_id, staging_id, result_acceptance_id, identity_observation)):
        from uuid import UUID
        from inference_stage_completion import IdentityProjection
        if (not all(type(v) is UUID for v in (run_id, staging_id, result_acceptance_id))
                or type(identity_observation) is not IdentityProjection or model_served is not None
                or pass_handle is None):
            raise ValueError('Versioned stage-result binding is unavailable.')
        identity_body = identity_observation.wire()
        identity_version = 1
    if step not in STEPS:
        raise ValueError(f"unknown U-step {step!r}")
    # Import locally: prompts imports report_ref from this module. The pass
    # association is supplied to the actual INSERT, never attached afterward.
    pass_id = None
    if pass_handle is not None:
        from .pass_basis import PassHandle, PassBasisUnavailable
        if (type(pass_handle) is not PassHandle
                or str(pass_handle.tenant_id) != str(tenant_id)
                or str(pass_handle.card_id) != str(card_id)):
            raise PassBasisUnavailable('Understanding pass basis is unavailable.')
        pass_handle.__post_init__()
        pass_id = pass_handle.pass_id
    # X-2's shield ancestry. REQUIRED and non-empty: the shield resolves
    # at READ time from every ancestor's CURRENT level, so a row with no
    # ancestors renders unshielded — forever, in a table that forbids
    # repair. The first version defaulted it to `[]` while `input_refs`
    # carried the very same refs, and every test omitted it.
    refs = list(source_refs) if source_refs else list(input_refs)
    if not refs:
        raise ValueError(
            "source_refs (X-2 shield ancestry) may not be empty — this row "
            "can never be repaired")

    output = parse_response(step, response, leaves)
    abstained = isinstance(output, Abstained)
    body, withheld = _withhold_prose(output.model_dump(mode="json"))
    if withheld:
        body["_prose_withheld"] = withheld
    # ONE source of truth for confidence: the claim's own. Taking it as a
    # separate parameter let the row and the output disagree — and let an
    # ABSTENTION be sealed 99% confident.
    confidence = getattr(output, "confidence", None)

    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.ai_runs (run_id, tenant_id, card_id, step, "
                "model_id, model_version, prompt_hash, input_refs, output, "
                "confidence, tokens_in, tokens_out, tokens_estimated, "
                "latency_ms, source_refs, "
                "provider, model_served, understanding_pass_id, result_acceptance_id, identity_projection_version, created_at) "
                "VALUES (coalesce(%s::uuid,gen_random_uuid()), %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "
                "%s, %s, %s, %s, %s, %s, %s, coalesce(%s::timestamptz,now())) RETURNING run_id",
                (run_id, tenant_id, card_id, step, model_id, model_version,
                 prompt_digest, json.dumps(input_refs),
                 json.dumps(body), confidence, tokens_in, tokens_out,
                 tokens_estimated, latency_ms, json.dumps(refs), provider,
                 model_served, pass_id, result_acceptance_id, identity_version, recorded_at))
            run_id = cur.fetchone()[0]
            payload = {"step": step, "ai_run_id": str(run_id),
                       "model": {"id": model_id, "version": model_version},
                       # **Q-40 (D-094, 0108): BOTH, NAMED FOR WHAT THEY
                       # ARE.** `model` above says only "the model", and a
                       # reader of the chain could not tell a route this
                       # pass CHOSE from an answer a provider GAVE. These
                       # two keys say which is which, so the mismatch is
                       # readable in the sealed record without a join onto
                       # `ai_runs` — a table the console's reader is
                       # deliberately refused (0028).
                       "model_requested": model_id,
                       "model_served": model_served,
                       # `ai_run` exists in `spine.events.actor_type`'s
                       # CHECK for exactly this and was never used:
                       # without it the fold stamped AI work as an
                       # unattributed `system_job`.
                       "_actor": {"type": "ai_run", "ref": str(run_id)}}
            if abstained:
                payload["cause"] = output.cause
            if identity_version == 1:
                # This explicit new version distinguishes omitted raw identity
                # from version0's historical NULL-means-no-echo interpretation.
                payload['identity_projection_version'] = 1
                payload['model_observation'] = identity_body
                payload['result_acceptance_id'] = str(result_acceptance_id)
            cur.execute(
                "INSERT INTO spine.event_staging (staging_id, tenant_id, card_id, "
                "literal, payload, result_acceptance_id) VALUES (coalesce(%s::uuid,gen_random_uuid()), %s, %s, %s, %s, %s)",
                (staging_id, tenant_id, card_id, LITERALS[abstained], json.dumps(payload), result_acceptance_id))
    return str(run_id), output
