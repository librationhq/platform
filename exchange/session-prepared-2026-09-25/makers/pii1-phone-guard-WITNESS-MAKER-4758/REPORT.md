*Saved by the orchestrator from maker 4758 (PII-1 witnesses, red first)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4758 — PII-1-W: the witnesses for the person-data guard's E.164 cure, committed red first

## Summary
- **Commits** on `claude/pii1-e164-witness-4758`, oldest first:
  - `db5ab0c2e3fa0aa9553241dcbd9b58e06345ea58` `test: PII-1's witnesses, red first — a number written in E.164 is caught and never reaches the mind`
  - `18d95c428efaed00959c23cfc80c2b90fde913dd` `chore: ARCHITECTURE_MAP.md regenerated`
  - `e05e66e513d9c1c18d5675d1a754b7936a8c8010` `test: W1's docstring says which of its messages could carry the number`
- **Tip:** `e05e66e513d9c1c18d5675d1a754b7936a8c8010`, tree `8052eb341e711f11e498bbbcb258aaf7f50946ab`.
- **Not pushed.** Your unit brief says "Do not push" and it governs; the standing brief says the same. No branch sha was pushed.
- **What the unit does now:** W1–W5 of investigator 4748's plan (§5) are committed with plan door 4751's advisories A4–A8 folded in. Each is red at its named first assertion against today's `packages/spine/pii.py`, and each goes green under the plan's §1 cure, which I applied uncommitted and then restored. No byte of `pii.py` and no fixture value changed in any commit.
- **Clock:** `date` read `Wed Sep 30 22:41:06 IST 2026` at the start and `23:07:30 IST` at closure.

