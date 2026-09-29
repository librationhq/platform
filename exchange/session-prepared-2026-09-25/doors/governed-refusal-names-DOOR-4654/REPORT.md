*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# DOOR 4654 — maker 4652's unit: named-refusal cures F1, F3, F4 in migration 0127

*Complete, 2026-09-29. Written incrementally; the verdict sections are at the end. Every figure carries its command; the logs named are under `4654/`.*

- Door: 4654, Claude Opus 5.5. My agent definition pins xhigh effort; the founder asked for high. I ran as defined.
- Under review: commit `76248232ce807a29b620b44143568dffde0055f6`, tree `3335a012ff31d702be6dd3aefd03f845aa28a1b3`, branch `claude/gh-refusal-names-4652`, WT `~/Work/.libration-platform-worktrees/gh-refusal-names-4652`, parent `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`.
- Basis check: `git -C <WT> rev-parse HEAD` printed `76248232ce807a29b620b44143568dffde0055f6`. `rev-parse HEAD^{tree}` printed `3335a012ff31d702be6dd3aefd03f845aa28a1b3`. `status --porcelain` printed nothing (exit 0).
- Docker baseline (15:38:00 IST, from `date`): `docker ps -a --filter name=spine-intake-test-pg-4654` printed nothing. `docker volume ls -q | wc -l` printed `8`. I saved the names to `4654/vols-before.txt`.

## Item 2 — Shape

- `git -C <WT> diff --numstat fa196756 HEAD` printed one line: `12	5	db/migrations/0127_governed_emergency_handoff.sql`. `git diff --stat fa196756 HEAD` printed `1 file changed, 12 insertions(+), 5 deletions(-)`.
- `git -C <WT> diff --quiet fa196756 HEAD -- <p>`, one path at a time, printed `exit=0` for all 19 of these paths:
  - the 12 in `tools/session.py:108` `SEALED`: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`;
  - `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `CLAUDE.md`;
  - `packages/spine/worker.py`, `packages/spine/triage/release.py`, `packages/spine/paging.py`, and the whole directory `packages/spine/tests`.
- Migrations 0001–0126: I looped `diff --quiet` over every file `git ls-tree fa196756 db/migrations/` names with a number from 0001 to 0126. It printed `files=126 nonidentical=0`; the first was `0001_tenants_and_rls.sql`, the last `0126_stored_terminal_holds.sql`. `db/migrations/` holds 127 entries at both fa196756 and HEAD.
- 0127, 16 hex characters of sha256: `git show fa196756:…` gives `df1eb67edb4c1e2c` (1927 lines) and `git show HEAD:…` gives `cba584e7dabe48d4` (1934 lines). Both match the maker's figures.
- The file on disk also hashes `cba584e7dabe48d4`; `git hash-object` on it equals HEAD's blob, `2cb387476cbba6b63ce147926c0e4f0b72798c91`. So the maker's two temporary swaps of the pristine bytes left nothing behind.
- `archmap --check`: see A1. It does not exit 0.

## Item 4 — Red, then green, re-run by me with worker 4654

- **Green at HEAD.** Run from WT's root (`env -C <WT> SPINE_TEST_WORKER=4654 python3 -B -m unittest -v <the three selectors>`); exit 0. Log: `4654/run1-head-three.log`.
  - `test_discovery_slots_and_origin_are_derived_and_immutable (…GovernedHandoffCutBStore…) ... ok`
  - `test_progress_payload_corruption_and_outer_rollback_are_observable (…GovernedHandoffCutBStore…) ... ok`
  - `test_owner_replica_keeps_new_immutable_and_relationship_guards (…GovernedHandoffCutBProofShapes…) ... ok`
  - `Ran 3 tests in 34.341s` / `OK`
