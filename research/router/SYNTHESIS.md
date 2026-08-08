# THE ROUTER SYNTHESIS — top options + recommendations for the lock-in
*(2026-08-08. Three max-effort research agents — R1 landscape, R2
Libration-fit, R3 Kimi/Moonshot — all sourced same-day. Their full
reports sit beside this file. This is the deliverable the founder asked
for: options at my highest discretion, first and second recommendations,
then his lock-in.)*

## WHAT ALL THREE AGENTS INDEPENDENTLY CONVERGED ON

1. **The hard half of "model-agnostic" is already built and door-confirmed
   in our repo.** `client.py`'s transport is provider-neutral by
   construction (the Adapter seam exists because a door proved provider
   protocol knowledge must live outside the transport). A second provider
   = one new adapter + a registry — not a new stack.
2. **The library/gateway stratum is the least stable layer in the
   ecosystem right now** (LiteLLM: PyPI backdoor + KEV-exploited CVE +
   mid-Rust-rewrite; Portkey: acquired, OSS stalled; Helicone:
   maintenance mode; Stainless: acquired; httpx: forked). The wire
   protocols themselves — OpenAI Chat Completions + Anthropic Messages —
   are the most stable layer, implemented FOR us by every provider.
3. **Adopting a library's transport would break door-confirmed laws
   silently** — measured: first-token budgets firing at 6–10× the set
   value; no synchronous hard abort; tiktoken ESTIMATES entering the
   immutable spend ledger indistinguishable from wire truth (and for
   Moonshot, usage never even requested); truncated streams logged as
   success; served-model discarded. Under a covenant whose machine-guard
   is literally presumed ≠ confirmed, an estimated token count sealed as
   real is the exact class we built the doors to refuse.
4. **Kimi K3 is real, consumable, and the covenant-fit path is
   Fireworks' `kimi-k3-us`** (US-only, Zero-Data-Retention default,
   SOC 2 II + ISO 27001/27701/42001 + HIPAA, ~4× first-party speed,
   +10% price). First-party Moonshot trains on inputs by default, has no
   published enterprise/ZDR terms, carries PRC-jurisdiction and active
   US-sanctions overhang, and its ToS names our exact domain (emotion
   inference in educational settings; safety carve-out arguable). T0 is
   fictional-only by law, so first-party is *lawful* for sandbox
   experiments — but nothing real may ever touch it without a written
   agreement.

