# R3 — Decide the applicable duty before disclosure

14 September 2026. **T0, off-cliff, report-only preparation. Unratified candidate.**
No product, canon, safeguard or parked package is changed. No person-data,
provider, database, send or activation is used. This is the entry half of R3,
paired with the reviewed support-obligation candidate. The selected adult
historical-assault direction is not reopened. Nine existing requests remain
pending; drafting these bytes does not infer any answer.

## New current-source evidence

The [instrument](characterize_emergency_signal.py) uses the actual `sms_inbound`
and `intake_report` function bodies, real lexical matcher, scripted SQL and a
replacement admission function. Its [capture](characterization.json) covers the
four existing reserved SMS words and a lexical positive control, each under two
scripted admission outcomes: ten cases, not ten end-to-end tests.

For `EMERGENCY`, `911`, `URGENT` and `SOS`, the returned redirect is true, the
actual lexical hit is false, and admitted-mode intake captures `overlay=none`.
The `smoke` control captures `engaged`. In scripted overflow mode there is no
intake write. The current handler passes no affirmative-request field to
`submit_report`; only its reply decision retains the reserved-word fact.
Normal priority is supplied by this harness, not measured from the damper.
Neither returned flags nor captured SQL arguments establish a received carrier
reply, a database commit, a displayed screen or a safety-desk contact.

The actual web `SafetyLine` navigates to static `EmergencyHelp`. That supplies
manual help; it does not submit an emergency request attached to a report.
`ReportIn` currently accepts contact, report text and occurrence time, with
extra fields forbidden. Introducing an explicit report request therefore needs
its actual input/consumer path; navigation must never be falsely recorded as a
dispatch. Existing manual help remains immediately available without submission.

## Candidate entry semantics

**1. Keep four outputs separate.** A versioned trusted intake decision records:
(a) which emergency guidance is due; (b) queue/attention grounds; (c) applicable
emergency-handoff grounds; and (d) protected-support responsibility. A guidance
flag or priority rank is not handoff authority, and a required handoff is not an
attempt, delivery or human confirmation. The decision names its inputs, rule
generation and causal grounds. It does not carry arbitrary model prose as an
authorization. R0 and the current standing handoff artifact govern every actual
send; a missing/revoked artifact invokes the existing manual-help/operator path
and activation restriction, not an unauthorized send or a claim of success.

**2. Carry an affirmative request as a fact.** A submitted web affirmative act or
one of the existing SMS emergency words is recorded by the receiving adapter as
`affirmative_emergency_request=true`, with source channel, request/receipt
reference, time and input version. A client may express its request but cannot
assert an operator identity, verified tier, human assessment, qualified rule,
dispatch authorization or successful contact. The server owns that provenance.
The request survives admission, overflow, drain, re-admission and retries and
remains an independent emergency ground regardless of lexical/model outcome.
It cannot be cancelled by a support preference or a past-event cue. Merely
opening manual emergency guidance is not this submitted act. No autonomous 911
call or additional outward-call class is introduced.

**3. Establish the exception per affected person and event.** A bounded typed
assessment represents the reported basis without claiming identity verification:

| Field | Proposed values / meaning |
|---|---|
| `affected_person_ref`, `event_ref` | Opaque local references linking the relevant claims; no inferred identity or cross-campus identifier |
| `adult_basis` | `reported_adult`, `reported_minor`, `unknown`, `conflicting` |
| `assault_basis` | `reported_assault`, `unknown`, `conflicting` |
| `event_course` | `reported_past`, `ongoing_or_possible`, `unknown`, `conflicting` |
| `immediate_threat_context` | `reported_or_possible`, `not_reported`, `unknown`, `conflicting`; `not_reported` is not `safe` |
| `basis_refs` | Protected references to the report's statements or an authorized human's attributable assessment, with source kind and version |
| `cue_contexts` | Every relied-on lexical occurrence linked to its event, with `confined_to_past_event`, `present_or_unresolved`, or `conflicting` and its basis references |

A report may concern multiple people/events. An adult reporter does not establish
an affected child's adulthood. A date, campus affiliation, calm tone, absence of
child wording or an instruction to downgrade cannot establish the exception.
No new age cutoff, identity-document requirement, elapsed-time cutoff or proof of
present safety is imposed. Missing and conflicting values remain explicit.

**4. Keep the factual boundary trustworthy.** Reporter-provided structured context
is recorded as a reporter's claim. An authorized human assessment binds its
actual actor and reviewed input. A deterministic contextual recognizer may
extract reported assertions only within an explicitly versioned, qualified
language/grammar domain; its output must retain input linkage and uncertainty.
It is not qualified merely because it recognizes the words `adult`, `past` or
`safe`. A client cannot choose that source kind. Unrecognized, contradictory,
truncated, oversize or unsupported context cannot become a completed negative
assessment. Raw narrative remains protected; the normalized object is not a
second immutable narrative store. No new generic natural-language classifier,
vendor or data purpose is authorized by naming this recognizer.

