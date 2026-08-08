# R2 REPORT — Integration-pattern analysis vs the nine door-confirmed laws
*(verified 2026-08-08; fleet R2 of 3, opus/general-purpose; repo read-only +
web. Preserved for the router-arc synthesis; full source list at end.)*

## 0 · THE REFRAMING FINDING

**Our transport is ALREADY provider-agnostic, by construction and on
purpose.** client.py:50-54: stream_call is pure transport (host/headers/
body/adapter are arguments); the Adapter seam (client.py:387-389) exists
BECAUSE a door proved asserting OpenAI's `[DONE]` inside an Anthropic
stream discarded every successful stream. The router's hard half is DONE.
Missing: a registry, ONE new adapter (OPENAI_COMPAT), and three
generalizations (spend, health, served-model). Also: `call(step, prompt,
on_progress)` already carries `step` → a per-step router is a closure over
the existing seam; run_pipeline needs ZERO signature changes; replay.py
sits on the same seam (one gap, §7.6).

## 1 · LAW-BY-LAW SURVIVAL (A=library transport · B=formatter over our
socket · C=pure in-house · D=hybrid)

| # | Law | A | B | C | D |
|---|---|---|---|---|---|
| 1 | first-progress on first REAL frame | ❌ | ✅ | ✅ | ✅ |
| 2 | hard abort unblocks parked worker | ❌ | ✅ | ✅ | ✅ |
| 3 | frame/stream byte caps | ❌ | ✅ | ✅ | ✅ |
| 4 | abstentions never fabrications | ⚠→❌ | ✅ | ✅ | ✅ |
| 5 | exact usage into ai_runs | ❌ | ✅ | ✅ | ✅ |
| 6 | served model truthfully (Q-40) | ❌/✅ | ✅ | ✅ | ✅ |
| 7 | per-provider durable health | ⚠ | ∅ | ∅ | ∅ |
| 8 | key never constructible/logged | ⚠ | ⚠ | ✅ | ✅ |
| 9 | member content: no third-party transit | ⚠ | ⚠ | ✅ | ✅ |

**A breaks 5 laws SILENTLY** — the exact failure class client.py is a
562-line monument against. Evidence (all sourced, dated 2026-08-08):
- LiteLLM stream_timeout NOT enforced on first chunk (#19909: 2s budget →
  fired ~34s; 20s → ~195s). Timeout silently ignored for some providers
  (#23375, closed not-planned; 600s cached-client fallback).
- No sync abort at all (aclose async-only; no close/no __del__; #30244:
  upstream connections held after disconnect, GPU slots pinned; the fix
  was proxy-side — SDK callers still own abandonment). requests#5372 /
  httpx#2550: close() from another thread BLOCKS until server sends data.
- Byte caps: none anywhere (our measured harms: 20.9MB→4063.8MB RSS in
  4.2s on one unterminated line).
- **Usage: LiteLLM silently substitutes a tiktoken ESTIMATE into
  response.usage with NO estimated-flag** (#26193 open; disable → 0 not
  unknown). AND for Moonshot it never even requests usage (include_usage
  auto-injected only for api.openai.com; MoonshotChatConfig doesn't
  override) → every Kimi call would seal a fabricated count into the
  IMMUTABLE spend ledger. Pydantic-AI: include_usage unconditional
  (right) but all-zero RequestUsage when absent (silent free lunch).
- LiteLLM streaming discards Anthropic's message_start model echo (Q-40
  unimplementable); truncated streams logged as SUCCESS (#29602 open;
  reporter: 11,500 real timeouts vs 1,300 recorded).
- Price basis auto-fetched from a third-party main branch w/ documented
  silent-stale-fallback incident (2026-01-27) — antithesis of ratified_by.
