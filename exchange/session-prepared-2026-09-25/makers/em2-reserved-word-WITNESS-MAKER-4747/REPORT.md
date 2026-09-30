*Saved by the orchestrator from maker 4747 (EM-2 witnesses)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4747 — EM-2-W: the witnesses for the reserved-word hold, red first (ruling 127)

## Summary
- **Commit A:** `82506f44766f3e6f57ff7f12a1582e47978366c8` — `test: EM-2's witnesses, red first — a texted reserved word is held and paged (ruling 127)`.
  - Tree: `77a19cbaf7c5f7f395490987c6a722b6013d0edf`.
  - Branch `claude/em2-reserved-word-witness-4747`, in WT = `~/Work/.libration-platform-worktrees/em2-reserved-word-witness-4747`.
- **Not pushed.** The launch message says "Do not push". My agent definition says to commit and push; the brief governs here. So no pushed sha exists; the local branch sha is the one above.
- **What the unit now does:** it adds six new witnesses to `packages/spine/tests/test_sms_inbound.py`. Each fails at its named assertion at this commit, with 0 errors. The incumbent 13 pass. No product byte changed.
- **Revert:** `git -C "$HOME/Work/.libration-platform-worktrees/em2-reserved-word-witness-4747" revert 82506f44766f3e6f57ff7f12a1582e47978366c8`. Since nothing is pushed, not integrating the branch also reverts it.

