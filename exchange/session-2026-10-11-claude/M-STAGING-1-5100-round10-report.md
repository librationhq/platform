*Saved verbatim by the orchestrating hand from maker 5100's round-10 SubagentHandback message (STAGING-1's package: records door 5135's B1 cured and A1–A8 taken after PR #333 was closed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:47 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Not carried by the round-10 cut (it is saved after it).*

MAKER 5100, STAGING-1, maker round 10: the cure of records door 5135's refusal of PR #333. I cured B1, took A1–A8, and left A9 and A10 named in the texts as left; A11 needed no text change. Every brief item (1–16) is done except one, the real run, which the brief excluded (below).

The changes are in the package only. Nothing was pushed or fetched, no `gh` call was made, no module or container was run, nothing was written in H or W, <L>/clone and <L>/realrun were not touched, and there was no `cd` in a chain. Branch sha pushed: none; claude/staging1-5100 stays at fcffe81928e499c6b5470d91c9d5baca1af05ab2.

## STATE

**Clock** (local system clock, `date`): opened 2026-10-14 11:25:41 IST, closed 11:41:10 IST.

**H.**
- At open: 3c9d0680a, porcelain 0.
- At close: e5c77353c, porcelain 0.
- The hand's three commits in between (b376ede49, 696b9eded, e5c77353c) touch RULINGS_2026-10-14.md, the cost ledger, a 5105 report, a J6 door report, and STATE-2026-10-11.md (+2 −0).
- After them I re-checked:
  - all 12 pinned fixed rows still match their shas ("ok" ×12);
  - STATE :1332 still opens FOLD-ROLE-1 (`grep -c` → 1).

**The reports I measured:**

| report | sha16 | lines | last line |
|---|---|---|---|
| DOOR-STAGING1-records-5135.md | 5462ba75e69ae96d | 258 | REFUSED |
| DOOR-STAGING1-banner-5121.md | d0079647565fd567 | 367 | REFUSED |
| DOOR-STAGING1-banner-r2-5121.md | b3b78e5529862e17 | 243 | SAFE |
| DOOR-STAGING1-banner-r3-5121.md | f7453db093467a6e | 253 | SAFE |
| DOOR-CI-333-libration-door.md | 722d9153852bf5b0 | 236 | RECORDS SAFE |

**What I wrote, and where:**
- Round 9's package is kept byte for byte at <L>/round9/ (04b029f8, 6f609f8b, 55dfeac3, b28ef226, 36745fab, d7db3321, cb57453e).
- The edited package files are in <L>, plus the new <L>/descriptors_5100.py.
- Before → after records: <L>/r10-{msg,entry,banner,readme-doors,readme-makers,window}-edits.txt, and <L>/r10-window.diff.
- Captures are in <L>/dryrun/.
- Scratch (not package):
  - <S>/5100/quotes_5100.py and <S>/5100/r10_msg.py;
  - <S>/5100/window-standinH.sh and <S>/5100/standin-H/ (see "Dry runs").
- probe-b had my own stale pii bytecode cache from round 8 (02:20); I removed it. probe-a and probe-b porcelain (with ignored files) are 0. There are no dry.* directories and no containers.

## Changes, before → after (the line in 5135's report in brackets)

### B1 [5135 :191] — the banner

**THE WITNESS.**
- Before: "…for both roles; door 5102's door-round-one sabotage, the whole-row comparison narrowed by one column, stayed green under the first witness, its B1; the cured witness turns it red, with the same narrowing for every other column and a case-folded comparison."
- After: "…for both roles; the sabotages of maker rounds one, three and four each turn a witness red, among them the whole-row comparison narrowed by each column in turn and a case-folded comparison."
- Nothing in it is attributed to a door now. That is the message's line-19 account.

**THE DOORS.**
- Before: "…read every door round; door 5102 refused door round one on its B1, which the witness's cure answered, and each door signed every later door round: …"
- After: "…read every door round. Door 5102, door round one, REFUSED: "**B1. The witness for the one admitted write does not measure its claim: a sabotage that narrows the whole-row comparison stays green in every witness.**" Each door signed every later door round: …"
- The quoted text is DOOR-STAGING1-b-5102.md:162's heading, verbatim, with only the verdict word and the round beside it.