- **Red at fa196756.** The same command, run from the root of the detached worktree `acceptance-fa196756`; exit 1. Log: `4654/run2-fa196756-three.log`.
  - Before the run I checked it read-only. `rev-parse HEAD` printed `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`. `git --no-optional-locks status --porcelain` printed nothing. Its 0127 blob is `b1ccbf5a03719fc79692356c078175e1a6724983`, which is fa196756's.
  - Its `test_governed_handoff.py` blob, `15f4b86156a51c671bf4292ae45dd3feead676eb`, is the same blob as HEAD's. So the witness bytes are identical on both legs and only the migration differs. (`db_util.REPO` is `Path(__file__).parents[3]`, so each run applies its own checkout's migrations.)
  - `…(assignment='predecessor_seq=predecessor_seq+1') ... FAIL` / `AssertionError: 'eh_episode_transition' != 'eh_episode_immutable'`
  - `test_progress_payload_corruption_and_outer_rollback_are_observable (…) ... FAIL` / `AssertionError: 'eh_proof_immutable' != 'eh_progress_binding'`
  - `test_owner_replica_keeps_new_immutable_and_relationship_guards (…) ... FAIL` / `AssertionError: 'eh_attempt_slot' != 'eh_attempt_immutable'`
  - `Ran 3 tests in 34.468s` / `FAILED (failures=3)`
  - After the run the worktree's `status --porcelain` still prints 0 lines and HEAD is unchanged. I wrote no file there.

## Item 1 — The maker's own disclosures, re-derived

Each line gives the maker's claim, then what the bytes say.

- **"Only 0127 changed; no test file and no sealed file touched."** Confirmed. See item 2: the whole-commit `--stat` names one file, `diff --quiet -- packages/spine/tests` exits 0, and all 15 sealed or walled paths exit 0.
- **"The INSERT path of `eh_attempt_guard` is byte-identical; it now evaluates one extra condition that is always false."** Confirmed.
  - I extracted the function at both commits and compared the `IF TG_OP='INSERT' THEN` … `ELSE` span. It is 28 lines, and `cmp` exits 0.
  - On INSERT the new guard `IF TG_OP='UPDATE' AND NEW IS DISTINCT FROM OLD` is false.
  - Every INSERT the regression classes drive (for example `_prepare`) passed at HEAD (item 6).
- **"Nothing assigns NEW between the two points on the UPDATE path, so the later copy could never refuse what the early copy let through."** Confirmed by reading and by a command.
  - On the UPDATE path, 0127:1036–1041 assign only `e` and `initial`. `awk 'NR>=1036 && NR<=1070'` with a grep for `(NEW|OLD).x :=`, excluding the INSERT-only span 1042–1068, printed nothing.
  - `permitted` appears only in the declaration (0127:1024) and the moved check (0127:1032–1033).
  - The UPDATE tail after `ELSE`, with the three removed lines filtered out, is `cmp`-identical to HEAD's tail (exit 0).
- **"`eh_context` stays where it was; lock order unchanged."** Confirmed. `eh_context` is still 0127:1028, first after the DELETE refusal. The UPDATE path still locks `cards` (1038), then `emergency_handoffs` (1039), then the outbox (1071); those lines are unchanged.
- **"Lawful paths unaffected (F1)."** Confirmed for every in-tree writer, with one tightening the maker did not name (A3).
  - `git grep -n -E "UPDATE +(spine\.)?emergency_handoffs( |$)" HEAD -- . ':!sheets' ':!exchange' …` finds three SQL writers: 0127:747 (the `eh_stage_capture` mirror), 0127:1448 and 0127:1462 (`eh_existing_fact_mirror`). It finds one product Python writer, `packages/spine/triage/handoff.py:763`, the owner claim, which sets only `owner_operator_id,claim_request`. The rest are test files.
  - None of these names `predecessor_seq`. `git grep -n predecessor_seq` finds its only assignments at 0127:775 and 0127:783 (INSERT) and 0127:885 (`authority_bound`, after the immutable check at 0127:807–816).
- **The "could not verify" items.** I have now established three of them at runtime (item 5, probes d and a2):
  - DELETE of a progress row refuses `eh_progress_binding`;
  - `emergency_handoff.artifact_ratified` keeps `eh_proof_immutable` on DELETE, UPDATE and TRUNCATE;
  - `authority_bound` runs with `predecessor_seq` already filled.
  - The other guarded literals (`artifact_revoked`, governed `contact_attempted`, `page.*`) keeping `eh_proof_immutable` stays established by reading only; see Could not verify.
