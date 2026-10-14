*Saved verbatim by the orchestrating hand from maker 5021's round-15 SubagentHandback message (AC-10's ninth cut on records door 5127's and the CI door's B1: six cited reports carried as fixed rows, the banner door's report carried at run time with a README row, the doors README's line 3 in the true form, every 'not on main' said of door 5120's reports corrected, #331's two refusals named by heading, 5127's A2/A4/A5/A7 taken; the dry run exit 0 on a fresh shared clone of the base with a stand-in input; eight controls refusing; four matters for the hand's word; two slips disclosed and cleaned; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:26 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's word on the four matters: (1) the basename-collision refusal is the binding early guard and the older line stays as it is; (2) the carried-path fill is the shape every later unit uses; (3) the :1729 cite stands; (4) the left advisories of records door 5127 and the CI door are named by heading in round 15b, so §4.8b's sentence is in the texts before door 5128 reads them.*

MAKER 5021 — AC-10 round 15: the ninth cut, which cures the B1 that records door 5127 and the CI door raised on PR #331

The ninth cut is built in `<L>`. The dry run on a fresh shared clone of `<L>/clone` on `main` exits 0 with the real `gh`, and all eight controls refuse as they should. The CI-door report was pinned after its 08:12 change.

Decisions for you:
- **The early banner-input refusal can no longer fire.** Its line is unchanged, but the texts now name door 5120's reports by their carried path, never the `floors/` path, so a 5120 report as input is refused by a new basename check instead.
- **The banner's fill is now the carried path**, not the `floors/` path.
- **The banner and the entry cite batch item 9's line.** I added it only because the banner would not wrap otherwise.
- **I did not list records door 5127's or the CI door's advisories as taken or left.**

All four are detailed under "Changes beyond the letter" and "Not done" below.

Nothing was pushed or fetched, there were no `gh` writes, and nothing was written in H. The branch did not move. I spawned no agents.

Clock: 08:06:49 to 08:23:36 IST, 2026-10-14, by `date`.
Abbreviations: `<S>` is the scratchpad, `<L>` = `<S>/5021/land`, `<H>` is the hand's worktree (read only), `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`, `ED` = `evidence/doors/ac10-2026-10-13/`.

