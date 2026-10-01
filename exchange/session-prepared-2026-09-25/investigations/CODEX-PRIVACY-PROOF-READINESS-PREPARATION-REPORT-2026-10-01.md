# Privacy and proof readiness — C21/C22/C25 preparation

## 1. Scope and preparation results

This is a new investigation under rulings 219/220 and PR225. I prepared this report; a different checker must judge it. It does not independently accept my earlier doors, the cost checkpoint, QG product, or any implementation.

| Scope | Preparation result | Remaining decision |
|---|---|---|
| **C21 — joined-status disclosure** | Complete finite matrix and minimum-response contract prepared. Most cells are ordinary MB-1/MB-2, SH-3 and WS-1 work. | One narrow authority boundary remains: a truthful own-record joined status that could reveal an otherwise protected survivor’s existence. The conditional question below requires independent authority adjudication before asking. |
| **C22 — ask-send refusal proof** | Complete send-outcome contract, representation candidate and discriminating controls prepared. | Ordinary engineering allocation. No new founder policy question is justified merely by the missing producer or proposed literal. |
| **C25 — freeze proof** | Existing episode properties, attribution limits, epoch-binding cure and two complete representation roads prepared. | Ordinary source and engineering adjudication. The cited R2/design proof language remains unrecovered; that limit does not establish a founder blocker or authorize a weaker claim. |

**Task status:** T0, off-cliff, report-only. Prospective implementation touches authorization, proof and send machinery and needs its own tier/cliff declaration and independent plan, instrument and product doors.

**Observed clock:** 2026-10-01 20:50:47 UTC at activation; 21:13:00 UTC at the final evidence checkpoint. Requested GPT-6.1 Sol High continues. No served-model telemetry claim is made.

**Product source:** `origin/main` was verified as:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

All product/canon reads used `git -C C show origin/main:<path>`. Current permitted exchange records were read directly.

Here:

- `C` = `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923`
- `P` = `C/exchange/session-prepared-2026-09-25`

The complete brief was read and hash-verified:

```text
P/briefs/CODEX-PRIVACY-PROOF-READINESS-PREPARATION-2026-10-01.md
6921 bytes
SHA256 f0812f7897af9a054506177ab14cfbaafdec629a2f0f9eec9a559d1cc2b99f24
```

No writes, tests, imports, product runtime, database access, network/provider/paid calls, credentials, agents, worktrees or commits occurred. The stopped dump, router identifier region, original4835:244/291 and other standing held sources remained closed.

## 2. Authority and source basis

Current PR225 is the preparation allocation, not acceptance of a disclosure rule or proof mechanism:

- `C/exchange/PRESUMED_RULINGS.md:2066` — C21 matrix, MB-1/MB-2 with SH-3/WS-1.
- `:2067` — C22 refusal proof investigation; no invented namespace.
- `:2070` — C25 actual episodes, writers/readers, epoch and outside proof.
- `:2088` — policy/representation cells remain unresolved where the controlling law does not choose them.

The two root drafts and the specified portions of the earlier door were read:

```text
Root draft3: 14466 bytes
SHA256 8847a981dcdf155ca47fb99fba01db864f96edaa9ff2495e91131af0aa3bf164

Root draft4: 12284 bytes
SHA256 2f87385e77f69f9ce96cf205a5a0df528dacf43e417412148f7400229462f502

C16–C29 door: 31704 bytes
SHA256 199da47e5def85a451405299ccd65499a3a6f7b084422f5d9de6814cc06d7d2a
```

Relevant original-key joins are:

| Preparation | Original evidence | Later trace |
|---|---|---|
| C21 | `SETTLE-4828-plans-intake-emergency-member.md:284`, **MB-1 merged** | B-PART05 row45, source line210; residual line278 |
| C22 | Same original report `:311`, **RB v2 D-7** | B-PART05 row69, source line244; residual line280 |
| C25 | `SETTLE-4831-the-trees-own-confessions.md:152`, **DF11** | Root draft4:21–27; C16–C29 door §13 |

These are three preparation scopes, not new audit membership or a repeated sweep.

---

## 3. C21 — complete joined-state disclosure matrix

### 3.1 What existing law establishes

The controlling boundaries are different facts:

1. **Own record:** `origin/main:ARCHITECTURE.md:1136–1142` grants a member their reports’ dispositions, redacted of others’ person-data, with access logged.
2. **Elevated information:** `:127–162` scopes reporter identity, derived content, copies and current ancestor shielding. A receipt does not grant the holder another record’s identity or content.
3. **Protected existence:** `:162–167` expressly scopes elevated duplicate-candidate references, including the existence signal, and requires shield-officer ratification for merges involving an elevated card.
4. **Human answer:** current ruling206, `C/exchange/RULINGS_2026-09-30.md:482`, establishes AP-1: proof before disclosure, named shield officer, bounded answer and backup escalation, sealed answer/contest, and unchanged third-party shield limits.
5. **Merge duties:** `origin/main:ARCHITECTURE.md:1476–1499`, particularly `:1493`, preserves oldest age, live emergency obligations, ratified audience obligations and necessary survivor approval. A merge does not discharge them.
6. **Words:** ruling201, current rulings `:468`, permits truthful fictional DRAFT wording; it does not select a new disclosure boundary.

There is a material distinction between an elevated candidate’s identifier/hash, an anonymous own-record disposition, and a protected relationship inferred by combining the latter with outside knowledge. The first is explicitly governed. The last is the narrow C21 authority issue; it must not be silently settled by calling all three “status.”

### 3.2 Current and proposed producer boundaries

The admitted member plan is:

`P/investigations/member-receipt-door-PLAN-INV-4732/PLAN-V2.md`

