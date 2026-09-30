*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4768 (PII-1 builder)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4768: PII-1-B, the builder of the person-data guard's E.164 cure

I built the cure, and every witness maker 4758 wrote is green at my tip. I changed none of those witnesses. Nothing was pushed, because both briefs say not to.

**Clock:** `date` read `Wed Sep 30 23:22:12 IST 2026` at the start and `23:46:11 IST` at closure.

**Effort:** I ran as Opus 5.5, as my definition sets it (extra-high); the founder asked for high. I cannot read my own effort setting from inside the run.

## Summary

**Commits** on the local branch `claude/pii1-e164-build-4768` (in W2's object store), on top of maker 4758's `e05e66e5`:
- `985042b8641a6cfabd80a4c250651dd5fc20a39c`: `fix: the person-data guard sees a number written in E.164, and admits a number only when the whole of it is the fiction (PII-1)`
- `954e5804caff020f2ef7721a5cb966163caf1584`: `test: the verbatim-record table pins the three landed records the E.164 scan newly sees (PII-1, the plan's F-1 option (a))`

**Tip:** `954e5804caff020f2ef7721a5cb966163caf1584`, tree `641ebbe805623961ff0613aa2201578c97591c58`.

**Not pushed.** The branch sha is local only. My system prompt says a maker pushes, but both briefs forbid it, and the unit brief governs.

**What the unit now does:**
- The guard sees `+` followed by 8–15 unseparated digits, in every reader of `pii.py`.
- A telephone hit is admitted only when the whole hit is a NANP fiction number.
- The two fixture files hold fiction only.
- Three landed records are pinned by digest rather than edited.

**`git diff --stat e05e66e5`:** `4 files changed, 126 insertions(+), 24 deletions(-)`

## Basis

- **Base:** `e05e66e513d9c1c18d5675d1a754b7936a8c8010`. `git rev-parse claude/pii1-e164-witness-4758` in W2 returned exactly that sha. It sits on `aec4670b`.
- **Worktree:** made with the brief's exact command at `~/Work/.libration-platform-worktrees/pii1-e164-build-4768`.
- **Import root, printed once:** `packages from ~/Work/.libration-platform-worktrees/pii1-e164-build-4768/packages/__init__.py …/packages/spine/pii.py`
- **Read whole:** both briefs; the plan; door 4751's report; the witness maker's brief and report; THE_HANDOFF §2, §3 and §8 (with 8.8); TESTING_DOCTRINE.
- **Read in part:**
  - rulings 63, 64 and 89 of 2026-09-24;
  - ruling 6 of 2026-09-05;
  - STANDING_AUTHORITY sets 1–3, the structural rules and the :220 amendment;
  - CHECKER_CHANGES entries 21–22, for the entry's shape.

**Facts in the briefs or the plan that were wrong or incomplete against the bytes:**

1. **`main` has moved.** W2's `origin/main` is now `85434a0e40a8` ("records: part 15 of 2026-09-30, re-cut (A)"). That is one commit past `aec4670b`: 12 files and 1,082 insertions, 0 of them under a walled prefix (counted by name only). The briefs give `main = aec4670b`. I built on the brief's base and ran `check_landing` against `aec4670b` as told. Whether the cure refuses anything in those 12 files is **not established** (see Could not verify).
2. **The plan's §9 says `test_send_worker.py:306/316` were "Not read."** I read them, value-free, and asserted by script:
   - `:306`'s refuse set equals the endpoint the `:183` f-string seeds for `d1-ref-01` (i=1);
   - `:316`'s ambiguous set equals the endpoint seeded for `d1-amb-00` (i=0);
   - the f-string runs over `people ≤ 3` (i = 0..2) and makes nine-digit forms: the fiction plus one digit.
3. **The plan's §9 asks which `test_lifecycle` occurrence repeats a value.** Lines 543 and 566 share one value. The script found 9 hits across 8 distinct values.
4. **The plan's pin command depends on the working directory** (door 4751's A10). I ran it with absolute paths (`<S>/4768/pins.py`).
5. **The two briefs give different trailers.** The standing brief's trailer carries a Fable co-author line; the unit brief's does not. I followed the unit brief: one `Claude-Session` line and the Opus line only.

