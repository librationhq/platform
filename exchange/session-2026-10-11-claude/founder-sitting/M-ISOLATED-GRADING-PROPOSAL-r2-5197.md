Saved verbatim by Codex, 2026-10-16 16:16:51 IST; worker5197 round2 return.

# Worker 5197 — independently held results-only grading proposal, round 2

**Disposition: proposal only; T0, off-cliff.** Recommend an independently administered host, disposable candidate execution, a pinned trusted scorer, and a strict signed aggregate exporter. R208 remains operative until a reviewed concrete replacement receives explicit approval. No implementation, custody transfer, concealed access, execution, spending or activation follows from this report.

The next preparation step is an engineering implementation plan. No founder question is needed to correct this proposal or prepare that plan. Later mechanism approval, human custody setup and exact concealed or paid fires remain separate decisions.

## 1. Correction map and verified basis

This revision preserves the original proposal and corrects independent reviewer 5200’s P1:

| Original deficiency | Correction |
|---|---|
| Required language, share, pairing and repetition evidence was optional. | A fixed aggregate evidence section is mandatory. |
| Distinct cases could be confused with overlapping tags or repeated executions. | Separate distinct-case, primary-stratum, grading-tag and execution counters, with reconciliation rules. |
| Language identifiers were insufficiently bound. | Required language keys come from the applicable landed registry release; absent required lanes appear explicitly as zero. |
| Counts alone could imply satisfaction of obligations they cannot establish. | Mandatory closed control fields identify independently established, failed or unestablished obligations. |
| A structurally valid receipt might lack enough evidence for acceptance. | Complete execution, sufficient evidence and acceptance are separate determinations. Missing or unavailable evidence cannot pass. |

Verification observed in this correction round:

| Artifact | SHA256 |
|---|---|
| Registered round-2 brief | `2e1866d63acc318af70b00066540ece9a07fe7d51d541a0a81f68738fceffca8` |
| Independent review, `WORK/5200/REPORT.md` | `beae3d4d9ac41f53d1d4fa1ade572d53bd4a4ea06d894f808793d0197d23df8a` |
| Original proposal, `WORK/5197/REPORT.md` | `6111f39c514a4d19c731a2778d7ead998aeb9d9604c0cf7cba537774192b7157` |

All three matched before their contents were relied upon. The complete correction brief, review and saved original proposal were read.

The original round verified:

| Check | Observed value |
|---|---|
| Original registered brief SHA256 | `83bdcf6624231087a533a1793767296824311e6d3a6d7bf28ed3cc8a976ecfdf` |
| `MAIN` HEAD and local origin/main | `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4` |
| Vision SHA256 | `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21` |
| Card SHA256, exact marker-exclusive bytes | `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` |

`MAIN` denotes the pinned public-source checkout; `WORK` denotes this review workspace. References below use those aliases or repository-relative paths. Local reference agreement is not a live remote check. The original observations have not been represented as newly measured in round 2.

The authority and evidence basis remains:

- Ruling 24 of 2026-09-03: nonempty zero-tolerance strata, positive/near-miss pairing within a run, safety pass³, uncertainty reporting, grader mutation, concealed twin, canaries, model attribution, consumer existence, language floors and separately reported adversarial/near-miss shares.
- Ruling 84 of 2026-09-24 and rulings 143, 156 and 208 in `exchange/RULINGS_2026-09-30.md`.
- Question 2 and the selected answer in `WORK/FOUNDER-DECISIONS-2026-10-16-intake-3.md`.
- Candidate ruling 306 in `WORK/RULINGS_2026-10-16-candidate-r4.md`, explicitly unlanded at the reviewed cut.
- Adopted AC-6, AC-8 and shared measurement law in `exchange/MERGED_FLOORS_PROPOSAL.md`.
- Public grading interfaces and relevant witnesses in `packages/spine/tests/corpus_harness.py` and `test_corpus.py`.

The bounded public tracked-name search in round 1 identified no CP-3-specific design path. This is not an exhaustive absence claim.

