*Saved verbatim by the orchestrating hand from worker 4975's SubagentHandback message (M-MIND, the understanding layer on Claude behind the existing seam, rulings 251/253/255/256; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:06 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4975 — the mind on Claude (rulings 251/253/255/256)

**Tip built on:** `a2eed0dfb`. **Branch:** `claude/mind-claude-4975`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/mind-claude-4975`. One commit, `0deb5b21df2d`, local only (not pushed, per the brief). Tree clean. Containers for 4975 at the end: 0.

**What changed** (numstat · sha256/16):
- `ARCHITECTURE_MAP.md` 2/1 · `8b398652ccbac4c4` (regenerated)
- `evals/mind_cost.py` 124/0 · `d1c8ed1efbf438b7`
- `exchange/PROVISIONAL_SETTINGS.md` 10/0 · `6a74d0c5378e8d5d`
- `packages/spine/tests/test_mind_claude.py` 491/0 · `1b90e183683647c2`
- `packages/spine/understand/pipeline.py` 4/1 · `21bff652184b7d0e` (docstring only)
- `packages/spine/understand/router.py` 26/0 · `6929fe9b8908201a`
- `packages/spine/worker.py` 112/39 · `e0271c71294bab7a`

**Most of the brief already existed.** The Anthropic wire (`make_anthropic_call`, the stream readers), `PROVIDERS["anthropic"]`, the $200 month breaker (`spend.spend_ceiling_reached`, checked before every pass), per-step token sealing into `ai_runs`, and the console's `spend_ceiling_reached` health field were all in place. Three things were missing:
- **Per-step routing.** `_ingredients` now reads every step's ratified route (its own row, else the wildcard) and prices every routed pair. Routes naming two providers raise `ValueError` (marked `ponytail:`). `assemble_understanding` builds one `build_call` per routed model and dispatches each step to its own call, and `model_for` returns that step's model. With only the shipped wildcard row there is still exactly one call.
- **Model constants**, in `router.py`: `CLAUDE_FIRST_PASS = "claude-haiku-5-5"`, `CLAUDE_UNDERSTANDING = "claude-fable-5-1"`, `FIRST_PASS_STEPS = ("u1",)`, and `CLAUDE_PUBLISHED_USD_PER_MTOK` = (0.10, 0.50) and (10.00, 50.00). No dispatch path reads them. The rates come from the claude-api reference's table (cached 2026-10-06), not from the vendor's live page.
- **Boot line.** Given `tenant_id` (and `main` now passes it), the boot logs `understanding: spend ceiling reached — every pass abstains to a named human until the UTC month turns`.

**Env name:** `ANTHROPIC_API_KEY` (the existing registry binding). Hazard: Claude Code reads that same variable ahead of the founder's subscription login (door.yml says so), so it must be placed only in the worker's own environment. Renaming it would touch four pinned test modules, which is outside this unit.

**Red first** (constants only, no behaviour yet): `Ran 6 tests in 42.082s` · `FAILED (failures=3, errors=1)`
- `AssertionError: 'claude-fable-5-1' != 'claude-haiku-5-5'`
- `AssertionError: Lists differ: [] != ['model price (awaiting his number)']`
- `TypeError: assemble_understanding() got an unexpected keyword argument 'tenant_id'`
- The floor test stopped early because U1 was asked fable.

**Green:** `Ran 6 tests in 47.129s` · `OK`. Last run: `Ran 6 tests in 36.297s` · `OK`.

**Lanes** (intake tier, overlay, base, resolve, tier_rank), as predicted before the first run:
- emergency: `tripwire_lexicon, engaged, active, owner_assigned, 1`
- access: `normal, none, active, owner_assigned, 3`
- irrelevant: `normal, none, triage_review, none, 3`, U1 only

**Sabotages, each red:**
- Floor (overlay lowered when U1 says not an emergency): `AssertionError: Tuples differ: ('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)`. Only the floor test caught this one.
- Intake tier lowered: `('normal', 'engaged', 3) != ('tripwire_lexicon', 'engaged', 1)`. `reports.intake_priority` can be updated at rest.
- Key logged: `AssertionError: ['anthropic call built for claude-fable-5-1 with key <KEY>', …] is not false` (fictional key redacted).
- Second provider: `AssertionError: ValueError not raised`.

**Modules** (each `OK`):
- test_provider 12 (17.093s) · test_openai_adapter 27 (0.100s) · test_pipeline 82 (69.637s) · test_route 29 (56.700s) · test_full_loop_rehearsal 1 (21.085s)
- test_intake 17 (18.813s) · test_api 23 (39.346s) · test_damper 57 (23.085s) · test_journey_1_member_reports 1 (22.165s, unchanged, no re-binding)
- test_tenancy_guard 11 (18.610s; SQL added in tests only) · test_suite_integrity 6 (44.170s)
- `archmap --check`: `ARCHITECTURE_MAP.md is byte-equal to regeneration`.

These module runs came before one docstring-only edit to worker.py; test_mind_claude and archmap were re-run after it.

**Cost** (`PYTHONPATH=. python3 evals/mind_cost.py` over the 47 recorded outputs). This is a proxy: kimi-k3's token counts priced at Claude's rates.
```
u1 haiku 47 rows mean_in 1249 mean_out 212 usd_mean 0.000231
u2 fable 0.021610 · u3 0.029105 · u4 0.029358 · u5 never dispatched · u6 0.029488 · u7 0.044017 · u8 0.032610
per report: mean $0.1745, median $0.1860, max $0.2790, min $0.0000
per report, no estimated row: mean $0.1898 over 34 reports, max $0.2790
ceiling per report: $0.7080
ceiling per minute: $14.16; at the mean $3.49
reports per $200 month: 1146 at the mean, 1054 at the no-estimate mean
```
- The witness's double: $0.1742309 for a full report, $0.0002309 for a gated one; the month's spend figure moved by exactly their sum.
- Provisional rows **PS-104** ($0.7080 per report) and **PS-105** ($14.16 per minute per worker) are in PROVISIONAL_SETTINGS. Both hold by structure, not by a dollar check in code: the 2048-token output cap per step, and 10 cards per 30-second beat. The month breaker is the only dollar limiter.

**Base assertions changed:** none. No existing test module was touched.

**CHECKER_CHANGES:** no entry written. No checker changed; the new module is added coverage and `mind_cost.py` gates nothing.

**Not done, and why:**
- No routing or price rows seated on any campus. Seating them is the live switch. They are also the founder's to authorise: the table requires FOUNDER_RATIFIED, and no ruling names Anthropic's prices.
- Fable's effort setting (it defaults to high), the API's server-side fallbacks, and the fact that thinking counts inside the 2048 cap are left for the capped sandbox run.
- The paid-review share of the $200 is not counted by the code breaker.
- test_model_routing and test_living_loop exercise the changed assembler but were not run (outside the brief's set). I read their fixtures to reason about them; not established by a run.
- Unexplained: one run took over 600s of wall time while reporting a 35.145s suite. Another failed in ShippedCampus setUpClass: `container … is not running`, exit code 0, before any test ran in that class. Re-run green.

Local Python 3.14.3; CI uses 3.12 and was not run.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/mind-claude-4975 revert 0deb5b21df2d`

0deb5b21df2d4ebb9f886d9fc5704c6b361c5cbb
