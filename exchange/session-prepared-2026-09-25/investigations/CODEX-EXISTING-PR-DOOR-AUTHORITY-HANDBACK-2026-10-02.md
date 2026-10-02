# Existing PR-door authority reconciliation

**Existing recorded authority covers the unchanged subscription-based CI reader. No new founder decision is required solely because an ordinary PR would trigger that reader.** This does not release Q36/Q37, authorize this investigator to create a PR, or authorize a different billing route.

## Source-backed authority

At cached main `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`:

- **Ruling 7**, `exchange/RULINGS_2026-09-08.md:281–307`, selects the most capable model available in the harness being used, at highest or second-highest reasoning effort. Its initial API interpretation is superseded by ruling 10.
- **Ruling 10**, the same file at `380–434`, explicitly directs the door to judge through an existing paid subscription harness, without per-token API billing. It rejects obtaining Anthropic/OpenAI API keys for every-PR judging.
- **Ruling 12**, `exchange/RULINGS_2026-09-12.md:235–260`, retires the approval veto and expressly retains the reader running on PRs and posting its verdict.
- **Ruling 13**, `262–273`, preserves green suite, independent checker and declared landing basis.
- **Standing ruling 89**, `exchange/STANDING_AUTHORITY.md:305–312`, makes the CI door advisory during the build phase and retains independent review, green CI and declared basis.

**R219 does not retire this CI reader.** Its selected words at C’s `exchange/RULINGS_2026-09-30.md:510–519` say Claude-specific instructions do not apply “to you (Codex)” and prescribe Astra/Sol for this continuation’s orchestrator and dispatched workers. They do not direct migration of the separate existing Claude subscription CI job.

R232/R233 preserve existing spending permissions, explicit paid-run approval and specific holds. They do not rescind the earlier explicit recurring subscription-reader authorization or grant API billing, procurement or product-provider activation.

## Exact workflow scope

Current `.github/workflows/door.yml` is **20,226 bytes**, SHA256:

`0e35a585f0d40a70214bf475d9dc32c88803900838aeddf0eb877b23876505b6`

Its actual declarations establish:

- PR events: **opened, synchronize, reopened, ready_for_review**.
- Both jobs run only for a **non-draft PR**.
- Deterministic checker: **5-minute** workflow timeout.
- Model door: **50-minute** workflow timeout; same-PR concurrency cancels an earlier in-progress run.
- The judge’s installation/invocation/posting steps require the existing three-part configuration predicate.
- Configured execution installs the hash-checked Claude harness, invokes `tools/door.py`, retains artifacts and posts the resulting App review.
- Model, effort and inner timeout are passed from repository variables. The workflow comments describe `best`/`max` fallbacks and a 2,400-second inner default; **their applied values and program enforcement were not inspected here**.
- The workflow omits an API billing key from the judge environment. That is source evidence, not verification of actual configuration, subscription entitlement or billing.

The existing job is therefore authorized **within the selected subscription-harness/model/effort conditions**. No secret, variable value, account state or served model was queried. Configuration absence is not assumed.

SAFE, REFUSED and could-not-judge retain distinct outcomes. An actual refusal must be handled under the controlling review rules; it cannot be relabeled to facilitate landing.

## Preparation and next-action boundary

A concrete candidate and its evidence can be prepared locally under an appropriate maker assignment without triggering this PR workflow. This review grants no such mutation itself.

When PR creation is otherwise authorized, the unchanged job’s recurring subscription review is already covered. Creating a PR still requires resolution of the applicable pending integration holds. No workflow disablement, draft-based gate bypass, configuration change or alternate model runner is needed to resolve this authority seam.

A future proposal to introduce API billing, change harness/workflow/configuration, or activate a product provider requires its own applicable authority and review. None is proposed here.

## Evidence qualifications

- The brief’s inferred `exchange/RULINGS_2026-09-10.md` locator was absent. Root supplied the correct **main `exchange/RULINGS_2026-09-08.md`** locator, whose relevant complete entries were read. No absent-locator retry occurred.
- Relevant source identities: rulings 09-08 **40,577 bytes / `2af15abbbb987dc16351b406350e8e550052621cea8d30662a4f391b015855bd`**; rulings 09-12 **20,139 bytes / `c9da669d366df893f085dd46859236c0cbd853600e8594542ba6fb84a8f01c46`**; standing authority **23,398 bytes / `9eea1bb7e46915dca379607cbf4ed43b3181ac3544e6fbb24472e3f1e6fcf74e`**.
- The earlier inventory’s advisory-echo finding concerned `ai-code-gates.yml` only. It does **not** establish that all PR workflows are model-free; `door.yml` is the separately authorized reader.
- One overlong ruling display included neighboring source-instrumentation metadata. It is excluded from evidence; its identifiers are not repeated.

**No network, pricing, credential/account inspection, model execution, mutation or workflow action occurred. Cost remains paused; all specific holds remain. Stopped after the finite reconciliation.**