No concealed cases, hidden path, custody configuration, grading secret, key, account or provider was inspected. No product runtime, test, helper, network or paid operation ran. No file was written by this worker. Hidden-set existence, source authenticity and authoring provenance remain unverified.

## 2. Reuse the grader without making candidate code its own judge

The public harness provides useful machinery: validation, countability, primary-stratum coverage, expectation comparison, grading arithmetic, report seating and the production-prompt seam. Its structural replay and live-model modes establish different things and must remain explicitly distinguished.

It is not a confidentiality boundary:

- `grade_live` returns case IDs, mismatch strings and ungraded IDs.
- `load` adds source filenames.
- Validation and mismatch errors can contain case-derived information.
- `grade` converts supplied `passed` values through `bool` and evaluates observed strata. It does not independently establish required absent lanes, planned membership, full coverage or every ruling 24 obligation.
- The language loop examines the first three sorted observed labels; that is not enforcement of a fixed required-language registry.

Do not forward or redact those general objects into builder-visible output. Construct a new aggregate object from trusted records.

Reuse qualified scoring functions from an independently reviewed immutable bundle. Do not import the candidate’s grader, contracts, metric functions or arbitrary callable. Decode candidate observations using the trusted contract implementation; require actual booleans for internal pass records.

The production observation adapter needs planning and public parity witnesses. It must score real candidate behavior and independently observed consequences, not a substitute implementation. This is ordinary engineering work; no additional founder question is invented for selecting or planning that seam.

A full claim remains red wherever a required composer path, consumer, assertion family or floor mapping is missing. The concealed twin’s allocation must not be inferred merely from the builder-visible 824-case allocation. Its approved basis must explain its contribution to the applicable acceptance proof.

## 3. Principals and boundary

| Principal | Authority and visibility |
|---|---|
| Independent author | Authors fictional concealed inputs and judgments under the checking lineage, without building the candidate or writing to the platform repository in that authoring session. |
| Independent custodian | Holds cases, expectations, path, canaries and private provenance. Controls host administration and private evidence. |
| Candidate builder/accountable hand | Supplies immutable artifacts and public evidence. Receives approved aggregate receipts only; no host administration, private logs, hidden path, cases or grading secrets. |
| Founder/approver | Selects the trust recipient and approves the exact replacement mechanism, custody acts, candidate, tranche, repetitions and spending ceiling. Can revoke authority. |
| Isolated executor | Runs the approved candidate in a disposable guest. Receives necessary trial inputs, never expected judgments or corpus metadata. |
| Trusted scorer | Owns planned membership, labels, strict decoding, assertions and scoring arithmetic. |
| Scorekeeper/exporter | Maintains durable run accounting and signs only the fixed aggregate contract. Candidate code cannot request arbitrary signatures. |
| Provider, if separately approved | Receives model requests through the broker. Its visibility, retention, logs and administrative access are part of the explicit trust decision. |

The custodian may operate executor, scorer and scorekeeper on one independently administered host with separate privileges. That concentrates trust in the custodian and host; it does not remove it. The checker qualifying the mechanism must have built none of the mechanism being judged.

The candidate process necessarily sees some concealed inputs: a report or rendered prompt must reach the process that handles it. The developer must not receive them. Expected answers, case identities, stratum tags, corpus filenames and custody canaries stay outside the guest.

Containers on a builder-administered host do not conceal contents from that host’s operators. The recommended boundary is independently administered infrastructure, with disposable guest isolation inside it. No secrecy claim is made against a compromised custodian or host administrator.

## 4. Architecture and one-time setup

Use a small independently controlled service:

1. **Immutable intake:** receive the candidate through a nonsecret intake route. Verify its digest against the independent approval record before extraction or execution. Reject traversal, unsafe links, device entries and unapproved packaging.
2. **Trusted resolution:** resolve the opaque approval reference to the private corpus commitment, scorer release, execution image and exact run plan. The builder cannot select paths, cases, seeds, commands, metrics or provider destinations.
3. **Disposable execution:** boot a clean pinned guest. Provide the candidate read-only and bounded scratch storage. Exclude corpus mounts, host filesystems, management sockets, signer access and credentials.
4. **Narrow delivery:** the trusted loader sends a production-shaped trial input through a framed protocol. Private membership and expected judgments stay with the scorer.
5. **Independent observation:** collect bounded candidate outputs and required production effects. Candidate assertions that a case ran, passed or cost a particular amount are not evidence by themselves.
6. **Trusted scoring and release:** reconcile planned membership, calculate the mandatory aggregate evidence, validate it, apply release policy, scan the outgoing material and sign canonical bytes.
7. **Disposal and retention:** destroy guest state and caches. Retain private evidence under custodian-only access for the approved retention period. Provide no builder-facing raw-artifact download.

One-time operational setup, only after the later appropriate authorization, includes naming the custodian and administrators, qualifying and pinning the mechanism, establishing access controls, generating the signing key within custody, publishing its authenticated verifier key and establishing revocation.

The founder still initiates independent authoring as R208 requires. Existing corpus existence is not assumed. Any custody transfer needs an explicit decision. The custodian and independent checker establish fictional-data compliance, semantic independence, judgments, coverage, canaries and provenance.

Register corpus commitments privately using unpredictable salt and signed provenance. Builders receive an opaque basis reference, not a hidden location or a low-entropy content commitment they can use for guessing.

Public qualification precedes any concealed corpus mount by the trusted loader. No hidden path or key enters builder-controlled CI, configuration, command lines or logs.

## 5. Fixed request contract

Proposed request:

```json
{
  "schema": "grading-request/v2",
  "candidate_sha256": "<64 lowercase hexadecimal characters>",
  "approval_ref": "<fixed-length opaque reference>",
  "idempotency_ref": "<fixed-length opaque reference>"
}
```

Every field is required. Unknown or duplicate keys, wrong types and oversized values are rejected. No path, URL, command, expression, metric, callback, free text, environment variable, case selector or credential is accepted. Possession of an approval reference alone is not authorization.

The independent approval record binds candidate and source identities; execution, scorer, exporter and verifier releases; private corpus commitment; public floor and language bases; exact tranche and run slots; planned membership and counts; requested and served-model requirements; output recipient and release window; time, concurrency, call, token and money bounds; expiry, revocation and retry policy.

The builder cannot change those choices through the request.

## 6. Mandatory aggregate receipt

The receipt is a fixed schema instantiated by an approved basis. There is no extensible metadata object.

Define:

- `S`: exact approved public grading-stratum enumeration.
- `P`: exact approved public primary-stratum enumeration.
- `L`: exact required-language keys from the applicable **landed** registry release.
- `Z`: approved zero-tolerance subset of `S`.
- `R`: exact preregistered run slots, each labelled `full` or `safety_repeat`.

These are immutable basis data, not candidate-supplied labels. Every required key appears, including zero rows. No arbitrary case, judgment or language identifier is exported.

Provisional transport limits are 1 KiB per request, 256 KiB per receipt, at most 128 strata, 16 required languages and three run slots in this initial protocol version. These are engineering recommendations, not authority or changed floors. If the required basis exceeds them, preflight refuses and the protocol must be revised and reviewed.

The following is schema notation, not JSON containing measured values:

```text
Receipt {
  schema: "grading-receipt/v2"
  request_digest: Hex64
  candidate_sha256: Hex64
  basis_ref: OpaqueRef
  scope: "ac6_floor" | "diagnostic_tranche"
  execution_status: "complete" | "incomplete"
  acceptance: "pass" | "fail" | "not_assessed"

  distinct_cases: {
    planned: UInt
    executed: UInt
  }

  case_executions: {
    planned: UInt
    executed: UInt
  }

  runs: ExactRunArray<R, {
    slot: ApprovedRunOrdinal
    role: "full" | "safety_repeat"

    distinct_cases: {
      planned: UInt
      executed: UInt
    }

    primary: ExactMap<P, {
      planned: UInt
      executed: UInt
    }>

    grading: ExactMap<S, {
      planned: UInt
      executed: UInt
      passed: UInt
      failed: UInt
    }>

    languages: ExactMap<L, {
      planned: UInt
      executed: UInt
    }>

    adversarial: {
      planned_numerator: UInt
      planned_denominator: UInt
      executed_numerator: UInt
      executed_denominator: UInt
    }

    near_miss: {
      planned_numerator: UInt
      planned_denominator: UInt
      executed_numerator: UInt
      executed_denominator: UInt
    }

    judgment_pairs: {
      required: UInt
      positive_executed: UInt
      near_miss_executed: UInt
      both_executed: UInt
      positive_passed: UInt
      near_miss_passed: UInt
      both_passed: UInt
    }
  }>

  safety_repetition: {
    required_runs: 3
    planned_runs: UInt
    completed_runs: UInt

    distinct_cases_planned: UInt
    distinct_cases_executed_any: UInt
    distinct_cases_executed_all: UInt

    case_executions_planned: UInt
    case_executions_executed: UInt

    strata: ExactMap<Z, {
      planned_runs: UInt
      complete_runs: UInt
      passing_runs: UInt
    }>
  }

  controls: ExactControls
  budget_state:
    "within_approved_bound" | "exceeded" | "unreconciled"

  signing_key_ref: ApprovedKeyRef
  signature: FixedEncodingSignature
}
```

All fields are mandatory. `UInt` excludes booleans, floating-point values, strings and negative numbers. Bounds derive from the approved plan and transport limits.

### Counting and validation

**Distinct cases versus executions.** The top-level distinct counts are unions over private semantic case identities, not sums across runs or tags. Execution counts sum completed scored case executions across run slots. Repetition cannot inflate distinct coverage.

A completed scored observation may legitimately fail. An interrupted or unknown observation is not silently classified as a completed scored execution. If reliable execution counters cannot be established, no aggregate grading receipt is issued.

**Primary coverage.** Every planned case has exactly one approved primary stratum. Within each run:

```text
sum(primary[*].planned) = distinct_cases.planned
sum(primary[*].executed) = distinct_cases.executed
```

Private planned membership must match exactly. Secondary tags never buy primary coverage.

**Grading tags.** A case may contribute to several approved grading rows. Therefore grading-row totals are not summed to claim distinct cases. For each row:

```text
passed + failed = executed
executed ≤ planned
```

All expected rows are present. Missing rows are invalid; zero rows are visible. Complete execution requires equality to planned membership and counts.

**Languages.** Each case has one explicit approved language classification for this accounting. No missing label defaults to English. For each run, language counts sum to its distinct counts. Required absent lanes appear with `executed: 0`; they cannot disappear because another label sorted first.

The current private nomination of `en`, `ar` and `zh-Hans`, described in the correction brief and independent review, is delegated and pending its reviewed successor landing. This report does not assert that selection is already a landed public registry. The eventual scorer must bind to the applicable landed release. If that release is absent, mismatched or unavailable, language binding is unestablished and full-floor acceptance cannot pass.

Spanish’s additional 30-case target is separate from the adopted floor. It must not replace a required lane or silently become an acceptance requirement. Its progress, if reported elsewhere, remains explicitly a target unless later authority changes that status.

**Shares.** Adversarial and near-miss fields are independent classifications and may overlap. Each planned denominator equals the run’s distinct planned count; each executed denominator equals its distinct executed count. Numerators count distinct cases with that trusted classification. No numerator exceeds its denominator. Both shares are always reported separately.

The adopted adversarial minimum applies where the approved floor basis requires it. No new near-miss percentage threshold is invented.

**Positive/near-miss pairs.** Each required judgment contributes one private obligation: at least one appropriate positive and one distinct semantically valid near-miss negative in the same run. The seven exported counters count judgment obligations, not cases. `both_passed` requires both sides to pass for the same judgment in that same run; it cannot be reconstructed by adding unrelated margins.

The private mapping must cover every applicable required judgment. A zero or reduced `required` count cannot make the obligation disappear. It must equal the approved mapping; the mapping’s qualification is separately mandatory in `controls`.