## What was built

**`packages/spine/pii.py`** (plan §1; door 4751's A1, A2 and A3):
- `PHONE` gains the alternative `rb"|\+\d{8,15}(?!\d)"`, appended last. It has no hex lookaround, and the Q-39 branch is untouched.
- `ALLOWED_PHONE` becomes the anchored rule `\A(?:\+1[ .-]?)?(?:1[ .-])?(?:\(?\d{3}\)?[ .-]?)?555[ .-]?01\d\d\Z`.
- **The prose:**
  - CHECKED adds "unseparated `+` international (E.164)" and says which grouped `+CC` forms are seen.
  - NOT CHECKED is marked "NOT exhaustive" and names the misses door 4751 listed: "unseparated", the `00` prefix as its own item, `+33 6…`, `+91 NNNNN NNNNN` and `+44 (0)`.
  - The branch comment corrects §1's "a shape no earlier branch can match": it names the one span that moves.
  - It also corrects "no digest … carries one", which door 4751's A1 showed is false for base64.
- **The `ponytail:` ceilings the brief asked for are named** (quoted in Departures):
  - the rule's comment names over-refusal classes (iv) and (v);
  - a separate comment on the new branch says W2's hex look-behind sabotage is witnessed at pattern level only.

**`packages/spine/tests/test_fictional_register.py`:**
- **Header** (plan §1; A3's mirror): the CHECKED and NOT CHECKED lists now match `pii.py`'s. This is in commit 1.
- **Commit 2:**
  - `_VERBATIM_RECORD` goes from 1 row to 4. The three new rows are:
    - `research/FORK_SWEEP_RAW.md`, `8a59780b…`;
    - `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md`, `7a8e1bad…`;
    - `fix_plan.md`, `905a4377…`.
  - The comment above the table gains the rows' reasons, dated, and says the line number is not part of the pin (A9).
  - The announcing heading becomes "ONE NUMBER IN ONE FILE, PER ROW (four rows since PII-1, below)", per THE_HANDOFF §3.15.
  - `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS` pins the same four digests.
- **Unchanged:** the `+44` tuple line (checked byte-identical at the tip) and every line maker 4758 wrote. Of the 263 lines 4758 added, my commits delete or change 0.

**`packages/spine/tests/test_lifecycle.py`** (plan §1):
- The 8 refused values move to `+1` 555-0150 … 0157.
- The one repeated value stays repeated, as `+15550156` at lines 543 and 566.
- The file used none of 0150–0157.

**`packages/spine/tests/test_send_worker.py`** (plan §1):
- The `:183` f-string `f"+1555010{i:02d}"` becomes `f"+155501{i:02d}"`, the short fiction 0100–0102.
- `:306` becomes `{"+15550101"}` and `:316` becomes `{"+15550100"}`, so each still names its member.
- `:635` becomes `+15550140`, which differs from every seeded endpoint.

**Files at the tip** (lines, sha256 first 16 hex):

| file | lines | sha256 (16) |
|---|---|---|
| `packages/spine/pii.py` | 232 | `a7a18a8f8cd5e5b2` |
| `packages/spine/tests/test_fictional_register.py` | 1619 | `4393a6e723a4b52a` |
| `packages/spine/tests/test_lifecycle.py` | 1555 | `01b0db0787b3705b` |
| `packages/spine/tests/test_send_worker.py` | 1058 | `38df0946bdba8193` |

- **Numstat, commit 1:** `59 6 pii.py`, `15 2 test_fictional_register.py`, `9 9 test_lifecycle.py`, `4 4 test_send_worker.py`.
- **Numstat, commit 2:** `39 3 test_fictional_register.py`.
- Each commit's `Work manifest:` was checked equal to its `git show --numstat`.

## The witnesses

Maker 4758 committed them red. At my tip they read as follows:

**W1**, `SPINE_TEST_WORKER=4768`:
- `[tip-W1] HEAD=954e5804 dirty=0 exit=0 wall=18.1s` · `Ran 2 tests in 17.457s` · `OK`

**W2–W5**, through the pii-lint row:
- `[tip-piilint] HEAD=954e5804 dirty=0 exit=0 wall=29.5s` · `Ran 31 tests in 29.163s` · `OK`
- **W2 was never run under a sabotage.** At the tip, a probe of W2's 14 forms reads `forms UNSEEN: 0 of 14`.

**The σ runs.** I re-applied all 21 sabotage diffs from `<S>/4758/sigma/` to my committed `pii.py`, uncommitted, one hunk each (its report counts 22 in one place and 21 in another; the directory holds 21 plus `cure.diff`).
- Per σ I ran the detector, W3 alone (it reads no file), the W2 pattern probe, and W1 for the two σ where W1 is named or is the signal control.
- After each σ the script printed `restored: cmp-equal-to-HEAD=True porcelain-empty=True`. After the batch, `cmp` of `git show HEAD:pii.py` against the file gave `cmp=0`.
- Diffs are in `<S>/4768/sigma/*.diff`; full outputs are in `<S>/4768/sigma-all.txt` and `runs/sigma-*.out`. The batch ran 23:42:51–23:43:42 IST.

| σ | what turned red |
|---|---|
| alt-deleted | W1 `FAILED (failures=2)`, `AssertionError: Lists differ: ['u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8'] != []` on both legs · W4, all 7 settings plus `PersonalDataInPrompt not raised` · W2 probe UNSEEN: the six E.164 forms |
| lookahead-hex | W4 `[glued to field names]` · W2 probe `['Caller..Digits']` |
| lookbehind-hex | detector `OK`, W3 `OK`; **only** W2 probe `['Called+']` (the ceiling named in `pii.py`) |
| ceiling-dropped, ceiling-sixteen | W3 `(quiet='+1759236000000000')` `FAILED (failures=1)` |
| floor-seven | W3 `(quiet='+1048576 bytes')` `FAILED (failures=1)` |
| plus-forgotten | W3 `FAILED (failures=8)`; detector `FAILED (failures=4, errors=1)` |
| plus1-only | W4 `[+44]`; W5 `[+44 then the fiction seven]` |
| ceiling-eleven | W4 `[+44]` |
| rule-unanchored | W5 refused side, all five, `FAILED (failures=5)`; **W1 `Ran 2 tests in 18.803s` `OK`** |
| rule-no-Z | W5 `[the fiction and one digit more]` |
| rule-no-A, rule-any-cc | W5 `[+44 then the fiction seven]`, `[+44, space-grouped]` |
| rule-no-plus1 | W5 admitted side, 4 subtests |
| rule-no-sep-after-plus1 | 2 subtests |
| rule-no-longdistance | `[long-distance 1-]` |
| rule-no-parens | `[parens]` plus the incumbent `test_the_fictional_register_is_clean` |
| rule-no-areacode | `FAILED (failures=6, errors=1)` |
| rule-no-sep-in-fiction | `FAILED (failures=5, errors=1)` |
| floor-nine | `[E.164, the fixtures' short form]` |
| rule-wider-range | only the incumbent `test_a_real_phone_is_caught` |

Every row matches maker 4758's named red.

## Runs

Every run went through `<S>/4768/run.py`, which records the interpreter's own exit status, HEAD, the dirty count and wall time.

| run | result |
|---|---|
| detector and W3, uncommitted, before commit 1 | `Ran 13 tests in 0.001s` `OK`; `Ran 1 test in 0.000s` `OK` |
| **control:** pii-lint row at `985042b8` (the cure, no pins) | `exit=1 wall=28.5s` · `Ran 31 tests in 28.145s` · `FAILED (failures=1)`, only `test_every_telephone_number_is_in_the_fictional_register`, naming exactly `['exchange/blind-investigation-2026-09-01/FABLE-RECORD.md', 'fix_plan.md', 'research/FORK_SWEEP_RAW.md']`. No walled path was named. |
| pii-lint row at the tip | `exit=0` · `Ran 31 tests in 29.163s` · `OK` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. No map commit was needed: no symbol moved. |
| `test_suite_integrity` + `test_archmap` | `Ran 19 tests in 43.724s` `OK` (44.0 s) |
| `test_tenancy_guard` (run because `:635` edits a SQL string) | `Ran 11 tests in 18.405s` `OK` |
| `test_lifecycle` | `Ran 35 tests in 21.092s` `OK` |
| `test_send_worker` | `Ran 20 tests in 19.358s` `OK` |
| `test_console_instruction`, `test_notice_templates`, `test_sms_inbound`, `test_prompts`, `test_corpus` | `Ran 167 tests in 231.608s` `OK` |
| `test_check_landing`, `test_session_tool`, `test_landing_control` | `Ran 317 tests in 134.491s` `OK` |
| `evals/check_landing.py --base aec4670b… --head HEAD` | `exit=0` · `• person-data: ✓ clean over 417 added line(s) in 7 file(s)` · `check_landing: ✓ all five checks clean` (sealed ✓, append-only ✓ with `fix_plan.md untouched`, trailers ✓ over 5 commits) |

No web work, so no web runs.

## Instruments

**What moved:**
- `_VERBATIM_RECORD`: 1 row → 4 rows.
- Its pin on the pins, `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS`: 1 digest → 4.
- The scanner's pattern and its admission rule (commit 1).

**The measurement:**
- At the cure without the rows, the row refuses exactly those three files. That is the control that the pins have teeth: the module as committed, run by the row's own command.
- The existing digest `a28583fa…` still matches its hit (`pins.py`).
- Each new value occurs once in its file.

No bound file changed; none of the four paths is in `tools/stranger_sources.json`. No sealed file changed (confirmed by `check_landing`).

**Draft register entry (the hand enters it; I did not edit the register):**
- **Heading:** `## N · 2026-09-30 — the person-data guard sees a number written in E.164, and the register admits a telephone number only when the whole number is the fiction (PII-1; rulings 64, 89)`
- **What changed:**
  - `packages/spine/pii.py`: PHONE gains `\+\d{8,15}(?!\d)`, appended last; ALLOWED_PHONE is anchored to a whole NANP fiction number.
  - `test_fictional_register.py`: the header mirror, and `_VERBATIM_RECORD` 1 → 4 rows with the pin on the pins moved alike.
  - Fixture values in `test_lifecycle.py` and `test_send_worker.py` moved into fiction.
  - The witnesses: maker 4758's `db5ab0c2`, `18d95c42`, `e05e66e5`.
- **Why:** investigator 4744's G-1, re-measured by plan 4748 and door 4751.
- **Checks before and after:**
  - Every hit main refused is still refused or still pinned.
  - Check 5, and the template, console, prompt, corpus and pause guards, apply no pin and refuse strictly more.
  - Over-refusals disclosed as `ponytail:` in `pii.py`: A1's non-number classes, and A2's (iv) and (v).
- **Commits:** `985042b8`, `954e5804` (local; the landing's shas replace these).
- **Doors:** the ordinary door and the bypass door. The bypass door is charged with the three pins and the anchored rule; F-1 goes to the founder if it reads the rows as a weakening.
- **Disclosed ceilings:**
  - the missing hex look-behind is witnessed at pattern level only (W2 walks the tree);
  - the pins are (path, digest), not line-bound;
  - W1 drives one spelling.
- **Revert:** `git revert` of the landed commits, newest first (no migration, no data). Reverting the pins alone re-reddens the tree scan on three records. Reverting the cure alone leaves three inert pins; the cure commit's fixture values stay lawful fiction under the old rule.
- **Digest:** the next digest after the landing.

## Words and screens

None. No member or operator sentence and no screen changed.

## Departures

1. **Two commits, not one.** Commit 1 holds the cure, the header and the fixtures; commit 2 holds the pinned-set move. The standing brief's instrument rule puts a pinned-set move in its own commit, and this split makes the cure commit the pins' control.
2. **The `:183` f-string moved with `:306`/`:316`.** The plan made this conditional, and the condition holds (see Basis 2).
3. **The pin table's heading line was edited** (§3.15), and the comment adds the line-not-in-pin disclosure. Door 4751's narrower (path, line, digest) triple was not taken; the table has no such form.
4. **Three `ponytail:` comments,** each with its ceiling and upgrade:
   - `pii.py`, the E.164 branch: fail-safe over-refusal of non-numbers (base64, semver build metadata, `x+N…`, signed quantities, form bodies). Upgrade: decode the field before the scan.
   - `pii.py`, the same branch: the missing hex look-behind is witnessed at pattern level only. Upgrade: a pattern-only leg outside the tree walk.
   - `pii.py`, ALLOWED_PHONE: over-refused fiction classes (iv) and (v). Upgrade: admit those spellings by name.
5. **No map commit:** `--check` is byte-equal.

**What the brief asked that I did not do, and why:**
- **Push:** forbidden by both briefs.
- **The Fable co-author line:** the unit brief governs.
- **Running W2 under a sabotage:** forbidden by A8; I used the probe only, as the brief says.

## For the ledger

This is a claim for the landing: no ledger row moves, and R-ALL.person-data stays as it stands. Admitting W1 to E\* is the hand's dated append (the plan's D-7).

## Could not verify

- **The integrated tree under the cure.** I did not run the pii-lint row on `main` at `85434a0e` (records part 15 re-cut A) or on r17 `d3c31be4` plus this unit. So whether part 15's added files, or r17's modules, are refused under the cure is not established (A13). The integrator's pii-lint row and `check_landing` on the landing base are the witnesses.
- **CI on Linux with Python 3.12, and the full oracle.** Not run: journeys, the living loop, and every module not listed above.
- **Shard runtime:** not measured (no new module).
- **Tokens spent:** not measured.
- **My own effort setting:** not readable.

What is established: at this tree, the pii-lint row read every tracked path by machine and named only those three non-walled files at `985042b8`, and nothing at the tip. So no walled tracked path carries a span the cure refuses, as the committed scanner reads it.

## Closure

- **Worktree:** clean at the tip; `git status --porcelain | wc -l` printed `0`. It is left in place for the door and integration.
- **Container and volume:**
  - `docker ps -a | grep -c 4768` printed `0`, and no volume is attached to a 4768 container.
  - Two unattached volumes (`23bbc65f`, `b5747916`) were created at 23:44:05 and 23:44:11 IST, after my last Docker use ended at 23:43:42. They are not mine, and I touched them and no other agent's container.
- **Scratch:** only under `<S>/4768/`: scripts, `runs/`, `sigma/` and the commit messages.
- **Refusals:** the harness refused nothing.
- **My slips, disclosed:**
  1. **A network query.** In the closure command I ran `git ls-remote --heads origin claude/pii1-e164-build-4768 | wc -l`. That is a read-only network call the standing brief forbids ("no network"), and a pipe hid its exit status. It printed `0`. Nothing was pushed.
  2. **A non-fiction literal in a scratch file.** `<S>/4768/sigma.py` carries a copy of the W2 tuple's in-tree `+44` drama-range literal as a probe form. That is outside this register (555-01xx only), written into a file I created, against the brief's values law. It was never committed.
  3. **Other phone-shaped output in scratch.** A value-free scan of my 113 scratch files flags phone-shaped hits in:
     - `tfr_full.py`: a copy of the tracked scanner file;
     - `sigma.py`: the literal above;
     - `sigma-all.txt` and two `runs/sigma-*-W3.out` files: W3's own failure messages under two sabotages, printing a microsecond epoch and sha-digest fragments.

   None is person-data.

**Revert** (append-only, newest first):
`git -C "$HOME/Work/.libration-platform-worktrees/pii1-e164-build-4768" revert --no-edit 954e5804c 985042b86`

**Branch sha:** `954e5804caff020f2ef7721a5cb966163caf1584`, **not pushed**.