## Basis
- **Base:** `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. `git rev-parse origin/main` in W2 returned exactly that.
- **Worktree:** made with `git -C "<W2>" worktree add -b claude/pii1-e164-witness-4758 "$HOME/Work/.libration-platform-worktrees/pii1-e164-witness-4758" aec4670b…`. Every run was rooted there; `packages=…/pii1-e164-witness-4758/packages/__init__.py` was printed once.
- **Read whole:** both briefs; the plan (`C:…/investigations/pii1-phone-guard-E164-PLAN-INV-4748/PLAN.md`); door 4751's report; THE_HANDOFF §2, §3 and §8 (with 8.8); TESTING_DOCTRINE; STANDING_AUTHORITY; rulings 63, 64 and 89 of 2026-09-24; ruling 127 of 2026-09-30; ruling 6 of 2026-09-05.
- **Read in part:** `pii.py`, `test_pii.py`, the `test_fictional_register.py` sections the unit touches, `test_living_loop.py` (fixtures, `prepare_living_campus`), `worker.py` (`Understanding`, `_understand`, `beat`), `app.py` routes, `pipeline.py::_land_for_a_human`, the `check_landing` check-5 code, `test_suite_integrity`, `test_tenancy_guard`, `statespec_shards.partition`, `archmap`.
- **Verified against the bytes:** every line citation the plan uses to build W1 holds: `prepare_living_campus:404`, `_confident:170`, `T1:100`, `NOW:107`, `SEAT:109`, `PW:117`, `EP:127`, `OKAFOR:124`, `Understanding:329`, `beat:1646`, `prompts_for:636`, `DbProviderHealth:83`, `app.py:622` and `:704`, `console_api.py:895`.

**Facts in the briefs or plan that were wrong or incomplete against the bytes:**
1. **Adding W2's forms by appending to the tuple would refuse the landing.** The plan does not warn of this. The tuple's last line carries the existing `+44 20 7946 0958` literal. That value is outside this register: my added-line probe read it as `base=['phone'] cure=['phone']`. Check 5 (`evals/check_landing.py::check_person_data`) reads every added line and skips none of this module. My first draft appended to the tuple and the probe flagged that line. I moved the new forms in front of it, so the line is byte-identical. The builder must not touch that line either.
2. **A8 makes W2's own sabotage impossible to run lawfully, for me and for the builder.** W2's first statement walks the whole tracked tree. Running W2 under any sabotaged `pii.py` would be a modified scanner reading every tracked path, which A8 and ruling 63 forbid. So W2's only unique sabotage (a hex look-behind on the new alternative) is shown here by a pattern probe of W2's own forms, never by running W2 itself.
3. **The standing brief's trailer adds a second co-author line.** It has `Co-Authored-By: Claude Fable 5.1` beside Opus. The unit brief gives only the Opus line, and I followed the unit brief.
4. **The system prompt says a maker pushes its branch.** Both briefs forbid pushing, so I did not push.
5. **The plan's §8 predicts W2 red as `FAILED (failures=1)`.** I measured 6 failures, one per new form: A4's five plus A6's `Called+…`. The hand's brief had already corrected this, so it is not an error in the brief.

## What was built
**`packages/spine/tests/test_your_number_never_reaches_the_mind.py`** (new) — **W1** (plan §5):
- One database class, `YourNumberNeverReachesTheMind`, with two tests: `test_a_number_TYPED_on_the_web_never_reaches_the_mind` and `test_a_number_TEXTED_never_reaches_the_mind`.
- Each test drives the public route, then one real `worker.beat`. The beat carries the ratified `prompts_for` (checked with `assertIs`) and a spy that records, per step, whether the prompt carried the digits.
- The plan's assertions 1–7 follow in order.
- The number is assembled at run time from the same fragments `test_pii` uses.

**`packages/spine/tests/test_pii.py`** — **W4** and **W5** (plan §5):
- Two assembled values: `_REAL_E164` (the E.164 spelling of `_REAL_PHONE`) and `_REAL_E164_UK` (Ofcom's drama range, which reaches nobody).
- W4: `test_a_number_in_E164_is_caught_WHEREVER_it_sits` (7 settings) and `test_an_E164_number_in_a_prompt_RAISES_and_is_NEVER_echoed`.
- W5: `test_a_number_that_only_CONTAINS_the_fiction_is_NOT_fiction` (5 forms, all assembled, A6's trailing digit included) and `test_the_fiction_in_EVERY_SPELLING_is_admitted_and_ADDRESSES` (the plan's 7 fiction literals).
- Every subtest is labelled by its setting, never by its value.

**`packages/spine/tests/test_fictional_register.py`** — **W2** and **W3**:
- W2 (`test_the_TELEPHONE_pattern_is_not_vacuous`) gains six fiction forms, `Called+16175550142` among them (A6). Its docstring now says what it is redundant with (A7).
- W3 (`…does_not_cry_wolf`) gains seven quiet forms, the `+` then seven digits among them (A5). Its docstring names the sabotages that redden it.

**`ARCHITECTURE_MAP.md`** — regenerated in its own commit, because the new test file name moves it (register entry 3's rule).

| file | lines | sha256 (16) | numstat vs base |
|---|---|---|---|
| `packages/spine/tests/test_your_number_never_reaches_the_mind.py` | 174 | `af7c5ddc46ce57e0` | 174 0 |
| `packages/spine/tests/test_pii.py` | 418 | `a0654b71ae935908` | 80 0 |
| `packages/spine/tests/test_fictional_register.py` | 1570 | `a383ad43be59852b` | 35 3 |
| `ARCHITECTURE_MAP.md` | 1590 | `e0e615b063a737e9` | 2 1 |

`git diff --stat aec4670b HEAD`: `4 files changed, 291 insertions(+), 4 deletions(-)`.

## The witnesses
- **The cure** is the plan's §1 as written: the appended alternative `\+\d{8,15}(?!\d)` and the anchored admission rule. It was applied uncommitted to WT's `pii.py`; the diff is `<S>/4758/sigma/cure.diff`.
- **Each sabotage** is one hunk of that cure. Each was applied uncommitted, its diff saved under `<S>/4758/sigma/<name>.diff`, and then `pii.py` was restored. The script printed `restored; porcelain empty: True ; HEAD: 18d95c428…` after every batch.

**W1**
- **Red** (at `db5ab0c2` and again at the tip `e05e66e5`), both legs: `AssertionError: Lists differ: ['u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8'] != []` · `Ran 2 tests in 16.801s` · `FAILED (failures=2)`.
- **Green under the cure:** `Ran 2 tests in 17.361s` · `OK`.
- **σ `alt-deleted`** (the new alternative removed): `Ran 2 tests in 17.846s` · `FAILED (failures=2)`.
- **Stays green** (measured) under every other sabotage I ran against it: lookahead-hex, lookbehind-hex, ceiling-dropped, floor-seven, plus1-only, rule-unanchored, rule-no-Z, rule-no-A and rule-no-plus1. So W5 holds signal that W1 lacks.

**W2** (red at the commit, through the pii-lint row's own command)
- **Red:** six subtests, each `AssertionError: [] is not true : a natural prose form of a telephone number is invisible to the pattern`, for the forms `+16175550142`, `+15550142`, `To=+16175550142&From=+16175550143`, `Caller+16175550142Digits`, `Called+16175550142` and `tel:+16175550142` (all fiction).
- **Under the cure:** W2 itself was **not run** (A8, see Basis 2). A pattern probe of W2's 14 forms against the cured `PHONE` printed `forms UNSEEN: []`.
- **σ by probe:**
  - lookahead-hex → `['Caller..Digits']` (W4's `[glued to field names]` also reds);
  - lookbehind-hex → `['Called+']`, **and no other witness reds**: the detector reads `OK` and W1 reads `OK`;
  - alt-deleted → the six E.164 forms (W1 and W4 also red).

**W3**
- **Green** at the commit (`Ran 1 test in 0.000s` · `OK`) and under the cure (`OK`). W3 reads no file, so it was run alone.
- **σ `ceiling-dropped`:** `FAIL: … (quiet='+1759236000000000')` · `FAILED (failures=1)`.
- **σ `floor-seven`:** `FAIL: … (quiet='+1048576 bytes')` · `FAILED (failures=1)`. This is A5's form.
- **σ `ceiling-sixteen`:** the same sixteen-digit form.
- **σ `plus-forgotten`:** 8 quiet forms, among them the millisecond epoch, the run id and `20260930T182000+0530`. This is the docstring's claim, measured.
- W1 is green under ceiling-dropped and floor-seven (measured).

**W4**
- **Red:** seven subtests `AssertionError: Lists differ: [] != ['phone']` (`[bare] [prose] [form body] [glued to field names] [tel URI] [sms URI] [+44]`), and `AssertionError: PersonalDataInPrompt not raised`.
- **Green under the cure:** `PiiDetectorTest` `Ran 13 tests in 0.001s` · `OK`.
- **σ:** lookahead-hex → `[glued to field names]`; plus1-only → `[+44]`; ceiling-eleven → `[+44]`; alt-deleted → all seven, plus the raise.

**W5, refused side**
- **Red:** five subtests `Lists differ: [] != ['phone']`: `[straddle, bare ten] [straddle, E.164] [+44 then the fiction seven] [+44, space-grouped] [the fiction and one digit more]`.
- **Green under the cure.**
- **σ:**
  - `rule-unanchored` → all five red, while W1 stays `OK`;
  - `rule-no-Z` → `[the fiction and one digit more]` (A6);
  - `rule-no-A` and `rule-any-cc` → the two `+44` forms;
  - `plus1-only` → `[+44 then the fiction seven]`.

**W5, admitted side**
- **Red:** two subtests `AssertionError: False is not true`: `[E.164 with an area code]` and `[E.164, the fixtures' short form]`. This is A4's point, measured as it is.
- **Green under the cure.**
- **σ:** rule-no-plus1 → 4 subtests; rule-no-sep-after-plus1 → 2; rule-no-longdistance → `[long-distance 1-]`; rule-no-parens → `[parens]`; rule-no-areacode and rule-no-sep-in-fiction → 5 and 4 subtests, plus incumbent tests; floor-nine → `[E.164, the fixtures' short form]`.
- `rule-wider-range` is caught only by the incumbent `test_a_real_phone_is_caught`.

**For the builder's brief**
- Every sub-part of the §1 design I could isolate (22 sabotages) turns some witness or incumbent test red.
- **The only hunk with no witness it can lawfully run** is a hex look-behind on the new alternative. W2 alone catches it, and W2 cannot be run under a sabotage (Basis 2).
- The door's A2 classes (iv) and (v) — fiction followed by a separated digit group, and `+NPA55501xx` — are refused at run time by the cure. No witness asserts them in either direction; they are disclosed over-refusals for the builder's prose.

## Runs
Each run went through `<S>/4758/run.py`, which records the interpreter's own exit status, HEAD and the dirty count. Full outputs are in `<S>/4758/runs/`.

| run | HEAD | result | wall |
|---|---|---|---|
| `test_pii.PiiDetectorTest` | `db5ab0c2` | exit 1 · `Ran 13 tests in 0.003s` · `FAILED (failures=15)`; the 15 are all W4/W5 subtests, and the 9 incumbent tests pass | 0.3 s |
| W3 alone | `db5ab0c2` | exit 0 · `Ran 1 test in 0.000s` · `OK` | 0.1 s |
| W1 (`SPINE_TEST_WORKER=4758`) | `db5ab0c2` | exit 1 · `Ran 2 tests in 16.801s` · `FAILED (failures=2)` | 17.4 s |
| pii-lint row, exact command `python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` | `db5ab0c2` | exit 1 · `Ran 31 tests in 28.358s` · `FAILED (failures=21)`; 6 from W2 and 15 from W4/W5, and the tree scan is green with no path named | 28.6 s |
| the same command, control run at the base | `aec4670b` | exit 0 · `Ran 27 tests in 28.042s` · `OK` | 28.3 s |
| `tools/archmap.py --check` | `db5ab0c2` | exit 1 · `ARCHITECTURE_MAP.md differs from regeneration at line 964` (expected before the map commit) | 1.2 s |
| `test_suite_integrity` + `test_archmap` | `db5ab0c2` | exit 1 · `Ran 19 tests in 41.917s` · `FAILED (failures=1)` (`test_the_committed_map_is_the_tree`) | 42.1 s |
| `tools/archmap.py --check` | `18d95c42` | exit 0 · `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 1.1 s |
| `test_suite_integrity` + `test_archmap` | `18d95c42` | exit 0 · `Ran 19 tests in 41.398s` · `OK` | 41.6 s |
| `test_tenancy_guard` (W1 adds SQL; every statement carries `tenant_id = %s`) | `18d95c42` | exit 0 · `Ran 11 tests in 17.517s` · `OK` | 17.7 s |
| cure: detector / W3 / W1 | `18d95c42` + uncommitted cure | `Ran 13 tests in 0.001s` `OK` / `Ran 1 test in 0.000s` `OK` / `Ran 2 tests in 17.361s` `OK` | 0.2 / 0.1 / 17.9 s |
| 21 sabotages | `18d95c42` + uncommitted | as in The witnesses; outputs in `<S>/4758/sigma-all.txt` and `sigma-parts.txt` | 22:59:39–23:02:45 IST, then the parts batch |
| W1 | `e05e66e5` (tip) | exit 1 · `Ran 2 tests in 18.693s` · `FAILED (failures=2)`, the same §5 line | 19.3 s |
| pii-lint row | `e05e66e5` | exit 1 · `Ran 31 tests in 28.452s` · `FAILED (failures=21)`, the same 21 | 28.7 s |
| `test_suite_integrity` + `test_archmap` | `e05e66e5` | exit 0 · `Ran 19 tests in 44.104s` · `OK` | 44.4 s |
| `tools/archmap.py --check` | `e05e66e5` | exit 0 · byte-equal | 1.3 s |
| `evals/check_landing.py --base aec4670b --head HEAD` | `e05e66e5` | exit 0 · `• person-data: ✓ clean over 291 added line(s) in 4 file(s)` · `check_landing: ✓ all five checks clean` | 0.7 s |

- **Partition** (`<S>/4758/shards.py`, which uses the runner's own `discover()` and `partition()` at 6 shards): `modules before 153 after 154 added ['test_your_number_never_reaches_the_mind']` · `modules whose shard moved: []` · `new module's shard: {…: 4}` · `sizes before [26, 26, 26, 25, 25, 25] after [26, 26, 26, 26, 25, 25]`.
- **Added lines, value-free** (`<S>/4758/addedlines.py`, read by the base register and by the cured one): `added lines read: 291; flagged: 0`.
- **No web runs:** the unit has no web work.

## Instruments
- No census anchor, pinned set, `tools/`, `evals/`, `db/apply_harness.py` or bound file moved. None of my four paths is in `tools/stranger_sources.json` (count 0) or in `SEALED` (`[]`).
- The scanner module gains witness forms in two of its existing tests. No exemption table row changed, and `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS` is untouched. These forms are part of PII-1's instrument change under ruling 64, whose entry the landing enters.
- **Draft register entry** (the hand enters it; I did not edit the register):
  - **What changed:** PII-1's witnesses. W1 is a new end-to-end module. W2 and W3 add forms to the scanner's non-vacuity and quiet-side tests. W4 and W5 are four detector tests in `test_pii`. All are committed red against the unanchored, E.164-blind guard; the builder's commits then carry the pattern, the anchored rule, the three pins and the fixtures.
  - **Why:** investigator 4744's G-1, re-measured by the plan and door 4751.
  - **Commits:** `db5ab0c2`, `18d95c42`, `e05e66e5`, plus the builder's.
  - **Doors:** the ordinary door and the bypass door, which is charged with the three pins and the anchored rule.
  - **Disclosed ceilings:** W1 drives one spelling; W2's look-behind sabotage can be shown only at pattern level (A8).
  - **Revert:** `git revert` of the landed commits, newest first.
  - **Digest:** one line.

## Words and screens
None. No member or operator sentence and no screen changed.

## Departures
1. **W1 checks more than the plan's seven assertions.** It also checks, value-free, that the intake answer, the beat's report, every event payload (sealed and staged) and the ledger text never carry the digits. All of these were measured green under the cure. None comes before assertion 1, so the first red is unchanged.
2. **W5 is two methods,** one for the refused side and one for the admitted side, so that each side's red is its own.
3. **W2's new forms sit in front of the tuple's last line** (Basis 1).
4. **W3's values are my choice.** The run id `10987654321` starts `10`, which no NANP area code allows. I avoided the doctrine's real CI run id, whose digits would read as a Bulgarian number with a `+`.
5. **A docstring correction came after the map commit,** so the map commit is not the branch's final commit. The map did not move (`--check` is byte-equal at the tip), and integration can still redo that commit alone. I made a new commit rather than rewrite history.
6. **The SMS leg finds its card as the latest `spine.reports` row,** as the plan's prototype did.
7. **`ponytail:` at W1's `_NUMBER`.** Ceiling: one NANP E.164 spelling is driven end to end. Upgrade: add a leg if a length or setting ever takes a different path to the model.
8. **I applied the cure and the sabotages to `pii.py` uncommitted in WT,** then restored it. The unit brief's "no byte of `pii.py`" holds for every commit.
9. **One display command piped `run.py` into `grep`.** The recorded exit status is the interpreter's own, from `subprocess`, not the pipe's.

**What the briefs asked that I did not do, and why:**
- Push: forbidden by both briefs.
- The Fable co-author line: the unit brief governs.
- Running W2 under the cure or any sabotage: A8.
- The three pin rows, the fixture values and the `pii.py` prose: the builder's.

## For the ledger
A claim for the landing: this unit moves no ledger row. R-ALL.person-data stays as it stands. Admitting W1 to E\* is the hand's act, by a dated append after landing (the plan's D-7).

## Could not verify
- W2 under the cure or any sabotage. It reads the tracked tree, so I have a pattern probe only.
- The tree scan under the cure: the builder's five files and whether any walled path carries a newly refused span. It was not run by me.
- CI on Linux with Python 3.12, and the full oracle.
- Shard 4's runtime today.
- My own effort setting.
- Tokens spent on this unit: not measured.

## Closure
- **Worktree:** WT is clean at tip `e05e66e5`; `git status --porcelain | wc -l` printed `0`. The worktree is left in place for the builder and integration.
- **Container and volume:** my container went with its volume through `db_util.stop_db` (`docker rm -f -v`). `docker ps -a | grep -c 4758` printed `0`. The only volumes created in my window belong to `spine-intake-test-pg-4759` and `-4755`, not to me.
- **Scratch:** only under `<S>/4758/` (scripts, `runs/`, `sigma/`, commit messages). A scan of all 101 scratch files found none carrying any assembled value.
- **Refusals:** the harness refused nothing.
- **Revert** (append-only): `git -C "$HOME/Work/.libration-platform-worktrees/pii1-e164-witness-4758" revert --no-edit e05e66e51 18d95c428 db5ab0c2e`.