## Tip and state
- **The branch.** `<W>` HEAD is `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain (`--ignored`) is 0, and the origin ref is the same sha.
- **The hand's clone `<L>/clone`.** `git rev-parse main` gives `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`. It is checked out on the gate's land branch at `9e5482f05`, and I used neither that branch nor that commit. Every throwaway was cloned with `-b main`.
  - Its porcelain (`--ignored`) is 25 at my first read and 25 at close.
  - I read it only, with `--no-optional-locks` on every status read.
- **H:** porcelain 0 at close.
- **Round 14b kept** as `<L>/round14b/`: the five texts, the window, SUMS, `filled/` and `dryrun14b/`.
- **Both refusals were read whole:** `<F>/DOOR-AC10-records-5127.md` (373 lines) and `<F>/DOOR-CI-331-libration-door.md` (161 lines).

## The CI-door file correction
- I pinned it once, after the correction.
- At 08:09:13 and again at 08:12:52 it read sha256 `ab86a93160f1088f1f226879d8404d745f23935e3ad62528a0fa19381af410bc`, mtime `08:08:54`.
- Its last line is `RECORDS REFUSED`, its last bytes are `RECORDS REFUSED\n`, and there is no trailing blank line.
- Its header discloses both cuts: the ten-digit id removed, and "that trailing blank line is dropped".
- At 08:23:14 all 29 fixed rows still matched H (`29 ok`).

## The six reports carried as fixed rows, measured from H

| file | sha256 | lines | last line | guard raw / net | account-name occurrences |
|---|---|---|---|---|---|
| `DOOR-AC10-banner-5120.md` | `df19d45bb46d69649c2e1b6611254892cb89163498606843b97c49b3f055eb59` | 228 | REFUSED | [] / [] | 0 |
| `DOOR-AC10-banner-r2-5120.md` | `7faaba59fa5347347199e12d280f6feceaba045f80c4588d03c0a54676fe2380` | 160 | SAFE | [] / [] | 0 |
| `DOOR-AC10-banner-r3-5120.md` | `9576418563adfaf681c4da2c7883f42d00f1434df6a8082e871c52343bbc847f` | 163 | REFUSED | [] / [] | 0 |
| `DOOR-AC10-banner-r4-5120.md` | `60598fb60c76bb319af18e056fb4109c93e68e102413476c19e9dd5c3449c326` | 167 | SAFE | [] / [] | 0 |
| `DOOR-AC10-records-5127.md` | `e31d3179458092b084f2d67f649b4bd03af0d9e7b648dc1cc41abda964e2ac79` | 373 | REFUSED | [] / [] | 0 |
| `DOOR-CI-331-libration-door.md` | `ab86a93160f1088f1f226879d8404d745f23935e3ad62528a0fa19381af410bc` | 161 | RECORDS REFUSED | [] / [] | 0 |

- Each sha16 matches the brief's figure, where the brief gave one.
- The guard is main's `packages/spine/pii.py`: blob `f1fca34e`, copied to `<S>/5021/r15/guard/` and run with `python3 -I -B`.
- **Door 5075's original round 8 stays not carried.** It is `7df9dcfc3189b435…`, 122 lines, and the guard gives raw `['email']` and net `['email']` from its literal SSH spellings.
- `CARRY_FIXED` goes from 23 to 29 rows.

## Source lines, pasted (`sed -n`)
- `STATE-2026-10-11.md:1729` (batch item 9): `- *(22:14 IST) **Added to his next batch — item 9, the register's numbering:** entries keep the headings their branches carry …`
- `DOOR-CI-331-libration-door.md:72`: `**B1, BLOCKING.**`
- `DOOR-CI-331-libration-door.md:74`: `- **Claim:** "The landing carries the reports its words cite."`
- `DOOR-AC10-records-5127.md:323`: `## BLOCKING`
- `DOOR-AC10-records-5127.md:325`: `**B1. \`evidence/doors/ac10-2026-10-13/README.md:3\` states something the same commit's bytes contradict: "The landing carries the reports its words cite."** The commit itself …`
- `DOOR-AC10-banner-5120.md:212`: `  - The guard gives \`[]\` for it. The class exists on main already: 288 files under \`evidence/\` at \`659efeedd\` …`
- `:165` of round 1, and `:126` and `:136` of round 3, are as quoted in round 14.

**How the edits were made.** The texts edit is `<L>/edit_r15_texts.py` (95 lines, sha16 `7ad78c9fdebe7d5a`). It reads every heading from its file at runtime and asserts the `## BLOCKING`, `:72` and `:74` lines.

## Each change, before → after
**Banner**
- **A2.**
  - Before: "the register entry is 33, because"
  - After: "the register entry is numbered 33 at landing by the hand (batch item 9, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729`), because"
  - The path is added for the wrap reason given under "Changes beyond the letter".
- **A4.**
  - Before: "Every door report of rounds one to eight is carried with this landing under rule 38, the three refusals as history"
  - After: "Every report of the two code doors' rounds one to eight is carried with this landing under rule 38, door 5075's round eight as its re-issue 8b and the three refusals as history"
- **The banner door.**
  - Before: "the banner door's report is `__BANNER_DOOR__`, a file not on main. The banner door, door 5120, refused in its round one (`exchange/…/floors/DOOR-AC10-banner-5120.md`, a file not on main),"
  - After: "the banner door's report on this cut is `__BANNER_DOOR__`, carried at run time. The earlier banner door, door 5120, refused in its round one (`DOOR-AC10-banner-5120.md`, carried under `evidence/doors/ac10-2026-10-13/`),"