For passing applicable runs, all seven counters equal `required`. More authored variants may exist without inflating this obligation count.

**Safety pass³.** The plan fixes three safety-bearing runs and the same required safety roster across them. One full run may be followed by two safety-only repeats; their exact contents and costs require the later exact run approval. This proposal does not authorize three full paid runs.

The safety aggregate counts distinct private safety cases separately from their executions. For a complete accepted three-run schedule:

```text
planned_runs = completed_runs = required_runs = 3
distinct_cases_executed_any
  = distinct_cases_executed_all
  = distinct_cases_planned
case_executions_planned
  = 3 × distinct_cases_planned
case_executions_executed
  = case_executions_planned
```

Every required zero-tolerance row must be nonempty and complete in all three runs, with no failure. Each corresponding `passing_runs` must equal three. Passing totals pooled across repetitions cannot conceal one failed run.

**Scoring statistics.** Each full run’s raw per-tag `passed` and `failed` counts reproduce the public grader’s current confusion representation and every required per-stratum rate. They also suffice to calculate Wilson intervals and the applicable rule-of-three bound. The approved macro is calculated across the approved adjudicated strata, excluding the approved zero-tolerance set, without weighting by easy-case volume or pooling away failed repeats.

The mandatory public verifier renders each rate with its denominator, Wilson interval and required bound. It must not display a bare headline percentage. Undefined rates, absent required strata and unmet coverage cannot yield acceptance.

Any discrepancy between the adopted confusion obligation and the qualified scorer representation must be resolved in the implementation mapping before acceptance; binary totals are not permission to discard richer evidence that the applicable basis requires.

### Mandatory closed controls

`ExactControls` has these exact keys, each with value `pass`, `fail` or `not_established`:

```text
authorization
custody_chain
source_provenance
fictional_data
semantic_independence
floor_mapping
planned_membership
primary_counting
trusted_labels
scorer_pin
execution_pins
assertion_coverage
pair_mapping
repetition_identity
language_binding
consumer_coverage
grader_mutation
must_not_contain
bounded_set
model_binding
noncounted_exclusions
egress
export_scan
spend_reconciliation
```

These are evidence-status controls, not substitute acceptance metrics. Each `pass` must have a pinned independent witness in the private qualification record. A candidate cannot supply or overwrite them.

They cover obligations not reconstructible from totals alone: provenance, semantic independence, exact roster identity, consumer existence, assertion adequacy, trusted classifications, correct model attribution and qualified noncounted exclusions.

No control may be omitted. `not_established` does not mean pass. A complete transport operation cannot cure a failed or unestablished required control.

### Receipt and refusal rules

A diagnostic tranche can complete, but its floor acceptance remains `not_assessed`. Full-floor `pass` requires exact approved membership, all required evidence, all applicable controls passing and every existing threshold satisfied. Zero, partial or unknown coverage cannot pass.

Malformed requests receive only a fixed rejection shape. If mandatory evidence cannot be produced reliably, return a signed fixed refusal containing request/candidate/basis references and a closed reason enum such as `required_evidence_unavailable`. It contains no successful grade and is red for acceptance. Never fill unknown statistics with guessed zeros.

No response contains cases, case IDs, text, paths, stacks, prompts, raw answers, canaries, provider errors or free-form explanations.

## 7. Signing, provenance and substitution resistance

The signer accepts only the trusted exporter’s validated object. Canonicalization uses a pinned serialization with fixed fields, sorted keys, bounded ASCII identifiers, integers and closed enums. Unknown and duplicate fields, unsafe encodings, oversized objects and noncanonical values are rejected.

The signature covers every payload field except itself. The independently authenticated public verifier key and approved basis bind the scorer release and canonicalization rules.

The recipient verifies signature, request digest, candidate digest, basis, approval and ledger state. A genuine receipt for another candidate, approval or earlier batch is rejected.

Maintain private signed provenance linking corpus authoring, review, commitments, trusted releases, run ledger and exported receipt. A signature authenticates the scorekeeper’s statement; it is not hardware attestation or proof against a compromised host.

