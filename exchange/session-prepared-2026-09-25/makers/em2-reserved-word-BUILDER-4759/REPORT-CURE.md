*Saved by the orchestrator from maker 4759's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

**Maker 4759: EM-2's cure after door 4784's refusal (B1, the stronger road; A4, A6, A8)**

**Journey 1, the bound file, is untouched by this cure** (`git diff --quiet 552eeac9 HEAD -- packages/spine/tests/test_journey_1_member_reports.py tools/stranger_sources.json` exits 0). Door 4784's signature on its bytes `ff616c26…` therefore stands, and no new refusal or re-binding is owed. I ran on Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high; I ran as defined and cannot observe the setting.

## Summary
Branch `claude/em2-reserved-word-build-4759`, worktree `~/Work/.libration-platform-worktrees/em2-reserved-word-build-4759`. Since my first report, three things are new on it:
1. **`git merge --ff-only 15add227`**, maker 4799's cure witnesses `9f7c7bcd` and `15add227`. It fast-forwarded cleanly. Tree `8deef3d0…`; the witness file is `5f9fd3535833b74a`, 1076 lines, exactly as the charge says.
2. **`99a5a24d5b41ba894f38c9143ccdc9cc74801ffe`**: `fix: the hold, the lane, the reply and the sealed verdicts read one pair — intake._verdicts (door 4784's B1, the stronger cure)`.
3. **`3d383b9d43ab3f3ad0690b067d417c87a91e1e56`**: `intake: door 4784's A4, A6 and A8 in words only — …`.

- **Tip:** `3d383b9d`, tree `da9d9ae3fdff2bd3076644fb78e1be16dfb2b049`.
- **Pushed:** `origin/claude/em2-reserved-word-build-4759` = `3d383b9d43ab3f3ad0690b067d417c87a91e1e56`. The push was gated on `check_landing`'s own exit status and printed `552eeac91..3d383b9d4  claude/em2-reserved-word-build-4759 -> claude/em2-reserved-word-build-4759`, exit 0. It also carries 4799's two commits, which sit under mine. Nothing lands.
- **What the unit now does:** given the same text and channel, the hold, the lane floor, the two sealed verdicts, the damper's lane and burst carve-out, the quarantine's lane and the SMS reply all read one pair, `intake._verdicts(text, channel)`. They cannot disagree.
- **Revert:** `git -C "<WT>" revert --no-edit 3d383b9d 99a5a24d` (not run). That restores `552eeac9`'s product with 4799's witnesses still on top; those witnesses stay green there (4799 measured `Ran 21 tests … OK` on `552eeac9`'s product).

## Basis
- **Read whole:** door 4784's report and maker 4799's report.
- **Read:** the door's four σ diffs and 4799's three. 4799's three are sha-equal copies of three of the door's (`c8e2388a20f30272`, `5cf4e854c9282608`, `cf561b1a193a8af7`).
- **The harness cut this run** ("You've hit your session limit") while the whole-module batch was running. On resume, measured at 07:19 IST:
  - the worktree was clean at `3d383b9d`;
  - container `spine-intake-test-pg-4759` was absent;
  - the 22-σ batch and the 5-σ end-to-end batch had both finished before the cut, and I had read their results.
- **The batch cut mid-flight** had in fact reached `DONE worst exit 0` (30 modules, all at `3d383b9d` dirty 0). Per the resume instruction I did not trust it: I kept it as `logs/modules-cure-first-attempt.txt` and re-ran it whole (`modules-cure2.txt`, below).
- **Facts found wrong against the bytes:**
  - None in the charge.
  - Every σ line number has moved by +18, because 4799 added lines above them. W1's reply leg is now :733, its overlay :734, leg 3 :742, leg 4 :752; W2 :839; W3 :884; W4a :604; W4b :630; W5 :932; W6 :985 and :997; W-A1 :1060; W-A3 :1067.

## What was built
**`intake/intake.py`** (206 → 220 lines, `8f8075e9a8731f88`):
- A new private helper, `_verdicts(content_text, source_channel) -> (tripwire_hit, member_sms and reserved_word_hit)`. An empty text gives `(False, False)`.
- `engages` is `any(_verdicts(...))`. Its first docstring line is unchanged, so the map does not move.
- `intake_report` reads `hit, rw = _verdicts(content_text, source_channel)` for the overlay, the floor and both sealed verdicts.
- The helper's docstring is precise: "given the same text and channel"; a caller that passes no channel reads the web's answer, as `priority_of` says.
- It is private, so `archmap --check` stays byte-equal and no map commit is owed.

**`api/app.py`** (1608 → 1613, `2664ee5334dfde20`) and **`intake/tripwire.py`**: B1's two false sentences are struck as `~~…~~`, with the true words, the date and the door named beside them.

**Words only, in commit `3d383b9d`:**
- **A4.** `tripwire.py` (349 → 372, `f5a93a57bad4377c`) and `damper.py` (1453 → 1466, `2903a3027b00d8a8`) each get a dated note. I measured this myself with `<S>/4759/stand_in.py` on the built function:
  - every code point c standing in for one character of each reserved word: `RESULT 15.0.0 only: 0 … 0 code points` / `RESULT 16.0.0 only: 42 (code point, word, index) triples, 27 code points`;
  - the 27 are the 11 OUTLINED LATIN CAPITALs (U+1CCD8 … 1CCEE) and the digits 1 and 9 of the 8 scripts;
  - the notes state the direction: CI's 3.12 holds more beside the word; the shipping 3.14 holds more for these.
- **A6.** "put to him in the digest" is struck for "to be put to him in the digest".
- **A8.** The damper's drain comment, `readmit_quarantined`'s docstring and `sweep_expired_keys`' "non-tripwire arrivals" now name the hold. `_TOKEN`'s "letters and digits" is struck: `[^\W_]` matches U+0BF0 (No) and U+16EE (Nl) on both interpreters, measured.

**Proof that `3d383b9d` is words only:** `AST equal with docstrings neutralized: True` for both files against `99a5a24d`. The control against `8bcfe9b7` gives `False`, so the comparison can fail.

**Untouched:** `test_sms_inbound.py` stays `5f9fd3535833b74a` (`git diff --quiet 15add227 HEAD` exits 0), and so do journey 1, the contract and the map.

## The witnesses
- `test_sms_inbound` whole: `Ran 21 tests in 43.442s` / `OK`.
- 4747's `w4a_rule_table.py`: `RESULT all 87 rows agree` under both 3.12.14 and 3.14.3.

**Every σ:** one hunk, applied uncommitted to `3d383b9d`. The original file was saved first; the 8 EM-2 tests ran; the file was restored with `git checkout --`; then `cmp` against the saved copy. Every one printed `restored-clean True cmp-exit 0`. Diffs are in `<S>/4759/sigma-cure/`.

**The door's four, re-applied to my bytes** (4799's three are the same diffs):