- **The maker's raw logs.** Each carries the summary line the maker reported:
  - `run2-precure.log`: `Ran 3 tests in 34.143s` / `FAILED (failures=3)` with the three AssertionErrors;
  - `run3-postcure.log`: `Ran 3 tests in 35.545s` / `OK`;
  - `run4-classes.log`: `Ran 21 tests in 90.295s` / `FAILED (failures=1)`, line 1111;
  - `run5-f2-pristine.log`: `Ran 1 test in 17.096s` / `FAILED (failures=1)`;
  - `run6-migrations.log`: `Ran 10 tests in 0.411s` / `OK`;
  - `run7-tenancy-integrity.log`: `Ran 17 tests in 54.089s` / `OK`;
  - `run1-precure.log`: the disclosed slip, three `ModuleNotFoundError` and `FAILED (errors=3)`.
  - The maker's `archmap.cured.md` is byte-equal to my own regeneration at HEAD (`cmp` exit 0).
- **"Temporary swaps restored."** Confirmed. The on-disk 0127 equals HEAD's blob `2cb38747…` (item 2), and `status --porcelain` is empty.
- **"Volumes 6 → 8, the +2 belonging to workers 4653 and 85."** Not re-derivable now; that is past daemon state. See Could not verify.

## Item 3 — The three cures, each against its adjudication

- **F1, `spine.eh_episode_guard`.**
  - The added line, 0127:812, is `OR (OLD.predecessor_seq IS NOT NULL AND NEW.predecessor_seq IS DISTINCT FROM OLD.predecessor_seq)`. Its shape is character for character that of the `predecessor` clause at 0127:811, with the column renamed.
  - It sits inside the UPDATE immutable disjunction (0127:807–816), which refuses `eh_episode_immutable` before the first transition branch (0127:817 onward).
  - It is the only change in the function: 214 lines became 215. The `awk` per-function line count, and the whole diff's single hunk in this function, show it.
  - Basis: GUARD-DESIGN.md:22 says "once filled, predecessor and artifact identity never change". CONTRACT-4650.md:43 (§3) makes `(tenant_id,predecessor_seq)` unique and part of the snapshot, and 0127:169 declares `UNIQUE(tenant_id,predecessor_seq)`. PRESUMED_RULINGS.md:1270 (PR-109) prescribes exactly this.
- **F3, `spine.eh_staging_guard`.**
  - Only the argument of the two `eh_refuse` calls changed: DELETE at 0127:1611–1612, UPDATE at 0127:1615–1616. The DELETE arm reads `CASE WHEN OLD.literal='redirect.handoff_progress' THEN 'eh_progress_binding' ELSE 'eh_proof_immutable' END`. The UPDATE arm also tests `NEW.literal`.
  - The guarding predicates are unchanged: the `guarded_old` and `guarded_new` computations (0127:1605–1610), the UPDATE condition with the fold carve-out (0127:1614), and the TRUNCATE branch (0127:1599–1604).
  - `literal` is `NOT NULL` (0002_sealed_store.sql, `CREATE TABLE spine.event_staging`), so the CASE always yields a non-null name. `eh_refuse` (0127:253–254) raises 23514 unconditionally with `CONSTRAINT=n`.
  - Only `eh_staging_guard` fires on `event_staging` row UPDATE/DELETE: `git grep "ON +spine\.event_staging"` over `db/migrations` finds triggers only at 0127:1875, 1877 and 1879. So nothing shadows the DELETE arm.
  - The fold stays lawful. My probe measured `D_FOLD unfolded_before 1 unfolded_after 0` at both commits, through `fold_staging`. Basis: SOURCE-INTERFACES.md:49 lists `eh_progress_binding`; PR-109 keeps `eh_proof_immutable` for the other guarded proofs.