## Basis
**Base.** `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, from `git -C W2 rev-parse origin/main`. I made the worktree with exactly the brief's `worktree add` command.

**Read whole:**
- both briefs;
- plan 4729 (560 lines) and door 4738's report (332 lines), in C;
- `RULINGS_2026-09-30.md`, `TESTING_DOCTRINE.md` and `STANDING_AUTHORITY.md`;
- `THE_HANDOFF.md` §2, §3 and §8 with its §8.8 index;
- `test_sms_inbound.py`, `intake.py` and `tripwire.py`;
- `damper.py` 76–135, 386–555 and 726–1021;
- `quarantine_read.py` 120–309;
- `app.py` 225–294 and 700–829;
- the `test_overlay_release` SMS class;
- the `test_governed_handoff` fixtures and cutc helpers;
- `test_living_loop`'s `_authority`, `_skeptic` and `_sign_in`;
- `test_suite_integrity`'s rules, `pii.py`'s patterns, and `statespec_shards.partition`.

**Effort.** My definition pins extra-high. The founder asked for high. I ran as defined and cannot observe the setting.

**Checked true against the bytes:**
- `test_sms_inbound` has 13 tests (`Ran 13 tests in 18.829s`, `OK`, at the base).
- The trailer's `6192c2f3` is an ancestor of `aec4670b` (`merge-base --is-ancestor` exit 0), and it is the commit that added `RULINGS_2026-09-30.md`.
- `test_sms_inbound.py` is not one of the bound files: `grep -c test_sms_inbound tools/stranger_sources.json` gave 0.
- The overflow row W5 writes has a direct precedent. `test_console_quarantine.py:515` writes a `normal` row directly and drains it with `damper.drain_overflow`. The standing intake worker calls the same function (`intake/worker.py:171`).

**Facts in the briefs or the plan that the bytes contradict, or that I had to substitute:**
1. **A guard-refused literal.** The door's phone-shaped case `555-911-0100` is refused by the person-data register: `pii.PHONE` matches it and `ALLOWED_PHONE` finds no 555-01xx inside it. I used `911-555-0100` instead. It has the same token structure (911 is its own group in a number) and passes the register: `non_fictional_pii` over the added lines returned `[]`.
   - My own first draft quoted the refused digits in a comment. My pre-commit scan caught it (`kinds ['phone']`). The comment now describes the case without its value.
2. **A9 — both edges are witnessed on main.** Neither is on an SMS-only card.
   - `unconfigured_contact`: `test_governed_handoff.py::GovernedHandoffCutCPagingAndStarvation::test_C_W15_emergency_pages_need_no_calendar_window` (docstring "(b) no on-call → `unconfigured_contact` and no page"), and `test_governed_handoff_races.py::GovernedHandoffCutCPerformerCure::test_E_W3_with_no_oncall_the_unconfigured_mark_is_inside_the_enclosure`.
   - `not_fictional`: the same races class, `test_E_W1…`, `test_E_W1b…` and `test_E_W2_an_idle_campus_created_non_synthetic_is_refused_loudly`. They assert `CUTC_NOT_FICTIONAL = 'HandoffRefused: This handoff unit serves the fictional enclosure only.'` (`races.py:1606`).
   - Disclosed slip: my first grep was case-sensitive for `not_fictional`, found nothing in the tests, and would have reported "unwitnessed". A second search by the fixture shape (`synthetic=false`) found the witnesses.
3. **Where W4b lives.** The unit brief lists W4b with the database class "wherever §5 places it". §5 places it in the pure class `ReservedWordRule`, and it needs no database, so it is there.
4. **Fictional numbers.** The plan's range was +15550151…0157. I used 0151–0160: W3 needs two senders and W5 one reporter beyond the plan's seven. All are 555-01xx.
5. **A name in a case.** The plan's case `SOS\nJane` carries a person's first name. I replaced it with `SOS\nSent from my phone`: the same structure, SOS followed by a signature line.
6. **The plan's cost estimate.** "+20 s" was an estimate. Measured: the module went from 18.829 s to 33.215 s, +14.4 s, for 6 tests and one more database build.

## What was built
**`packages/spine/tests/test_sms_inbound.py`** — the only file changed. It went from 410 to 919 lines (+509 / −0). sha256 at base `893aa306e6e3775b`, at the tip `9942b179c6e7b9aa`; the HEAD blob digest is the same `9942b179c6e7b9aa`.

Everything is appended before `if __name__` (plan §4.6). It enacts plan §5 with the hand's adjudication of A1, A2, A3, A4, A12 and the privacy scan:
- **A section header** carrying ruling 127's words and the pinned reading, and saying why the build's symbols are reached by `getattr` (A2).
- **Imports beside the section:**
  - `importlib`;
  - `quarantine_read`, `damper`, `tripwire` and `intake as intake_module`;
  - the test modules `gh`, `living` and `orl`, imported as module objects so the loader does not collect them.
- **`_RESERVED_WORD_CASES`**, a module-level literal of 84 (channel, text, held) rows: 82 `member_sms` (44 held + 38 not held) and 2 `member_web` (1 + 1). Counted by an `ast` command; all 84 are distinct.
  - It holds the plan's §1.1 table, the door's A4 cases, and the fold cases the brief rules into the reading (A5): fullwidth letters and digits, circled letters and digits, superscripts, marks of nonzero class, Arabic-Indic, Devanagari and Thai digits, format characters at the word's edge; and glued numerics `SOS²` and `SOS②`.
  - It also has one tripwire row on SMS and the two web rows.
  - Left out: the U+1C89 rows and the digit scripts new at 16.0.0.
- **Class `ReservedWordRule` (pure; no `.DSN`, `.TENANT` or `.connect`):** W4a and W4b.
- **Class `ReservedWordTextIsHeldAndPaged`:**
  - its own `start_db()` with `addClassCleanup(stop_db)`;
  - borrowed helpers: `_sign_in`, `_authority`, `_skeptic` from the living loop, and `_text`, `_overlay_of` from the SMS distress class;
  - three small helpers of its own: `_sms` (a post with no uniqueness fixture), `_received` (the staged `report.received` payload) and `_queued` (the overflow row's `(priority, not_before)`);
  - witnesses W1, W2, W3 and W5.
- **A3, the smallest way: no data file.** The rows are a module-level literal. A stdlib-only script reads them with `ast.literal_eval` and never imports the test module, which needs psycopg; this machine's `python3.12 -c "import psycopg"` fails with `ModuleNotFoundError`. The test and the script read the same bytes, and no tracked file is added.
  - The script is `<S>/4747/w4a_rule_table.py`. The builder runs it once the rule exists: `python3.12 -B <S>/4747/w4a_rule_table.py <WT>`, then the same under `python3`. Exit 0 means every row agrees.
  - CI's 3.12 shard remains the module-level witness.

## The witnesses
**Red run:** `SPINE_TEST_WORKER=4747 python3 -B -m unittest -v …ReservedWordRule …ReservedWordTextIsHeldAndPaged` gave `Ran 6 tests in 17.375s` / `FAILED (failures=6)`. `grep -c "^ERROR"` on the log gave 0, and no FIXTURE line appeared.

The count is six: the plan's five plus W5 (A1). Each failed on its named line:
1. **W4a** `test_the_TOKEN_RULE_holds_the_word_in_every_dress_and_never_inside_another_word`, line 583: `AssertionError: False is not true : intake.engages does not exist: nothing answers whether a text places the hold`.
2. **W4b** `test_the_QUARANTINE_reads_a_destroyed_reserved_word_text_in_the_EMERGENCY_LANE`, line 614: `AssertionError: 'normal' != 'tripwire_lexicon'`.
3. **W1** `test_A_TEXT_that_is_ONLY_a_RESERVED_WORD_or_carries_911_or_SOS_is_HELD_and_PAGED_and_a_STRANGER_VERIFIES_it`, line 715, leg 1's overlay: `AssertionError: 'none' != 'engaged'`. Leg 1's reply assertion just before it passed, as predicted.
4. **W2** `test_THREE_identical_SOS_texts_in_one_minute_are_EACH_HELD_never_collapsed`, line 820: `Lists differ: [('admitted', True), ('admitted', True), ('queued', True)] != [('admitted', True), ('admitted', True), ('admitted', True)]`.
5. **W3** `test_PAST_the_CAP_a_text_carrying_SOS_WAITS_in_the_EMERGENCY_LANE`, line 865: `Tuples differ: ('normal', None) != ('tripwire_lexicon', None)`. The FIXTURE control before it passed: the 21st ordinary text was queued at `('normal', None)`.
6. **W5** `test_a_RESERVED_WORD_text_QUEUED_BEFORE_the_rule_DRAINS_HELD_into_the_EMERGENCY_LANE`, line 913, the landed lane: `AssertionError: 'normal' != 'tripwire_lexicon'`. I measured this first red; it was not predicted. The FIXTURE assertion before it (exactly one row drained) passed.

**A12 — the chain W1 pins, measured by me.** `<S>/4747/chain_base.py` ran at the base with product code unchanged: three SMS-only engaged cards (danger texts) and one signed beat. It printed:
- `beat errors {} discovered 3 pages {'sent': 3, 'unconfigured': 0, 'stale': 0}`;
- a list of 3 × `('manual_required', 'no_compatible_predecessor', 'discovery_only', 'recorded_seam')`;
- `attempts [[], [], []]`;
- `card a verified chain after ONE signed beat ['report.received', 'redirect.handoff_progress', 'page.sent']`, operation `discovered`;
- `Ran 1 test in 17.084s` / `OK`.

W1 pins all of this exactly.

**Green:** not reachable, because no product exists. The table's expected answers are checked equal to the plan's design instead. `<S>/4747/table_vs_prototype.py` composes plan §1.2's `engages` over investigator 4729's unchanged prototype. It printed `python 3.14.3 unidata 16.0.0 rows 84 held 45 RESULT all agree with the prototype`, and the same line under `python 3.12.14 unidata 15.0.0`.

**σ for the builder, each with where it must redden.** I ran none of these: no product exists. §5 and the door's charge 5 are the source; σ4 now belongs to W5.
- **W1:**
  - σ1, `overlay = "engaged" if hit` in `intake_report`: leg 1's overlay.
  - σ2, `engages` without its SMS disjunct: leg 1's reply, before the overlay.
  - σ3, `redirect = tripwire_hit(body.body)` in `app.py`: leg 1's reply.
  - σ5, the `reserved_word` payload key omitted: leg 4, `None != {'version': …, 'hit': True}`.
  - σ6, the bare branch as `any(...)`: leg 3 (d, the "URGENT:" text, becomes held).
- **W2:** the burst carve-out reverted to `and not tripwire_hit(content_text)`: the dispositions assertion.
- **W3:** `priority = priority_of(content_text)` without the channel in `submit_report`: the queued row's `(priority, not_before)`. W1's leg 5 survives this σ, because the floor on the hold lifts the landed lane.
- **W4a:**
  - raw `.casefold()` in place of `_fold`: the fullwidth and combining rows;
  - the digit mapping dropped: the Arabic-Indic, Devanagari and Thai rows;
  - substring matching: the `isosceles` row;
  - the channel condition dropped: `("member_web", "SOS", False)`.
  - W1 refuses none of these: its texts are ASCII and SMS-only, and `_label()` cannot contain "sos".
- **W4b:** `_row` passes no channel to `priority_of`: its first assertion.
- **W5:** σ4, the floor keyed on the tripwire (`if hit and intake_priority != "tripwire_lexicon"`): the lane assertion. The overlay assertion after it would stay green.

**Plan §1.3's hunks, by witness:**
1. `intake.py`:
   - the overlay on the hold: W1 leg 1, W2's overlays, W5's overlay;
   - the floor on the hold: W5 only;
   - the sealed `reserved_word`: W1 legs 4 and 10;
   - the comment re-word: none.
2. `damper.py`:
   - `priority_of`'s first branch through `engages` with the channel: W3 (through the lane line) and W4b (through the quarantine read);
   - the burst carve-out: W2;
   - the lane line passing the channel: W3;
   - the dropped dead import: none.
3. `quarantine_read._row`: W4b.
4. `app.py`:
   - `redirect = engages(...)`: W1 legs 1–3 and W3's reply;
   - deleting `SMS_EMERGENCY_KEYWORDS` and `forced_redirect`: none. The change is behaviour-neutral, because every text the tuple forced, the rule holds.
   - the comment and docstring re-words: none.
5. `ARCHITECTURE_MAP.md`: `test_archmap` (incumbent), not these witnesses.

**Named gap:** no witness drives a web reserved word through `intake_report`. W4a's web row pins `engages("SOS", "member_web") is False` at the rule. But a build that computed the hold in `intake_report` with the channel hard-coded, or with `reserved_word_hit` directly, would hold a web "SOS" at birth. Nothing here, and by door 4738's `consts.py` sweep nothing incumbent, would redden. I did not add a witness for it; the brief lists exactly the witnesses to write.

## Runs
Every run went through `<S>/4747/run.py`, which records the command's own exit status (never a pipe's), HEAD, the dirty count and the wall time. Logs are under `<S>/4747/logs/`.

Before the commit, runs read HEAD `aec4670ba83f` with dirty 1: the one edited file, whose bytes equal the committed blob `9942b179c6e7b9aa`. After the commit, runs read HEAD `82506f44766f` with dirty 0.

| run | exit | wall | result line |
|---|---|---|---|
| base-module, at the base, clean | 0 | 19.1 s | `Ran 13 tests in 18.829s` / `OK` |
| chain-base (A12) | 0 | 17.8 s | `Ran 1 test in 17.084s` / `OK` |
| proto-314 | 0 | 0.0 s | `python 3.14.3 unidata 16.0.0 rows 84 held 45 RESULT all agree with the prototype` |
| proto-312 | 0 | 0.1 s | `python 3.12.14 unidata 15.0.0 rows 84 held 45 RESULT all agree with the prototype` |
| w4a-script-314 (the builder's A3 script, at the base) | 1, expected | 0.1 s | `python 3.14.3 unidata 16.0.0 rows 84` / `RESULT engages absent` |
| w4a-script-312 (the same, under 3.12 with no psycopg) | 1, expected | 0.1 s | `python 3.12.14 unidata 15.0.0 rows 84` / `RESULT engages absent` |
| red-new-classes | 1 | 18.1 s | `Ran 6 tests in 17.375s` / `FAILED (failures=6)` |
| incumbent-13 (`…test_sms_inbound.SmsInbound`) | 0 | 17.0 s | `Ran 13 tests in 16.314s` / `OK` |
| tip-module (whole module) | 1 | 33.8 s | `Ran 19 tests in 33.215s` / `FAILED (failures=6)`; 13 ok, 0 errors |
| suite-integrity | 0 | 33.5 s | `Ran 6 tests in 33.385s` / `OK` |
| fictional-register | 0 | 10.8 s | `Ran 13 tests in 10.713s` / `OK` |
| pii | 0 | 16.2 s | `Ran 14 tests in 15.927s` / `OK` |
| tenancy-guard (I add SQL, in tests) | 0 | 16.7 s | `Ran 11 tests in 16.474s` / `OK` |
| archmap-check | 0 | 1.1 s | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| shard-tip (imports `evals/statespec_shards.py`; `main()` never called) | 0 | 0.5 s | `RESULT modules 153 sizes [26, 26, 26, 25, 25, 25] test_sms_inbound in shard 5` |
| check-landing (`evals/check_landing.py --base aec4670b… --head HEAD`, read-only) | 0 | 0.5 s | `check_landing: ✓ all five checks clean`; person-data `✓ clean over 509 added line(s)` |

- **The module's wall time:** 18.829 s before and 33.215 s after (unittest's own `Ran` figure).
- **The shard at the base:** not measured by me. `partition` reads only the set of `test*.py` names and the byte sizes of the five HEAVY modules, and this commit changes neither. The plan and the door each measured `[26, 26, 26, 25, 25, 25]`, shard 5, at the base.
- `git diff --stat aec4670ba83f7613a85f83a33628e2034ffa5c3e` gave `packages/spine/tests/test_sms_inbound.py | 509 +++`, `1 file changed, 509 insertions(+)`.
- **Not run:** no web runs (no web change), and the web `node_modules` copy was skipped.

## Instruments
- No anchor, pinned set, `tools/` or `evals/` file, or bound file moved.
- `archmap --check` is byte-equal, because the map lists test files by name only.
- The partition is unchanged.
- There is no register entry to draft.

## Words and screens
- I wrote no new sentence and no screen.
- W1 and W3 pin the incumbent, unseated machine reply words exactly as `app.py` has them: `SMS_EMERGENCY_REDIRECT` and `SMS_SAFETY_LINE` read from the module, plus the literal tails " Your report was received." and " Your report was received and is queued — not yet processed.".
- If his seating under F-2 changes those words, these assertions change with them, by an agent that is not the builder.

## Departures
- The substitutions in Basis items 1, 4 and 5 (the phone shape, the numbers, the signature case).
- The table goes wider than §1.1 plus A4, adding the door's A5 fold cases. The brief rules the fold into the built reading, so these pin it.
- `engages` is asserted with `assertIs`, a real bool, per the plan's "is True / is False".
- W1 leg 4 also asserts `RESERVED_WORD_VERSION` is a `str`, so a missing constant cannot pass by sealing `None`.
- W1 leg 8 asserts `[["discovered"]] * 3` for the operations, so the privacy scan cannot pass over empty facts. The scan leaves out bare "911", "emergency" and "SOS", per the plan and the door.
- W3's control is labelled FIXTURE, and its bound of 25 is a FIXTURE failure.
- No `ponytail:` comment was added: there is no deliberate ceiling in this test code.

## For the ledger
- **No row moves on this commit.** It adds red witnesses and builds nothing. Ruling 125 moves a row only for a capability landed on `main` with its witnesses.
- The rows the brief names (J-1.distress, G-A4-a's SMS half, AC-14's lane) are the hand's to move after EM-2's build lands green.

## Could not verify
- **Any witness green, and every σ.** No product exists; the σs are specified above and none was run.
- **W1 legs 2–10 on reserved-word cards.** The first red stops at leg 1. What I did measure (legs 6, 7, 8's page count, 9's attempts, and 10's chain) was on the analogous post-intake path at the base, with danger-text SMS cards.
  - Leg 5's queue read was measured at the base by door 4738 (all five of its cards present in the route's rows), not by me.
- **The partition at the base.** That figure is the plan's and the door's; mine is at the tip, with the input argument above.
- **CI's 3.12 run of the module.** There is no push and no CI.
- **My own effort setting.**
- **Two standing-brief facts I did not check,** because nothing here depends on them: "migrations through 0127; register entries 1–24".

## Closure
- **WT clean at the tip.** `git status --porcelain | wc -l` gave 0. The branch is `claude/em2-reserved-word-witness-4747`, HEAD `82506f44766f3e6f57ff7f12a1582e47978366c8`, not pushed.
- **Container.** `docker ps -a --format '{{.Names}}' | grep -c 4747` gave 0. `spine-intake-test-pg-4747` and its volume are gone: `db_util` removes them with `docker rm -f -v`. I touched no other container.
- **Scratch only under `<S>/4747/`:**
  - scripts `run.py`, `chain_base.py`, `table_vs_prototype.py`, `w4a_rule_table.py` (the builder's A3 script) and `shard.py`;
  - `commit-A.txt` and `added.diff`;
  - `logs/`.
  - Every Python run used `-B`. I only read investigator 4729's `<S>/4729/m/rule.py`, by import, and wrote nothing there.
- **Harness.** The harness refused nothing. I used no `cd`, no `&` chain, no stash, no network and no `gh`.
