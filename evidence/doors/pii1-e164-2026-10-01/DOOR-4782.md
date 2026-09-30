*Saved by the orchestrator from door 4782 (ordinary door on PII-1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4782 — ORDINARY door on PII-1: the person-data guard sees E.164 and admits only a whole fiction number (branch `claude/pii1-e164-build-4768` at `954e5804`)

## Basis
- **Who.** Door 4782, Claude Opus 5.5, run as my definition sets it (extra-high effort; the founder asked for high). I cannot read my own effort setting from inside the run. I made none of what I judge: not the plan (investigator 4748), not its door (4751), not the witnesses (maker 4758), not the build (maker 4768). I spawned no agent.
- **Tips.** Judged `954e5804caff020f2ef7721a5cb966163caf1584`: five commits on `aec4670b` (`db5ab0c2`, `18d95c42`, `e05e66e5` by the witness maker; `985042b8`, `954e5804` by the builder). W2's `origin/claude/pii1-e164-build-4768` resolves to the same sha. W2's `origin/main` is `85434a0e` (records part 15 re-cut A): 12 files under `exchange/` and `session/`, none of the unit's paths. C read-only at `cbff5cbe1`.
- **Read whole:** my unit brief and the standing door brief; the plan; door 4751's report; both makers' briefs and reports; `packages/spine/pii.py` at the tip; W1's module; every hunk of the unit's diff and all five commit messages; THE_HANDOFF §2, §3, §4.7 and §8 (with 8.8); TESTING_DOCTRINE; STANDING_AUTHORITY; CHECKER_CHANGES entries 1–8 whole and the headings of 9–24; rulings 63, 64 and 89 (`RULINGS_2026-09-24.md`); rulings 122, 124 and 159 (`RULINGS_2026-09-30.md`, in C).
- **Read in part:** `test_fictional_register.py` (the scan, W2, W3, the pin table and its pin); `test_pii.py` (head, W4, W5, `PiiPipelineTest`'s setup); `check_landing.py`'s check 5; `session.py::person_data_kinds`; `test_living_loop.py::prepare_living_campus`; `test_console_instruction.py`'s fixture; `test_send_worker.py`'s fixtures; `prompts.py::render_report`; `statespec_shards.py`'s `discover` and `partition`.
- **Ran.** Everything ran in my own detached scratch worktree `<S>/4782/wt`, or in two short-lived ones at `85434a0e` and at the base, all made from W2's object store and all removed. Every test run went through `<S>/4782/run.py`, which records the interpreter's own exit status, HEAD, dirty count and wall time; full outputs are in `<S>/4782/runs/`. Every displayed line passed through a digit mask. Database runs used `spine-intake-test-pg-4782`, except five that did not; see Closure.
- **Clock:** `date` read `Thu Oct 1 02:18:02 IST 2026` at the start and `Thu Oct 1 02:54:02 IST 2026` at closure.

## 1. Red first, by my own run
**At `e05e66e5`, the witness tip:**
- **W1**, with `SPINE_TEST_WORKER=4782`: exit 1 · `Ran 2 tests in 17.130s` · `FAILED (failures=2)`. Both legs fail with `AssertionError: Lists differ: ['u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8'] != []`, raised at `test_your_number_never_reaches_the_mind.py:94` (`_walk`, assertion 1). That is the line the maker named.
- **The pii-lint row**, run as committed (`python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii`): exit 1 · `Ran 31 tests in 28.940s` · `FAILED (failures=21)`. The 21 split as:
  - W2, 6: the six fiction E.164 forms, each `[] is not true : a natural prose form of a telephone number is invisible to the pattern`;
  - W4, 8: seven settings `Lists differ: [] != ['phone']`, plus `PersonalDataInPrompt not raised`;
  - W5, 7: five refused-side forms `Lists differ: [] != ['phone']`, and two admitted-side forms `False is not true`.
  W3 and the tree scan passed, and no path was named.

**At `954e5804`, the tip:**
- W1: exit 0 · `Ran 2 tests in 18.761s` · `OK`.
- The pii-lint row: exit 0 · `Ran 31 tests in 31.172s` · `OK`. Run again with my worker id: `Ran 31 tests in 28.561s` · `OK`.

**The builder touched none of the witness maker's bytes.**
- `git diff --quiet e05e66e5 954e5804 -- packages/spine/tests/test_your_number_never_reaches_the_mind.py packages/spine/tests/test_pii.py ARCHITECTURE_MAP.md` exits 0.
- In `test_fictional_register.py`, the builder's six hunks sit at old lines 32, 37, 238, 262, 265 and 1509: the header, the pin table and the table's pin. None falls in W2 or W3.
- The W2 and W3 bodies (spans taken by `ast`) hash the same at the witness tip and the tip: `8754b77c885663df` and `b434ed3dc63ff4a3`.
- The tuple line holding the pre-existing `+44` drama-range literal is byte-identical at the base (line 909), the witness tip (926) and the tip (969): `c905f8b0ee59c439`. The witness maker's new forms sit before it.

## 2. The cure against the plan's §1 and door 4751's A1–A3, and my attack on the listed misses
**§1 is in the bytes as planned.**
- `PHONE` gains `rb"|\+\d{8,15}(?!\d)"`, appended last (`pii.py:103`).
- `ALLOWED_PHONE` is the plan's anchored rule byte for byte (`:120-121`).
- The tip's two compiled patterns equal those of the witness maker's `cure.diff` applied to main's `pii.py` (asserted by script).
- The hex look-arounds of branches 1 and 2, and the Q-39 branch, are untouched. The only other pattern edit moves the `+CC` line's closing parenthesis.
- `pii.py` is the only product file the unit changes.

**The door's advisories:**
- **A1, cured.** The false "no digest … carries one" is gone. `:81-83` now says what the `+` stands in for. The `ponytail:` at `:91-96` names the fail-safe over-refusals (base64, semver build metadata, `x+N…`, signed quantities, form bodies) and the upgrade.
- **A2, cured.** The rule's `ponytail:` (`:110-119`) names classes (iv) and (v). `:87-90` replaces "a shape no earlier branch can match" with the one span that moves.
  - I fuzzed 300,000 random strings of digits, `+`, separators and hex letters. Every span main finds and the tip does not is that disclosed move: 484 of 484 are `+` then ten digits starting 2–9, where the tip's hit starts one byte earlier and ends in the same place. No other span moved.
  - No hit that the anchored rule admits is refused by the unanchored rule (0).
  - Class (iv) (three opening-hours sentences) and class (v) are admitted at main and refused at the tip, as disclosed.
- **A3, cured.** CHECKED now describes the `+CC` grouping exactly and adds E.164. NOT CHECKED is marked "NOT exhaustive" and names every miss door 4751 listed. The list in `test_fictional_register.py`'s header is the same text: compared wrap-safe after each lead-in, the two are equal.
- **The hex look-behind's ceiling** is stated at `:97-102`.

**My attack: the door's listed misses, assembled at run time.** I built each from test_pii's own NANP fragments or Ofcom's drama range, and printed no value. Each reads the same at main and at the tip. The three columns are `PHONE` sees it (Y/-), `non_fictional_pii` (p = phone, . = none), and `addresses_a_person` (T/F).

| spelling | main | tip |
|---|---|---|
| `00` prefix, NANP, unseparated | - . F | - . F |
| `00` prefix, NANP, separated (`00 1 NPA NXX XXXX`) | Y p T | Y p T |
| `00` prefix, UK, unseparated and separated | - . F | - . F |
| `+33 6 NN NN NN NN` | - . F | - . F |
| `+91 NNNNN NNNNN` | - . F | - . F |
| `+44 (0)…` | - . F | - . F |
| an eleven-digit run starting 1, without `+` | - . F | - . F |
| `+ ` then digits; `%2B`; 3+7; slash; UK trunk; a twelve-digit international number without `+`; NBSP; U+2011; full-width plus; a seven-digit local number | - . F | - . F |

- **Still blind:** every one of the door's misses, except the separated `00 1 …` NANP form, which the NANP branch sees after the `00 ` (at main too).
- **Does the prose say so?** Yes, it names every one. It also names the separated NANP `00` form as unchecked, although it is caught. That errs in the safe direction (A4).
- **Is any a person-risk on the routes? Yes, and I drove it** (`<S>/4782/drive_blind.py`, in my container; W1's construction, with one real beat, the ratified `prompts_for` and a spy in the model's seat).
  - I typed and texted a `00`-prefixed UK number and a `+33 6 …` number, four runs in all.
  - Each time the intake answered `200 admitted` and the reply did not echo the number.
  - The spy then saw the number in all seven model steps (`['u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8']`), eight `ai_runs` rows were sealed, and the base was `active`.
  - So a real number written in any still-blind spelling reaches the model through the intake and the SMS inbound. That is true at the tip and at main alike, since the detector table is identical.
  - This unit does not introduce the path. It narrows it (E.164 is now refused end to end), and its header says so (A3).

## 3. The sabotages
**How each was re-applied.** Each of the witness maker's 21 diffs in `<S>/4758/sigma/` (besides `cure.diff`) is a whole-cure diff against main's `pii.py`.
- I applied each to main's `pii.py` with `patch`, took its line delta against `cure.diff` applied the same way, and mapped that delta onto the tip's `pii.py`.
- Each mapping is one hunk, except `alt-deleted`, which is two because the tip's prose sits between the `+CC` line and the alternative.
- Every mapped file compiles to exactly the σ's two patterns (asserted by script).

**How each was run**, one at a time and uncommitted:
- the detector class `test_pii.PiiDetectorTest`;
- W3 alone, which reads no file;
- W2 by pattern probe only: W2's 14 forms are parsed from the test file by `ast`, which neither imports it nor walks the tree;
- W1, for the three sabotages named for it and for my own.

After each I restored `pii.py`. All 22 restores printed `cmp-equal=True porcelain-empty=True` against `git show HEAD:packages/spine/pii.py`.

| σ | red |
|---|---|
| alt-deleted | W1 `FAILED (failures=2)`, both legs at `:94`; the detector's 13 subtests (W4's seven and the raise, W5's three refused and two admitted); the W2 probe: the six E.164 forms |
| lookahead-hex | W4 `[glued to field names]`; the W2 probe, `Caller…Digits` |
| lookbehind-hex | the detector `OK`, W3 `OK`, W1 `OK`; only the W2 probe, `Called+…` |
| ceiling-dropped, ceiling-sixteen | W3, the sixteen-digit form |
| floor-seven | W3, the `+`-seven `bytes` form |
| plus-forgotten | W3, 8 forms; the detector `FAILED (failures=4, errors=1)` |
| plus1-only | W4 `[+44]`; W5 `[+44 then the fiction seven]` |
| ceiling-eleven | W4 `[+44]` |
| rule-unanchored | W5's five refused-side forms; W1 `OK` |
| rule-no-Z | W5 `[the fiction and one digit more]` |
| rule-no-A, rule-any-cc | W5's two `+44` forms |
| rule-no-plus1 | W5's admitted side, 4 subtests |
| rule-no-sep-after-plus1 | 2 subtests |
| rule-no-longdistance | `[long-distance 1-]` |
| rule-no-parens | `[parens]`, and the incumbent `test_the_fictional_register_is_clean` |
| rule-no-areacode | `FAILED (failures=6, errors=1)` |
| rule-no-sep-in-fiction | `FAILED (failures=5, errors=1)` |
| floor-nine | `[E.164, the fixtures' short form]`; the W2 probe, the short form |
| rule-wider-range | only the incumbent `test_a_real_phone_is_caught` |

Every row reddens the witness the maker named, and the builder's table is reproduced.

**My own σ: the admission rule's `\+1` widened to any ONE-digit country code (`\+\d`).**
- The detector read `Ran 13 tests … OK`, W3 `OK`, the W2 probe was clean, and W1 read `Ran 2 tests in 17.688s` · `OK`. Nothing turns red.
- Yet the rule now admits a real-shaped number made of `+7`, a three-digit code and `555 01xx`, in its E.164, spaced and dashed spellings. The tip refuses all three (probed by label only).
- `rule-any-cc` (`\+\d{1,3}`) is caught only because the refused side's forms start `+44`, so a one-digit code slips past (A1).

## 4. The three pins
**The control at `985042b8`** (the cure without the pins), run by the row's own command:
- exit 1 · `Ran 31 tests in 31.364s` · `FAILED (failures=1)`. Only `test_every_telephone_number_is_in_the_fictional_register` fails.
- It names exactly `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md`, `fix_plan.md` and `research/FORK_SWEEP_RAW.md`, and no walled path.
- That commit's table is the base's single row, so this run is also the cross-run: the base's pinned set, laid over the tip's pattern, refuses.

**Each pin at the tip**, derived value-free with the tip's own `pii`:
- `research/FORK_SWEEP_RAW.md` line 447: 11 digits, led by `+`, `8a59780bb8cd2ba0…`, pinned. The existing bare spelling on the same line, `a28583fa6bb7d643…`, is still pinned.
- `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md` line 98: 11 digits, `7a8e1bad42416f9a…`, pinned.
- `fix_plan.md` line 17788: 8 digits, `905a43770135d0e3…`, pinned.

What I checked of them:
- Each byte string occurs once in its file, and every pin has a hit.
- All three start `+1555`, and the next two digits are not `01`.
- Main's `PHONE` finds none of the three as a hit (0 each), so no pin can admit a hit that main refused.
- FORK_SWEEP_RAW's E.164 and bare spellings are one number (their digits are equal after the country code).
- The comment's descriptions of the three lines hold, read through my mask.
- The pins are (path, digest) and not bound to a line. That is by construction (`(rel, sha256(hit)) in _VERBATIM_RECORD`, `:932`) and disclosed at `:297-300`.

**The question the landing needs: `origin/main` `85434a0e`.** I made a scratch worktree there and ran the pii-lint row twice.
- (a) With only the tip's `pii.py` laid over it, as my brief words it: `Ran 27 tests in 32.436s` · `FAILED (failures=1)`. It names exactly the plan's five files: the three records, plus 85434a0e's own pre-cure `test_lifecycle.py` and `test_send_worker.py`. None of part 15's twelve files is named, and no walled path.
- (b) With all seven of the unit's files laid over it (85434a0e touches none of them, so this is the merged tree): `Ran 31 tests in 30.833s` · `OK`.
- So the cure refuses nothing in part 15's twelve files. The worktree is removed.

## 5. The fixtures
I made a value-free census of every `+`-digit literal in both files, at the base and at the tip.
- **The equality pattern is unchanged.** `test_lifecycle.py` has 41 literals with 37 distinct values at both ends; `test_send_worker.py` has 12 with 11 distinct. Which literals are equal is the same line for line (543 and 566 still share one value), and no new value collides with an existing one.
- **Every changed literal is wholly fiction at the tip.** In `test_lifecycle` `:447`–`:571` the values are `+1` 555-0150 to 0157. In `test_send_worker` they are `:306`, `:316` and `:635`.
- **Each still names its member.** The `:183` f-string renders `+1` 555-0100 to 0102 for `i` 0–2, and fiction for every `i` below 100.
  - `:306`'s refuse set is the endpoint seeded for `d1-ref-01` (i=1), and `:311` asserts that member failed.
  - `:316`'s ambiguous set is the endpoint seeded for `d1-amb-00` (i=0), and `:321` asserts that member's outcome.
  - `:635` differs from the one endpoint that `people=1` seeds (`:629`).
- **Every other `+` number the tests assemble at run time also renders fiction** over the ranges its loop uses: `test_lifecycle:1169`, `test_notice_page:218`, `test_revoked_during_hold:77`, `test_send_deferral:44` and `test_stop_during_hold:58`.
- **The modules are green:** `test_lifecycle` and `test_send_worker` pass, inside batch 1 in §7.

## 6. The builder's register entry draft, against the bytes
- **What changed.** Everything the draft names is true: the alternative, appended last; the anchored rule; the header mirror; `_VERBATIM_RECORD` 1 → 4 with the table's pin moved alike; the fixture values; the witness commits by sha. It does not describe what those witness commits change inside the scanner module itself (W2 gains six fiction forms, W3 gains seven quiet forms, and both docstrings), the new end-to-end module, or the regenerated map line (A2).
- **Checks before and after.** "Every hit main refused is still refused or still pinned" holds: see the §2 fuzz and §4's zero hits. "Check 5, and the template, console, prompt, corpus and pause guards, apply no pin and refuse strictly more" also holds. Check 5 reads only `_COMMIT_TRAILER` (`check_landing.py:851-853`); admission shrinks; and the one moved span is refused.
- **The control.** It is absent from the draft, though the register's precedent carries one ("The control that shows it can fail", entries 6 and 7). The builder's report and `954e5804`'s message both state it, and I reproduced it in §4 (A2).
- **Ceilings.** The three it names are true. It omits two: the non-exhaustive NOT CHECKED list, whose shapes I drove to the model (§2), and my own σ's gap (§3) (A1, A2, A3).
- **Revert.**
  - "`git revert` of the landed commits, newest first (no migration, no data)" is right.
  - "Reverting the pins alone re-reddens the tree scan on three records" is right: the reverted tree is `985042b8`'s, whose run is §4's control.
  - "Reverting the cure alone leaves three inert pins; the cure commit's fixture values stay lawful fiction under the old rule" is incomplete. I reverse-applied `985042b8`'s diff to the tip, uncommitted. `pii.py` then equals main's, and the detector class reads `Ran 13 tests in 0.003s` · `FAILED (failures=15)`. W1 reads `Ran 2 tests in 17.430s` · `FAILED (failures=2)` (both at `:94`), and the W2 probe finds the six E.164 forms unseen. So reverting the cure alone turns its own witnesses red. That same revert also restores the old fixture values, because they are in that commit. I restored the tree afterwards (`git diff --quiet HEAD` exit 0) (A2).

## 7. Instruments, partition, seconds; W1 and E\*
**What moved.**
- `_VERBATIM_RECORD`: 1 → 4 rows.
- The table's pin (`test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS`): 1 → 4 digests.
- The scanner's pattern (one alternative) and its admission rule (anchored).
- §4 re-measures each of these, including the cross-run. No other census anchor or pinned set moved.

**What did not move.**
- The unit changes seven paths, none under `evals/`, `tools/`, `db/`, `exchange/`, `evidence/` or `session/`.
- No sealed file is among them. `check_landing` reports `✓ none of the 12 sealed paths touched`.
- The fourteen files bound in `tools/stranger_sources.json`: `git diff --quiet aec4670b 954e5804 -- <the 14>` exits 0, and the JSON itself is unchanged.
- `ARCHITECTURE_MAP.md` is regenerated under register entry 3's rule. `python3 -B tools/archmap.py --check` reads `byte-equal to regeneration` (1.1 s).

**The landing checker.** `evals/check_landing.py --base aec4670b… --head HEAD` at the tip: exit 0. It prints `• person-data: ✓ clean over 417 added line(s) in 7 file(s)` and `check_landing: ✓ all five checks clean` (0.9 s).

**The partition**, from the runner's own `discover()` and `partition()` (imported; `main()` never called), at 6 shards:
- 153 → 154 modules; the one added is `test_your_number_never_reaches_the_mind`, in shard 4.
- No existing module changes shard.
- Shard sizes `[26, 26, 26, 25, 25, 25]` → `[26, 26, 26, 26, 25, 25]`.

**Seconds.**
- W1's module read `Ran 2 tests in` 17.130 to 19.657 s across my seven runs of it, about 18–20 s of wall time with its container, all added to shard 4.
- The pii-lint row, measured on the same machine with my worker id: `Ran 27 tests in 27.572s` at the base against `Ran 31 tests in 28.561s` at the tip, about +1.0 s. That is one run each, so I have not separated it from noise.
- For scale against the sealed 1,800-second cap: shard 4's baseline in TESTING_DOCTRINE §8.1 (2026-09-24) is a step mean of 543.5 s and a maximum of 645 s. I did not measure today's shard-4 runtime.

**Whole modules at the tip,** all with `SPINE_TEST_WORKER=4782`:
- Batch 1, `test_lifecycle test_send_worker test_console_instruction test_notice_templates test_sms_inbound test_prompts test_corpus test_tenancy_guard`: `Ran 233 tests in 255.282s` · `OK`.
- Batch 2, `test_check_landing test_session_tool test_landing_control test_suite_integrity test_archmap`: `Ran 336 tests in 155.428s` · `OK`.
- Batch 3, `test_living_loop`, the five journeys, `test_walk_join`, `test_full_loop_rehearsal`, `test_intake` and `test_sms_help`: `Ran 48 tests in 220.820s` · `OK`.

**r17, read statically.** r17 adds 4,771 lines across 28 paths (`aec4670b..d3c31be4`), none of them walled. The tip's guard, reading those lines as check 5 does, flags 0.

**W1 and E\* (ruling 159).** In my reading, W1 qualifies under the doctrine's §2 as written, and so do both of its tests.
- It drives public entries: the member's `POST /api/reports` and `POST /webhooks/sms/inbound`, then the worker's own `beat`.
- It ends in an artifact read back through its own reader: the sealed `understand.pipeline_degraded` event, read through `GET /api/console/cards/{card_id}/ledger` behind a sign-in.
- It is repeatable: a fixed `NOW`, no clock override, no skip.
- Admitting it is the hand's act, by a dated append.

## Standing charges
- **What the machine may not do** (the plan's §2), driven through the routes:
  - W1 covers both legs: no prompt carries the number, the model is never called, no `ai_runs` row is written, the card goes to a human, the degraded event is sealed, and every surface is value-free.
  - The operator's typed line, through `POST /api/console/notices/{id}/instruction` (`drive_typed.py`, `Ran 1 test in 16.473s` · `OK`):
    - a real-shaped E.164 number gets 422; nothing is stored; the detail names `phone` and does not echo the value;
    - E.164 fiction, in both the short form and with an area code, gets 200 and is stored;
    - classes (iv) and (v) get 422 with the sentence "non-fictional person-data (phone) in the operator's typed line…", the disclosed over-refusal.
  - No record is edited: the seven paths include none.
  - The Q-39 band is untouched: the bare branch is byte-identical, and an eleven-digit run starting 1 stays blind.
- **Privacy and tenancy.** Every SQL statement in W1 carries `tenant_id`, and `test_tenancy_guard` passes. The unit adds no product log line or error text. The scanner's red names files and the class. The one raise is value-free (W4).
- **Lean.** Nothing to name. W1 reuses `test_living_loop`'s campus and stub. The long comments in `pii.py` are the ceilings the brief asked for.

## What a person sees
- **A reporter or texter who gives a call-back number in E.164.**
  - They are admitted, with the same receipt or reply as before, and the number is not echoed.
  - The card goes to a named human's triage queue without the machine reading it, and it loses machine triage. Every separated-form number already goes the same way at main.
- **An operator.**
  - The ledger shows `understand.pipeline_degraded`.
  - A typed real E.164 number gets the existing value-free 422.
  - On the fictional campus, a typed fiction in class (iv) or (v) gets the same 422, which calls fiction non-fictional. That is disclosed.
- **A person who writes a number in a still-blind spelling.** The model receives it, at the tip as at main (driven, §2).
- **A maintainer.** The scan names files and the class; check 5 names the path and the kind.
- **Not re-driven by me:** the texter-in-danger leg, the queue text, and the ledger's raw rendering.

## BLOCKING
**None.**

## Advisory
- **A1. The `+1` in the admission rule has no witness against a one-digit country code.**
  - My σ `\+1` → `\+\d` turns no witness red (detector, W3, W2 probe, W1 all green).
  - Under it, a real-shaped `+7`, three-digit-code, `555 01xx` number is admitted in its E.164, spaced and dashed spellings.
  - Cure: W5's refused side gains that form, assembled at run time.
- **A2. The register entry draft needs four things before the hand enters it:**
  - the control paragraph (§4's run at `985042b8`), as entries 6 and 7 carry one;
  - the "cure alone" revert sentence corrected. That revert turns the witnesses red (the detector `FAILED (failures=15)`, W1 `FAILED (failures=2)`, W2's six forms unseen) and restores the old fixture values, so the unit reverts whole, newest first;
  - "what changed" naming the witness content inside the scanner module, the new end-to-end module and the map line;
  - the ceilings of A1 and A3.
- **A3. Still-blind spellings reach the model.** This is pre-existing and disclosed.
  - Every miss door 4751 listed, except the separated `00 1 …` NANP form, is still unseen by every reader.
  - Driven, a `00`-prefixed and a `+33 6 …` number each reached all seven model steps and sealed eight `ai_runs` rows.
  - This unit does not cause it. The register entry and the digest should carry it as a ceiling in those words.
  - Cure: F-2 (the `00` and eleven-digit band) is the founder's; normalising non-ASCII separators, `+ ` and `%2B` before the scan would be a later unit.
- **A4. One NOT CHECKED clause is inexact, in the safe direction.**
  - "the `00` international prefix, separated or not" includes `00 1 NPA NXX XXXX`, which the NANP branch does catch (`Y p T` at main and at the tip).
  - Cure: one clause ("unless a separated NANP number follows it"), or leave it as is.
- **A5. The pii-lint row command in the makers' briefs, and in mine, gives no worker id.**
  - `test_pii`'s `PiiPipelineTest` starts a database (`test_pii.py:197`), so anyone running that command as written uses the bare shared container `spine-intake-test-pg`. I did, five times (Closure).
  - Cure: briefs give the row as `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii`.
- **A6. The hex look-behind boundary's only witness sits in a test that walks the tree.**
  - That witness is W2's `Called+…` form, and it can never be run under a sabotage.
  - Cure: the `ponytail:` comment's own upgrade, the same fiction form as a subtest in `test_pii`'s detector class (which walks nothing), would make that σ runnable lawfully. Optional.

## Could not verify
- **CI on Linux with Python 3.12, and the full oracle.** I ran only the modules listed in §7.
- **Any tree scan under a sabotage.** Ruling 63 and A8 forbid it, so W2's sabotages are shown by the pattern probe only.
- **Whether a walled tracked path carries a span the cure refuses.** This is established only as the committed scanner reads it: the pii-lint row at `985042b8`, at the tip and at `85434a0e` named no walled path. I opened none.
- **"none is an assignable number".** I verified the `+1555` prefix only; I could not check the numbering plan's assignment status (no network).
- **The texter-in-danger leg, the operator's queue text and the lexicon's rendering.** Not re-driven by me.
- **r17 together with this unit, run as modules.** Read statically only.
- **Whether the bare container `spine-intake-test-pg` belonged to another agent** during my five runs. Docker's event buffer no longer holds those minutes.
- **My own effort setting, and the tokens spent.** Not measured.

## Closure
- **Container.** `spine-intake-test-pg-4782` is gone (`docker ps -a` count 0). Every start and stop went through `db_util` (`docker rm -f -v`, which removes the anonymous volume with the container). I did not list volumes by owner.
- **My slip.** Five pii-lint row runs had no `SPINE_TEST_WORKER` set, so `test_pii`'s `PiiPipelineTest` removed, re-created and removed the bare-named `spine-intake-test-pg` (port 5501). That is a container my brief did not give me. The runs lasted about 30 s each and ended at 02:25:07, 02:26:30, 02:27:09, 02:28:29 and 02:29:08 IST. No such container exists now. Whether another agent held it at those minutes is not established. Every later run carried 4782.
- **Scratch worktrees.** `<S>/4782/wt`, `wt85` and `wtbase` are all removed (`git worktree list` shows 0 entries for 4782). No process of mine is running.
- **Harness refusal, verbatim** (only the long path is shortened to `<S>/4782`): "Blocked: sleep 60 followed by: S="<S>/4782" cat "$S/runs/tip-batch1.summary" date. To wait for a condition, use Monitor with an until-loop (e.g. `until <check>; do sleep 2; done`). To wait for a command you started, use run_in_background: true. Do not chain shorter sleeps to work around this block." I did not re-issue it; I waited for the background task's own notification.
- **Scratch contents.** I wrote only under `<S>/4782/`. A value-free scan of my 126 scratch files outside the worktree, with the tip's guard, flags five. None of them is person-data:
  - `cure-commit.diff`: its removed lines carry the pre-cure `+1555` fixture values;
  - `drive_typed.py` and `spans.py`: fiction literals of the disclosed class (iv);
  - two W3 failure outputs under sabotage: a sixteen-digit form and an epoch.
  No real-shaped number is written as a literal; the assembled ones are fragments. This report's own text, run through the tip's guard before hand-back, reads `[]`.
- **What I did not do.** I edited no tree, pushed nothing and used no network. The machine scans ran as the committed modules under ruling 63, reporting files and classes only.

SAFE
