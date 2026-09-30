*Saved by the orchestrator from maker 4759 (EM-2 builder)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

**Maker 4759: EM-2-B, the builder of the reserved-word hold (ruling 127)**

**This unit changes a bound file.** `packages/spine/tests/test_journey_1_member_reports.py` is corrected in words only (commit `f7b5fc5c`), and its one digest in `tools/stranger_sources.json` is moved under ruling 123 (commit `372f1fdb`). The refusal was recorded first. A second door, charged only with ruling 123's question, has to judge `372f1fdb`.

## Summary
Branch `claude/em2-reserved-word-build-4759`. Worktree `~/Work/.libration-platform-worktrees/em2-reserved-word-build-4759`. Base: the witness tip `8bcfe9b7644103852eea2792081127213b83a57e`. **Not pushed** (the launch message says do not push), so no sha has been pushed.

The four commits, oldest first:

| # | sha | subject |
|---|---|---|
| 1 | `ef3c77bd5078804596e5feff1af18a2f184db2f7` | `feat: a texted reserved word places the emergency hold, and the next beat pages (ruling 127, EM-2)` |
| 2 | `f7b5fc5c410c59d3e2416d6d00e1a1535402722d` | `test: journey 1 stops calling the SMS reserved words "reply-only" — the previous commit holds them (ruling 127; words only)` |
| 3 | `372f1fdb90f5030c1f6968328b8bf4952162d9b7` | `tools: journey 1's reviewed digest moves to its corrected words — one digest, the refusal recorded first (ruling 123)` |
| 4 | `552eeac917002ede9aba732627468c285857ed54` | `chore: ARCHITECTURE_MAP.md regenerated` |

- **Tip:** `552eeac9`, tree `0b40e3380bd486bbb8ec514e99629014bb5de890`.
- **What the unit now does:** a text that is only reserved words (EMERGENCY/911/URGENT/SOS), or that has 911 or SOS as its own word, gets the redirect reply and the hold (`overlay='engaged'`) and lands in the emergency lane. It seals `reserved_word:{v1, hit}` and is paged by the next beat, on a fictional campus with an on-call contact. The web is unchanged.

**Revert:** `git -C "$HOME/Work/.libration-platform-worktrees/em2-reserved-word-build-4759" revert --no-edit 552eeac9 372f1fdb f7b5fc5c ef3c77bd` (newest first). Not integrating the branch reverts it too. The revert was not run.

## Basis
**Read whole:**
- both briefs;
- plan 4729 (560 lines);
- door 4738's report;
- maker 4747's two reports;
- PR-184 and PR-187 in C;
- `RULINGS_2026-09-30.md` (123 and 127);
- `TESTING_DOCTRINE.md` and `STANDING_AUTHORITY.md`;
- `THE_HANDOFF.md` §2, §3 and §8 with the §8.8 index;
- `tripwire.py`, `intake.py` and `test_sms_inbound.py` whole;
- the parts of `damper.py`, `quarantine_read.py`, `app.py`, journey 1 and `check_landing.py` the change touches;
- commit `8255e63d` (`git -C W2 show`).

**Pins re-read (A14):**
- `origin/main` = `aec4670b…` and `claude/r17-integration` = `d3c31be4…`, both as the standing brief says.
- C is at `7fb00e4b8` (door 4738 read `822cd0bb`; the plan read `9062cac4`).
- Every product line the plan cites holds at the base: `app.py` :269 / :706 / :749 / :766 / :811 / :822, `intake.py` :112–113 / :131–132, `tripwire.py` :39 / :188 / :305, `damper.py` :411–424 / :782–785 / :846–847 / :856 / :887, `quarantine_read.py` :306.
- `packages.__file__` = `…/em2-reserved-word-build-4759/packages/__init__.py`.

**Base red, measured:** `Ran 20 tests in 38.978s` / `FAILED (failures=6)`, 0 errors. The six failures are on maker 4747's lines 583, 614, 716, 821, 866 and 914.