**Item 1's sweep: every sentence in the five texts that names a door's refusal beside a door's name** (headings masked; the source is the heading's own line):

| text | refusal named | heading copied |
|---|---|---|
| message :36 | door 5102, door round 1 | b-5102:162 |
| message :42 | banner door 5121, door round 1 | its B1 :269 and B2 :280 |
| message :44 | records door 5135 | its B1 :191 |
| banner, THE DOORS | the same three | the same lines |
| entry :6 | 5102, door round 1 | b-5102:162 |
| entry :6 | 5121, its door round 1 | B1 :269 and B2 :280 |
| entry :6 | records door 5135 | its B1 :191 |
| doors README :33 | 5102, door round 1 | b-5102:162 |
| doors README :34 | 5121, door round 1 | B1 :269 and B2 :280 |
| doors README :34 | 5135 | its B1 :191 |

- Until this round the entry had verdict-only sentences ("5102 refused door round 1"). I made them carry the verbatim headings too.
- Left as they are:
  - the doors README table's "last line" cells at :21 and :24 read REFUSED, the file's own last line, with no heading on the row; the headings are at :33–34 of the same README;
  - message :10, :19 and :64, banner and entry "refuses/refusals" are trigger or test language, not doors.
- The quotes check (<S>/5100/quotes_5100.py, captured as dryrun/quotes-r10.txt) gives "0 quotation(s) not found verbatim", exit 0, 33 FOUND. Every quotation ≥ 12 characters and every bold heading quoted in the five texts was found verbatim in its source: the H reports, 0131, the witness, test_migrations and the register at fcffe8192, and the 10-11 and 10-13 rulings files.

### A1 [:195] — banner door 5121's rounds 1 and 2 carried and named

- **Fixed rows.** DOOR-STAGING1-banner-5121.md (d0079647, REFUSED) and -r2-5121.md (b3b78e55, SAFE) are fixed rows under evidence/doors.
- **The round-1 refusal is named by path and both headings verbatim** in:
  - message :42: "- banner door 5121, door round 1, on the round-7 cut: DOOR-STAGING1-banner-5121.md, REFUSED, its B1 "**B1. The message says FOLD-ROLE-1's file is "a file not on main", and it is on main.**" and its B2 "**B2. The log entry says ruling 262 commits the closure of all four open ceilings, but its three closures reach only two of them.**";";
  - the banner: "Banner door 5121, door round one, REFUSED, `evidence/doors/staging-1-2026-10-13/DOOR-STAGING1-banner-5121.md`: "**B1…**" and "**B2…**" Its door rounds two and three ended SAFE.";
  - doors README :34.
- **README rows for door rounds 1, 2 and 3** (:21–23):
  - "| `DOOR-STAGING1-banner-5121.md` | banner door 5121, door round 1 | the landing package, as maker 5100's round 7 left it | REFUSED | `d0079647565fd567` |"
  - the same shape for r2 (round 8, SAFE, `b3b78e5529862e17`) and r3 (round 9, SAFE, `f7453db093467a6e`).

### Item 3 — round 3 becomes a fixed row; the fresh door is the input

**Window.** In place of the two hard-coded `case` lists:
```
[[ "$BD" =~ ^DOOR-STAGING1-banner(-r[0-9]+)?-[0-9]{4}\.md$ ]] || { echo "REFUSE: BANNER_DOOR is not a STAGING-1 banner-door report by name: $BD"; exit 1; }
FIXED_NAMES="$(while read -r sha src dir; do basename "$src"; done <<< "$CARRY_FIXED"; echo README.md)"
! grep -q -x -F "$BD" <<< "$FIXED_NAMES" || { echo "REFUSE: $BD is a fixed carried row, never the signing door's report"; exit 1; }
! grep -q -x -F "$R7" <<< "$FIXED_NAMES" || { echo "REFUSE: $R7 would overwrite a carried file"; exit 1; }
```

**The phrase "the fresh door ruling 237 calls for after door 5121's round 1 and records door 5135"** appears in:
- message :45;
- the banner;
- the entry;
- the doors README signing row :26.

