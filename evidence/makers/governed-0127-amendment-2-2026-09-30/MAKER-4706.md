*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4706's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Summary
I built the second reviewed amendment of migration 0127's store guards, residuals E-19 and E-17, as plan v2 describes it, with door 4699's advisories folded in. It sits on branch `claude/gh-0127-amendment-2-4706`, in the worktree `~/Work/.libration-platform-worktrees/gh-0127-amendment-2-4706`, cut from the pinned tip `8e9a12daa1a1e827421a13e04ec698b807828b31`. There are two commits and three paths:
- **Commit 1, the witnesses:** `77e8455adfa571770c3ee15dc1b283ac85444ceb`.
- **Commit 2, the fix:** `ca85a7dfaf1ba5b64058f19e5306095fda300622`.
- **Not pushed.** No pull request, no landing.

What the runs showed:
- **At the base:** AM2-W1 and AM2-W2 were red as FAILs at their first assertion (a), never ERRORs. AM2-W3 and AM2-W4 were green at birth.
- **At commit 2:** every module the brief names was green.
- **Sabotages:** all 14 went red where the plan predicts.

Two findings for the orchestrator, both below:
- **F1:** E-W6b's re-measured sabotage also turns AM2-W1 and AM2-W4 red, so E-W6b's signal after this unit is a checker question.
- **F2:** the `:2450` test catches the store-clause sabotage only as an ERROR.

## Basis
- **First command:** `git -C "<W2>" merge-base --is-ancestor 8e9a12da… HEAD` gave exit=0. W2's HEAD is still `8e9a12daa1a1e827421a13e04ec698b807828b31` (tree `1599948af1900d9c85b0aeda25ccd8e89f6efd83`) and its `git status --short` is empty. I never edited W2 and never ran anything from it.
- **`worktree add -b … 8e9a12da`:** "HEAD is now at 8e9a12daa test: the SMS distress section's header comment says where its imports sit, truthfully".
- **Anchors re-grepped at the pinned tip, all as the brief states:**
  - handoff.py: `_BINDABLE` :809, `_CURRENT` :903 (its comment :896–902), `_RESTORABLE` :905, `_uncertain` :1001, `_recover` :1091, `_restore` :1135, `_intent` :1176.
  - races module: class :1614, E-W6 :1885, E-W6b :1927, P-W3 :2211.
  - Line counts 1555, 2357 and 1995.
  - Migration: binding refusal :880–884, restoration read :926–927.
  - C-W4 is at `test_governed_handoff.py:3524`, and the door's `:2450` is the direct `phase='queued'` UPDATE in `GovernedHandoffCutBRemaining.test_awaiting_fold_then_actual_source_and_ambiguous_wrong_link_refusals`.
- **The register's shape** is read from `exchange/CHECKER_CHANGES.md` in my worktree (entries 1–8).
- **Nothing in the bytes contradicted the plan or the brief.** Every predicted first red, green at birth and sabotage outcome was confirmed by running.
- **Effort:** my definition pins extra-high and the founder asked for high. I ran as the harness defined me.

## The files changed
| path | lines base → c1 → tip | numstat base..tip | sha256/16 base → c1 → tip |
|---|---|---|---|
| `db/migrations/0127_governed_emergency_handoff.sql` | 1995 → 1995 → 1996 | `2 1` | `62cf1dce03550cff` → same → `9b265e0c921990c6` |
| `packages/spine/triage/handoff.py` | 1555 → 1555 → 1548 | `14 21` | `ce4e543de645700b` → same → `1ad828c3babb2839` |
| `packages/spine/tests/test_governed_handoff_races.py` | 2357 → 2583 → 2585 | `261 33` (c1 `259 33`, c2 `2 0`) | `44146c859f6a3617` → `764448c98a56821e` → `19fd5e4b55ea4521` |

`git diff --numstat 8e9a12da… HEAD` names exactly these three paths.

## The witnesses
All are in `GovernedHandoffCutCPerformerCure`. All sabotage runs are on commit 2's tree in the scratch worktree `S/4706/sigma`; each sabotage was applied uncommitted and then discarded.

