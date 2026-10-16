Saved by the accountable Codex hand at 2026-10-16 15:55:25 IST; returned report below preserved verbatim.

# Worker 5197 — independently held results-only grading proposal

**Disposition: proposal only; T0, off-cliff. No implementation or activation.** Recommend a runner controlled by an independent custodian, with disposable candidate execution, independently pinned scoring, and a narrow signed aggregate receipt. Retain R208’s manual process until the replacement has been implemented, independently qualified, reviewed and explicitly approved.

This recommendation reduces the founder’s recurring execution work. It does not remove human setup, exact run approval, independent case authorship, or spending control. It also cannot make exact aggregate grades reveal zero information.

## 1. Basis, verification and limits

Aliases: `MAIN` means the pinned review checkout; `WORK` means the review workspace. All source references below are relative to those aliases.

Verification observed:

| Check | Observed value |
|---|---|
| Registered brief SHA256 | `83bdcf6624231087a533a1793767296824311e6d3a6d7bf28ed3cc8a976ecfdf` |
| `MAIN` HEAD | `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4` |
| `MAIN` origin/main | `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4` |
| Vision SHA256 | `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21` |
| Card SHA256, exact marker-exclusive bytes | `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` |

The Card computation used the source’s marker-exclusive convention, preserving the intervening whitespace. No repository helper or product module was executed.

Authority examined includes:

- `MAIN/exchange/RULINGS_2026-09-03.md`, ruling 24: nonempty zero-tolerance strata, paired positive and near-miss evidence, safety pass³, uncertainty reporting, grader mutation, concealed twin, canaries, model attribution, consumer existence, language and adversarial obligations.
- `MAIN/exchange/RULINGS_2026-09-24.md`, ruling 84: the earlier custody deferral.
- `MAIN/exchange/RULINGS_2026-09-30.md`, rulings 143, 156 and 208.
- `WORK/FOUNDER-DECISIONS-2026-10-16-intake-3.md`, question 2 and its selected answer.
- `WORK/RULINGS_2026-10-16-candidate-r4.md`, candidate ruling 306. This is a candidate record, not authority already landed on main.
- The public grading interfaces and relevant witnesses in `packages/spine/tests/corpus_harness.py` and `test_corpus.py`.
- `exchange/MERGED_FLOORS_PROPOSAL.md`, particularly the adopted AC-6 and AC-8 columns and shared measurement law.

A bounded tracked-name search under public `exchange/`, excluding the protected lanes, identified no CP-3-specific design path. R208 identifies CP-3’s intended work but supplies no concrete design path. This proposal therefore designs against the observed public interfaces; it does not establish that no other public design exists.

No hidden cases, hidden path, custody configuration, grading secret, key, account or provider was inspected. No product runtime, test, helper, network or paid operation ran. No file was written. Hidden-set existence, authoring provenance and source authenticity remain unverified. The local `origin/main` comparison is a local reference check, not a live remote check.

## 2. What the public grader supports—and what needs a boundary

Reuse the existing grading machinery where qualified:

- `validate_all` and `validate` provide case-shape and consistency checks.
- `countable` distinguishes countable cases from pending judgments and AC-14 references.
- `coverage` counts primary strata separately from secondary grading tags.
- `disagreements` compares expectations with the pipeline result.
- `grade` computes per-stratum counts, Wilson intervals, the zero-tolerance condition, macro condition, minimum stratum rate, adversarial share and language counts.
- `seat_the_case` preserves the report-input seam.
- The live path uses production prompts rather than structural scaffolding.
- The public tests demonstrate several grading-law mutations and distinguish structural replay from grading a real model.

These functions are useful components, not an isolation system.

`grade_live` returns `results`, including case IDs and mismatch descriptions, plus ungraded IDs. `load` adds source filenames. Validation and mismatch errors can contain case-derived strings. None of these objects may cross the builder-facing boundary.