- **Rounds two and three:** each "(`exchange/…/floors/DOOR-AC10-banner-rN-5120.md`, a file not on main)" becomes "(`DOOR-AC10-banner-rN-5120.md`, carried under `evidence/doors/ac10-2026-10-13/`)".
- **Added before "Of its advisories":** "Its round four (`DOOR-AC10-banner-r4-5120.md`, carried under `evidence/doors/ac10-2026-10-13/`) was SAFE on the eighth cut."
- **Added after the advisories sentence:** "PR #331, the eighth cut, gate GREEN, was refused by the CI door `libration-door[bot]` and by records door 5127 and closed; their reports are carried under `evidence/doors/ac10-2026-10-13/`: the CI door's (`DOOR-CI-331-libration-door.md`) in its own heading, “B1, BLOCKING.”, with its claim line, “Claim: "The landing carries the reports its words cite."”; records door 5127's (`DOOR-AC10-records-5127.md`) in its own heading, “B1. `evidence/doors/ac10-2026-10-13/README.md:3` states something the same commit's bytes contradict: "The landing carries the reports its words cite."”"
- **Quoting.** The outer marks are curly because both headings contain straight quotes. As with every earlier heading, the `**` markup is not inside the quote.

**Message**
- **Line 45.**
  - Before: "…the banner names its report. That report and door 5075's original round 8 stay in the hand's records, files not on main. The banner door, door 5120, refused in its round 1 (…floors/DOOR-AC10-banner-5120.md, a file not on main), …"
  - After: "The banner door that built none of this read these texts before the window; the banner names its report, which the window carries under evidence/doors/ac10-2026-10-13/. Door 5075's original round 8 stays in the hand's records, a file not on main, because the person-data guard reads its literal SSH spellings as an email address; its re-issue 8b is carried. The earlier banner door, door 5120, refused in its round 1 (DOOR-AC10-banner-5120.md, carried under evidence/doors/ac10-2026-10-13/), …"
  - Rounds 2 and 3 change in the same form. "Its round 4 (DOOR-AC10-banner-r4-5120.md, carried under evidence/doors/ac10-2026-10-13/) was SAFE on the eighth cut." is added.
  - The #331 sentence is added in the message's register, with plain paths and line cites (:72), (:74), (:325).
- **The records list.**
  - Doors: "…all sixteen door reports …, and README.md;" becomes "evidence/doors/ac10-2026-10-13/: twenty-three reports and README.md: all sixteen door reports of rounds 1 to 8 by both code doors (…); door 5120's four (DOOR-AC10-banner-5120.md, then DOOR-AC10-banner-rN-5120.md for rounds 2 to 4); the two refusals of PR #331 (DOOR-AC10-records-5127.md and DOOR-CI-331-libration-door.md); and the banner door's report on this cut, carried at run time;".
  - Makers: the line becomes "seven reports and README.md: …".
- **The refusals.**
  - Before: "Three reports refused and are carried as history: door 5074's rounds 1 and 7, and door 5075's round 2."
  - After: "Of the code doors' sixteen, three refused and are carried as history: …; door 5120's rounds 1 and 3 and PR #331's two reports refused and are carried as history too."
- **The count.**
  - Before: "these twenty-five"
  - After: "these thirty-two (twenty-three reports and a README in the doors directory, seven reports and a README in the makers directory)"
- **The advisories bullet:** "the banner door's round-2 A2" becomes "banner door 5120's round-2 A2", because "the banner door" now means door 5128.
- **Size:** 74 lines; the last blank line is line 71.

**Entry**
- **A2.**
  - Before: "The register entry is numbered 33 (HARDENER-1 holds 32),"
  - After: "The register entry is numbered 33 at landing by the hand (batch item 9, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729`; HARDENER-1 holds 32),"