**Where the briefs and the bytes differ:**
1. **The trailer.** The standing brief puts both `Co-Authored-By` lines (Fable and Opus) in the trailer. The unit brief gives only the Opus line. I followed the unit brief. Maker 4747's two commits carry both. `check_landing` passes all six commits either way.
2. **PR-184 and PR-187 are not on the base.** `grep -c "PR-187\|PR-184" exchange/PRESUMED_RULINGS.md` gives 0; `main`'s file ends at PR-154. So the product comments cite only ruling 127 and its recorded reading. Commit 2's body cites "PR-187 (1)", which lives in the records checkout. Under rules 36 and 38 the landing needs that ruling on `main` first, or the citation dropped. That is the landing hand's call.
3. **W2's σ as written needs two hunks.** The plan and 4747 name it as "reverted to `not tripwire_hit(content_text)`". The build drops `damper`'s now-dead `tripwire_hit` import, so that literal would need two hunks. I ran the one-hunk equivalent `not engages(content_text, None)`, which is `bool(x) and tripwire_hit(x)`.
4. **The cost figure.** Door 4738 measured 2.1–7.9 ms per call on its prototype. The built function measured 1.25–4.07 ms (one run of mine). Both figures are carried in the code note, each attributed.
5. **The eight code points.** Door 4738 lists eight decimal-digit scripts. My first draft of the note called those code points "nines". They are each script's DIGIT ZERO (checked with `unicodedata.name`). The note says so.

## What was built (plan §1.3, with the hand's adjudication)
**`intake/tripwire.py`** (306 → 349 lines, `902cfd108be727aa`), §1.1:
- `RESERVED_WORD_VERSION = "v1"`, `_RESERVED`, `_ANYWHERE`, `_TOKEN = [^\W_]+`, and `reserved_word_hit`, placed after `tripwire_hit`. The lexicon and `TRIPWIRE_VERSION` (v1.6) are untouched.
- A comment carries ruling 127's selected text verbatim and the hand's reading (the fold is included; "ONLY" means every token is reserved).
- A dated note appended to the four-leg header (A6).

**`intake/intake.py`** (177 → 206, `85e58fbc6f4e81ae`), §1.2 and §1.3.1:
- `RESERVED_WORD_CHANNEL = "member_sms"`.
- `engages(content_text, source_channel)`: the tripwire, or on a text the reserved word.
- In `intake_report`, the tripwire and the rule are each computed once (A11): `rw = (source_channel == RESERVED_WORD_CHANNEL and bool(content_text) and reserved_word_hit(content_text))`, then `held = hit or rw`.
- The overlay and the floor both key on `held`.
- `payload["reserved_word"] = {"version", "hit": rw}` on `member_sms` only (D-5).