- Supply chain: **GHSA-5mg7-485q-xm76 (2026-03-25, CRITICAL): litellm
  1.82.7/1.82.8 shipped on PyPI with credential-harvesting malware**; 12
  proxy-side GHSAs in 2026; 48-package dep tree; weekly minors; no
  internals-stability policy. LiteLLM has NO native kimi-k3 yet (#33921).
- Pydantic-AI: honourable exception on served-model (its anthropic.py:1341
  + openai.py:1313 per-chunk re-check is THE reference to copy) and
  include_usage; but async-only cancel two layers above the socket, and
  adopting it = rewriting the pipeline's thread model to asyncio.

**B rejected:** preserves all 9 but borrows ~15 lines of request-shaping
via undocumented internals + a BETA return_raw_request() that works by
sabotaging its own auth. Strictly dominated by C.

## 4 · PATTERN C — PURE IN-HOUSE (RECOMMENDED), governed by D's rule

~850 executable / ~1,500 total lines, 6 files + 2 migrations + ~700 test
lines (reusing test_client's _Server harness). The hard 562 transport
lines are already written + door-confirmed and reused unchanged.

**OPENAI_COMPAT adapter load-bearing decisions:**
(a) is_terminal = `[DONE]` and NOTHING else — finish_reason≠null still has
usage + [DONE] after it (OpenAI separate empty-choices usage chunk;
Fireworks attaches usage ON the finish_reason chunk — [DONE] is downstream
of both). Terminating on finish_reason kills law 5 silently on the happy
path. (b) is_progress = parseable JSON that is not a keep-alive;
reasoning_content counts as progress AUTOMATICALLY (K3 thinking phase;
content-only would kill healthy streams at 4.00s). (c) reasoning_content
is DISCARDED, never sealed (W5-1: model prose must not enter the
unerasable row by a side door). (d) hard abort → NULL usage is CORRECT
(pin with a witness). (e) Moonshot quirks owned: temp [0,1]; K3 locked
params; tool_choice differences. (f) mid-stream error shape
under-documented → our fail-safe holds (StreamTruncated → abstention);
close with a LIVE PROBE per provider (lock-in acceptance criterion).

**What C forgoes:** ~100 providers' quirks maintained elsewhere (but
litellm lacks K3 anyway); auto-updating price map (a liability per 0080);
retries/LB/caching/budgets (we have door-confirmed versions); tools/
embeddings normalization (§5.1 forbids tools in U-steps; embeddings = D's
rule); observability (ai_runs IS it).

## 5 · D'S RULE (the governing policy, written down now)

> No library may sit on the path of a call that (a) is bound by a §5.1
> budget, (b) contributes tokens to ai_runs, or (c) carries
> member-derived content. Anything else may use a library and must state
> which of (a)/(b)/(c) it is exempt from and why.

**Recommendation: C governed by D's rule. Second: D-as-own-build
(pydantic-ai-slim adopted now for periphery) — only reason it's second is
nothing needs the library yet. Read pydantic-ai as a design source
(~40 lines worth copying), not a dependency.**

## 7 · CONCRETE SEAM CHANGES

1. client.py: OPENAI_COMPAT Adapter; CallResult grows `model_served`
   WITH DEFAULT (bare-dict fakes unchanged).
2. provider.py: make_openai_compat_call + _assemble_openai (delta.content,
   trailing/finish-reason usage, model per chunk re-checked); _assemble
   returns message.model (Anthropic Q-40 ≈ 3 lines); no-key refusal
   verbatim in every factory.
3. router.py (NEW): PROVIDERS constant + build_call() closure +
   **fallback at ADMIT time ONLY, never retry-after-timeout** (budget
   stacking is a measured harm); router asks health_for(provider).admit()
   so the half-open probe discipline is per-provider unchanged.
4. pipeline.py: _Slot grows model_served; seal loop threads it.
5. runs.py/law 6: seal SERVED model in ai_runs.model_id; mismatch →
   Abstained(transport_error, failure_kind="model_substituted") — whether
   substitution deserves its OWN cause word is a FOUNDER call (slate,
   beside spend_ceiling).
6. **replay.py GAP (must land IN the router slice):** transcripts keyed by
   step+prompt_sha256, NOT model — a golden set recorded on Claude
   replays green while the ratified route serves Kimi. Add model
   (provider+id) to the transcript entry + verify_transcript preflight.

## 8 · SPEND GENERALIZATION (additive; slate I amended, never invalidated)

1. ALTER ai_runs ADD COLUMN provider (nullable; DDL not UPDATE so R4
   allows; historical rows provider IS NULL FOREVER by law).
2. NEW TABLE spine.ai_model_prices (provider, model_id, usd_per_mtok_in/
   out ≥0, ratified_by, ratified_at, PK(provider,model_id)) — a price
   LIST can't be a send_policy KV arm (CHECK can't subquery jsonb);
   table columns are total by construction; ratification culture kept.
3. 0080's two global rates STAY as the basis for provider-IS-NULL rows.
4. _priced_spend: GROUP BY provider, model_id; join prices; legacy pair
   for NULL groups; tenant filter + coalesce unchanged.
