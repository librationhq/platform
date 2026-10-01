*Saved by the orchestrator from door 4807's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# BYPASS DOOR 4807: OV-1's instrument changes (rulings 64 and 89; ruling 160)

## Basis
- **Who I am.** I am bypass door 4807 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high. I ran as defined, and I cannot read the setting back from inside the run. I spawned no agents. I built none of what I judge: not the plan, not the witnesses (maker 4770), not the build or the instrument moves (maker 4787). I did not read door 4806's verdict.
- **What is judged.** Branch `claude/ov1-never-deleted-build-4787`, which is local only. I read it from W2's object store at tip `985fec6261d7caeb23a35f2f5d65fd6588fa0039` (tree `ec0dc36c…`), on base `0a948bfb66e84bd4cf52710f92215afc83a19bee`.
  - Four instrument commits: `687089c3`, `c0247501`, `eb1f75f5`, `f033a8c0`.
  - Product counterpart: `68bc592a`.
  - I worked in my own detached worktrees `<S>/4807/wt` (tip) and `<S>/4807/wt-base` (base). Both are now removed. I never opened or ran anything from the maker's worktree.
- **Read whole:**
  - my brief, the standing door brief, door 4806's brief (for the sources), builder 4787's brief and report;
  - `exchange/THE_HANDOFF.md` §2, §3, §8 (with §8.8);
  - `exchange/TESTING_DOCTRINE.md`, `exchange/STANDING_AUTHORITY.md`;
  - `exchange/CHECKER_CHANGES.md` entries 1–8 and 13, 17, 18, 19;
  - ruling 160 (from `origin/main`'s `exchange/RULINGS_2026-09-30.md:282`, with the hand's reading);
  - `0129` whole; the full diffs of all seven commits.
- **Read in part:** the plan (`PLAN.md` §0.3, §4.1, §8) and plan door 4761's lines on instruments (found by grep). I did not read maker 4770's report.
- **Clock** (`date`, IST): started Thu 1 Oct 04:00:20. The harness session limit cut the run after 04:28:55, which is when my last run finished and was restored clean. I resumed at 07:18:37 and closed at 07:28:14. No run was in flight at the cut, so nothing was re-run for that reason.
- **Runs.** Python 3.14.3, psycopg 3.3.4, image `pgvector/pgvector:pg18`, `SPINE_TEST_WORKER=4807`, one container, runs in sequence.
  - Runner `<S>/4807/run_4807.py` records HEAD, the dirty count, `packages.__file__` and the interpreter's own exit status.
  - Logs are in `<S>/4807/runs/`; sabotages are in `<S>/4807/sigma_4807.py`.
  - `<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad`.

## The answer: does any of these changes weaken, skip, or give a bypass to a check the instrument performs?

**NO.**
- Each move equals exactly what 0129 adds, and each pin refuses ±1.
- Each move reverted alone is red, and the cross-runs are red both ways. The one exception is the allowance, which is inert over a tree that has no file numbered 0129; its equality rule makes a stale key fail closed.
- The seven reads change only by adding `drained_at IS NULL`, plus the age test now EXPLAINs the module's own statement, which is stricter.
- What the seven no longer refuse (a row still present after a drain) is exactly what ruling 160 makes law. The never-delete property they never witnessed is held by W1 and W2, which I drove against every DELETE site.

### 1. `687089c3`: the ENABLE ALWAYS anchor 106 → 108
- **Rule** (`test_migrations.py:1763-1768`): `sum(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE)) for s in stripped)`, where `stripped` is `strip_comments` over `MIGRATIONS`.
  - The executable-AST diff (`<S>/4807/astdiff_4807.py`, docstrings removed) shows exactly one change: `Constant(value=106)` → `Constant(value=108)`.
  - The RLS anchor (64), the REPLICA spelling leg and the two strengthening subtests are unchanged.
- **Re-measured with each tree's own module** (`<S>/4807/anchors_4807.py`):

  | tree | migrations | ALWAYS | RLS |
  |---|---|---|---|
  | base | 128 | 106 | 64 |
  | tip | 129 | 108 | 64 |

  - 0129 contributes exactly 2 ALWAYS and 0 RLS.
  - The live catalogue moves the same way: non-internal spine ALWAYS triggers 101 at base, 103 at tip.
  - At the tip, `intake_overflow_finished_is_final` and `intake_overflow_reportless_finish_is_a_dead_letter` both read `tgenabled='A'`; the second is deferrable and initially deferred. Each is on its own function.
  - Migrations 0001–0128 are byte-unchanged over the range (`git diff --quiet … ':!0129…'` exit 0), and `sqltext.py` is unchanged.