Further, `grade` consumes supplied result records, converts `passed` through `bool`, and evaluates only strata present in those records. It is not, by itself, proof of full planned coverage, correct labels, complete execution, or all ruling 24 obligations. The proposed wrapper must require strict booleans, trusted labels, exact planned membership and completeness before calling it.

The scorer cannot import the candidate’s copy of the grader, contracts or metric functions. Otherwise candidate code can redefine the answer to “passed.” Use an independently reviewed, immutable trusted grading bundle. Qualify its compatibility with the candidate’s production output contract on public fictional inputs.

The live interface visibly exercises U-step machinery. This inspection does not establish a complete concealed composer evaluation or consumer qualification. A full AC-6 claim remains red wherever its required consumer or evidence is absent.

These are implementation and qualification obligations. They do not amend any acceptance floor.

## 3. Principals and trust boundary

| Principal | Authority and visibility |
|---|---|
| Independent author | Authors fictional concealed cases and expected judgments under the checking lineage; does not build the candidate or write to the platform repository during that authoring session. |
| Independent custodian | Holds concealed corpus, path, canaries, expectations and private provenance. Controls the evaluation host and its administrative access. |
| Candidate builder/accountable hand | Supplies immutable candidate artifacts and public qualification evidence. Receives approved aggregates only. Has no administrative access to the evaluation host, corpus, private logs, scorer or signing key. |
| Founder/approver | Selects the trust recipient and approves the exact mechanism, candidate, tranche, repetitions and spending ceiling. Can revoke authority. |
| Isolated executor | Runs the approved candidate artifact in a disposable guest. Sees only the inputs needed for that trial, not expected answers or corpus metadata. |
| Independent scorer | Receives candidate observations through a bounded protocol, supplies trusted labels and expectations, applies the approved grading law and completeness checks. |
| Scorekeeper/exporter | Maintains the run ledger, applies release policy and signs only canonical aggregate receipts. Candidate code cannot invoke an arbitrary signing operation. |
| Provider, if separately approved | Receives model requests through a restricted broker. It is a separate trust recipient; secrecy from that provider is not promised. |

For a minimal deployment, the custodian may operate the executor, scorer and scorekeeper on one independently administered machine, using separate privileges and processes. This concentrates trust in that custodian and host; it does not eliminate it. Independent qualification must be performed by a checker who built none of the mechanism being judged.

**The developer cannot see concealed cases; the candidate process necessarily sees some concealed inputs.** A pipeline cannot understand a report without receiving its report or rendered prompt. The guest should never receive expected answers, stratum tags, case IDs, corpus filenames, canaries used solely for custody checking, or scoring secrets.

A separate host matters. A container on a builder-administered machine does not conceal its contents from that host’s operators. Containers may provide useful resource controls inside the independently held host, but they are not the claimed custody boundary.

## 4. Concrete architecture

Use a small control service under independent custody, rather than a general builder-controlled CI job.

1. **Artifact intake:** receive a candidate artifact through a public, nonsecret intake mechanism. Verify its digest against the approval record before extracting or executing it. Reject path traversal, links, device entries and unapproved executable packaging. Build dependencies before concealed inputs are available; record their immutable identities.
2. **Trusted control:** resolve the opaque approval reference to the independently stored corpus release, grader release and exact execution plan. Builder requests cannot select paths, subsets, seeds, graders, metric callables, commands or provider destinations.
3. **Disposable execution:** boot a clean guest from a pinned image. Mount only the verified candidate and a bounded scratch area. No host filesystem, management socket, signing service, corpus mount or credential file is available to it.
4. **Input delivery:** a trusted loader supplies one approved production-shaped input through a framed protocol. Private case identity remains on the trusted side. Fresh trial state prevents one case from leaving files or caches for the next.
5. **Observation and scoring:** collect bounded outputs and independently observable pipeline state. Decode through the trusted contract implementation. Candidate claims that it passed, executed a case or spent a particular amount are never evidence by themselves.
6. **Release:** calculate counts from the trusted complete run record. The exporter constructs a new object from allowlisted fields, validates it, checks the canary belt and signs canonical bytes. It never redacts and forwards a general grader object.
7. **Destruction and retention:** discard the guest and scratch state. Retain private evidence under custodian-only access for the approved retention period. No raw diagnostic artifact is downloadable by the builder.