## OPTION 1 — RECOMMENDED: the in-house thin router on our own transport
*(R2's Pattern C, governed by D's written rule; R1's #1 independently.)*

Build (~850 exec lines over the existing 562-line door-confirmed
transport, ~700 witness lines, 2 migrations):
- **`OPENAI_COMPAT` adapter** (R3's exact spec: `[DONE]`-only terminal;
  reasoning_content counts as progress and is DISCARDED never sealed;
  dual-location usage read; usage_unknown → conservative ceiling, never
  zero) — one adapter covers Moonshot, Fireworks, OpenAI, Google-compat,
  Together, Groq.
- **`router.py`**: provider registry as a CODE CONSTANT (it is the egress
  allowlist — as a DB row, one UPDATE could redirect member-derived
  prompts to an arbitrary host); per-step routing as RATIFIED ROWS
  (`ai_model_routing`, rank 0 + fallback chain, one hop per row);
  keys from env only; fallback at ADMIT time only, never
  retry-after-timeout (budget stacking is a measured harm).
- **Spend generalization**: `ai_runs.provider` column (additive; history
  stays NULL by law) + `ai_model_prices` ratified rows per
  (provider, model); THE ROUTER REFUSES to dispatch to an unpriced pair;
  0080's global rates remain the basis for pre-router rows. Slate I is
  amended, never invalidated (K3 lists $3.00/$15.00 — numerically
  identical to the seeded Claude-class rates).
- **Q-40 enforced as ruled**: served model (echoed on every OpenAI-compat
  chunk; `message_start.message.model` on Anthropic) sealed into
  `ai_runs`, asserted against the intent; substitution surfaces, never
  hides.
- **Health generalized**: `health_for(provider)` off the registry (schema
  already supports it); breaker stays per-provider.
- **The replay gap closed in the same slice**: transcripts gain the
  (provider, model) key so a golden set recorded on one model can never
  replay green while another serves.
- **D's rule, written into the record**: no library may sit on the path
  of any call that is §5.1-budgeted, ai_runs-feeding, or
  member-content-carrying; the periphery (future embeddings/evals) may
  use one, stating its exemption. Pydantic-AI is the named, pre-vetted
  fallback if genuine router complexity ever arrives — never LiteLLM.

**Why it wins:** every door-confirmed law survives by construction; the
provider quirks become explicit, witnessed code in OUR repo instead of a
third party's silent rewrites; dependency surface stays near zero in the
year the abstraction layer is on fire. **Honest costs:** we own every
provider quirk forever (each new provider ≈ a small witnessed slice);
mid-stream error shapes are under-documented → each provider gets a live
probe before its route is ratified.

## OPTION 2 — SECOND: Pydantic-AI's `direct` API as the seam
The only framework verified to preserve a real hard abort (context-exit
cancels the connection), mid-stream usage, and full served-model
identity. Clean MIT, slim deps, ships a MoonshotAI provider. Marks
against: no raw-event escape hatch (the byte the normalizer dropped is
gone), a 3-month major-version floor (annual migrations likely), and it
still layers vendor SDK + httpx between our watchdog and the socket —
the §5.1 shutdown-not-return law survives only in its async idiom, which
would force the pipeline's thread model to asyncio. Right answer if we
did not already own a door-confirmed transport; we do.

## REJECTED (with the one-line reason)
- **LiteLLM (any mode):** estimates into the immutable ledger; silent
  request rewrites; K3 unsupported anyway; KEV-exploited CVE + PyPI
  backdoor; hot path mid-rewrite. 
- **Hosted gateways (OpenRouter/Cloudflare/Portkey/Helicone/Vercel):**
  member content transiting third parties — logging defaults,
  jurisdiction unpinnable, contradictory ZDR terms, maintenance modes.
- **Tier-B proxies (Kong/Envoy/Bifrost/Arch/APISIX):** an entire control
  plane to choose between four base URLs.
- **LangChain/LlamaIndex/aisuite:** framework weight or staleness.

## THE KIMI DECISIONS INSIDE THE ARC
- **Wire path:** Fireworks `kimi-k3-us` for anything that will ever be
  real (the campus-signable route; his Fireworks account + key needed);
  his Moonshot key remains useful for T0-fictional comparison probes
  (lawful — the sandbox is fictional by law) and as a second route in
  the registry. Verify Fireworks strict-json_schema for K3 at build
  (unverified today).
- **Model:** K3 as he ruled — WITH the evidence on the table: K3's
  independent hallucination rate is 51% (up from K2.6's 39%; bluffs
  rather than abstains — the wrong failure mode for extraction), and
  Moonshot's own docs rank `kimi-k2.7-code` ABOVE K3 for JSON-schema
  adherence at ~¼ the output price. The router makes this an A/B, not an
  argument: run our 8-step fictional corpus through both, measure
  schema-validity + abstention-honesty + latency + cost, and let the
  numbers pick the default route (his ratification either way).
- **Latency vs canon:** K3 is always-on reasoning; §5.1's 4s
  first-progress survives (reasoning frames re-arm the liveness window)
  but the 30s hard cap is exposed. ACCEPTANCE CRITERION: measure
  per-U-step TTFT + total against 4s/30s BEFORE ratifying the route; if
  it does not fit, that is a canon conversation with him, not a code
  change. (Also: verify reasoning_effort levels live — two agents read
  low|high|max, one read only-max.)

## WHAT HE PROVIDES, AND WHEN
1. NOW: the lock-in answers (card presented alongside this synthesis).
2. AT BUILD START: `MOONSHOT_API_KEY` as an env var (never chat) if the
   Moonshot route is in; a Fireworks account + `FIREWORKS_API_KEY` when
   the Fireworks route is in (his to provision).
3. BEFORE THE ROUTER SLICE LANDS: the 1800s gate-cap edit — the router's
   ~700 witness lines push the suite decisively past 900s; without the
   edit the router arrives green-unverifiable.
4. AT RATIFICATION CHECKPOINTS (surfaced during the build, each with a
   measured recommendation): the routing + price rows (slate-I
   amendment); the §5.1a(iii) interstitial semantic under N providers;
   whether model-substitution earns its own cause word.
