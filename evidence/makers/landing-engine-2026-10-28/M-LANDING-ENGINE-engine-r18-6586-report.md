*Saved verbatim from the report of maker 6586 on the landing engine; nothing below this line is added or removed.*

#6586 MAKER — landing engine, round 18: the later reports named by kind with no count, and every count and universal about reports in the engine's own words measured over its whole population

Status: **COMPLETE**. Worker 6586, maker (Opus 5.5), under root 6319. I checked the brief's sha256 before reading it, and it matched. The start file records 2026-10-28T00:15:09Z; this report was written from 00:49Z. Every time here was read from the system clock.

Notation, so that no private path appears: `<H>` is the hand's checkout (I read its git objects and REC, its record folder `exchange/session-2026-10-11-claude/`, and wrote nothing there); `<T>` is the branch's worktree; `<S>` is my scratch directory; `<W>` is the campaign's reports root, and `<W>/6586/` holds this report, its `evidence/`, its `scripts/` and `prepared/`. `<E>`, root's ceremony folder, I read only (its dry land message, to see how the texts word their counts).

## 1. The tip, the branch and its one commit

- Tip built on: `90e1710663a2a7a679e924409e4b92f6ae146511`. At the start, `<T>` was on `claude/landing-engine-cure-6504` at that sha with 0 porcelain lines.
- Head: `fd3414acef626c9ce881294e4f06d09a5ed21274`, tree `e30c4223aeb1f1098697c86410464b903734c9c7`, parent `90e171066`. `git rev-list --count 90e171066..HEAD` printed `1`; porcelain after the commit `0`.
- Pushed: no. The brief says no push, so the branch sha pushed is none; root pushes. No pull request; nothing landed.
- Revert: `git revert fd3414acef626c9ce881294e4f06d09a5ed21274`.
- Disclosed: the head is my third form of the one commit, each made with `git commit --amend` over the same parent, none pushed, each now an unreferenced local object:
  - `bd4757fbb14f119d53e59c2de7f215cef32f3aee`: witness 3's literal grep found "three reports" inside the lane comment's "twenty-three reports", and the held-reports comment counted "each other report" as 41 where the other reports are 44. I wrote the lane count in digits and re-worded the held paragraph.
  - `6f1ece27ac11afaecc37874e2c053fb8bd38762a`: continuing the sweep after that commit, I measured two more register clauses false over their populations (the rebuild sentence, and maker 6511's clause on holding reports; section 3). I narrowed both.

## 2. The change: two files

`git diff --numstat 90e171066 <head>` printed `3	3	exchange/CHECKER_CHANGES.md` and `31	25	tools/landing/manifests/landing-engine.toml`.

| file at the head | lines | bytes | sha256 (16) | git blob (16) |
|---|---|---|---|---|
| `exchange/CHECKER_CHANGES.md` | 1184 | 310,042 | 5a09656a41e110e7 | c18dab312d416d7c |
| `tools/landing/manifests/landing-engine.toml` | 256 | 25,422 | 9e09fc51c1b1506a | 7fba504ad50e3431 |

The register's diff over `90e171066` has three hunks, `:1176`, `:1182` and `:1184`, all inside the engine's entry (heading at `:1170`).

### Each changed sentence, with old and new length (characters; `evidence/lengths.tsv`, `scripts/lengths_6586.py`)

| where (head) | what | old | new |
|---|---|---|---|
| register `:1176` | what the landing message and banner count: the door reports carried against those the manifest carries or holds, the signing door's among them | 310 | 360 |
| register `:1182` #0 | the rebuild sentence: names the carrying commit where the paragraph names a judged commit, but for maker 6470's ten commits | 197 | 342 |
| register `:1182` #9 | maker 6504's sentence: each ruling of the law lists | 269 | 288 |
| register `:1182` #10 | maker 6511's sentence: each report other than the code lane's two | 305 | 336 |
| register `:1182` #19 | maker 6566's sentence: the list names nine rulings; the verdicts of the held door reports it names by number; the bypass reason's clause | 1060 | 1133 |
| register `:1182` #22 | maker 6574's sentence: the reports written before `92355cdb2` that the record lacked | 824 | 851 |
| register `:1182` #24 | maker 6582's sentence: bounded at `90e171066`, no number | 420 | 425 |
| register `:1182` #25 | new: banner door 6585, its package and its last line | - | 92 |
| register `:1182` #26 | new: maker 6586's commit | - | 678 |
| register `:1182` #27 | the `.py` sentence: adds maker 6586's commit | 509 | 524 |
| register `:1182` #28-#30 | the later reports: two sentences become three, named by kind, no count | 737 | 885 |
| register `:1182` #31 | the lane sentence: adds door 6585 | 389 | 395 |
| register `:1184` | the Reversal cite `:230` becomes `:236` | 361 | 361 |
| manifest `:11-15` | the final maker: maker 6586's round-18 report | 504 | 504 |
| manifest `:16-25` (old `:16-23`) | the lane | 835 | 1108 |
| manifest `:26-31` (old `:24-28`) | the held reports | 556 | 621 |
| manifest `:32-35` (old `:29-31`) | the later reports | 340 | 439 |
| manifest `:39-41` | maker 6328's refresh | 237 | 268 |
| manifest `:139` | the largest saved maker report | 55 | 78 |
| manifest `:242` | decision row 1's disposition (typed) | 610 | 828 |

The typed `[records]` changes: `final_maker` (`:143`) names `M-LANDING-ENGINE-engine-r18-6586-report.md` with `sha256 = "at-dry"`, and two lane rows are added (`:166-167`), each pinned by its full sha256 and by no last line. Every other placement, field and decision row is unchanged; `not_carried` stays at 44 rows.

## 3. Witness 2: the sweep (`evidence/universals.tsv`)

`scripts/universals_6586.py` wrote 53 rows, each with its place at the head, the sentence named in my own words, its count or universal word, its population as measured, the evidence file, the verdict and, for a re-worded one, its lengths. It printed `rows 53 | re-worded 19 | true 30 | new 2 | not changed 2`. The two not changed are the title and the basis statement, whose universals are about landing texts, outside the brief's classes (door 6585 read them with the docstring's narrower words). Three rows marked TRUE rest partly on a measure I did not repeat; each says so in its verdict (the records parts' basis lines, #8's "the rest", and the 241 gloss under door 6578's A5 reading).

The measures are in `evidence/sweep-measures.txt` (`scripts/sweep_6586.py`), `evidence/e2-all-lane.txt`, `evidence/abspaths-all-lane.txt`, `evidence/lane-history.txt` and `evidence/rebuild-6470-trees.txt`. Main points:

- **The later reports (6585's B1).** Their kinds are this commit's maker's report, the signing door's, each review the CI door writes of the code pull request and of each records part (the dry makes 2 parts), and any report written after the commit that the manifest does not name. The register (#28-#30) and the manifest (`:32-35`) now say that reports are written after the commit, that neither text can give their verdicts or pin their bytes, which kinds are among them, and that the counts of reports above leave all of them out. The register adds what the texts count: they name the first two, count both among the four files the commit carries, count the signing door's among the door reports on the unit, and take in no CI review written after the commit (`texts.door_count` counts carried plus held door files).
- **Decision row 1 (6578's A7).** The old row's "each other report written before that pull request opens" was false for a report written after the commit and before the pull request, such as a disclosure door on the push. The row now says that each other report the manifest names follows in a records part or is held and named. A report other than the code lane's two that the manifest does not name sits in no pull request of the landing. The engine refuses `check`, `dry` and `run` while the hand's checkout holds such a report that the globs match (`checks.inputs`, called by `checks.pre` from `land` for all three; measured True). It holds whatever report precedes the code pull request.
- **"Saved in the header form above" (6585's A1).** Of the 23 lane saves, 19 open with the header form, the 2 CI reviews with that form naming the door and the pull request, and the 2 Codex-hand preparations with that hand's own line, which names it and the time of the save (`sweep-measures.txt`: forms 19, 2, 2, other 0). The comment now says exactly that.
- **The lane comment.** The old "the engine reports … whose bytes the screen finds clean: twenty-one" defined a set wider than the lane: 6401 and 5165 screen NEW 0 under worker 6509's screen and are held, and so are thirteen reports held for a private path. It now gives a property of each of the 23 rows. Each screens NEW 0 (`e2-all-lane.txt`, 23 of 23) and passes the person-data guard (23 of 23). Each puts the account's home only in the `<HOME>` form: five rows hold a path into the worktrees folder written from `<HOME>`, the token form ruling 287 sets. One row holds a placeholder home and a fixture home, and none holds the account's own home path (`abspaths-all-lane.txt`).
- **The held comment.** The old words were "every other engine report the hand holds, 41 of them". The signing door's report will also match the glob and is not held, and the other reports are 44, not 41. It now says each of the other 44 reports the glob matched at this commit is named not-carried and waits on the founder's word. Of them, 41 carry the reason each was held for: a path in 13, new words in 8, both in 20. The other 3 are those held earlier. The reasons' "new words" hold under the instrument of the round that held each report (door 6578's A3, for 5165).
- **Rulings.** "Each ruling the unit is built to" has no fixed population: the unit's files also name rulings 284, 288 and 28 for what the gate does or does not do. The list grew from 5 to 9 rulings at `c03dbb02a`, each cited (`sweep-measures.txt`), and the clause now says so. "The generated texts cite each ruling by number and line" was false for the docstring quotation the texts carry, which names rulings 279, 287 and 290 by number only. It is now limited to the law lists, whose 11 lines each carry a file:line cite.
- **The held verdicts.** Of the 22 held door reports, the paragraph names 15 by number, each with its verdict. 6401 appears only as one of two prechecks, and the 5146 and 5147 doors are not named. The clause now covers the ones it names by number.
- **The rebuild sentence (#0).** None of the trees of maker 6470's ten commits (`74eed48f2..88e1b8e93`, judged by precheck 6476) is carried by a rebuilt commit (10 of 10 carried 0), so "each commit a door judged before the rebuild is named by the rebuilt commit that carries its tree" was false for them. It is now limited, with them named as the exception.
- **Smaller counts.** Maker 6328's lane at `6afcdf417` named 17 reports, of which 15 are now held, so "seventeen" and "fifteen" replace "every" and "most". The largest saved maker report is maker 6481's at 56,949 bytes (26 maker saves), not 56,966. Maker 6574's "the reports the record lacked are now saved" is limited to those written before `92355cdb2`. Maker 6511's "holds back each report the screen does not clear" is limited to reports other than the code lane's two, which are never held.

**The sentences this report lists as holding of only part of what they spoke of, each re-worded** (the list the register's #26 points to): register `:1176` (the texts' door count), `:1182` #0, #9, #10, #19 (both clauses, and its bypass-reason clause), #22 and #24; manifest `:16-25` (lane), `:26-31` (held), `:39-41` (6328), `:139` (largest maker report) and `:242` (decision row 1). The later-reports sentences (register #28-#30, manifest `:32-35`) are 6585's B1 itself.

## 4. Each lane and not_carried change, with its screen counts (E2, E2-P)

`scripts/e2_6586.py` (maker 6582's, re-pointed) measured the two saves root made, at the tip's code with bytecode writing off (`evidence/e2.txt`). Each save's body below its header is byte-equal to its unit's final report (`True` for both).

| report | sha256 (16) | kind, agent, round | NEW | PRIOR | wider private-path lines | walled-path lines | iCloud lines | guard | last line | placed |
|---|---|---|---|---|---|---|---|---|---|---|
| `M-LANDING-ENGINE-engine-r17-6582-report.md` | d3547c57e90f169f | maker, 6582, 17 | 0 | 8 | 0 | 0 | 3 | passes | COMPLETE | lane |
| `DOOR-ENGINE-banner-r6-6585.md` | 9833bf7f1507a251 | door, 6585, 6 | 0 | 11 | 0 | 0 | 0 | passes | REFUSED | lane |

Result lines: 6582 `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0`; 6585 `FAILING HITS: 11 | by class: {'PRIOR': 11} | T1 0 T2 11 | messages 0`.

E2-P, by position only (`evidence/icloud-6582.txt`, `evidence/abspaths.txt`):
- 6582's three iCloud matches are the word in prose and a table header: no slash within 12 characters and no `~`, `/Users` or `Library` within 40.
- 6582's `~` and `/Users` are backticked words in a sentence about that check, and its `<HOME>` is the token form.
- 6585's `~` is the match operator in a quoted `awk` command, and its two `<HOME>` are the token form.

Neither names a private working path, so both go to the lane. No row was added to or removed from `not_carried`.

## 5. The witnesses, each with its verbatim result line

**1. The diff, the register and the cites** (`evidence/diff-names.txt`, `c3-head.txt`, `cites-head.txt`, `cites-old-entry.txt`).
- `git diff --name-only 90e171066 <head>` printed exactly `exchange/CHECKER_CHANGES.md` and `tools/landing/manifests/landing-engine.toml`.
- Append-only (`scripts/c3_6586.py`) printed `35ce008d8 prefix of H2: True`, `H2 addition: lines beginning '## ': 1 | U+00E2 count: 0` and `hunks (old, new): [('1176', '1176'), ('1182', '1182'), ('1184', '1184')] | all below 1170: True`.
- The cites witness (`scripts/cites_6586.py`, maker 6582's re-pointed; it adds maker 6586's span, door 6585's clause, the Reversal cite `:236`, a round-18 check that the later reports are named by kind with no number of them anywhere in the entry, and a check of the narrowed held-verdict clause) printed `RESULT: GREEN (0 failure(s))`. Run on the old entry at `90e171066` against the head's lines, it printed `RESULT: RED (7 failure(s))`, so its new checks bite.

**2. The sweep table:** section 3.

**3. The later-reports greps** (`evidence/grep-later-counts.txt`; the pattern is a number word or digits, then "report(s)", then "written", "come(s)" or "follow(s)" and "after", within one clause):
- `grep -c -i 'three reports': entry 0 manifest 0`
- `grep -c -i -E (a number of later reports): entry 0 manifest 0`
- control at `90e171066`: `three-reports entry 1 manifest 1; number pattern entry 1 manifest 1`

**4. `check` and `dry` against a stand-in origin** (`scripts/standin_6586.sh`, `scripts/eng_6586.py`, `scripts/witness_6586.sh`; `evidence/standin-head.txt`, `run-check-head.txt`, `run-dry-head.txt`). The stand-in printed `fd3414acef626c9ce881294e4f06d09a5ed21274	refs/heads/claude/landing-engine-5143` and `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main`. The hand copy `<S>/hand` is a `cp -p` of REC's 65 `*ENGINE*` files and its two CI saves, plus a provisional final-maker file (the save header naming maker 6586, one empty line, one word).

| command | verbatim result line | exit |
|---|---|---|
| check | `CHECK: every pre-merge refusal passed for LANDING-ENGINE on main at 7d9185ace; register entry 37 is next; nothing written` | 0 |
| dry | `PACKAGE c649def7c7ae7f7a — the texts are in <S>/out-head; the signing door's report must quote this line.` | 0 |

The PACKAGE is a stand-in figure. The dry console also printed `The code PR: its diff, measured as the CI door measures it, is 449,022 bytes, against the hand's 550,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 23 reports in 2 part(s).`

The rendered texts, screened by `scripts/texts_6586.py` (worker 6509's screen in `--textfile` mode; `evidence/texts-head.txt`):

| text | rows | NEW | private-reference lines | result line |
|---|---|---|---|---|
| land-msg.txt | 54 | 0 | 0 | `FAILING HITS: 18 \| by class: {'PRIOR': 18} \| T1 0 T2 18 \| messages 0` |
| banner.txt | 1 | 0 | 0 | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` |
| banner-wrapped.txt | 129 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| log-entry.txt | 3 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| README-doors.md | 9 | 0 | 0 | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` |
| README-makers.md | 9 | 0 | 0 | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` |
| README-records-1-doors.md | 16 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| README-records-1-makers.md | 17 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| README-records-2-doors.md | 9 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| README-records-2-makers.md | 9 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |

Total line: `totals by class: {'PRIOR': 59} | NEW 0`. The wider private-path count is 0 for every text.

**The texts' counts against the population.** `scripts/population_6586.py` starts from maker 6582's table. It marks maker 6582's report saved and adds banner door 6585's save, this round's final maker and the later kinds. Then it re-reads every REC row's bytes, placement and pin from the manifest at the head (`evidence/population.tsv`, `population-run.txt`). It printed:
- `rows 77 | REC rows 67 | REC saves on disk 67 | REC saves not in the table [] | UNNAMED []`
- `lane pins differing from REC bytes: []`
- `from the table: lane 23 (11 door, 12 maker or investigator) | not_carried 44 (22 door) | the unit's other reports 67 | door reports on this unit 34 (with the signing door) | carried door reports 12 (2 RECORDS REFUSED, 4 REFUSED, 6 SAFE with the signing door's placeholder) | held doors ending REFUSED 13`
- `from the dry's land-msg: carried 12 of 34 door reports on this unit (2 RECORDS REFUSED, 4 REFUSED, 6 SAFE); records lane 23 (11 door, 12 maker or investigator) of the unit's other 67`
- `RESULT: GREEN`

From door 6585's population (66: 65 others and the final maker 6582; 33 door reports; 11 carried; 21 lane; 44 held), adding 6585's save and moving 6582's report into the lane gives 67 others, 34 door reports, 12 carried (4 REFUSED), a lane of 23 (11 door, 12 maker) and 44 held. These are the dry's figures. Part 1 holds the 19 earlier lane files and part 2 the reports of 6574, 6578, 6582 and 6585 (README rows 9, 10, 2 and 2).

The population table:

| # | report | unit | kind | source check | REC sha256 (16) | pin (16) | placement | last line |
|---|---|---|---|---|---|---|---|---|
| 1 | `DOOR-ENGINE-banner-6534.md` | 6534 | door | save == its final report | afb40c9d276fe5cb | afb40c9d276fe5cb | lane | REFUSED |
| 2 | `DOOR-ENGINE-banner-r2-6546.md` | 6546 | door | save == its final report | 0b918bb4406a1427 | 0b918bb4406a1427 | lane | REFUSED |
| 3 | `DOOR-ENGINE-banner-r3-6557.md` | 6557 | door | save == its final report | fb7d3c9274f7e470 | fb7d3c9274f7e470 | lane | SAFE |
| 4 | `DOOR-ENGINE-banner-r4-6571.md` | 6571 | door | save == its final report | fd718671547a26aa | fd718671547a26aa | lane | SAFE |
| 5 | `DOOR-ENGINE-bypass-6333.md` | 6333 | door | save == its final report | 2f5e3c966cebf306 | - | not_carried | REFUSED |
| 6 | `DOOR-ENGINE-bypass-r10-6532.md` | 6532 | door | save == its final report | f62c8b2ef7f03220 | f62c8b2ef7f03220 | lane | SAFE |
| 7 | `DOOR-ENGINE-bypass-r2-6343.md` | 6343 | door | save == its final report | 0469c40c6e1bf907 | - | not_carried | REFUSED |
| 8 | `DOOR-ENGINE-bypass-r3-6405.md` | 6405 | door | save == its final report | 561fb1587a81debd | - | not_carried | REFUSED |
| 9 | `DOOR-ENGINE-bypass-r4-6456.md` | 6456 | door | save == its final report | 88f70b2cc8352bd3 | - | not_carried | SAFE |
| 10 | `DOOR-ENGINE-code-5146.md` | 5146 | door | no W folder | a0efa75045d5c062 | - | not_carried | REFUSED |
| 11 | `DOOR-ENGINE-code-r2-5146.md` | 5146 | door | no W folder | 8c64d539044f17c8 | - | not_carried | REFUSED |
| 12 | `DOOR-ENGINE-code-r3-5146.md` | 5146 | door | no W folder | de35d7895d263a14 | - | not_carried | REFUSED |
| 13 | `DOOR-ENGINE-disclosure-6533.md` | 6533 | door | save == its final report | 6e0dcd22ee41e91f | - | not_carried | SAFE |
| 14 | `DOOR-ENGINE-disclosure-r2-6544.md` | 6544 | door | save == its final report | 0f9ab46dfaaa0a5b | - | not_carried | SAFE |
| 15 | `DOOR-ENGINE-disclosure-r3-6556.md` | 6556 | door | save == its final report | 11e570d90bee8df9 | - | not_carried | SAFE |
| 16 | `DOOR-ENGINE-disclosure-r4-6569.md` | 6569 | door | save == its final report | 27f1aa5b99ce4e48 | 27f1aa5b99ce4e48 | lane | SAFE |
| 17 | `DOOR-ENGINE-ordinary-6332.md` | 6332 | door | save == its final report | 461675457233abe0 | - | not_carried | REFUSED |
| 18 | `DOOR-ENGINE-ordinary-r10-6531.md` | 6531 | door | save == its final report | 2fce8128702c0431 | 2fce8128702c0431 | lane | SAFE |
| 19 | `DOOR-ENGINE-ordinary-r2-6342.md` | 6342 | door | save == its final report | e7d235dacf336207 | - | not_carried | REFUSED |
| 20 | `DOOR-ENGINE-ordinary-r3-6404.md` | 6404 | door | save == its final report | e9ff8e8eeaa3a9c1 | - | not_carried | SAFE |
| 21 | `DOOR-ENGINE-ordinary-r4-6455.md` | 6455 | door | save == its final report | 1766a9b284644e9f | - | not_carried | REFUSED |
| 22 | `DOOR-ENGINE-package-5147.md` | 5147 | door | no W folder | 770a15cace43c5ea | - | not_carried | REFUSED |
| 23 | `DOOR-ENGINE-package-r2-5147.md` | 5147 | door | no W folder | a75138687393f653 | - | not_carried | REFUSED |
| 24 | `DOOR-ENGINE-package-r3-5147.md` | 5147 | door | no W folder | 9c4d13e8599528e0 | - | not_carried | SAFE |
| 25 | `DOOR-ENGINE-precheck-c5c-6419.md` | 6419 | door | save == its final report | 881ef2b1cfe243a2 | - | not_carried | REFUSED |
| 26 | `DOOR-ENGINE-precheck-r10-6524.md` | 6524 | door | save == its final report | 0025c0229da3d0e5 | - | not_carried | SAFE |
| 27 | `DOOR-ENGINE-precheck-r3-6401.md` | 6401 | door | save == its final report | 74218e92cb289f4e | - | not_carried | SAFE |
| 28 | `DOOR-ENGINE-precheck-r4-6450.md` | 6450 | door | save == its final report | 37f436123a8ef24a | - | not_carried | SAFE |
| 29 | `DOOR-ENGINE-precheck-r5-6476.md` | 6476 | door | save == its final report | cfc7978fb4d1cabb | - | not_carried | REFUSED |
| 30 | `INV-ENGINE-REVERSAL-5165.md` | 5165 | investigator | <W>/5165 has no final report | f892200f9e826f60 | - | not_carried | other |
| 31 | `INV-ENGINE-ceremony-prep-6459.md` | 6459 | investigator | save == its final report | 52dffec2ba1764f9 | - | not_carried | COMPLETE |
| 32 | `INV-ENGINE-ceremony-speed-6407.md` | 6407 | investigator | save == its final report | 0e5762c6247730ab | - | not_carried | COMPLETE |
| 33 | `INV-ENGINE-queue-6321.md` | 6321 | investigator | save == its final report | bb75425399e27b12 | - | not_carried | other |
| 34 | `INV-ENGINE-train-6508.md` | 6508 | investigator | save == its final report | a2c98190189a8079 | - | not_carried | COMPLETE |
| 35 | `INV-LANDING-ENGINE-5141.md` | 5141 | investigator | no W folder | d06c4e241309f42a | - | not_carried | other |
| 36 | `M-ENGINE-REGISTER-5169-preparation.md` | 5169 | maker | <W>/5169 has no final report | 208d063b9a6314c5 | 208d063b9a6314c5 | lane | PREPARED |
| 37 | `M-ENGINE-REVERSAL-5166-preparation.md` | 5166 | maker | <W>/5166 has no final report | c8bb30beaed68cf3 | - | not_carried | PREPARED |
| 38 | `M-ENGINE-REVERSAL-5166-round2-preparation.md` | 5166 | maker | <W>/5166 has no final report | a4fc42684c2a69f3 | a4fc42684c2a69f3 | lane | PREPARED |
| 39 | `M-LANDING-ENGINE-5143-report.md` | 5143 | maker | no W folder | 694b6d079c9cf4be | - | not_carried | other |
| 40 | `M-LANDING-ENGINE-5143-round2-report.md` | 5143 | maker | no W folder | 86728e87978e7e8f | - | not_carried | other |
| 41 | `M-LANDING-ENGINE-5143-round3-report.md` | 5143 | maker | no W folder | e4a1cffbc8da9847 | - | not_carried | (empty) |
| 42 | `M-LANDING-ENGINE-5143-round4-report.md` | 5143 | maker | no W folder | 59dd6787e10e0c4e | - | not_carried | (empty) |
| 43 | `M-LANDING-ENGINE-5143-round5-report.md` | 5143 | maker | no W folder | 488f651a1bf9a309 | - | not_carried | other |
| 44 | `M-LANDING-ENGINE-cure-6328-report.md` | 6328 | maker | save == its final report | 07bb3885a8e21625 | - | not_carried | other |
| 45 | `M-LANDING-ENGINE-cure-r2-6336-report.md` | 6336 | maker | save == its final report | 8fb2950fd899e367 | - | not_carried | other |
| 46 | `M-LANDING-ENGINE-cure-r3-6346-report.md` | 6346 | maker | save == its final report | 98fdfc60db33c17b | - | not_carried | other |
| 47 | `M-LANDING-ENGINE-cure-r4-6418-report.md` | 6418 | maker | save == its final report | 838066c16092cdc3 | - | not_carried | other |
| 48 | `M-LANDING-ENGINE-engine-r10-6519-report.md` | 6519 | maker | save == its final report | 932430a400a4abbd | 932430a400a4abbd | lane | other |
| 49 | `M-LANDING-ENGINE-engine-r11-6537-report.md` | 6537 | maker | save == its final report | 7a0da4d9b2814104 | 7a0da4d9b2814104 | lane | INCOMPLETE |
| 50 | `M-LANDING-ENGINE-engine-r12-6538-report.md` | 6538 | maker | save == its final report | a17d3c52c8f993b8 | a17d3c52c8f993b8 | lane | INCOMPLETE |
| 51 | `M-LANDING-ENGINE-engine-r13-6539-report.md` | 6539 | maker | save == its final report | 14f9478e00651810 | 14f9478e00651810 | lane | COMPLETE |
| 52 | `M-LANDING-ENGINE-engine-r14-6551-report.md` | 6551 | maker | save == its final report | fcda641d52d76b68 | fcda641d52d76b68 | lane | COMPLETE |
| 53 | `M-LANDING-ENGINE-engine-r15-6566-report.md` | 6566 | maker | save == its final report | 4296415ed65a1080 | 4296415ed65a1080 | lane | COMPLETE |
| 54 | `M-LANDING-ENGINE-engine-r4-6439-report.md` | 6439 | maker | save == its final report | aafae6b6922882e4 | - | not_carried | other |
| 55 | `M-LANDING-ENGINE-engine-r5-6470-report.md` | 6470 | maker | save == its final report | 87fe2635fd24a119 | - | not_carried | other |
| 56 | `M-LANDING-ENGINE-engine-r6-6481-report.md` | 6481 | maker | save == its final report | 1564183292e9d7b3 | - | not_carried | COMPLETE |
| 57 | `M-LANDING-ENGINE-engine-r7-6504-report.md` | 6504 | maker | save == its final report | 0826475370bc0204 | - | not_carried | other |
| 58 | `M-LANDING-ENGINE-engine-r8-6511-report.md` | 6511 | maker | save == its final report | db01992bd84304ed | db01992bd84304ed | lane | other |
| 59 | `M-LANDING-ENGINE-engine-r9-6516-report.md` | 6516 | maker | save == its final report | 0a2533a49a69e541 | 0a2533a49a69e541 | lane | other |
| 60 | `REVIEW-ENGINE-REVERSAL-5165-static.md` | 5165 | reviewer | <W>/5165 has no final report | 7ae6b38da2d63aaf | - | not_carried | other |
| 61 | `REVIEW-ENGINE-REVERSAL-5168-static.md` | 5168 | reviewer | <W>/5168 has no final report | 6231ba9fc5dd637f | - | not_carried | other |
| 62 | `DOOR-CI-343-libration-door.md` | CI #343 | door | REC bytes == manifest pin | aa87eb5d4eef2236 | aa87eb5d4eef2236 | lane | RECORDS REFUSED |
| 63 | `DOOR-CI-344-libration-door.md` | CI #344 | door | REC bytes == manifest pin | 487a45603b3b3e52 | 487a45603b3b3e52 | lane | RECORDS REFUSED |
| 64 | (no save) <W>/6420 | 6420 | door (ordinary), registered | never started: no STARTED file, no final report | - | - | no report | - |
| 65 | (no save) <W>/6421 | 6421 | door (bypass), registered | never started: no STARTED file, no final report | - | - | no report | - |
| 66 | (no save) <W>/6486 | 6486 | precheck | started, no final report | - | - | no report | - |
| 67 | (no save) <W>/6523 | 6523 | precheck | started, no final report (killed before returning) | - | - | no report | - |
| 68 | (no save) <W>/6561 | 6561 | maker (living-loop-clock prep) | RETIRED, never started | - | - | no report | - |
| 69 | (no save) <W>/6562 | 6562 | maker (living-loop-clock prep) | RETIRED, never started | - | - | no report | - |
| 70 | `M-LANDING-ENGINE-engine-r16-6574-report.md` | 6574 | maker | save == its final report | 451951164f38b220 | 451951164f38b220 | lane | COMPLETE |
| 71 | `DOOR-ENGINE-banner-r5-6578.md` | 6578 | door | save == its final report | c4c054d4741f203a | c4c054d4741f203a | lane | REFUSED |
| 72 | `M-LANDING-ENGINE-engine-r17-6582-report.md` | 6582 | maker | save == its final report | d3547c57e90f169f | d3547c57e90f169f | lane | COMPLETE |
| 73 | `DOOR-ENGINE-banner-r6-6585.md` | 6585 | door | save == its final report | 9833bf7f1507a251 | 9833bf7f1507a251 | lane | REFUSED |
| 74 | `M-LANDING-ENGINE-engine-r18-6586-report.md` | 6586 | maker | this report, written after the commit | - | at-dry | final_maker | - |
| 75 | (the next signing door) | - | door | written after the commit's dry | - | - | signing_door | - |
| 76 | (CI's review of the code pull request) | - | door | written after that pull request opens | - | - | not named; no count includes it | - |
| 77 | (CI's review of each records part, 2 parts at this dry) | - | door | written after each part opens | - | - | not named; no count includes it | - |

**5. Tests** (`scripts/run_tests_6586.py`; SPINE_TEST_WORKER=6586, PYTHONDONTWRITEBYTECODE=1, on `<T>` at the head with porcelain 0). Before each run, the oracle check printed `0` and GATE-ACTIVE was absent. The test-agent count was `0` before the last pair, which ran side by side as two agents. I made no wait.

| run | interpreter | `Ran N tests` | result | skip lines |
|---|---|---|---|---|
| the engine's module at `fd3414ace` | Python 3.14.3 (macOS) | `Ran 94 tests in 138.781s` | `OK` | 0 |
| the same in a 3.12 venv (`python3.12 -m venv` in `<S>`) | Python 3.12.14 | `Ran 94 tests in 138.591s` | `OK` | 0 |

Earlier runs kept: `evidence/run314-at-bd4757fbb.txt` (`Ran 94 tests in 141.687s`, `OK`), `run314-at-6f1ece27a.txt` and `run312-at-6f1ece27a.txt` (both `OK`), and `run312-during-edit.txt` (`OK`, but I edited the manifest on disk while it ran, so it counts for nothing). No Linux-image run, and I created no container.

**6. This report:** section 8.

**7. The commit message** (`<W>/6586/prepared/commit-message.txt`, written by me, citing no ruling's text). Read back with `git cat-file commit`, it printed `message byte-equal to prepared: True`. Its header holds `author`, `committer`, `parent` and `tree`; it closes with the two trailer lines the brief gives, and carries no Landing-Basis line. Screens (`evidence/screen-commit.txt`):
- range `90e171066..<head>`, the diff and the message: `FAILING HITS: 7 | by class: {'PRIOR': 7} | T1 0 T2 7 | messages 1`, so NEW 0 and no T1 hit;
- the message in file mode: `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`;
- the unit whole, `--frm 35ce008d8`: `FAILING HITS: 150 | by class: {'BRANCH-MESSAGE': 19, 'PRIOR': 131} | T1 19 T2 131 | messages 70`, NEW 0. The 19 are the earlier branch messages door 6585 measured.

## 6. What the brief asked that I did not do, and why

- No push, pull request or landing, as the brief says.
- The brief's (a) asks the register to say that the counts above leave the later reports out. Said of the paragraph's and the manifest's counts above those sentences, that is true, and both now say it. Said of every count, it would be false. Decision row 1 counts the final maker's and the signing door's reports among the code pull request's two. The texts count both among the four files the commit carries, and count the signing door's among the door reports on the unit. So the register states what the texts count instead of a blanket exclusion.
- Two more amends than the brief's one-commit form: section 1.

## 7. What I could not establish, and findings for root

1. **The texts' own count phrase is code, outside scope (d).** The texts say "12 door reports carried, of the 34 door reports on this unit". The 34 leaves out each review the CI door writes after the commit, so it holds only under the qualifier that the register and manifest now state. The words come from `texts.door_count`, a `.py` file. A cure inside the texts needs a code change and its doors, so I stop here and name it.
2. **The records parts.** I did not run `records`, so the engine's own size measure of each part, and each part's Landing-Basis line, are not established. The dry reports 2 parts.
3. **The CI review's file.** "Whose file no text can name" rests on the pull request's number not existing when the texts are written. I did not test GitHub's numbering.
4. **Instruments of record.** That 5165's held reason is true under maker 6511's instrument is door 6578's measurement, not mine. That the other 27 new-word reasons show NEW above zero under worker 6509's screen is door 6585's measurement at the same bytes. I did not re-screen the 44 held saves.
5. **#8's "the rest".** That the commits after maker 6481's first eight answer the rest of precheck 6476's report rests on maker 6481's report. I measured the count (10 commits) and not the findings.
6. **The population outside REC.** My table extends maker 6582's, which extends maker 6574's sweep. The reports of 6582 and 6585 are the only new saves, and I did not repeat a sweep of every unit folder.
7. No words addressed to members arose.

## 8. This report, screened, and its saved form (witness 6)

`scripts/selfscreen_6586.py` is maker 6582's script re-pointed to this report and to the head's code in `<T>`. It writes the saved form (the header naming maker 6586, one empty line, then these bytes) under `<S>/hand-final`, screens both with worker 6509's screen, and runs `carry.guard` and `carry.report` on the saved form (`evidence/selfscreen.txt`):

- report: exit 0 | `FAILING HITS: 9 | by class: {'PRIOR': 9} | T1 0 T2 9 | messages 0` | private-reference lines 0 | wider private-path lines 0
- saved form: exit 0 | `FAILING HITS: 9 | by class: {'PRIOR': 9} | T1 0 T2 9 | messages 0` | private-reference lines 0 | wider private-path lines 0
- guard: passes | substitutions 0 | kind, agent, round: maker, 6586, 18 | last line `COMPLETE`

I measured these lines on the final bytes while this paragraph was a placeholder, and again after writing them in. The second measure printed the same counts, and it is the one in `evidence/selfscreen.txt`.

This report's own bytes and digest are in the index beside it, since writing them here would change them.

## 9. Slips

- One measuring command began with `cd <S> &&`, a `cd` in a chain. It ran the engine's `check`, which wrote only its own evidence file.
- zsh's colon modifier mangled `$r:t` in one loop and `$HEAD:` in my first run of witness 3. The second gave empty files and meaningless counts. I re-ran both with braced variables, and section 5 shows the re-run. An `echo` beginning with equals signs also failed under zsh. None wrote anything else.
- One `git log` format printed the first two letters of a commit author's name in my terminal. Nothing of it is copied anywhere.
- To measure #0, #6 and #8, I read the first lines of the held saves of 6476 and 6401 (for commit ids) and counted finding ids in the saves of 6470 and 6481. I printed only ids, counts and a few preceding words in my terminal, and quote nothing of them.
- To judge the 241 and 13 glosses, I printed those two rulings' lines at main in my terminal. Neither is quoted here.
- The stand-in clone is a full checkout of main in `<S>`, with walled paths on disk. I opened none of them.
- One of my scratch scripts had a non-Latin letter typed into a variable name. I fixed it before the final run.

COMPLETE