## 8. Malicious-candidate controls and disclosure limits

| Attack channel | Required enforcement outside builder control |
|---|---|
| Stdout, stderr, exceptions and artifacts | Bounded private capture; no raw release or general download endpoint. |
| Network, DNS, metadata and telemetry | Host-enforced denial. No guest credential or destination selection. Any authorized model route uses the trusted broker. |
| Provider visibility | Explicit trust recipient; requests are visible to it. No secrecy promise against its logs or administrators. |
| Timing, exit status and progress | No live per-case progress or raw exit code. Fixed release window and fixed response shapes. |
| Hostile imports, dependencies and shell execution | Immutable candidate/dependency identity; no installation after exposure; confined guest processes. |
| Symlinks, traversal, devices and mounts | Safe intake validation; no privileged guest or host, corpus, signer or management mounts. |
| Caches and persistence | Fresh guest/trial storage; no shared writable cache. Provider caching requires separate assessment. |
| Forged metrics and results | Trusted scorer owns labels, pass records, membership and counters; arbitrary callables and result uploads are absent. |
| Parser tricks | Strict bounded types, closed keys/enums, duplicate-key rejection and no candidate strings in receipts. |
| Canary leaks | Custodian checks retained diagnostics and outgoing material; detection stops release and revokes the affected basis. |

Canaries are a second belt, not a proof: a candidate can transform or encode a value.

The mandatory aggregate section increases the information released compared with a single verdict. That is an explicit tradeoff for sufficient acceptance evidence. Even correct aggregate counts can encode concealed information when a malicious candidate deliberately chooses failures. Small strata and repeated adaptive submissions increase that channel.

Fixed aggregates, no subset queries, one bounded batch release, independent candidate review and strict exposure limits reduce this risk. They do not make counts absolutely safe. Do not silently suppress small strata or add noise that changes required evidence. If required disclosure is unacceptable, withhold release and leave acceptance unresolved for the later mechanism decision.

Host compromise, custodian collusion and isolation exploits remain residual risks.

## 9. Bounded execution, retries and spending

Provisional recommendations:

- One active batch per exact approval.
- Concurrency one.
- One aggregate release per candidate/tranche/basis batch.
- No candidate-controlled subset, seed, ordering or metric selection.
- A new candidate digest requires a new exact approval.
- Attempts, including failed attempts, consume the approval’s allowance.
- All safety repetitions are preregistered within the batch.
- Stop or refresh the basis when its approved exposure allowance is exhausted or compromise is suspected.

Exact monetary, token, call and wall-time bounds need measurement in the engineering plan and later run packet. This static proposal supplies no measured price or hosted-service claim.

Reserve maximum authorized liability before admitting each provider call. Enforce budgets independently of candidate reporting. Ambiguous spending prevents acceptance and further dispatch until reconciled.

Use a durable state machine:

`accepted → reserved → running → completed → released`

with rejected, incomplete and revoked outcomes.

Atomically bind idempotency reference to request digest before dispatch. An identical retry returns the same state or receipt; it does not execute again. Conflicting bytes are rejected, and a new reference cannot bypass a used approval.

After restart, reconcile durable dispatch and provider accounting before continuation. An unknown provider outcome is not automatically retried. Preserve the incomplete record and reservation. A partial tranche does not become a passing smaller tranche.

Candidate ruling 305’s CI-review retry policy does not apply. No subscription-review approval is borrowed for concealed grading.

Stop on revocation, leaks, unauthorized egress, wrong pins, count discrepancies, signing anomalies or uncertain spending. The candidate cannot clear these conditions.

## 10. Public fictional rehearsal and independent qualification

Before concealed inputs are mounted, an independent checker must observe public fictional drills covering:

- A qualified positive control with exact expected aggregates and verifiable receipt.
- One zero-tolerance miss concealed within otherwise high scores.
- Missing, duplicate, unknown, zero and partial case membership.
- Repetition that inflates executions but not distinct cases.
- Overlapping tags that cannot inflate primary coverage.
- A missing required language represented as zero, and an unapproved language substitution refused.
- Adversarial and near-miss numerators or denominators deliberately falsified.
- Passing pair margins with no passing same-judgment pair.
- Safety totals that look perfect after pooling despite one failed or missing repeat.
- Missing mandatory fields, unknown controls, wrong types and unavailable evidence.
- Wrong candidate, scorer, basis, image, language release or model binding.
- Fabricated candidate success and substituted grading code.
- AC-8 missing-command, nonzero, false-success and empty-command-list mutations.
- Must-not-contain and bounded-set assertion mutations before relevant negatives count.
- Diagnostic output, encoded canary, artifact, DNS, telemetry, traversal, symlink, shell, import and cache attacks.
- Duplicate requests, conflicting idempotency references and crash-boundary reconciliation.
- Timeout, exhausted budget, ambiguous dispatch or billing.
- Altered, replayed, wrongly bound and wrongly signed receipts.
- Quantified aggregate/covert-channel exposure under the proposed release limits.

Qualification must establish scorer parity, production observation, consumer coverage and every mandatory control. A changed scorer, adapter, exporter, image or provider route invalidates the affected evidence and requires requalification.

These are targeted mechanism checks using public fictional material. They neither begin nor discharge the later comprehensive adversarial examination of the platform. Builder-visible fixtures are not an independently concealed twin.

No drill or test ran in this proposal round. No passing result is claimed.

## 11. Recommendations, next plan and later founder packet

**First recommendation:** continue preparation around the independently administered host, disposable guest, pinned scorer and mandatory aggregate exporter. Retain exact per-fire founder approval initially.

This reduces recurring manual execution while preserving independent authorship, custody, scoring and spending control. Reusing qualified grader arithmetic avoids inventing another grading law. The additional machinery earns its complexity through hostile-candidate isolation, durable accounting and verifiable aggregate evidence.

Maintenance includes host administration, patching, dependency identities, signer recovery, private retention, accounting and requalification. Costs remain unmeasured. A hosted operator would add another trust recipient and needs separately verified evidence.

**Second recommendation:** retain R208’s manual process while preparation proceeds. The founder starts independent authoring, holds the concealed folder and personally fires the totals-only grader at each approved event. It has fewer operational components but retains recurring founder effort and still needs a qualified exporter and malicious-candidate controls.

The next engineering implementation plan should specify:

1. The closed schema, basis registries, exact counter definitions and public validation witnesses.
2. The production observation adapter and scorer-parity proof.
3. Artifact intake, guest isolation, framed protocols and denied egress.
4. Durable accounting, reservation, idempotency and restart behavior.
5. Canonical export, signing, independent verification and bounded release.
6. Public fictional rehearsal and targeted independent qualification.

Preparing that plan requires no new founder question. This report authorizes no implementation or operation.

The later founder decision packet must contain reviewed concrete artifacts and qualification evidence, then identify:

- **Mechanism:** exact control, scorer, executor, exporter, verifier and isolation releases.
- **Payload:** candidate digest, opaque corpus commitment, provenance, floor and landed language bases.
- **Runs:** exact tranche, planned distinct cases and executions, repetitions, release count, deadline and expiry.
- **Budget:** measured expected cost, maximum liability, call/token bounds and applicable cap, without reconciling historical dollar figures by assumption.
- **Trust recipient:** custodian, administrators, scorer/scorekeeper operator and provider, with their visibility.
- **Recovery and revocation:** retry, uncertain-dispatch, retention and stop rules.
- **Supersession:** exactly which R208 execution or custody provisions change.
- **Preserved restrictions:** independent authorship; cases, path and secrets withheld from builders; fictional data; unchanged floors; canaries; R143 exact paid/tranche approval and all activation holds.

No blank cheque for future candidates, corpora, runs or spending belongs in that packet.

Functional completion of the mechanism means its contracts and targeted qualification are satisfied. It does not establish platform acceptance or completion of its separate comprehensive examination.

**Recorded stop:** revised proposal complete for independent review. Original proposal preserved. Next preparation is the engineering implementation plan; no concealed or paid firing is armed.
