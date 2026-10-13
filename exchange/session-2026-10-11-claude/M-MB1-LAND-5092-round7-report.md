*Saved verbatim by the orchestrating hand from maker 5092's SubagentHandback message covering its rounds 17 and 18 (Part A restates R-1 cure7, saved separately as M-R1-CURE6-… and M-R1-CURE7-5092-report.md; Part B is MB-1 LAND round 7: door 5126's round-1 refusal named by its headings in the message, the banner and the entry, its round-1 report carried as a fixed REFUSED row, the lesser-findings paragraph, 'its B1'/'its B2' labelled; the carry 12, staged 43, residue 45; four pins moved, window abda52f6…; the dry run on the stand-in green, 15 controls incl. the count control; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:11 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's reading of the maker's 'For you': ruling 237's selected-option clause, recorded on main in the rulings file, is quotable as class 1 is — ruling 241 withholds spans of his continuation command, not the operative clauses of recorded rulings. Door 5126's round 3 reads next.*

# Maker 5092: R-1 cure7 (round 17) and MB-1 LAND round 7 (round 18)

Both are ready for their doors. R-1 cure7 goes to door 5026's round 7; MB-1 LAND round 7 goes to door 5126's round 3.

- **R-1 cure7:** the dry run on clone6 (GitHub main) passed and all nine controls refused. It cures door 5026's round-6 refusal and carries your third-refusal addendum.
- **MB-1 LAND round 7:** the dry run on the stand-in passed and all fifteen controls refused. It names door 5126's round-1 refusal and carries that report as a fixed record.
- **One judgment for you on R-1:** your addendum told me to quote ruling 237's clause, and I did. It is an option text he selected, and ruling 241's competing reading would withhold such texts (see "For you" in Part A).

I did both rounds before handing back, because round 18 arrived during round 17. Clock read from `date` (IST): 04:00:16 to 04:09:19, 2026-10-14.

**Not done:** nothing pushed, no fetch, no `gh` writes, nothing written in H, no module run, no `cd` in a chain, no shell variable named `path`. clone6 was never written: porcelain 11, origin GitHub, 0 `pushurl`, 0 `url.*` rules.

---

# Part A: R-1 cure7 (on door 5026's round 6)

The new files sit beside cure6's in `<S>/r1-5/`. cure6's files and cure6b's window are untouched: banner `a90c7d8e…`, entry `4f2cfe3e…`, message `cd2c70d4…`, window cure6 `3cac749b…`, window cure6b `5f1f4b28…`, table `da5cfaee…`.

| file | lines | bytes | sha256 |
|---|---|---|---|
| `banner-r1-5.cure7.txt` | 1 | 4359 | `08c2803c67b11a6ea6e69d6bc8d157c2a5f1cd590a007784fd3630cb8f961269` |
| `log-entry-landing-r1-5.cure7.txt` | 6 | 5972 | `3fb78b1fc11abddf42f83628cc488e0b3c2162e331e75007766ab7ee926c1614` |
| `land-msg-r1-5.cure7.txt` (one `__BASE_SHA__`, one `__RULINGS_SHA__`) | 34 | 21529 | `0a907b80979dec92c7ae73e93b5b64e3014191b724b5e7dff2c694ffcd2960a9` |
| `free-tree-window-r1-5.cure7.sh` | 101 | 14440 | `837bf0837bfb5885c2faf6cd86aff0b238269d93b6e496566dac1dd674a47bd8` |
| `SENTENCE-RECORD-TABLE-r1-5.cure7.tsv` (88 rows) | 90 | 36581 | `1e42ebc7bd6d176c…` |
| `CUT-DIFF-cure7-vs-cure6b.txt` (5 sections, each diff exit 1) | 162 | 89302 | `34efde751e8cf4d1…` |

**The table:** 3 rows rewritten (M30k, M16c, M34b) and 3 added (B9c, B10c, L4e). The cure6 table's key had a guessed clock, "03:4x". The cure7 table now gives that table's file time, 03:41:07; that is door 5026's round-5b A6, applied.

## Every changed sentence, with its source