- **A4 and the carry.**
  - Before: "Under rule 38 every door report of rounds 1 to 8 is carried under `evidence/doors/ac10-2026-10-13/`, the three refusals as history, and maker 5021's reports of rounds 3 to 9 under `evidence/makers/ac10-2026-10-13/`; the banner door's report is named in the banner, a file not on main."
  - After: "Under rule 38 every report of the two code doors' rounds 1 to 8 is carried under `evidence/doors/ac10-2026-10-13/`, door 5075's round 8 as its re-issue 8b and the three refusals as history, with door 5120's four reports, PR #331's two refusals and the banner door's report on this cut, which the banner names and the window carries at run time; maker 5021's reports of rounds 3 to 9 are carried under `evidence/makers/ac10-2026-10-13/`."

**Doors README**
- **Line 3, the sentence both doors refused.**
  - Before: "…copies this file and the sixteen reports into the landing clone. The landing carries the reports its words cite."
  - After: "…copies this file and twenty-three reports into the landing clone: the two code doors' sixteen, door 5120's four, the two refusals of PR #331, and, at run time, the banner door's report on this cut. Not carried, though the texts cite them: door 5075's original round 8, because the person-data guard reads its literal SSH spellings as an email address (its re-issue 8b is carried); the maker's reports the makers README lists as not carried; and the hand's state-note lines, because they are a working record that main's copy of that file predates."
- **"What these files are."** It now says the door reports are the two code doors' rounds 1 to 8, the banner doors' reports on the package, and #331's two refusals.
- **The refusals bullets.**
  - "Three reports refused…" becomes "Of the code doors' sixteen reports, three refused, …; Each of those refusals was cured…".
  - A new bullet: "Door 5120's rounds 1 and 3, and the two reports of PR #331, refused; they are carried as history too. The banner door's report on this cut, carried at run time, ends SAFE."
- **The checks:** "The window checks each of the twenty-two pinned reports against its sha256, its last line and `cmp`, and the banner door's report against its last line (SAFE) and `cmp`, printing its sha256, before it stages them."
- **The table gains seven rows:** the four 5120 reports, with the fifth to eighth cut each judged; 5127 ("PR #331: the eighth cut landed as `9e5482f05`", REFUSED); the CI door ("PR #331", `RECORDS REFUSED`); and `| \`__BANNER_NAME__\` | the banner door, carried at run time | this cut's landing texts, before the window | SAFE | \`__BANNER_SHA16__\` |`.
- **What a reader may conclude.**
  - Before: "These are checks on the maker's branch …, not on the landing commit."
  - After: "None of these is a check on this landing's commit." It then names what each group read.
- **The guard paragraph.**
  - "fifteen of the sixteen" becomes "twenty-one of the twenty-two pinned reports (the code doors' sixteen, door 5120's four and PR #331's two)".
  - The window's guard sentence adds "the banner door's report among them".

**Makers README**
- **B2 / A5, `:32`.**
  - Before: "rounds 10 to 12 (the package's fourth to sixth cuts). They are at … in the hand's checkout, files not on main."
  - After: "rounds 10 to 15, 13b and 14b among them (the package's fourth to ninth cuts). They are in the hand's records at `exchange/session-2026-10-11-claude/floors/`, files not on main."
  - In `<F>` today: round 1 (`M-AC10-5021-report.md`), round 2, and rounds 10, 11, 12, 13, 13b, 14 and 14b. Round 15 is this report.
- **A5, `:35`:** "…288 files under `evidence/` at `659efeedd` that carry it" gains "(`DOOR-AC10-banner-5120.md:212`, carried under `evidence/doors/ac10-2026-10-13/`)".

## Unchanged, as you directed
The order sentence, the R-1 refusal, the early banner-input refusal line, and everything door 5120's round 4 signed are unchanged. `DOOR-AC10-banner-5128` appears 0 times in all five texts.