**`intake/damper.py`** (1409 → 1453, `0953271dede0db21`), §1.3.2:
- The import becomes `PRIORITY_ORDER, engages, intake_report`, and the dead `tripwire_hit` import is dropped. No test reaches `damper.tripwire_hit` (grepped).
- `priority_of(content_text, *, source_channel=None)`: keyword-only (A7), first branch `engages`. Its docstring names what a forgotten channel costs: the queue lane, the landed lane (protected only by W5's floor), and the quarantine lane (W4b).
- The burst carve-out and the lane line both pass the channel.
- Dated notes: the compute the rule adds inside the advisory lock (A11), and the table-reading legs appended after the "EIGHT LEGS" header, "not counted into the eight" (A6).

**`console/quarantine_read.py`** (308 → 312, `83dd4939bfaddf55`), §1.3.3: the claimed channel is computed once and passed to `priority_of`.

**`api/app.py`** (1604 → 1608, `76a88e056663d87a`), §1.3.4:
- One import line: `from packages.spine.intake.intake import engages`.
- `SMS_EMERGENCY_KEYWORDS` and `forced_redirect` are deleted, along with `hit = tripwire_hit(body.body)`.
- `redirect = engages(body.body, SMS_CHANNEL)`.
- The constants comment (`#:` → `#`, since its constant is gone), the fall-through comment and the docstring now say this truthfully.
- `create_report` is unchanged.

**`tests/test_journey_1_member_reports.py`** (805 → 810, `ff616c264f4b5de7`): the words-only correction (A13, PR-187 (1)).

**`tools/stranger_sources.json`** (27 → 27, `ab4707897b404558`): one digest.

**`ARCHITECTURE_MAP.md`** (1589 → 1591, `10c9ae6c387de3d8`), §1.3.5: 475 → 477 public symbols.

**Untouched:** `test_sms_inbound.py` stays at `9f649857f1e1f421`. `git diff --quiet 8bcfe9b7 <c> -- packages/spine/tests/test_sms_inbound.py` exits 0 at each of `ef3c77bd5`, `f7b5fc5c4`, `372f1fdb9` and `552eeac91`.

## The witnesses
**Green at the tip:** `Ran 20 tests in 36.670s` / `OK`. W4a's rows under both interpreters, via `<S>/4747/w4a_rule_table.py`:
- `python 3.12.14 unidata 15.0.0 rows 84` / `RESULT all 84 rows agree` (exit 0);
- `python 3.14.3 unidata 16.0.0 rows 84` / `RESULT all 84 rows agree` (exit 0).

**The sabotages.** Each σ is one hunk, applied uncommitted to the committed tip. For each one:
- its diff is saved at `<S>/4759/sigma/<label>.diff`;
- the two EM-2 classes (7 tests) ran;
- the file was restored with `git checkout --`;
- `git status --porcelain` was empty after every one ("restored-clean True").

Named reds:

| σ | first red |
|---|---|
| W1 σ1, overlay on `hit` | W1 line 716 `'none' != 'engaged'` (also W2 :830, W5 :916) |
| W1 σ2, `engages` without the SMS disjunct | W1 line 715, the reply (also W4b, W3, W2, and 43 W4a rows) |
| W1 σ3, `redirect = tripwire_hit(body.body)` | W1 line 715 (also W3 :868, W2 :821) |
| W1 σ5, verdict not sealed | W1 line 734 `(None, False) != ({'version': 'v1', 'hit': True}, False)` |
| W1 σ6, bare branch as `any` | W1 line 724, leg 3 (also 7 carve-out rows of W4a) |
| W2, carve-out on the tripwire | W2 line 821 `[('admitted', True), ('admitted', True), ('queued', True)] != …` (only W2) |
| W3, lane computed without the channel | W3 line 866 `('normal', None) != ('tripwire_lexicon', None)` (only W3) |
| W4a, raw `.casefold()` | 6 rows: ＳＯＳ Ⓢⓞⓢ ⁹¹¹ ⑨①① ŚOS S̶O̶S̶ |
| W4a, no digit mapping | 3 rows: ٩١١ ९११ ๙๑๑ |
| W4a, substring matching | 9 rows, including isosceles, Rossos, 9111, x911, 911th, SOS911, 0911, SOS², SOS② |
| W4a, channel dropped in `engages` | the web SOS row (also W4b :616 and W6 :973) |
| W4b, `_row` without the channel | W4b line 614 `'normal' != 'tripwire_lexicon'` |
| W5 σ4, floor on `hit` | W5 line 914 `'normal' != 'tripwire_lexicon'` |
| W6, hold without its channel condition | W6 line 967 `['engaged', 'engaged'] != ['none', 'none']` |
| **Mine:** `_TOKEN = \w+` (underscore glues) | W4a rows `911_` and `sos_help` |
| **Mine:** `bool(words) and` guard dropped | W4a rows 🆘 and `!!!` |
| **Mine:** verdict sealed on every channel | W6 line 979 `(True, False) != (False, False)` |

**The end-to-end check under each σ (plan §5/§8, doctrine S2).** The unit brief does not list this; plan §8 does. For each of W2, W3, the four W4a σs, W4b, W5 σ4 and W6's σ, I ran the plan's end-to-end subset plus W1: journey 1, `test_living_loop`, `test_terminal_organ` and `test_overlay_release` as whole modules. Every run gave `Ran 61 tests … OK`, with times from 132.874 s to 160.868 s. So no end-to-end test in that subset already refuses any of those σs.

## Runs
Every run went through `<S>/4759/run.py`, which records the command's own exit status, HEAD, the dirty count and the wall time. The whole-module batch ran at HEAD `552eeac91700` with dirty 0, sequentially, one container.

The brief's 19 modules (the plan's 18 plus `test_stranger`):

