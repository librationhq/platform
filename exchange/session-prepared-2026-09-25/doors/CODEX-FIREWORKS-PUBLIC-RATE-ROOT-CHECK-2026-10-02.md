# Current Fireworks public rates — root check

T0/off-cliff, passive public documentation review only,2026-10-02. Root independently checked the new rates and request facts returned by F in `CODEX-CURRENT-MODEL-AUTHORITY-AND-PUBLIC-FACTS-REPORT-2026-10-02.md` (12869 bytes, SHA25602cb47702f08a44e6ed7def901d8aaae61edaed46176a40a94a925a227f08da1). No provider API/count endpoint, account, local router, SDK, credential or paid operation was used.

## Verified applicable published facts

D094/D137's KimiK3/Fireworks selection and requested `medium` remain the recorded authority; PR238 has independently withdrawn the old Haiku/Sonnet mix's Libration-budget applicability. This check does not select a new model, mode or deployment.

The [serverless pricing table](https://docs.fireworks.ai/serverless/pricing), inspected lines143–169, defines USD per million tokens in input/cached-input/output order:

| K3 service | Standard | Priority |
|---|---|---|
| Base |3 /0.30 /15 |3.75 /0.375 /18.75 |
| Fast |4.50 /0.45 /22.50 |Not listed |
| US |4.50 /0.45 /22.50 |5.625 /0.5625 /28.125 |

Independent transcription and arithmetic agree. A hypothetical US Standard token subtotal is `(4.50*U +0.45*C +22.50*O)/1000000`, provided U,C,O are the service's compatible billed categories. The US rate is1.5 times base; Priority is1.25 times the respective Standard. These ratios are calculations, not measured charges.

The [US-only documentation](https://docs.fireworks.ai/serverless/us-only-serverless), lines145–184, identifies the exact US K3 service and explicitly dates a1.5-times premium to September1,2026. It says the US K3 listed price already includes that premium. The [model catalog](https://fireworks.ai/models/fireworks/kimi-k3):16 still says10percent. The later dated service clause and matching pricing table support using the listed US rate for a conditional prospective estimate. Do not apply the premium twice. This conflict does not prove the configured service or account's charge.

The [chat-completion reference](https://docs.fireworks.ai/api-reference/post-chatcompletions), lines1839–1861, maps requested K3 `medium` to effective High and omission to Max. The ratified requested value is not changed by this documentation. Lines1568–1598 describe completion multiplicity and service tier;1610–1621 and1780–1793 describe completion caps and default context behavior. A request description must bind these explicitly where relevant. Schema example usage fields at681–694 do not alone settle complete billing inclusion or interruption liability.

The [text-model guide](https://docs.fireworks.ai/guides/querying-text-models), lines512–524, describes the completion cap and length termination;725–731 relates pricing to prompt/completion usage. Neither statement measures this platform's full workload. Tool search for more explicit reasoning billing/rounding statements returned no results; that limited search is not proof that no such documentation exists.

## Admission limit

This accepts the independently checked rate transcription and the stated documentary distinctions. It supplies no actual service/configuration/served revision, complete K3 billable-reasoning relationship, pinned complete request count, effective retries, fee/rounding contract, fresh allocation or observed usage. Do not turn the formula into a numerical pass reservation, measured expectation or Q22 answer before those inputs are established.

Workload preparation can continue independently of the synthetic concurrent-ledger instrument under PR235. Factual unknowns remain root-owned evidence work. No fresh founder model-choice question or paid-run permission follows.