## Changes beyond the letter of the brief, each needed
1. **The banner's `__BANNER_DOOR__` fill is now the carried path** (`$ED/<basename>`), not the `floors/` path. That is STAGING-1's fill, and the report now lands there. The window passes `"$ED/$BD"` to the banner step.
2. **A new early refusal on basename collision.** Because the texts now name door 5120's reports by carried basename, the unchanged early line (a `floors/`-path grep) no longer matches any of them. The new line refuses an input whose basename is already a fixed row, before any write: `! grep -qF -- "/$BD " <<< "$CARRY_FIXED" || { echo "REFUSE: $BD is already a carried record; …"; exit 1; }`. Without it, r2 or r4 as input would be copied over its own fixed row, and the count check would refuse late, after the merge.
3. **The placeholder check excludes the doors README.** In its place, a line refuses unless that README's placeholders are exactly `__BANNER_NAME__` and `__BANNER_SHA16__`, once each.
4. **H_DRY**, J6's two lines, which the new control needs: honoured only under `DRY_RUN`, and a real run refuses it.
5. **The `:1729` path in the banner and the entry.** With your bare form "(batch item 9)", the banner wrapped with a line opening "> 5074 in `…`" under every fill. I searched variants: the path variant gives 0 bad lines and answers 5127's A2 note that "no text cites it". The other clean variant added words ("of the hand's record").

## The window diff (round 14b → 15; the file goes from 311 to 350 lines; saved at `<L>/dryrun15/free-tree-window-ac10.sh.r14b-to-r15.diff`)
- **Header.** The carried set is restated: the two code doors' rounds 1 to 8, door 5120's four, #331's two refusals, the maker's 3 to 9 and the banner door's report at run time. "rounds 7 to 15" replaces "7 to 14". A Round 15 line is added.
- **Pins:**
  - `PIN_BANNER=412ffc14f61a213e305a1541b89260700c1bbf8f5b1ce5982b244b641ea360f0`
  - `PIN_LOGENTRY=7cb0d226bce9a9c0885af949afc55012c93a5e16c8312bd0a104571ef4bbe9d0`
  - `PIN_MSG=6f4f7c273c97b1851edb2056a0eefd6936b4b150b0060c23d98c407c3ca07038`
  - `PIN_README_DOORS=600efb145dda931558fbeb243a49ca2428f6e3bf164b68f119704efa69f2ebc0`
  - `PIN_README_MAKERS=93080d5c750127b2b1d83403bd7bd0c0b59767a1eeb224a753876353db5afbb4`
  - The resolver and rulings pins are unchanged.
- **`CARRY_FIXED`** gains the six rows in the table above, after `DOOR-AC10-b-r8b-5075.md`, each `$ED` with its last line. "RECORDS REFUSED" is read whole as `last`.
- **After `DRY_RUN=`:** the two H_DRY lines.
- **After the unchanged early refusal:** `BD="$(basename "$BANNER_DOOR")"` and the collision refusal.
- **The placeholder lines**, as described above.
- **The carry block.**
  - It copies the fixed rows, then `cp "$H/$BANNER_DOOR" "$WORK/$ED/$BD"` and `SB16=…`.
  - Python fills the README into `mktemp "$L/readme-doors-filled.XXXXXX"`. It requires each placeholder exactly once and the basename and sha absent, and maps the filled text back to the template and its pin.
  - It copies that into `$ED/README.md` and the makers README as pinned.
  - It then runs `cmp` on every fixed row, `cmp` on the banner report, the banner report's tail SAFE, and `cmp` on the filled and pinned READMEs.
  - It removes the temp file and echoes "carried at run time: …".
- **The counts.** `if (len(evidence), len(ev_d), len(ev_m)) != (32, 24, 8): refuse(…)` replaces `!= 25`. The staged line names the split.
- **The banner step's fill argument** is `"$ED/$BD"`.
- `bash -n` gives exit 0.

## The dry run (`<L>/dryrun15/dry-run-89416c7b7.txt`)
- **Setup.** `git clone -q --shared -b main <L>/clone <L>/dry15`: HEAD `89416c7b7`, on `main`, tip `commit`, `ls-remote origin refs/heads/main` `89416c7b7`, porcelain 0.
- **The banner input** is a stand-in: `exchange/session-2026-10-11-claude/floors/DOOR-AC2-a-r4-5058.md`. It ends SAFE, the guard gives net [], it has 0 account-name occurrences, and it is not named in the banner (count 0).
  - Door 5074's round 8, the round-14 stand-in, is now a fixed row, so the collision line refuses it.
