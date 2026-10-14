*Saved verbatim by the orchestrating hand from maker 4956's round-16 SubagentHandback message (J6: the carry sentence scoped to door reports; door 5133's round 1 carried as the 46th fixed row and named with its advisories taken or left; the re-freeze sweep; 50 carried = 35 + 15; the dry run exit 0 on a fresh stand-in clone with the real checkout; four controls; one slip disclosed, a no-op cd; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 10:15 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's word on its decision 1: carrying door 5133's round-1 report as a fixed row is rule 38's requirement once the texts quote its headings, and the brief's 'pins only' yielded to it rightly; this report is not carried; the hand verified the eight package shas against it before door 5133's round 2 was briefed.*

# MAKER 4956, round 16: J6's landing package after door 5133's SAFE

Round 16 is done and the dry run is green, but it departs from the brief's "pins only" in one place: I carried door 5133's round 1 as a fixed record, so the window diff also adds one carry row and moves its counts. Decision 1 below explains why; if the plan differs, the brief needs settling.

Worker 4956, report-only on canon. This round touched the package only:
- no branch commit, nothing pushed;
- no fetch, no `gh` write;
- nothing written in H or W;
- no module, no container.

**Clock** (`date`): 10:05:30 to 10:13:12 IST, 2026-10-14. The 1-minute load was 3.76 at open and 4.01 before the dry run.

**Abbreviations:** `<S>` is the scratchpad; `<L>` = `<S>/4956/land`; H is the hand's worktree; W is J6's worktree; `J` = `H/exchange/session-2026-10-11-claude/journeys`.