| σ | first red |
|---|---|
| hold reads the first line, at `intake_report`'s call (`_verdicts(content_text.splitlines()[0], …)`; the door's `rw` line no longer exists) | W-A1 :1060 on "…stuck\ncall 911" and "EMERGENCY\nSent from my phone" |
| the same σ inside `_verdicts`, where every consumer reads | W-A1 green (no divergence is possible any more); W4a :604 on both rows and W-A3 :1067 |
| `.casefold()` dropped | W4a :604 on 🅂🄾🅂 and 𝐒𝐎𝐒 |
| sealed `"hit": held` | W-A3 :1067 on the smoke row |
| `_ANYWHERE={"911"}` | W3 :884 and 8 W4a rows |

**My seventeen, still red.** Three were re-expressed because the cure removed their hunk:
- W1-s2: the SMS disjunct dropped inside `_verdicts`;
- W4a-channel-dropped: the channel condition dropped inside `_verdicts`;
- W6: `_verdicts(content_text, RESERVED_WORD_CHANNEL)` in `intake_report`, W6's own second named form.

| σ | first red |
|---|---|
| W1-s1 | :734 (also W2 :848, W5 :934, W-A1 on 46 rows) |
| W1-s2 | :733 (97 failures) |
| W1-s3 | :733 (also W3 :886, W2 :839, W-A1) |
| W1-s5 | :752 (also W-A3 on 84 rows) |
| W1-s6 | :742 |
| W2 | :839 |
| W3 | :884 |
| W4a raw-casefold | 8 rows |
| W4a no-digit-mapping | 3 rows |
| W4a substring | 9 rows |
| W4a channel-dropped | web row, W4b :632, and now W6 :985 (the channel is shared with the hold) |
| W4b | :630 |
| W5 σ4 | :932 |
| W6 | :985 |
| OWN underscore | `911_`, `sos_help` |
| OWN empty-tokens | 🆘, `!!!` |
| OWN verdict-every-channel | :997 |

**S2 under the door's σs:** the subset (journey 1, the living loop, the terminal organ and the overlay release) plus W1 gave `Ran 61 tests … OK` under each of the five σs above, from 148.086 s to 168.635 s. So no end-to-end test there refuses them, and the new witnesses keep their signal on my bytes.

## Runs (`modules-cure2.txt`, the re-run; all 30 at HEAD `3d383b9d43ab` dirty 0; `DONE worst exit 0`)

