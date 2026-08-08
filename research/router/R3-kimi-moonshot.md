# R3 REPORT — Kimi K3 / Moonshot ecosystem (verified 2026-08-08)

*Fleet: R3 of 3 (opus/general-purpose, web-research only, no provider calls).
Preserved verbatim for the router-arc synthesis. Facts marked verified vs
unverified by the agent; all sources accessed 2026-08-08.*

## HEADLINES (synthesis-relevant)

1. **Kimi K3 EXISTS.** API 2026-07-16; open weights 2026-07-27. `kimi-k3`,
   2.8T MoE / 104B active, 1M context, text+image+video in, thinking ALWAYS
   ON (`reasoning_effort` low|high|max, default max). Bespoke "Kimi K3
   License" — effectively permissive at our scale ($20M/100M-MAU thresholds).
2. **The capability caveat that matters most:** AA-Omniscience hallucination
   rate **51% (K3) vs 39% (K2.6)** — K3 bluffs rather than abstains. For an
   incident-extraction pipeline that is the WRONG failure mode. And for our
   workload (8 structured-JSON steps), Moonshot's own docs rank
   **`kimi-k2.7-code` ABOVE k3 for schema adherence at ~1/4 the price**
   ($0.95/$4.00 vs $3.00/$15.00 per MTok). K3 is the flagship; it may not be
   our model — the router makes that an A/B, not an argument.
