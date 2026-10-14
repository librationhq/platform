*Saved verbatim by the orchestrating hand from maker 4956's round-15 SubagentHandback message (J6's cure of door 5129's round-2 B1 and A1–A5, A6 left; door 5129's round 2 carried as history; ruling 237's re-freeze — every cut, round, count and status sentence of the five texts and the window header listed against the package's own record; 45 fixed rows, 49 carried = 34 + 15; the dry run exit 0 on a fresh clone of the stand-in with the real checkout; nine controls refusing; one slip disclosed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:29 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. This report is not carried, as the makers README says; the hand verified the eight package shas against it before door 5133 was briefed.*

# MAKER 4956, round 15: J6's landing package, cured for door 5129's round 2 and re-frozen under ruling 237

Worker 4956, report-only on canon. This round changed the landing package only. There was no branch commit, nothing pushed, no fetch, no `gh` write, nothing written in H or W, no module run and no container.

**Clock** (`date`): opened 09:10:53 IST, last read 09:25:40 IST, 2026-10-14. The 1-minute load was 4.59 at open and 4.57 before the dry run.

**Abbreviations.** `<S>` = the session scratchpad; `<L>` = `<S>/4956/land`; H = the hand's worktree; W = J6's worktree; `J` = `H/exchange/session-2026-10-11-claude/journeys`.

## Tip built on, and state

- **The package is built on J6's tip** `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`, which is unchanged. `PIN_HANDOFF` is `e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476`, unchanged. The resolver is `e6c8435a095968ee`, unchanged.
- **W:** HEAD is `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`, porcelain `0`.
- **H:** HEAD is `9e19b9069` at close. The hand's records commits move it; I wrote nothing there. Porcelain `0`.
- **Round 14's package** is kept at `<L>/r14/`: 16 files, by `cp -p`.

## The record the re-freeze reads (ruling 237)

**`carry-fixed.txt`** (sha16 `51100deaf77184a1`, 45 rows):
- 32 rows under `evidence/doors/j6-2026-10-14`, by last line: 27 `SAFE`, 4 `REFUSED` and 1 `READ — awaiting heavy ok`. The four REFUSED rows are `DOOR-J6-banner-5129.md`, `DOOR-J6-banner-r2-5129.md`, `DOOR-J6-c-r4-5042.md` and `DOOR-J6-c-r5-5042.md`.
- 13 rows under `evidence/makers/j6-2026-10-14`: 12 maker reports (rounds 1–10, 12 and the round-13 runs report) and the investigation.

**`SUMS-j6.txt`** (sha16 `3e78dc53b6c76dd8`, 34 rows, all recompute). It adds `edit_r15.py` and `controls15/window-refused-pinned-safe.sh`.

**The counts derived from that record:**
- Doors directory: 32 fixed + the signing banner door's report (the window's input) + README = **34**.
- Makers directory: 13 fixed + `MAKER_R13` + README = **15**.
- Total: **49** = 47 reports + 2 READMEs.
- `FIXED_NAMES`: 45 basenames + `README.md` = 46. Against round 14 it adds only `DOOR-J6-banner-r2-5129.md`.

## Each change, before and after, with its source

**Door 5129's round-2 B1**, `sed -n '121p' J/DOOR-J6-banner-r2-5129.md`, pasted:
```
**B1. Makers README `:10` says round 13 was "the landing package's last cut"; the carried package is round 14's.** The line reads "- the landing package's last cut, with no branch commit (round 13)." It was true in round 1, and round 14 left it unchanged (the word diff against `<L>/r13/README-makers-j6.md` shows no change on that line). The same commit's texts say otherwise:
```
- **Makers README `:10`.** Before: `- the landing package's last cut, with no branch commit (round 13).` After: `- the landing package's round-13 cut (round 13).` This is the door's second form.

