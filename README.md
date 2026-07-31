# Libration AI Platform

**The real thing.** This repository is the founding home of the Libration AI Platform —
the production system behind the AI Campus Continuity OS described in the vault's
Current Goal (`~/Work/Libration Docs/2_Strategy/1_Current_Goal.md`). The clickable
promise lives at [demo.libration.ai](https://demo.libration.ai) (repo:
`~/Work/Libration Continuity AI Demo`); this repo is where the promise becomes machinery
destined for real institutions, where every decision will touch a real person.

**Current phase: THE BUILD — Phase 1, the walking skeleton.** The groundwork
(2026-07-18 → 2026-07-31) closed founder-locked — his word verbatim: "locked —
build it" (D-076) — and the build runs as the first §19 campaign under his
written charter (D-077, `CAMPAIGN_CONTRACT.md`). Synthetic campus only: no real
campus data, no real sends, no production deploys in Phase 1.

## The root canon

The groundwork pass maintained exactly six files by founder's law; at build
start that law relaxed as ruled (D-009 — the build adds code by nature). A new
root document still requires a written reason no existing file can absorb:

| File | What it is |
|---|---|
| [GROUNDWORK.md](GROUNDWORK.md) | **The deliverable.** The master plan the founder reads: pass charter, stream ledger, committed stack, build path (§6), successor Current Goal draft, capacity model. Start here. |
| [GROUNDWORK_VERIFICATION.md](GROUNDWORK_VERIFICATION.md) | The verification record, moved whole at build start (§8 sweep · §8b done bar · §8c queue · §9 crucible · §10 exchange) — append-only in spirit; a self-claim there is a docket item, never an anchor. |
| [CAMPAIGN_CONTRACT.md](CAMPAIGN_CONTRACT.md) | **THE BUILD's mission contract (E19.1)** — the founder's §19 charter verbatim + its caged shape; hash-pinned in the oracle (E19.7); amended or revoked only by his written word. |
| [fix_plan.md](fix_plan.md) | The campaign's rolling plan + escalation queue (E19.5): goals one-in-flight, the founder's Queue, Flags, failures. |
| [ARCHITECTURE.md](ARCHITECTURE.md) | The system design and the surgical mechanics spec — one report traceable from arrival to sealed proof. |
| [DECISIONS.md](DECISIONS.md) | Every committed choice as a dated six-field record (§14) with confidence and reversal cost. |
| [RESEARCH.md](RESEARCH.md) | The evidence base per stream — findings, sources, dates; assumptions marked as such. |
| [FORKS.md](FORKS.md) | The founder-judgment ledger: forks with ranked recommendations. **The founder decides every fork; this repo decides none.** |
| README.md | This page. |

## How to work here

The constitution binds first: [`3_Engineering.md`](3_Engineering.md) at this root
(traveling copy, Card hash-verified) with [`1_Vision.md`](1_Vision.md) beside it —
load them before any work, per the session hook. **The oracle is LIVE** (§22
materialized 2026-07-31, D-009 item 1): `python3 evals/run_evals.py` is the ONE
success condition — drift guard, Card guard, GATES, GATE_CHECKS — and CI runs the
same file (`ai-code-gates`). An unwired check never counts as a pass.

Resume protocol (context is mortal; these files are the memory): re-orient (E8.1),
re-read the four canons (Vision · constitution · Current Goal · the demo as behavioral
spec), then the root canon (the table above — contract and fix_plan first), then
`git log`, then continue.