Relevant clauses:

- `:138–160` — proposed bearer receipt, tenant-bound MAC, canonical spelling, shared-key rotation limitation.
- `:162–223` — proposed route and `receipt_door.status` query.
- `:298–315` — excluded information and separate MB-2/AP-1 responsibilities.
- `:330–349` — status drafts, including D10m joined wording.
- `:362–370` — forwarded receipt gives its holder status, not proven authorship.

The proposed module is `packages/spine/api/receipt_door.py`. Its plan query reads `reports`, `cards`, the fictional tenant enclosure and staging facts. It does **not** establish the required survivor-existence authorization or current-ancestor disclosure decision. It cannot be treated as the completed C21 producer.

The inspected current main route is:

`origin/main:packages/spine/api/app.py:522–564`

It publishes only `reentered_triage` under its specific predicate, keyed by report ID, and otherwise gives a flat refusal. Its own docstring expressly records that the opaque capability is owed when the queue closes or the read says more. This source is neither a current general status door nor evidence that another record may be disclosed.

The plan’s proposed receipt has no per-receipt expiry/revocation store. Therefore “expired/revoked proof” below is a required prospective authorization condition, not a claimed current feature.

### 3.3 Matrix definition and exact coverage

The matrix has **128 nominal combinations**, represented by the following exhaustive partition:

- Four proof conditions: **N, R, Z, A**.
- Two predecessor classes: **O, E**.
- Two survivor classes: **O, E**.
- Two survivor-existence conditions: **X0, X1**.
- Four own-state categories: **C, W, T, M**.

Definitions:

| Symbol | Exact condition |
|---|---|
| N | No valid authority for the predecessor’s own-record facts. Includes malformed/forged proof and an authenticated role without applicable predecessor authority. |
| R | Valid own-record bearer receipt, within its issued status-only scope. It proves possession, not who holds it. |
| Z | Previously issued own-record proof is now expired, revoked or otherwise invalid. |
| A | Authenticated, currently applicable authority for the predecessor record. An elevated predecessor requires the relevant shield-cleared authority; a session alone is insufficient. |
| O/E | Ordinary/elevated classification at read time. Derived information also checks every ancestor’s current class. |
| X0 | No independently established authority to learn the survivor’s existence. |
| X1 | Independent, current authority to learn that existence. It does not automatically grant identity, content, audience or reporter information. |
| C | Current own disposition, with no current withdrawal/retraction overriding it. Render its actual authorized status; this is not a new `current` state literal. |
| W | A lawful, actually recorded withdrawal concerning this own record. STOP, notice withdrawal and task withdrawal do not establish report withdrawal. |
| T | A lawful, actually recorded retraction/correction concerning this own record. It does not mean the earlier record was erased. |
| M | The own record’s current joined/merged disposition. |

For C/W/T, a survivor class may describe a separately known candidate or historical relation. It is not queried or displayed merely because that dimension appears in a test tuple. W/T can coexist with historical joining; any historical joined fact follows the same disclosure rule as M.

An unmerged record without a survivor has no actual survivor class or existence decision. Its O/E × X0/X1 copies are equivalent test inputs, not four different real-world survivors.

N/Z with X1 is possible: the caller might lawfully know another record exists while having no authority for this predecessor. It still grants no predecessor read. Conversely, A with an elevated predecessor is impossible unless A includes the applicable shield authority; the failed case is classified N.

W/T are not established current outputs of the inspected route or proposed MB-1 state mapper. Until the owning unit supplies the lawful source event and exact consumer binding, emitting them is impossible. The matrix does not mint those states or a withdrawal right.

### 3.4 Exhaustive response partition

| Group | Exact combinations | Count | Minimum response and DRAFT text | Authorization/query rule |
|---|---|---:|---|---|
| G0 | N × all classes × both X × all states | 32 | Uniform refusal: **“This link does not open a report here.”** Offer the public request route without confirming a record. | Do not open a record-dependent query after proof failure. Any independent survivor authorization belongs to its separate route. |
| G1 | Z × all classes × both X × all states | 32 | Same refusal bytes as G0. Do not say “this report expired” or confirm prior issuance. | Validate expiry/revocation before record lookup. AP-1 remains available through its published, proofed human route. |
| G2 | R/A × C/W/T × all classes × both X | 48 | Show the authorized, known own fact using the state text below. Do not consult or display survivor fields merely to answer it. | Tenant + own-record authorization; current ancestor shielding for content-bearing fields; actual source event/record for each fact. |
| G3 | R/A × M × predecessor O/E × survivor O × X0/X1 | 8 | Proposed minimum: **“Your report was joined for handling. You can request an answer about your record.”** No destination, other report ID, content, count or identity. | Own-disposition query only. X1 permits only the independently granted existence scope through its authorized consumer. |
| G4 | R/A × M × predecessor O/E × survivor E × X1 | 4 | Same minimum as G3. Elevated content and identities remain separately withheld. | Validate X1 at read time. Do not turn its existence grant into a full-record grant. |
| G5 | R/A × M × predecessor O/E × survivor E × X0 | 4 | **Authority boundary remains unresolved.** Prepare the two roads in §3.7. No general joined-state disclosure or completed nondisclosure solution is accepted here. | Own authority is valid; survivor authority is absent. The query must keep own facts separate from protected relationship facts. |

**Arithmetic:** 32 + 32 + 48 + 8 + 4 + 4 = **128**. There is no unclassified nominal combination.

G3 is an ordinary proposed reading of the own-disposition promise where the survivor’s existence is not elevated-protected. It still requires the checker to reject a concrete re-identification or protected-relation counterexample. “Ordinary” is not permission to show another person’s identity or narrative.