## State
- **Built on:** J6's tip `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`, unchanged. `PIN_HANDOFF` `e09b151f7f7db6e0…` and the resolver `e6c8435a095968ee` are unchanged.
- **W:** HEAD `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`, porcelain `0`.
- **H:** HEAD `9e19dd45f` at close (the hand's own commits), porcelain `0`.
- **Round 15 kept:** 17 files copied with `cp -p` to `<L>/r15/`.

## Decision 1: door 5133's round 1 is a fixed carried row
Door 5133's round 1 ends `SAFE` (`tail -1`). It is now fixed row 46:
```
b43e8f752d86d886cfe097115762ea4045827835c32c5e219e95c1dc318798fb exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-5133.md evidence/doors/j6-2026-10-14 SAFE
```
Its scan: guard raw `[]` and net `[]`, 0 SSH spellings, 0 account name, 0 receipt runs, 0 digest lines, 296 lines.

**Why:** your brief says door 5133's round 2 will be the window's input. It also has me name round 1 by path and quote its advisory headings. Under rule 38, a report the texts quote must be carried. With round 2 in the one input slot, a fixed row is the only way to carry round 1. Without it, the message would quote headings from a file the commit does not hold.

**The cost:** the window diff is not pins only. It adds the one row and moves the counts from 45/49/34 to 46/50/35. The texts name round 1 by its path; only round 2 goes through `__BANNER_DOOR__` and the README's run-time row. Its basename, `DOOR-J6-banner-r2-5133`, appears 0 times in all five texts and in the window.

**It fails closed if the hand passes round 1 as the input instead:** control n7 refuses with "the banner already names DOOR-J6-banner-5133.md". If you meant round 1 to stay the input, with no new row and round 2 not carried, that needs the brief settled; I did not build that version.

## Each change: before → after, with its source

### (1) Message `:36`, scoped to door reports
`grep -n 'Every report named here'` across the five texts finds it only in the message:
```
land-msg-j6.txt:36:Every report named here is carried under evidence/doors/j6-2026-10-14/ by its own name.
```
The banner, the entry and both READMEs carry 0. The change: "Every report named here is carried …" → "Every door report named here is carried under evidence/doors/j6-2026-10-14/ by its own name." Source: the shape refused at `DOOR-REG1-banner-r2-5131.md:85` and `DOOR-LOGIN-banner-5132.md:214`.

### (2) Door 5133's round 1 named as the banner door's third read, SAFE
Source, `sed -n '3p' J/DOOR-J6-banner-5133.md`:
```
# DOOR 5133, round 1: the banner door on J6's landing package (maker 4956's round-15 cut)
```
- **Message `:49`.** After the round-2 heading I added: "The third read, door 5133's round 1, evidence/doors/j6-2026-10-14/DOOR-J6-banner-5133.md, ends SAFE." The line still ends "The banner door's report that signed these texts is __BANNER_DOOR__."
- **Banner.** Before: "…round 14's.**". With them is carried the banner door's report that signed, `__BANNER_DOOR__`;". After: "…round 14's.**". Door 5133's round one, the banner door's third read, `evidence/doors/j6-2026-10-14/DOOR-J6-banner-5133.md`, SAFE, is carried there too, and with them the banner door's report that signed, `__BANNER_DOOR__`;".
- **Doors README:**
  - `:5` adds "and door 5133's round 1, the banner door's third read, SAFE," to the list of reports among them.
  - New row `:52`: `| `DOOR-J6-banner-5133.md` | 5133, the banner door | 1 | the landing package, as maker 4956's round 15 left it | J6's landing package (maker 4956's round-15 cut) | SAFE | `b43e8f752d86d886` |`. The "what it read" cell comes from its heading.
  - New paragraph `:57`: "**The banner door's third read.** Door 5133's round 1, `DOOR-J6-banner-5133.md`, ends SAFE."
  - The run-time row `:53` changes "round 15 left it" → "round 16 left it".
- **Message `:60`, the advisories (new bullet).** `- door 5133's round-1 "<A2>", "<A3>" and "<A6>" are taken in maker 4956's round 16; its "<A1>" is the hand's, in how it builds the landing clone; its "<A4>", "<A7>" and "<A8>" are left;`. A5 is not named, as you asked. Each heading is verbatim, by `sed -n` on `DOOR-J6-banner-5133.md`:
  - `:263` `**A1. A normal clone of GitHub will refuse at `:185`, and the natural cure would falsify message `:5`.**`
  - `:268` `**A2. "W-J6-1 alone fails" and "… alone fails" (message `:67`) read as exclusivity that the captures do not measure.**`
  - `:271` `**A3. Message `:53`'s "(14 files: …)" lists 13 file names.**`
  - `:274` `**A4. Two inherited shapes stand as left.**`
  - `:278` `**A6. Makers README `:42` says the account name sits in "a home-directory path or the session scratchpad's encoded path".**`
  - `:279` `**A7. The harness behind round 13's real run was overwritten in round 14.**`
  - `:282` `**A8. Message `:22` cites `STATE-2026-10-11.md:1729` for "put to the founder as batch item 9".**`

### The three advisories taken
- **A3, taken.** Message `:53`: "(14 files: M-J6-held-card-report.md, then …" → "(14 files: INV-J6-held-cards.md, M-J6-held-card-report.md, then …". The list now names 14 files.
- **A2, taken.** The runs report's own words allow it. Its `:63` and `:71`, by `sed -n`, read `Ran 1 test in 16.830s` and `Ran 1 test in 15.946s`, under its "W-J6-1 alone goes red" (`:59`). Message `:68`:
  - Before: "W-J6-1 alone fails ("FAILED (failures=1)"); … test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine alone fails ("FAILED (failures=1)")"
  - After: "W-J6-1, run alone, fails ("Ran 1 test in 16.830s", "FAILED (failures=1)"); … test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine, run alone, fails ("Ran 1 test in 15.946s", "FAILED (failures=1)")".
- **A6, taken, after measuring.** I classified every account-name occurrence in the 47 files the carry holds (46 rows + `MAKER_R13`). 16 files carry it, 17 occurrences, all home-directory paths; 0 are the scratchpad's encoded path. The only encoded occurrence is in the round-11 report, which is not carried. Makers README `:42`: "…inside paths, a home-directory path or the session scratchpad's encoded path: once in nine…" → "…inside a home-directory path: once in nine…".

### (3) Counts and cuts this round moves
- **Message:**
  - `:52`: "32 files, the four that end REFUSED (door 5129's rounds 1 and 2 among them) and the one read that ends with no verdict among them … (34 files)" → "33 files, the four that end REFUSED (door 5129's rounds 1 and 2 among them), and the one read that ends with no verdict and door 5133's round 1 among them … (35 files)".
  - `:54`: "49 files: 47 reports … 34 under" → "50 files: 48 reports … 35 under". The reports not carried are now listed as "its round-14 report, on the package's round-14 cut, its round-15 report, on its round-15 cut, and its round-16 report, on its round-16 cut". "these 49 records" → "these 50 records".
  - `:61`: the guard range `195-206` → `196-207`, re-derived from the built window. `:196` opens the settings-guard comment, `:206` is its `print`, `:207` is `PY`.
  - `:66`: "three records fewer than the round-15 cut" → "four records fewer than the round-16 cut", that is 46 against 50.
- **Entry:** "(32, the four refusals, …, and one read with no verdict among them)" → "(33, the four refusals, door 5129's rounds 1 and 2 among them, and one read with no verdict and door 5133's round 1 among them)".
- **Doors README:** `:3` thirty-three → thirty-four reports; `:5` thirty-two → thirty-three door reports; `:13` and `:80` thirty-two → thirty-three fixed; `:67` guard → `196-207`.
- **Makers README `:40`:** adds "its round-16 report, on its round-16 cut" to the reports not carried.
- **Window:**
  - header `:17`–`:18`: "round-14, round-15 and round-16 reports … 50 files, 35 doors and 15 makers";
  - carry comment `:61`–`:63`;
  - `:113`: 46 rows;
  - `:115`: `N_CARRIED=50` (35/15);
  - `:128` comment;
  - `:351`: 35 under ED.
- **Generator:** `carry_4956.py` now excludes the round-16 report and `DOOR-J6-banner-r2-5133.md`, and no longer excludes `DOOR-J6-banner-5133.md`.

All edits came from `<L>/edit_r16.py`, where each replacement must match exactly once, plus one `sed -i ''` for the guard range (1 hit each in the message and `readmes_4956.py`).

## The re-freeze sweep
- **Moved, each with its source in the record:**
  - message `:36`, `:49`, `:52`, `:53`, `:54` (three sentences), `:60`, `:61`, `:66`, `:68`;
  - banner (the round-1 sentence);
  - entry `:6`;
  - doors README `:3`, `:5`, `:13`, `:52`, `:53`, `:57`, `:67`, `:80`;
  - makers README `:40`, `:42`;
  - window `:17`–`:18`, `:61`–`:63`, `:113`, `:115`, `:128`, `:351`.
- **The record's figures:** `carry-fixed.txt` has 46 rows: 33 doors (28 SAFE, 4 REFUSED, 1 READ) and 13 makers. Adding the input, `MAKER_R13` and the 2 READMEs gives 50 = 35 + 15 = 48 reports + 2.
- **Unchanged from round 15's list:** every other sentence.
- **Phrase counts over the five texts and the window:**
  - "this cut" 0, "this round" 0, "Every report named" 0.
  - "alone fails" appears only inside the A2 heading quote (message, 2).
  - "encoded path" appears only inside the A6 heading quote (message, 1).
  - "last cut" appears only inside quoted 5129 round-2 headings.
  - No sentence of mine calls an earlier cut the one that lands.

## Window diff (round 15 → 16)
New window `541348ec38b9b045b0396d2b5d2369516726897b2eda8c7caab58d89390437f0`, 442 lines, `bash -n` exit 0. The diff is in `<L>/r16-window.diff` (44 lines, `96e1afceb894632c`):
- `17,18c`: header counts.
- `51,55c`, the new pins:
  - `PIN_BANNER=c832a176144885eb5769e30fbd8b46fcd9b7448f3b11d6324311d508160ec075`
  - `PIN_LOGENTRY=3fefc695fc5da3b67978e244097791ae9cd487135866abd4bfc0f5298c8bb760`
  - `PIN_MSG=786742e00a53fafa0ea8a07d7f73dd0c8cd0436d8eb6582b1c9afd62a2a6dea5`
  - `PIN_README_DOORS=79cb4b404367e3cb906f5200730747dd6bb52a1aaa9b8fabcd27e351420d2b1f`
  - `PIN_README_MAKERS=c342e06a05ef2b5f0b3681912a61786a61e283bd3f761885fb2b99f9a55e144f`
- `61,63c`: the carry comment.
- `87a88`: the 5133 round-1 row.
- `112,114c`: 45 → 46 rows; `FIXED_NAMES` gains only `DOOR-J6-banner-5133.md` (now 47 names); `N_CARRIED` 49 → 50.
- `127c128`: the comment.
- `350c351`: 34 → 35.

`PIN_HANDOFF`, `PIN_RESOLVER`, `PIN_RULINGS13`, the 18 `CITES` and the other 45 rows are unchanged.

## Wrap at 78 for the round-2 fill
With the fill `evidence/doors/j6-2026-10-14/DOOR-J6-banner-r2-5133.md` and the window's own wrap rule:
```
names DOOR-J6-banner-r2-5133: 0 | placeholder: 1 | fill already present: False
lines 65 longest 78 bad [] fill on one line: True @: 0
```

## Dry run
Run on a fresh clone of the stand-in (`<L>/r16-dry`, HEAD `850569f16`), with the real H, `BANNER_DOOR=…/DOOR-EM1-banner-r2-5122.md` and the re-filled message (`39f4a1a2a675bae9`).
- **Result:** `exit=0`; 50 `carried:` lines, each `pii []`; the clone's porcelain 0; no `dry.*` left.
- **Its diff against `runs/r15-dry-realH.txt`, in full:**
```
47a48  >   carried: evidence/doors/j6-2026-10-14/DOOR-J6-banner-5133.md  b43e8f752d86d886  pii []
58c59  doors README 22fde550b485f103 -> e1e0a1f0e80fcd69
73,75c74,76  makers README 09526b6a1e3775de -> efabd8fd4898cf06; "staged: 60 paths = 11 branch-side + 49 carried records" -> "61 paths = 11 branch-side + 50 carried records"; 64 banner lines + 1 (+65) -> 65 + 1 (+66)
```
- **Identical to round 15:** the merge (tree `81b84e709807`, the four files), the resolver, `PIN_HANDOFF`, the branch side, `check_source`, rule 36, the state-file line and the banner's last line.
- **Capture:** `runs/r16-dry-realH.txt`, 82 lines, `aa2c6ce2f430c23f`.

## Controls (`<L>/controls16/`)
Each ends `exit=1` with the window's own string:
- **p1, message one word off:** `REFUSE: the message differs from the pinned bytes beyond its two fills`
- **p2, the new 5133 row tampered by one byte** (an `H_DRY` copy holding the 46 rows + 2 inputs, 48 files): `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-5133.md in the hand's checkout is not the pinned bytes`
- **p3, a REFUSED row pinned SAFE** (2 diff lines): `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-J6-c-r4-5042.md does not end with its pinned last line`
- **n7 (new), door 5133's round 1 passed as the input:** `REFUSE: the banner already names DOOR-J6-banner-5133.md`

I did not re-run n1–n3, n5 and n6. They test blocks whose code is byte-identical to round 15's, where each refused.

## check_landing, trailers, guard, quotes, SUMS
- **check_landing:** the filled copy is `controls16/msg-r2-5133.txt` (base `89416c7b7`, the round-2 path; 0 `__` left). `PYTHONDONTWRITEBYTECODE=1 python3 -P H/evals/check_landing.py --message …` gives `exit=0` (`runs/check-landing-r16.txt`, no pipe).
- **Trailers:** `git interpret-trailers --parse` gives `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The message is 77 lines; the last blank line is 74.
- **Guard (main's `pii.py`):**
  - message: raw `['email']`, net `[]`;
  - banner (round-2 fill, wrapped), entry and both filled READMEs: `[]` / `[]`;
  - all five texts: 0 SSH spellings, 0 account name, 0 receipt runs, 0 digest lines;
  - 46 rows: 0 raw-dirty, 0 net-dirty, 0 SSH spellings, 16 files with the account name (the disclosed class), 3 receipt runs (the same three identifier-shaped ones as before), 0 digest lines.
- **Quotes (`quotes_4956.py`):** `checked 24 failures []`; `round-14 quotes checked 22 failures []`; `round-15 quotes checked 9 failures []`; `round-16 quotes checked 10 failures [] lines [263, 268, 271, 274, 278, 279, 282, 3, 63, 71]`. Each new span appears once in its text: the seven headings, the two "Ran 1 test" lines in the message, and the heading phrase in the doors README.
- **SUMS:** `sums_4956.py` gives `36 rows`; a Python recompute gives `rows 36 failing []`.

## Files changed in `<L>` (lines, sha16)
| file | lines | sha16 |
|---|---|---|
| `free-tree-window-j6.sh` | 442 | `541348ec38b9b045` |
| `free-tree-window-j6.template.sh` | 380 | `b6373770771daae3` |
| `land-msg-j6.txt` | 77 | `786742e00a53fafa` |
| `banner-j6.txt` | 1 | `c832a176144885eb` |
| `log-entry-landing-j6.txt` | 6 | `3fefc695fc5da3b6` |
| `README-doors-j6.md` | 80 | `79cb4b404367e3cb` |
| `README-makers-j6.md` | 44 | `c342e06a05ef2b5f` |
| `carry-fixed.txt` | 46 | `a56bf6048585946f` |
| `SUMS-j6.txt` | 36 | `11e095ac979fcf84` |
| `carry_4956.py` | 28 | `ef6b6a3081dc6f7f` |
| `readmes_4956.py` | 151 | `4861136802774cda` |
| `quotes_4956.py` | 91 | `17e4ed92dc22e948` |
| `sums_4956.py` | 10 | `4527076438d56181` |
| `edit_r16.py` (new) | 93 | `4b6a283952432f83` |
| `filled/land-msg-j6.standin-850569f16.txt` | 77 | `39f4a1a2a675bae9` |
| `controls16/window-refused-pinned-safe.sh` (new) | 442 | `46830eea75e88eb0` |
| `runs/r16-dry-realH.txt` (new) | 82 | `aa2c6ce2f430c23f` |
| `r16-window.diff` (new) | 44 | `96e1afceb894632c` |

Also new: the rest of `controls16/`, `runs/check-landing-r16.txt`, `<L>/r16-dry` and `<L>/r15/`.

## Not done, slips, not established
- **Not done:** the brief's "pins only" window diff, for decision 1's reason. A5 is not named, as you asked. No module and no real run.
- **Slip:** my first `grep` call this round began with a no-op `cd /tmp >/dev/null 2>&1;`, which is a `cd` in a chain against your bounds. It changed nothing (absolute paths throughout), and no later command used `cd`.
- **Not established:**
  - door 5133's round 2: it does not exist yet, and the window refuses it unless it ends SAFE;
  - the real main at J6's turn;
  - the hand's clone construction (5133's A1).

## Revert
To revert, copy round 15's files back over `<L>`:
`cp -p <L>/r15/banner-j6.txt <L>/r15/carry_4956.py <L>/r15/carry-fixed.txt <L>/r15/derive_4956.py <L>/r15/free-tree-window-j6.sh <L>/r15/free-tree-window-j6.template.sh <L>/r15/land-msg-j6.txt <L>/r15/log-entry-landing-j6.txt <L>/r15/pin_4956.py <L>/r15/README-doors-j6.md <L>/r15/README-makers-j6.md <L>/r15/readmes_4956.py <L>/r15/resolve_4956.py <L>/r15/sums_4956.py <L>/r15/SUMS-j6.txt <L>/r15/quotes_4956.py <L>/r15/edit_r15.py <L>/`

Then re-fill the stand-in message with `fill_4956.py 850569f16 DOOR-EM1-banner-r2-5122.md <L>/filled/land-msg-j6.standin-850569f16.txt`.

## Branch sha pushed
None. W stays at `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`.

