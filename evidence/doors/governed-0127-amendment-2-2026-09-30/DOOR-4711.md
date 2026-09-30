*Saved by the orchestrator from door 4711's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4711: the ordinary door on the second reviewed amendment of 0127's store guards (maker 4706; E-19, E-17)

## Basis
- **Who and how.** I am door 4711, Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high; I ran as defined. I made none of this unit. I spawned no agent, pushed nothing and used no `gh` or network. The only tree I edited was my own scratch worktree.
- **What I judged.** Branch `claude/gh-0127-amendment-2-4706`: `77e8455adfa571770c3ee15dc1b283ac85444ceb` (the witnesses) and `ca85a7dfaf1ba5b64058f19e5306095fda300622` (the fix), on `8e9a12daa1a1e827421a13e04ec698b807828b31`.
  - `git rev-parse ca85a7df^{tree}` gives `f21a0d83b2666e65820dcb88d9eb52e2fad04ddb`.
  - W2's HEAD was `8e9a12da` with an empty status, at the start and at the end.
  - The maker's worktree is still at `ca85a7df` with an empty status. I never ran anything from it or from W2.
- **Where I ran.** `git -C W2 worktree add --detach S/4711/wt ca85a7df…` (exit 0). I moved it only with `checkout --detach` (to `77e8455a`, back to the tip, then to `8e9a12da`) and removed it at the end.
- **The container.** Worker 4711 only: `spine-intake-test-pg-4711`, runs strictly one after another. My runner `S/4711/run.sh` records unittest's own exit status, never a pipe's.
- **What I read whole.** Plan v2 (and door 4699's v1 E-19 table), door 4699's RECHECK-REPORT, the maker's report, the maker's brief, THE_HANDOFF §8, and TESTING_DOCTRINE §1–§8 in the product tree. I also read rulings 123, 124 and 129, PR-142, and the headings and entry 1 of `exchange/CHECKER_CHANGES.md`.
- **A slip, disclosed.** One read-only command of mine began `cd /;`, a summary of the maker's sabotage logs. It changed nothing, but it breaks the "no `cd` in chains" wall. I did not repeat it.

## Findings

### 1. Red first, and green at the tip (run by me)
- **At `77e8455a`** (`S/4711/c1_witnesses.log`): `Ran 4 tests in 87.724s` · `FAILED (failures=2)` · `WALL_SECONDS=88 EXIT=1`.
  - AM2-W1 is a **FAIL** at races `:1973` ("restored 1"): `AssertionError: 0 != 1`. The organ restored 0, and the episode was still `manual_required`/`adapter_missing` at index 1 with one page.
  - AM2-W2 is a **FAIL** at `:2061` ("artifact_id is A"): the route read B's id, not A's.
  - AM2-W3 and AM2-W4 are `ok`. There is no `ERROR:` line.
- **At the tip** (`S/4711/c2_witnesses.log`): AM2-W1…W4 and E-W6b give `Ran 5 tests in 88.259s` · `OK` · `WALL_SECONDS=88 EXIT=0`.

### 2. Green at the tip, whole modules (run by me)
Every run below is at `ca85a7df` with a clean tree, and no log contains a skip.

| module | result |
|---|---|
| test_governed_handoff_races | `Ran 50 tests in 381.976s` `OK` |
| test_governed_handoff | `Ran 91 tests in 607.696s` `OK` |
| test_migrations | `Ran 10 tests in 0.427s` `OK` |
| test_archmap | `Ran 13 tests in 5.238s` `OK` |
| test_tenant_coherence | `Ran 6 tests in 15.882s` `OK` |
| test_suite_integrity | `Ran 6 tests in 35.544s` `OK` |
| test_tenancy_guard | `Ran 11 tests in 17.382s` `OK` |
| test_paging | `Ran 12 tests in 16.598s` `OK` |
| test_overlay_release | `Ran 11 tests in 33.923s` `OK` |
| test_journey_1_member_reports | `Ran 1 test in 19.772s` `OK` |
| test_living_loop | `Ran 20 tests in 32.227s` `OK` |

Three further checks, all run by me:
- `python3 tools/archmap.py --check` gave exit 0: "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration".
- The refusal census (`grep -o "eh_refuse('[a-z_]*')"`) is 115 calls at the base and 115 at the tip; `diff` exits 0.
- The migration's whole base→tip diff is exactly two lines: `883a884` (the E-17 clause) and `927c928` (the E-19 read).

### 3. The fix, hunk by hunk, against the plan's §1, §4 and §2
- **Numstat, base to tip:** migration `2 1`, `handoff.py` `14 21`, races `261 33`.
  - Commit 1 is races `259 33`.
  - Commit 2 is migration `2 1`, races `2 0` (P-W3's dated note), `handoff.py` `14 21`.
  - Each commit message's work manifest equals its own numstat.
- **0127, E-19 (M:927–928).** The read becomes `… AND x.contact_index=OLD.contact_index);` exactly as the plan's cut gives it.
  - The restoration branch has one read (M:927). It feeds all three arms (:930 none, :932 observed refused, :934 else), the `box` read (:929) and the payload's `attempt_id` (:968). So **every arm reads the current-index attempt**, which is what the plan says ("the arms … unchanged", now consuming the amended read).
  - The accepted-attempt refusal (:925–926) still reads every index. That is §2's "never restores an episode with any accepted attempt", unchanged.
  - `NEW.contact_index` is not a permitted column in that branch (:923, :963), so `OLD.contact_index` is the index restored.
- **0127, E-17 (M:884).** The binding refusal gains `OR (OLD.artifact_id IS NOT NULL AND a.artifact_id IS DISTINCT FROM OLD.artifact_id)`, with `a` the tenant's head (:878–879).
  - It never fires on a first binding: `OLD.artifact_id` is null. C-W4 is green at the tip.
  - It never fires on a pinned episode binding its own head: AM2-W3 is green.
  - It fires only when the head is no longer the pinned artifact. The head moves only by ratification (M:663–666), and a replacement revokes the old head (M:655–662).
  - A pinned episode left behind reads `artifact_revoked` either way (M:1201–1202), so `_INVALID` manualizes it. AM2-W2 shows this end to end.
- **The organ.**
  - `_BINDABLE` gains `" AND (h.artifact_id IS NULL OR x.artifact_id=h.artifact_id)"` inside the EXISTS (`handoff.py:817`). With `x` the non-null head, this is the store clause's negation, so the organ never asks what the store refuses (FM-4).
  - `_CURRENT` and its comment are gone, replaced by two `#` lines (`:897–898`); the maker disclosed that it is one sentence on two lines.
  - `_RESTORABLE` (`:900–909`) and `_restore`'s read (`:1136–1144`) are `_intent`'s own join, `ON (a.tenant_id,a.episode_id,a.contact_index)=(h.tenant_id,h.episode_id,h.contact_index)`. `_RESTORABLE` orders by `a.lookup_observations->-1->>'kind'`.
  - `_recover`'s comment names TC S3 (`:1122`).
  - No `LATERAL`, `contact_index DESC` or `_CURRENT` is left in `handoff.py`. The only latest-attempt read left in M is `recovery_completed`'s (:871–872), which is out of scope.
- **Nothing is admitted beyond E-19's lift.** This is by reading, against three invariants of the bytes:
  - attempts are inserted only at the episode's current index (M:1052);
  - an attempt's `contact_index` is immutable (M:1040–1042);
  - the index moves only by +1, past an observed attempt at the old index (M:892–896).

  So "latest" and "current" differ in exactly one state: index k>0 with no attempt at k, and observed attempts below it, all refused once accepted ones are excluded.
  - The organ nominates and restores that state (`queued`), and the store admits `queued`/`no_intent` there.
  - In every other state the base and the tip read the same row, so the organ's nomination, `_restore`'s decision and the store's arm are unchanged.
  - The store is newly *stricter* in one respect: `awaiting_human` at an index with no attempt is refused (FM-2). AM2-W1's probe shows it, and σ4 shows the probe bites.
  - E-17's two clauses only narrow: a conjunct is added to `_BINDABLE`, a disjunct to a refusal.
  - Every item of §2 holds: no send in the restoration transaction (`_restore` calls only `lookup`, and only for a pending attempt), no new refusal name, no page code touched.
- **One hunk outside the plan (the first advisory below).** Commit 1 also rewrites `CUTC_NOT_FICTIONAL = 'HandoffRefused: …'` as `CUTC_NOT_FICTIONAL ='HandoffRefused: …'`. That is hunk `@@ -1591 +1606 @@` of `git diff -U0 8e9a12da 77e8455a`. It is whitespace only: the value is unchanged, and the four assertions that read it (races `:1768`, `:1796`, `:1815`, `:1838`) are green at the tip. It is not in the plan's hunk list, the maker's report or the register draft. No lint gate exists (`git grep` finds no ruff, flake8 or pycodestyle in `evals/`, `scripts/` or `.github/`). It is not a behaviour change.

### 4. What a person sees (the plan's §3), driven by me
- **The drive.** `S/4711/drive/drive4711.py` is a subclass of the cure class with one method, run at the tip: `Ran 1 test in 76.844s` · `OK`; the log is `S/4711/drive.log`. It follows AM2-W1's story: a refusal at 0 on store 1, a real wait past entry+60 s, a no-seam beat, then the seam returning on a second store. It reads `GET /api/console/cards/{card_id}/emergency-handoff` and `GET /api/console/emergency-handoffs`.
- **Before the seam returns** (route read): phase `manual_required`, reason `adapter_missing`, contact_index 1, `recovery_pending` false, one attempt (0, observed, refused, outbox observed, `fictional-safety-desk`), and one page (channel `seam`, `fictional-cure-oncall`).
- **After one beat on the second store:**
  - organ: `restored 1, claimed 1, entered 1, accepted 1, failures [], pages sent 0`;
  - route: `200`; phase `awaiting_human`; `manual_reason` null; `contact_index` 1; `recovery_pending` false;
  - attempts: `0 observed refused observed fictional-safety-desk` and `1 observed accepted observed fictional-second-desk`;
  - the list route shows one item, `awaiting_human None 1`;
  - `seam_restored` is `[{"from_reason":"adapter_missing","resolution":"no_intent","restored_phase":"queued"}, null]`;
  - stores `{"refused":1}` and `{"accepted":1}`, which are distinct stores; attempt 0 is on store 1 and attempt 1 on store 2.
- **Still exactly one page.** The campus has 1 `spine.pages` row and 1 `page.sent` fact. The page's `acked_at` is null, and the episode keeps `page_id` with `page_status` `recorded_seam`.
- **Against the plan:** this is exactly §3's "E-19: `seam_restored {adapter_missing, queued, no_intent}`, then a new attempt at index 1". The fake accepted contact 1's referral; nothing here says a human was reached.

### 5. The sabotages, re-applied by me; and F1
Each sabotage is the maker's own `S/4706/sigma_<name>.diff`, applied with `git apply` onto the tip in `S/4711/wt`. `cmp` shows the applied diff equals the maker's diff byte for byte (`cmp=0` for all seven). I ran it, then `git apply -R`, and confirmed the tree clean before the next.

| sabotage | run line | red, as a FAIL unless marked ERROR | everything else |
|---|---|---|---|
| AM2-W1 σ4 (no-attempt arm admits any phase; mandatory) | `Ran 5 tests in 88.412s` `FAILED (failures=1)` | AM2-W1 at `:1990`, the probe: `None != ('23514', 'eh_episode_transition')` | W2, W3, W4, E-W6b ok |
| AM2-W2 store clause removed (mandatory) | `Ran 7 tests in 120.046s` `FAILED (failures=1)` | AM2-W2 at `:2068`, the probe: `None != ('23514', 'eh_episode_transition')` | the others, C-W4 and the `:2450` test ok |
| AM2-W3 σ-S (mandatory) | `Ran 7 tests in 119.757s` `FAILED (failures=1)` | AM2-W3 at `:2102`, "one authority_bound", `0 != 1`; organ `bound 0`, `failures [{… 'CheckViolation'}]` | the rest ok |
| AM2-W3 σ-O (mandatory) | `Ran 7 tests in 119.891s` `FAILED (failures=1)` | AM2-W3 at `:2102`, `0 != 1`; organ `bound 0`, `failures []` | the rest ok |
| AM2-W4 σ (mandatory) | `Ran 5 tests in 88.219s` `FAILED (failures=1)` | AM2-W4 at `:2162`: `Lists differ: [] != [({'from_reason': 'backend_unavailable', …`; organ `recovered 1, restored 0, failures [CheckViolation]` | the rest ok |
| E-W6b's re-measured σ | `Ran 5 tests in 87.941s` `FAILED (failures=3)` | E-W6b at `:2017`; also AM2-W1 at `:1973` and AM2-W4 at `:2162` | W2, W3 ok |
| store clause without its first conjunct (door 4699's A2 σ) | `Ran 7 tests in 119.935s` `FAILED (failures=1, errors=1)` | C-W4 FAIL at `test_governed_handoff.py:3551`; the `:2450` test **ERROR** `psycopg.errors.CheckViolation: eh_episode_transition` | the five races witnesses ok |

- **Every red is where the maker says.** I did not re-run σ1–σ3, the organ-clause σ, the both-removed σ, the unparenthesized σ or the organ-first-disjunct σ. I read the maker's logs of those, and they match its report line for line.
- **F1, judged.** After this unit, E-W6b's σ is also refused by AM2-W1 and AM2-W4. **By the doctrine's letter, E-W6b still carries signal.**
  - §1 (S2) measures redundancy against E\* only, and §2 and §8.1 say E\* "is named, not assumed" and grows only by a dated append.
  - `git grep test_governed_handoff -- exchange/TESTING_DOCTRINE.md exchange/investigations/` finds nothing.
  - Both handoff modules were added 2026-09-29, after the inventory at `cc207fd5` (2026-09-24). No append (§8.7–§8.9) names them.
  - So AM2-W1 and AM2-W4, green or red, confer nothing under S2. Whether an E\* test refuses this σ I judged only by reading: no named E\* module constructs a seam-manual restoration. Not run.
  - In substance E-W6b is very likely redundant with AM2-W1. Both run the same no-attempt arm (the store's arm 1, `_restore`'s `phase = "queued"`) and the same U0 and dispatch path. I found no natural one-hunk σ that reddens E-W6b and spares AM2-W1.
  - **What should be done, and by whom** (not by this unit):
    1. The hand decides whether the governed-handoff end-to-end witnesses (AM2-W1 and AM2-W4 among them) join E\* by a dated append. By §2's letter they qualify: the worker's beat and real routes, ending in a stored record read back through its own GET reader.
    2. If they do, an investigator runs §3 on E-W6b: at least one σ per assertion class, and E\* run on each.
    3. Any FOLD or DELETE is its own checker-change batch under §6: one ordinary door, one bypass door, a register entry, a revert path and a digest line.
  - Until then E-W6b stays. It costs one short restoration construction in shard 1.

### 6. F2, judged
The `:2450` test (`GovernedHandoffCutBRemaining.test_awaiting_fold_then_actual_source_and_ambiguous_wrong_link_refusals`) performs the waiting_proof→queued binding as a raw `UPDATE` it expects admitted. It wraps no assertion around it, so a σ that makes the store refuse the binding surfaces as `ERROR` with a `CheckViolation`, not as a `FAIL`. I reproduced this in the last row above.

- **It is a defect of neither.**
  - It is not a signal defect of that test: the class fixture stands, only that test reddens, and the inventory's rule 8 (`exchange/investigations/testing-inventory-INV-4507.md:661`) discounts only a red caused through `setUpClass`. So by the method it is a real (S1) red.
  - It is not this unit's defect: the unit did not touch that test, and C-W4 refuses the same σ as a FAIL at `:3551`.
- **What it costs the record:** one precise word. The `:2450` refusal must be cited as an ERROR, never as a FAIL-witness; C-W4 is the witness that names the property. The maker and its register draft already say so. The FAIL-not-ERROR rule of the brief binds red-first witnesses of a new unit, not an incumbent test's refusal of a sabotage. No cure is owed.

### 7. The register entry the maker drafted: every clause checked against the bytes
**Verified true:**
- E-W6's deletion.
- AM2-W1's six assertions.
- "E-W6's two pre-return assertions, verbatim": the assertion lines are unchanged in the diff.
- The one-page assertion made before and after.
- The three added witnesses.
- 47 → 50 tests: `grep -c "    def test_"` gives 47 at the base and 50 at the tip, and my runs say `Ran 47` and `Ran 50`.
- The commits.
- Every sabotage outcome I re-ran, and the rest against the maker's logs.
- The ceilings on the probes at the base, on D-1 and on E-17's windows.
- **The revert sentence, measured.**
  - A lone revert of the fix commit is commit 1's tree: AM2-W1 and AM2-W2 FAIL (finding 1).
  - A lone revert of the test commit (the reverse of commit 1's diff applied on the tip, `--check` clean) leaves E-W6 FAIL against the lifted organ: `Ran 2 tests in 76.995s` · `FAILED (failures=1)`, at `AssertionError: Tuples differ: ('awaiting_human', None, 1) != ('manual_required', 'adapter_missing', 1)` (`S/4711/revert_c1_ew6.log`). E-W6b stays ok. Tree restored clean.

**Untrue or imprecise clauses:**
1. "The control that shows it can fail (…each sabotage one hunk on the fix commit's tree)". This is false for "both together", which is two hunks in two files; the maker's own report says "necessarily two files, one hunk each".
2. "AM2-W4's σ red at its first assertion". It is red at its first assertion *after the lease* (`:2162`). The three assertions before it pass under the σ, and the witness's own docstring says "RED at the first assertion after the lease".
3. "Each clause's null-artifact half turns C-W4 red". It is the sabotage that *drops* each half (the store clause without its first conjunct, `_BINDABLE`'s clause without its first disjunct) that turns C-W4 red at `:3551`.
4. "One apparatus method (`_probe`) and dated docstring and comment sentences are added. No other check is touched." No check's verdict moves, but the list of what changed omits the `CUTC_NOT_FICTIONAL` whitespace hunk.
5. Ceiling: "whether E-W6b keeps signal under the doctrine's definition is open for the hand". Under the definition it is not open: it keeps signal by the letter (finding 5). What is open is E\*'s membership.
6. Two sentences that are incomplete but not false:
   - "It asserted … `restored [0, 0, 0]`, no `seam_restored`, store `{'refused': 1}`, one page" omits E-W6's per-beat state assertion, `('manual_required','adapter_missing',1)` after each seam beat. That is the assertion my lone-revert run reddened.
   - "This restores `_CURRENT`, the latest-attempt read, the S5a comment and E-W6 together" does not say that the revert also removes E-17's two clauses, the four witnesses and P-W3's note.

### 8. Runtime and shard
- **The races module wall.**
  - Base `8e9a12da`: `Ran 47 tests in 368.439s` · `OK` · `WALL_SECONDS=369` (`S/4711/base_races.log`).
  - Tip: `Ran 50 tests in 381.976s` · `WALL_SECONDS=382`.
  - That is +13.5 s on one run each, on a shared machine. The maker measured +11.2 s and the plan derived +16–20 s.
- **The partition.** By the runner's own `partition(discover(), 6)`, imported read-only from each tree, the base and tip partitions are identical (`diff` exits 0). There are 153 modules and the shard sizes are `[26, 26, 26, 25, 25, 25]`.
  - Shard 1: races, tenant_coherence, journey 1. Shard 2: migrations. Shard 4: archmap, suite_integrity, living_loop. Shard 5: overlay_release. Shard 6: governed_handoff, tenancy_guard, paging.
  - `HEAVY` is `test_confession, test_console, test_damper, test_pipeline, test_workorder`. The races module is not in it, so its growth cannot move the deal.
- **Shard 6.** The unit adds no test to shard 6; only the product hunks run there. `test_governed_handoff` took 607.696 s at the tip on my run. Its base wall is measured by neither me nor the maker. This matches the maker's statement.

### 9. Bound and sealed files
- I first checked that every path exists at both ends: 14 bound paths and 15 sealed paths, none missing.
- `git diff --quiet 8e9a12da… ca85a7df… -- <the fourteen>`: **exit 0**. The fourteen are the list `tools/stranger_sources.json` binds, printed from that file. `stranger_sources.json` itself is unchanged (exit 0).
- `git diff --quiet 8e9a12da… ca85a7df… -- <the brief's fifteen sealed paths>`: **exit 0**.

## BLOCKING
**None.**

## Advisory
- **A1. One hunk in commit 1 is outside the plan and disclosed nowhere: `CUTC_NOT_FICTIONAL =` rewritten as `CUTC_NOT_FICTIONAL =` without its space after `=` (races base `:1591` → tip `:1606`).**
  - It is whitespace only: the value is unchanged and its four assertions are green. It is neither behaviour nor security.
  - But the unit's promise is "exactly the hunks the plan lists". The hand should either disclose it in the register entry and landing body, or restore the space in a later words-only commit. Not a re-make of this unit.
- **A2. Correct the drafted register entry before it is entered.** It has the five untrue or imprecise clauses of finding 7, items 1–5.
  - Change "each sabotage one hunk" to say that "both together" is two hunks.
  - Change AM2-W4's σ to "red at the first assertion after the lease".
  - Change "each clause's null-artifact half" to "the sabotage dropping each clause's null-artifact half".
  - Name the `CUTC_NOT_FICTIONAL` hunk.
  - Restate the E-W6b ceiling as a question of E\*'s membership, not of signal.
  - Optionally add E-W6's per-beat state assertion to "It asserted", and add that the revert also removes E-17's clauses and the four witnesses.
- **A3. F1: E-W6b's future is a doctrine question for the hand, in this order.**
  - First, decide by a dated append to TESTING_DOCTRINE §8 whether the governed-handoff end-to-end witnesses join E\*.
  - Only then, an investigator's §3 disposition of E-W6b.
  - Any deletion is its own checker-change batch under §6, never this unit.
- **A4. E-19 widens the reach of the page behaviour ruling 129 changes, and this unit's record does not say so.**
  - Ruling 129 says that "When the machine resumes, the earlier page is marked resolved … if the episode later becomes manual again, the human is paged again". Until that unit lands, an episode resumed at index >0 keeps its outage page unacknowledged, and it seals stale after 30 minutes.
    - My drive shows `acked_at` null, `page_status` `recorded_seam`, and 1 page for the campus after resumption.
    - A later re-manualization pages no one; I read this in `_PAGE_OWED`, `handoff.py:922–923`, and did not drive it.
  - This was already true at index 0 (E-W6b's case). It is disclosed in the plan's §3 and §7 F-1, and the maker's brief rules it a later unit.
  - One sentence belongs in the register entry's ceilings and in the landing body, so the digest tells him that the machine now resumes in more cases before his page rule is built.

## Could not verify
- **E\* under any sabotage.** I did not run E\*. F1's "no E\* test refuses E-W6b's σ" is by reading.
- **Sabotages I did not re-run:** σ1–σ3, AM2-W2's organ-clause and both-removed σs, the unparenthesized organ clause, and the organ clause without its first disjunct. I rely on the maker's logs, read line by line.
- **Measurements not taken here:** E-17's windows (single-worker or two-worker), and `test_governed_handoff`'s base wall.
- **Whether any non-test database has applied 0127** (D-1's precondition).
- **Beyond this machine:** CI and Linux behaviour, the full oracle and `test_stranger`, none of which are mine to run.
- **Runtime:** every figure is one run on a shared machine.
- **What the drive did not cover:** the route's `eligibility` and `reason_code` values after resumption (my drive printed only the key names), and a re-manualization after resumption (A4 is by reading).
- **Out of my mandate:** sabotages of my own devising against E-17 and E-19 belong to bypass door 4712, and I did not run any.

## Closure
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4711` prints nothing.
- **Volumes:** the same 6 ids before and after (`comm`: 0 new, 0 gone).
- **Processes:** `pgrep -fl "scratchpad/4711|SPINE_TEST_WORKER=4711"` exits 1, so none of mine is alive.
- **Worktrees:** my scratch worktree was clean and was removed with `git -C W2 worktree remove` (exit 0). W2 is at `8e9a12da` with an empty status, and the maker's worktree at `ca85a7df` with an empty status.
- **Scratch files:** only under `S/4711/`:
  - the tip module logs;
  - `c1_witnesses.log`, `c2_witnesses.log`, `base_races.log`, `revert_c1_ew6.log`, `drive.log`;
  - `sigma_<name>.log` with `.maker.diff` and `.applied.diff` for each of the seven sabotages;
  - the census, partition and volume files;
  - the scripts `run.sh`, `modules.sh`, `sigmas.sh`, `shards.py` and `drive/drive4711.py`.
- **Commands refused by the harness:** none.

SAFE