- **Cross-runs and sabotages:**
  - base test over the tip: `AssertionError: 108 != 106`;
  - tip test over the base: `106 != 108`;
  - `687089c3` reverted alone: `108 != 106` (`Ran 10 tests in 0.451s`, `FAILED (failures=1)`);
  - widened to 109: `108 != 109`;
  - my own σA, removing the `ENABLE ALWAYS` line for 0129's guard: `107 != 108`, while W2(d) stays green. That downgrade is refused by the count alone, which is the existing "an anchor is a count" ceiling.

### 2. `c0247501`: `ALLOWED_WEAKENINGS["0129"] = ["DROP INDEX"] × 3`
- **Rule** (`:1590-1623`): for every migration after zero, `found == allowed`, both as ordered token lists after `strip_comments`. This is equality, not a subset test.
- **Before and after:**
  - 63 keys at base, 64 at the tip. The AST diff adds only the `"0129"` key and its list.
  - L6 mismatches: `[]` at both ends.
  - The `_WEAKENING` pattern's sha (`119111cb32afa1fc`) is unchanged.
  - 0129's found list, in file order, is `['DROP INDEX', 'DROP INDEX', 'DROP INDEX']`, equal to the allowance.
- **Cross-runs:**
  - base test over the tip: `Lists differ: ['DROP INDEX', 'DROP INDEX', 'DROP INDEX'] != []`.
  - tip test over the base: **L6 green**. The allowance is inert where no file 0129 exists, because L6 iterates the migrations, not the keys.
- **Sabotages:**
  - reverted alone: red, the same `Lists differ`;
  - a fourth token: `[…×3] != […×4]`;
  - a `GRANT` added to 0129: `['DROP INDEX', 'DROP INDEX', 'DROP INDEX', 'GRANT'] != [...]`.
- **The allowance's ceiling, driven.** It is a token list, so it cannot name the indexes it admits.
  - σI_foreign_drop (one `DROP INDEX` aimed at `spine.reports_admission_window`): L6 green. Refused by the admission plan test (`'Seq Scan on reports' unexpectedly found`), the age plan test, W3's age subtest and the neighbours test (`failures=4`).
  - σI_unchanneled_gone: L6 green. Refused only by W3's `intake_overflow_unchanneled` subtest.
  - σI_claim_gone: L6 green. Refused by `test_drain_claim_is_indexed_at_flood_scale` and two W3 worker subtests.
  - These measurements confirm the re-witness names in the entry's comment.
  - s20 re-made (claim index not partial): `Ran 15 tests in 19.377s`, `OK`. That is the named residual, reproduced.
- **Judgment:** no weakening. Equality is as strict as before, and the key admits exactly 0129's three statements.

### 3. `eb1f75f5`: governed edges 53 → 54, internal RI triggers 456 → 460
- **AST diff:** only the two constants and their f-string messages. The soft-trigger assertion and the live replica leg are unchanged.
- **Re-measured with the test's own catalogue SQL** (`<S>/4807/census_4807.sql`):
  - base: governed 53, RI 456, soft 0;
  - tip: 54, 460, soft 0.
- **As name-keyed sets** (`census_sets_4807.sql`, C-sorted `comm`): base-only 0 lines, tip-only 5 lines:
  - `G|spine.intake_overflow|intake_overflow_finished_names_its_report|spine.reports`;
  - four `R|…|intake_overflow_finished_names_its_report|…|A` rows: two on `intake_overflow` (tgtype 17 and 5) and two on `reports` (17 and 9).
  - That is exactly +1 edge × 4 RI triggers, all ALWAYS. The FK is MATCH SIMPLE (`'s'`) with `tenant_id` NOT NULL, and the tenancy-law test is green at the tip (`Ran 5 tests in 20.575s`, `OK`).
- **Cross-runs:**
  - base over the tip: `54 != 53` and `460 != 456`;
  - tip over the base: `53 != 54` and `456 != 460`;
  - reverted alone: the file equals the base blob `5a4f4f64`, so it is the first cross-run.
- **Widened by one:** `54 != 55`, and `460 != 461`. The RI failure is at `:392`, the count assertion, before the live leg.

### 4. `f033a8c0`: seven incumbent reads count active rows
The AST diff shows only SQL strings gaining `drained_at IS NULL` (twice hoisted into a local `waiting`), and the age test's copied string becoming `damper._AGE_SQL`. No assertion method, operand, message or test count changed: 58 + 21 test definitions at both ends.