### 3.5 Exact own-state text for G2

All are DRAFT text under WS-1; none is seated by this report.

| State | Minimum text | Required source | Forbidden substitution |
|---|---|---|---|
| C | **“Recorded status of your report: {authorized own-status label}.”** Follow with the standing human request route. | Actual current disposition and its lawful source. Existing MB-1 status clauses are inputs, not proof that every label is true. | Do not say “the fix held” from administrative closure alone, or derive the own status from the survivor’s private status. |
| W | **“A withdrawal of your report is recorded. That does not by itself end other work or obligations.”** | A lawful withdrawal concerning this report, with its recorded scope. | Do not translate STOP, a notice withdrawal, revoked receipt, or consent withdrawal into withdrawal of the report. |
| T | **“A retraction or correction of your report is recorded. You can request an answer about your record.”** | The actual correction/retraction, with current and historical treatment. | Do not imply deletion, erase the original, or reveal another record’s correction reason. |

The request-route footer should be present throughout authorized status pages. Its presence must not identify an elevated merge or a hidden record.

An authorized own fact remains visible even when other details are withheld. “Unknown” is lawful only when the particular fact is genuinely not known or derivable; it must not conceal a known disposition for implementation convenience.

### 3.6 Required data contract and finite controls

**Proposed response contract:**

```text
own_record_authorization
authorized_own_facts[]:
    fact_kind
    fact_value
    source_reference
    source_version
    recorded_as_of

human_request_route

Optional joined fact:
    permitted only by the adopted C21 disclosure rule

No survivor_id, survivor_count, shield_level, reporter identity,
raw narrative, protected reason, or automatic destination link.
```

The source references are internal authorization/provenance inputs. They are not automatically rendered to a bearer receipt holder.

**Query contract:**

1. Verify the exact proof, tenant, scope and current validity before record lookup.
2. Read the predecessor’s own disposition and source facts.
3. Evaluate joined disclosure separately. Follow no survivor pointer until a specific authorized purpose requires it.
4. Resolve shield restrictions at read time from current ancestors.
5. If separately permitted survivor information is requested, use its independently authorized consumer. Do not enrich the receipt response by joining it opportunistically.
6. Record own-record access through the owning MB-2/access mechanism where the law requires it. The old read-only MB-1 prototype is not evidence that this obligation disappeared.
7. Preserve oldest clocks and every live obligation. Status reading moves none of them.

Finite independent controls:

| Group | Positive control | Negative/side-channel control |
|---|---|---|
| G0/G1 | Public request route remains usable without confirming a predecessor. | Forged, wrong-tenant, absent, expired and revoked proofs give the same refusal shape; no IDs or causes in logs/cache keys exposed to callers. |
| G2 | Each authorized own fact renders from its actual source; changing a survivor alone does not change the response. | STOP does not become W; unrelated correction does not become T; shield retro-elevation removes protected derived fields without suppressing unrelated own facts. |
| G3 | Own M renders without querying or displaying survivor identity/content. | Different ordinary survivors and multiple merged predecessors do not produce distinguishable IDs, counts, destinations or response lengths. |
| G4 | Existence authorization is independently validated and can expire/revoke. | Loss of X1 cannot leave cached protected details; X1 alone does not reveal reporter identity/content. |
| G5 | Adopted first or second road is tested explicitly. | Compare worlds differing only in protected survivor presence/class, including an implicated operator holding a forwarded receipt. Inspect body, status, links, cache, timing and error behavior. |

The control includes ordinary→elevated and elevated→ordinary relationships, retro-elevation after token issuance, historical joins followed by W/T, and concurrent classification/merge changes. A consistent authorized snapshot is required; mixed snapshots must not publish stale disclosure.

### 3.7 Narrow conditional policy package

There is **one candidate boundary**, not four new questions. It is G5: valid own-record authority, known M, elevated survivor, no survivor-existence authority. R is a bearer and A has predecessor authority only; those distinctions must remain in the question and contract.

Current canon expressly protects elevated candidate existence and separately promises own dispositions. It does not expressly resolve whether a bare anonymous “joined” disposition is the prohibited existence signal in this exact cell.

**The independent checker/root must first adjudicate that scope.**

- If bare own M is already lawful under the existing boundaries, adopt G3’s minimal text ordinarily for G5 as well. No founder question is needed.
- If existing law already requires redaction of this relationship, implement the bounded second road ordinarily, subject to the own-record answer obligation. No new question is needed merely because the producer is missing.
- Only if the collision survives those readings does the following package become a genuine reserved clarification or change.

**Conditional exact question:**

> When valid proof authorizes a person’s own report status, and that report was joined to an elevated case whose existence the holder cannot otherwise learn, should the status page disclose only “joined for handling,” accepting its limited indirect existence signal, or withhold that relationship and give a bounded, proofed human answer about the person’s own record?

**First road — minimum truthful own joined status:**

> A valid own-record status capability may show “Your report was joined for handling,” including when the survivor is elevated. It discloses no survivor reference, destination, count, classification, identity, content or protected reason. Current shield rules still govern all derived information. Every page offers the proved, clocked, human-answered route. This selection expressly accepts the residual that the own joined fact can indirectly reveal another record’s existence.

Person benefit: the person sees what happened to their report without waiting for staff.  
Person cost: someone holding a forwarded receipt, including an implicated person, may infer another record exists. This cost cannot be claimed away by omitting its identifier.

**Second road — narrow relationship redaction with a real answer:**