**Ruling 237 is cited:**
- message :30: "- ruling 237, how a §4.8b banner hold is cleared: by a fresh door, never the refusing one, over re-frozen texts (exchange/RULINGS_2026-10-11.md:13);". That is the hand's reading paraphrased, with none of his words quoted.
- The window's CITES gains `("exchange/RULINGS_2026-10-11.md", 13, "**Ruling 237 — ")`. On main at 659efeedd, :13 opens "**Ruling 237 — how a §4.8b banner hold is cleared.**".
- The subject line is unchanged; it already omits 259.

### Item 4 — 5135 and the CI review carried; #333's facts

- DOOR-STAGING1-records-5135.md (5462ba75, REFUSED) and DOOR-CI-333-libration-door.md (722d9153, RECORDS SAFE) are fixed rows.
- Message :44: "- pull request #333, the round-9 cut, gated GREEN (its capture is not carried; records door 5135's report quotes its result line): approved by the CI door, whose review DOOR-CI-333-libration-door.md ends "RECORDS SAFE"; records door 5135, DOOR-STAGING1-records-5135.md, REFUSED, its B1 "**B1. The banner retells door 5102's round-1 refusal in the hand's words, with its scope changed, instead of copying it.**"; the hand closed it at 11:18 IST;"
- The same facts are in the banner and doors README :34. The entry says "closed by the hand", with no time.
- **The only figure from #333's run that the texts quote is "GREEN".** It is in a carried record: 5135's report quotes "one `== RESULT: GREEN ✅ ==` (:618)".
- **"11:18 IST" is in no carried record.** 5135's save header says only "#333 is closed". It is the hand's figure. See "For the hand".

### A2 [:200] — dates

- Banner head: "**⟢ 2026-10-13 · EVERY STAGED EVENT…" → "**⟢ 2026-10-14 · EVERY STAGED EVENT…". The window's head assertion moved with it.
- Entry header: "## 2026-10-13 — product landing:" → "## 2026-10-14 — product landing:".

### A3 [:204] — the 28 commits

Measured with `git rev-list --count a2eed0dfb..fcffe8192` → 28, then per commit with `%(trailers:key=Co-Authored-By)` and `Claude-Session`:

| commits | dates | Co-Authored-By | session |
|---|---|---|---|
| 10 (2f90f0999 … f4d04d383) | 10-12 13:24–14:08 | Claude Fable 5.1 | 0156dvru… |
| 18 (c9e6976f5 … fcffe8192) | 10-13 01:48–19:07 | Claude Opus 5.5 | 01Chhd87… |

- Message :5:
  - Before: "(28 commits by maker 5100; tip fcffe81928e…)"
  - After: "(28 commits, tip fcffe81928e…; 18 carry a Co-Authored-By trailer naming Claude Opus 5.5 and 10 one naming Claude Fable 5.1)"
- Entry: "(28 commits by maker 5100, 14 files, …)" → "(28 commits, 14 files, …)".
- "As briefed" is not written, because it rests on the uncarried maker-round-1 report.

### A4 [:208] — message :19

- Before: "carries every checker move with its refusal first, its revert and its doors. The moves:"
- After: "carries every checker move with its refusal first, its revert and its doors, save the last item below, a comment, which has no refusal of its own. The moves:"
- The register files it as "5102's A3 (`863156d65`) … Prose only" (tip register :765).

### A5 [:209] — makers README :19

- Before: "`593176d83..fcffe8192` (comments only), and the merge probe `86aa496fb`"
- After: "`593176d83..fcffe8192` (4 files, +59 −22: SQL comments in 0131's header, a Python comment, the witness's docstring and 29 appended register lines; door 5102's words, "Round 6 changes words only"), and the merge probe `86aa496fb`"
- Measured with `git diff --numstat`:

| file | + | − | what the lines are |
|---|---|---|---|
| 0131 | 20 | 15 | all `--` comment lines (0 other changed lines) |
| register | 29 | 0 | appended lines |
| test_migrations | 2 | 0 | comment |
| test_staging_kept | 8 | 7 | docstring, hunk at lines 6–13, inside the docstring at 1–49 |

### A6 [:216] — makers README :9 and :20