**The sources, pasted:**
- **Door 5026's round 6, B1.** `grep -n '^\*\*B1\.' DOOR-R1-fresh-r6-5026.md` gives `131:**B1. Message line 24 asserts the contents of a landing that has not run.** The clause is: …`
- **Ruling 237.** `git -C H show "89416c7b7:exchange/RULINGS_2026-10-11.md" | sed -n 13p` contains "… After two refusals the hand re-freezes every state sentence from one record and a different door reviews; a sign lands it; a third refusal pages you. …". The clause quoted is “a third refusal pages you”.
- **The hand's 2026-10-13 rule.** `STATE-2026-10-11.md:1254` in H (main's copy is 427 lines): "…**a third refusal HOLDS the landing and pages him with every 5095 report, whatever the cause.**". The texts paraphrase this and do not quote it.
- **Batch item 13.** It sits at `STATE-2026-10-11.md:1826` in H, not 1862: "- *(04:01 IST) **Added to his next batch — item 13, R-1's third refusal by the fresh door, a page under ruling 237.** …".
- **The closeout's line 129:** "Requested successor: **Claude Code, intended Ultra Code; Claude Fable 5.1 accountable orchestrator at the highest supported reasoning setting; …**".
- **The two refusals of #330:** CI `:72` `### B1 (BLOCKING): a door's refusal is retold, not copied`, and door 5125 `:163` (copied whole in item 2 below).
- **The boundary measurements** (by length only):
  - the release record's `:30` label is 75 characters, and its `:41` `scope_binding` shares a run of 48 of them;
  - the Q92 R2 packet's `:16` `sha256` value is 64 characters, all of which appear in its `question_text` (all hex).

**1. Banner, A2.**
- Before: `and the first, door 5026, refused once, and the hand paged the founder`
- After: `…refused in its round 1, and the hand paged the founder`

**2. Banner, A3.** Inserted after `…landed on main first under his ruling 275 at its line 49).`:
> The previous cut's bytes (cure5c) went through the gate as pull request #330, which two records doors refused on one retold sentence: the CI door `libration-door`, under the heading "B1 (BLOCKING): a door's refusal is retold, not copied", and door 5125, under the heading “B1. The banner and the log entry retell door 5026's round-2 refusal in the hand's words, and in the same texts keep the class-1 claim that refusal faulted, without the condition (§4.7(3), §3.5, §8 "a refusal described in my words instead of that door's").”; the hand closed #330 unmerged at 03:34 IST on 2026-10-14, and this cut copies door 5026's round-2 heading above.

**3. Entry, A2.**
- Before: `…refused them once;`
- After: `…first refused them in its round 1;`

**4. Entry, A3.** The same sentence as item 2, inserted after `…stay local too.`

**5. Message line 22, A1.**
- Before: `…carries any of these.`
- After: `…carries any of these whole; at the boundary, the release record's line 41 (scope_binding) carries a 48-character run of the 75-character Q92 R2 selected label, and the Q92 R2 packet's line 16 (sha256) shares with its question text only that 64-character sha.`

**6. Message line 24: B1, the addendum, A4 and A5.**
- Before: `At the merge, ruling 27's two checkers … are door 5026, … and the records door at the pull request; door 5026's round-5 reports through its r5c, door 5125's report and the CI door's refusal of #330 are carried by the next records landing.`
- After:
  > Door 5026's round 6 (exchange/session-2026-10-11-claude/DOOR-R1-fresh-r6-5026.md, a file not on main) refused the cure6 texts on one clause's mood, in its own heading: “B1. Message line 24 asserts the contents of a landing that has not run.”, its third refusal of R-1, after its rounds 1 and 2. Ruling 237 (exchange/RULINGS_2026-10-11.md:13) says “a third refusal pages you”, and the hand's own rule of 2026-10-13 (exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1254, a line main's copy of that file predates) holds the landing and pages him on a third refusal, whatever the cause; ruling 259's class 1 puts a refusal confined to a landing text, after the fresh door signed the cut, in §4.8b's loop, and door 5026 signed this cut in its rounds 3 to 5c. The hand paged the founder with this third refusal (its batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, a line main's copy of that file predates) and continued the loop under ruling 259's class 1 on ruling 272's road, curing the clause here for the same door's round 7: the authority is disclosed here as it was after item 35, which he endorsed with ruling 272, and he may reverse it. Of round 4's advisories, A1 is applied (line 22's "The hand put its reading"), A2 became moot when the MB-1 anchor was dropped, A3 is answered by naming rounds 4 to 5c here, and A4, the window's sha checked before the run and the freeze's date, is the hand's; of round 5's, A1 was answered by the cure5b and cure5c windows, which re-pinned the rulings file to the bytes RULINGS-1 landed, A2 and A3 are answered in lines 22 and 24, and A4 is the hand's; of round 5b's, A1 and A2 are round 5's A2 and A3, A3 was applied in cure5c's usage line, A4 is held by the window's rulings guard, A5 is the hand's, since only the window's sha binds its bytes, and A6, a clock by estimate in the package's table, is cured in this cut's table; of round 5c's, A1 and A2 are round 5's A2 and A3, and A3 and A4 are the hand's, checked before the run; of round 6's, A1 to A5 and A7 are applied in this cut, and A6, whether publishing decides his open question, is the founder's. At the merge, ruling 27's two checkers that built none of it (exchange/STANDING_AUTHORITY.md:58-61) must be door 5026, whose reports stay local, and the records door at the pull request; door 5026's reports from round 5 on, door 5125's report and the CI door's refusal of #330 are to be carried by the next records landing.
