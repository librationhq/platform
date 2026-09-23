# Qualification ordering — bounded source investigation

T0/off-cliff proposal only. No implementation, target import, SQL, runtime or
network execution. This file alone is this investigator's contribution to the
maker-owned packet. Names below describe proposed interfaces, not existing
authority, an enacted migration or an implementation commitment.

Authority is the founder's Q5 adoption of the exact twelve-clause amendment,
especially 6, 10 and 12, together with ARCHITECTURE §5.10 H-1/H-3/H-4. The
candidate document's original unratified header is historical; the founder's
answer supplies adoption, not proof of enactment or qualification. No issuer,
key, additional call, production vendor or activation is selected here.

## Actual seams and missing behavior

Selected pipeline candidate02 takes `health.admit()` before `_spawn`, and
`_run_step` sets `dispatched` before invoking the provider closure. Neither is
a qualification or actual network-start receipt. `_await_round` samples health,
then `_seal` rereads `model_for(step)` and calls actual `record_step`; its return
enters `claims` immediately after commit. `_round_prompts` consumes those claims
next round without a current qualification check. Actual transport starts in
client.stream_call at `conn.connect()`, before the POST request. The existing
short `_persistence_unit`, typed owner/source fence, retained pass identity and
real `record_step` INSERT/event pair are useful integration boundaries.

Both provider assemblers retain only the last nonempty model echo. They cannot
prove that earlier identities were consistent. The mutable slot is also read
after timeout while its daemon can still change identity/usage/output fields.
Qualification cannot honestly be added as a final boolean over that mixed view.

## Smallest coherent protocol

1. **Current authority is durable.** Keep immutable validated manifest,
   qualification and effective-configuration records separate from durable
   current head(s). A head has an immutable identity and monotonically increasing
   generation; withdrawal/configuration publication updates it under UPDATE.
   No delete/reinsert generation reset. Every relevant route/configuration
   writer must participate, including INSERT of a newer route; locking only
   yesterday's selected route row misses that phantom. The final effective
   request settings must match the actual adapter request, not a caller's label.
   The maker's value-only candidates and unverified signature envelope do not
   supply this issued/current authorization by themselves.

2. **Admit before health.** Under a short actual owner, create a runner-owned
   attempt identity bound to tenant/card/pass/step, immutable configuration,
   qualification reference and checked generation vector. Validate real scope,
   signature/trust evidence and time limits. Missing authorization produces a
   bounded unavailable record, no health probe and no call. A structurally
   unasked step produces no fabricated inference attempt. Close the owner before
   `health.admit`; choose the health provider from this same admitted request,
   avoiding the worker assembler's separately timed route/breaker reads.

3. **Recheck at actual transport entry.** The trusted adapter carries that
   attempt, not an `eligible=True` flag. Immediately before `conn.connect`, a
   fresh short owner verifies the current generation vector, exact effective
   request and accepted dependencies against the admitted record. Commit its
   local dispatch authorization, close the owner, then enter transport without
   another queue/prompt/configuration step. A changed configuration returns to
   local validation before transport; do not substitute settings inside the
   old receipt. An uncertain dispatch-authorization commit does not permit a
   call. Return an acquired probe if this attempt never starts transport.

4. **Settle facts once.** Capture a single immutable, locked attempt snapshot:
   actual progress/completion/failure/refusal, all bounded identity observations,
   timing and actual/estimated usage. Preserve empty early identities versus
   contradictory later identities; never persist raw streams or arbitrary
   provider strings for this purpose. A durable terminal settlement is unique
   per attempt. Late facts link to it; they cannot mutate its outcome, create
   accepted positive claims or earn another recovery sample. This is separate
   from the current retained-pass head: supersession cannot erase real observed
   history, but must prevent current routing effects.

5. **Accept and persist atomically.** In one actual owner, lock current heads
   and the attempt, check the exact settled snapshot and admitted generation,
   validate identity evidence and current applicability, then INSERT the actual
   accepted ai_run and its event together with the attempt/run acceptance
   association. Keep head locks until commit. Withdrawal committed first makes
   acceptance unavailable; acceptance committed first retains its historical
   receipt. An ABA reauthorization is a different generation, not automatic
   grace. Check expiry using current time after lock waits and at the final
   acceptance boundary, not transaction-start `now()` captured before waiting.
   No returned claim/run identity is usable until that owner commits. Unknown
   commit acknowledgment is reconciled through this exact attempt/run identity,
   never by rerunning the model or selecting an arbitrary latest run.

6. **Revalidate subsequent reliance.** Accepted history is not a perpetual
   capability. Before building dependent prompts, recheck each used accepted
   attempt's current qualification; render the captured-input prompt while the
   short checked owner holds its locks. Bind those exact dependency run IDs to
   the next attempt and recheck them again at transport entry. Routing/drafting
   owners need the same current-reliance check before effects. A withdrawal
   preserves historical receipts and independently human-ratified decisions;
   it does not retrospectively falsify them or grant a replay/correction action.

