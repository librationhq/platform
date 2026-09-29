*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4668 — the human-act census meets 0127's two card-free artifact literals: tooth one drives them, tooth two registers their reader (PR-120)

You are MAKER 4668 for the Libration AI Platform (Claude Opus 5.5; your definition pins xhigh effort — the founder asked for high; run as defined and note it). You spawn no agents. Read this whole brief before any command.

## Tier, cliff, role
T0/T1 instrument extension in the census's own shape; no product, migration or fold change; no cliff; fictional data only. Sub-agent of the accountable hand: one unit, committed locally on your own branch, reported. **No push, no pull request.** You extend a test; you never weaken one: no skip, no exclusion list, no loosened assertion, no `expectedFailure`.

## Basis — pin the tip, refuse if it moved
W2 = `~/.codex/worktrees/platform-landing/Libration AI Platform`. First command: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` must print `f5c4a84db8a5d7e285c543225e583c67eb68f730`; otherwise STOP and write the refusal. Never edit W2. Create your worktree and work ONLY there:
`git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add "~/Work/.libration-platform-worktrees/gh-human-act-census-4668" -b claude/gh-human-act-census-4668 f5c4a84db8a5d7e285c543225e583c67eb68f730`
Call it WT. Every git command names it; every test runs from WT's root (`env -C "<WT>" …`; no `cd` in chains; no `&` chains). Other makers work in parallel in their own worktrees on other files (one of them renames a parameter in `console_api.py`); never read or touch theirs.

## Walls (narrowed, never widened)
- Sealed, never edited: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`.
- Never open `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs`.
- **Exactly one path: `packages/spine/tests/test_human_act_actor.py`.** No product file, no migration, no `store/fold.py`, no other test. If the census cannot be extended honestly without one of those, STOP and report the exact obstacle.
- Containers: exactly `spine-intake-test-pg-4668` (worker id 4668; port 5501+4668 — compute it). Never touch any other container; never `pkill`.
- Scratch: only `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4668/`.