- **F4, `spine.eh_attempt_guard`.**
  - The new block, 0127:1031–1035, is `IF TG_OP='UPDATE' AND NEW IS DISTINCT FROM OLD THEN` with the same `permitted` list and the same predicate. It sits after `eh_context` (0127:1028) and before the episode lookup (0127:1036).
  - The later copy, formerly after the no-op `RETURN` in the ELSE branch, is removed. The rest is byte-identical, per the item 1 `cmp` checks.
  - A no-op update is not refused: probe b measured rowcount 1 on 8 same-value UPDATEs, with and without replica. Basis: GUARD-DESIGN.md:23 says "fixed tenant/episode/index/attempt_id and complete canonical request bytes/hash"; PR-109 prescribes the move.
  - One further point, from my reading of PostgreSQL semantics rather than a measurement: the early check reads only `NEW` and `OLD`. `OLD` in a BEFORE ROW trigger is the row version the UPDATE has already locked. So judging it before the card and episode locks creates no read-then-act gap.

## Item 5 — Attacks, driven by me

Method: a scratch module, `4654/door4654_attacks.py`, outside every worktree. It subclasses `GovernedHandoffCutBStore` to reuse its real fixture; only its `test_door_*` selectors run. I ran it with `SPINE_TEST_WORKER=4654` from WT's root (HEAD) and from `acceptance-fa196756` (the pre-cure contrast). `PYTHONPATH` held only the scratch directory. From the detached worktree, `db_util.REPO` printed `…/acceptance-fa196756 spine-intake-test-pg-4654 10155`.
- HEAD, five probes (`4654/run3-head-attacks.log`): `Ran 5 tests in 17.913s` / `OK`.
- fa196756, the same five (`4654/run4-fa196756-attacks.log`): `Ran 5 tests in 17.682s` / `FAILED (failures=8)`. Every failure is a name mismatch at a cured site.
- **(a) A lawful `waiting_proof→queued` still binds `predecessor_seq`.**
  - The existing witness `GovernedHandoffCutBRemaining.test_awaiting_fold_then_actual_source_and_ambiguous_wrong_link_refusals` drives this UPDATE (test file line 2294). At HEAD it gives `... ok` / `Ran 1 test in 17.316s` / `OK` (`4654/run7-head-authority-bound-witness.log`). It does not assert the bound value, so my probe does.
  - Probe a1, from NULL: `A1_BEFORE {"phase": "waiting_proof", …, "predecessor_seq": null}` became `A1_AFTER {"phase": "queued", "predecessor_seq": 4, "predecessor.seq": 4, "events_seq": [4], "last_op": "authority_bound"}`.
  - Probe a2, already filled (ratified after the fold, so the proof is pending): `A2_BEFORE … "predecessor_seq": 3` became `A2_AFTER {"phase": "queued", "predecessor_seq": 3, "last_op": "authority_bound"}`. After that, a direct `predecessor_seq+1` and a direct `predecessor_seq=NULL` each refuse `('23514', 'eh_episode_immutable')` at HEAD. At fa196756 the `+1` refused `('23514', 'eh_episode_transition')`.
  - Probe a3 (`4654/run10-head-a3.log`, `4654/run11-fa196756-a3.log`): a caller-supplied `predecessor_seq=predecessor_seq+1000` inside the lawful `phase='queued'` UPDATE refuses `eh_episode_immutable` at HEAD and was ACCEPTED at fa196756 (`A3_CALLER_SEQ None`). See A3.