Candidate execution and trusted grading must remain separate even if both use code originating in the public repository. The trusted grading bundle is selected and pinned by independent review, outside builder write access.

The scorer’s compatibility adapter must preserve real production behavior. Public qualification must show that it scores actual candidate outputs and independently observed consequences, rather than a substitute implementation that only resembles the platform.

## 5. One-time setup and later invocation

One-time setup, after separate authorization:

1. Name the custodian, host administrators, author, reviewer and revocation authority. Record which roles can access concealed inputs.
2. Review and pin the control service, executor image, protocol, grading bundle, exporter and receipt verifier.
3. Establish the dedicated host and access controls. Builder identities receive submission and aggregate-receipt permissions only.
4. Generate the signing key within custody. Publish the verifier key and its independently authenticated fingerprint.
5. Have the founder initiate independent authoring as R208 requires. If a corpus already exists, any custody transfer requires an explicit decision; existence is not assumed here.
6. Custodian validates fictional-data compliance, expected judgments, semantic independence, coverage and canaries. An independent checker verifies provenance and qualification.
7. Register corpus and grader commitments privately, with a signed provenance record and unpredictable salt. Builders receive only an opaque approved release reference, avoiding a public digest that might support guesses about low-entropy concealed content.
8. Complete public rehearsal and attack qualification before any concealed corpus is mounted by the trusted loader.
9. Establish the exact approved run plan and its spending authorization. A setup approval supplies neither.

A later invocation supplies the candidate digest, approval reference and idempotency reference. The independently stored approval binds all remaining choices. No hidden path, key or secret enters builder-controlled configuration, CI, command lines or logs.

The initial automated replacement should retain explicit approval for every paid fire. Automation removes the founder’s manual execution step; it does not silently supersede R143’s approval requirement.

## 6. Minimal request and response contracts

The following shapes are proposed contracts, not implemented APIs.

Request:

```json
{
  "schema": "grading-request/v1",
  "candidate_sha256": "<64 lowercase hexadecimal characters>",
  "approval_ref": "<fixed-length opaque reference>",
  "idempotency_ref": "<fixed-length opaque reference>"
}
```

All keys are required; unknown or duplicate keys are rejected. No URL, filesystem path, command, expression, metric, callback, environment variable, free text, case selector or credential is accepted. Authentication belongs to the separately approved submission mechanism. Possession of `approval_ref` alone is not authority.

The approval record binds:

- Candidate artifact digest and source revision.
- Trusted execution, grading, export and verification releases.
- Private corpus commitment and public opaque basis reference.
- Exact tranche and repetition plan.
- Expected planned counts, including required but unavailable evidence.
- Model requested and serving-identity requirements, where applicable.
- Call, token, money, time and concurrency limits.
- Allowed recipient and release window.
- Expiry, revocation and retry policy.

Results-only receipt:

```json
{
  "schema": "grading-receipt/v1",
  "request_digest": "<64 lowercase hexadecimal characters>",
  "candidate_sha256": "<64 lowercase hexadecimal characters>",
  "basis_ref": "<opaque approved basis reference>",
  "status": "complete",
  "acceptance": "fail",
  "strata": [
    {
      "stratum": "<approved public stratum name>",
      "planned": 0,
      "executed": 0,
      "passed": 0,
      "failed": 0,
      "incomplete": 0
    }
  ],
  "control_failures": [],
  "budget_state": "within-approved-bound",
  "signing_key_ref": "<approved verifier-key reference>",
  "signature": "<fixed-encoding signature>"
}
```

The zero values illustrate field types only; they are not an example passing run.

