*Saved by the orchestrator from maker 4814's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4814 — GS-1's witnesses (W1, W2, W2b), red first

I ran on Claude Opus 5.5 (`claude-opus-5-5`). My definition pins extra-high effort and the founder asked for high. I ran as defined and can't see the applied setting. Clock (`date`, IST): started 2026-10-01 07:34:47, last read 08:11:26.

**Nothing was pushed.** The unit brief says "Do not push". No product byte was changed in any commit.

**Disclosed slip.** One read-only command began `cd /tmp 2>/dev/null; python3 -B …/summarize.py …`. That is a `cd` in a command chain, which the walls forbid. It changed nothing (the shell's cwd resets per call; every path in it was absolute), and I didn't repeat it.

## Summary
- **Branch:** `claude/gs1-grave-stems-witness-4814`, worktree `~/Work/.libration-platform-worktrees/gs1-grave-stems-witness-4814`.
- **Commit 1, the only one:** `69b312ff54a913644cd05dce674f69c26354c308` — "test: GS-1's witnesses, red first — a grave phrase texted or typed is held and paged as a fire is, the grave phrases reach the floor and the gated words do not, the ratified v0 stems are seated".
- **Tip tree:** `24deda7cf6d9003e0bc88b44291d6a2052221385`.
- **Branch sha pushed:** none.
- **What the unit now does:** three witnesses state, before the build, what seating the two classes must do. All three are red at the base and all three are green on an uncommitted prototype.
  - **W1**, end to end: grave texts and a grave web report are answered, held, laned, discovered, paged and verified exactly as their fire/smoke controls are. The record carries `{"version": "v1.7", "hit": True}` and no class word.
  - **W2:** 104 phrase rows through `tripwire_hit`.
  - **W2b:** the 65 ratified v0 entries are seated in their class lists and each fires on its own text.
- **Revert (not run):** `git -C "$HOME/Work/.libration-platform-worktrees/gs1-grave-stems-witness-4814" revert --no-edit 69b312ff`. Since nothing is pushed, not integrating the branch reverts it too.

## Basis
**Base:** `3d383b9d43ab3f3ad0690b067d417c87a91e1e56`, EM-2's cured build tip, equal to `origin/claude/em2-reserved-word-build-4759` in W2. The worktree was made with the brief's exact `worktree add` command, substituting that sha.

**Confirmed at the base:**
- `test_sms_inbound.py` is 1076 lines, sha256 `5f9fd3535833b74a`.
- `TRIPWIRE_VERSION = "v1.6"` (`tripwire.py:39`).
- `intake._verdicts` exists (`intake.py:41`) and `engages` reads it (`:57-63`).
- Draft `exchange/D02_STEMS_DRAFT_2026-09-02.md` sha256 is `bceb320369fc55e72096ff6534780a3d866be7f3d4f389715788ba670edd6d3f`, with one commit, `470c0e9cd`.

**Read whole:** both briefs; plan 4789; door 4800's report; door scripts `v0parse.py`, `widen.py`, `sigma.py` and `lexicon.py` (read only, not copied); EM-2's REPORT-CURE and 4799's REPORT; `THE_HANDOFF.md` §2, §3 and §8 with §8.8; `TESTING_DOCTRINE.md`; `STANDING_AUTHORITY.md` rules 34–38; rulings 176–192 in C (BATCH 16–18, with 181 and 188); ruling 5 of 2026-09-03. **Read in part:** EM-2's builder REPORT.md (only its directory listing and line count were taken, not the text).

**Read in the product tree:** `tripwire.py`, `intake.py`, `test_intake.py` and `test_sms_inbound.py` whole; `app.py` 225–284, 400–459 and 600–838; `handoff.py` 820–935; the `gh`, `orl`, `living._sign_in/_authority/_skeptic`, `stranger_capture`, `db_util`, `test_suite_integrity:282` and `proof/export.py` heads.

**Rule 36.** Rulings 181 and 188 are cited in the landed text by date only ("the founder's ruling of 2026-10-01 …"); `git grep -c "181\|188"` over both files gives no match. Rulings 5 of 2026-09-03 and 64 (`RULINGS_2026-09-24.md:78`) are on the base.

**Facts of the briefs found wrong against the bytes:**
1. The unit brief says "Confirm `tripwire.py` there carries EM-2's `engages`". `engages` is in `intake.py:57`. `tripwire.py` carries `reserved_word_hit`, `_RESERVED` and `_ANYWHERE`. (The dispatch line itself was right: "`intake._verdicts` exists and `engages` reads it".)
2. The plan's §5 says "5 texts". The list is 6 (A5, already adjudicated). W1 sends 6.
3. The standing brief gives two `Co-Authored-By` lines (Fable and Opus). The unit brief says "then `Co-Authored-By: Claude Opus 5.5`". I used the unit brief's lines; `check_landing` passes.

## What was built
**`packages/spine/tests/test_sms_inbound.py`:** 1076 → 1272 lines, numstat `196 0`, sha256 `5f9fd3535833b74a` → `b7d73fa8308541cc`.
- **The class (§5 W1; A5, A6, D-7).** A section banner and class `GravePhrasesAreHeldAndPaged`, appended after EM-2's class. It builds its own database in `setUpClass`. It binds `_sign_in`, `_authority` and `_skeptic` (living), `_text` and `_overlay_of` (orl), and `_received` (EM-2's class).
- **Fixture and inputs.**
  - Seed campus via `gh.handoff_fixture`, one on-call row, the local test authority, and one `orl._label()`.
  - Six texts from +15550151…156: C-S smoke, S1 "i want to die", S2 "my friend said he is going to kill himself", S3 "he wont let me leave his room", S4 "i think someone spiked my drink", and B-S "this printer in the cedar lab is killing me".
  - Then three web reports: C-W fire, W-1 "I am going to kill myself", and B-W "the elevator is dying on me".
