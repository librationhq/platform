# R1 REPORT — Model-agnostic access + routing landscape (2026-08-08)
*(Fleet R1 of 3; primary sources: GitHub API, PyPI JSON, vendor docs.
Condensed; full text in session transcript. Honesty: WebSearch budget
exhausted near end; PyPI absolutes unreliable (relative ranking only).)*

## THE SIX EVENTS THAT REORDER THE DECISION (all verified)
1. **LiteLLM PyPI supply-chain compromise** (2026-03-24): backdoored
   1.82.7/8 with a .pth that executed on EVERY python start w/o import.
2. **LiteLLM CVE-2026-42271 in CISA KEV, exploited in the wild** (chained
   → unauth RCE CVSS 10.0). Six 2026 CVEs total; net +208 open issues/mo.
   Mid-REWRITE INTO RUST: router lands 2026-09-15, full server 12-01 —
   the exact months we'd build, the hot path is being replaced.
3. **Portkey → Palo Alto Networks**; OSS gateway last commit 4 days
   before close (stalled).
4. **Helicone → Mintlify, declared maintenance mode** (migration letter).
5. **Anthropic acquired Stainless** (>$300M) — the generator behind the
   major SDKs; anthropic SDK now the best-defended in the ecosystem.
6. **httpx forked** → Pydantic's `httpx2` stewardship.
**Conclusion: the abstraction layer is the LEAST stable stratum; the wire
protocols (OpenAI Chat Completions + Anthropic Messages) are the MOST
stable. Bet on protocols, not on a company that normalizes them.**

## KIMI FACTS ADDED
- **Moonshot ALSO speaks Anthropic-shaped wire** at
  api.moonshot.ai/anthropic/v1/messages (documented for Claude Code).
- Streaming usage rides `choices[0].usage` (non-standard; naive readers
  get None). reasoning default `max` — naive routing = max-effort
  reasoning on all 8 steps. LiteLLM SILENTLY REWRITES Moonshot requests
  (temp clamps; tool_choice conversion on stale assumptions); K3 native
  support is an OPEN feature request — we'd write the adapter anyway.
- **Fireworks `kimi-k3-us`: US-only, ZDR default, HIPAA, +10%,
  $3/$15/MTok, $0.30 cached** — "converts a covenant blocker into a
  signed one." Recommended wire path over Moonshot-direct.

## VERDICT (converges with R2)
🥇 **Custom thin adapter over official provider SDKs / wire protocols**
   (raw events, real hard abort, exact wire tokens, zero transit,
   minimal deps — the only option max on every covenant axis).
🥈 **Pydantic-AI via `direct.model_request_stream`** — the ONLY framework
   with a real hard abort (context-manager cancel), mid-stream usage,
   full served-model identity; marks against: no raw-event door,
   3-month major-version policy. THE NAMED FALLBACK if router complexity
   truly arrives (never LiteLLM).
🥉 Fireworks-US/ZDR as the Kimi wire path (a provider decision).
Worth stealing: **Mirascope's usage normalization** (best-in-class
fields + .raw escape hatch; too small to depend on) and **`genai-prices`**
(Pydantic, MIT, 4 deps) as a SEED SOURCE for ratified price rows.
RULED OUT: all hosted gateways (transit/logging/BAA failures — CF logs
bodies BY DEFAULT, can't pin jurisdiction; OpenRouter policy contradicts
its ZDR page, abort excludes Moonshot; Helicone estimates with a GPT-3
tokenizer), LangChain (hard-requires langgraph), aisuite (stale + httpx
pin conflict), all Tier-B proxies (a control plane to pick 4 base URLs).

## UNRESOLVED BETWEEN AGENTS (verify at build)
- reasoning_effort on K3: R1/R3 say low|high|max (default max); R2 read
  "only max supported." LIVE-PROBE at build; the low lever matters for
  §5.1 budgets.