- **Result:** `window exit 0`, 189 lines. The `:172` open-PR read with the real `gh` passed silently, which means 0 open PRs.
- **Diff against round 14b's dry run, with the banner's `+> ` lines left out** (44 lines, at `dryrun15/diff-vs-14b.txt`):
```
12a13,14
>   doors README filled: __BANNER_NAME__ = DOOR-AC2-a-r4-5058.md, __BANNER_SHA16__ = b14a1904113785e9; it maps back to its pin
>   carried at run time: evidence/doors/ac10-2026-10-13/DOOR-AC2-a-r4-5058.md  b14a1904113785e9  ends SAFE
48c50,57  (+ the six fixed rows and the stand-in, each "pii []" with its "ends"; the doors README 697da6ff944808d5 → 755393b3aa3f7a0c, the filled copy)
>   carried: …/DOOR-AC10-banner-5120.md  df19d45bb46d6964  pii []  ends REFUSED
>   carried: …/DOOR-AC10-banner-r2-5120.md  7faaba59fa534734  pii []  ends SAFE
>   carried: …/DOOR-AC10-banner-r3-5120.md  9576418563adfaf6  pii []  ends REFUSED
>   carried: …/DOOR-AC10-banner-r4-5120.md  60598fb60c76bb31  pii []  ends SAFE
>   carried: …/DOOR-AC10-records-5127.md  e31d3179458092b0  pii []  ends REFUSED
>   carried: …/DOOR-AC2-a-r4-5058.md  b14a1904113785e9  pii []  ends SAFE
>   carried: …/DOOR-CI-331-libration-door.md  ab86a93160f1088f  pii []  ends RECORDS REFUSED
56,58c65,67
>   carried: evidence/makers/ac10-2026-10-13/README.md  93080d5c750127b2  pii []
>   staged: 51 paths = 19 branch-side + 32 carried records (24 under evidence/doors/ac10-2026-10-13: 22 fixed reports, the banner door's and the README; 8 under evidence/makers/ac10-2026-10-13: 7 reports and the README); the working tree equals the index
>   banner inserted … (99 lines + 1 blank, longest 78; …)
61,63c70,72
>   fix_plan: +100 -0   log: +6 -0   (removed must be 0)
>   residue: 53 lines (the staged branch-side files and carried records + fix_plan + log), as expected
>   inserted bytes: fix_plan.md block sha256 498aff21019a2e85, log entry sha256 1ffcfb33231151e6
(+ the two index lines, the @@ -18,0 +19,100 header, and the entry's paragraph and Basis line)
```
  - Everything else is round 14b's, verbatim: origin and push; "rule 36: 17 cited lines"; the resolver's 1/1/4 with `anchor: … 107,`; archmap; 16 "= tip's blob"; the register prefix (196398 bytes; 246 lines, 58751 bytes); "110 over 130"; "65 keys"; the 23 earlier carried lines; and the DRY RUN line.
- **A baseline through H_DRY.** The dry run through an unmodified H_DRY stand-in (`<S>/5021/r15/hdry`, the 29 fixed sources plus the stand-in, copied from H) exits 0. With its one added first line ("DRY RUN: the reports are read from the stand-in <S>/5021/r15/hdry") set aside, it is byte-identical to the plain dry run (`diff` 0).

## Controls (`<L>/dryrun15/`); each refused before any write, and each clone showed porcelain 0 after