`record_step` must mechanically associate the actual newly inserted row with
the validated attempt/acceptance in that transaction. A caller-supplied receipt
dict, `CallResult`, qualification ID or legacy bare-output fake cannot bypass
it. Preserve legacy history as unqualified, never backfill it. Unavailable
stage disposition and an actual failure/refusal can coexist in bounded attempt
facts; retain the selected actual failure semantics and required safety signal.

## Lock order and health ownership

Reuse the outer session card lease. For a source-dependent short unit choose
source admission at entry; never upgrade source-write to admission. Then take
the needed global qualification/configuration heads in sorted identity order
with SHARE NOWAIT, before card/pass and attempt row locks. This parallels the
already qualified taxonomy NOWAIT boundary. A busy global head propagates out
through the **whole** owner: no inner savepoint retry retaining source X.
An authorized global writer may already hold a head and later need a tenant
source lock; NOWAIT prevents the opposing tenant→global cycle. Pure qualification
publication/withdrawal should use its own short owner and no model or health
call. Local validation/persistence retries do not authorize inference retries.

Current DbProviderHealth owns only a `(allowed, spent_probe)` boolean and clears
the provider row unconditionally on release. A delayed old holder after the
existing lease expires can clear a successor's probe. Its `record` also has no
attempt key, so updating health then separately recording a sample receipt has
a crash/duplicate window. Preserve its exact window, thresholds, latency rule
and lease duration, but bind acquisition/release to a real attempt-owned token
and settle a unique attempt health sample in the same transaction as the
existing health-row update. Do not hold qualification/source locks while
calling the existing independently connecting methods; factor the bounded SQL
operations for a single ordered owner where atomicity is needed. Any combined
operation takes attempt before provider-health row; no health-row holder may
then seek a tenant/source/attempt lock.

An otherwise healthy completed answer keeps its single success sample even
when qualification prevents use. Actual refusal/transport/invalid-output/expiry
keeps its existing false sample. A qualification-only pre-transport block gets
no sample, and only its actual owned probe is released. Transport entry, request
write attempt and server receipt are different facts: a dispatch permit or
connection attempt alone proves neither remote execution nor paid tokens.

## Honest limit of the before-wire promise

A final DB authorization commit and a network operation cannot be made one
atomic action while provider calls remain outside database owners. This protocol
guarantees that a withdrawal ordered before the final check blocks dispatch,
and a withdrawal learned before entering transport returns to validation.
It must not claim to exclude an unobserved commit in the interval after that
check and before the OS enters transport, or an unseen provider-side change.
The receipt calls the first event **local dispatch authorization**, not proof
of bytes sent; acceptance still refuses a withdrawal ordered before publication.
Any stronger requirement to prevent every physical send in that residual
interval needs an explicitly coordinated egress/withdrawal mechanism, not a
renamed boolean or a long database transaction around network I/O.

## Discriminating verification

- Actual DB missing/expired/wrong-scope/withdrawn authorization before admission:
  no health state/sample change and no fake endpoint connection.
- Withdrawal/configuration INSERT after admission and probe acquisition but
  before transport entry: zero request, exact owned-probe release; ABA generation
  and an old holder versus successor probe are separate cases.
- Real row-lock schedules for both withdrawal/acceptance orders, plus expiry
  while blocked: no accepted run/claim/event in the withdrawal-first case;
  immutable historical receipt but no later automatic reliance in the converse.
- Actual insert/commit faults between attempt, run, event and health settlement:
  rollback or exact identity reconciliation; no duplicate sample/run/call.
- Paused prior-step acceptance followed by withdrawal before the next prompt,
  next transport entry or route effect: unqualified positives never reach those
  consumers. Superseded-pass history still survives without current effects.
- Actual fake-wire frames for consistent later identity, contradictory identity,
  refusal then transport failure, absent echo with/without evidenced binding,
  and timeout racing a late reply. Check one frozen snapshot, one settlement,
  one health sample and bounded late observations. These do not qualify a real
  provider's identity guarantee.
- Real tenant-source versus global-head inverse order: NOWAIT unwinds the
  complete owner, leaving no source lock; provider code observes no active DB
  owner. Check ordinary-role/foreign-tenant attempted receipt minting too.

Clause12's actual worker, shared queue, refusal consumer and proof/metering
integration remain additional completion obligations, not established by this
foundation. No new founder policy choice is identified for the local ordering;
real issuance, trust seating and provider evidence remain explicit dependencies.

Selected source hashes: amendment `9968ea755940f834fcc76e04eadcb82899f4bd7e19a4931ccf01e6bc5f873676`;
pipeline `6c80bf368e17197a444962bdd56610b81c498a6519cc1cd661f56df148c2772c`;
runs `8e0e08068a5ee5e4cf585b22014b64ad742bea5fe5cfe0a8c501fd285a6b80b4`;
client `7affff7973b5058c1202f24e8faa259eb337a909f02fb91e5cdc823d499286f8`;
provider `655afe9a5720d628742cf849a1442ba014640a9b5f01bcbad86555768730b184`;
health_store `ff91022806b64c0ffa2cc3246d58e6af3a6da8ce9b273adea243b71eb2a4c860`;
router `b0e3a43471dd4ac88c96effb76632e653620601887a7179755f1e7b82317361b`.

