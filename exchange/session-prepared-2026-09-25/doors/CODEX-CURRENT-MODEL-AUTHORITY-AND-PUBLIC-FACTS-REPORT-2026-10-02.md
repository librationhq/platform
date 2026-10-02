# PR238 authority and applicable public facts — independent door

**PR238 is supported.** D094 selects Kimi K3 through Fireworks and withdraws the earlier Anthropic-first framing; D137 ratifies the request value `reasoning_effort: "medium"`. The preserved Haiku/Sonnet arithmetic cannot support Libration’s selected budget.

Two qualifications matter for the next cost package:

1. Current Fireworks documentation maps K3’s requested `medium` to effective **High** reasoning.
2. The dated US-only documentation and pricing table establish a **1.5× US premium**, despite the catalog’s conflicting 10% statement.

This is an authority and public-facts review. It establishes neither actual configuration nor measured cost.

## 1. Scope and independence

T0/off cliff, read-only, report-only. Requested GPT-6.1 Sol High; actual served model and effort telemetry were not exposed. I authored neither PR238 nor its cited authority records. I authored the earlier independent Anthropic cost-bound report, whose applicability I correct below.

I read the complete 3916-byte brief and independently checked the admitted public D094/correction/D137 spans before collecting Fireworks facts. No files were written; no provider API, count endpoint, SDK, runtime, account, private source, held router or SQL source was accessed. No guard refusal occurred.

Public research collection interval: **2026-10-02 00:09:32–00:14:39 UTC**. Incidental search results were not treated as authority or followed into private sources.

## 2. PR238: controlling evidence and verdict

| Exact public evidence | Independent judgment |
|---|---|
| Main `fix_plan.md:6727–6751`, D094, dated 2026-08-20 | Explicit Kimi K3/Fireworks selection; Anthropic-first identified as the hand’s framing; Anthropic key request withdrawn. This supersedes the older mix as the applicable selection. |
| Main `fix_plan.md:6760–6790`, dated correction | The earlier wire-truth claim was overstated. Later requested/served evidence and its handling must retain the correction; a recorded mismatch is not automatically a refusal. |
| Main `fix_plan.md:20253–20288`, D137, dated 2026-08-26 | K3 council and historical measurements; `medium` ratified at 20277–20280. Historical measurement or rerun permission does not establish current cost or present fire authority. |
| Current `PRESUMED_RULINGS.md:2286–2295`, PR238 whole | Correctly withdraws the old reports’ Libration applicability, preserves their narrower hypothetical facts, and leaves configuration, served identity and account facts unknown. |

**No new founder model choice is needed.** A one-model-per-pass worker is not, by that fact alone, violating an applicable Haiku/Sonnet step allocation. The obsolete mix must not generate a migration assignment or repeat vote.

The historical D094 price seed and case totals remain dated evidence. They do not establish today’s US service rate, workload expectation or reservation.

## 3. Applicable official service facts

### Identity, service and geography

| Field | Verified public fact | Limit |
|---|---|---|
| Base K3 ID | `accounts/fireworks/models/kimi-k3` | Catalog identity; not observed configured or served identity. |
| US-only K3 ID | `accounts/fireworks/routers/kimi-k3-us` | Published US service identifier; no local router source was read. |
| US request interface | Public documentation specifies host `https://us.api.fireworks.ai` and chat-completion path `/inference/v1/chat/completions`. | Documentary interface only; never called. |
| Version stability | Catalog identifies Moonshot K3, weights released July 27, 2026, and recommends on-demand deployments for long-term version stability. | The serverless ID does not establish an immutable serving revision. |
| Service distinction | K3 is cataloged for serverless and on-demand deployment. | Neither service was proved to be Libration’s effective configuration. |