- **(b) A same-values UPDATE of an attempt is not refused.** Assignments `episode_id=episode_id`, `lookup_observations=lookup_observations`, `status=status` and `tenant_id=tenant_id`, each under `session_replication_role=replica` and without it. All 8 gave `rowcount 1` and no refusal at both commits. The attempt row and the fact count were unchanged afterwards.
- **(c) `episode_id` moved to an EXISTING other episode.** A fixture path existed, so this was run rather than reasoned. At HEAD all 12 cases refuse `('23514', 'eh_attempt_immutable')`, with and without replica: `episode_id` to the existing other episode, `episode_id` to a random uuid, `contact_index=1`, `request_sha256`, `attempt_id`, and `expected_store_uuid`. At fa196756 the random-uuid move refused `eh_attempt_slot` in both modes; the other 10 refused `eh_attempt_immutable`, including the existing-episode move. So the cure changes the name only for the missing-episode case, as designed.
- **(d) The staging guard's names, HEAD against fa196756.**
  - DELETE progress: `eh_progress_binding` (was `eh_proof_immutable`).
  - DELETE `artifact_ratified`: `eh_proof_immutable` (unchanged).
  - UPDATE `artifact_ratified` payload: `eh_proof_immutable` (unchanged).
  - UPDATE `artifact_ratified` folded→false: `eh_proof_immutable` (unchanged).
  - UPDATE progress payload: `eh_progress_binding` (was `eh_proof_immutable`).
  - UPDATE progress literal→`redirect.contact_attempted`: `eh_progress_binding` (was `eh_proof_immutable`).
  - UPDATE `artifact_ratified` literal→`redirect.handoff_progress`, the NEW-side routing: `eh_progress_binding` (was `eh_proof_immutable`).
  - `TRUNCATE spine.event_staging`: `eh_proof_immutable` (unchanged).
  - Progress folded→false after the fold: `eh_progress_binding` (was `eh_proof_immutable`).
  - Not widened: DELETE of the unguarded member-web `redirect.contact_attempted` row passed at both commits (`D_UNGUARDED_DELETE None`, rolled back).
- **(e) Source census.** `python3 -B -m unittest -v packages.spine.tests.test_migrations` at HEAD gave `Ran 10 tests in 0.438s` / `OK` (`4654/run8-head-migrations.log`). Counts in 0127, before and after, by `grep -c`: `CREATE TRIGGER` 29/29, `CREATE CONSTRAINT TRIGGER` 7/7, `ENABLE ALWAYS TRIGGER` 36/36, `ENABLE ROW LEVEL SECURITY` 7/7, `CREATE FUNCTION` 50/50, `CREATE TABLE` 8/8, `CREATE POLICY` 7/7.
- **(f) Tenancy guard and suite integrity.** `SPINE_TEST_WORKER=4654 python3 -B -m unittest packages.spine.tests.test_tenancy_guard packages.spine.tests.test_suite_integrity` at HEAD: `Ran 17 tests in 50.548s` / `OK` (`4654/run9-head-tenancy-integrity.log`).

## Item 6 — Regression: the two whole classes

- HEAD (`4654/run5-head-classes.log`): `Ran 21 tests in 86.195s` / `FAILED (failures=1)`, 20 `ok` verdicts by `grep -c`. The one failure is `test_cancelled_is_terminal_after_real_revocation_of_unentered_pending`, line 1111, `AssertionError: 'pending' != 'cancelled'`.
- fa196756 (`4654/run6-fa196756-classes.log`): `Ran 21 tests in 87.312s` / `FAILED (failures=4)`, 17 `ok`. The failures are the same F2 test (same line 1111, same assertion) plus the three witnesses.
- So HEAD's failing set is exactly fa196756's minus the three witnesses. The cure introduced no new failure (A2).

## Item 7 — Bypass enumeration

- Command: `grep -o "eh_refuse('[a-z_]*')" <0127> | sort | uniq -c`, over `git show fa196756:` and `git show HEAD:`.
  - fa196756: 116 literal calls in 26 spellings (`… | sort -u | wc -l` prints 26 at both commits).
  - HEAD: 114 literal calls.
- Every spelling's count is identical except `eh_proof_immutable`, 3 → 1 (the TRUNCATE literal).
  - `eh_attempt_immutable` stays at 2: the DELETE site plus the moved UPDATE site.
  - `eh_progress_binding` stays at 10 literal calls.
- The two remaining call sites are the new non-literal form `eh_refuse(CASE … END)` at 0127:1611 and 0127:1615 (`grep -n "eh_refuse([^']"`). All `eh_refuse(` occurrences: 117 before and 117 after, the definition included. So the call-site count is unchanged: 116 → 114 + 2.
- **Did any check weaken, skip, or acquire a bypass? No.**
  - F3 changes names only; every guarding predicate is byte-identical.
  - F4 moves a refusal earlier with the identical predicate, and its no-op guard is the exact negation of the old early return. The set of accepted attempt UPDATEs is unchanged: of the two ways the old path could bypass the check, the no-op was already exempt and the missing episode was already refused.
  - F1 widens one refusal predicate, a tightening measured in probe a3.
  - The probe contrast above shows every operation refused, or allowed, identically at fa196756 and HEAD, except a3, which moved from accepted to refused.

