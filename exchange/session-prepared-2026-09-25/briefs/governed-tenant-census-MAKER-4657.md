*Landed copy: 7 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4657 — path 13: move test_tenant_coherence's two measured census anchors to the 0127 catalogue

You are MAKER 4657 for the Libration AI Platform (Claude Opus 5.5; your definition pins xhigh effort — the founder asked for high; run as defined and note it). You spawn no agents. Read this whole brief before any command.

## Tier, cliff, role
T0 verification-instrument maintenance for the already-integrated fictional schema (the same species as PR-107's test_migrations anchor move); no cliff; fictional data only. Sub-agent of the accountable hand: one unit, committed locally on your own branch, reported. **No push, no pull request** (this narrows your definition's "pushes its branch").

## Basis — pin the tip, refuse if it moved
W2 = `~/.codex/worktrees/platform-landing/Libration AI Platform`. First command: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` must print `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`; otherwise STOP and write the refusal to your report. Never edit W2. Create your worktree and work ONLY there:
`git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add "~/Work/.libration-platform-worktrees/gh-tenant-census-4657" -b claude/gh-tenant-census-4657 fa196756d50c3d80d6f5aa6672aac9fabc67a08c`
Call it WT. Every git command names it; every test runs from WT's root. No `cd` in chains; no `&` chains. Two other makers (4652, 4653) work in parallel in their own worktrees on migration 0127; never read or touch theirs.

## Walls (narrowed, never widened)
- Sealed, never edited: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`.
- Never open `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs`; every search excludes them.
- Migrations 0001–0127 are not yours to touch at all. No product file changes.
- Containers: you own exactly `spine-intake-test-pg-4657` (worker id 4657; port 11158 = 5501+4657). Never touch any other container; never `pkill`.
- Scratch: only `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4657/`.

## Scope ceiling — exactly this path
`packages/spine/tests/test_tenant_coherence.py`, and inside it ONLY: the two expected integers that the discovery run below showed moved, and their movement-record prose (the assertion messages / docstring that carry the "A → B on <date>: <migration> …" history), extended in the file's own style with today's dated entry. Never the derivation, the law's predicate, a negative test, a regex, a skip, or any other assertion. The contract's path-13 sentence: "independently measured governed-FK and internal ALWAYS catalogue expectations/docs only, preserving all derivation/negative behavior."

## What the discovery run found (a claim for you to re-measure, never to copy)
A root-owned run of `packages.spine.tests.test_tenant_coherence` and `packages.spine.tests.test_rls_probe` on fa196756 (worker 86, 2026-09-29 09:55Z; saved at `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/incumbent-census-fa196756-20260929/`): `Ran 11 tests`, `FAILED (failures=2)`, both in test_tenant_coherence:
- `test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE`: `440 != 348 : the internal RI trigger count moved to 440 …`
- `test_the_TENANCY_LAW_is_NOT_VACUOUS`: `50 != 35 : the governed foreign-key count moved to 50 …`
Every other test in both modules passed — including `test_EVERY_FK_INTO_A_TENANT_SCOPED_TABLE_CARRIES_TENANCY`, so 0127's edges obey the tenancy law; only the two counts moved. The orchestrator's arithmetic, for you to confirm or refute from the catalogue: 0127 declares 24 foreign keys (the test module prints them as `HANDOFF_ACTUAL_FK_SHAPES`); 22 reference tenant-scoped tables (+4 internal RI triggers each = +88) and 2 reference the GLOBAL `spine.emergency_handoff_settings` (+2 each, referencing side only = +4), total +92 = 440; the composite tenancy-carrying edges among them number 15 = 50. Derive both from `pg_constraint`/`pg_trigger` in your own container (the tests' own queries are the definitions) and from the `REFERENCES` clauses of 0127, and write the reason the way the file's earlier entries do — which migration, which edges, why +4 or +2 per edge.

## Method — red first, then green
Command shape, from WT's root: `SPINE_TEST_WORKER=4657 python3 -B -m unittest -v packages.spine.tests.test_tenant_coherence packages.spine.tests.test_rls_probe`.
1. `docker ps -a --filter name=spine-intake-test-pg-4657 --format '{{.ID}}'` prints nothing; record `docker volume ls -q | wc -l`. Run both modules on the untouched worktree; paste the two `AssertionError` first lines (with the measured numbers — the test's own output is the measurement) and the `Ran … / FAILED` lines.
2. Edit the two integers and extend the two movement records with today's dated entry and its reason (edges named, arithmetic shown). Read back the whole span you edited from the top of its paragraph (THE_HANDOFF §3.15): the sentence that announces a population changes with it.
3. Re-run both modules → `OK`. Then `python3 -B -m unittest packages.spine.tests.test_suite_integrity` and `python3 tools/archmap.py --check`. Paste every summary line verbatim.
4. Resource closure: the container filter prints nothing; the volume count matches the one before your first run.
5. Commit locally, no push. Subject `test: move the tenant-coherence census anchors to the measured 0127 catalogue`; body: what moved, from what to what, the reason in one sentence each, and yourself (maker 4657, Claude Opus 5.5); `Work manifest:` with the numstat; then ONE final trailer paragraph with no blank line inside:
```
Landing-Basis: founder 2026-09-29 · PR111 path-13 census reconciliation under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```

## Report — write as you go, return only its path
`/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4657/REPORT.md`, incrementally: the tip verified; WT/branch/commit/tree; numstat; sha256 (16 hex) of the file before and after; the two measured numbers with the command/query that produced each; the FK enumeration behind the arithmetic (table, referenced table, columns, tenant-scoped or global); the exact hunks; the pre-edit FAIL lines and post-edit OK lines pasted; every run's summary line; what you did not do and why; what you could not verify; the revert command; container and volume closure evidence. Read `exchange/THE_HANDOFF.md` §3.14–§3.18, §8 and §8.8 in WT before writing record lines. The ONLY thing you return is that path.