> Where showing the joined fact would reveal protected existence and the holder lacks that authority, the page shows every other lawful, dated own-record fact and withholds only that relationship. It uses no fabricated “unknown,” elevated label or special protected-case hint. The standing request route proves who asks, reaches the named shield officer, answers within the registered clock, escalates to the named backup, and seals the answer or precise lawful withholding. Other merged cells continue to show their lawful own joined fact.

Person benefit: protects the other record and its reporter against the existence inference.  
Person cost: the person temporarily loses immediate visibility into an actual own disposition and staff acquire a real answering duty. The route cannot become permanent silence.

The second road needs class-neutral wording and a side-channel demonstration, not a special “protected merge” banner. A suitable DRAFT frame is:

> **“These are the recorded facts this page can show about your report. You can request further details from a named human.”**

The displayed facts must be dated and true. They must not falsely describe the last public fact as the current complete disposition.

Neither option is adopted or sent. The first option is not justified by R201 alone, and the second cannot be presumed if it narrows a person’s existing promise. Q21’s resource-display question remains separate.

---

## 4. C22 — complete ride-back send-refusal proof preparation

### 4.1 Actual source and governing scope

Historical v2 D7 is explicit:

`P/investigations/ride-back-PLAN-INV-4685/PLAN-V2.md:607`

It chooses `failed('provider_refused')` on the row only. V3 preserves that at `PLAN-V3.md:189–192`. The earlier plan named row-only refusal as a gap and offered reuse of `delivery.state_changed`; that historical alternative is not a semantic authorization.

Current sources:

| Source | Established static fact |
|---|---|
| `origin/main:packages/spine/ride_back.py:155` | Send-result actor is `system_job / worker.ride_back`. |
| `:394–405` | General lock helper takes card then ask. |
| `:569–591` | Per-ask send isolation; nonzero counts and fixed error codes/type names. |
| `:594–632` | T1 checks the ask, policy/consent/words, then commits `sending`, claimant and time. |
| `:633–649` | Wire occurs outside the transaction; definite refusal updates only the row. |
| `:650–662` | Accepted/ambiguous result updates row and stages `verification.ride_back_sent` together. |
| `:721–738` | Stranded sending recovers to ambiguous, seals that fact and never re-sends. |
| `:441–478` | Holds expose newest ask codes; existing attestation treatment remains distinct. |
| `origin/main:packages/spine/worker.py:710–728` | Housekeeping precedes notice expiry and has its own catch. |
| `:885–894` | Ask send runs after notice sends in its own catch. |
| `origin/main:db/migrations/0128_the_reporter_is_asked.sql:49–99` | Ask identity, states, constraints, one-open-ask index and RLS. |
| `:101–162` | Frozen identity/window/answer and lawful moves; ALWAYS guards. INSERT is explicitly allowed in any state. |
| `origin/main:packages/spine/notify/sms.py:10–19` | Refused means definite provider rejection before acceptance; ambiguous means the transport cannot establish acceptance. |

The proof promise comes from the direct admitted law:

`origin/main:ARCHITECTURE.md:888–898`

Domain state and its proof staging commit together; external effects require durable recovery. Actor and quarantine duties are at `:939–944`. These establish an ordinary completion obligation. They do not authorize falsely describing this ask as a notice delivery or an audience-ride event.

The inspected vocabulary at `ARCHITECTURE.md:998–1003,1044–1053` has no demonstrated exact ask-send-refusal literal. `verification.ride_back_sent` explicitly means accepted/ambiguous wire answer with a window. A refusal must not use it.

Current `verification.py:50–59` preserves recorded operator-attestation weakening where no ask could be carried, including provider refusal. C22 does not silently remove that law. PR223’s re-ask/escalation coexistence and terminal obligations also remain owed.

### 4.2 Load-bearing current limits

1. The refusal branch at `ride_back.py:639–645` does not stage proof and does not check the UPDATE result. It can return a failure count after another path already changed the row.
2. Unlike the general locked helper, that branch does not take the card/ask lock pair.
3. The wire is not committed in T1. A crash before T2 can recover an ambiguous result with no established wire value; no reader may invent one.
4. The ask table’s guards preserve several fields and moves, but allow initial INSERT in any state. They do not alone prove every failed row arose from a refused wire.
5. The notice fence rejects non-notice payloads at `notify/dispatch.py:650–691`. Giving it a fabricated `notice_id` is not a cure.
6. A process that observes a refusal and dies before persisting it leaves no durable refusal fact. Recovery must say unknown/ambiguous; it cannot reconstruct “provider said no” from elapsed time.

These are source findings, not executed behavioral results.

### 4.3 First road: durable send-cycle facts with truthful recovery

**Owner:** ride-back investigator/maker with INS-1 and the proof consumer’s owner.  
**Trigger:** before claiming sealed ask-send refusal or a complete ask-send proof boundary.  
**Priority:** P1 under PR225.  
**Scope:** ask send-cycle proof; no new provider, channel, automatic re-send, reporter identity or audience-ride authority.

The first road binds a stable attempt to the ask before the wire and records each durable outcome atomically. It preserves the current no-repeat recovery rule.

Proposed exact contract:

```text
One stable attempt identity is persisted before the wire.

Every send-cycle state transition has one matching proof fact
in the same transaction, or the transition does not commit.

A definite provider refusal means:
  the qualified adapter reported non-acceptance for that attempt;
  no sent/delivered/answered fact is inferred;
  the refusal code is fixed, not provider exception text.

A process crash with no durable result means:
  outcome unknown/ambiguous;
  no automatic repeat;
  visible responsible-human recovery.

Repeated result persistence is idempotent for the same attempt
and cannot create a second physical-send claim.
```