| module | wall | result |
|---|---|---|
| test_sms_inbound | 37.5s | `Ran 20 tests in 36.670s` OK |
| test_sms_help | 19.5s | `Ran 4 tests in 18.762s` OK |
| test_overlay_release | 37.5s | `Ran 11 tests in 36.692s` OK |
| test_deflection_channel | 18.4s | `Ran 12 tests in 17.964s` OK |
| test_intake | 16.5s | `Ran 17 tests in 16.279s` OK |
| test_damper | 21.3s | `Ran 57 tests in 21.065s` OK |
| test_console_quarantine | 19.6s | `Ran 25 tests in 18.978s` OK |
| test_api | 37.8s | `Ran 23 tests in 37.638s` OK |
| test_corpus | 28.0s | `Ran 53 tests in 27.610s` OK |
| test_triage | 17.2s | `Ran 19 tests in 16.991s` OK |
| test_journey_1_member_reports | 21.6s | `Ran 1 test in 20.868s` OK |
| test_living_loop | 38.2s | `Ran 20 tests in 37.617s` OK |
| test_human_act_actor | 18.8s | `Ran 10 tests in 18.120s` OK |
| test_suite_integrity | 38.0s | `Ran 6 tests in 37.779s` OK |
| test_archmap | 5.3s | `Ran 13 tests in 5.211s` OK |
| test_capability_ledger | 1.8s | `Ran 3 tests in 0.607s` OK |
| test_fictional_register | 12.2s | `Ran 13 tests in 12.148s` OK |
| test_pii | 18.7s | `Ran 14 tests in 18.439s` OK |
| test_stranger | 5.4s | `Ran 34 tests in 5.315s` OK |