**AM2-W1** (`:1919`, in E-W6's place). Failure modes: FM-1 and FM-8, with FM-2 through the probe.
- First red at `77e8455a` (a FAIL): `:1973` "restored 1" — `AssertionError: 0 != 1`. The organ restored 0; the episode was still manual_required/adapter_missing at 1 with one page.
- σ1 (store read back to latest: `AND x.contact_index=OLD.contact_index);` → `ORDER BY contact_index DESC LIMIT 1);`) → FAIL `:1973` `0 != 1`.
- σ2 (`_restore` back to the latest-attempt LATERAL) → FAIL `:1973`.
- σ3 (`_RESTORABLE` alone back to the LATERAL) → FAIL `:1973`.
- σ4, mandatory (`IF NEW.phase<>'queued' THEN … END IF;` removed) → FAIL only at `:1990`, the probe: `None != ('23514', 'eh_episode_transition')`.
- The other four witnesses stayed green under all four.

**AM2-W2** (`:2021`). Failure modes: FM-3 and FM-4.
- First red at `77e8455a` (a FAIL): `:2061`, "artifact_id is A". It read B; the organ showed `bound 1, claimed 1, accepted 1`.
- Store clause removed (mandatory) → FAIL only at `:2068`, the probe: `None != ('23514', 'eh_episode_transition')`.
- `_BINDABLE` clause removed → FAIL `:2062`: `('waiting_proof', None) != ('manual_required', 'artifact_revoked')`.
- Both removed (two files, one hunk each) → FAIL `:2061`, artifact B ≠ A.

**AM2-W3** (`:2070`). Failure mode: FM-6. Green at birth: `ok` at `77e8455a`.
- σ-S, mandatory (`OR (OLD.artifact_id IS NOT NULL)`) → FAIL `:2102` "one authority_bound", `0 != 1`, with the organ's `failures` showing `CheckViolation`.
- σ-O, mandatory (`" AND (h.artifact_id IS NULL)))"`) → FAIL `:2102`, `0 != 1`, with `failures []`.
- C-W4 and `:2450` stayed green under both.

**AM2-W4** (`:2111`). Failure mode: FM-7. Green at birth: `ok` at `77e8455a`.
- σ, mandatory (`… AND x.status<>'observed');`) → FAIL `:2162`: `Lists differ: [] != [({'from_reason': 'backend_unavailable', …`, with `failures` showing `CheckViolation`.

**E-W6b** (`:1992`, retained). Failure mode: FM-5. Green before and after.
- Re-measured σ (`return None` after `_rows(cur, t, ep)` in `_restore`) → FAIL `:2017` "restored 1", `0 != 1`.
- **It also turns AM2-W1 (`:1973`) and AM2-W4 (`:2162`) red.** That is F1.

**A1** (the organ clause without its parentheses, `" AND h.artifact_id IS NULL OR x.artifact_id=h.artifact_id))"`):
- AM2-W2 FAILs at `:2054` and AM2-W3 at `:2099`. Both are the first beat's `(bound, failures)` assertion: `(0, [{'episode_id': …, 'error': 'CheckViolation'}]) != (0, [])`.
- Both are green at the base and after the build.

**A2, store clause without its first conjunct** (`OR (a.artifact_id IS DISTINCT FROM OLD.artifact_id)`):
- C-W4 FAILs at `test_governed_handoff.py:3551` (one receipt): `0 != 1`.
- `:2450` is an **ERROR** at `:2450`: `psycopg.errors.CheckViolation: eh_episode_transition`. That is F2.

**A2, organ clause without its first disjunct** (`" AND (x.artifact_id=h.artifact_id)))"`):
- C-W4 FAILs at `:3551`, `0 != 1`.

**How each sabotage ran.** `S/4706/sigmas.sh <name>` → `sab.py` applies the change, refusing unless it matches exactly once → `run.sh <log> S/4706/sigma <ids>` → `env -C <tree> SPINE_TEST_WORKER=4706 python3 -m unittest -v <ids>`.
- The ids are AM2-W1…W4 and E-W6b.
- The E-17, A1 and A2 sabotages also ran C-W4 and the `:2450` test.
- Each sabotage's diff is in `S/4706/sigma_<name>.diff` and its log in `…/sigma_<name>.log`.

Summary lines, verbatim:

| sabotage | tests | result |
|---|---|---|
| am2w1_s1_store_read_latest | Ran 5 tests in 88.743s | FAILED (failures=1) |
| am2w1_s2_restore_read_latest | Ran 5 tests in 88.076s | FAILED (failures=1) |
| am2w1_s3_restorable_read_latest | Ran 5 tests in 88.093s | FAILED (failures=1) |
| am2w1_s4_no_attempt_arm_admits_any_phase | Ran 5 tests in 88.377s | FAILED (failures=1) |
| am2w2_store_clause_removed | Ran 7 tests in 120.132s | FAILED (failures=1) |
| am2w2_organ_clause_removed | Ran 7 tests in 120.122s | FAILED (failures=1) |
| am2w2_both_removed | Ran 7 tests in 120.334s | FAILED (failures=1) |
| am2w3_sS_store_second_conjunct_dropped | Ran 7 tests in 119.715s | FAILED (failures=1) |
| am2w3_sO_organ_second_disjunct_dropped | Ran 7 tests in 119.957s | FAILED (failures=1) |
| am2w4_store_read_unobserved_only | Ran 5 tests in 88.242s | FAILED (failures=1) |
| ew6b_restore_returns_none | Ran 5 tests in 88.229s | FAILED (failures=3) |
| a1_organ_clause_unparenthesized | Ran 7 tests in 119.670s | FAILED (failures=2) |
| a2_store_first_conjunct_dropped | Ran 7 tests in 119.383s | FAILED (failures=1, errors=1) |
| a2_organ_first_disjunct_dropped | Ran 7 tests in 119.581s | FAILED (failures=1) |

**Commit 1's other hunks:**
- `_probe` (`:1725`): handoff_named's shape with `force_rollback`, returned and asserted last.
- A dated paragraph appended to the section comment. It names C-W4 and the `:2450` test (A2).
- A dated sentence appended to the class docstring.
- A dated sentence appended to E-W6b's docstring.
- A3's apparatus sentence in AM2-W4's docstring.
- A5's read sources in AM2-W1: (d) reads `gh.cutc_attempts`; (e) reads `gh.cutc_store(path1|path2, db_util.TENANT)[1]`.

## The fix
- **0127, binding branch, new refusal line `:884`:** `OR (OLD.artifact_id IS NOT NULL AND a.artifact_id IS DISTINCT FROM OLD.artifact_id)` (E-17).
- **0127, `seam_restored` read `:928`:** `AND x.contact_index=OLD.contact_index);` replaces `ORDER BY contact_index DESC LIMIT 1);`. The three arms are unchanged (E-19).
- **handoff.py `_BINDABLE`:** its EXISTS gains `" AND (h.artifact_id IS NULL OR x.artifact_id=h.artifact_id)"` (`:816–817`).
- **handoff.py `_CURRENT`:** the variable and its comment are deleted and replaced by one comment sentence (`:897–898`).
- **handoff.py `_RESTORABLE` (`:899–909`):**
  - The LATERAL becomes `_intent`'s join, `LEFT JOIN spine.emergency_handoff_attempts a ON (a.tenant_id,a.episode_id,a.contact_index)=(h.tenant_id,h.episode_id,h.contact_index)`, and `_CURRENT` is dropped.
  - The ORDER BY reads `a.lookup_observations->-1->>'kind'`.
  - The arm-3 comment now reads "store-matched when the current index has an attempt".
- **handoff.py `_recover`'s comment (`:1122`):** `# TC S3: the first known outcome and the close of its recovery, one commit (PR-133 (2); door 4690 A4).`
- **handoff.py `_restore`'s read (`:1136–1144`):** the same join, without `_CURRENT`.
- **Races module, P-W3's docstring (`:2443–2444`):** the dated note is appended: "(PR-133 (2), 2026-09-30: the second 0127 amendment corrected that comment to name S3.)"

## Module summaries
Every run used `SPINE_TEST_WORKER=4706`. Results are verbatim.

**At the base, `8e9a12da`:**
- races module: `Ran 47 tests in 367.929s` · `OK` · `WALL_SECONDS=368 EXIT=0`.

**Trial on the uncommitted witnesses over the base product:**
- `Ran 4 tests in 87.799s` · `FAILED (failures=2)`.

**At commit 1, `77e8455a`:**
- AM2-W1..W4: `Ran 4 tests in 87.829s` · `FAILED (failures=2)` · `WALL_SECONDS=88 EXIT=1`. W1 and W2 FAIL; W3 and W4 `ok`.

**Trial on the fixed tree before commit 2:**
- AM2-W1..W4 and E-W6b: `Ran 5 tests in 88.227s` · `OK`.

**At commit 2, `ca85a7df`, all EXIT=0, no skip in any log:**

| module | result |
|---|---|
| test_governed_handoff_races | `Ran 50 tests in 379.156s` `OK`, wall 380 |
| test_governed_handoff | `Ran 91 tests in 597.830s` `OK`, wall 598 |
| test_migrations | `Ran 10 tests in 0.387s` `OK` |
| test_archmap | `Ran 13 tests in 4.801s` `OK` |
| test_tenant_coherence | `Ran 6 tests in 15.201s` `OK` |
| test_suite_integrity | `Ran 6 tests in 32.320s` `OK` |
| test_tenancy_guard | `Ran 11 tests in 16.168s` `OK` |
| test_paging | `Ran 12 tests in 15.313s` `OK` |
| test_overlay_release | `Ran 11 tests in 32.063s` `OK` |
| test_journey_1_member_reports | `Ran 1 test in 19.364s` `OK` |
| test_living_loop | `Ran 20 tests in 32.902s` `OK` |

**Other checks:**
- `python3 tools/archmap.py --check` gave exit=0: "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration". A regeneration `cmp`'d against the file also gave exit 0. There is no scope return.
- Refusal census `grep -o "eh_refuse('[a-z_]*')"` at base and tip: `diff` exit=0, 115 calls each.
- `S/4706/bound.py` proves every path present at base and tip, then diffs:
  - "FOURTEEN: 14 paths, missing none, git diff --quiet 8e9a12da… HEAD -- <14 paths> exit=0"
  - "SEALED: 15 paths, missing none, … exit=0"

## Runtime and shard
- **Races module wall:** 367.929 s for 47 tests at the base, 379.156 s for 50 at the tip, so +11.2 s. The plan derived +16–20 s. Each figure is one run on a shared machine.
- **test_governed_handoff:** 597.830 s at the tip. I did not measure its base.
- **Shards:** I used the runner's own `partition(discover(), 6)`, imported read-only from `evals/statespec_shards.py`. For the base I set `SPINE_TESTS_ROOT` to a `git archive` of the base's tests directory.
- Both base and tip have 153 modules with shard sizes `[26, 26, 26, 25, 25, 25]`, and the partition is identical (`diff` exit 0):

| shard | modules |
|---|---|
| 1 | races, tenant_coherence, journey_1 |
| 2 | migrations |
| 4 | archmap, suite_integrity, living_loop |
| 5 | overlay_release |
| 6 | governed_handoff, tenancy_guard, paging |

## The register entry, drafted
> **## N · 2026-09-30 — the witness of the restoration's fail-closed restriction is replaced by the witness of its lift; the pinned binding and the refused-current arm gain witnesses (E-19, E-17; PR-125 (3), PR-138, PR-142; rulings 64 and 89; TESTING_DOCTRINE §6)**
>
> - **What changed:** `packages/spine/tests/test_governed_handoff_races.py`.
>   - `GovernedHandoffCutCPerformerCure.test_E_W6_a_refused_contact_then_a_seamless_advance_stays_manual` is deleted.
>     - It asserted that after a refused contact 0, an advance and a no-seam manualization at index 1, the returning seam restores nothing: `restored [0, 0, 0]`, no `seam_restored`, store `{'refused': 1}`, one page.
>   - It is replaced, on the same construction with the seam returning on a second store, by `test_AM2_W1_a_refused_contact_then_a_seamless_advance_resumes_at_the_current_contact_on_a_new_store`. AM2-W1 asserts:
>     - `restored 1`;
>     - `seam_restored {adapter_missing, queued, no_intent}` with a null attempt;
>     - contact 1 entered on the second store;
>     - stores `{'refused': 1}` and `{'accepted': 1}`;
>     - still one page;
>     - and, last, a probe: the store refuses `awaiting_human` at an index with no attempt.
>   - **What is kept:**
>     - E-W6's two pre-return assertions, verbatim: attempts `[(0, observed, refused)]`, and `(manual_required, adapter_missing, 1, 1)` after the no-seam beat;
>     - its one-page assertion, now made before the seam returns as well as after;
>     - a parking at `awaiting_human`, refused end to end (σ2 below) and by the probe.
>   - Three witnesses are added: AM2-W2 (a pinned episode stays bound when its head is replaced), AM2-W3 (a pinned episode binds to its own head once it seals) and AM2-W4 (a known-refused current attempt is restored to `awaiting_human` on its pinned cadence).
>   - One apparatus method (`_probe`) and dated docstring and comment sentences are added. No other check is touched. The module goes from 47 tests to 50.
> - **Why:** E-19. 0127's `seam_restored` branch now reads the attempt at the episode's own index (TC S2, "current intent"), and R5's restriction, which E-W6 witnessed, is lifted in the same reviewed unit (PR-125 (3)). E-17's two clauses are witnessed by AM2-W2 and AM2-W3.
> - **The control that shows it can fail** (maker 4706's logs, each sabotage one hunk on the fix commit's tree):
>   - AM2-W1: σ1, σ2 and σ3 each red at "restored 1"; σ4 (mandatory) red only at the probe.
>   - E-W6b's re-measured σ (`_restore` returns None after `_rows`) red at "restored 1". It also turns AM2-W1 and AM2-W4 red.
>   - AM2-W2's store-clause σ (mandatory) red only at the probe; its organ-clause σ red at `manual_required/artifact_revoked`; both together red at "artifact_id is A".
>   - AM2-W3's σ-S and σ-O each red at "one authority_bound".
>   - AM2-W4's σ red at its first assertion.
>   - The unparenthesized organ clause turns AM2-W2 and AM2-W3 red at the first beat's `failures`.
>   - Each clause's null-artifact half turns C-W4 red. The store one is also an ERROR in `test_awaiting_fold_then_actual_source_and_ambiguous_wrong_link_refusals`.
> - **Disclosed ceilings:**
>   - Each probe's outcome at the base is never shown by a red run: the probe is asserted last, and the base's red stops at (a).
>   - D-1's precondition: 0127 is amended in place, and whether any non-test database has applied it is not established.
>   - E-17's windows are not measured, neither the single-worker nor the two-worker.
>   - After this unit, E-W6b's σ is also refused by AM2-W1 and AM2-W4, so whether E-W6b keeps signal under the doctrine's definition is open for the hand.
>   - The `:2450` refusal of the store σ is an ERROR, not a FAIL.
>   - Runtimes are single runs on a shared machine.
> - **Commits (the maker's branch `claude/gh-0127-amendment-2-4706`, maker 4706, Opus 5.5, on `8e9a12da`):** `77e8455a` (witnesses), `ca85a7df` (fix).
> - **The doors:** ordinary door ___: ___. Bypass door ___, charged with "enumerate every check before and after; does any weaken, skip or acquire a bypass?", with AM2-W3's and AM2-W4's σs, and with the landing bar: ___.
> - **Revert:** `git revert` of the fix commit, then the test commit, newest first. This restores `_CURRENT`, the latest-attempt read, the S5a comment and E-W6 together. A lone revert of either commit leaves a red witness: E-W6 against the lifted organ, or AM2-W1 and AM2-W2 against the base.
> - **Cost:** maker 4706 ___ (the harness figure; I cannot see it); doors ___.
> - **Digest:** ___.

## What I did not do, and where I departed from the plan
- **I never pushed, opened a pull request or landed**, per the override. So there is no pushed sha; the branch tip is `ca85a7df`. I wrote nothing under `exchange/`. I did not build E-27. In the door's words, it is "A claim whose `owner_claimed` UPDATE runs after `_uncertain`'s guard took its clock (M:1032), and commits while `_uncertain` waits on the card lock (M:1045)". I touched no guard's clock read, no `_uncertain`, no `eh_attempt_guard`, and not `paging.py`.
- **A1's optional revoked-own-head leg: not added.** A1's two assertions already refuse the unparenthesized clause: AM2-W2 and AM2-W3 are both red there, as measured. A leg whose only sabotage is that one would carry no signal by the doctrine's definition.
- **The comment replacing `_CURRENT`** is one sentence across two physical lines, as a plain `#` comment rather than a `#:` line, because it is no longer attached to a variable.
- **E-W6b's dated sentence** reads "E-19's amendment removes `_CURRENT`; from it on, the σ is …". The plan's "`_CURRENT` no longer exists" would be false at commit 1. I also added "Its failure mode is plan v2's FM-5."
- **The route read is inlined** in each witness. The plan adds only `_probe` as apparatus.
- **"Both removed" for AM2-W2** is necessarily two files, one hunk each.
- **Scope of the sabotage runs:** they ran the five restoration and binding witnesses, plus C-W4 and `:2450` for the E-17, A1 and A2 sabotages. They did not run whole modules.
- **Two slips, both corrected:**
  - My first bound-files check ran in zsh, which did not split `$FILES`, so `git diff --quiet` got a pathspec that matched nothing and returned a meaningless 0. My own existence check caught it, and I redid it in `bound.py`, which proves every path exists first.
  - One read-only chain contained `cd /`. It had no effect, but it breaks the no-`cd` rule.

## What I could not verify
- Whether any non-test database has applied 0127 (D-1's precondition).
- E-17's windows, single-worker or two-worker.
- CI or Linux behaviour, and the full oracle, which is not mine to run.
- `test_stranger`, which is outside my allowed modules.
- test_governed_handoff's wall time at the base.
- My own token cost.

## Revert
`git -C ~/Work/.libration-platform-worktrees/gh-0127-amendment-2-4706 revert ca85a7dfaf1ba5b64058f19e5306095fda300622 77e8455adfa571770c3ee15dc1b283ac85444ceb`

This reverts the fix first, then the witnesses. A lone revert of either leaves a red witness.

## Closure
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4706` prints nothing.
- **Volumes:** `docker volume ls -q` gave the same 6 ids before my first run and after my last: `7e6cf19d90f2 9cd26430b601 892c55f819e6 b68ff35d9c18 d8b0b02e6ac8 d79c49f514f0` (`comm`: none new, none gone). Every volume my runs created is gone.
- **Processes:** `pgrep -fl 'gh-0127-amendment-2-4706|scratchpad/4706'` gave exit 1, so no process of mine is alive.
- **Unit worktree:** clean (`git status --short` empty) at `ca85a7dfaf1ba5b64058f19e5306095fda300622`.
- **Scratch worktree:** `S/4706/sigma` was removed with `git worktree remove`, exit 0. W2 is unchanged at `8e9a12da` with a clean status.
- **Scratch files:** only under `S/4706/`.
  - Logs: `base_races.log`, `trial_c1_uncommitted.log`, `c1_witnesses.log`, `trial_c2_uncommitted.log`, `c2_<module>.log` (×11), and `sigma_<name>.log` with its `.diff` (×14).
  - Scripts: `run.sh`, `modules.sh`, `sigmas.sh`, `sab.py`, `redlines.py`, `bound.py`, `shards.py`.
  - Records: `shards_base.txt`, `shards_tip.txt`, `census.base`, `census.tip`, `archmap_check.log`, `volumes.before`, `volumes.after`, `msg1.txt`, `msg2.txt`.