Sources: [K3 catalog](https://fireworks.ai/models/fireworks/kimi-k3), [US-only service documentation](https://docs.fireworks.ai/serverless/us-only-serverless).

The published service exists as an exact K3 match. I make no global availability claim and no account-specific availability claim.

### Current published inference rates

USD per **1,000,000 tokens**, ordered uncached input / cached input / output:

| Published service | Standard | Priority |
|---|---:|---:|
| Kimi K3 base | $3 / $0.30 / $15 | $3.75 / $0.375 / $18.75 |
| Kimi K3 Fast | $4.50 / $0.45 / $22.50 | Not listed |
| Kimi K3 US | **$4.50 / $0.45 / $22.50** | **$5.625 / $0.5625 / $28.125** |

These are the current [serverless pricing table](https://docs.fireworks.ai/serverless/pricing) entries. They are conditional rates, not an observed bill.

**Price conflict resolved:** the catalog says US-only costs 10% more. The dedicated US documentation explicitly dates the 1.5× premium to **September 1, 2026**, and the current table reproduces it. Use the dated US rate for a prospective US-serverless estimate, subject to independently confirming the service binding. Do not apply another US surcharge to rates that already include it. [US pricing clause](https://docs.fireworks.ai/serverless/us-only-serverless).

Standard is the documented default; Priority uses `service_tier: "priority"`; Fast changes the model ID. None was observed here. [Serverless modes](https://docs.fireworks.ai/serverless/serverless-modes).

Dedicated inference is priced by GPU time, with a separately stated region restriction premium. Its deployment size, duration and applicable charges cannot be inferred from serverless token prices. Training prices and training context limits are separate products. [General pricing](https://fireworks.ai/pricing).

## 4. Request, counting and output limitations

| Subject | Supported fact and required qualification |
|---|---|
| Reasoning request | The K3-specific API clause promotes `medium` to High; omitted effort defaults to Max. Record requested value and documented effective tier separately. This does not authorize changing the ratified request. |
| Hard reasoning budget | Named effort is not a demonstrated fixed token allotment. The generic integer extension must not be silently substituted for the ratified K3 string request. |
| Context and output | K3’s catalog FAQ states 1,048,576-token context and default `max_tokens=2048`. Excess prompt-plus-cap lowers the output cap under the documented default behavior. These are service limits, not fixture token counts. |
| Structured output | The API documents JSON and JSON-schema response formats. JSON instructions are still required; length termination can leave invalid JSON. No application schema, validator or successful K3 execution was accepted here. |
| Usage | Documentation exposes prompt/completion/total counts and reasoning/cache detail fields. A schema example does not independently prove their billing inclusion relationship in every response path. |
| Truncation | An output cap or prompt truncation can alter the result. Acceptance must retain length/error outcomes; it cannot treat a cap as evidence that the full task succeeded. |

Sources: [Chat-completion reference](https://docs.fireworks.ai/api-reference/post-chatcompletions), [K3 catalog](https://fireworks.ai/models/fireworks/kimi-k3).

Formatting overhead cannot be estimated from the fixture’s UTF-8 byte count. Fireworks normally applies a chat template; tools are part of the prompt. Exact billable input includes the service’s resulting representation, not just the literal report. [Text-model guide](https://docs.fireworks.ai/guides/querying-text-models), [Prompt caching](https://docs.fireworks.ai/guides/prompt-caching).

The reasoning guide exposes reasoning separately from final content and explains history preservation. Therefore answer-text length alone is inadequate cost evidence. K3’s exact history behavior must remain explicit rather than borrowed from another Kimi generation. [Reasoning guide](https://docs.fireworks.ai/guides/reasoning).

The reliability guide distinguishes raw HTTP from SDK retry examples and explains that server-observed analytics can omit pre-connection failures. It does not prove this application uses an SDK, a specific retry count or zero liability after an interrupted accepted request. [Reliability guide](https://docs.fireworks.ai/guides/reliability).

### Supported numerical component

For US Standard, if **U, C and O** denote the service’s billable uncached input, cached input and output categories:

\[
\text{published token subtotal}=(4.50U+0.45C+22.50O)/1{,}000{,}000.
\]

For US Priority, replace the coefficients with **5.625, 0.5625 and 28.125**. These equations derive from the published rates above; root should independently check the new transcription and arithmetic.

**No numerical pass ceiling is accepted in this report.** The context/cap documentation establishes a prospective model-token constraint. It does not establish the exact workload’s attempt count, complete billable reasoning/formatting relation, selected service, or all-in liability. I did not substitute seven calls, a retry allowance or an unverified 2048-total-billable-output assumption.

This bounded gap does not erase the public rates. It prevents a token subtotal from becoming a false rehearsal reservation, measured expectation or Q22 answer.

## 5. Append-only corrections to prior reports

| Prior claim or evidence | Disposition |
|---|---|
| Old ARCHITECTURE/D004/D015 mix treated as current selection | **Withdrawn.** Later D094/D137 governs. My earlier applicability conclusion was wrong. |
| 15985-byte dispatch and 14969-byte official-facts reports as current Libration cost basis | **Withdrawn applicability.** Supported Anthropic public facts survive as hypothetical background. |
| My 12805-byte Haiku/Sonnet cost-bound report | Preserve its reproduced arithmetic and explicit assumptions; **withdraw every Libration reservation/Q22 applicability claim**. |
| One model bound per pass | Preserve the narrow source observation from the prior review. It does not itself establish a current allocation violation, effective configuration or served identity. |
| Prompt-length defect | Preserve the prior bounded source finding and ordinary repair debt. This review neither fixes it nor substitutes character/byte length for token count. |
| Raw provider seams | Preserve their prior source scope. A raw Anthropic transport is not the published Python SDK; SDK retry or formatting behavior requires an actual mechanism before attribution. |
| Historical price seed or past measurements | Preserve as dated evidence; do not promote them to current US rates or expected first-fire cost. |

## 6. Smallest remaining work

These are finite ordinary evidence duties under root’s existing cost preparation, not new founder model questions:

1. **Bind the prospective request:** permitted public representation of selected K3 ID, service, endpoint geography, tier, requested `medium`, output cap, schema, history and truncation behavior. Keep effective configuration and served evidence explicitly unobserved until lawfully witnessed.
2. **Complete billable semantics:** establish which reasoning and format tokens enter the billed categories and the enforced total-output limit. Do not infer this from illustrative usage fields.
3. **Bound all attempts:** initial attempts, retries, follow-ups and interrupted accepted requests. Application mechanisms must support the count.
4. **Calculate the workload:** use the admitted fictional inputs and full request representation; distinguish token subtotal, uncertainty, expected usage, measurement and all-in liability.
5. **Different checker:** root or another checker must verify these newly collected public facts and any resulting arithmetic before using them in the cost package.

No held source needs recovery to preserve these unknowns. No provider activation, account consent or paid execution follows from D094/D137 or this review.

## 7. Source identity and handback

- Brief: **3916 bytes**, SHA256 `e5b9ad010157795a0c87342de3a8a0dc879671778028357b675eaad30895d54d`.
- Verified `origin/main`: **`f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`**.
- Main `fix_plan.md`: **1532809 bytes**, SHA256 `711a0a2ff12e4e698c2e266274e2f971efa677edb8228d4530833ea438f10b15`; only the admitted spans displayed.
- Final current `PRESUMED_RULINGS.md` snapshot: **652965 bytes**, SHA256 `e957bb8197beed8dd00ea2a7918d9c5a7da482f2411926b6fa83bacc65072b4c`; PR238 whole checked at 2286–2295.

**Final disposition:** PR238 accepted as the authority/applicability correction. New Fireworks facts supplied for independent verification. Actual configuration, cost and product acceptance remain unproved. All presented policy questions are answered; **Q22 remains unasked and full-cost gated**. Stop for root preservation.