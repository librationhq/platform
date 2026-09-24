# Model qualification and truthful attempt outcomes — proposed amendment

14 September 2026. **Exact candidate text for founder review; not ratified or
enacted.** Intended as an append-only architecture amendment and its coupled
versioned schema/acceptance act. Founder answer 12 already selects qualification
of the actual served model/version. This text supplies the missing enforcement
and failure semantics; it does not ask that direction again.

## Proposed governing text

**1. Qualification before reliance.** Each dispatched U-step must be admitted
against a currently authorized, applicable BackendQualification and its
InferenceBackendManifest. Each returned result must satisfy that qualification
again before accepted-result recording or use in dependent prompts, routing,
drafts, reusable model output or decision-bearing fields. The qualification
binds the actual evidenced model/runtime version and the applicable logical
stage, prompt/schema, settings and execution policy. A ratified request alias,
declared version label, price row, syntactically valid answer or matching echo
alone is insufficient. The existing H-3/H-4 manifest, signature, scope and
evidence-ceiling requirements remain binding.

**2. Identity evidence remains honest.** Preserve requested identity, observed
identity evidence, the qualification reference and the evaluated binding as
different facts. An explicitly evidenced alias/deployment-to-version binding
may establish identity; a missing response echo need not be failure when that
binding adequately establishes it. Never invent an observed echo or represent
application-recorded evidence as attestation. Contradictory observed identities
cannot be erased by retaining only the last value. Empty early frames may
precede consistent later identification under the qualified protocol. If
adequate binding cannot be established, the result is unavailable for qualified
use; drift replay does not authorize using it first.

**3. One additional runner-owned outcome.** Admit `qualification_unavailable`
to the existing closed `Abstained.cause` vocabulary. It means that the runner
prevented an otherwise intended model step from dispatch or withheld its result
because applicable qualification could not be established. It makes no claim
about incident severity, provider transport health or a content-safety refusal.
The model may not emit this cause as its own authority; the model-declinable
vocabulary remains unchanged. A structural step with no input stays structurally
unasked and does not acquire this cause merely because no qualification was
needed for it.

**4. Preserve the attempt independently of the stage disposition.** The trusted
runner carries a bounded, append-only attempt receipt outside model-authored
JSON, using H-1's InferenceAttempt/StageResult boundary. It identifies the
tenant/card, logical step, attempt, request configuration and its qualification
basis; whether dispatch occurred; observed completion/failure/refusal facts;
qualification at admission and acceptance; outcome-settlement and observation
times; and actual or explicitly estimated usage. Qualification status is
`qualified`, `unavailable` or `not_assessed` at each applicable boundary. A
never-dispatched, structurally unasked step has no fabricated inference attempt.
Every unavailable decision records a bounded runner-owned reason and the
evidence basis. Unknown identity after a failed call does not itself prove an
unqualified model answered: acceptance may remain `not_assessed`.

The receipt is validated by trusted code and bound to its attempt and effective
configuration; a caller-supplied boolean, model JSON or unchecked reference
cannot grant eligibility. Do not retain arbitrary model prose, raw streams or
unbounded provider strings in immutable evidence to implement this receipt.
Preserve the needed facts through bounded machine vocabulary and appropriately
protected references under the existing minimization and ancestry rules. The
separate source-minimization and parked storage work retain their boundaries.

**5. Coexisting facts must not be flattened.** A settled actual refusal,
transport failure, output-contract failure or deadline keeps its corresponding
terminal meaning. Where qualification alone withholds an otherwise completed
response, the usable stage disposition is `qualification_unavailable` and the
observed answer or model decline remains distinguishable in the attempt receipt.
If both a demonstrated qualification block and an actual failure/refusal occur,
record both; neither overwrites the other. A missing echo on an errored call
must not automatically add a second qualification-failure cause. A provider's
real safety-refusal signal remains evidence for the existing protected safety
path even when identity is unqualified or the stream subsequently fails.
Unqualified positive model claims remain unusable.

**6. Health measures the existing attempt outcome, once.** Check admission
qualification before taking a provider-health probe, and bind that admitted
configuration/qualification generation through the before-wire dispatch
boundary. A known intervening withdrawal or configuration change returns to
validation before any call begins. This is control over the system's own
authorization state, not a guarantee against an unseen provider-side change.
A qualification block
before any call produces no provider-health sample. If a probe was legitimately
obtained but the call never began, return that owned probe through the existing
release mechanism. A completed response that passes the existing schema/answer
health rule retains its one success sample and actual latency even if
qualification withholds its use. Existing false samples for actual refusal,
transport/truncation, invalid output and call expiry retain their meanings.
Qualification adds neither a fabricated failure nor a second sample, and
changes no breaker threshold, window or lease. A success sample is not a promise
that a historically bad or slow breaker window closes. Release-before-dispatch
must not masquerade as a completed-call sample.