| test | old read | new read | red at the product commit (mine) |
|---|---|---|---|
| `test_a_standing_tick_drains_a_queue_no_arrival_would_touch` | `count(*)` | `+ WHERE drained_at IS NULL` | `40 not less than 40` |
| `test_the_queue_empties_as_the_window_rolls` | `count(*)` | active | `40 != 0` |
| `test_a_row_with_no_source_channel_does_not_freeze_the_queue` | `source_channel IS NULL` | `AND drained_at IS NULL` | `6 != 0` |
| `test_any_undrainable_row_quarantines_door_r3a` (3 subtests) | `count(*)` | active | `1 != 0` ×3 |
| `test_data_failures_are_still_poison_door_r5a` | `count(*)` | active | `1 != 0` |
| `test_full_queue_still_drains_door_r2_1` | `count(*)` before and after | active | `41 not less than 41` |
| `test_queue_age_read_is_indexed_at_flood_scale` | EXPLAIN of a copy | EXPLAIN `damper._AGE_SQL` | `Seq Scan on intake_overflow` (regex `using intake_overflow_age\b` not found) |

- **Base tests over the tip product:** `Ran 79 tests in 162.478s`, `FAILED (failures=9)`. These are exactly the seven, with the maker's values verbatim. The witnesses are green.
- **Tip tests over the base product:** `Ran 79 tests in 152.224s`, `FAILED (failures=4, errors=5)`.
  - The reds are the eight witnesses (red by design at the base) and the age test (`AttributeError: … no attribute '_AGE_SQL'`).
  - **The other six moved reads are green over the base product, which DELETEs.**
- **The DELETE restored** in my copy of the tip's `damper.py`, uncommitted, each restored clean (`porcelain=[]`, `diff-exit=0`):
  - **all three sites, one hunk** (`_FINISH_SQL` made a DELETE): `Ran 79 tests in 155.494s`, `FAILED (errors=4)`.
    - All seven reads are green.
    - Red, each with `InsufficientPrivilege: permission denied for table intake_overflow`: W1, W2(a), W2(b) and W2(d).
  - **transfer only:** W1 and W2(d) red;
  - **poison arm only:** W2(a) red;
  - **sweep only:** W2(b) red;
  - each per-site run was `Ran 15 tests`, and the seven reads were green in every one.
  - **DELETE plus a `GRANT DELETE … TO spine_app` in 0129**, to show the witnesses' teeth go beyond the privilege (`Ran 17 tests in 110.602s`, `FAILED (failures=5)`):
    - L6 refuses the `GRANT`;
    - W1: `0 != 2 : nothing is deleted: both rows are still there`;
    - W2(d): `None != (True, {}, '…')`;
    - W2(a) and W2(b): `None != (True, {}, None)`.