Eleven more that my reading shows reach the changed paths (the SMS route, the damper's entries, the quarantine read, the handoff fixtures W1 borrows):

| module | wall | result |
|---|---|---|
| test_full_loop_rehearsal | 18.5s | `Ran 1 test in 18.136s` OK |
| test_health_seam | 17.9s | `Ran 31 tests in 17.501s` OK |
| test_journey_3_recipient_guided | 31.7s | `Ran 1 test in 31.121s` OK |
| test_drain_worker | 22.5s | `Ran 14 tests in 22.246s` OK |
| test_pipeline | 70.0s | `Ran 82 tests in 69.707s` OK |
| test_walk_join | 18.2s | `Ran 1 test in 17.829s` OK |
| test_console | 18.5s | `Ran 54 tests in 18.293s` OK |
| test_console_design | 0.2s | `Ran 20 tests in 0.144s` OK |
| test_governed_handoff | 631.0s | `Ran 91 tests in 630.403s` OK |
| test_consent_carveout | 17.0s | `Ran 2 tests in 16.611s` OK |
| test_stop_during_hold | 17.8s | `Ran 7 tests in 17.094s` OK |

Batch line: `DONE worst exit 0`.

**Checks:**
- `archmap --check` before commit 4: `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 15` (exit 1). After: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- `evals/check_landing.py --base aec4670b… --head HEAD`: `check_landing: ✓ all five checks clean`. Sealed set ✓; trailers ✓ over 6 commits; digests ✓ with 0 claims; person-data ✓, clean over 740 added lines in 9 files.
- The partition (maker 4747's `shard.py`, which imports `evals/statespec_shards.py` and never calls `main()`): `RESULT modules 153 sizes [26, 26, 26, 25, 25, 25] test_sms_inbound in shard 5`.
- `git diff --stat 8bcfe9b7 HEAD`: 8 files, 162 insertions(+), 31 deletions(-). They are the plan's §4 paths 1–5 and 7, journey 1, and `tools/stranger_sources.json`. No sealed file. Of the 14 bound files, only journey 1 changed since `aec4670b` (`RESULT bound files 14 changed since aec4670b [journey 1]`).
- The whole plane on the built rule, under 3.12 and 3.14:
  - lead (`c + "SOS"`): 15.0.0 973452 · 16.0.0 968426 · held on 15.0.0 only 5026 · held on 16.0.0 only 0;
  - trail (`"SOS" + c`): held on 15.0.0 only 5030 · held on 16.0.0 only 0;
  - 911 in each decimal-digit script: held on 16.0.0 only 8 (U+10D40, 116D0, 116DA, 11BF0, 16130, 16D70, 1CCF0, 1E5F1).
  - These equal door 4738's counts on its prototype.
- Cost at the 20,000-character field cap on 3.14.3, per call: `reserved_word_hit` 1.25–4.07 ms, `tripwire_hit` 9.47–12.20 ms.

**Not run, with the reason:**
- No web runs: nothing under `web/` changed, and `node_modules` was not copied.
- No `test_tenancy_guard`: no product SQL statement was added or edited.

## Instruments
**The one moved digest (ruling 123):**
- Journey 1 goes from `ee9e7606f33f947bbddfd7fb3f449553671c526c502436868bcde0fa94910847` to `ff616c264f4b5de738f6016adf7b85d29282dd76a36d1391c2ae7d78311e7ab4` (the file's `shasum -a 256` at `f7b5fc5c`).
- Compared field by field: 14 files before and after, one moved; `reviewed_base` and `required_ids` are the same.

**The refusal, recorded first** (at `f7b5fc5c`, with the old contract):
- `check_source: REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`
- `test_stranger`: `Ran 34 tests in 1.456s` / `FAILED (errors=44)`. This is the control that shows the pin has teeth.

**After the move:** `check_source: PASS — 14 files, required_ids 6`; `test_stranger` `Ran 34 tests in 4.734s` OK; journey 1 `Ran 1 test in 19.565s` OK.

**Words-only proof:** the file parses to the same AST as at `ef3c77bd` with docstrings neutralised, `assert calls 96 -> 96`. The control over `9cbb570b` gives AST equal `False`, so the comparison can fail.

**Map:** 475 → 477 public symbols. By plan §4 and register entry 3 this is ordinary regeneration, not an instrument change. No census anchor, pinned set, `evals/` file or other `tools/` file moved. No `"human"` constant was added (`test_human_act_actor` is green).

**Drafted register entry** (for the landing; I did not edit the register):

> **## N · 2026-09-30 — the named replay's source contract binds journey 1's words as EM-2 corrected them (EM-2; rulings 64, 89, 123 and 127)**
> - **What changed:** one line of `tools/stranger_sources.json`. The digest for `packages/spine/tests/test_journey_1_member_reports.py` moves from `ee9e7606…0847` to `ff616c26…7ab4`, the file's sha256 after the words-only commit. `reviewed_base`, `required_ids`, the fourteen names and the other thirteen digests are unchanged, diffed field by field. `check_source()` passes with 14 files bound.
> - **Why:** EM-2's product commit (ruling 127) made journey 1's sentence "the reply's redirect, and no hold — the map's "reply-only"" false. The rule for bound files (PR-187 (1)) requires the words-only correction in the same landing. After that commit, `check_source` refuses every tip until the digest moves.
> - **Commits:** `f7b5fc5c` (the words) and `372f1fdb` (the digest), by maker 4759, on `claude/em2-reserved-word-build-4759`.
> - **Ruling 123's five conditions:**
>   1. The ordinary door on the unit: *pending*.
>   2. The second door, charged only with "does this bind unreviewed bytes or weaken the instrument?": *pending*.
>   3. One digest per changed file: one.
>   4. The refusal recorded first: `check_source: REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` and `test_stranger` `FAILED (errors=44)` at `f7b5fc5c`.
>   5. This entry, the revert and the digest.
> - **Words only:** AST equal with docstrings neutralised; `assert` calls 96 → 96; the control over `9cbb570b` gives `False`.
> - **Disclosed ceilings:**
>   - `reviewed_base` still names `ac26388c7`, as entry 23 disclosed.
>   - The contract's only guard is review.
>   - r17's own journey-1 re-binding and EM-1's move this same line. Whichever lands later re-cuts its digest on that day's `main`.
> - **Revert:** `git revert` of `372f1fdb` together with or after `f7b5fc5c`. A lone revert of `372f1fdb` leaves `test_stranger` red. Not run.
> - **Digest:** the next digest after the landing.

## Words and screens
- **No new sentence and no screen.** The reply's words are byte-identical: `SMS_EMERGENCY_REDIRECT`, `SMS_SAFETY_LINE` and the "received" / "queued" tails. They are unseated incumbent machine words (F-2) and now reach more texts.
- **The operator's view:** a reserved-word card shows the raw `tripwire_lexicon` lane (D-7) and the raw handoff codes. No lexicon or DESIGN change, so no design door is owed.
- **Journey 1's corrected docstring:** these are the hand's words, marked with the date and the maker.

## Departures
1. **`intake.py`'s floor comment.** Plan §1.3.1 asked to re-word it from "the tripwire" to "the hold". I appended a dated note instead and left the history as it stood.
2. **W2's σ** ran in its one-hunk form (Basis, item 3).
3. **`intake_report` does not call `engages`.** Per A11 it computes `hit` and `rw` once each, because it also seals them; `engages` holds the same formula for the other four consumers. Two expressions of one rule, witnessed by W6 and by W4a (the channel σ reddens W4a, W4b and W6).
4. **The `ponytail:` note at the damper's advisory lock (A11).**
   - Ceiling: up to three `reserved_word_hit` calls per SMS arrival inside the lock, plus one per drained row (at most `_DRAIN_BATCH`), each folding the text again.
   - Upgrade: compute `engages` once in `submit_report` and pass the result into `intake_report`, if the lock's hold time ever matters.
5. **The end-to-end check under the σs and eleven more modules** were run beyond the unit brief's list.

## For the ledger (a claim for the landing; rows move only after it lands, ruling 125)
- **J-1.distress** (AMBER → AMBER): its "Built" list can add "the SMS reserved words' hold and page (ruling 127)". The missing half still stands: SMS deflection seal, retry ladder, ten lanes, SEC-5, and "an SMS … card … can reach no terminal". A reserved-word card joins that class. Candidate witness: `test_sms_inbound.py::ReservedWordTextIsHeldAndPaged::test_A_TEXT_…_STRANGER_VERIFIES_it`.
- **AC-4, AC-14 and G-A4-a:** no sentence becomes false. AC-14's precision for the rule is not established (TW-2).
- **The evidence map** `evidence/maps/journeys-2026-09-24.md:109` still reads "Reserved SMS words …: reply-only". It is dated evidence and is not edited; it is named here for the hand.
- **The digest owes:**
  - the false-alarm cost until EM-1 (F-3);
  - the forks: the emoji and separated forms, a reserved word beside a keyword, other languages (F-1), the reply words (F-2), and canon §5.9's cell (F-4, A10);
  - the hand's reading of "ONLY" and of the fold;
  - the storm disclosure in §1.6.

## Could not verify
- **CI's python3.12 run of the module.** Nothing was pushed. Locally W4a's rows agree under 3.12.14 via the stdlib script, and on 3.14.3 in the module run.
- **The interpreter-table divergence is not cured.** 5,026 / 5,030 code points are held on 15.0.0 only, and 8 digit scripts on 16.0.0 only. CI cannot witness the latter. This is disclosed in both headers.
- **The rule's false-alarm rate against AC-14's floor:** not established.
- **Whether r17 or EM-1 rebases cleanly** onto `app.py`, journey 1, `stranger_sources.json` and the map. Conflicts in the journey 1 digest and the map header are expected; I did not measure them.
- **The revert paths:** not run.
- **Timings** are single runs on a shared machine.
- **Tokens spent:** not measured. I spawned no agents.
- **My effort setting:** my definition pins extra-high, and I cannot observe it.

## Closure
- **Worktree:** clean at `552eeac9`; `git status --porcelain` gives 0 lines.
- **Container and volume:** `spine-intake-test-pg-4759` is gone (`docker ps -a --filter name=spine-intake-test-pg-4759 -q | wc -l` gives 0), and so is its volume (`docker volume ls -q | grep -c 4759` gives 0). I touched no other container.
- **Scratch, only under `<S>/4759/`:**
  - scripts: `run.py`, `sigma.py`, `summarize.py`, `plane.py`, `cost.py`, `astcmp.py`, `cs.py`, `modules.py`;
  - commit texts `msg-1..4.txt` and `c1..c4-numstat.txt`;
  - `plane-312.json` and `plane-314.json`;
  - `sigma/*.diff` (17) and `logs/`.
  - I only read maker 4747's `w4a_rule_table.py` and `shard.py`, and door 4738's files; I wrote nothing there.
- **Walls:** every Python run used `-B`. No `cd`, no `&` chain, no stash, no network, no `gh`, no push.
- **The harness refused nothing.**
- **Clock:** started 22:41 IST, ended 23:49 IST (read with `date`).