**7. Preserve the guarded queue floor.** The pipeline's recorded cause set is
the union of evidenced stage-disposition and trusted attempt facts, with each
degraded logical step counted once. Include `qualification_unavailable` in the
existing unavailable-model branch guarded by `gated_at_u1 = true` or at least
four entries in the existing distinct `steps_degraded` population. Preserve
structural no-input exclusions, the separate actual `breaker_open` branch,
report-presence guard and strongest intake tier. The rank remains tripwire or
actual refusal first; guarded unavailable-model LEP/low-confidence-language
intake next; ordinary cards thereafter, with existing creation-time/card-id
ordering. One non-U1 qualification loss below that guard gains no unconditional
floor. The rule remains shared by console and triage and derives from the card's
recorded condition, never a live health or qualification lookup. Recovery must
not erase a waiting card's recorded protection.

**8. Late evidence has an explicit consumer.** The card's early visibility
deadline does not settle its still-running attempts; those attempts continue
under their own existing budgets and undergo qualification before use. Once an
attempt's own terminal outcome is settled, a late reply may not rewrite it,
become an accepted positive claim, or add a breaker-recovery sample.

Admit the card-scoped, runner-owned event `understand.attempt_observed` for a
linked observation of an already settled attempt. It references that attempt
and its original outcome, carries only bounded newly observed facts, observation
time and any additional metering evidence, and is idempotent for the same
observation. It is not a second inference, replacement completion or a new
transition of the card's human-owned state. Its versioned schema and closed
literal table are amended together.

A validated late provider-refusal observation must feed the refusal safety
path required by the architecture and the shared triage refusal signal. This
is a required consumer to implement and verify, not a claim that the existing
adapters or application already provide it. It cannot be left as an
unread audit note. The safety consumer records its handling idempotently, makes
the signal visible to the currently accountable human, and preserves existing
standing handoff/redirect authority and shield rules. It must not move a
human-owned card back through an earlier state, send a new unauthorized notice,
or reopen a timed-out positive model result. If the original card is no longer
waiting in triage, its accountable human still receives the recorded signal
through the appropriate existing responsibility/escalation path. Failure to
deliver that internal responsibility signal is visible and retried within the
existing governed operating arrangements, never silently discarded. The shared
queue reads validated refusal observations as well as pipeline summaries; it
does not apply qualification's guarded floor merely because an observation
contains no usable model answer.

**9. Metering is not rewritten.** Executed but disqualified calls retain actual
reported usage or honestly flagged estimates. Missing observed usage is not
zero usage. Later actual usage supplements the prior estimate with a linked
adjustment that does not double count the attempt; it does not mutate the
immutable original row. Preserve the existing run-attribution month and pricing
rules; the observation is not a new call priced in its arrival month. A race
between completion and outcome settlement cannot
mix identity, usage or output from different snapshots of the attempt.

**10. Qualification validity and human responsibility.** Qualification must be
current and applicable at both admission and accepted-result recording. Revoked,
expired or changed configuration cannot use an automatic grace period. The
acceptance decision and publication bind a stable attempt/configuration snapshot
and a checked qualification generation. A withdrawal ordered before acceptance
prevents publication and use; acceptance ordered first retains its historical
receipt. Discovering withdrawal only after publishing an otherwise unqualified
result does not satisfy this boundary. Historical accepted results retain
their original evidence; revocation does not rewrite history as if the result
was never accepted. Subsequent automated reliance follows the current
qualification. Withdrawal does not by itself revoke, replay or undo a separately
human-ratified or human-edited decision; that decision remains governed by its
existing authority, correction and invalidation rules. Loss of qualified assistance preserves the
report, independent safety signals and other valid evidence for an accountable
human; it cannot leave a silent stalled card. Qualification does not grant new
recipients, calls, data purposes or second-vendor production use.

**11. Budget, fallback and history boundaries.** The v1 plan remains the existing
single tool-less call. This amendment authorizes no additional model call after
a rejected response, new vendor, secret seating, price, operating threshold or
activation. Any separately authorized admission-time fallback must itself be
currently qualified and comply with purpose and budget limits. Use explicit
fictional qualification records in rehearsal; no general bypass grants legacy
bare-output calls production eligibility. Preserve old records, migrations and
their actual evidence; do not backfill qualification into history.

**12. Required verification before enforcement is accepted.** Exercise these
semantics through the actual worker, record boundary, shared queue, safety
consumer and proof/metering paths, including failed and late attempts,
concurrent withdrawal, owned-probe release, idempotent observations, and
human-owned cards. The actual provider adapters must distinguish documented
refusal signals from transport and invalid-output failures. Schema-valid
unqualified answers and declines may not enter dependent stages or accepted
claim records. Match actual provider/version guarantees to the qualification;
fictional frame tests alone cannot establish that guarantee. Run the full
oracle and independent review under the existing reserved safeguard lane.
This amendment changes no D11 grading denominator, penalty or numerical
AC/grading floor. Clause 7 explicitly extends the guarded triage floor's trigger
vocabulary; it preserves that rule's existing numerical condition and ordering.
Qualification failures remain visible for the separately ratified evaluation
accounting.

## Proposed act and its limits

The founder would ratify the above text, the one new runner-owned cause and
the one new observation literal with their stated consumer semantics. The
corresponding architecture record, closed schema/contract, shared floor and
acceptance machinery must carry that same authority in the reserved change.
Exact implementation bytes still require review; approval of this text is not a
green oracle, successful merge, provider qualification or activation.

The separate decision-session/sequence conditions still govern implementation
authority. All four campaign packages remain parked and doctrine's §4.8b HOLD
remains the founder's alone. This amendment grants no work on those packages.