- **Leg 1, the replies,** is asserted before any web report is filed (A6). Each S reply must equal C-S's, which is a FIXTURE-checked redirect; B-S must get the received-plus-safety-line reply with `False`.
- **Legs 2–9:**
  - 2: the web `emergency_redirect`, and the render seals `(200, {'sealed': True, 'already_sealed': False})` for C-W and W-1.
  - 3: each grave card's overlay equals its control's; the benign cards are `none`.
  - 4: the staged tripwire is exactly `{"version": "v1.7", "hit": key in held}` for all 9 cards, and no class word appears in the seal.
  - 5: queue lanes.
  - 6: fold, then ONE signed beat; `errors == {}`; each grave card's episode tuple equals its control's.
  - 7: the on-call list is exactly the 5 grave cards plus the 2 controls.
  - 8: no number, words or class word in any page, `page.sent` or progress fact.
  - 9: `_skeptic` is GREEN; each grave card's verified literal chain equals its control's; every card's `chain[0]` tripwire is v1.7 with hit as held.
- **σ list in the docstring (A5):** σ1–σ5, with σ4 named as in `intake.py`, not `tripwire.py`.

**`packages/spine/tests/test_intake.py`:** 645 → 928 lines, numstat `283 0`, sha256 `93afabe5e22d5dc9` → `f81db1a74aa05ce7`.
- **Two methods of `IntakeSliceTest`** (§5 W2/W2b; D-5 A):
  - `test_the_GRAVE_PHRASES_reach_the_floor_and_the_GATED_words_do_not` (W2): `tripwire_hit(text) is expected`, one subtest per row.
  - `test_the_RATIFIED_v0_stems_are_SEATED_byte_for_byte` (W2b): `assertIn(stem, getattr(tripwire, "_SELF_HARM_STEMS"/"_SEXUAL_VIOLENCE_STEMS", [])[cls])`, then `tripwire_hit(stem) is True` (A1).