- :9 before: "- **maker round 7:** this landing package — its basis, these carried records, and the window."
- :9 after: "- **maker round 7:** the round-7 cut — the landing package's basis, its carried records and its window as round 7 cut them."
- :20: "| `__R7_NAME__` | maker 5100 | the landing package |" → "| `__R7_NAME__` | maker 5100 | the round-7 cut |".

### A7 [:217] — message :17

- Before: "Ruling 262 commits the deployment-side closure, "the fold's own role, the chain closed to the app role, and the owner's DISABLE TRIGGER refused", as a hardening before the first real campus."
- After: "Ruling 262 commits the deployment-side closure of the chain write and of the owner's DISABLE TRIGGER as a hardening before the first real campus."
- The only founder words quoted anywhere are now "The record's reading stands; STAGING-1 lands".

### A8 [:220]

The hand re-cut r3's header (now f7453db0). It is carried as a fixed row at that sha. No text directs a checker.

### A9 and A10 [:223, :227] — left, and named as left

Message :59: "records door 5135's B1 is cured in maker round 10 and its A1 to A8 are taken there; its A9 (account-name paths in four carried maker and investigator records) and A10 (the CI door's code-side R1 to R5, in branch files doors 5101 and 5102 signed) are left, as named; its A11 concerns a figure of its own brief, not of these texts;"

### The rest of the message's advisory list

- :58: "banner door 5121's door-round-3 A1 is left as named, the hand passing the maker-round-7 report as MAKER_R7 and reading the fill before the run, and its A2 is a note under the append-only law, as the hand's save header on that report says;"
- :60: "the CI door's R6 is records door 5135's A4, taken; its R7 (the code doors' door-round-1 to 3 reports quoted and not carried) is left, those reports being in the hand's checkout with their verdicts in the register entry this landing carries; its R8 is taken in the bullet above."
- :56 and :57 change only their closing "." to ";".

### Item 11 — descriptors

- The signing row (doors README :26): "| `__BANNER_NAME__` | the fresh banner door ruling 237 calls for after door 5121's round 1 and records door 5135 | the landing package, as maker 5100's round 10 left it | SAFE | `__BANNER_SHA16__` |".
- The window header names rounds 7–10.
- Makers README :5: "(maker rounds 8, 9 and 10 changed only these texts and the window, and the carried banner-door reports read them: banner door 5121's door rounds 2 and 3 read rounds 8 and 9, and the fresh banner door read round 10)".

`python3 -I <L>/descriptors_5100.py <L>` → exit 0:
```
OK   README-doors-staging1.md:21 round 7 (door row DOOR-STAGING1-banner-5121.md; want 7)
OK   README-doors-staging1.md:22 round 8 (door row DOOR-STAGING1-banner-r2-5121.md; want 8)
OK   README-doors-staging1.md:23 round 9 (door row DOOR-STAGING1-banner-r3-5121.md; want 9)
OK   README-doors-staging1.md:24 round 9 (door row DOOR-STAGING1-records-5135.md; want 9)
OK   README-doors-staging1.md:26 round 10 (door row __BANNER_NAME__; want 10)
5 descriptor(s), 0 failing; package round 10
```
- **It catches a sabotage.** I changed the signing row to round 9 and added a "round 9 left it" narration line in a throwaway copy (since deleted). It printed "FAIL README-doors-staging1.md:26 round 9 (door row __BANNER_NAME__; want 10)" and "FAIL README-makers-staging1.md:29 round 9 (narration; want 10)", then "6 descriptor(s), 2 failing", exit 1.
- `PACKAGE_ROUND = 10` is a constant, marked `ponytail:` (bump it with every re-cut of the texts).

### Item 13 — counts, from the carry list

| directory | carried | rows |
|---|---|---|
| evidence/doors | 11 | 4 code-door rows (a-r4, b-r4, a-r5, b-r5), 3 banner-5121, 5135, CI-333, the fresh door's input, README |
| evidence/makers | 5 | INV, maker rounds 5, 6 and 7, README |
| total | 16 | 11 + 5 |

- Staged = 14 branch-side + 16 = 30.
- The doors README says "the ten reports" (4 + 3 + 1 + 1 + 1); the makers README says "four reports".
- The message says "these sixteen", and the window says `!= 16`.
- The fixed rows are 12; SUMS lists all 12.
- The doors README's guard line says "each of the nine fixed reports" (the 9 fixed door rows).