| module | result |
|---|---|
| test_sms_inbound | `Ran 21 tests in 43.442s` OK |
| test_suite_integrity | `Ran 6 tests in 38.072s` OK |
| test_fictional_register | `Ran 13 tests in 12.256s` OK |
| test_pii | `Ran 14 tests in 18.421s` OK |
| test_tenancy_guard | `Ran 11 tests in 18.885s` OK |
| test_console_quarantine | `Ran 25 tests in 23.641s` OK |
| test_damper | `Ran 57 tests in 26.275s` OK |
| test_intake | `Ran 17 tests in 18.536s` OK |
| test_api | `Ran 23 tests in 41.748s` OK |
| test_archmap | `Ran 13 tests in 5.171s` OK |
| test_journey_1_member_reports | `Ran 1 test in 21.015s` OK |
| test_living_loop | `Ran 20 tests in 36.103s` OK |
| test_terminal_organ | `Ran 28 tests in 26.142s` OK |
| test_overlay_release | `Ran 11 tests in 36.655s` OK |
| test_stranger | `Ran 34 tests in 4.996s` OK |
| test_human_act_actor | `Ran 10 tests in 19.470s` OK |
| test_corpus | `Ran 53 tests in 28.013s` OK |
| test_triage | `Ran 19 tests in 16.281s` OK |
| test_sms_help | `Ran 4 tests in 17.362s` OK |
| test_deflection_channel | `Ran 12 tests in 18.121s` OK |
| test_drain_worker | `Ran 14 tests in 20.831s` OK |
| test_capability_ledger | `Ran 3 tests in 0.655s` OK |
| test_pipeline | `Ran 82 tests in 68.095s` OK |
| test_walk_join | `Ran 1 test in 17.593s` OK |
| test_console | `Ran 54 tests in 18.569s` OK |
| test_full_loop_rehearsal | `Ran 1 test in 18.103s` OK |
| test_health_seam | `Ran 31 tests in 17.695s` OK |
| test_journey_3_recipient_guided | `Ran 1 test in 29.058s` OK |
| test_consent_carveout | `Ran 2 tests in 18.415s` OK |
| test_stop_during_hold | `Ran 7 tests in 19.148s` OK |

**Checks:**
- `check_landing --base aec4670b --head HEAD`: `check_landing: ✓ all five checks clean`, over 10 commits; person-data clean over 890 added lines in 9 files.
- Partition: `RESULT modules 153 sizes [26, 26, 26, 25, 25, 25] test_sms_inbound in shard 5`.
- `archmap --check`: `byte-equal to regeneration`.
- `check_source: PASS — 14 files, required_ids 6`.

## Instruments
None moved: no anchor, pinned set, bound digest or map line, and no register entry is owed. The `ponytail:` lock note stays true: at most three `reserved_word_hit` calls per SMS arrival. The rule is now evaluated on every SMS text, not only when the tripwire misses; that is within the same bound.

## Words and screens
None changed. The reply's words are byte-identical.

## Departures
1. **Three of my σs were re-expressed**, because the cure removes their hunks. All three are named above.
2. **The door's first-line σ was run in two places:** at the hold's call (the door's meaning) and inside the shared helper, to show the stronger road.
3. **`test_governed_handoff` was not re-run** (631 s). Its product path is unchanged by the cure: `_verdicts` gives the old answers for every channel by construction, and the door did not re-run it either.

## What the charge asked that I did not do, and why
- **A8's two statespec sites** (`statespec/model.py:414-415`, `TRANSITIONS.generated.md:33`) follow canon's §5.9 cell, which is F-4 and the founder's. I left them untouched.
- **A6 in the trailer.** Every commit's `Landing-Basis` trailer is the unit brief's fixed text and still says "is put to him in the digest". The product comment now says "to be put". Making the trailer true, or changing it, is the hand's.
- **A5, A7, A9 and A10** were not in this charge. They are the landing's.

## Could not verify
- CI's 3.12 run of the module. The local 3.12 has no psycopg, so 3.12 was checked at the rule level only.
- Shard timing on CI.
- The reverts (not run).
- My effort setting.

## Closure
- **Worktree:** clean at `3d383b9d`; `git status --porcelain` gives 0.
- **Pushed ref:** `origin/claude/em2-reserved-word-build-4759` = `3d383b9d`.
- **Container and volume:** `spine-intake-test-pg-4759` is gone (`docker ps -a … -q | wc -l` gives 0; volumes matching 4759: 0). I touched no other container.
- **Scratch, only under `<S>/4759/`:**
  - `stand_in.py`, `stand-312.json`, `stand-314.json`;
  - `sigma-cure/` (22 diffs) and `sigma-orig/`;
  - `msg-5.txt`, `msg-6.txt`, `c5-numstat.txt`, `c6-numstat.txt`;
  - logs `sigma-cure-*`, `modules-cure-first-attempt.txt` and `modules-cure2.txt`.
- **Walls:** no `cd`, no `&` chain, no stash, no `gh`.
- **The harness refused nothing.** The only interruption was the session limit.
- **Clock:** resumed at 07:19 IST, ended at 07:31:52 IST (read with `date`).