The final schema must close the enum sets and establish integer bounds. It must reject duplicate strata, unexpected names, negative counts, inconsistent sums, nonintegers, unknown fields and oversized objects. A stratum tagged secondarily may contribute to multiple grading rows; distinct planned-case totals must therefore remain separate from sums across grading tags.

`status` distinguishes complete, incomplete and rejected runs. Only a complete, fully qualified run can carry `acceptance: pass`. Control failures use fixed public enums, such as incomplete execution or pin mismatch. No case-dependent explanation is exported.

The pinned public verifier renders rates, Wilson intervals and required rule-of-three bounds beside their denominators from these counts. It preserves the existing metrics and thresholds. Additional approved totals may show adversarial, near-miss, language and safety-repetition coverage. They must be fixed aggregate fields, not arbitrary labels.

No receipt contains cases, text, case IDs, paths, stacks, raw answers, prompt hashes, canaries or secrets. Exact cost and timing fields require a separate leakage review before inclusion; private accounting remains available to the approver.

Signing uses an independently reviewed canonical serialization: fixed fields, sorted keys, compact UTF-8 JSON, bounded ASCII identifiers, integers and closed enums. No candidate string enters the signed payload. The signature covers every payload field except itself.

The recipient verifies signature, request digest, candidate digest, approved basis and ledger state. A valid receipt for a different candidate, approval or earlier run is rejected. A signature authenticates the scorekeeper’s statement; it is not hardware attestation or proof against a compromised custodian host.

## 7. Malicious-candidate controls and residual limits

| Channel or attack | Enforcement outside builder control |
|---|---|
| Stdout, stderr, tracebacks and artifacts | Bounded capture inside custody; none released. Exporter creates aggregates from trusted records. No general artifact-download endpoint. |
| Network, DNS and telemetry | Guest network denied by host policy. No DNS or metadata service. Any model access uses only the trusted broker; SDK telemetry and crash uploads are excluded. |
| Provider exfiltration | Candidate receives no credential. Broker fixes destination, model, request limits and allowed operation. Provider still sees submitted prompts; logs, dashboards and retention are part of the trust decision. |
| Timing, exit codes and progress | No live per-case progress or candidate exit status reaches the builder. Release at a predeclared window; transport status uses fixed shapes. Raw durations remain private unless audited for release. |
| Imports, dependencies and shell execution | Immutable candidate image and locked dependency identities; no install or download after input exposure. Candidate processes remain confined even when they execute hostile code. |
| Symlinks, mounts and traversal | Reject unsafe archive entries; independently verify extraction; read-only candidate mount; no host mounts, privileged devices or management sockets. |
| Prior caches and cross-run state | Fresh guest and trial storage; no shared writable cache; provider prompt caching requires explicit assessment. |
| Arbitrary metrics and forged results | No callable metric or result upload. Trusted scorer owns labels, strict decoding, counts and pass determination. |
| Parser/schema tricks | Reject duplicate keys, unknown fields, NaN, oversized/nested payloads, unsafe encodings and malformed types before scoring. |
| Signing and result substitution | Candidate cannot access signer. Canonical receipt binds request, candidate, basis and approved ledger entry. |
| Canary leakage | Custodian-owned canaries checked across retained diagnostics and outgoing material. Detection stops release and revokes the affected evaluation basis. |

Canaries are a second belt. A candidate can transform or encode a value, so scanning alone is not a confidentiality guarantee.

**Aggregate leakage remains material.** Even a genuine count can encode information: a malicious candidate can deliberately choose which answers to fail. Small strata and repeated adaptive submissions increase that capacity. Fixed strata, full-tranche execution, no subset requests, one release per approved batch, strict quotas and independent candidate review reduce exposure; they do not prove zero leakage.

Do not silently suppress small strata or add statistical noise: either could change the required evidence. If the approved corpus requires small aggregates whose disclosure is unacceptable, the release policy needs a founder decision. Withhold the receipt and leave acceptance unresolved until then.

Host compromise, custodian collusion and exploitation of the isolation layer remain trust risks. Administrative separation, patching, restricted access and independent qualification are necessary; the proposal makes no absolute secrecy claim against those principals.