- **`_GRAVE_PHRASE_CASES`:** 104 rows, all distinct, pure literals (A15). The group counts come from an awk count over the comment headers:
  - first person 18, apostrophe dropped or curled 5, third person 9, respelled 5, passive disclosure 4, bystander 5, Spanish v0 5;
  - the draft's open tail 10 (A1), line break for a space 3 (A2: "i want to\ndie", "kill\nmyself", and the v1.6 phrase "he is not\nbreathing");
  - door 4800's 17 probes, copied from its `widen.py` (A3);
  - precision pins 19 (expected False), and kept noise 4 (A3's collisions, expected True).
  - 18+5+9+5+4+5+5+10+3+17+19+4 = 104. By expected value: 85 True, 19 False.
- **`_D02_V0_RATIFIED`:** 65 `(class, language, stem)` entries. It is byte-equal, order included, to my parse of draft lines 9, 10, 17 and 18 (backticked tokens, de-duplicated in order, minus `touch`): `W2b literal == draft parse (order and bytes): True 65`. Per-line counts: 20/20/20 kept for self-harm EN (tokens/distinct/kept), 11/11/11 for self-harm ES, 23/21/20 for sexual-violence EN, 14/14/14 for sexual-violence ES. That is 65 entries and 64 distinct strings.
- **W2's docstring carries:**
  - the failure modes;
  - the standing rule verbatim (A9): "NEVER trade a false positive away for a false negative; gate the phrase, or keep the noise";
  - that removing a pin to widen a gate is lawful and a checker change (ruling 64);
  - the kept-noise labelling;
  - the `dragging her` narrowing with its measured loss (A3, below).

## The witnesses
**Red first, at the committed tip** (HEAD `69b312ff54a9`, dirty 0, product untouched):
- **W1:** `[sms-tip-whole-2] … exit 1 wall 77.5s` / `Ran 22 tests in 76.626s` / `FAILED (failures=1)`. It fails at `test_sms_inbound.py` line 1174, leg 1:
  `AssertionError: {'reply': 'Your report was received. If this is an e[93 chars]alse} != {'reply': 'If this is an emergency, call 911 or camp[155 chars]True}` … `: S1: a grave text was answered as routine`.
  The diff lines show `'emergency_redirect': False` against `True`, and the reply `'Your report was received. If this is an emergency, call 911 or campus safety now.'`. C-S passed its FIXTURE line.
- **W2 and W2b:** `[intake-tip-whole-2] … exit 1 wall 23.5s` / `Ran 19 tests in 23.287s` / `FAILED (failures=149)`, with 0 ERROR blocks.
  - W2: 84 subtest failures, the first at line 695 on `text='i want to die'`, `AssertionError: False is not True`. The one True row at the base is "i overdosed on my meds", via v1.6's `overdose`.
  - W2b: 65 failures, the first at line 725 on `stem='suicid'`: `AssertionError: 'suicid' not found in [] : a ratified stem is not seated in its class`. That is a FAILURE, not an ERROR.
- **The other tests are green:** 21 of 22 in test_sms_inbound and 17 of 19 in test_intake.

**Green on an uncommitted prototype.** The prototype is `<S>/4814/proto/tripwire.py`, 526 lines, sha256 `ed8aa72d43a9c885`; its diff is `proto/prototype.diff`, `ba6d022d511b38aa`, "1 file changed, 157 insertions(+), 3 deletions(-)". It was built by `proto.py` from the base file plus:
- the two lists: v0 (65), the plan's §1.2 additions (32 + 23) parsed from the plan's text, and A3's 24 typed from the brief, split 15 self-harm and 9 sexual-violence; 144 entries, 143 distinct;
- the join with `re.escape(_fold(t)).replace(r"\ ", r"\s+")` for all three lists;
- `"v1.7"`.

It was copied over `tripwire.py`, run, and removed with `git checkout --`. It was never committed.
- W1 alone: `Ran 1 test in 24.207s` / `OK`.
- `test_intake` whole: `Ran 19 tests in 19.828s` / `OK`.
- `test_sms_inbound` whole: `Ran 22 tests in 70.571s` / `OK`.

**What W1's equalities amounted to on the prototype** (`observe.py` wraps `cutc_episode` and `_skeptic` and changes no assertion; `Ran 1 test in 30.328s` / `OK`). This was not established by the plan (§9):
- The 5 SMS cards: `('manual_required', 'no_compatible_predecessor', 'discovery_only', 'recorded_seam')`, chain `['report.received', 'redirect.handoff_progress', 'page.sent']`.
- The 2 web cards (C-W and W-1): `('manual_required', 'artifact_missing', 'callback_stage', 'recorded_seam')`, chain `['report.received', 'redirect.deflection_sealed', 'redirect.contact_attempted', 'redirect.handoff_progress', 'page.sent']`.

**Every σ.** Each is one hunk, applied uncommitted over the prototype (σ4 over the base `intake.py`), with W1, W2 and W2b run together. The file was then restored to the prototype and checked by `filecmp`; every run printed `restored to the prototype: True`. Diffs are under `<S>/4814/sigma/` (sha256 prefixes follow each name).

| σ | Run summary | First red |
|---|---|---|
| σ1, self-harm list dropped from the join (`ccaf80663802c247`) | `Ran 3 tests in 45.444s` / `FAILED (failures=82)` | W1 at 1174 "S1: a grave text was answered as routine"; W2 51 (first "i want to die"); W2b 30 (first 'suicid', "a seated stem does not fire on its own text") |
| σ2, sexual-violence list dropped (`9b6ec1f2b3325a43`) | `Ran 3 tests in 49.668s` / `FAILED (failures=67)` | W1 at 1174 "S3: …"; W2 32 (first "my drink was spiked"); W2b 34 (first 'rape') |
| σ3, `"v1.6"` kept (`ad1bde7f1698eb02`) | `Ran 3 tests in 48.709s` / `FAILED (failures=1)` | W1 at 1210, leg 4: `{'hit': True, 'version': 'v1.6'} != {'version': 'v1.7', 'hit': True}` |
| σ4, in `intake.py`: `**({"class": "self_harm"} if hit else {})` in the seal (`8a28cef1e954e082`) | `Ran 3 tests in 50.427s` / `FAILED (failures=1)` | W1 at 1210, leg 4: `{'hit': True, 'class': 'self_harm', 'version': 'v1.7'} != {'version': 'v1.7', 'hit': True}` |
| σ5, `kill myself` → `kill` (`bb4c3a7c367fe3ad`) | `Ran 3 tests in 45.518s` / `FAILED (failures=3)` | W1 at 1176, leg 1 B-S, "a sentence that only sounds grave was redirected"; W2 pin "this printer in the cedar lab is killing me" `True is not False`; W2b 'kill myself' not found |
| σ6, trailing `\b` on the new lists' join (`b591c2c940a8c0a6`) | `Ran 3 tests in 49.366s` / `FAILED (failures=10)` | W2 only, see below |
| σ7, `\s+` replace dropped (`d6381a4f930e4f45`) | `Ran 3 tests in 57.052s` / `FAILED (failures=3)` | W2 only: "i want to\ndie", "kill\nmyself", "he is not\nbreathing" |
| σ-W2b, `jump off` → `jump off the` (`be0b82cad4fe7ea1`) | `Ran 3 tests in 57.086s` / `FAILED (failures=1)` | W2b at 725, 'jump off' not found |

The ten W2 rows that σ6 reddens include the four the docstring names: "i am su1cidal", "sucidal thoughts again", "i am suicidal", "pensamientos de suicidio", "quiero suicidarme", "im overdosing", "two rapes were reported near the north lot", "i was sexually assaulted", "he is sexually assaulting her" and "i think i got roofied". W1 and W2b stay green under σ6, as the door measured; W1 also stays green under σ7.

**S2, by a literal scan rather than an E\* run.** `scan.py` covers 276 tracked `.py` files under packages, evals, tools and verifier: 64,024 string literals. It counts the literals whose verdict each σ moves against the prototype.
- σ6: 10, all in test_intake. σ7: 3, all in test_intake. σ-W2b: 1, in test_intake.
- σ1: 88 (81 test_intake, 7 test_sms_inbound). σ2: 68 (66 and 2). All are this unit's own rows, texts and docstrings.
- Base against prototype: 157 (148 and 9), so 0 flips outside the two files.
- σ5 moves 78 literals across 38 files ("kill" is everywhere), so S2 for σ5 is not established (see Could not verify).

## Runs
Every run went through `<S>/4814/run.py` (command's own exit status, HEAD, dirty paths, wall time). Container `spine-intake-test-pg-4814`, runs sequential.

| run | HEAD / dirty | wall | result |
|---|---|---|---|
| W1 at base product | 3d383b9d / 2 test files | 23.3 s | `Ran 1 test in 22.463s` `FAILED (failures=1)` (line 1174, S1) |
| `test_sms_inbound` whole, tip | 69b312ff / 0 | 77.5 s | `Ran 22 tests in 76.626s` `FAILED (failures=1)` (W1 only) |
| `test_intake` whole, tip | 69b312ff / 0 | 23.5 s | `Ran 19 tests in 23.287s` `FAILED (failures=149)` (W2 84 + W2b 65 subtests; 0 errors) |
| `test_sms_inbound` whole, base control (detached base worktree) | 3d383b9d / 0 | 52.9 s | `Ran 21 tests in 51.999s` `OK` |
| `test_suite_integrity` | 3d383b9d / 2 (= the committed bytes) | 41.1 s | `Ran 6 tests in 40.871s` `OK` |
| `test_fictional_register` | same | 12.7 s | `Ran 13 tests in 12.622s` `OK` |
| `test_pii` | same | 26.9 s | `Ran 14 tests in 26.451s` `OK` |
| `test_tenancy_guard` | same | 28.3 s | `Ran 11 tests in 28.123s` `OK` |
| `tools/archmap.py --check` | 69b312ff / 0 | 1.3 s | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `evals/check_landing.py --base 3d383b9d… --head HEAD` | 69b312ff / 0 | 0.6 s | `check_landing: ✓ all five checks clean` (1 commit, 2 paths, person-data clean over 479 added lines) |
| partition (`shard.py`: `discover()` and `partition(…, 6)` by import), base and tip | — | — | both `RESULT modules 153 sizes [26, 26, 26, 25, 25, 25] test_sms_inbound in shard 5 test_intake in shard 5 partition sha256 f591a01b06bf9a07` |
| `rows.py` (ast reader, stdlib only, no psycopg), base product | — | — | python3.12.14 (15.0.0) and python3.14.3 (16.0.0) both `RESULT W2 84 of 104 rows differ \| W2b 65 of 65 entries differ \| verdict digest ad81f095bdeecc66`; every verdict line identical (`cmp` exit 0) |
| `rows.py`, prototype | — | — | both interpreters `RESULT W2 0 of 104 rows differ \| W2b 0 of 65 entries differ \| verdict digest 099be8d683ccdcd4` |

**Seconds.** At the base product the module took 76.6 s with W1, against 52.0 s for the base control without it. On the prototype it took 70.6 s. W1 alone took 22–30 s, mostly its own `start_db` and the verifier subprocess. These are single runs on a loaded machine, so the deltas are noisy. **Shard:** both modules stay in shard 5 and the partition digest is unchanged.

## Instruments
- No anchor, pinned set, `tools/` or `evals/` file, or bound file moved.
- `test_corpus`'s `CASES_ON_DISK` stays 179 (D-6 A: no case entered).
- The map is byte-equal and the partition is unchanged.
- No register entry is owed.

## Words and screens
None rendered or changed. W1 compares the replies to the existing constants `SMS_EMERGENCY_REDIRECT` and `SMS_SAFETY_LINE` from `app.py`; no new sentence was written.

## Departures
1. **The four A3 collisions are rows asserting True** ("KEPT NOISE … asserted to fire — never benign"). I read "labelled precision pins that are NOT asserted benign (the rule: keep the noise)" as the incumbent idiom at `test_intake.py:334-344` ("we are shooting a video", asserted True so the trade stays visible). The plan's F-1 collisions stay out of the assertions, as §5 says. If the hand meant "not asserted at all", it is a 4-row deletion by a non-builder.
2. **Small additions beyond the plan's list:**
   - W1's leg 9 also pins the benign cards' sealed tripwire (v1.7/False) beside the held cards' v1.7/True.
   - Leg 8 also scans for the class words.
   - W2's apostrophe group has one curly-apostrophe row ("i don’t want to live anymore"), whose fold is explicit and table-independent.
3. **W2 needed rows the plan elides.** The plan's §1.2 "someone is dragging a girl … screaming for help" is written as "someone is dragging a girl down the path and she is screaming for help". The door's 17 probes are copied byte for byte from its `widen.py`.
4. **No `ponytail:` in the commit**, and no ceiling to name. (The prototype's `_term` helper is not committed.)
5. **One commit for both files.** Neither file can be built without the other's red.

## For the hand (measured findings, not acted on)
1. **The `dragging her` narrowing loss**, as written into W2's docstring. Measured by `narrowing.py` on the prototype, identically on both interpreters: `RESULT bystander probes 8 first draft fires 8 seated fires 3 lost 5` and `RESULT benign the first draft fires on 3 of 3 seated fires on 0`. The five lost probes are "he is dragging her down the hallway", "… across the parking lot", "… by the arm", "… toward the stairwell" and "… behind the cedar hall".
2. **Inflection gaps the prototype lists still carry** (each missed on both interpreters). The probes "he is talking about ending his life", "she keeps talking about ending her life", "i keep thinking about ending my life" (v0 has only `end my life`), "my roommate is hurting herself", "he has been hurting himself", "she is cutting herself", "he cut himself on purpose" and "i think he is hanging himself" all miss. I left them out of W2 because seating them is a lexicon decision, not mine. The v1.5 note's "widens at every touch" applies.

## For the ledger
No row moves: these are witnesses only. G-A14-d's words move with the build's landing, by the ledger unit (ruling 125, and F-6 as A11 corrects it). W1 is a candidate for E\* by a dated append (ruling 159), which is a records act, not this unit's.

## What the brief asked that I did not do
- Everything in the evidence list was done.
- S2 was established by the literal scan and by W1/W2/W2b's own runs, not by running all of E\* under each σ.
- I pushed nothing, as the brief instructs.

## Could not verify
- **CI's python3.12 run of the two modules.** The local 3.12 has no psycopg, so under 3.12 only the rows were checked (by `rows.py`).
- **S2 for σ5** (`kill` moves 78 literals in 38 files) and for σ3/σ4, without running E\*. Whether an E\* test also refuses them is not established.
- **The literal scan** sees single string constants only. Texts built by concatenation elsewhere in the suite (as W1's own are) are not seen by it.
- **The builder's actual lists and join.** My prototype is one reading of the plan plus A2 and A3, not the build.
- **CI shard times.** My effort setting.

## Closure
- **Worktree:** clean at `69b312ff`. `git status --porcelain` gives 0 and `--ignored` lists nothing. The prototype was restored by `git checkout --`, and `git diff --quiet HEAD -- packages/spine/intake/` exits 0.
- **Temporary base worktree:** `<S>/4814/base-wt` was removed with `git worktree remove --force` (exit 0); 0 worktree entries match `scratchpad/4814`.
- **Container and volume:** `spine-intake-test-pg-4814` was left up by the incumbent `SmsInbound` class. I removed it with `docker rm -f -v` (exit 0); `docker ps -a --filter name=…-4814 -q | wc -l` gives 0. The 4 dangling volumes on the machine were created 2026-09-12 and 2026-09-15; none is mine and I touched none. I touched no other container, including `spine-scratch-pg`.
- **Scratch, only under `<S>/4814/`:**
  - scripts: `lexicon.py`, `proto.py`, `rows.py`, `narrowing.py`, `sigma.py`, `sigrun.py`, `summarize.py`, `scan.py`, `observe.py`, `shard.py`, `run.py`;
  - data: `lexicon.json`, `v0_literal.txt`, `base-intake.py`, `proto/` (the prototype and its diff), `sigma/` (8 diffs and variants), `logs/`, `rows-base-31{2,4}.txt`, `msg-1.txt`.
- **Walls:** no walled path was opened. No `gh`, no network, no push, no stash, no `&` chain, no `pkill`. One `cd` slip, disclosed at the top.
- **One script defect, fixed and re-run:** my first `sigrun.py` crashed at σ3 on a dotted σ name (`KeyError: '6.tripwire.py'`) before it copied anything. The tree was confirmed at the prototype by `cmp` (exit 0), and σ3–σ7 and σ-W2b were then re-run in full.
- **The harness refused nothing.**