- **One wording of mine:** "from round 5 on" replaces "round-5 reports through its r5c", so that rounds 6 and 7 are included.

**7. Message line 26, A7.** Appended after `…was the previous session's.`: ` The commit's co-author is the landing hand, Claude Fable 5.1, the orchestrator the closeout requests at its line 129, which runs the window and the gate.`

## The window (cure6b → cure7)
- **The diff:** `5c5 34c34 42c42 44,46c44,46 62c62 77c77 82c82`. That is the usage line, the file names `cure6` → `cure7`, and the three pins:
  - banner `08c2803c…1269`;
  - entry `3fb78b1f…1614`;
  - message `0a907b80…60a9`.
- **The self-check (EXPECT)** was recomputed against the third cut's window and is unchanged (`2,3c2,6 6c9 8,14c11,31 16,22c33,36 24,32c38,48 34,48c50,74 50,51c76,77 54c80,92 56,73c94 75,80c96,101`).
- **`bash -n`:** exit 0.

## Runs
**Dry run** (04:02:44, load 4.10; real `gh` read 0 open PRs). Command: `DRY_RUN=1 EXPECT_BASE=89416c7b7 RULINGS_SHA=89416c7b7 LANDMSG=<dryrun-cure7/…filled-89416c7b7.txt> bash free-tree-window-r1-5.cure7.sh <S>/r1-5/clone6`, run as the file. Window exit 0:
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 60 banner lines + 1 blank (+61 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
```

**The nine controls** (04:03:06; inputs made from the cure7 message; each exit 1):

| # | control | refusal |
|---|---|---|
| P1 | placeholder left | `REFUSE: placeholder left` |
| P2 | tampered word | `REFUSE: the message differs from the pinned bytes beyond its two filled shas` |
| P3 | `EXPECT_BASE=659efeedd` | `REFUSE: HEAD 89416c7b7 != 659efeedd` |
| P4 | `d6962e99…` planted in line 59, piped | `REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (…)` |
| P5 | `b3483eb5…` planted the same way | the same refusal |
| P6 | one line added, run as a file | `REFUSE: this window differs from the third cut's beyond the named hunks (…)` |
| O1 | a `pushurl` mirror | `REFUSE: a configured push URL of origin is not the GitHub remote: …` |
| O2 | a `pushInsteadOf` rule | `REFUSE: a pushInsteadOf rule would send the gate's push elsewhere` |
| O3 | a local-path origin | `REFUSE: origin's configured URL is not exactly one GitHub remote: …/clone6` |

Afterwards: `ctl deleted`; clone6 porcelain 11, `fix_plan`/log diff 0, origin GitHub, 0 `pushurl`, 0 `url.*` rules.

**Message and text checks:**
- **`check_landing.py --message`:** exit 0.
- **`interpret-trailers --parse`:** exit 0. Landing-Basis, Claude-Session (the session URL) and Co-Authored-By. The last blank line is 31 of 34.
- **The guard:** banner and entry raw `[]` and net `[]`; message raw `['email']` (the trailer only), net `[]`.
- **The wrap at 78:** 60 lines plus a blank, longest 78. The only digit-led line is the admitted "> 35, re-asked …". No other line opens with a digit, list marker, heading, quote or fence.
- **Quotes:** every curly span is verbatim in its source. That includes the new r6 heading, ruling 237's clause, the CI and 5125 headings and class 1. The not-found straight-quoted spans are cure5's freeze phrases and command placeholders, unchanged.

## For you
- **Ruling 241.** “a third refusal pages you” is from ruling 237's selected option. The message already quotes class 1, which is the same kind of span. Both are operative to this landing's road, so I read them as inside ruling 241's operative-clause allowance. Your addendum asked for the quote, and I followed it; the reading is yours to confirm.
- **The hand's rule at `:1254`** was written for HARDENER-1's loop, with 5095's reports. The message calls it "the hand's own rule of 2026-10-13", as your addendum and item 13 do.

---

# Part B: MB-1 LAND round 7 (on door 5126's round 2)

Round 6's files are kept as `*.r6.*`, and `pin_5092.py` as `pin_5092.r6.py`. The branch stays at `db89321a7`.

| file | lines | bytes | sha16 |
|---|---|---|---|
| `banner-mb1.txt` | 1 | 5949 | `643595ede688737f` |
| `land-msg-mb1.txt` | 35 | 14918 | `1280632cb90c39da` |
| `log-entry-landing-mb1.txt` | 6 | 3028 | `db5ad9e1625c8bbc` |
| `README-doors-mb1.md` | 30 | 4895 | `cdd3f8a26b83ca91` |
| `README-makers-mb1.md` (unchanged) | 23 | — | `4c66908cd4581de3` |
| `free-tree-window-mb1.sh` (full sha `abda52f6624da2b9602f753310e5da645684fd30a2be5bf6c2d51240c78d0336`) | 342 | — | `abda52f6624da2b9` |
| `SENTENCE-RECORD-TABLE-mb1.tsv` (42 rows: 4 rewritten, 4 added) | 43 | — | — |

`SUMS-mb1.txt` was rewritten with 22 entries.

## Every changed sentence (19 replacements, `build_r7.py`), with its source
**The sources, pasted:**
- `grep -n '^\*\*B[12]\.' DOOR-MB1-banner-5126.md` gives:
  - `183:**B1. The log entry commits a sentence about the message that the message does not make true.** …`
  - `185:**B2. Two texts say the banner door reads, before the window, the merge on this landing's base, which cannot exist before the window.** …`
- The report's sha256 is `94c8b05d064a0c2f374aa5c3644a553b3a03a2b292006877977f771df801ea7a`. Its last line is `REFUSED`. The guard gives raw `[]` and net `[]`, with 0 at-signs and 0 account-name strings. It is committed in H at `71309104c`.
- The reasons for the advisories left come from the hand's decision line in each saved report's header:
  - round 1: A6 outside ruling 241's withholding; A7 noted; A9 handled by the appeals' round 15; A10 noted;
  - round 2: A2 left for consistency; A4 the hand's; A5 noted.

**The message:**
1. **Line 7.** `carries eleven files under evidence/, named below: 42 paths are staged, 32 added and 10 modified.` → `carries twelve files …: 43 paths are staged, 33 added and 10 modified.`
2. **Line 11.** `nine records and two READMEs:` → `ten records and two READMEs:`
3. **Line 11.** `evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5126.md, ` is added to the list, after 5113's.
4. **Line 11.** `Six are byte-equal (cmp exit 0)` → `Seven are byte-equal (cmp exit 0)`
5. **Line 11.** `Door 5088's round 1 and door 5113's report are refusals, carried as history.` → `Door 5088's round 1, door 5113's report and the banner door's round 1 are refusals, carried as history.`
6. **New list item (line 19).** `- Banner door 5126, round 1, on this package as its round 5 left it (evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5126.md): blocking B1 “B1. The log entry commits a sentence about the message that the message does not make true.” and B2 “B2. Two texts say the banner door reads, before the window, the merge on this landing's base, which cannot exist before the window.”; REFUSED. Its round 2 (exchange/session-2026-10-11-claude/DOOR-MB1-banner-r2-5126.md, a file not on main) read the cure and signed it SAFE.`
7. **New paragraph (line 23, A1's lesser-findings line).**
   > The banner door's own findings: its round 1's B1 is answered by giving rulings 64, 89, 123 and 235 their lines here, and its B2 in its own wording below. Of its round-1 advisories, A1 to A5 and A8 are applied in this package; A6 (door 5113's carried report cites two maker reports this landing does not carry and quotes rule 36's text, which is canon on main) the hand reads as outside ruling 241's withholding; A7 (two relayed maker figures, in no landing text) is noted; A9 (the appeals' register case) is handled by the appeals' round 15; and A10 (the walled files a scratchpad stand-in checked out) is noted, since every landing clone carries them by construction and none is opened or landed. Of its round-2 advisories, A1 and A3 are applied; A2 ("put to the founder" read as ahead of its source) is left as named, for consistency with the other units' signed texts; A4 restates round 1's A6, A7, A9 and A10; and A5 (the landing order) is noted, since STAGING-1's banner must sit directly under the Now anchor.

**The banner:**

8. **A3.** `refused round 1 under the headings "Ruling 123 /` → `refused round 1 under its B1 heading "Ruling 123 /`. "its B2" before the second heading was already there from round 6.
9. `nine records, six byte for byte and three as labelled copies` → `ten records, seven byte for byte and three as labelled copies`
10. `door 5113's refusal and this package's banner door's report among them,` → `…banner door's two reports among them,`
11. **A1.**
    - Before: `THE BANNER DOOR. A fresh banner door read this package before the window; its report is `__BANNER_DOOR__`.`
    - After: `THE BANNER DOOR. Door 5126 refused this package's round-five texts on two sentences, under the headings “B1. …” and “B2. …” (verbatim as in item 6), and read the cure in its round two; four of its round-one advisories, on door 5113's carried citations, two maker figures, the appeals' register case and the stand-in's checkout, are left to the hand, for the reasons the landing message gives. Its report on the bytes that land is `__BANNER_DOOR__`.`
    - The round numbers are spelled out as words, and the fill stays last.

**The entry:**

12. `three of the nine as labelled copies` → `three of the ten as labelled copies`
13. `…banner door's report among them` → `…banner door's reports among them`
14. Appended after `…in RULINGS-1.`: ` Banner door 5126 refused this package's round-5 texts under the headings “B1. …” and “B2. …” and read the cure in its round 2; four of its round-1 advisories are left to the hand, as the landing message says.`

**The doors README:**

15. `Five door reports on MB-1, the receipt's door, and the report of this package's banner door.` → `…and two reports of this package's banner door, door 5126: its round-1 refusal and the report the window copies at run time.`
16. `- Five files are byte-equal` → `- Six files are byte-equal`
17. New row: `| `DOOR-MB1-banner-5126.md` | banner door 5126, round 1 | this package as its round 5 left it | REFUSED | `94c8b05d064a0c2f` |`
18. `- **Two refusals are carried as history.**` → `- **Three refusals are carried as history.**`
19. Appended there: ` Door 5126 refused this package's round-5 texts on two sentences and read the cure in its round 2; the landing message names the advisories it left and why.`

A2 is left as named, by your decision.

## The window diff (round 6 → round 7, `WINDOW-DIFF-r7-vs-r6.txt`)
`7c7 40,43c40,43 58a59 78c79 247c248 250c251 252c253 286c287 335c336`:
- **The header:** "nine records" → "ten records".
- **Four text pins:** banner `643595ed…`, entry `db5ad9e1…`, message `1280632c…`, doors README `cdd3f8a2…`. The makers README is unchanged.
- **New `CARRY_FIXED` row:** `94c8b05d064a0c2f374aa5c3644a553b3a03a2b292006877977f771df801ea7a H $X/DOOR-MB1-banner-5126.md $ED REFUSED`. `pin_5092.py` fills it as `__SHA_5126R1__`.
- **The collision list** gains `DOOR-MB1-banner-5126.md`.
- **The counts:** `len(evidence) != 12` ("not 12 (ten records and two READMEs)"); "the 12 carried"; split `(33, 10, 43)`; the staged print "12 carried (33 added, 10 modified)"; residue "(the 43 staged + fix_plan + log)".

`bash -n` exits 0.

## Runs
**Dry run on the stand-in** (04:07:38; real `gh` read 0 open PRs, so no set-aside copy). Command: `DRY_RUN=1 SKIP_LEDGER=1 EXPECT_BASE=bea2abefc LANDMSG=<filled/land-msg-mb1.r7.stand-bea2abefc.txt> BANNER_DOOR=…/floors/DOOR-AC10-banner-r2-5120.md`. Window exit 0, with:
- `carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5126.md  94c8b05d064a0c2f  pii []  ends REFUSED`, among 12 `carried:` lines;
- `staged: 43 paths = 30 branch-side + the ledger + 12 carried (33 added, 10 modified)`;
- the banner at 83 lines plus 1 blank, longest 78; `fix_plan: +84 -0   log: +6 -0`; `residue: 45 lines (the 43 staged + fix_plan + log), as expected`;
- `inserted bytes: … log entry sha256 db5ad9e1625c8bbc`, which equals `PIN_LOGENTRY`;
- every other line is the same as round 6.

The stand-in's porcelain was 0 afterwards.

**The fifteen controls** (04:08:08, `controls_r7.sh`; each exit 1):

| # | control | refusal |
|---|---|---|
| 1 | wrong sha | `HEAD bea2abefc != 1b983a141` |
| 2 | a base without STAGING-1 | `main's last migration is not 0131` |
| 3 | a `## 32a` on the base | `main's register already holds MB-1's lines or a `## 32a` heading` |
| 4 | a tampered labelled copy | `carry/makers/INV-MB1-STATUS-5073.redacted.md is not the pinned bytes` |
| 5 | a `pushurl` mirror | `a configured push URL …` |
| 6 | a `pushInsteadOf` rule | `a pushInsteadOf rule …` |
| 7 | `ANCHOR` given | `this window takes no ANCHOR input …` |
| 8 | `SKIP_LEDGER` without `DRY_RUN` | `SKIP_LEDGER is admitted only with DRY_RUN` |
| 9 | a banner report ending REFUSED | `… does not end SAFE` |
| 10 | a real run with an `insteadOf` origin | `origin's fetch URL is not the GitHub remote …` |
| 11 | message one word off | `the message differs from the pinned bytes beyond its two fills` |
| 12 | an example.edu origin | `origin's configured URL is not exactly one GitHub remote` |
| 13 | the base's ledger moved | `main's capability ledger is not the one MB-1's rows were drafted on` |
| 14 | the A5 trailer-address report | `the person-data guard returns ['email'] for …/DOOR-AC10-b-r7-5075.md on its raw text` |
| 15 | **the count:** a copy of the window with one `CARRY_FIXED` row added (door 5126 round 2, sha `8290b845…`, ends SAFE), run as a file | `REFUSE: the carried files are 13, not 12 (ten records and two READMEs): …` |

Afterwards the stand-in's porcelain was 0 at `bea2abefc`, and `ctl` was deleted.

**Message and text checks:**
- **`check_landing.py --message`:** exit 0.
- **`interpret-trailers --parse`:** exit 0, the same three trailers. The last blank line is 32 of 35.
- **The guard:** banner, entry and doors README raw `[]` and net `[]`; message raw `['email']` (the trailer), net `[]`; 0 at-signs in the banner and entry. The new carried row, `DOOR-MB1-banner-5126.md`, is raw `[]` and net `[]`.
- **Line openings:** no message, entry or README line opens with a digit.
- **The wrap,** for basenames of 5 to 42 characters (`wrapcheck_r7.py`): 82 or 83 lines, longest 78, and no line opens with a digit, list marker, heading, quote mark, fence, table bar or setext rule. Every fill was clean.
- **Quotes:** `quotes_r7.py`, with door 5126's two reports added as sources, gives 0 NOT FOUND.

**Revert:**
- R-1: `rm <S>/r1-5/*cure7* <S>/r1-5/CUT-DIFF-cure7-vs-cure6b.txt; rm -rf <S>/r1-5/dryrun-cure7 <S>/r1-5/cure7work`.
- MB-1: copy each `*.r6.*` back over its live name, and `pin_5092.r6.py` over `pin_5092.py`.

**Branch pushed:** none.