## Item 8 — The commit

- `git log -1 --format=%B`, read with `cat -vet`:
  - the subject `fix: name the immutable refusals the adopted handoff interface requires`;
  - a body naming F1, F3 and F4 one sentence each and ending "Made by maker 4652, Claude Opus 5.5.";
  - `Work manifest: db/migrations/0127_governed_emergency_handoff.sql 12 5 (git diff --numstat)`;
  - one final paragraph of four trailer lines, no blank line inside.
- `git -C <WT> interpret-trailers --parse` over that message (exit 0):
  ```
  Landing-Basis: founder 2026-09-29 · PR109 five-failure cures under live continuation
  Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```
- The second `Co-Authored-By` is the maker's disclosed addition. `evals/check_landing.py:190` makes only `landing-basis` singular, so the repetition is lawful. The parent is `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`. The author and committer are the repository's configured git identity; I do not reproduce the address.

## Item 9 — Resource closure

- `docker ps -a --filter name=spine-intake-test-pg-4654` printed nothing at 15:38:00 (before), 15:51:37 and 15:53:20 IST (after my last run). All times are from `date`.
- Volumes: 8 before (15:38:00), 8 at 15:51:37, 7 at 15:53:20.
  - The name sets (`4654/vols-before.txt`, `vols-after.txt`, `vols-final.txt`, via `comm`) show one arrival at 15:51:37, `0e86b7b1…`. `docker ps -a --filter volume=` attributes it to `spine-intake-test-pg-4653` ("Up 23 seconds"); it was gone by 15:53:20.
  - One departure, `e54270e7…`, was in the baseline while my container did not exist, so it was never mine.
  - No volume of mine remains. The count equality the brief asks for is not met, 8 against 7, for reasons outside my runs (A6).
- I touched no other container. `spine-intake-test-pg-85` (the root-owned acceptance in `acceptance-fa196756`, per PR-110 at PRESUMED_RULINGS.md:1281), 4653, 1019 and 732 were only listed, never acted on.

## The door's own conduct

- **A slip.** One read-only command piped `cat -A` (GNU-only; it fails on macOS) into `head`, so its failure was hidden behind `head`'s exit 0. It printed nothing and decided nothing. I re-read the message with `cat -vet`, exit 0. It is disclosed here because §3.19's lesson covers it.
- **Runs in the detached worktree.** I ran unittest in `acceptance-fa196756` while the root-owned acceptance may have been running there.
  - I used only my own worker id, container and port, `python3 -B`, and a `PYTHONPATH` pointing outside the tree.
  - `git --no-optional-locks status --porcelain` printed 0 lines there before and after every run, and HEAD stayed `fa196756…`. I did not use plain `git status`, because it can refresh that worktree's index.
- Nothing was written in either worktree; the maker's worktree also shows 0 porcelain lines and HEAD `76248232…` at the end. No `git stash`, no `cd` in a chain, no `&`.

## BLOCKING

**None.**

## Advisory

- **A1. `python3 tools/archmap.py --check` exits 1, at HEAD and at fa196756 alike.** The brief's item 2 asks for exit 0; that is not met, but this unit did not cause it.
  - Both commits print `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 15` / `committed: **96 modules · 455 public symbols**` / `generated: **97 modules · 474 public symbols**`.
  - Both regenerations are byte-equal (`cmp` exit 0), and `ARCHITECTURE_MAP.md` is unchanged by the commit (`diff --quiet` exit 0). `--check` is read-only (`tools/archmap.py` `main`).
  - The orchestrator's integration regeneration cures it, as the dispatch states.