## Files changed (<L>)

| file | lines r9 → r10 | bytes r9 → r10 | sha16 |
|---|---|---|---|
| land-msg-staging1.txt | 63 → 71 | 12268 → 14681 | 34e2057e5f3f7961 |
| banner-staging1.txt | 1 → 1 | 3785 → 4715 | b06e40af7b2eda65 |
| log-entry-landing-staging1.txt | 6 → 6 | 2690 → 3628 | 68d83fbf3aac6963 |
| README-doors-staging1.md | 33 → 39 | 4859 → 7199 | b29b50222477c82f |
| README-makers-staging1.md | 27 → 27 | 3462 → 3799 | efd577325446bbc0 |
| free-tree-window-staging1.sh | 316 → 329 | 30011 → 31304 | 53a0a632507732ab |
| descriptors_5100.py (new) | 37 | 2116 | 1b5c07a198400529 |
| SUMS-staging1.txt | 32 → 38 | 3067 → 3634 | 07578512813bd594 |

The resolver is unchanged (a304b044a5b7cf35).

## The window diff against round 9 (<L>/r10-window.diff)

- **Header.**
  - "(five door reports" → "(ten door reports".
  - Added: "# Maker round 10 took records door 5135's B1 and A1-A8 (PR #333, closed): banner door 5121's three reports, records / door 5135's and the CI door's review are fixed rows (sixteen carried records), the fresh banner door's report is / the one BANNER_DOOR input, guarded by name and against every fixed row, and ruling 237 is cited and checked."
  - The usage text now names the guards and DOOR-STAGING1-banner-5140.md.
- **PINs.**

| pin | sha |
|---|---|
| PIN_BANNER | b06e40af7b2eda65dad7ddeea46dd37cd002b086424972cc4a20744bb491b1f7 |
| PIN_LOGENTRY | 68d83fbf3aac69638c0e44ee70d2e324474d0159ebe117e378fadaf825d11748 |
| PIN_MSG | 34e2057e5f3f79619045632eb467b0eb0eeeea54e23b25298371c71700d2a77e |
| PIN_README_DOORS | b29b50222477c82f6d2430011e7b0f0507f4d3fd3a3cad07b56e85964e4b7ad9 |
| PIN_README_MAKERS | efd577325446bbc0831514163ab39af054c3854c4a72c855bd264e254b925193 |
| PIN_RESOLVER and PIN_RULINGS13 | unchanged |

- **CARRY_FIXED gains five full-sha lines:**
  - d0079647565fd567…afb7 banner-5121;
  - b3b78e5529862e17…066d r2;
  - f7453db093467a6e…f696 r3;
  - 5462ba75e69ae96d…38dc records-5135;
  - 722d9153852bf5b0…d27c CI-333.
- **Guards.** The two `case` lists are replaced by the four guard lines quoted under item 3.
- **CITES** gains ruling 237.
- **Counts and assertions.** The record count `!= 11` becomes `!= 16`, and the banner-head assertion date becomes 2026-10-14.
- `bash -n` → "bash -n exit 0".

## Dry runs and controls

**Load.** I read the 1-minute load before each batch: 7.82, 6.93, **8.96**, 8.96, 7.23, 5.85, 6.18, then 4.15 at close.
- Dry run (a) ran right after a reading of 8.96. That is a slip of the load rule; the run was light and refused before the merge. I then waited and re-read the load before the controls, and every later batch ran at or below 7.23.

**The stand-in H.**
- The real H holds no DOOR-STAGING1-banner-5140.md, and nothing may be written there. So the window's own pinned bytes cannot pass the BANNER_DOOR guards today: c-new-3 shows it refuse with "no such report".
- The dry runs and the controls that need a passing BANNER_DOOR therefore ran <S>/5100/window-standinH.sh. That copy's only difference, by `diff`, is line 39: `H=` points at <S>/5100/standin-H.
- standin-H is a tree of symlinks to the real H's 15 needed files, plus a stand-in DOOR-STAGING1-banner-5140.md that is a byte copy of the r3 report (f7453db0, last line SAFE).
- **The real-run harness was not run, per the brief.**