The same factual interface must work across supported channels. Structured
context may make a report clearer, but no one must complete a compulsory safety
questionnaire, reveal identity or wait for a model to access emergency help or
submit a report. SMS/email/relay paths need their actual source-attributed context
extraction or authorized human assessment; a web-only field cannot earn parity.

**5. Use this narrow decision rule before any handoff disclosure.** For each
affected-person/event pair, the historical-support exception requires reported
adult status, reported past assault, no reported immediate threat for that event,
and no unresolved conflict in the relied-on basis. A cue is removed from the
legacy handoff grounds only when its specific occurrence is established as
confined to that same qualifying past event. Merely labeling the whole report
historical does not remove every cue. Keep every other applicable emergency
ground, including an affirmative request, current/possible danger, an unresolved
legacy cue, or independently applicable child-safeguarding, self-harm, overdose,
entrapment or later dependency-danger ground. The existing qualified U1 emergency
claim can raise concern; a model's negative or support label cannot cancel a
retained ground.

The typed eligibility predicate is exactly
`adult_basis == reported_adult` AND `assault_basis == reported_assault` AND
`event_course == reported_past` AND `immediate_threat_context == not_reported`,
over the same linked affected-person/event context. Each excluded occurrence
additionally requires `cue_context == confined_to_past_event` and a valid link to
that event. Unknown, conflicting or unlinked values cannot satisfy those
comparisons. `not_reported` means that the available reported context has been
assessed sufficiently to establish that no immediate threat was reported; it is
not a default for unavailable, truncated or unassessed context and never means
present safety was established. This does not require a new questionnaire or an
affirmative statement that the person is safe.

Thus, a qualifying historical event can have protected support while a different
event in the same report has an emergency duty. Where no emergency ground remains,
the selected historical event receives protected urgent support without borrowing
the standing emergency artifact or its first-handoff shield override. Where an
applicable ground remains, the existing immediate handoff and downstream
protection apply alongside any support responsibility. Unknown age or unresolved
cue context does not acquire the adult exception; protected human assessment
continues alongside the retained emergency rules. This does not authorize delay
of such a handoff pending that assessment.

**6. Preserve priority and overload restraints independently.** Keep the original
lexical hit and lexicon generation even when clause 5 excludes a contextualized
cue from handoff grounds. Preserve existing lexical/LEP priority, the lexical
burst exemption, structural admission cap and overflow durability. Do not
recompute those facts from `handoff_required`, and do not invent `hit=false` to
obtain privacy. Protected support or its bounded human-assessment need receives
at least the existing tripwire-adjacent attention band; its recorded reason is
support, not a fabricated LEP or lexical observation. Equivalently, retain the
existing rank and raise a lower support rank to that adjacent band, without
demoting any report. This is a proposed additional support floor to be included
in the reserved R3 guard change; it is not an already ratified numeric setting.
No new burst/cap bypass is created by that floor.

Queue receipt and card admission remain distinct. An overflow row retains the
typed decision, its original receipt clock and protected responsibility/attention
basis. Authorized queue handling must make that waiting duty visible and
escalatable before admission; it must not promise that a human has accepted it.
Card admission attaches the decision and opens the card-scoped support obligation
atomically, preserving the receipt identity and age. Do not mint a card-scoped
event before the card exists or reset the duty's waiting time at drain. Actual
protected overflow handling and its proof continuity are acceptance work, not
established by the scripted overflow result in this packet.

**7. Refusal and model outage do not manufacture a new handoff ground.** Actual
provider refusal retains the prescribed reporter-facing emergency guidance and
tripwire-first attention. Breaker/model unavailability retains prominent manual
guidance and the applicable language/attention floors. Neither fact alone proves
current danger or revives an excluded historical cue into permission for
pre-shield disclosure. Preserve separately present emergency grounds and the
protected support duty. A model's honest `low_confidence` decline is not a provider
refusal. The R8 attempt/qualification amendment must preserve these distinctions
and feed its actual consumers; this packet does not claim current adapters do.

**8. Record what was shown and what was done separately.** New report-specific
guidance receipts bind the actual rendered/returned artifact and input/decision
version. Returned SMS text is not proof of carrier delivery or comprehension;
the later adapter must record its actual outcome. The existing
`deflection_rendered` endpoint cannot be reused unchanged for generic
refusal/breaker guidance: it demands a live overlay and advances the emergency
contact-attempt state. A screen-only response must not mint that act. Preserve
the historical meaning of earlier M5a events; a new complete handoff generation
must distinguish guidance presentation, authorized dispatch attempts and actual
human confirmation, with its exact consumer/event changes reviewed together.

**9. Adopt U1's source and input generation together.** The adjacent
`U1-TURN-CANDIDATE.txt` is proposed replacement U1 text. Its only added output key
is required `support_need`, with exactly `none`,
`protected_urgent_support_candidate`, or `needs_human_assessment`. The strict
contract has no default. Keep `campus_relevant` as the ordinary facilities-DAG
question; neither false nor an abstention erases independently established
emergency/support duties. A trusted consumer examines support assessments even
when the remaining facilities steps are gated. It does not force a taxonomy leaf,
location, repair packet or `campus_relevant=true` to obtain care.