- **Judgment:**
  - The seven reads can pass a product that deletes. They never witnessed never-delete: before the move they asserted deletion. Never-delete is held by W1 and W2, through the privilege, through their own presence assertions, and through L6 on any grant.
  - The only class the old reads refused that the new reads accept is "a drained row is still present", which ruling 160 makes the law.
  - A finish without a transfer is refused by the store: the CHECK, the dead-letter tie and the FK (W2(d) and W-A1, by their bytes; I did not re-run maker 4770's σ table).
  - The age move is stricter. **No weakening.**
- **Tip, both modules whole:** `Ran 79 tests in 144.781s`, `OK` (wall 145.1 s).

### 5. The residuals
- **x1 is introduced by this landing; it is not a ceiling that existed before.**
  - At the base, `test_claim_order_matches_the_law` (`test_damper.py:1413-1422`) read 0010, the claim index's live definer. At the tip the live definer is 0129, and the tripwire still reads 0010.
  - My σX (0129's array order drifted): the tripwire stays green, `test_drain_claim_is_indexed_at_flood_scale` goes red (`Seq Scan` and a `Sort`), and `test_overflow_orders_tripwire_and_lep_first` stays green.
  - The tripwire's own refusal set is unchanged: it still refuses a `_CLAIM_SQL` drift and a 0010 drift. What is lost is the text check on the new surface, and the plan test (the guard the tripwire's docstring names) refuses that surface.
  - So this is a ceiling the landing introduces, not a weakening of an existing check. A later witness unit owes the re-aim.
- **s20** is a new property (the claim index is partial) that nothing covered before. It costs size only, measured green. It is not a weakening.

### 6. The draft register entry (builder report, "Draft register entry"), against the precedent of entries 17, 18 and 19
**Present:**
- what changed;
- why (ruling 160);
- the rule and what moved it: 106 → 108, 0129 = 2, RLS 64, the L6 list in file order, 53 → 54 and 456 → 460 (+1 × 4), soft 0, the seven reds;
- the four commits;
- the doors, as placeholders;
- disclosed ceilings: an anchor is a count; s20; s15; s22; W1's timing-dependent refusal of s12; x1;
- "Revert: with 0129, never alone";
- the digest.

**Missing:** listed under A1.

## What a person sees
Nothing. These are test instruments only, and no word or screen moves in the four commits. What the product changes for a member or an operator is door 4806's to judge.

## BLOCKING
**None.**

## Advisory
- **A1. The draft register entry needs, by its own precedent:**
  - the "admits beyond the range: nothing" line, with my set measurements (governed and RI: base-only 0, tip-only exactly 0129's FK, ×4; 0001–0128 byte-unchanged);
  - the token-list ceiling and the byte proof, on entry 17's precedent. 0129's three `DROP INDEX` statements name exactly `intake_overflow_claim_by_channel`, `_age` and `_unchanneled`, each re-created under its own name in the same file. Each non-re-creation or foreign drop is refused by named plan tests and W3 (my σI runs), and by the apply harness's four-name census, by reading only;
  - the f033a8c0 consequence: the seven reads pass a deleting product (σD), so never-delete rests on W1/W2 (σD per site; σD+GRANT);
  - x1 classed as introduced by this landing, with its owed re-aim named;
  - the RI test's live leg: it sets `session_replication_role`, so doors run it only in red configurations, as entry 19 discloses;
  - "No reversal has been run", and the revert sequence (newest first; `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs), with `f033a8c0` explicitly in the never-alone set. My cross-run shows the base reads red ×9 over the tip product;
  - the product counterpart `68bc592a` named, and how each sha is found on `main` (`cherry picked from` lines);
  - "seven reads" defined as 7 tests and 9 assertion failures (r3a has three subtests).
- **A2. Re-measure at integration.**
  - The figures were measured at `0a948bfb`. The plan's cut puts this unit after EM-2, and EM-2 is not in this base (builder's report).
  - The `"0129"` key, the 108 and the 54/460 move with the migration's final number and the landing's base.
  - A stale key fails closed by equality, both on the renumbered file and on whatever file takes 0129.
- **A3. Ruling 160 is not in this branch's ancestry.**
  - `git merge-base --is-ancestor 85434a0e 985fec62` exit 1, and the tip tree's `RULINGS_2026-09-30.md` ends at 149.
  - The instrument comments and messages cite ruling 160, so under rule 36 the landing must be cut on a base that carries it.
  - None of the four commits cites 172–174 or "kept forever" (grep count 0 each).
- **A4. Unmoved present-row reads of the queue.**
  - `git grep` finds about 30 lines across `test_damper`, `test_drain_worker`, `test_api`, `test_console_quarantine` and `test_sms_help`. None asserts absence after a drain (both modules are green at the tip).
  - Some messages now read more than their query checks. Example: `test_damper.py:1785` says "the queued row did not survive…", but the query checks presence, which a finished row also satisfies.
  - By reading only, the adjacent `staging_quarantine == 0` assertion and the store's dead-letter tie cover a wrongful finish there; I drove no σ for it.
  - Owed: a classification sweep (presence is lawful, or the read should move to active) by a later witness unit or by door 4806.
- **A5. Downgrading either of 0129's triggers from ALWAYS is refused only by the ALWAYS anchor's count** (σA). This is the existing count ceiling; the entry's "an anchor is a count" covers it, and it could name these two triggers.

## Could not verify
- **The RI test green at the tip.** Its live leg sets `session_replication_role`, which is behind my wall. I ran it only in red configurations (both cross-runs and the 461 widening, each failing at the count assertion), and took the green figures (460, soft 0) from the test's own SQL.
- **`db/apply_harness.py`.** It hard-codes the shared `spine-scratch-pg`, so I did not run it. Its four-name census holding at the tip, and refusing σI, is by reading only.
- **The full oracle and CI's Python 3.12.** Not run. All my runs were Python 3.14.3.
- **Not re-run by me:**
  - maker 4770's 22 sabotages (except s20);
  - s15, s22, and W1's timing-dependent refusal of s12;
  - E\* under my sabotages.
- **The partition, shard seconds and `archmap --check`.** Not measured; they are door 4806's.
- **The A4 audit** of the unmoved present-row reads.
- **Maker 4770's report.** Not read; the plan was read only in part.

## Closure
- **Container.** `spine-intake-test-pg-4807` is absent (`docker ps -a --filter` printed 0 lines). It was removed with its volume by `db_util.stop_db` (`docker rm -f -v`). I touched no other container, and never `spine-scratch-pg`.
- **Worktrees.** Both scratch worktrees were clean (`porcelain=[]`) and removed (`git worktree remove`, exit 0 each). W2's own status shows 0 lines. No process of mine remains.
- **Harness refusals:** none.
- **My slips:**
  1. zsh did not split `$IDS`, so the first per-site DELETE loop ran no test (a loader error each time). Each restore was clean, and I re-ran with an array.
  2. My first census-set SQL had a type error (`text || "char"`), which I fixed with casts. It was read-only.
  3. Some read-only commands ended in `| grep`, `| wc` or `| cut`. No exit status decided an action through a pipe.
  4. One `ps` check matched its own grep shell.
- **Cost.** By the harness counter, about 303,000 tokens: 14,976,644 at the brief, about 14,674,000 at close.

SAFE
NO