| # | control | exit | output |
|---|---|---|---|
| 1 | pin-off: round 14b's window against the new texts | 1 | `REFUSE: the banner is not the pinned bytes` |
| 2 | pin-off: round 14b's filled message against the new window | 1 | `REFUSE: the message differs from the pinned bytes beyond its base sha` |
| 3 | a `## 32a` base (`08bf63398`, a `-b main` shared clone plus one commit by `control@example.edu`) | 1 | the origin and push lines, then `REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1` |
| 4 | a base before RULINGS-1 (stand-a, `659efeedd`) | 1 | the origin and push lines, then `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)` |
| 5 | the R-1 control (`7ff37ae5b`, a fictional `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` committed) | 1 | the origin and push lines, then `REFUSE: main already holds R-1's records (exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md): the texts say R-1 is held` |
| 6 | banner input `floors/DOOR-AC10-banner-r2-5120.md` | 1 | `REFUSE: DOOR-AC10-banner-r2-5120.md is already a carried record; the banner door's report on this cut must be a new one`, the first and only line |
| 7 | **new:** H_DRY with `DOOR-AC10-banner-r2-5120.md` given one byte (`printf ' '`; 19543 bytes against H's 19542) | 1 | `  DRY RUN: the reports are read from the stand-in <S>/5021/r15/hdry`, then `REFUSE: exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md in the hand's checkout is not the pinned bytes` |
| 8 | H_DRY without `DRY_RUN` | 1 | `REFUSE: H_DRY is a dry-run switch only` |

- **Control 6 refuses by the new collision line, not the unchanged early one.** The banner no longer holds any `floors/` path.
- **Cleanup.** The six throwaways (`dry15`, `c15-32a`, `c15-32a-run`, `c15-r1`, `c15-r1-run`, `c15-pre329`) and the H_DRY stand-in were deleted with `rm -rf`, exit 0. No `dry.*` or `readme-doors-filled.*` file is left.

## Checks
- **`check_landing.py`.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <dry15>/evals/check_landing.py --message <L>/dryrun15/land-msg-ac10.filled-89416c7b7.txt` uses main's bytes. It gives exit 0 and prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — the sixteen floors' lists stand as ratified; AC-10 is the tenth, exchange/MERGED_FLOORS_PRO…".
- **`git interpret-trailers --parse`**, run unpiped, gives exit 0 and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`.
- **The guard** (main's):
  - banner with the 5128 fill, wrapped: raw [] net [];
  - message: raw `['email']`, net [];
  - entry [], doors README [], makers README [];
  - the 29 fixed rows: net [] for all 29. Raw is non-empty only for `DOOR-AC10-b-r7-5075.md` and `M-AC10-5021-round7-report.md`, the trailer address.
- **Wrap at 78.** With the 5128 fill `evidence/doors/ac10-2026-10-13/DOOR-AC10-banner-5128.md` and with the stand-in fill, each gives "99 lines, longest 78, bad 0". The rule is digit, list marker, heading, quote and fence at a line start.
- **Every new quoted span is verbatim.** The banner and the message each have 5 new spans and none removed. Each is in its source line once the `**`/`- ` markup is stripped:
  - “B1, BLOCKING.” (CI `:72`);
  - “Claim: "The landing carries the reports its words cite."” (CI `:74`);
  - “B1. `evidence/doors/ac10-2026-10-13/README.md:3` states … cite."” (5127 `:325`);
  - the two nested straight spans.
  - The entry and both READMEs have no new spans.

## Files (in `<L>`): sha256, lines and bytes
| file | sha256 | lines | bytes |
|---|---|---|---|
| `land-msg-ac10.txt` = `filled/` | `6f4f7c273c97b1851edb2056a0eefd6936b4b150b0060c23d98c407c3ca07038` | 74 | 17787 |
| `banner-ac10.txt` = `filled/` | `412ffc14f61a213e305a1541b89260700c1bbf8f5b1ce5982b244b641ea360f0` | 1 | 7069 |
| `log-entry-landing-ac10.txt` | `7cb0d226bce9a9c0885af949afc55012c93a5e16c8312bd0a104571ef4bbe9d0` | 6 | 3355 |
| `README-doors-ac10.md` = `filled/` | `600efb145dda931558fbeb243a49ca2428f6e3bf164b68f119704efa69f2ebc0` | 62 | 9620 |
| `README-makers-ac10.md` = `filled/` | `93080d5c750127b2b1d83403bd7bd0c0b59767a1eeb224a753876353db5afbb4` | 37 | 4984 |
| `free-tree-window-ac10.sh` | `111ae237b0e55c8c9a8bd2195c774e739e0d54ce7d094cd39e38d770c76eece3` | 350 | 32973 |
| `SUMS-ac10.txt` | `3cf5a28c41ba0bccd83a57cacfee0f3144732013cf868078f1a0b5435f2fe957` | 61 | 9825 |
| `dryrun15/land-msg-ac10.filled-89416c7b7.txt` (the hand's `LANDMSG`) | `ffa10eb7e1a5d1b8486f5cf769d16c2886ed84558a689823dd356d3f4e4633fc` | 74 | 17784 |

- `cmp` of each `filled/` copy against its template gives 0 for all four.
- The resolver is unchanged at `84eeedcfaabfd557`.
- **SUMS (A7)** has 60 rows: 19 branch, 29 carried, 7 package and 5 filled.
  - The filled `LANDMSG` copy is now listed: `ffa10eb7…`, one row. So is the window: `111ae237…`, one row.
  - No branch row and no earlier carried row moved. The six new carried rows were added.
  - The header says the banner door's report is carried at run time, is not listed here, and has its sha printed by the window.

## Not done, and why
- **No list of #331's advisories as taken or left.** The brief named 5127's A2, A4, A5 and A7, and those are taken. These are not addressed in the texts:
  - 5127's A1 (counts beside doors' names), A3 (the dates) and A6;
  - the CI door's A3 (`outcome_unknown` stated unconditionally), A4 (the banner's "in the maker's runs … rounds five and six"; maker rounds 5 and 6 print "1000 rows"/OK) and A5 (the register's "eight `### 32 · round N` sub-headings" against nine; branch bytes, a register tail the window requires byte-equal to the tip, so a change needs a branch commit).
  - §4.8b asks the banner to say which lesser findings were not applied. Door 5128 may raise it. This is your call; I added nothing.
- **The message's line 38** ("Every report of rounds 1 to 8 is carried under evidence/doors/…, door 5075's round 8 as its re-issue 8b") was already true, so I left it.
- **`FILLED_DOORS` can leave a stray file.** It is a `mktemp` in `<L>`. If the window refuses between its creation and its `rm`, one `readme-doors-filled.*` file stays in the package directory. It is outside `<clone>` and harmless.

## Disclosed
- The dry run's banner input was a stand-in (`DOOR-AC2-a-r4-5058.md`, SAFE), as the brief allows. The hand's real run passes `floors/DOOR-AC10-banner-5128.md` once door 5128 signs.
- **Two slips in building the H_DRY stand-in, both cleaned.**
  - A zsh loop over an unsplit variable copied only one file.
  - The one-byte append then created a 1-byte new file named `DOOR-AC10-banner-r2-5120.md`. I listed it, deleted the stand-in directory and rebuilt it with a `while read` loop: 30 files, and `cmp` of the r2 copy against H gave 0.
  - Neither touched H.
- My first SUMS generator classified rows by line rather than by path. It asserted, stopped before writing, and was re-run.
- There was no `cd` in any chain, no shell variable named `path`, no fetch and no `gh` write.

## Revert
- `cp -p <L>/round14b/{banner-ac10.txt,land-msg-ac10.txt,log-entry-landing-ac10.txt,README-doors-ac10.md,README-makers-ac10.md,free-tree-window-ac10.sh,SUMS-ac10.txt} <L>/` and `cp -p <L>/round14b/filled/* <L>/filled/`.
- The branch has nothing to revert.

## Branch sha
Unchanged and not pushed: `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, equal to origin's ref.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