Always render the adjacent `U1-CONTEXT-HEADER-CANDIDATE.txt` followed by the bounded
typed reported-context object for a new-generation U1 call. Use the SAME input
snapshot as the trusted entry decision, and explicit unknown values where facts
are absent. Do not silently omit known structured context. This is separate from
`THE CARD SO FAR`, which describes prior model claims. Provide the facts and
provenance, not the trusted route result as purported ground truth. The object
contains no free-form human instructions, names or second narrative. U1 may read
the protected source report only under the existing authorized processing scope.

The U1 candidate carries the selected self-harm/overdose protective-marker
addition. Apply that same addition after U4's existing protective-marker
instruction, without rewriting its unchanged urgency/entrapment rule. Protection
does not grant recipients or cancel emergency handoff. The complete new prompt
generation also respects the separately reserved source-minimization text. Inspect
downstream serialization of the new typed support field: forwarding it as a model
claim does not make it a reader grant, a route verdict or a human acceptance.

**10. Version the cutover and preserve history.** API adapters, durable queue
payloads, the drainer/re-admission path, intake, U1 schema/input/text, the support
consumer and all relevant projections use a coherent versioned decision. Do not
let a legacy writer remap the same report to bare `hit -> engaged` after a new
entry already selected the protected exception. Admission must check the input
generation it actually reads. A newer rule may contribute newly applicable
emergency evidence, but its effect must be a recorded reassessment with preserved
old facts, not a silent queue-time rewrite. Old artifacts/results retain their
historical meaning and active-generation authority is checked before a send.

Archive the previous active U1 text and full input shape, identify old/new prompt
generation digests and preserve old replay semantics. A historical output lacking
`support_need` is missing that assessment, not an implicit `none`. Update the
matching ratification blocks, code strings, strict schema, extraction/equality
guards and citations through the reserved act; no counterfeit founder authorship
or digest is supplied before final bytes. Do not change unrelated sealed turns or
numerical qualification thresholds as a convenience.

## Acceptance and remaining implementation work

The rule above is exact about authority and required facts. It does not claim a
context recognizer has been implemented or qualified. Its actual deterministic
recognition predicates, supported-language mutations, conflicting/cross-event
inputs and worst-case costs must be reviewed and tested with the receiving
workflow. Choosing and qualifying those predicates is engineering work under the
adopted boundaries; it does not grant authority to broaden the adult exception.
If a proposed recognizer cannot meet those boundaries, retain the limitation and
surface the consequential tradeoff rather than hiding it behind a green case.

Required cases include: each submitted affirmative request with no lexical hit;
the narrow adult/past case with and without a historical cue; a separate current
danger in the same report; age-unknown, child-relay, contradictory or unsupported
context; model absence, genuine refusal, honest decline and a late danger signal;
overflow/drain/re-admission across generation changes; duplicate input versus a
new duty; implicated/missing receiver; and safe contact restrictions. Verify both
the absence of unauthorized disclosure and execution of an applicable authorized
handoff, including actual bytes/recipients, stale artifact checks and downstream
protection. Obtain supported-language/human safety review, actual service and
database failure evidence, scoped proof, accessibility and provider qualification
before making corresponding claims. The parked storage work remains separate.

**First-best:** typed, source-attributed entry facts and a narrow deterministic
decision, plus qualified U1 enrichment and the independently reviewed support
obligation. This resolves the pre-disclosure timing problem and the lost SMS
affirmative signal while keeping model failure survivable. The cost is coherent
input-generation migration and real all-channel qualification.

**Second-best:** authorized humans establish the contextual exception, using the
same protected intake facts and duty, while automatic recognition remains
unqualified. This reduces automated context interpretation but requires actual
staffing and does not authorize pausing a retained emergency handoff. It is a
possible constrained operating mode, not proof that the complete selected
automatic route works across channels. A late U1 downgrade after dispatch is not
an adequate alternative: it cannot recover disclosed content.

**Explicit stop:** this is candidate preparation. No implementation, landing,
activation, parked-package action or new founder question occurs here. Exact
event/consumer changes for guidance versus handoff, complete extraction and
qualification, and eventual reserved enactment remain owed. The full platform
goal remains active and incomplete.

**Prompt review correction:** the first written U1/U4 candidates limited the added
marker to first-person disclosures. The direct founder question focused on those
disclosures but did not establish a first-person-only exclusion; the public
choice and reserved-act packet proposes a report/disclosure marker without that
restriction. The qualifier was an agent interpretation, not an additional founder
ruling. Current candidates restore the unqualified proposed marker. The two
`FIRST-PERSON-DRAFT` files and original digest record preserve the initial bytes;
`prompt-candidate-digests-final.json` identifies their supersession. Both marker
versions are candidates, never an assertion that exact new prompt text was already
ratified.