**Its A1–A6**, by `sed -n` at `:131`, `:133`, `:137`, `:140`, `:142` and `:144`. Each is the heading as the message now quotes it:
- `**A1. The window's comment at `:27` still describes `MAKER_R13` as "maker 4956's round-13 report, on this package's last cut".**`
- `**A2. Two cells of the doors README's banner rows do not follow its own column definitions.**`
- `**A3. Two looser sentences of the same kind as B1, not false as written.**`
- `**A4. The package directory holds a stray `controls14/.txt` (289 bytes).**`
- `**A5. The banner names my round 1 "with" the carried door reports, though it is one of "the three refusals" just counted.**`
- `**A6. My round-1 A3 (the doors' verdict lines carrying "on one sentence") stays left on the hand's word, as message `:58` says.**`

**A1, taken.** Window `:27`. Before: `#   round-13 report, on this package's last cut, saved by the hand; it is carried)`. After: `#   round-13 report, on this package's round-13 cut, saved by the hand; it is carried)`.

**A2, taken.** The doors README now has three banner rows, at `:50`–`:52`:
- **`:50`, round 1 (fixed row).** "its round" is `first read` → `1`. "what it read" is `the texts, the window and the carry, before the window` → `J6's landing package (maker 4956's round-13 cut)`, taken from its heading. `sed -n '3p' J/DOOR-J6-banner-5129.md` gives `# DOOR 5129, round 1: the banner door on J6's landing package (maker 4956's round-13 cut)`.
- **`:51`, round 2 (new fixed row).** `| `DOOR-J6-banner-r2-5129.md` | 5129, the banner door | 2 | the landing package, as maker 4956's round 14 left it | J6's landing package after the cure (maker 4956's round-14 cut) | REFUSED | `0603d5745ad4046e` |`. The heading, by `sed -n '3p'`: `# DOOR 5129, round 2: the banner door on J6's landing package after the cure (maker 4956's round-14 cut)`.
- **`:52`, the signing door (generic, as the fill makes it).**
  - Before: `| `__BANNER_NAME__` | the banner door | after the cure | the landing package, as maker 4956's round 14 left it | this landing's banner, message, entry and package | SAFE | `__BANNER_SHA16__` |`
  - After: `| `__BANNER_NAME__` | the banner door that signed | as its heading numbers it | the landing package, as maker 4956's round 15 left it | as its heading names it | SAFE | `__BANNER_SHA16__` |`
  - The columns paragraph (`:16`) gains: "The last row is the window's input, the signing banner door's report: the window fills its file's name and the first 16 hex of its sha256 at run time, and its round and what it read are in its own heading."

**A3, taken.**
- Doors README `:12`: `Round 11 changed no branch byte; it built this package.` → `Round 11 changed no branch byte; it built this package's first cut.`
- Makers README `:33`: `and this landing package re-pinned` → `and the round-13 cut re-pinned`.

**A4, taken.** `rm <L>/controls14/.txt` (literal path) gave `rm exit=0`, and `ls -A … | grep -c '^\.txt$'` gave `0`. The file was 289 bytes, and its content was the disclosed zsh slip: "…line 115: EXPECT_BASE: EXPECT_BASE required…" then `exit=1`.

**A5, taken.** In the banner:
- Before: `Under rule 38 every door report on this unit, the three refusals and one read with no verdict among them, and the banner door's report that signed, `__BANNER_DOOR__`, are carried in that directory, with the banner door's first read, `…/DOOR-J6-banner-5129.md`, REFUSED: <4 headings>; the investigation …`
- After: `Under rule 38 every door report on this unit is carried in that directory, one read with no verdict and four refusals among them: door 5042's rounds four and five; door 5129's round one, `evidence/doors/j6-2026-10-14/DOOR-J6-banner-5129.md`, REFUSED: <the four round-1 headings, unchanged>; and its round two, `evidence/doors/j6-2026-10-14/DOOR-J6-banner-r2-5129.md`, REFUSED: "**B1. Makers README `:10` says round 13 was "the landing package's last cut"; the carried package is round 14's.**". With them is carried the banner door's report that signed, `__BANNER_DOOR__`; the investigation and maker 4956's reports … are carried under `evidence/makers/j6-2026-10-14/`.`

**A6, left and named.** New message `:59`: `- door 5129's round-2 "**A1. …**", "**A2. …**", "**A3. …**", "**A4. …**" and "**A5. …**" are taken in maker 4956's round 15; its "**A6. …**" is left, as its round-1 A3 is;`. All six headings appear verbatim, as listed above.