### Health association clarification — one trusted attempt protocol

Do not add a disconnected attempt/health ledger. The proposed attempt identity
is the same one used at qualification admission, dispatch authorization,
terminal settlement and accepted run association. Extend provider_health with
an opaque owner tuple `(tenant_id, attempt_id, probe_nonce)` and its acquisition
clock, referring to that actual attempt. The durable probe-acquisition receipt
belongs to the same attempt protocol and records the tuple actually acquired;
a free-standing boolean or manufactured nonce grants nothing.

The terminal attempt settlement is the unique health-sample key. In one short
owned transaction, lock the actual attempt before provider_health, establish
that no terminal settlement already exists, INSERT that settlement with its
bounded observed outcome/health classification/latency, and update the existing
rolling health window. A retry of the identical settled snapshot returns its
receipt without another sample; a different snapshot cannot replace it. SQL
constraints/FKs and ordinary-role boundaries must prevent foreign attempts,
arbitrary associations or direct application-role manufacture. Exact issuer
or production grants remain outside this proposal.

`admit_for_attempt`, `release_owned_probe` and `settle_attempt` are sufficient
conceptual SQL-operation interfaces; they share the actual caller's bounded
owner where atomicity is required, rather than calling separately connecting
health methods midway through another transaction. Release requires the exact
current owner tuple and returns no sample. Settlement applies its one genuine
sample even if this previously admitted ordinary response is delayed, but
clears probe ownership only if the recorded current tuple is its own. It must
not clear or extend a successor's probe. Preserve the successor acquisition
clock separately from updated_at: unrelated health samples currently update
the latter. The 120-second lease duration and existing BREAKER thresholds,
sample window and success/latency calculations remain unchanged.

An ordinary delayed response that is **not yet terminally settled** may thus
contribute its one genuine outcome. A late reply to an **already settled**
attempt is only a linked observation and cannot execute health mutation. The
actual tests must distinguish these cases, force an old token/new holder
replacement, and inject rollback/unknown-commit acknowledgment around the
combined settlement and health update. Merely checking the final probe boolean
or recording two matching attempt IDs in separate transactions is inadequate.

### Before-request refinement — withdrawal during TCP/TLS establishment

This additive correction narrows step 3's exposure window; it does not replace
the initial admission or transport-entry check. The selected `client.py`
(`7affff7973b5058c1202f24e8faa259eb337a909f02fb91e5cdc823d499286f8`)
calls `conn.connect()` at line 532, then starts the watchdog before
`conn.request()` at line 549. A withdrawal can therefore commit during the
bounded TCP/TLS handshake after the proposed first check but before any prompt
or authorization-header bytes are submitted.

Add a final short, same-attempt revalidation after connection establishment and
immediately before `conn.request`. Check the admitted configuration/generations,
current qualification and exact dependency identities again; bind the already
frozen application request bytes/settings. Close that DB owner before the
request operation. Do not introduce another prompt/configuration selection or
queue between this check and the request. An uncertain check commit, changed
generation or known withdrawal permits no request, reconnection or model retry.
The unused connection is closed through the existing cleanup path.

The final DB check must use bounded lock/statement waits within the remaining
existing call deadlines, followed by an explicit deadline/cancellation check
before writing. The socket watchdog cannot itself terminate blocked SQL.
Neither this check nor the handshake resets a budget or the existing latency
origin. Preserve the established source/global NOWAIT ordering and unwind the
whole short owner before network or cleanup. A qualification-only block after
a healthy connection returns only this attempt's unused probe and contributes
no fabricated health outcome. An actual connection failure or actual call
deadline retains its genuine outcome and exactly-once settlement; qualification
must not overwrite it or create a second sample.

Record local connection/transport start, local request-write attempt and any
actual remote receipt as distinct bounded facts. Calling `conn.request` can
partially write before failing; it is not proof of a completed request or a
provider-executed inference. The added check catches a withdrawal committed
during the handshake, but does not make its commit and subsequent application
write atomic. The previously disclosed residual check-to-network interval and
acceptance/current-reliance requirements remain.

Qualify the refinement with an actual held connection/handshake schedule and
real withdrawal commit before the final check: observe the established socket
but zero application request bytes, exact owned-probe release and no sample.
Pair this with withdrawal after final authorization (honest residual ordering,
acceptance refused if withdrawal wins that boundary), an actual failed
connection, and expiry/lock contention during the final check. Assert no owner
is open during the request, no deadline renewal, no retry/reconnect, and no
clearing of a replacement probe. This remains Q5 engineering work, not a new
issuer, policy, provider or founder decision.