3. **Data governance (decisive facts, founder's ruling):** first-party
   Moonshot (`api.moonshot.ai`) TRAINS ON INPUTS BY DEFAULT (ToS §4, no
   self-serve opt-out; enterprise terms not public); Singapore entity, PRC
   parent (Beijing Moonshot, Alibaba-backed, unwinding offshore structure
   for an HK IPO); NO SOC2/ISO claims found, no trust center; ToS §3.4(5)
   bans "infer[ring] an individual's emotions in … educational settings,
   except when necessary for … safety reasons" — NAMES OUR DOMAIN, safety
   carve-out arguable; US overhang: BIS investigation open, OSTP accused
   Moonshot of distilling Anthropic's Fable for K3, Treasury threatened
   sanctions — nothing enacted; DeepSeek precedent: banned at named US
   universities + 3 states' device policies. A campus buyer WILL ask "is
   this a Chinese model?" — the honest answer is yes regardless of host.
4. **The path a campus can sign off:** K3 is open-weights → US hosts run it.
   **Fireworks `accounts/fireworks/routers/kimi-k3-us`**: US-only, Zero
   Data Retention default, SOC 2 Type II + ISO 27001/27701/42001 + HIPAA,
   150 tok/s vs first-party's 38.9, TTFT 1.17s vs 3.13s, at +10% price
   ($3.30/$0.33/$16.50). Caveat: `json_schema` strict for K3 on Fireworks
   is UNVERIFIED (their doc's examples name kimi-k2p5).
5. **Self-hosting closed:** 1.56TB weights, ~1.68TB VRAM, 8× GB300-class.
6. **Fallback reality:** the K2 I knew is DISCONTINUED (2026-05-25). Live:
   kimi-k3 · kimi-k2.7-code(+highspeed) · kimi-k2.6 · sunsetting k2.5/v1.
   Honest fallback `kimi-k2.6`; best-for-schema `kimi-k2.7-code`.

## FIRST-PARTY API FACTS (verified)

- Base: `https://api.moonshot.ai/v1` (intl) / `api.moonshot.cn` (separate
  mainland account). Docs moved: platform.moonshot.ai → platform.kimi.ai.
- `POST /v1/chat/completions`, Bearer auth. OpenAI-compat is PARTIAL and
  enumerated (chat/completions + files only). temperature ∈ [0,1];
  `functions` unsupported (`tools` only).
- **k3 LOCKED params (must OMIT):** temperature/top_p/n/presence/frequency.
  `max_completion_tokens` (not max_tokens), default 131072 — a TPM footgun
  (semi-verified: limits may count max_completion_tokens, not actual).
- Structured output: `response_format json_schema` + `strict:true`
  ("Moonshot Flavored JSON Schema", root MUST be object). Adherence rank:
  k2.7-code > k3 > k2.6. Truncation → `finish_reason:"length"` = broken
  JSON (treat as HARD error).
- Multi-turn trap: must echo back full assistant message INCLUDING
  `reasoning_content` (n/a if our 8 steps stay single-turn).
- Rate limits tier by cumulative lifetime top-up ($1→3RPM … $3000→10k RPM),
  PER USER not per key. 504 at 900s non-streaming; streaming is the
  documented remedy.
- Errors: full taxonomy incl. 400 content_filter, 429
  engine_overloaded (honors Retry-After), 499 client_closed_request.

## PRICING (USD/MTok, verified except where derived)

| Route | in-miss | in-hit | out |
|---|---|---|---|
| Moonshot kimi-k3 | 3.00 | 0.30 | 15.00 |
| Fireworks k3 std | 3.00 | 0.30 | 15.00 |
| **Fireworks k3-us (ZDR/US)** | **3.30** | **0.33** | **16.50** |
| Fireworks k3-fast | 4.50 | 0.45 | 22.50 |
| OpenRouter moonshotai/kimi-k3 | 2.50 | n/p | 14.00 |
| Moonshot kimi-k2.6 | 0.95 | 0.16 | 4.00 |
| Moonshot kimi-k2.7-code (derived) | ~0.95 | ~0.19 | ~4.00 |

Seed spend-breaker rates **PER ROUTE, not per model**. Budget output as
reasoning+answer (K3 always thinks; reasoning bills as completion).

## THE OPENAI_COMPAT ADAPTER SPEC (for our client.py Adapter seam)

Wire shape: anonymous `data: {chat.completion.chunk}` lines; served
`model` on EVERY chunk; usage at END; terminal = literal `data: [DONE]`.

- **is_progress:** delta.content non-empty OR **delta.reasoning_content
  non-empty (MANDATORY — K3's thinking phase is otherwise silence; a
  content-only watchdog kills healthy calls)** OR tool_calls fragments.
  The opening `{role:assistant, content:""}` handshake resets the watchdog
  but is NOT progress.
- **is_terminal:** `[DONE]` (authoritative — Moonshot's own doc: never use
  finish_reason to detect end); EOF without [DONE] = truncation error.
  Do NOT tear down on finish_reason — usage + [DONE] arrive after it.
- **error_of:** top-level `error` object on any frame (mid-stream shape
  undocumented — check anyway); `finish_reason=content_filter` = policy
  refusal (never a completion); `finish_reason=length` = HARD error for
  structured JSON.
- **Usage (spend-breaker input):** always send
  `stream_options:{include_usage:true}`; read top-level `usage` on ANY
  frame, FALLBACK `choices[0].usage` (Moonshot legacy, still emitted —
  the #1 reported wild bug is `chunk.usage is None` → silent zero cost).
  Usage chunk may carry POPULATED choices (Moonshot) — don't gate on
  empty-choices. Fields: prompt_tokens, completion_tokens, total_tokens,
  **cached_tokens** (10× cheaper input — price with it). If stream dies
  pre-usage: record usage_unknown + charge conservative ceiling, NEVER
  zero (zero-on-failure = spend breaker fails open).
- **Served model:** top-level `model` field, every chunk (the
  message_start.message.model analogue) — Q-40's echo. On third-party
  routers served may differ from requested — record what the wire says.
- **Request rules (k3):** omit locked sampling params; explicit low
  `max_completion_tokens`; `reasoning_effort` explicit ("low" = cost/
  latency lever); tools not functions; json_schema root = object.

## UNVERIFIED / GAPS (carry into any build)

Moonshot SSE heartbeats (undocumented); separate empty-choices usage
chunk; mid-stream error shape; streamed tool_calls delta shape; Fireworks
json_schema-for-K3; Fireworks/Together exact SSE conformance for K3;
Moonshot SOC2 (no claim found); Moonshot enterprise/ZDR terms (pathway
exists, terms not public); k2.7-code sync pricing (derived); the
TPM-counts-max_completion_tokens rule (third-party reports); AA index
57/#3 (dated) vs 60/#1 (live page) unreconciled.

## RISKS NAMED

1. K3 hallucination regression (51%) — wrong failure mode for us; mitigate
   with abstention-expressible schemas + our validator; consider k2.7-code.
2. Sanctions/Entity-List overhang — router = the hedge; US-hosted weights
   = the survivable path.
3. Campus procurement: "is this a Chinese model?" → yes; DeepSeek bans are
   precedent. Go-to-market fact.
4. ToS §3.4(5) names our domain (first-party API only; weights license has
   no AUP — counsel must read).
5. Training-on-inputs default at first-party — real person-data must NEVER
   touch api.moonshot.ai without a written agreement.
6. Latency/cost: 8 steps × always-thinking × 38.9 tok/s first-party;
   Fireworks + reasoning_effort=low fixes latency; model choice fixes cost.
7. Structured-output NOT portable across hosts (SiliconFlow: no K3 schema;
   Fireworks: unverified) — the router must record host + SO-mode per call.
8. Vendor benchmarks are marketing (harness mixing; 3.3pt vendor/indep gap;
   zero published hallucination metric) — use Artificial Analysis.
9. max_completion_tokens default 131072 TPM footgun — set explicitly.
10. The chunk.usage-is-None trap — highest-probability silent bug.

## HOW WE'D WIRE KIMI FIRST

One OPENAI_COMPAT adapter serves all paths; only base_url/model/key differ.
- **Path A (fixtures/synthetic only):** api.moonshot.ai/v1, kimi-k3,
  stream + include_usage + reasoning_effort=low + explicit
  max_completion_tokens + strict json_schema (object root).
- **Path B (anything real — the campus-signable path):** Fireworks
  `accounts/fireworks/routers/kimi-k3-us` (ZDR, US-only, SOC2/ISO/HIPAA,
  ~4× faster, +10%). Verify json_schema-for-K3 before committing.
- **Path C (self-host): closed** (1.56TB / ~1.68TB VRAM / 8× GB300).

*(Full source list with URLs in the agent transcript; all accessed
2026-08-08: platform.kimi.ai docs (api/chat, streaming, K3 quickstart,
models, pricing k3/k2.6/batch/limits, errors, response_format, json mode,
migration, troubleshooting, ToS, privacy), HF moonshotai/Kimi-K3 + LICENSE,
Artificial Analysis (K3 article + providers), Fireworks (blog, model page,
data security, structured responses), Together privacy, OpenRouter k3,
Moonshot forum compat thread, openclaw #3213, TechCrunch sanctions story,
Wikipedia Moonshot AI, Unite.AI license story, Tom's Hardware ban push,
SCMP structure unwind, SiliconFlow K3, Northflank self-hosting.)*