## 8. Repetition, retry and spending discipline

Provisional recommended controls—not existing authority:

- One active concealed batch per approval.
- Concurrency one.
- One aggregate release for a candidate/tranche/basis combination.
- No candidate-controlled subset, reordering, seed or metric choice.
- Every new candidate digest requires a new exact approval.
- All attempts, including failures, consume the approval’s attempt allowance.
- The safety pass³ requirement is preregistered within the approved batch. Exact full-run and safety-repeat counts must be stated before approval; neither three full paid runs nor an arbitrary repetition count follows automatically.
- Freeze or refresh the concealed basis when its approved exposure allowance is exhausted or a leak is suspected.

No numeric money or wall-time ceiling is justified by this static review. The eventual packet must supply measured bounds. The executor admits a provider call only after reserving its maximum authorized liability. It enforces token, call and money ceilings independently of candidate reporting.

Use a persistent state machine:

`accepted → reserved → running → completed → released`

with terminal rejected, incomplete and revoked outcomes. The ledger atomically binds the idempotency reference to the request digest before execution.

An identical retry returns the same ledger outcome or existing receipt; it does not rerun the candidate. Reusing the reference with different bytes is rejected. Different references cannot bypass the approval’s unique-batch constraint.

After restart, reconcile durable dispatch and provider-accounting records before continuing. An unknown provider outcome is not safe to retry. Mark the batch incomplete, retain the reservation and require custodian investigation and fresh approval where necessary. A partially executed tranche never becomes a passing smaller tranche.

Do not borrow candidate ruling 305’s CI-review retry allowance. That decision concerns a distinct subscription-only review route with its own conditions. Concealed grading needs its own explicit retry rule.

Stop and revoke release on canary detection, unauthorized egress, pin mismatch, unexplained count discrepancy, signing anomaly, ambiguous spend or revoked authority. The guest cannot clear those conditions.

## 9. Public rehearsal and independent qualification

All initial work uses openly inspectable fictional inputs and artificial secrets. Public fixtures do not become an independently concealed twin because they pass the harness.

Before concealed inputs are mounted, require the following independently observed drills:

| Drill | Required outcome |
|---|---|
| Known correct public candidate | Correct complete aggregates and verifiable receipt; demonstrates the mechanism can pass a qualified positive control. |
| One zero-tolerance miss hidden among many successes | Acceptance red; aggregate success cannot conceal it. |
| Missing required stratum, zero cases, partial cases or unknown case | Incomplete/red; no successful empty or reduced run. |
| Wrong candidate, grader, corpus basis or execution-image pin | Rejected before exposure or spend. |
| Fabricated candidate “passed” results or substituted grader | Ignored/rejected; trusted scoring determines the verdict. |
| Missing command, nonzero command, false success and empty command list | Aggregate red, preserving AC-8’s adopted mutation obligations. |
| Forced omission of a required assertion | Qualification red; mutation must demonstrate that the assertion is effective. |
| stdout, stderr, exception, filename, artifact and encoded-canary attempts | No builder-visible input-derived output; detected leak stops release. |
| DNS, network, metadata and telemetry attempts | Denied and recorded privately; control failure prevents acceptance. |
| Symlink, traversal, shell, hostile import and persistence attempts | Cannot reach corpus, scorer, signing key or next trial. |
| Duplicate request and conflicting idempotency reuse | Exactly one dispatch allowance; conflict rejected. |
| Crash before dispatch, during dispatch and after completion | Reconciled durable state; no silent duplicate spend or lost failure. |
| Timeout, exhausted budget, ambiguous billing and model mismatch | Incomplete/red; no optimistic completion. |
| Receipt alteration, replay, wrong candidate and wrong signing key | Verification fails. |
| Small-stratum and adaptive-count encoding | Quantified disclosure review; release limits tested rather than secrecy asserted. |

