# Independent public cost-fact and bound review

**Verdict:** D’s consequential public model, price, thinking-cap and cache-accounting facts are supported. Additional official context-limit wording supports a **conservative conditional standard-token ceiling without an exact local tokenizer**.

For one pass with at most **two Haiku and five Sonnet attempts**, a transmitted output cap of **2048**, standard first-party global pricing and any documented cache mix:

- **Simple conservative ceiling: USD 20.922880**
- **Tighter joint-context ceiling: USD 20.873728**

These are newly calculated public token-price bounds requiring root/different checking. **They are not measured expectation, actual liability, monthly allocation or permission to fire.**

## Independence and evidence

I authored neither D’s report nor the proposed fixture. Requested GPT-6.1 Sol High; served-model/effort telemetry were not exposed. This was T0/off-cliff, report-only.

The complete brief matched **4333 bytes**, SHA256 `ec01c7c3f43ae2fd068794d89576520270e14fef536b56579812d992a1dcd260`. D’s complete report matched **14969 bytes**, SHA256 `a21a14a12d8ee2a0a0043f9bab36d13d304b1509b545734b7ec6d85e0175cd9e`.

Exact main remained `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. `ARCHITECTURE.md:267–270` and `GROUNDWORK.md:175` independently confirm the selected workhorse allocation. No escalation is included in this workload.

## 1. Consequential factual verdicts

| Claim | Independent result |
|---|---|
| Published Haiku pin | `claude-haiku-4-5-20251001` is the snapshot; `claude-haiku-4-5` is its convenience alias. [Haiku overview](https://platform.claude.com/docs/en/models/haiku-4-5/overview) |
| Published Sonnet pin | `claude-sonnet-5` is a fixed dateless snapshot under the documented versioning rule. It does not require an invented dated suffix. Fixed identity does not freeze surrounding serving infrastructure. [Model IDs and versioning](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions) |
| Selected versus configured versus served | Canonical family selection and published IDs are established. Actual request mapping, endpoint, SDK, parameters and served identity remain unverified. |
| Published context/output capabilities | Haiku: **200K context, 64K output**. Sonnet: **1M context, 128K output**. These do not prove the proposed 2048 request setting. [Haiku overview](https://platform.claude.com/docs/en/models/haiku-4-5/overview), [Sonnet overview](https://platform.claude.com/docs/en/models/sonnet-5/overview) |
| Thinking cap | `max_tokens` strictly includes current-turn thinking and response generation. Thinking is billed as output; omitted or summarized display does not reduce the underlying thinking charge. Effort is soft guidance. [Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking) |
| Structured-format overhead | The format feature injects a billed system instruction. Thus counting only the visible system/user text is insufficient. Both selected families support structured outputs on the Claude API. [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) |
| Counting endpoint | Its documented count is an estimate with no inspected numerical error bound. System-optimization additions described there are unbilled; this does not erase separately documented billed format instructions. No endpoint was invoked. [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) |
| SDK retries | Eligible errors are retried twice by default, including timeouts. `max_retries` can disable that behavior; actual configuration is unproved. One application call is not one wire attempt. [Python SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python) |

Current standard public rates are **USD per million tokens**:

| Family | Uncached input | 5-minute write | 1-hour write | Cache read | Output |
|---|---:|---:|---:|---:|---:|
| Haiku 4.5 | 1 | 1.25 | 2 | 0.10 | 5 |
| Sonnet 5 | 2 | 2.50 | 4 | 0.20 | 10 |

Sonnet’s full context uses standard rates. First-party US-only inference adds **1.1× to Sonnet’s token categories**; Haiku predates that parameter’s supported generation. Partner-operated platforms have separate applicability. [Official pricing](https://platform.claude.com/docs/en/about-claude/pricing)

The cache categories are disjoint:

\[
I=U+W_5+W_{60}+R
\]

Here \(U\) is `input_tokens`, \(W_5+W_{60}\) is cache creation, and \(R\) is cache read. Do not charge cache creation’s aggregate again after charging its TTL components. Cache eligibility does not establish a hit. [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)

## 2. Why an input ceiling is supported

The finding rests on explicit service behavior, rather than the catalog’s capability number alone:

- The context documentation says all three input usage categories count toward the window.
- Input alone above the window produces a 400 rejection.
- Generation stops upon reaching the window, even when input plus requested `max_tokens` exceeds it. [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)
- The format instruction is an additional system prompt received by Claude and billed as input. [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)

**Inference from these statements:** for an accepted ordinary request governed by those semantics, all billed input—including format overhead—fits within the applicable context ceiling. Cache partitioning changes its price, not its context occupancy. A tokenizer is therefore unnecessary for this deliberately broad upper bound.

This does **not** establish a universal maximum for arbitrary rejected requests, undocumented failure charges, additional attempts or account-level fees.

## 3. Exact token arithmetic

For each attempt, at the published standard global rates:

\[
C_H=\frac{U_H+\tfrac54W_{5,H}+2W_{60,H}
+\tfrac1{10}R_H+5O_H}{10^6}
\]

\[
C_S=\frac{2U_S+\tfrac52W_{5,S}+4W_{60,S}
+\tfrac15R_S+10O_S}{10^6}
\]

The largest documented input-category coefficient is **2 for Haiku** and **4 for Sonnet**, corresponding to one-hour cache creation. Therefore:

\[
C_H\le\frac{2I_H+5O_H}{10^6},\qquad
C_S\le\frac{4I_S+10O_S}{10^6}.
\]

### Simple conservative bound

Use \(I_H\le200000\), \(I_S\le1000000\), and conditional \(O\le2048\):

\[
B=
\frac{2(2\cdot200000+5\cdot2048)
+5(4\cdot1000000+10\cdot2048)}{10^6}
=\boxed{\$20.922880}.
\]

This independently maximizes input and output and consequently overbounds their joint context occupancy.

### Tighter joint-context bound

For actual input/output, \(I+O\le C\). Since output costs more than the maximum input coefficient:

\[
aI+bO\le aC+(b-a)\cdot2048.
\]

Hence:

\[
B_{\rm joint}=
\frac{2(2\cdot200000+3\cdot2048)
+5(4\cdot1000000+6\cdot2048)}{10^6}
=\boxed{\$20.873728}.
\]

This does **not** assume that admitted input must be at most \(C-2048\). It optimizes actual output, which may stop early at the window.

### One- and two-pass results

| Conditional standard-token scope | One pass | Two passes |
|---|---:|---:|
| Global, any documented cache mix—simple bound | $20.922880 | $41.845760 |
| Global, any documented cache mix—joint bound | $20.873728 | $41.747456 |
| Sonnet US-only, Haiku standard—simple bound | $22.933120 | $45.866240 |
| Sonnet US-only, Haiku standard—joint bound | $22.879872 | $45.759744 |
| Global, **proved uncached input only**—simple bound | $10.522880 | $21.045760 |
| Global, **proved uncached input only**—joint bound | $10.498304 | $20.996608 |
| Sonnet US-only, **proved uncached input only**—simple bound | $11.533120 | $23.066240 |
| Sonnet US-only, **proved uncached input only**—joint bound | $11.506496 | $23.012992 |

The lower uncached rows require evidence of their narrower category scope. They cannot substitute for the any-cache rows merely because caching behavior is unknown.

**Supported output-only subtotal:**

\[
\frac{(2\cdot5+5\cdot10)\cdot2048}{10^6}
=\boxed{\$0.122880\text{ per pass}}
\]

Two passes: **$0.245760**. With Sonnet US-only pricing: **$0.133120 per pass**, **$0.266240 for two**.

These calculations used exact rational arithmetic. For example:

- Simple any-cache global: \(65384/3125\) USD.
- Joint any-cache global: \(326152/15625\) USD.
- Joint Sonnet-US any-cache: \(357498/15625\) USD.

They contain no invented safety multiplier.

## 4. Controlling conditions and remaining limits

Every numerical row above requires:

1. The selected Haiku/Sonnet snapshots and applicable first-party service semantics.
2. At most two Haiku and five Sonnet **wire attempts per pass**.
3. An actual transmitted `max_tokens=2048`, covering thinking and response generation.
4. No extra models, fallback, retry, tool loop, prewarming, server compaction or separate billable request.
5. Accepted-request input and output governed by the documented context accounting.
6. The stated standard rates and geography, with disjoint cache accounting.

None of those operational bindings was witnessed here. Seven opportunities remain seven opportunities; actual dispatch may be fewer, and unenforced retry/fallback behavior may create more attempts.

**Failure billing needs its own qualification.** Official documentation now explicitly describes billed pre-output refusals for certain categories, billed mid-stream input/output, and separately billed fallback attempts. Thus “no visible answer” cannot mean “no charge.” This strengthens D’s failure warning without proving a universal cancellation settlement rule. [Refusals and fallback](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback)

Streaming usage updates are cumulative. Summing each update duplicates usage. A stream can report an error after starting; incomplete local observation does not resolve final liability. [Streaming messages](https://platform.claude.com/docs/en/build-with-claude/streaming)

No reviewed documentation supplied a universal all-in bound covering billing minima, rounding, tax, currency conversion, account-specific terms, arbitrary rejected-request charging and cancelled-attempt settlement. These remain **unknown**, rather than zero. Absence of tools must be established before excluding tool fees.

Consequently:

- **Conditional public token-price ceiling:** supported.
- **Actual command token ceiling:** unverified until request/attempt enforcement is bound.
- **All-in liability and available monthly allocation:** unverified.
- **Measured expectation:** unavailable from these maxima.
- **Full graded-fire cost / Q22:** unmeasured.
- **First-fire readiness:** unready.

The broader ceiling can remove exact local tokenization as a prerequisite for this narrow *upper-bound calculation*. It does not remove fixture/release admission, actual request binding, process-resource controls, defensible expectation, fresh allocation or R143 firing authority.

## 5. Smallest complete corrections and next work

1. **Append the supported context-based bound to D’s report.** Preserve its historical absence of a calculation. Replace blanket “numerical exposure UNKNOWN” downstream with the separate conditional/operational/all-in verdicts above.
2. **Add pre-output refusal charging to the failure qualification.** Do not infer that rejection, cancellation or absent output is free.
3. **Obtain a small safe owner attestation** binding exact service/IDs, transmitted cap, cache/geography mode, SDK and disabled extra-attempt mechanisms. No held-router or configuration dump is needed.
4. **Have root or a different checker verify this new arithmetic**, then decide whether the broad ceiling is useful or whether tighter factual prompt bounds are needed.
5. **Keep expectation and allocation work separate.** Compatible existing observations or their honest absence, fresh reconciled custody/allotment and the concrete command remain owed. These price calculations enact no R209 setting.

## Completion record

Only named local reports, exact admitted main source spans, safe stdlib arithmetic and passive official documentation were read. No provider API/count endpoint, inference, paid call, tokenizer, product import/test/runtime, database, account/private/held source, write or question dispatch occurred. No actual guard refusal occurred.

One documentation retrieval displayed an unnecessary public vendor contact line at the thinking page’s line 234. It was not used or repeated; this was a display-minimization deviation, not private-source access.

Q31/Q32 remain unanswered. This completes the finite independent review; **new arithmetic awaits root/different checking, and Q22 and paid fire remain unready.**