## Read first, whole
`packages/spine/tests/test_human_act_actor.py` (its header, `MIXED_ACTOR_LITERALS`, `HUMAN_ACTOR_SITES`, `_HUMAN_ACT_PAYLOADS`, the fixture, `_card`/`_stage`/`_sealed`, both teeth and their docstrings — the registry comments are the voice you write in); `packages/spine/store/fold.py` (`HUMAN_ACT_LITERALS` :82–84 and the refusal it produces); `db/migrations/0127_governed_emergency_handoff.sql` — `eh_artifact_shape` (:1609–1624), `eh_staging_guard`'s ELSE arm (:1671–1675: it strips `_actor` before the shape check, so a row without its human is ADMITTED to staging and left to the fold), `card_scope`'s arm (:1849–1850), the two producers `INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(NEW.tenant_id,NULL,'emergency_handoff.artifact_ratified',NEW.ratification_proof)` (:653–654) and the revoked twin (:676–677) with the triggers that fire them, `eh_artifact_proof` (:292–316), and the ratify/revoke request shapes `packages/spine/triage/handoff.py::ratify_artifact` (:249) / `revoke_artifact` (:287) with `_start` (:189–201: the tenant must be fictional) and what `operator` must carry (:208, :740; the console's `WitnessedOperator`); the governed module's own fixtures for a ratified artifact (`packages/spine/tests/test_governed_handoff.py`: `handoff_ratify` and the tenant seeding it relies on — read, do not import unless it is clean to do so, and say which); `exchange/THE_HANDOFF.md` §3.14–§3.18, §8, §8.8; `exchange/TESTING_DOCTRINE.md`.

## The two failures at f5c4a84d (re-establish them yourself; red first)
`env -C "<WT>" SPINE_TEST_WORKER=4668 python3 -B -m unittest -v packages.spine.tests.test_human_act_actor` → `Ran 10 tests / FAILED (failures=1, errors=1)`:
- **Tooth one** `test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one`: `KeyError: 'emergency_handoff.artifact_ratified'` at `_HUMAN_ACT_PAYLOADS[literal]`.
- **Tooth two** `test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED`: the AST sweep finds `triage/handoff.py` (two `"human"` constants) and `HUMAN_ACTOR_SITES` does not list it.

## The cure — in the census's own shape
**Tooth two.** `HUMAN_ACTOR_SITES` gains `"triage/handoff.py": (<n>, ("emergency_handoff.artifact_ratified", "emergency_handoff.artifact_revoked"))` where `<n>` is the AST count you re-derive (the root counted 2: `_proof_status`'s comparisons at :355 and :381 — a READER of the sealed proof, not a producer). The comment, in the registry's voice, says exactly that and names the real producer: 0127's own SQL stages both facts card-free with the ratifying human's `_actor` carried in `ratification_proof` (:653–654, :676–677), which a Python sweep cannot see — the docstring's own class D — so the literals are listed by hand; their human is held by `fold.py`'s `HUMAN_ACT_LITERALS` at the fold and by `eh_artifact_proof`, which refuses a proof whose actor is not the ratifying human as authority. Verify the third assertion (both literals classified) and the closed-table assertion hold.

**Tooth one.** `_HUMAN_ACT_PAYLOADS` gains both literals, and the tooth gains a **card-free arm** for literals whose shape is card-free (derive the set from 0127's `card_scope` arm — exactly these two — and say so in a comment; do not hard-code it as a magic exclusion). The generic `_stage(card, …)` cannot drive them: `card_scope` and `eh_artifact_shape` require `card_id IS NULL`, `scope='tenant'`, `schema='emergency-handoff/v1'`, `simulation=true`, a real `spine.emergency_handoff_artifacts` row (and, for `artifact_revoked`, a `spine.emergency_handoff_revocations` row) whose derived payload equals the staged one. So the arm builds the real rows through the production path — `ratify_artifact(conn, tenant_id=T, operator=<a fictional operator object carrying what :208/:740 read>, body=<the ratify body :249 requires>)` and `revoke_artifact(…)` — on the module's tenant `T` (make sure the fixture marks it fictional as `_start` requires; extend the module's OWN seeding if it does not — still this one file). Then, per literal:
- **with its human:** 0127's producer has already staged the fact with `_actor = {"type":"human","ref": <the ratifying handle>}`; `fold_staging(self.conn, tenant_id=T)` → `{"sealed": 1, "quarantined": 0}` (count exactly what else is pending for T at that moment and drive the arm so the counts are exact — say how), and a card-free read (`card_id IS NULL AND literal=%s`) shows `(literal, "human", <handle>)`;
- **without its human:** stage a copy of the same payload with `_actor` removed, card-free, through `spine.event_staging` — the staging guard admits it (:1671–1675) — then `fold_staging` → `{"sealed": 0, "quarantined": 1}` and the quarantine reason `human-act literal without its human: <literal>`.
The legs may run in that order for these two literals (the producer stages the human leg first); say so where the generic loop's order is the other way, and keep the generic loop byte-identical for every incumbent literal. Every assertion is exact; a leg that cannot be driven is a named `self.fail` with the obstacle, never a skip — and then STOP and report before committing.

## Method — red first, then green
1. Pre-state: your container filter prints nothing; per-volume owners recorded by id.
2. Red: the whole module on the untouched worktree → paste both failure blocks and the summary.
3. Edit. Paste the exact hunks.
4. Green: the whole module → `OK` (paste every line; the test count may rise if you add a method — say so); `env -C "<WT>" SPINE_TEST_WORKER=4668 python3 -B -m unittest packages.spine.tests.test_suite_integrity` → OK; `python3 -B tools/archmap.py --check` → 0 (the map lists test modules, not methods).
5. **σ, the doctrine's mutation check** (scratch only, restored before the commit): (a) remove `"emergency_handoff.artifact_ratified"` from `HUMAN_ACT_LITERALS` in a scratch copy — tooth two must red (name the assertion); (b) stage the no-human copy with `_actor = {"type":"system_job","ref":"x"}` instead of no actor — the fold must still quarantine (paste). Restore; re-run green.
6. Closure: container absent; per-volume listing shows none of yours (by id).
7. Commit locally, no push. Subject `test: the human-act census drives 0127's two card-free artifact literals and registers their reader`; body: both failures, the registry entry and its reasoning, the card-free arm and how the counts are made exact, the σ results, and yourself (maker 4668, Claude Opus 5.5); `Work manifest:` numstat; ONE final trailer paragraph, no blank line inside:
```
Landing-Basis: founder 2026-09-29 · PR120 human-act census extension under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```

## Report
`/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4668/REPORT.md`: tip; WT/branch/commit/tree; numstat; sha256 (16 hex) before/after; the red pasted; the AST count with its command; the hunks; every run's summary line and exit code; the σ results; what you did not do; what you could not verify; the revert command; closure. Read `exchange/THE_HANDOFF.md` §3.14–§3.18, §8 and §8.8 in WT first. If the harness refuses the report file, return the whole report as your final message text — never route around the refusal. Otherwise return ONLY the path.