The responsible human is established from the ask’s approval, not from a worker claimant string. A proof defect/contradiction requires visible reconciliation. A definite provider refusal is not automatically a new last-inch recipient task, repeated-revalidation count, second No, or emergency hold.

### 4.4 Outcome and atomicity table

| Condition | Desired durable row/intent | Proof | Recovery/caller truth |
|---|---|---|---|
| T1 rejects invalid state or loses contention | No new attempt or state transition | No fabricated send-result fact | `contended`; no wire. |
| Freeze or quiet-hours gate | Remain approved | No provider-refusal fact | Deferred under the existing bound; a freeze is not counted as a provider refusal. |
| Card/class/words no longer permit send | Lawful withdrawn state and fixed scope/reason | Matching pre-wire ending fact | No wire; no claim that the provider rejected anything. |
| Consent/no endpoint prevents send | Suppressed with fixed code | Matching pre-wire fact, containing no endpoint | Preserve existing consent and attestation treatment; no false sent event. |
| T1 commits, process dies before the call | Attempt prepared/sending | Prepared intent exists | Recovery cannot know whether the call began; ambiguous under the existing conservative rule, no repeat. |
| Provider accepts, T2 commits | Sent plus actual result/window | Existing accepted ride-back fact, bound to attempt | Gateway acceptance is not human receipt or Yes. |
| Adapter raises ambiguous, T2 commits | Ambiguous plus existing window | Existing ambiguous fact, bound to attempt | No failure or delivery claim; no repeat. |
| Provider definitely refuses, T2 commits | Failed with fixed `provider_refused`, actual wire/attempt | New truthful refusal fact in the same transaction | Report failure only if the transition committed or the same committed result was found. |
| Known response observed, process dies before T2 | Sending until conservative recovery | No invented refusal/acceptance proof | Recovered ambiguous. The lost observation cannot be recovered from the row alone. |
| T2 transaction/staging fails | Both result row update and new proof roll back | No committed orphan event | Visible fixed error; later recovery says ambiguous unless a durable result is available. |
| Duplicate persistence of the same refusal | Same terminal result | One semantic outcome; duplicate delivery does not add a new act | Idempotent success for the existing matching result. |
| Concurrent worker on the same approved ask | One prepared attempt | One intent; loser does not stage a send | Partial uniqueness plus locked re-read; no second wire. |
| Housekeeping marks ambiguous before a slow refusal returns | Historical recovery remains visible | Append the late, attempt-bound definite result; never rewrite the recovered fact | Resolve current uncertainty by a lawful, specified transition, or leave a visible reconciliation conflict. |
| Late result conflicts with an answer or another final fact | Do not overwrite the answer/history | Contradiction fact bound to the attempt | Responsible-human reconciliation; no machine cancellation of a person’s answer. |
| Wrong tenant/ask/approval/attempt | No mutation | Refuse or quarantine | No cross-record attribution and no caller-supplied human actor. |

The slow-result row is important. Simply adding a refusal INSERT beside the current UPDATE would produce a sealed failure while the row remained ambiguous, or return “failed” after moving nothing. The maker must specify one lawful late-result transition and preserve both historical observations.

If adopting `outcome_ambiguous → failed` for a verified late definite refusal, the schema must require the same attempt and preserve the former ambiguous observation/window. That is an ordinary truthful recovery refinement, not authority to turn silence into refusal.

### 4.5 Minimal representation and patch candidate

**Candidate, not minted or selected:**

```text
literal: verification.ride_back_send_progress
namespace: verification
card-scoped: the ask's actual card
actor: system_job / worker.ride_back

payload:
  schema_version
  ask_id
  approval_id
  attempt_id
  operation:
    prepared | cancelled_before_wire | provider_refused | result_conflict
  fixed_reason_code, when applicable
  declared_wire, when actually known
  result_observed_at, when actually known
  prior_send_state
  resulting_send_state
```

The existing accepted/ambiguous `verification.ride_back_sent` facts remain truthful and gain the attempt binding in the versioned producer/consumer contract. No endpoint, page token, message body, provider response text or credential appears in this proof.

A narrower `verification.ride_back_refused` literal could encode the refusal alone. It would not, by itself, complete the intent/recovery boundary. The progress candidate avoids presenting that narrower patch as the whole cure.

**Required patch shape, report-only:**

1. T1 persists stable attempt identity and declared wire before the external call, with matching prepared staging.
2. T2 locks/re-reads the same card/ask/attempt.
3. Conditional UPDATE returns whether the lawful transition happened.
4. Only a successful matching transition, or a previously committed identical result, produces caller success.
5. Refusal row result and refusal staging commit in one transaction.
6. Durable uniqueness binds proof to the attempt and operation.
7. A store-level relationship guard prevents direct post-cut failed/sending rows from satisfying the new proof claim without their corresponding intent/outcome. Historical rows and fixtures are explicitly versioned; no fabricated backfill.
8. Holds/history/export consumers show the refusal and its proof state without confusing it with No, lapse, audience-ride refusal or notice delivery.
9. Proof staging failure/quarantine is visible and cannot be reported as completed sealing.

Ruling151, current rulings `:226–230`, allows the hand to enact a landing migration’s new word cell with independent checking and a digest line. It does not require a new policy vote merely because this candidate adds a literal. Ruling198 governs any unsealed prose enactment; member sentences remain under R201. The current sealed-file prohibition remains live.

The existing standalone verifier binds payload bytes but treats their meaning as opaque. A green chain therefore would not independently prove that the row transition, adapter outcome or actor was correct. INS-1 needs the matching semantic producer/reader controls.

### 4.6 Second road and acceptance boundary

**Second road:** retain row-only failure diagnostics and their honest holds/read surface.

