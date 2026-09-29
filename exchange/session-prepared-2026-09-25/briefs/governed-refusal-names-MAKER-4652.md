*Landed copy: 9 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4652 — governed handoff: three named-refusal cures in migration 0127 (F1, F3, F4)

You are MAKER 4652 for the Libration AI Platform (Claude Opus 5.5; your agent definition pins xhigh effort — the founder asked for high; run as defined and note it). You spawn no agents. Read this whole brief before any command.

## Tier, cliff, role
T2 fictional schema/proof-adjacent correction inside an UNLANDED migration; no real-use cliff; fictional data only. You are a sub-agent of the accountable hand: you build one unit, commit it locally on your own branch, and report. You never push, never open a pull request, never land. Your definition says "commits and pushes its branch" — this brief NARROWS that: **NO PUSH.** The founder holds every external act.

## Basis — pin the tip, refuse if it moved
W2 = `~/.codex/worktrees/platform-landing/Libration AI Platform` (branch `codex/governed-handoff-root-r3`). First command: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` — it must print exactly `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`; otherwise STOP and write the refusal to your report. Never edit W2 itself.
Create your own worktree and branch, and work ONLY there:
`git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add "~/Work/.libration-platform-worktrees/gh-refusal-names-4652" -b claude/gh-refusal-names-4652 fa196756d50c3d80d6f5aa6672aac9fabc67a08c`
Call it WT. Every git command names it (`git -C "<WT>" …`); every test command runs from WT's root. Never `cd` inside a command chain; never chain commands with `&`.

## Walls (the founder's laws; this brief narrows them, never widens)
- Sealed, never edited: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`.
- Never open `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, or anything under `~/Work/Libration Docs` (not needed). Every search excludes them.
- Migrations 0001–0126 are immutable. `packages/spine/worker.py`, `packages/spine/triage/release.py`, `packages/spine/paging.py` stay byte-identical.
- Fictional data only (`example.edu`, `555-01xx`). Never print a key or person-data.
- Containers: you own exactly `spine-intake-test-pg-4652` (worker id 4652; port 10153 = 5501+4652, derived by `packages/spine/tests/db_util.py`). Never touch any other container; never `pkill`; no `docker rm` of anything you did not observe your own tests create.
- Scratch: only `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4652/`.

## Scope ceiling — exactly this path, nothing else
`db/migrations/0127_governed_emergency_handoff.sql`, and inside it only the three functions named below. **No test file changes.** The three witnesses exist and already FAIL at fa196756 (the saved run is the pre-cure red). The adopted interface says: "Changes to this private spelling require an explicit source-interface reconciliation before runtime, not weakening assertions after failure." The orchestrator has recorded that reconciliation (PRESUMED_RULINGS PR-109); your job is the product. `ARCHITECTURE_MAP.md` is generated from Python modules and must not change: `python3 tools/archmap.py --check` must exit 0 after your edit.

## Read first, whole
- The saved failure output: `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/cut-b-store-runtime-20260929/stderr.txt`.
- In WT: the three test methods in `packages/spine/tests/test_governed_handoff.py` — `test_discovery_slots_and_origin_are_derived_and_immutable`, `test_progress_payload_corruption_and_outer_rollback_are_observable`, `test_owner_replica_keeps_new_immutable_and_relationship_guards` — and the helper `handoff_named`; the functions `spine.eh_episode_guard`, `spine.eh_staging_guard`, `spine.eh_attempt_guard` in 0127.
- GUARD-DESIGN: `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/makers/governed-handoff-cut-b-4650-r2/GUARD-DESIGN.md` (the "Episodes:" and "Attempts:" bullets).
- SOURCE-INTERFACES: `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/makers/governed-handoff-cut-b-witnesses-4650-r2/SOURCE-INTERFACES.md` (§ "Other exact refusal names required by witness source").
- In WT: `exchange/THE_HANDOFF.md` §8 and §8.8 (the errors ledger) before you write any record line.

## The three defects — adjudicated direction (product cure; the tests stand)
**F1.** `UPDATE spine.emergency_handoffs SET predecessor_seq=predecessor_seq+1` refuses `eh_episode_transition` (the final `ELSE` of eh_episode_guard's UPDATE path); the witness expects `eh_episode_immutable`. Cause: the UPDATE-path immutable set lists `predecessor` but not `predecessor_seq`. Design: "once filled, predecessor and artifact identity never change"; the contract makes `(tenant_id, predecessor_seq)` unique and part of the predecessor snapshot. Cure: add `predecessor_seq` to that immutable set in the same shape as `predecessor` — `(OLD.predecessor_seq IS NOT NULL AND NEW.predecessor_seq IS DISTINCT FROM OLD.predecessor_seq)`. Verify by reading that no lawful path breaks: the waiting_proof→queued (`authority_bound`) branch assigns `NEW.predecessor_seq` itself AFTER the immutable check; `packages/spine/triage/handoff.py` carries one UPDATE of `emergency_handoffs` (the owner claim) that does not name predecessor_seq. Say so with path and function.

**F3.** Corrupting a staged `redirect.handoff_progress` payload (`UPDATE spine.event_staging SET payload=jsonb_set(...)`) refuses `eh_proof_immutable` (eh_staging_guard's UPDATE branch); the witness expects `eh_progress_binding`. `eh_proof_immutable` is a product-invented spelling: absent from the adopted vocabulary and witnessed by no test (grep on the module: tests 0, product 3). Cure: in eh_staging_guard's UPDATE and DELETE branches, when the guarded row's literal (OLD; or NEW on UPDATE) is `redirect.handoff_progress`, refuse with `eh_progress_binding`; every other guarded literal keeps `eh_proof_immutable`; the TRUNCATE branch keeps `eh_proof_immutable`. Do not widen or narrow WHAT is guarded — only the refusal name for progress rows changes. The fold transition (`folded` false→true with nothing else changed) stays lawful exactly as today.

**F4.** Under `SET LOCAL session_replication_role=replica`, `UPDATE spine.emergency_handoff_attempts SET episode_id=<random uuid>` refuses `eh_attempt_slot`; the witness expects `eh_attempt_immutable`. Cause: eh_attempt_guard looks the episode up by `NEW.episode_id` (absent → `eh_attempt_slot`) before the UPDATE-path immutability check. Design: "Attempts: fixed tenant/episode/index/attempt_id". Cure: for `TG_OP='UPDATE'`, evaluate the existing immutability refusal — `(to_jsonb(NEW)-permitted) IS DISTINCT FROM (to_jsonb(OLD)-permitted) OR OLD.status='observed'`, with the same `permitted` list — BEFORE the episode lookup (after `PERFORM spine.eh_context(NEW.tenant_id)`), guarded so a no-op update (`NEW IS NOT DISTINCT FROM OLD`) is still not refused. The INSERT path stays byte-identical; the locks and the rest of the UPDATE path keep their order. Whether you remove the now-redundant later copy of the check or leave it: say which and why. Do not move `eh_context` (a tenant_id mutation's refusal name is unwitnessed and out of scope).

## Method — the testing doctrine binds (red first, then green)
Command shape, from WT's root: `SPINE_TEST_WORKER=4652 python3 -B -m unittest -v <selectors>`. Exact selectors:
- `packages.spine.tests.test_governed_handoff.GovernedHandoffCutBStore.test_discovery_slots_and_origin_are_derived_and_immutable`
- `packages.spine.tests.test_governed_handoff.GovernedHandoffCutBStore.test_progress_payload_corruption_and_outer_rollback_are_observable`
- `packages.spine.tests.test_governed_handoff.GovernedHandoffCutBProofShapes.test_owner_replica_keeps_new_immutable_and_relationship_guards`

1. Before any edit: `docker ps -a --filter name=spine-intake-test-pg-4652 --format '{{.ID}}'` prints nothing; record `docker volume ls -q | wc -l`. Run the three selectors in ONE invocation on the untouched worktree; paste the three FAIL lines — your pre-cure red. (Each test class starts its own database and applies 127 migrations, ~15–20 s.)
2. Make the three cures. Minimal, additive; every branch, literal and refusal not named above stays byte-identical.
3. Re-run the three selectors → all `ok`. Then run the two whole classes `GovernedHandoffCutBStore` and `GovernedHandoffCutBProofShapes` (regression). Then, source-only and fast: `python3 -B -m unittest packages.spine.tests.test_migrations` (the comment-stripped anchors 103 ALWAYS / 63 ENABLE RLS must still hold — you add no trigger), `python3 -B -m unittest packages.spine.tests.test_tenancy_guard packages.spine.tests.test_suite_integrity`, and `python3 tools/archmap.py --check`. Paste every `Ran N tests in …` / `OK` / `FAILED` line verbatim.
4. Resource closure: `docker ps -a --filter name=spine-intake-test-pg-4652 --format '{{.ID}}'` prints nothing; `docker volume ls -q | wc -l` equals the count before your first run (db_util removes each volume with `-v`).
5. Commit locally on your branch — **no push**. Message shape (the branch's own): subject `fix: name the immutable refusals the adopted handoff interface requires`; a body paragraph naming F1, F3 and F4 in one sentence each and naming yourself (maker 4652, Claude Opus 5.5); a `Work manifest:` line with the file and its numstat; then ONE final paragraph of trailers with no blank line inside it:
```
Landing-Basis: founder 2026-09-29 · PR109 five-failure cures under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```
If any test fails after your cure for a reason you did not introduce, do not weaken it: record the exact failure and stop at that point with the report written.

## Report — write as you go, return only its path
Write `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4652/REPORT.md` (create the directory) incrementally — the pre-cure lines first, then each cure, then the runs — so a provider limit loses nothing. It carries: the tip you verified; WT path, branch, commit sha and tree sha; `git -C "<WT>" diff --numstat fa196756 HEAD`; sha256 (16 hex) of 0127 before and after; for each of F1/F3/F4: the root cause (function name), the exact hunk, the design/contract sentence it satisfies (at most 15 quoted words, with the path), the pre-cure FAIL line and the post-cure ok line, both pasted; every run's summary line verbatim; what you did not do and why; what you could not verify; the revert command; container and volume closure evidence. The ONLY thing you return is that path.