**Dry run (b),** probe-b (base 1b983a141), msg-b filled with 1b983a141, the 5140 path and M-STAGING-1-5100-round7-report.md → "window exit 0". Its lines include:
- "  rule 36: 12 cited lines open as cited, on main at this base; ruling 262 carries the basis's words"
- "  = the branch's change over main's version (main changed it too; 71 lines, line for line): db/apply_harness.py"
- "  test_migrations.py: one ALWAYS assertion, stripped), 112, — measured 112 over 131 migrations (0001–0131)"
- 16 "carried:" lines, all "pii []" except "M-STAGING-1-5100-round7-report.md  bf61286957b85bcf  pii ['email'] (the trailer address only)"
- "  staged: 30 paths = 14 branch-side + 16 carried records; the working tree equals the index"
- "DRY RUN — nothing written. Would insert 67 banner lines + 1 blank (+68 -0) at fix_plan.md line 19, …"
- "  longest line 78 chars; no line opens with a number, a list marker, a heading or a quote; no at-sign; person-data [] for the banner and the entry"
- "Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-14 — product landing: …"

**Dry run (a),** probe-a (659efeedd) → "window exit 1", "REFUSE: main's last migration is not 0130, so 0131 is not this landing's number".

**Controls.** Every one exits 1 except the PASS, and every refusal string is the window's own.

On the pinned window and the real H:
- ANCHOR=112 → "REFUSE: this window takes no ANCHOR input; the assertion's literal must equal the measured count"
- not SAFE (b-5102) → "REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-STAGING1-b-5102.md"
- **c-new-1** (the r3 report as BANNER_DOOR) → "REFUSE: DOOR-STAGING1-banner-r3-5121.md is a fixed carried row, never the signing door's report"
- c-new-2 (DOOR-STAGING1-a-r3-5101.md, which ends SAFE and is not a banner name) → "REFUSE: BANNER_DOOR is not a STAGING-1 banner-door report by name: DOOR-STAGING1-a-r3-5101.md"
- c-new-3 (5140 before it exists) → "REFUSE: no such report in the hand's checkout: exchange/session-2026-10-11-claude/DOOR-STAGING1-banner-5140.md"

On the stand-in copy:
- c-new-4 (MAKER_R7 = the round-5 report) → "REFUSE: M-STAGING-1-5100-round5-report.md would overwrite a carried file"
- pin off ("82" → "83") → "REFUSE: the message differs from the pinned bytes beyond its three fills"
- wrong sha → "REFUSE: HEAD 1b983a141 != 659efeedd"

On a control clone of probe-b, now deleted:
- wrong URL → "REFUSE: origin is not the GitHub remote: <L>/probe-b"
- suffix URL → "REFUSE: origin is not the GitHub remote: <L>/stand/github.com/librationhq/platform.git"
- pushurl → "REFUSE: a configured push URL of origin is not the GitHub remote: <L>/stand-b.git"
- pushInsteadOf → "REFUSE: a pushInsteadOf rule would send the gate's push elsewhere"
- STATE (scratch commit 33fc421da appending a FOLD-ROLE-1 line; fictional example.edu committer; never pushed) → "REFUSE: main's STATE-2026-10-11.md now carries FOLD-ROLE-1; the message's 'predates the line' would be false"
- no rewrite: the window's lines 119–129, extracted verbatim, run under GIT_DIR → exit 0, "PASS: push URL(s) https://github.com/librationhq/platform.git = fetch URL https://github.com/librationhq/platform.git"

**The 5140 name.**
- The window's regex admits it: `DOOR-STAGING1-banner-5140.md` → True, and `-r2-5140` → True.
- The wrap, using the window's fill and rule: 5140 → "67 lines, longest 78, bad []"; -r2-5140 → "67 lines, longest 78, bad []". No at-sign.

**The message checks.**
- `check_landing.py --message dryrun/msg-b.txt`, run from probe-b's evals/ with bytecode off → "check_landing exit 0", printing "founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · …".
- `git interpret-trailers --parse` → "interpret-trailers exit 0", three keys: Landing-Basis, Claude-Session, Co-Authored-By.
- The trailers are contiguous: the message's last three lines, with a blank line only before Landing-Basis.