It is useful interim work. It can state:

> **“The ask row records a provider refusal. That result is not included as a sealed refusal fact in the exported event proof.”**

It cannot claim completion of the direct atomic domain/proof promise without an independent finding that the controlling law excludes this send-cycle mutation. No such exclusion was established here.

Finite controls for the first road are the table’s crash boundaries, duplicate result, concurrent claimant, late refusal, wrong attempt/tenant, staging failure and direct-row insertion. Each must distinguish a valid durable refusal from ambiguous/lost observation and from a fake accepted/answered fact. Root may allocate this complete unit ordinarily; runtime and independent acceptance remain owed.

**C22 founder-question readiness:** none. Missing implementation, a new accurate internal word, or ordinary recovery transitions are not policy forks by themselves.

---

## 5. C25 — freeze episode and outside-proof preparation

### 5.1 Exact recovered files and real existing properties

The two filenames were recovered from the admitted root authority-recovery record, line62, before reading main:

```text
db/migrations/0083_the_gravest_switch_learns_who_and_why.sql
db/migrations/0093_the_tied_throws_learn_their_order.sql
```

They are not guessed private paths.

Existing properties:

| Property | Exact source and limit |
|---|---|
| Episode identity, scope, action, actor, reason, time | 0083:113–130. UUID identity; tenant/global scope; actor reference and bounded reason; `at` defaults to transaction-start `now()`. |
| Current tenant row attribution | 0083:186–191,324–335. `thrown_by` and reason are assigned from the declared transaction context. |
| Flip-to-episode atomicity | 0083:197–302,359–409. BEFORE seats reject unnamed/non-act writes; AFTER seats record actual landed transitions. |
| Episode immutability | 0083:159–179. ALWAYS refusal of UPDATE/DELETE/TRUNCATE. |
| Platform row cannot be manufactured absent | 0083:48–73 and its store guards. No deletion/truncation/re-key cure may be bypassed by treating absence as a lawful lift. |
| Non-act refusal | 0083:255–262,303–323; `notify/freeze.py:43–59`. Same-state writes and first tenant insertion open are refused. |
| Ordering | 0093:24–44,63–75. `at DESC, episode_seq DESC`; sequence breaks transaction-time ties. It is neither commit order nor count. |
| API attribution | `console_api.py:2410–2438,2467–2476`. Tenant route obtains the actor from `require_operator`, not the body. This is a source contract, not independently accepted authentication behavior. |
| Current posture | `console/posture.py:123–130,153–178`. Latest frozen episode by scope; open switch has no current thrower. |
| Epoch | `notify/dispatch.py:388–425,443–452`. Current freeze state and global/tenant versions are read into the authorization epoch. No episode identity or commitment is included there. |

Current attributed episodes are real source mechanisms. Absence of `freeze.*` is not absence of their integrity.

### 5.2 Two important limits beyond “no literal”

#### A. Insert policies do not prove human authorship

0083 explicitly records its write ceiling at `:95–107`, with policies at `:135–157`:

- A writer with INSERT privilege can insert its own tenant’s episode.
- The global policy permits tenant-NULL rows, including without tenant context.
- The episode mutation guard does not reject INSERT.

Thus immutability means an inserted row cannot be erased through those guarded operations. It does **not** mean every row was caused by a switch transition, or independently proves the named human acted.

The API obtains a witnessed session name. Bare SQL receives a declared GUC name. Those are different attribution strengths. No report may infer a human-held signature, independent witness or human understanding from `actor_ref`.

This does not establish actual account privileges or prove a live exploit; no account/DB source was accessed. It establishes what these policies and guards fail to prevent for a writer that already has INSERT.

#### B. Current display order is not a live version-to-episode binding

The current posture query chooses the latest `frozen` episode by transaction-start time and sequence tie-break. It does not join the live freeze version to that episode.

A finite counterexample for the future checker is:

1. Transaction A starts before B.
2. B lands a freeze and commits.
3. A later acquires the switch, lifts/rethrows as lawfully permitted.
4. A’s final freeze is current, but its episode has A’s older transaction-start timestamp.
5. A read prioritizing `at DESC` can select B’s superseded frozen episode.

The sequence warning correctly rejects treating values as commit order. It does not prove that transaction-start time selects the current act under this schedule.

A direct unbound episode INSERT is another counterexample: it can influence the “latest frozen” explanation without moving the switch.

Both are ordinary binding/reader issues. Historical rows must not be edited or reordered to manufacture a causal history.

### 5.3 What outside proof currently establishes

Direct canon:

- `ARCHITECTURE.md:888–898` — domain/proof atomicity and external-effect recovery.
- `:899–913` — the current authorization epoch and fail-closed worker race.
- `:914–925` — commitments, canonical bytes, checkpoints and timestamps.
- `:1238–1267` — outside verification, true trust limits, forever compatibility and as-of-checkpoint honesty.

Current outside-reader source:

- `verifier/EXPORT_FORMAT.md:44–57` specifies the three arrays; unknown extra keys are ignored.
- `:91–109` binds the canonical envelope and expressly does not hash the transport `event_id`.
- `verify_libration_export.py:56–67` treats payload meaning as opaque.
- `:515–520` creates checkpointed groups only for non-null card IDs.
- `:587–593` then requires every event’s card ID to belong to a verified group.

Consequences:

1. An arbitrary `freeze_episodes` JSON attachment would not become verified merely by travelling with a green bundle.
2. An added card-free freeze event would not, alone, complete outside proof. The inspected standalone reader would refuse that unanchored event at COVERAGE.
3. A fabricated card solely to evade coverage is not a lawful representation.
4. A content commitment must include the intended episode identity/version inside bound canonical content. A transport identifier is insufficient.
5. Neither a valid hash chain nor opaque payload binding proves the human attribution or the row-to-epoch relationship.

