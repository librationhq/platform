*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4663 — Cut C, unit C-W: the performer's witnesses, written first and red on integrated B (PR-117)

You are MAKER 4663 for the Libration AI Platform (Claude Opus 5.5; your definition pins xhigh effort — the founder asked for high; run as defined and note it). You spawn no agents. Read this whole brief, then the plan and the door report it names, before any command.

## Tier, cliff, role
T2 fictional emergency-handoff engineering under the adopted contract; no real-use cliff (fictional tenants, the concrete SQLite fake, no provider, no real recipient). Sub-agent of the accountable hand: one unit, committed locally on your own branch (several commits are welcome, one per witness family), reported. **No push, no pull request.** You write witnesses only — no product code, no migration, no change to any existing test method. The performer is a later unit (C-P) on top of yours.

## Basis — pin the tip, refuse if it moved
W2 = `~/.codex/worktrees/platform-landing/Libration AI Platform`. First command: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` must print `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`; otherwise STOP and write the refusal. Never edit W2. Create your worktree and work ONLY there:
`git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add "~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-4663" -b claude/gh-cut-c-witnesses-4663 d5ddb3f480697bb3dd35e72a67b98ec3c628c197`
Call it WT. Every git command names it; every test runs from WT's root (`env -C "<WT>" …`; no `cd` in chains; no `&` chains). Two other makers work in parallel: 4664 edits `db/migrations/0127…sql` and adds methods INSIDE existing classes of `test_governed_handoff.py`; 4662 edits `test_access_matrix.py` and `ARCHITECTURE.md`. You never read or touch their worktrees. **You append your new classes at the END of the two test modules and touch no existing line**, so the cherry-picks stay disjoint.

## Read first, whole
1. The plan you build from: `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4656/C-PLAN-v2.md` (117,686 bytes) — §8 is your specification; §3–§6 are the behaviour the witnesses expect; §0.1 lists what changed in 0127.
2. Its door's re-check: `…/scratchpad/4659/REPORT-v2.md` (same scratchpad root). Four of its advisories are yours: **A1** (C-W10's pause deadlocks — release the loser on a condition the test observes, or pause before `PRE(t)`), **A2** (C-W11's σ still cannot redden it — define the σ as "trust the nomination, skip the re-read under `ROWS(ep)`" and assert `held == {drift: 0, cap: 0}` as well as `failures == []`), **A8** (C-W23(e) has no σ of its own — disclose it as the plan does for F2/F3/R14), **A10** (C-W18's second connection holding `SHARE` on `event_staging` must be released — name the release). Take the door's suggested fixes as first recommendations; if you find a better construction, say why.
3. `exchange/TESTING_DOCTRINE.md`, `exchange/THE_HANDOFF.md` §3.14–§3.18, §8, §8.8 in WT.
4. The existing modules you extend: `packages/spine/tests/test_governed_handoff.py` (its fixtures `handoff_fixture`, `handoff_isolated_store_fixture`, `handoff_owned_fake`, `handoff_web`, `handoff_fold`, `handoff_ratify`, `handoff_chain`, the class `GovernedHandoffCutBWalking` — the end-to-end verdict C-W1 — and the helpers the plan names), `packages/spine/tests/test_governed_handoff_races.py`, `packages/spine/tests/db_util.py`, `packages/spine/tests/test_living_loop.py` (the `stopped_before` list — NOT yours to change; it goes with the performer).

## What you deliver
The witness set of plan v2 §8.2 — C-W2, 3, 4, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 27, 28, 29, 30 (the plan drops C-W5, 12, 25, 26 with reasons; keep them dropped and say so) — as new test classes appended at the END of `test_governed_handoff.py` (witnesses that need only PostgreSQL and the real fake in-process) and of `test_governed_handoff_races.py` (process-death, SQLite-boundary and concurrency witnesses), plus §8's explicit `acceptance_` methods for waits the sealed 1800-second shard cannot carry (C-W15's stale half; C-W22's 70-second horizon; anything else whose real clock exceeds the budget), outside default discovery exactly as PR-97 did.

For EVERY witness:
- a docstring that names its failure mode(s) from §5, its sabotage σ (one hunk of the future performer, or of 0127 where the plan says so), which of `failures` / `errors` / state its assertions live on, and **the first assertion expected to fail on integrated B**;
- **RED discipline**: it drives the incumbent `packages.spine.worker.beat(conn, tenant_id=…, adapter=…, claimant=…)` signature and B-present names only (`GovernedHandoffFake`, `initialize_fake_store`, `load_authority`, the typed SQL) — never `handoff.sweep`, never a future name; its RED on B must be at that named assertion, never an `ImportError`, `AttributeError`, `TypeError` or fixture failure (PR-82; the plan's "RED discipline");
- the role the plan prescribes (`spine_app` via `make_conninfo(db_util.DSN, options='-c role=spine_app')` for C-W10, C-W11, C-W17; the owner role elsewhere, said so);
- no skip of any kind; a bound reached is a `self.fail` that says so; no clock override, no backdating, no trigger disablement (the fixture docstring forbids it);
- kill points as test apparatus in a CHILD process only (patches of B-present seams: `GovernedHandoffFake.lookup` / `.accept` → `os._exit` before or after the real call), with every child reaped and every container yours;
- fictional data only; record ids, never a person.

Witnesses the plan labels as witnessing B or incumbent code (C-W22, C-W23(a)–(c)) take their RED under the named σ or are disclosed as green-on-B — say which, per witness. C-W1 (the walking test) stays byte-identical.

## Method
1. Pre-state: your container filter prints nothing; per-volume owners recorded.
2. Write witnesses in the plan's order by family, committing each family when its members are red as specified. For each: run it on integrated B (your worktree, untouched product) with `SPINE_TEST_WORKER=4663` and paste the FAIL/ERROR line and the assertion — it must be the named first assertion. A witness that reds elsewhere is not done.
3. After the set: run BOTH whole modules under default discovery — every pre-existing test still passes (the intended Walking RED, and your new witnesses' REDs, are the only failures; list them); `python3 -B -m unittest packages.spine.tests.test_suite_integrity` → OK (read it first: it constrains how tests start databases); `python3 tools/archmap.py --check` → exit 0 (the map lists test module names, not methods; you add no module).
4. **Runtime budget, measured.** Report the wall time of each new witness and of both modules. Shard 6 of the oracle took 745 s before you; the sealed shard cap is 1800 s. If your automatic set would push the shard past ~1500 s, move the slowest witnesses to `acceptance_` methods and say which and why.
5. Closure: container absent; children reaped (`ps` shows none of yours); per-volume listing shows none of yours.
6. Commits: subject per family, e.g. `test: Cut C witnesses — discovery, fold boundary and the ladder (C-W2, C-W3, C-W4)`; body naming the witnesses, their REDs on B, and yourself (maker 4663, Claude Opus 5.5); `Work manifest:` numstat; ONE final trailer paragraph, no blank line inside:
```
Landing-Basis: founder 2026-09-29 · PR117 Cut C witnesses under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```

## Walls (narrowed, never widened)
The sealed set (`.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`); never open `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, or `~/Work/Libration Docs`; migrations, `worker.py`, `triage/handoff.py`, `triage/release.py`, `paging.py`, `console_api.py` byte-identical; no `pkill` (your own children by pid are lawful); container `spine-intake-test-pg-4663` only (port 5501+4663 — compute it); scratch only under `…/scratchpad/4663/`.

## Report
`/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4663/REPORT.md`, incrementally, per witness: name, class, module, failure mode(s), σ, role, the pasted first RED assertion on B, wall time; then the module runs' summary lines, the runtime budget table, the door-advisory resolutions (A1, A2, A8, A10), what you dropped or moved to `acceptance_` and why, what you could not verify, every commit sha and tree, the revert commands, closure. If the harness refuses the report file, return the whole report as your final message text — never route around the refusal. Otherwise return ONLY the path.