5. **Unpriced (provider,model) must never price at zero → the ROUTER
   REFUSES to dispatch to a pair with no ratified price row** (fires
   before any call, same position as load_release); defensive raise in
   _priced_spend as the belt.
6. Slate I re-stated: (a) $200/mo ceiling (b) price ROWS for the locked
   provider (c) spend_ceiling word. Convenient: Kimi K3 lists $3.00/$15.00
   — numerically identical to 0080's seeded Claude-class rates.
7. CACHE RATES docketed not built: K3 cache-hit $0.30; Anthropic separate
   cache token fields; ai_runs has no cache columns; two-rate model right
   TODAY; if caching is enabled the ledger under-counts until columns +
   rates exist. Will matter (8 steps over one report).

## 9 · HEALTH GENERALIZATION

Schema: NO change (provider_health already keyed by provider text).
1. HEALTH_PROVIDER literal → health_for(provider) derived from the
   registry; writer+reader derive from the SAME registry never a literal
   (the door-proven drift class); generalize the AST scan in
   test_intake_interstitial to enforce registry-sourcing.
2. **§5.1a(iii) interstitial semantic = FOUNDER RULING:** with N providers
   + fallback, "provider down" → "can the machine understand at all" =
   all(health_for(p).is_open for p in u1's chain). Fires LESS often —
   a covenant-visible change to the gravest reporter surface.
3. Breaker stays per-PROVIDER, never per-model.

## 10 · WHERE CONFIG LIVES (the culture line: mechanism is law, number is
his, changing it is a versioned policy act)

① Keys → ENV, one var per provider, never DB, never logged.
② Which model serves which step → RATIFIED ROWS:
   spine.ai_model_routing (step, rank, provider, model_id, model_version,
   ratified_by, ratified_at) PK(step,rank); rank 0 primary, 1+ fallback
   chain, one hop per row (auditable). Q-9 precedent: concrete pairs
   sealed into immutable rows = founder-ratified value.
③ Provider→endpoint/adapter/auth/key-env → a PYTHON CONSTANT in
   router.py. NOT a DB row, decisively: **this table is the egress
   allowlist** — as a row, one UPDATE redirects member-derived prompts to
   an arbitrary host (law 9 one SQL statement from broken, pii guard still
   green). As code it is fixed at review time and visible in a diff.
④ Budgets stay in pipeline.py with LAW-QUOTED labels; the router never
   invents a per-provider budget.

## 11 · HONEST COSTS + NEW FOUNDER ASKS

1. ~850 exec lines; we own every provider quirk forever (each new provider
   = a small slice with its own fake-server witness).
2. Mid-stream error shapes under-documented → live-probe acceptance
   criterion per provider.
3. NEW FOUNDER ASKS: slate-I amendment (§8.6) · §5.1a(iii) semantic
   (§9.2) · possible model_substituted cause word (§7.5).
4. **K3 LATENCY vs CANON:** K3 = always-on reasoning; §5.1 quotes 4.0s
   first-progress + 30s hard cap IN LAW TEXT; liveness re-arms on
   reasoning_content so 4s survives; **the 30s total cap is the exposed
   one** (xAI recommends 3600s client timeouts for reasoning models).
   ACCEPTANCE CRITERION: measure K3 per-U-step TTFT + total vs 4s/30s
   BEFORE locking; if it does not fit, that is a CANON conversation.
   (Also live input to Q-11.)
5. **THE GATE CAP IS A HARD PREREQUISITE:** suite ~845s vs 900s cap,
   six+ trips 2026-08-08; ~700 new witness lines push it over — the
   founder's 1800s edit must land BEFORE this slice or the router
   arrives green-unverifiable.
6. Future embeddings/RAG reopens the library question — already answered
   in advance by D's rule.

*(Sources: httpx timeouts doc · requests#5372 · httpx#2550 · litellm
#19909/#23375/#29602/#30244/#26193/#33921 + cost-map incident blog +
Moonshot provider + streaming docs · pydantic-ai anthropic.py/openai.py/
openai-compat doc/version policy · Anthropic streaming doc · OpenAI
streaming events + community usage thread · Kimi K3 quickstart +
migration guide · Fireworks OpenAI-compat · DeepSeek API · Fortune
2026-07-16 · OpenRouter K3. All fetched 2026-08-08.)*