### 5.4 Unrecovered citation — exact limit

`console_api.py:2415–2417` cites frontier R2 of 2026-08-12. `:2473` quotes “unfreeze is the same ceremony reversed; both sealed.” Its episode quotation refers to a §5.8 design scope; `ARCHITECTURE.md` §5.8 is the emergency/degraded-mode section.

`origin/main:DESIGN.md` is absent at the required tip. Root confirmed that no exact admitted R2/design source was established and instructed that no alternative private/source recovery be attempted.

Therefore:

- I have **not** independently established the precise freeze-specific “both sealed” contract from its controlling original bytes.
- The console comment at `:2440–2450` is evidence of the recorded implementation limit, not law selecting a row-only proof ceiling or reserving a namespace vote.
- The direct admitted domain/proof and epoch clauses still govern the preparation.
- A stronger freeze-specific outside claim remains conditional on its actual authority and full representation. This source limit creates no automatic founder question.

### 5.5 First road — preserve episodes, bind the act and complete the required reader

**Owners:** FZ-1 and INS-1, with the proof/export/checkpoint owner. TP-1’s two-person correction/fallback remains a distinct obligation.  
**Priority/trigger:** P1 before claiming EXAM or complete outside-verifiable freeze history/epoch attribution.  
**First immediate ordinary cure:** bind the live switch version to the actual transition episode.

Proposed immutable binding:

```text
freeze_transition_binding:
  binding_version
  scope: tenant | platform
  scope_reference
  episode_id
  before_switch_version
  after_switch_version
  before_frozen
  after_frozen
  attribution_kind
  authenticated_actor_reference, when established
  declared_actor_reference, when that is all established
  reason_reference_or_commitment
```

The actual AFTER transition creates the episode and its binding in the **same transaction** as the switch/version change. A live posture read selects the binding for the switch’s actual current version. It does not choose current authorship by sorting unrelated episode timestamps.

A separate binding table avoids a pointer-only UPDATE of the switch that would collide with the existing “moved nothing” refusal or recursively mint another episode. The maker must preserve the existing AFTER/upsert discipline: no binding for speculative BEFORE INSERT, DO NOTHING, failed statement or no-op.

**Required invariants:**

- One binding per actual scope/version transition.
- The episode belongs to that scope and action.
- Before/after state and version match the actual landed row.
- Transition/version assignment cannot be forged by a writer supplying arbitrary fields.
- An unbound episode cannot explain the current switch.
- A post-cut direct episode insert cannot masquerade as an authenticated transition.
- Rollback removes transition, episode, binding and proof staging together.
- Historic episodes without a provable version relationship remain historic/unbound; no invented backfill.

The source of the existing numbered version-bump guard was not recovered in this preparation. Its exact public file and semantics must be established before implementation claims that the versions are protected. That is ordinary source preparation, not founder-supplied information.

#### Complete representation road A — versioned episode proof stream

This is the preferred candidate to develop first because it preserves the episode as the act’s existing record and does not require pretending a freeze is a card event.

```text
A versioned control-proof stream binds:
  canonical episode + transition binding;
  scope and authenticated/declared attribution strength;
  previous committed control head;
  authorization-version relationship.

A versioned checkpoint commits:
  control head and range;
  relevant tenant-chain head/range;
  exact as-of boundary and representation version.
```

For a platform freeze, the source stream is explicitly platform-scoped. A tenant/card proof refers to the platform version/committed control head relevant to its authorization epoch. It does not fabricate a tenant for the global act or repeat a human action as though each tenant threw it.

The reader must verify the control commitment and its relationship to the tenant epoch. Merely attaching it to today’s three-array bundle is insufficient.

#### Complete representation road B — exact versioned event family

A properly scoped event family could provide the same proof if its producer, card-free schema arm, tenant/platform representation, checkpoint coverage and reader semantics are all designed together.

No literal is selected here. Reusing `anchor.superseded`, `degrade.entered`, an access fact or a handoff artifact event would be false. A new `freeze.*` name does not solve the missing global scope or current reader coverage.

Road B must:

- capture the real transition atomically;
- state the real actor strength;
- preserve legacy exports;
- support card-free control coverage without a dummy card;
- handle platform-to-tenant epoch linkage;
- give complete, bounded as-of proof.

The choice between these equivalent complete mechanisms is an ordinary technical adjudication under the existing proof requirement. R151 governs a migration’s word cell if road B is selected. Neither option is a new policy vote merely because it introduces a representation.

### 5.6 Current, historical and outside-reader contract

Minimal DRAFT claim:

> **“This record binds a committed freeze transition and its authorization version as of the stated checkpoint. It shows the recorded attribution strength. It does not independently prove a human’s understanding, truthfulness or physical action, and it does not claim completeness beyond the pinned head and checkpoint.”**

Current readers:

- Use current state/version plus the corresponding binding.
- While open, show no current thrower; historic lifts remain in history.
- A missing binding is an explicit record/proof limitation, not a nameless human or an inferred episode.
- A campus lift while the platform is frozen still answers that sends remain closed.

Historical readers:

- Preserve the old `at` and sequence values and their meanings.
- Do not use sequence maximum as a count or as committed order.
- Mark pre-cut/unbound history truthfully.
- A baseline commitment proves the snapshot received at that baseline; it does not prove original causation or retroactively authenticate its actors.

Outside readers:

- Verify versioned canonical content, range/head, checkpoint and scope linkage.
- Verify transition semantics through the new documented reader, rather than infer them from opaque payloads.
- Reject omitted/uncommitted/wrong-epoch bindings.
- Distinguish attributed, authenticated-session and independently attested claims.
- Preserve every shipped-format reader path. Changes to the sealed standalone verifier require the existing sitting/authorization; this report supplies preparation only.

Retention and person-data:

- Operational global reasons must contain no person-data merely because every tenant can read them.
- A printable, bounded reason is not evidence of that semantic restriction.
- Any content-bearing reason committed outside its allowed readership follows the existing reference/envelope/commitment law; a raw reason must not be copied into a broader export by convenience.
- Registered retention/hold rules govern the content and its commitments. No new forever-retention promise or retroactive shredding policy is selected.
- Actor references and proof metadata are not permission to publish real identifier values.

### 5.7 Complete threat and acceptance table

| Counterexample | Required acceptance boundary |
|---|---|
| Crash between flip and episode/binding/staging | All commit or all roll back. No live version can lack its required committed binding. |
| BEFORE INSERT followed by conflict/DO NOTHING | No speculative act or duplicate episode/proof. |
| Concurrent transactions with reverse start/commit order | Current reader follows current version’s binding; history retains actual timestamps/sequence without a false commit-order claim. |
| Rollback consumes a sequence value | Lawful gap; no fabricated missing episode or count. |
| Duplicate throw/lift | Existing non-act refusal remains; no overwritten attribution or duplicate proof. |
| Direct unbound episode INSERT | Cannot explain current state or satisfy authenticated-transition proof. READ publication and tenant isolation remain intact. |
| Forged declared actor | Reader labels the actual attribution strength; API-authenticated and declared SQL actor are not interchangeable. |
| Wrong epoch/version or stale claim | No proof of current authorization; the actual send fence still fails closed. |
| Null-card event added to old export | No green outside-proof claim until compatible control coverage exists. |
| Extra JSON attachment | Explicitly unverified by the old reader; never advertised as covered proof. |
| Historic actor/version backfill | Refused as invented provenance; a truthful baseline is the available alternative. |
| Changed reason/content | Commitment and authorized content verification detect substitution within their stated retention/trust limits. |
| Split history shown to different holders | Preserve the established checkpoint comparison/witness-log limits. A new freeze representation does not erase them. |
| Provider already received bytes | No remote recall promise. A later freeze constrains future lawful sends; it cannot undo an external physical effect. |

### 5.8 Second road and readiness

**Second road:** retain the immutable episode mechanism, current readout and honest limits while the stronger binding/reader work remains owed.

Exact interim claim:

> **“The database records attributed freeze episodes and guards them against update, deletion and truncation. These rows are not currently included as verified freeze-history commitments in the standalone exported proof. Their actor fields alone do not prove human authorship.”**

This is truthful. It is not a completed outside-proof claim and does not resolve a version-to-episode attribution counterexample.

Person cost: an institution or affected person cannot independently check this history, current-epoch relationship or completeness from the supplied export; they must rely on internal records and the acknowledged attribution ceiling. The cost is concrete, not merely “more implementation later.”

**C25 readiness result:** root can ordinarily assign the current-version binding cure and a finite comparison of roads A/B. It must retain the unrecovered R2/design citation, current coverage failure and historical-provenance limits. No new founder question is established.

A founder question would arise only from a concrete proposal to weaken an established person-facing proof promise or grant new disclosure/actor authority—not from an accurate new event name, card-free format work, or missing implementation.

---

## 6. Source-path deviation and other evidence limits

One bounded source-path deviation occurred.

After a numbered 0068 reference, I attempted this guessed filename without first recovering its exact full name:

```python
subprocess.check_output(
    [
        "git", "-C", C, "show",
        "origin/main:db/migrations/0068_the_send_fence.sql",
    ],
    text=True,
    stderr=subprocess.PIPE,
)
```

The path was absent. No source bytes were read, and no alternative was sought. Root was informed. The report uses the admitted `notify/dispatch.py` epoch source and explicitly leaves version-bump guard verification owed.

The separate `origin/main:DESIGN.md` read was an admitted-reference check and returned absent. Root confirmed the source limitation; no alternative R2/design recovery occurred.

There was no new harness guard refusal, private-source access or established sensitive-data disclosure in this preparation. Whole sensitive/contact/session-reference lines were withheld where encountered. Earlier stopped sources and previously preserved deviation histories remain standing; this report does not reopen or reclassify them.

Static source inspection is not behavioral acceptance. Proposed fields, events, bindings, reader changes and controls have not been implemented or executed.

## 7. Finite next allocation

| Unit | Next complete preparation/action |
|---|---|
| **C21: MB-1/MB-2 + SH-3/WS-1** | Independently check the 128-cell partition, decide the exact scope of the four G5 cells, bind each state to its real source, and write the authorized query/response contract. Ask the conditional question only if the existing-law collision survives. |
| **C22: ride-back + INS-1** | Select the accurate progress/refusal representation ordinarily; prepare the attempt/state/staging/reader patch and the listed crash/concurrency controls. Preserve attestation, No, audience-ride and PR223 obligations. |
| **C25: FZ-1 + INS-1/proof owner** | Recover the exact public version-bump source through admitted references; prepare the immutable transition binding; compare the two complete outside-proof roads with compatible readers/checkpoints. Preserve legacy attribution and the R2/design source limit. |

These allocations close preparation ownership without claiming product completion. The different checker must judge this report before root adopts its new candidate contracts.

No question was sent. Pending Q21/Q23–25 remain pending; Q22 remains unready. Cost/real-use/graded-enactment, provider, sealed-file, witness, CI/clone and other standing holds remain unchanged.