**Door 5129's round 2 is carried as history.**
- The fixed row: `0603d5745ad4046e7a538ed7117dd85cc954873fbd427ffd1c5891b2ae7c4be8 exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-r2-5129.md evidence/doors/j6-2026-10-14 REFUSED`.
- Its scan: guard raw `[]` and net `[]`, 0 SSH spellings, 0 account-name occurrences, 0 receipt-shaped runs, 0 digest-claim lines, 155 lines.
- It is named by path and heading verbatim in three texts, with nothing beside it but a round descriptor and the verdict word:
  - **Message `:49`**: `A banner door reads the package's texts before the window. Door 5129's round 1, evidence/doors/j6-2026-10-14/DOOR-J6-banner-5129.md, ends REFUSED: <four round-1 headings>. Its round 2, evidence/doors/j6-2026-10-14/DOOR-J6-banner-r2-5129.md, ends REFUSED: "**B1. …round 14's.**". The banner door's report that signed these texts is __BANNER_DOOR__.`
  - **The banner**, as above.
  - **Doors README `:54`**: `Four of these reports end REFUSED. … The third and the fourth are door 5129's: its round 1, `DOOR-J6-banner-5129.md`: <four headings>, and its round 2, `DOOR-J6-banner-r2-5129.md`: "**B1. …round 14's.**".`

**Other changes, from the re-freeze and the count:**
- **Message:**
  - `:52`: `31 files, the three … (door 5129's round 1 among them) … (33 files)` → `32 files, the four … (door 5129's rounds 1 and 2 among them) … (34 files)`.
  - `:54`: `48 files: 46 reports … 33 under` → `49 files: 47 reports … 34 under`.
  - `:54`: `…round-11 report, on this package's first cut, and its round-14 report, on this cut, are at` → `…round-11 report, on this package's first cut, its round-14 report, on the package's round-14 cut, and its round-15 report, on its round-15 cut, are at`.
  - `:54`: `these 48 records` → `these 49 records`.
  - `:60`: `free-tree-window-j6.sh:194-205` → `:195-206`. Re-derived from the built window: `:195` opens `# the provisional settings at the base (door 5041's round-10 A1)`, `:205` is the `print(…PS-1..PS-105…)` line and `:206` is `PY`.
  - `:65`: `which carried two records fewer than this one:` → `which carried three records fewer than the round-15 cut:`. That is 46 in the runs report's quote against 49 in the r15 dry run.
- **Entry:** `(31, the three refusals, door 5129's round 1 among them, …)` → `(32, the four refusals, door 5129's rounds 1 and 2 among them, …)`.
- **Doors README:**
  - `:3`: thirty-two → thirty-three reports.
  - `:5`: `The thirty-one door reports … the banner door's REFUSED first read of this package among them` → `The thirty-two door reports … door 5129's rounds 1 and 2 as the banner door, each REFUSED, among them`.
  - `:13` and `:77`: thirty-one → thirty-two fixed.
  - `:64`: the guard range → `195-206`.
- **Makers README:**
  - `:33` "its tip": `none; this round made no branch commit` → `none; round 13 made no branch commit`.
  - `:39`: `written at its save, before this round:` → `written at its save, before maker 4956's round 14:`.
  - `:40`: `…first cut, and its round-14 report, on this cut;` → `…first cut, its round-14 report, on the package's round-14 cut, and its round-15 report, on its round-15 cut;`.
- **Generators:** `carry_4956.py` stops excluding `DOOR-J6-banner-r2-5129.md` and now excludes `M-J6-4956-round15-report.md` and `DOOR-J6-banner-5133.md`. `readmes_4956.py` changes as above, and its account-name assert `(6, 6, 10, 11)` still holds with the new row. `sums_4956.py` adds `edit_r15.py` and `controls15/*.sh`. `quotes_4956.py` adds a round-15 block.

**How the edits were made:** `<L>/edit_r15.py` (each replacement asserted to match once), then two `sed -i ''` lines: the guard range in the message and `readmes_4956.py` (1 and 1), and the R13 row's "this round" (1).