- **A2. F2's `test_cancelled_is_terminal_after_real_revocation_of_unentered_pending` fails identically at both commits.** Both show line 1111, `AssertionError: 'pending' != 'cancelled'` (item 6). It is maker 4653's unit and not a finding against this one.
- **A3. F1 refuses more than the three witnesses show, and the commit body does not say so.** Measured by probe a3:
  - Before the cure, an `UPDATE … SET phase='queued',manual_reason=NULL,predecessor_seq=<other>` on a `waiting_proof` episode with a filled seq was ACCEPTED at fa196756. The branch's own assignment at 0127:885 then silently discarded the caller's value.
  - It now refuses `eh_episode_immutable` at HEAD. That is the treatment `predecessor` already had (0127:811), and it matches GUARD-DESIGN.md:22 and PR-109.
  - No in-tree caller supplies `predecessor_seq` on UPDATE; the grep in item 1 finds only 0127's own INSERT and `authority_bound` assignments, plus test lines.
  - So "lawful paths still work" holds for every real writer. The orchestrator may still want this refusal of previously accepted input named in the record.
- **A4. Several cured behaviours are established only by my scratch probe; no in-tree witness covers them.**
  - The unwitnessed behaviours are:
    - the DELETE arm's `eh_progress_binding`;
    - the NEW-side routing (a guarded non-progress row updated to `redirect.handoff_progress`);
    - `authority_bound` with a filled `predecessor_seq`;
    - same-value attempt UPDATEs under replica;
    - `episode_id` moved to an existing episode;
    - the three surviving `eh_proof_immutable` sites (TRUNCATE and the two ELSE arms), which PR-109 records as "a disclosed product spelling with no adopted-vocabulary entry and no witness".
  - The three witnesses cover the UPDATE path of each cure only.
  - Under ruling 99 no test is written after the fact to decorate code. I record this so that no reader takes the three witnesses as covering these paths. Whether any becomes a named witness is the orchestrator's call.
- **A5. Pre-existing, restated from the maker in its own hedge.** `authority_bound` reassigns `predecessor` and `predecessor_seq` at 0127:885, after the immutable check at 0127:807–816. The branch's `permitted_columns` (0127:876) lists both, so the branch's own assignment is never re-checked against a filled value.
  - In my probe a2 the value stayed 3 → 3.
  - Maker's words: "I have not established whether the source value can actually differ at that point." Neither have I.
  - It is out of this unit's scope and is the same for both columns.
- **A6. The brief's closure test, "volume count before equals after", cannot be judged by a count on a shared daemon.** My counts were 8 → 8 → 7. Every change was another worker's (item 9), and the name-set comparison with `comm` plus `docker ps --filter volume=` is what establishes that none was mine. A future brief might ask for that comparison instead of a count.

## Could not verify

- Whether the founder's word of 2026-09-29 covers this landing, as the trailer `Landing-Basis: founder 2026-09-29 · PR109 five-failure cures under live continuation` claims.
  - The line was prescribed verbatim by the maker's brief.
  - PR-109 (PRESUMED_RULINGS.md:1270) is recorded as an "Assumed decision".
  - I verified only the trailer's shape and parse.
- That the guarded literals I did not drive at runtime keep `eh_proof_immutable`: `emergency_handoff.artifact_revoked`, governed `redirect.contact_attempted`, and `page.sent/acknowledged/stale_escalated` with `subject_kind='emergency_handoff'`. This is established by reading only: both CASE expressions route only `redirect.handoff_progress` to `eh_progress_binding`.
- The maker's volume history (6 → 8, attributed to workers 4653 and 85): past daemon state I cannot re-observe.
- Whether `spine.eh_predecessor` can return a different seq at `authority_bound` time for an episode whose seq is already filled (A5).
- Behaviour of F4's earlier refusal under concurrent sessions. My argument that no read-then-act gap opens rests on PostgreSQL's BEFORE ROW trigger semantics, not on a concurrent measurement.
- The rest of `test_governed_handoff.py` beyond the two regression classes and the one `GovernedHandoffCutBRemaining` method named in item 5, and the full oracle. Neither was in my mandate, and the full oracle is outside my never-line.
- Effort: my agent definition pins xhigh; the founder asked for high. I ran as defined.

SAFE
