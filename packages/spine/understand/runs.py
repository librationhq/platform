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
both RAISE. Meanwhile `envelope.shred_envelope` scrubbed exactly one
column, `spine.reports.content_text` (~~scrubs~~ — PAST TENSE SINCE
0124, which is the cure this paragraph's harm earned; it now erases the
person's whole slice). The first version of this file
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
WHICH were withheld. Nothing unerasable is written — and ~~nothing is
hashed either~~ **SINCE 0124 A COMMITMENT IS SEALED, AND IT IS SALTED**,
because an unsalted digest of a paraphrase is guessable and the house
primitive (`envelope.content_commitment`) is salted for exactly that
reason. The clause that stood here was true only while there was no
envelope to take a salt from; there is one now, and a store with no
commitment binding it to its run would be prose nobody can prove the
model wrote.

~~What that costs, stated rather than hidden: an operator in
`triage_review` cannot yet be shown a step's rationale, because there is
nowhere shreddable to put it. **That home is the next piece of this
slice and is docketed.**~~ **THE HOME EXISTS (0124), and the cost is
paid back.** The withheld prose is now written to `spine.ai_prose` — a
table deliberately OUTSIDE 0007 R4's immutable class, because prose in a
row that forbids UPDATE is prose a member can never erase — under an
`ai_prose` envelope on the ANCESTOR REPORT's slice, and
`envelope.shred_envelope` erases that whole slice, so **the one act that
erases the report erases the paraphrase of it**. What keeps the store
honest is not immutability but a SALTED commitment sealed here, into the
unerasable row, whose salt dies with the envelope (E10.3, D-022): after
the erasure the digest is neither recomputable nor guessable.

Withholding is still the answer whenever the ancestry does not resolve
to exactly ONE (card × reporter) slice — see `_prose_slice`. A
paraphrase of two people kept under one person's envelope would let one
member's erasure report SUCCESS while the other's words stayed, which is
the P0 this store exists to end.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, NamedTuple

from pydantic import ValidationError

from packages.spine.reasons import (
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.store.envelope import (
    _lock_slice, content_commitment, ensure_envelope)
from packages.spine.tenancy import assert_session_tenant
from packages.spine.understand.contracts import (
    Abstained, CLAIM_TYPES, MODEL_DECLINABLE_CAUSES, STEPS,
)
from packages.spine.understand.taxonomy import require_taxonomy_leaves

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
    canonical = require_canonical_uuid(report_id, field="report_id")
    return f"{REPORT_REF_PREFIX}{canonical}"


def _require_ref_seq(name: str, refs: object) -> list[str]:
    """Require an exact `list` or `tuple` whose elements are all exact `str`."""
    t = type(refs)
    if t is not list and t is not tuple:
        raise ValueError(
            f"{name} must be a list or tuple of str, got {t.__name__}"
        )
    out: list[str] = []
    for item in refs:
        if type(item) is not str:
            raise ValueError(
                f"{name} entries must be exact str, got {type(item).__name__}"
            )
        out.append(item)
    return out


def _withhold_prose(body: dict) -> tuple[dict, list[str]]:
    """Strip prose, recursively, and report what was withheld.

    **THE TWO-TUPLE SEAM IS THE ONE THAT EXISTED AT `eb18e29`, AND IT IS
    KEPT BECAUSE IT IS NOT THIS MODULE'S TO MOVE.** 0124's first cut
    widened this function itself to three values and updated the three
    callers inside this file — and left the two OUTSIDE it unpacking two:
    `understand/prompts.py:631`, the ratified renderer the pipeline reaches
    on every pass, and `tests/test_client.py:855`. A door drove it: 23
    `ValueError: too many values to unpack (expected 2, got 3)` across
    `test_client` and `test_prompts`, and `test_corpus` terminating in
    `prompts.py`, against a clean control at base. **`prompts.py` is SEALED
    (`tools/session.py:115`) and its header is the founder's ratification
    ruling, so the caller cannot be edited to meet a new arity — which
    means the arity was never the thing to change.** The prose-keeping
    shape lives beside this one under its own name; this seam is
    byte-compatible with every caller that existed before the landing.
    """
    kept, withheld, _ = _withhold_and_keep_prose(body)
    return kept, withheld


def _withhold_and_keep_prose(body: dict) -> tuple[dict, list[str], dict]:
    """Strip prose, recursively; report what was withheld AND hand it back.

    The third value is the prose ITSELF, in the SAME SHAPE it was removed
    from, for 0124's shreddable store. Before 0124 it was dropped on the
    floor — nothing unerasable was written, and the operator's view of a
    step's rationale went with it.

    **The shape is structural rather than a flat dotted map, and that is
    not a style choice.** `withheld` collapses to `sorted(set(…))`, so
    two elements of a list both withholding `detail` produce ONE name; a
    flat map keyed the same way would keep one element's prose and lose
    the other's silently. Nesting is the only shape under which nothing
    goes missing, and it is also the shape an operator needs to read a
    rationale back where the claim put it.
    """
    kept: dict = {}
    withheld: list[str] = []
    removed: dict = {}
    for key, value in body.items():
        if key in _PROSE_FIELDS:
            withheld.append(key)
            removed[key] = value
        elif isinstance(value, dict):
            sub, sub_w, sub_r = _withhold_and_keep_prose(value)
            kept[key] = sub
            withheld += [f"{key}.{w}" for w in sub_w]
            if sub_r:
                removed[key] = sub_r
        elif isinstance(value, list) and value and isinstance(value[0], dict):
            subs = [_withhold_and_keep_prose(v) for v in value]
            kept[key] = [s for s, _, _ in subs]
            withheld += [f"{key}.{w}" for _, ws, _ in subs for w in ws]
            if any(r for _, _, r in subs):
                removed[key] = [r for _, _, r in subs]
        else:
            kept[key] = value
    return kept, sorted(set(withheld)), removed


def _prose_slice(conn, tenant_id: str, refs: list[str]):
    """The ONE (card_id, reporter_ref) slice this run's prose belongs to.

    A paraphrase belongs to the person whose words it retells, and the
    envelope that can erase it is keyed on that person × that card
    (D-022). This resolves the slice from the SAME ancestry the read-time
    shield walks (`source_refs`, 0028→0030), so the store and the shield
    can never disagree about whose content sits behind the row. It is the
    ANCESTOR's card, never the run's: 0030 measured live that the two can
    differ — a run on card A whose ancestry is a report on card B.

    **`None` is an ANSWER, not an error**, and it has two causes that
    deserve to be named apart:

      · *no ref resolves* — the honest state of every caller that seals a
        synthetic ancestry (`"report:1"` in the suite), and of any ref
        naming a report this tenant cannot see;
      · *more than one slice resolves* — a paraphrase of two people.
        Storing it under ONE person's envelope would let that member's
        erasure report SUCCESS while the other's words stayed.

    Either way `record_step` WITHHOLDS, exactly as it did before 0124.
    The single-slice case is the only live one today: `worker.py::
    _pending_cards` states, measured, that *"no writer here builds a card
    with two reports … so today every card reaching this queue carries
    exactly one"*.
    """
    clean_refs = _require_ref_seq("source_refs", refs)
    ids = []
    for ref in clean_refs:
        if not ref.startswith(REPORT_REF_PREFIX):
            continue
        try:
            # `report:1` is not a UUID and `spine.reports.report_id` is —
            # parsed here rather than handed to the database, which would
            # raise and take the whole seal down with it (the same reason
            # `spine.try_uuid` exists on the read side).
            ids.append(
                require_canonical_uuid(
                    ref[len(REPORT_REF_PREFIX):], field="source_ref"
                )
            )
        except ValueError:
            continue
    if not ids:
        return None
    with conn.cursor() as cur:
        # `assert_session_tenant`, the COMPARING half, because this seam
        # CARRIES the tenant: `record_step` hands `tenant_id` down and
        # this read scopes by it. Where RLS binds and the session names
        # another campus the read comes back EMPTY, `len(rows) != 1`, and
        # the prose is WITHHELD — the pre-0124 harm again, wearing the
        # lawful `None` this function documents. Where it does NOT bind
        # the read resolves ANOTHER campus's (card, reporter) slice and
        # the paraphrase is filed under THAT person's envelope, so their
        # erasure would report SUCCESS over words that were never theirs.
        # `session_tenant`, the sourcing half, is wrong here for the same
        # reason it is right in `prompts.py`: this seam already names the
        # campus, so sourcing a second one could only let this read and
        # `record_step`'s own INSERT disagree.
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT DISTINCT card_id, reporter_ref FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = ANY(%s::uuid[])",
            (tenant_id, ids))
        rows = cur.fetchall()
    return rows[0] if len(rows) == 1 else None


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
    if step == "u2" and leaves is not None:
        leaves = require_taxonomy_leaves(leaves)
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
    if step == "u2":
        leaves = require_taxonomy_leaves(leaves)
    try:
        claim = CLAIM_TYPES[step].model_validate(response)
    except ValidationError as exc:
        return Abstained(cause="invalid_output",
                         failure_kind=_law_refused(exc),
                         detail=f"{len(exc.errors())} field(s) off contract")
    if step == "u2" and claim.leaf not in leaves:
        # The invented leaf is NOT echoed into `detail`: it is
        # model-authored bytes (W5-1). ~~and this module has nowhere
        # shreddable to keep them~~ — CORRECTED BY 0124, which built the
        # home: `detail` is in `_PROSE_FIELDS`, so it now reaches
        # `spine.ai_prose` whenever the ancestry resolves to one slice,
        # and is withheld when it does not. The value still stays out,
        # for the reason that outlives the storage question: an invented
        # leaf is a string the MODEL chose, and it would ride the
        # withheld path on exactly the runs whose ancestry nobody can
        # resolve — present sometimes, gone sometimes, for reasons an
        # operator cannot see. The word we CAN stand behind is ours.
        return Abstained(cause="invalid_output",
                         detail="leaf outside the ratified release")
    return claim


def _slice_already_shredded(conn, tenant_id: str, person_ref: str | None,
                            card_id: str) -> bool:
    """Has this person's `ai_prose` or `report_content` envelope on this card
    ALREADY been erased? Then there is no shreddable home left and
    `record_step` withholds, exactly as it does for an ancestry it cannot
    resolve.

    **A DOOR PROVED THE ALTERNATIVE LIVE, AND IT IS NOT A CRASH THIS
    LANDING MAY LEAVE BEHIND.** `ensure_envelope` looks a slice up with
    `AND shredded_at IS NULL` (`envelope.py:29`, pre-existing), so after
    an erasure it finds nothing and INSERTs — into `dek_envelope_unique`,
    `UNIQUE NULLS NOT DISTINCT (tenant_id, person_ref, data_class,
    card_id)` (`0007:166-167`), which does NOT exclude shredded rows. The
    door drove it: `UniqueViolation: duplicate key value violates unique
    constraint "dek_envelope_unique"`. Both ingredients are pre-existing
    and byte-identical at `eb18e29`; what 0124 adds is the PATH — before
    it `record_step` never called `ensure_envelope` at all, and
    `shred_envelope` marked only the envelope it was handed. After it, a
    member's own erasure is what guarantees the `ai_prose` envelope is
    shredded, and the next automated U-step is what trips the constraint
    — FOREVER, because the shredded row never goes away. It fails closed
    (`pipeline.py`'s `except BaseException` lands the card for a human
    and re-raises), but it fails closed PERMANENTLY, on a path with no
    human in it.

    **WHY THE CURE IS HERE AND NOT IN THE CONSTRAINT OR IN
    `ensure_envelope`.** Widening that lookup, or making the constraint
    partial, changes a shared primitive `intake.py:155` also depends on,
    and a destructive one's neighbourhood at that — the founder's to
    rule, not a maker's. Withholding is this module's OWN existing law
    (`_prose_slice`: *"`None` is an ANSWER, not an error"*), and it is
    right on the merits where it bites: a new paraphrase is not re-stored
    under a dead envelope whose salt no longer exists.

    **SCOPE (#2371): BOTH `ai_prose` AND `report_content` ON THIS SLICE,
    LOCKED `FOR SHARE` AGAINST CONCURRENT `shred_envelope`.**
    An erasure landing BEFORE the first U-step marks `report_content`
    shredded while no `ai_prose` envelope exists yet; checking only
    `ai_prose` allowed a later `record_step` to mint a brand-new
    unshredded `ai_prose` DEK after the member's erasure had already
    completed. Checking `data_class IN ('ai_prose', 'report_content')`
    scoped by `(tenant_id, person_ref, card_id)` closes the sequential
    gap, and locking the slice rows `FOR SHARE` (without filtering
    `shredded_at IS NOT NULL` in SQL, ordered by `data_class` to match
    `shred_envelope`'s `FOR UPDATE` order) serializes against an
    in-flight `shred_envelope` under PostgreSQL `READ COMMITTED` so a
    racing `record_step` waits for the shred to commit and observes
    `shredded_at IS NOT NULL` instead of minting a surviving `ai_prose`
    envelope. Another person's slice on the same card stays untouched.
    """
    person = person_ref or "anonymous"
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # Serialize on the (tenant, person, card) slice BEFORE reading
        # `spine.dek_registry`, matching `shred_envelope` and `ensure_envelope`,
        # so an in-flight `record_step` minting `ai_prose` commits before a
        # racing `shred_envelope` takes its `FOR UPDATE` snapshot (curing the
        # PostgreSQL READ COMMITTED `LockRows` MVCC shred bypass).
        _lock_slice(cur, tenant_id=tenant_id, person_ref=person,
                    card_id=card_id)
        cur.execute(
            "SELECT shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s "
            "AND (person_ref = %s "
            "     OR (%s = 'anonymous' AND person_ref = '')) "
            "AND data_class IN ('ai_prose', 'report_content') "
            "AND card_id = %s "
            "ORDER BY data_class FOR SHARE",
            (tenant_id, person, person, card_id))
        return any(row[0] is not None for row in cur.fetchall())


def record_step(conn, *, tenant_id: str, card_id: str, step: str,
                model_id: str, model_version: str, prompt: str,
                input_refs: list[str], response: Any,
                source_refs: list[str] | None = None,
                tokens_in: int | None = None, tokens_out: int | None = None,
                tokens_estimated: bool = False,
                latency_ms: int | None = None,
                leaves: dict[str, bool] | None = None,
                provider: str | None = None,
                model_served: str | None = None) -> tuple[str, Any]:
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
    if type(step) is not str or step not in STEPS:
        raise ValueError(f"unknown U-step {step!r}")
    model_id = require_visible_single_line(model_id, field="model_id")
    model_version = require_visible_single_line(
        model_version, field="model_version"
    )
    if model_served is not None:
        model_served = require_visible_single_line(
            model_served, field="model_served"
        )
    if provider is not None:
        from packages.spine.understand.router import PROVIDERS
        if type(provider) is not str or provider not in PROVIDERS:
            raise ValueError(
                f"unknown provider {provider!r} — must be None or a "
                "registered router.PROVIDERS key"
            )
    if latency_ms is not None and (type(latency_ms) is not int or latency_ms < 0):
        raise ValueError(
            f"latency_ms must be None or a non-negative int, got {latency_ms!r}"
        )
    if tokens_in is not None and (type(tokens_in) is not int or tokens_in < 0):
        raise ValueError(
            f"tokens_in must be None or a non-negative int, got {tokens_in!r}"
        )
    if tokens_out is not None and (type(tokens_out) is not int or tokens_out < 0):
        raise ValueError(
            f"tokens_out must be None or a non-negative int, got {tokens_out!r}"
        )
    if type(tokens_estimated) is not bool:
        raise ValueError(
            f"tokens_estimated must be a bool, got {tokens_estimated!r}"
        )
    clean_input_refs = _require_ref_seq("input_refs", input_refs)
    clean_source_refs = (
        None if source_refs is None
        else _require_ref_seq("source_refs", source_refs)
    )
    # X-2's shield ancestry. REQUIRED and non-empty: the shield resolves
    # at READ time from every ancestor's CURRENT level, so a row with no
    # ancestors renders unshielded — forever, in a table that forbids
    # repair. The first version defaulted it to `[]` while `input_refs`
    # carried the very same refs, and every test omitted it.
    refs = clean_source_refs if clean_source_refs else clean_input_refs
    if not refs:
        raise ValueError(
            "source_refs (X-2 shield ancestry) may not be empty — this row "
            "can never be repaired")

    output = parse_response(step, response, leaves)
    abstained = isinstance(output, Abstained)
    body, withheld, prose = _withhold_and_keep_prose(
        output.model_dump(mode="json"))
    if withheld:
        body["_prose_withheld"] = withheld
    # ONE source of truth for confidence: the claim's own. Taking it as a
    # separate parameter let the row and the output disagree — and let an
    # ABSTENTION be sealed 99% confident.
    confidence = getattr(output, "confidence", None)

    with conn.transaction():
        # 0124's shreddable home, and the ORDER is the point: the
        # envelope is born, the commitment is computed from its salt, and
        # only then is the unerasable row written — so a row can never
        # carry a commitment whose envelope failed to exist. Everything
        # here rides the caller's transaction, exactly as the report and
        # its own envelope do (`intake.intake_report`).
        stored = None
        if prose:
            slice_ = _prose_slice(conn, tenant_id, refs)
            if slice_ is not None and _slice_already_shredded(
                    conn, tenant_id, slice_[1] or "anonymous",
                    str(slice_[0])):
                # The home this person had on this card is ALREADY
                # erased, so there is nowhere shreddable to put a new
                # paraphrase of her words. Collapsed into the `None` this
                # block already withholds on rather than given a branch
                # of its own — the module has ONE answer for "no
                # shreddable home", and a second spelling of it is a
                # second rule that can drift. See
                # `_slice_already_shredded` for the crash this replaces.
                slice_ = None
            if slice_ is not None:
                prose_card, prose_person = slice_
                dek_id, salt = ensure_envelope(
                    conn, tenant_id=tenant_id,
                    # the registry column is NOT NULL and intake writes
                    # `reporter_ref or "anonymous"`; the store keeps the
                    # nullable original, and `_CONTENT_OF_CLASS` matches
                    # both halves by the same sentinel rule.
                    person_ref=prose_person or "anonymous",
                    data_class="ai_prose", card_id=str(prose_card))
                # **THE HOUSE PRIMITIVE, SALTED — NEVER A BARE DIGEST.**
                # `prompt_hash` above is a bare sha256 and says so: it has
                # no envelope to reach. This one does. A paraphrase is a
                # restatement of the report, so an adversary with read
                # access and a candidate report could confirm it against
                # an unsalted digest — and the digest lives in a row that
                # forbids repair, so it would outlive the erasure it is
                # supposed to survive harmlessly. The salt is the
                # envelope's, it is destroyed by the shred, and after the
                # shred this commitment is neither recomputable nor
                # dictionary-attackable (E10.3, D-022).
                body["_prose_commitment"] = {
                    **content_commitment(salt,
                                         json.dumps(prose, sort_keys=True)),
                    "dek_ref": dek_id}
                stored = (str(prose_card), prose_person, prose)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                "model_id, model_version, prompt_hash, input_refs, output, "
                "confidence, tokens_in, tokens_out, tokens_estimated, "
                "latency_ms, source_refs, "
                "provider, model_served) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "
                "%s, %s, %s, %s) RETURNING run_id",
                (tenant_id, card_id, step, model_id, model_version,
                 prompt_hash(prompt), json.dumps(clean_input_refs),
                 json.dumps(body), confidence, tokens_in, tokens_out,
                 tokens_estimated, latency_ms, json.dumps(refs), provider,
                 model_served))
            run_id = cur.fetchone()[0]
            if stored is not None:
                prose_card, prose_person, prose_body = stored
                cur.execute(
                    "INSERT INTO spine.ai_prose (run_id, tenant_id, "
                    "card_id, person_ref, prose) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (run_id, tenant_id, prose_card, prose_person,
                     json.dumps(prose_body)))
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
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, LITERALS[abstained], json.dumps(payload)))
    return str(run_id), output