**The guard** (probe-b's pii.py; capture dryrun/pii-r10.txt):

| what | raw | net | other findings |
|---|---|---|---|
| all 12 fixed rows | [] | [] | except round 7, below |
| round 7 report | ['email'] | [] | the trailer address |
| INV | [] | [] | 6 example.edu addresses, 7 account-name lines |
| maker r5 / r6 / r7 | [] / [] / ['email'] | [] | account-name lines 4 / 2 / 2 (A9's class) |
| CI review | [] | [] | 4 at-signs, all diff hunk headers (`@@ -16,6 +16,61 @@`) |
| message, filled msg-b | ['email'] | [] | the trailer address |
| banner, entry, both READMEs | [] | [] | 0 at-signs |

- SSH spellings: literal `git@github.com:` occurs 0 times. The round-7 report holds one `git@`, which is the escaped regex text `git@github\.com:` at its :108, not a remote.

## Item 12 — the re-freeze sweep (ruling 237, count two)

Every state sentence was re-derived from the package files and the carry list.

**Message.** Moved: :5, :17, :19, :30 (new), :35, :41–45 (new), :48, :50, :56–60. Left, each re-derived:

| line | content | source |
|---|---|---|
| :1 | subject | — |
| :3 | quotes | quotes check FOUND |
| :5 | net-diff figures (14 files, +948 −22, per-file pairs) | the branch is unchanged |
| :7–10 | schema | 0131 at the tip |
| :12–16 | ceilings | the header's four blocks |
| :17 | FOLD-ROLE-1 clause | H :1332 = 1 at close; the window's STATE guard |
| :19 | 82 refusals and entry 34 | door 5102's count; register |
| :20–26 | — | — |
| :28–29, :31–33 | the law list | the window's 12 CITES held on stand-b |
| :36–40 | — | — |
| :47 | — | — |
| :49 | maker reports 5–7 | — |
| :53–55 | — | — |
| :62–65 | runs | a-r5 / b-r5 |
| :67 | revert | — |
| :69–71 | trailers | — |

**Banner.**
- Moved: the head date, THE WITNESS, THE DOORS.
- Left: WHAT IT IS, WHAT IT DOES NOT CLOSE, THE NUMBERS (0131, entry 34 headed 32 (provisional), 112 = 110 + 2, c429cad1bbebb4e9), A MERGED STATE, WHAT DOES NOT CHANGE.

**Entry.**
- Moved: :2 (date); :4 ("by maker 5100" dropped); :6 (doors, refusals with headings, the carry list).
- Left: :4's schema and ceilings sentences, and :6's Basis sentence.

**Doors README.**
- Moved: :3, :11, :21–26, :28, :31, :33, :34 (new), :36, :39.
- Left: :1, :5–9, :12–13, :17–20, :32, :35, :37.

**Makers README.**
- Moved: :3, :5, :9, :19, :20.
- Left: :1, :6–8, :11–13, :17–18, :23–27.

## For the hand, and not established

1. **"11:18 IST"** (the close of #333) is in no carried record; 5135's save header says only "#333 is closed". It is your figure, written in the message, banner and doors README. Drop it if a carried record cannot hold it.
2. **The fresh door.** "The fresh door … read this package" and "signed this package" are true only once DOOR-STAGING1-banner-5140.md exists in H and ends SAFE. The window refuses until then (c-new-3).
3. **MAKER_R7 is still not pinned by name.** That was r3's A1, which you left. The R7 row now says "the round-7 cut", so any fill other than M-STAGING-1-5100-round7-report.md makes that row false. Read the fill.
4. **Ruling 237 at the real base 4de20a160** (RULINGS_2026-10-11.md:13) is not measured; I did not read <L>/clone. The window's CITES refuses at the run if it is not there.
5. **The dry runs went through a one-line window copy** (the H line → the stand-in tree). The pinned window itself ran only the controls that end at the BANNER_DOOR guards.
6. **The banner spells "pull request three hundred thirty-three"** so that no wrapped line opens with a digit or `#`. The other texts say "#333".
7. **The subject line does not list ruling 237**; it does not list 259 either.

Branch sha pushed: none.