## The re-freeze list (five texts and the window header)

Each sentence that states a cut, a round, a count or a status, with its source and whether it changed. "Record" means `carry-fixed.txt` or `SUMS-j6.txt`. "Outside the record" means the branch or the dry run, which I name.

### Message (`land-msg-j6.txt`, 76 lines)

**Changed:**
- `:49`, the banner-door sentence: rows 5129 r1 and r2, both REFUSED; the signing report is the input.
- `:52`, "32 files, the four that end REFUSED (door 5129's rounds 1 and 2 among them) and the one read …, then the banner door's report that signed, and README.md (34 files)": record (32 doors: REFUSED 4, READ 1; +input +README).
- `:54`, "49 files: 47 reports and two READMEs, 34 … and 15 …": record.
- `:54`, the not-carried sentence, rounds 11, 14 and 15 named by round: `carry_4956.py`'s exclusions.
- `:54`, "these 49 records": the dry run, "staged: 60 paths = 11 branch-side + 49 carried records".
- `:59`, the round-2 advisories: new.
- `:60`, the guard range: the window bytes (SUMS row).
- `:65`, "on the package's round-13 cut, which carried three records fewer than the round-15 cut": runs-report row (46) against the r15 dry run (49).

**Unchanged:**
- `:5`, "Doors 5040, 5041 and 5042 signed 07cbe0da2 in their round 9": rows r9 ×3, SAFE.
- `:5`, round 12 read in round 10, three SAFE: rows r10 ×3.
- `:5`, 82 / 28 / 54 commits and 11 files +2,472 −36: outside the record (the branch, unchanged).
- `:7`–`:9`, "five … two … four", "578 lines … 0 lines dropped" and "16 lines": the r15 dry run ("11 files: 5 at the tip's blob, 2 clean merges, 4 resolved"; 578; 16).
- `:22`, notes of rounds 2 to 10 and 12: outside the record (the branch register).
- `:24`, 389 / 376 / 13: the round-12 report row.
- `:36`, "Every report named here is carried …", "Round 11 changed no branch byte" and round 7's cut: record.
- `:37`–`:48`, per-round verdicts and the first reports: rows' last lines.
- `:53`, "rounds 1 to 10, 12 and 13, and its round-13 runs report (14 files …) … (15 files)": record (13 + MAKER_R13 + README).
- `:54`, "its round-12 report, on the renumbering commit, its round-13 report, on the package's round-13 cut, and its round-13 runs report are carried": record and the input.
- `:57`, `:58`, `:61` and `:62`: rows. `:58`'s claim that round 14 took the round-1 advisories now rests on the carried r2 row.
- `:64`–`:69`, run figures and "pii [] on every carried record": runs-report row, round-12 row and the r15 dry run (49 × `pii []`).
- `:74`, the basis's door rounds: rows.

### Banner (1 line; 63 wrapped with the 5133 fill, 64 with the stand-in fill)

**Changed:** "one read with no verdict and four refusals among them: …": record (A5).

**Unchanged:**
- "54 commits … eleven files, +2,472 −36": outside the record.
- "read as entry thirty-eight": outside the record.
- "five … two … four": dry run.
- THE DOORS rounds, "Round seven's cut was read only inside round eight's delta", and "At 07cbe0da2 all three signed …; round twelve was read in round ten": rows.
- "maker 4956's reports of rounds one to ten, twelve and thirteen, with its round-thirteen runs report, are carried": record.

### Entry (6 lines)

**Changed:** "(32, the four refusals, door 5129's rounds 1 and 2 among them, and one read with no verdict among them)": record.

**Unchanged:**
- 82 / 28 / 54, 11 files and the door rounds: outside the record, and rows.
- "maker 4956's 12 reports, rounds 1 to 10, 12 and 13, and its round-13 runs report": record (12 maker rows: rounds 1–10, 12, runs) and `MAKER_R13`.

### Doors README (77 lines)

**Changed:** `:3` thirty-three; `:5` thirty-two and the 5129 clause; `:12` "this package's first cut"; `:13` thirty-two; `:16` the last-row sentence; `:50`, `:51` (new) and `:52`; `:54` "Four … The third and the fourth"; `:64` guard; `:77` thirty-two.