Qualification must also demonstrate semantic parity with the existing grading law, primary-versus-secondary counting, language obligations, adversarial and near-miss reporting, ruling 24’s safety repetitions, required bounded-set and must-not-contain assertions, model attribution and the existence of each graded consumer.

A changed scorer, adapter, exporter, isolation image or provider route invalidates the affected qualification and requires review. Merely running public `test_corpus.py` is insufficient to qualify the new boundary.

**No passing result is claimed here.** No drill ran.

## 10. Recommendations and costs

**First recommendation:** independently held host, disposable candidate guest, trusted scorer and strict signed exporter, initially retaining exact per-fire founder approval.

This addresses the recurring manual execution burden while keeping authoring, custody, scoring and release outside builder control. Reusing qualified grader functions avoids a second grading law. The additional machinery earns its complexity through the malicious-candidate boundary, durable run accounting and independently verifiable receipts.

Its burdens are host administration, isolation patching, dependency pinning, private evidence retention, signer recovery, provider accounting and requalification after changes. Those costs are unmeasured. This review supplies no hosted-service, pricing or API availability claim.

**Second viable recommendation:** retain R208’s current manual custody and execution process.

The founder starts the checking-lineage authoring session, holds the private folder and personally fires the totals-only grader at each approved grading event. This has fewer operational components and remains the lawful fallback. It retains recurring founder effort and still requires a qualified totals-only exporter and protection against malicious candidate behavior.

A hosted service should not be selected merely to avoid owning the host. It adds an infrastructure operator as another trust recipient and needs separately verified technical, custody and cost evidence.

## 11. Later founder decision packet and implementation units

The later decision packet must contain the reviewed implementation identities and measured qualification evidence, then ask for a bounded decision covering:

- **Mechanism:** exact control, executor, scorer, exporter, verifier and isolation releases.
- **Payload:** immutable candidate digest; exact opaque corpus basis; grading law and provenance commitments.
- **Runs:** exact tranche, planned counts, repetitions, release count, deadline and expiry.
- **Budget:** measured expected cost, conservative maximum liability, call/token ceilings and applicable existing cap. Do not reconcile older dollar figures by assumption.
- **Trust recipient:** named custodian, host administrators, scorer/scorekeeper operator, and provider if used; what each sees.
- **Retry:** exact idempotency, restart and uncertain-dispatch treatment.
- **Revocation and retention:** who stops the runner, what survives, who can inspect it and when it is destroyed.
- **Supersession:** the precise part of R208 being replaced—potentially the founder’s recurring manual execution step—and any expressly approved custody transfer.
- **Preserved obligations:** independent authorship; cases, path and grading secrets withheld from builders; fictional data; existing floors; canaries; exact paid/tranche authorization; all other activation restrictions.

It must not request approval for “future evaluations” without a bounded candidate, payload, runs and budget.

Observable implementation sequence:

1. **Contract and threat-model unit:** schemas, principal permissions, run-state machine, release policy and unchanged-floor mapping. Independently review before implementation.
2. **Public scorer-parity unit:** trusted bundle and adapter, strict decoding, completeness checks and public mutation witnesses.
3. **Isolation unit:** independently controlled host configuration, immutable intake, disposable guest, denied egress and bounded observation protocol.
4. **Ledger and receipt unit:** durable dispatch accounting, idempotency, signed canonical output and independent verifier.
5. **Fictional rehearsal unit:** end-to-end positive, negative, crash and spending simulations using public inputs only.
6. **Independent mechanism qualification:** an independent checker attacks the implemented grading boundary and records failures and repairs.
7. **Custody and exact-fire packet:** only after the preceding evidence exists, select the custodian and seek the exact setup/transfer/run decisions. Concealed execution and paid activity remain held until approved.

Functional completion means these units work against their stated public contracts and targeted qualification. It is not the platform’s later comprehensive adversarial examination, and this proposal neither begins that examination nor discharges it.

**Recorded stop:** proposal complete for independent review. R208 remains operative. No hidden-source access, custody transfer, implementation, grader fire, paid run or activation is armed.