**Unchanged:**
- `:5` and `:12`, branch rounds: rows.
- `:12`, the 5041 ruling-123 answers: rows r4–r10.
- `:66`, one read with no verdict: row.
- `:69`, the round-9 and round-10 reads: rows.
- `:70`, "the 11 files": dry run.
- `:75`, "Six of these reports … once each": the `readmes_4956.py` assert, recomputed over the 32 rows. "287 files under evidence/ at 89416c7b7": measured in round 11 on main and **not re-measured this round** (no fetch).

### Makers README (44 lines)

**Changed:** `:10` (B1); `:33` (A3 and "round 13 made no branch commit"); `:39` "before maker 4956's round 14"; `:40` not carried.

**Unchanged:** `:3` fourteen; `:5`; `:6`–`:9`; `:13` thirteen; `:32`; `:36` ("that round" is each report's own); `:37`; `:38`; `:42` (assert 10 / 11); `:44` thirteen.

### Window header and comments

**Changed:** `:16`–`:18` "round-11, round-14 and round-15 reports …: 49 files, 34 doors and 15 makers"; `:27` (A1); `:61`–`:63` "32 door files … round-1 and round-2 refusals … round 14's or round 15's"; `:112` (45 rows); `:114` (`N_CARRIED=49`, 34/15); `:127` comment; `:350` (34 under ED).

**Unchanged:**
- `:3`–`:4` landing order: outside the record.
- `:6`, "twelve conflicts on the stand-in, measured by door 5129's round 1": row 5129 r1.
- `:9`, four conflicts: dry run.
- `:20`, "maker 4956 (round 11)".

### Phrase checks after the re-freeze

- "this cut", "this round" and "after the cure as a round" each occur 0 times outside door headings in all five texts, and "last cut", "this cut" and "this round" occur 0 times in the whole window.
- "last cut" occurs only inside quoted door headings: the r2 B1 heading (message, banner, doors README) and the r2 A1 heading (message).
- **The one place an earlier cut is described as the carried one:** two quoted headings say so in the doors' own words, framed as refusals — r2's B1 says "the carried package is round 14's", and r1's B3 says "the package it reads is round 13's". The brief requires the r2 heading verbatim. No sentence of mine describes an earlier cut as the one that lands.

## Window diff (round 14 → round 15)

The window is `3d3ce3b61b9ced9458297682d3a05a6fdb25d108b9f54ec4246f9b0771106840`, 441 lines, `bash -n` exit 0. The diff is saved at `<L>/r15-window.diff` (50 lines, `38aa757fc155f6db`):

```
16,18c16,18  header: "except maker 4956's round-11,\n# round-14 and round-15 reports, … maker 4956's\n# round-13 report and two READMEs: 49 files, 34 doors and 15 makers)"
27c27        "on this package's last cut" -> "on this package's round-13 cut"
51,55c51,55  PIN_BANNER=95066b0d7a909d83bdd5b9a40f3f0c0c12d1a71263dddf18713aa704ec04660a
             PIN_LOGENTRY=d9c701b463fa9146863f797721c99bab101dec8b56e06c898442ae0cdb0910ef
             PIN_MSG=85b3aee6687c1210417f360eac746fe3f196e44113fd438ebed828ab1cc8ab94
             PIN_README_DOORS=95c6ce07c824fce8f1e12e4c314adb7dcf4bfff531ac099102c8eea27f304b8b
             PIN_README_MAKERS=f16f06c4a66ee85c73d987b1a2f4435863f3b1b6819e364c5b9eeff06e215cc4
61,63c61,63  carry comment: "(32 door files, … banner door 5129's\n# round-1 and round-2 refusals among them; … round 14's or round 15's)"
87a88        + 0603d5745ad4046e…c4be8 exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-r2-5129.md evidence/doors/j6-2026-10-14 REFUSED
111,113c112,114  rows 44 -> 45; FIXED_NAMES + DOOR-J6-banner-r2-5129.md (46 names); N_CARRIED=48 -> 49 (45 fixed …, 34 under ED, 15 under EM)
126c127      "the banner names the banner door's earlier report" -> "the banner names door 5129's two reports"
349c350      evidence check 33 -> 34 under ED
```

`PIN_HANDOFF`, `PIN_RESOLVER`, `PIN_RULINGS13`, the 18 `CITES` and the other 44 carry rows are unchanged.

## The wrap at 78 with door 5133's fill

The fill is `evidence/doors/j6-2026-10-14/DOOR-J6-banner-5133.md`, run through the window's own `textwrap` rule:
- `names DOOR-J6-banner-5133: 0 | placeholder: 1 | fill already present: False`
- `lines 63 longest 78 bad [] fill on one line: True @: 0`

## Dry run

The dry run used a fresh clone of the stand-in (`git clone -q --no-hardlinks <L>/sj <L>/r15-dry`, then the origin URL and `insteadOf`; HEAD `850569f16`) and the real H. Inputs: `BANNER_DOOR=…/DOOR-EM1-banner-r2-5122.md` (the stand-in SAFE input) and `MAKER_R13` unchanged. The message was re-filled: `filled/land-msg-j6.standin-850569f16.txt`, `3eb31e661c583030`.

Result: `exit=0`. There are 49 `carried:` lines, each `pii []`. `<L>/r15-dry` porcelain is 0, and no `dry.*` temporary directory is left. The output with `carried:` lines omitted (`<S>` substituted):

```
  DRY RUN: origin https://github.com/librationhq/platform.git is rewritten by url.<base>.insteadOf to the stand-in <S>/4956/land/sj-remote.git; a real run refuses this
  DRY RUN: origin's push URL is the stand-in <S>/4956/land/sj-remote.git ; a real run refuses this
  provisional settings on the base: PS-1..PS-105, 105 rows, contiguous, no duplicate, no PS-106
  the state file on the base: 427 lines, below the cited :1729
  EM-1 on the base: its three entry headings and its landing note's heading once each; none of J6's 25 register headings; no entry 38
  rule 36: 18 cited lines open as cited, on main at this base
  merge: git merge-tree --merge-base=dc0adf8ee HEAD ef62f2a2f -> tree 81b84e709807, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md exchange/PROVISIONAL_SETTINGS.md packages/spine/triage/handoff.py
  exchange/CHECKER_CHANGES.md: 1 hunk; kept HEAD's side whole (14 lines) and the tip's whole (577 lines, plus its own joining blank line); dropped 0 lines; …
  exchange/PROVISIONAL_SETTINGS.md: 1 hunk; … HEAD's 202 lines + the tip's 16 over dc0adf8ee
  packages/spine/triage/handoff.py: 4 hunks; …
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  packages/spine/triage/handoff.py: the resolver's bytes are the pinned e09b151f7f7db6e0
  branch side over dc0adf8ee: 11 files: 5 at the tip's blob, 2 clean merges, 4 resolved
  register: J6's 25 headings once each
  migrations: 132, 0001-0132 contiguous; J6 adds none
  check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c
  staged: 60 paths = 11 branch-side + 49 carried records; no sealed path; the working tree equals the index
DRY RUN — nothing written. Would insert 64 banner lines + 1 blank (+65 -0) at fix_plan.md line 19, directly under the Now anchor, …
  longest line 78 chars; no line opens with a number, a list marker, a heading or a quote; no @; person-data [] for the banner and the entry
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-14 — product landing: …
DRY RUN — every refusal passed and the merge, the resolution, the carry and their checks held in a temporary clone (deleted); <clone> was not written
exit=0
```

**Diff against `runs/r14-dry-realH.txt`, the whole of it:**
```
47a48  >   carried: evidence/doors/j6-2026-10-14/DOOR-J6-banner-r2-5129.md  0603d5745ad4046e  pii []
57c58  README (doors) 99e1f9f7c41b8b88 -> 22fde550b485f103
72,74c73,75  README (makers) 93ca07b3b1da6b24 -> 09526b6a1e3775de; staged 59 = 11 + 48 -> 60 = 11 + 49; 61 banner lines + 1 (+62) -> 64 + 1 (+65)
76c77  last: "> binding." -> "> migration, no ledger row, no stranger-source binding."
```
The merge, the resolver, `PIN_HANDOFF`, the branch side, `check_source`, rule 36 and the state-file line are identical. The saved run is `runs/r15-dry-realH.txt`, 81 lines, `841b01553088afc8`.

## The nine controls on the final pins

Outputs are in `<L>/controls15/`. Each ends `exit=1` with the window's own string:
- **p1, message one word off** ("each changed" → "both changed"; `cmp` differs at line 7): `REFUSE: the message differs from the pinned bytes beyond its two fills`
- **p2, the new fixed row tampered by one byte** (`H_DRY` copy of the 45 rows + the two inputs, 47 files; a space appended to `DOOR-J6-banner-r2-5129.md`): `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-r2-5129.md in the hand's checkout is not the pinned bytes`
- **p3, a REFUSED row pinned SAFE** (`derive_4956.py refused-pinned-safe`, 2 diff lines): `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-J6-c-r4-5042.md does not end with its pinned last line`
- **n1, main `89416c7b7`**: `REFUSE: main's last migration is 0129, not the appeals' 0132, so this is not J6's turn`
- **n2, no AC-10 rows** (`ba1340cc5`): `REFUSE: main's provisional settings are not PS-1..PS-105 (highest 103, missing [104, 105], duplicate [], PS-106 absent): …`
- **n3, PS-106 taken** (`83f75b1f6`): `REFUSE: main's provisional settings are not PS-1..PS-105 (highest 106, missing [], duplicate [], PS-106 present): …`
- **n4, banner names the input** (`DOOR-J6-a-r9-5040.md`, ends SAFE, named once): `REFUSE: the banner already names DOOR-J6-a-r9-5040.md`
- **n5, basename collision** (`DOOR-J6-b-r8-5041.md`, ends SAFE, named 0 times): `REFUSE: DOOR-J6-b-r8-5041.md would overwrite a carried file`
- **n6, state file reaches `:1729`** (`controls14/longstate`, `24084052d`, porcelain 0): `REFUSE: main's copy of the state file reaches the cited lines (1800 lines; the texts cite :1729)`

The n1–n3 and n6 messages were re-filled by `fill_4956.py` for each base. Each passed the window's message check (which runs before `cd`), so each maps back to `PIN_MSG`.

## check_landing, trailers, guard, quotes, SUMS

- **check_landing.** `PYTHONDONTWRITEBYTECODE=1 python3 -P H/evals/check_landing.py --message <L>/controls15/msg-5133.txt` gave `exit=0`, recorded to `runs/check-landing-r15.txt` without a pipe. The copy was filled with `89416c7b7` and the 5133 path, each once, with 0 `__` left.
- **Trailers.** `git interpret-trailers --parse` gives `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The message is 76 lines, and its last blank line is 73.
- **The guard** (main's `pii.py`, plus SSH, account-name, receipt-shape and digest-line scans):
  - message (filled): raw `['email']`, net `[]` once the trailer's attribution address is set aside;
  - banner (5133 fill, wrapped), entry and both READMEs (filled): raw `[]`, net `[]`;
  - all five texts: 0 SSH spellings, 0 account name, 0 receipt runs, 0 digest lines;
  - **the 45 rows**: 0 raw-dirty, 0 net-dirty and 0 SSH spellings. 16 files carry the account name, the disclosed existing class (6 doors + 10 makers, counted, not printed). There are 3 receipt-shaped runs, all in rows carried since round 11 (`DOOR-J6-a-r3-5040.md`, `DOOR-J6-b-64b.md`, `DOOR-J6-b-r3-5041.md`); each is identifier-shaped (two CamelCase class names and one `test_…` name). There are 0 digest lines;
  - `MAKER_R13`: raw `[]`, 0 SSH spellings.
- **Quotes** (`quotes_4956.py`): `checked 24 failures []`, then `round-14 quotes checked 22 failures []`, then `round-15 quotes checked 9 failures [] lines [121, 131, 133, 137, 140, 142, 144, 3, 3]`. The round-15 spans were each read by `sed -n` at those lines, as pasted above. Occurrences (message, banner, entry, doors README, makers README): B1 `[1, 1, 0, 1, 0]`; A1–A6 `[1, 0, 0, 0, 0]` each; the two heading phrases `[0, 0, 0, 1, 0]` each.
- **SUMS.** `python3 -I -B <L>/sums_4956.py` gave `34 rows`, and a Python recompute gave `rows 34 failing []`.

## Files changed in `<L>` (lines, sha256 first 16 hex)

| file | lines | sha16 |
|---|---|---|
| `free-tree-window-j6.sh` | 441 | `3d3ce3b61b9ced94` |
| `free-tree-window-j6.template.sh` | 380 | `19ff70ee0e684db9` |
| `land-msg-j6.txt` | 76 | `85b3aee6687c1210` |
| `banner-j6.txt` | 1 | `95066b0d7a909d83` |
| `log-entry-landing-j6.txt` | 6 | `d9c701b463fa9146` |
| `README-doors-j6.md` | 77 | `95c6ce07c824fce8` |
| `README-makers-j6.md` | 44 | `f16f06c4a66ee85c` |
| `carry-fixed.txt` | 45 | `51100deaf77184a1` |
| `SUMS-j6.txt` | 34 | `3e78dc53b6c76dd8` |
| `carry_4956.py` | 28 | `d196ee829dee94cc` |
| `readmes_4956.py` | 148 | `506498e2c88ea42c` |
| `quotes_4956.py` | 79 | `b681194c37fc20e9` |
| `sums_4956.py` | 10 | `2e40241ca66ee5b0` |
| `edit_r15.py` (new) | 102 | `5d7ff6f77ec7c603` |
| `filled/land-msg-j6.standin-850569f16.txt` | 76 | `3eb31e661c583030` |
| `controls15/window-refused-pinned-safe.sh` (new) | 441 | `5d9b373909e83ff1` |
| `runs/r15-dry-realH.txt` (new) | 81 | `841b01553088afc8` |
| `r15-window.diff` (new) | 50 | `38aa757fc155f6db` |

Also new: the rest of `controls15/` (nine outputs and the filled messages), `runs/check-landing-r15.txt`, `<L>/r15-dry` (the clone) and `<L>/r14/` (the snapshot). Deleted: `controls14/.txt`.

## What the brief asked that I did not do, slips, and what is not established

- **Not done:**
  - No real window run and no module, as bounded.
  - The SessionStart re-orientation hook asked for a file under H's `.claude/.oriented/`. I wrote nothing in H, per the bounds.
- **Slip:** my first SUMS check, `shasum -a 256 -c <L>/SUMS-j6.txt`, ran from a directory where SUMS's relative paths do not resolve, and printed 69 non-OK lines. The Python recompute from `<L>` is the verdict: 34 rows, 0 failing.
- **Not established:**
  - That door 5133 signs. Its report does not exist yet. The window will refuse it unless it ends SAFE, and the banner names it 0 times.
  - The "287 files" figure on main was not re-measured (no fetch).
  - The real main at J6's turn.

## Revert

The package only. Restore round 14 with `cp -p <L>/r14/banner-j6.txt <L>/r14/carry_4956.py <L>/r14/carry-fixed.txt <L>/r14/derive_4956.py <L>/r14/free-tree-window-j6.sh <L>/r14/free-tree-window-j6.template.sh <L>/r14/land-msg-j6.txt <L>/r14/log-entry-landing-j6.txt <L>/r14/pin_4956.py <L>/r14/README-doors-j6.md <L>/r14/README-makers-j6.md <L>/r14/readmes_4956.py <L>/r14/resolve_4956.py <L>/r14/sums_4956.py <L>/r14/SUMS-j6.txt <L>/r14/quotes_4956.py <L>/`, then re-fill the stand-in message with `fill_4956.py 850569f16 DOOR-EM1-banner-r2-5122.md <L>/filled/land-msg-j6.standin-850569f16.txt`. The deleted stray file is not restorable; its whole content is quoted under A4.

## Branch sha pushed

None. Nothing was pushed, and W stays at `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`.

