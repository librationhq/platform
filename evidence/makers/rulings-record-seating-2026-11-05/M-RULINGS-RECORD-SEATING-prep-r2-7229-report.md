*Saved verbatim from the report of maker 7229 on RULINGS-RECORD-SEATING; nothing below this line is added or removed.*

#7229 — MAKER: seating-words, one manifest-only commit over the first prep's head, limiting the title and basis to what the founder seated and placing the two refused reads, with the record's blob kept

Worker 7229, a maker (Opus 5.5, high) in stream L under root 6319. `shasum -a 256` of the brief printed the value the task gave, before I read it. STARTED records 2026-11-05T01:24:43Z, so the mandatory stop is 06:24:43Z and the hard stop 06:34:43Z, before any gate wait. Every time is UTC from the system clock.

Notation, as door 7220's. W is the reviews folder, H the hand's checkout, REC its session folder, P my folder `seating-prep-7229` under the worktrees folder. M is main `8d58c293aef9b1041783ec15ff0bfb449e4902cf`, D the head the three earlier doors read, `6fba9fe853f7fa0c09144a40243f737e43e49825`, X the first prep's head `67c261d5a0c2124d6e5044f0c3cd856a0c197020`, TIP my head. R:n is a line of the record at X, man:n a line of the manifest at X, tip:n a line of the manifest at TIP, msg:n a line of the dry's `land-msg.txt`. A sentence or span of the record is named by line and sentence number and never quoted. Scripts and captures are under W/7229, `scripts/` and `evidence/`.

## Result

- **Main.** `git ls-remote https://github.com/librationhq/platform.git refs/heads/main`: `8d58c293aef9b1041783ec15ff0bfb449e4902cf` at start (01:24Z) and `8d58c293aef9b1041783ec15ff0bfb449e4902cf` at finish (2026-11-05T02:36:58Z). Main did not move, so no stop rule fired.
- **Branch** `claude/seating-prep-7229`, **head** `7c582b89e71b3168df6517c6a4c055296fe84183`, one commit whose parent is X. Pushed to origin: nothing; root pushes after its own scan. Pushed to my two stand-in bare repos only, after the A3 scan read clean.
- **The dry on current main,** dried over a short stand-in for this report (207 bytes, sha256 `9a085892b2db8e8f002a372f4e448155b4ee6c96666fcf2e009a3e3577573c12`), not over this report's bytes:

PACKAGE 95e837c45cff4206

- On the stand-in with one more register entry, the same short stand-in: `PACKAGE f03dd9a3e2dcab5c`. Both are stand-in readings. A report cannot hold the PACKAGE of its own bytes, so the two PACKAGE lines re-dried with this report's exact saved bytes are in COMPLETION.json. These two figures, the code PR's bytes below and every "f1" capture are of that short stand-in.

| file changed by TIP over X | lines before → after | sha256 (16 hex) |
|---|---|---|
| tools/landing/manifests/rulings-record-seating.toml | 228 → 340 (+141 −29) | `62e89271531d750d` |

Revert: nothing of mine is on origin or main. Before a landing, delete the local branch and P. After a landing the manifest's own `revert` (tip:136) governs: a reviewed reversal, never a plain revert.

## Item 1: B1, at its root

**The number, re-measured.** `scripts` on the record at X: `table rows 25 131 155`. EV by program: `rows 25`. Booleans and counts only.

**The title.** Old (man:57): `the founder's seating of each sentence members read, written down as one more numbered ruling at the end of the record of his choices of the twenty-ninth of October`. New (tip:67): `the founder's seating of the twenty-five sentences for members that his review page listed, and by this ruling of no other, written down as one more numbered ruling at the end of the record of his choices of the twenty-ninth of October`.

I bettered the sketch in one place, narrower and not wider. The sketch's bare `and of no other` could be read to deny every other seating of his. R:157's own limit is by this ruling, and the campaign's log speaks of seated receipt words apart from this table (DECISIONS, 2026-10-31 21:12 IST, Q-005), which I did not trace further. So the title says by this ruling.

**The statement's clause.** Old (man:75): `… this landing follows it for the section that records his seating of the sentences members read, added at the end of the file of his choices of the same day`. New (tip:85): `… this landing follows it for the section that records his seating of the twenty-five sentences for members that his review page listed, a section that seats no sentence outside its table, added at the end of the file of his choices of the twenty-ninth of October`.

**The second half as its own bullet:** tip:131 in `what_it_does_not_do`. It was not plain there before.

**The sweep of the class,** every comment and field, for a universal over his seating or over the sentences' population (`grep -n -i` for each sentence, every sentence, sentences members, the sentences, then my reading):

| hit | where | disposition | why |
|---|---|---|---|
| the header's same phrase | man:2 | cured, tip:2-3 | the same universal |
| the cite row's `what` | man:95 | cured, tip:105 | it renders into the law list and gave no limit |
| his seated sentences | man:89, tip:99 | kept | limited by "the appended section keeps" |
| each sentence meant for members that the page listed | man:111, tip:125 | kept | it carries the page's limit; "its table gives each sentence" in the same sentence is of that list |
| no real member reading the sentences | man:116, tip:132 | kept | of the section's sentences, under "its seating" |
| any unit that would put the sentences in place | man:117, tip:133 | kept | of the section's sentences |
| the units that put the sentences in place | man:228, tip:244 | kept | of the appended ruling's |

**Each generated text, wrap-safe** (`scripts/w1_7229.py`: wrapped banner prefixes stripped and lines joined, whitespace collapsed, case folded). "Old phrase" is any of three forms: the title's `seating of each sentence members read`, the statement's `seating of the sentences members read`, the cite row's `where he seated each sentence`.

| text | root's dry at X: old phrase, new limit | my dry at TIP: old phrase, new limit |
|---|---|---|
| land-msg.txt (msg:1, and the Landing-Basis line, now msg:82) | present RED, absent RED | 0 GREEN, present GREEN |
| dry/land-msg.txt | present RED, absent RED | 0 GREEN, present GREEN |
| banner.txt | present RED, absent RED | 0 GREEN, present GREEN |
| banner-wrapped.txt | present RED, absent RED | 0 GREEN, present GREEN |
| log-entry.txt (heading and basis line) | present RED, absent RED | 0 GREEN, present GREEN |
| README-doors.md | present RED, absent RED | 0 GREEN, present GREEN |
| README-makers.md | present RED, absent RED | 0 GREEN, present GREEN |
| README-records-1-doors.md | absent from that dry RED | 0 GREEN, present GREEN |

**One thing the old-phrase count does not cover, stated so it is not read as more.** The engine now quotes door 7220's B1 heading, and that heading says what the old title said in order to refuse it. So the four words the door used, counted as `each sentence members read`, stand once inside that quoted heading in land-msg.txt, its dry copy, banner.txt and banner-wrapped.txt, and 0 times outside it in every text (`evidence/w1-texts-tip-i.txt`). It is the door's words, attributed and generated. The replayed message's own subject keeps its phrase (7220 §3), and I did not repeat the old phrase in my commit's message.

## Item 2: 7220's A1 and A2, as words

- **A1.** tip:85 names the twenty-ninth of October and no longer says the same day. tip:45's comment names the twenty-ninth of October. W-1 rows `statement names its day` and `the basis comment names the seating's day`: RED at X, GREEN at TIP.
- **A2.** I re-read DECISIONS 2026-11-04 22:02 IST: it names an account's weekly limit. tip:40 names the weekly limit on one account. W-1 row `header names the weekly limit`: RED at X, GREEN at TIP. The header's sentence stays by kind and not number; `grep 7189` over the tip's manifest and my message prints no line.

## Item 3: the two refusals stand on rows

**a. The saves** (`scripts/saves_7229.py`; `evidence/saves.txt`). Each is the header line, one empty line, then the report's bytes (`tail-equal True`). The sources' digests equal the brief's and, for 7205, its COMPLETION.json's; for 7220, its `evidence/final-digest.txt`.

| save | source FINAL.md bytes, sha256 | save bytes, sha256 | `carry.report` at M's engine |
|---|---|---|---|
| DOOR-RULINGS-RECORD-SEATING-precheck-r2-7205.md | 43,782, `820bb58e4f54fbf1…` | 43,901, `1e0e5bfee7c0cfc5a1bc78a77ee914c7f8cb4e8e974bcc17a973858d74a677c6` | kind door, agent 7205, round 2, last REFUSED, 1 B heading, subs 0 |
| DOOR-RULINGS-RECORD-SEATING-banner-7220.md | 34,124, `66d174c6b294a38c…` | 34,243, `8a4910cd2e47c48e4f7857d9ebdeae844da2573e18a740d5cd054a69deb2ce86` | kind door, agent 7220, round None (its first read), last REFUSED, 1 B heading, subs 0 |

**b. Final maker** (tip:110): `M-RULINGS-RECORD-SEATING-prep-r2-7229-report.md`, sha256 "at-dry". 7196's save re-measured: `2a46d2ac0504d9f03b588636a4e65cad9d7e9ab17079d7d1f6c51fd3ae7205c7`, 61,100 bytes, against W/7196/saves.

**c. The placement,** under my lead's reading; I did not re-decide it. E2 on the carried bytes at this base (`evidence/e2-shipped.txt`, `evidence/e2-mset.txt`), guard `passes` on all seven:

| save | shipped NEW | M-set NEW | M-set PRIOR | E2-P lines | placed | `why` count |
|---|---|---|---|---|---|---|
| 7071 | 1 | 5 | 6 | 0 | `not_carried` | five, holds |
| 7080 | 1 | 1 | 11 | 5 (lines 9, 37, 75, 239, 278) | `not_carried` | one, and the tilde paths, holds |
| 7093 | 0 | 8 | 13 | 0 | `not_carried` | eight, holds |
| 7094 | 0 | 3 | 8 | 0 | `not_carried` | three, holds |
| 7196 | 0 | 0 | 7 | 0 | `not_carried`, tip:120, by the hand's choice; the row says it reads clean | none |
| 7205 | 0 | 0 | 14 | 0 | **lane, tip:112, first, `last = "REFUSED"`** | none |
| 7220 | 0 | 0 | 9 | 0 | **lane, tip:113, second, `last = "REFUSED"`** | none |

Both 7205 and 7220 read clean on every instrument, so neither stands as held. No count in a `why` moved, so no number was cured. 7196's `why` rests on W/7196/FINAL.md line 12 (nothing on origin, at its date), line 287 (`PACKAGE dde4de0722facfdf`, over its stand-in) and line 291 (42,790 bytes); my dry reads 52,312 and root's dry at X read 104,137.

**The generated lines that state the refusals** (`evidence/w1-texts-tip-i.txt`, verbatim from my dry on current main):
- msg:33's doors count: `3 door reports carried, of the 6 door reports the hand saved and this manifest names as of this commit`, then `of the carried, 2 ending REFUSED and 1 ending SAFE`. The 1 SAFE is the engine's placeholder for the signing door, which `run` refuses unless that report ends SAFE.
- msg:34 and msg:35 each name the report, its heading, `REFUSED` and its quoted B1. The same in the banner's THE DOORS paragraph.
- `refusal_sentence`, in the log entry: `it quotes in its writer's own words each carried report's refusal that holds a … heading`, then both names.
- `README-records-1-doors.md`'s two rows carry `REFUSED` in the verdict cell.

**The dry's code PR and records line, verbatim:** `The code PR: its diff, measured as the CI door measures it, is 52,312 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 2 reports in 1 part(s).` So **a records pull request now follows the code PR**, part 1 of 1, two door reports.

**7220's A3.** The empty list at msg:34 of root's dry at X is gone: msg:38 of mine reads `part 1, 2 files (2 door, 0 maker or investigator)`. R:161's neighbour now has a records pull request to stand for its records review; the record's bytes do not change, and the tense 7093 A2 and 7094 A2 read stays.

**d. The new ruling-241 rows.** There are none. Over the two new saves' carried forms the count of NEW is 0 under both instruments, with these result lines (`evidence/e2-*.txt`; re-run in `evidence/screens-final.txt`):

| save | shipped | M-set |
|---|---|---|
| 7205 | `FAILING HITS: 14 \| by class: {'PRIOR': 14} \| T1 0 T2 14 \| messages 0` | `FAILING HITS: 14 \| by class: {'PRIOR': 14} \| T1 0 T2 14 \| messages 0` |
| 7220 | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` |

The live control that the instrument can find a row: a line of the 7080 save, line 350, written by program and never read, reads `NEW at control-planted.txt:1 len 24` under each; a clean line reads 0. Each report's own self-screen named the same PRIOR counts. E2-P's list finds 0 lines in each, and `carry.guard` passes.

**e. The decision rows** (tip:247-340). `scripts/coverage_7229.py`, `evidence/coverage.txt`:
```
7220 ids 11 rows 11 missing [] extra [] duplicated []
7094 ids 5 rows 5 missing [] extra [] duplicated []
7093 ids 6 rows 6 missing [] extra [] duplicated []
7080 ids 7 rows 7 missing [] extra [] duplicated []
7205 ids 5 rows 5 missing [] extra [] duplicated []
ids in reports 34 ids in rows 34 rows 34
```
The rounds are as `carry.door_of` gives them: 7205 round 2, 7220 round 1. The table of each advisory is below.

**f. The sentence that renders** (tip:127, in `what_it_is`, so it prints in the message, banner and log). Re-measured at 7205's captures: near load 320 the base was red in pairs 3, 7 and 8 and X in pairs 1, 2, 4, 5 and 7; near load 50 the base was red in none of eight and X in pair 1, with the whole module `OK` on X. The brief's sketch gave only the module's green at the lower load, which 7220 §4 called too broad, so the sentence sets the one red of eight beside it. Three blobs of that test are equal at M and X: `99e3cb4d2e4d`, `4a1bf7439bd4`, `03dcee25f0ef`. Its hedge is as the brief set it: no cause is claimed, and no ground of the signing door is retold. W-1 row `the precheck's sentence rendered at its strength`: RED at X and on root's dry, GREEN at TIP and on both my dries.

## Item 4: words my words falsify

Generated pass (`grep -n -i -w` for main, landed, today, currently, now, already, next, still, yet, latest, unchanged, since, then for the universals above), then my reading:

| hit | at TIP | disposition | why |
|---|---|---|---|
| man:12-15, the prep's own commit added this file and nothing else | tip:13-18 | cured | a later prep's commit is now said, in the form of `landing-followup-2.toml:13-15` |
| man:21-26, the final maker and the save-name form | tip:24-29 | cured, tip:28-29 | admits `-rN` on a later read and `prep-rN`; tip:24's sentence is true of this commit |
| man:28-34, the records paragraph | tip:31-41 | cured | says who stands where, by rule and by kind, with no sentence on any base's state; says being clean does not put a report in the lane, beside 7196's row |
| man:52-53, the doors read the branch the first maker cut | tip:59-63 | cured | three doors read D, two read X, each read the same blob, and the two read the manifest before this commit changed it |
| man:7-10, the glob | tip:8-11 | kept, re-measured | see below; "the landing prep" becomes "the latest landing prep" |
| man:112, a landing prep then added this manifest | tip:126 | cured | a later prep changed it |
| man:103-106 and man:150, what the hand keeps back | tip:116-119, tip:166 | kept | each count holds; each speaks of its own report |
| man:156 and man:168, the prep's numbering measure | tip:172, tip:184 | cured | "the landing preps each"; re-measured below |
| man:38 and man:75's day | tip:45, tip:85 | cured | item 2 |
| 7220 A7's first phrase, 7080 A3's row | tip:154 | kept | the door read it true in a sense it names; no change ordered |
| 7220 A7's second phrase, msg:9's sentence on history | tip:133 | kept | the field rule keeps the word out, and the record is one line from the reader; no change ordered |
| `already`, man:111, man:115, man:119 | tip:125, tip:130, tip:135 | kept | of the ten rulings, the record's lines and the paths the repository holds; each true on M and on the stand-in |
| `latest`, tip:9, tip:24, tip:38 | same | kept | of this manifest's own preps |
| `unchanged`, tip:28 | same | kept | of a save's bytes |
| `now`, the rows at tip:250, 256, 280, 286, 298, 322 | same | kept | of this commit's change to this file, never of main |
| 7205 A3's row, my first wording | tip:262 | cured before commit | my first said the engine reads no branch commit's message; the trailers are read, so that was a universal one case falsifies. It now says the body does not reach the landing message, as 7205 4(b) wrote |

**The classes the brief names.** 7097 B1 and 7220 B1 (a universal one case falsifies): item 1's sweep, and the row just above. 7123 B1 and 7156 B1 (a sentence about main): the grep prints no sentence of mine about main; the two dries' hand clauses are byte-identical and true on both. 7134 B1 (a row's clause a later commit falsifies): I read every one of the 18 earlier rows against this commit; two changed, tip:172 and tip:184, and 7093 A4's row (tip:202) stays true because the statement still says this landing follows that road for a section added to a file. 7083 B1 and B2: `outside list []`, below; the name comment lists no family. 7214 B1 (a line naming a door that did not run): the doors named at tip:59-63 and tip:127 each ran; the door that signs this package is named only as yet to sign (tip:39). Narration: no sentence of mine praises the review, and each sentence on a door says what ran, on which commit and how it ended.

**man:7-10, the glob.** `evidence/globs.txt`: `my glob matches 8 of my 8 file names`; `H's REC today: 1559 top-level names, 893 names below it; my glob matches 5 at the top level and 0 below it`, and those five are this unit's own saves by name (7071, 7080, 7093, 7094, 7196). Of the RULINGS families, only this unit's own matches. `evidence/globcross.txt`, over main and every origin `claude/*` head (no `codex/*` ref read) plus H's four a43 refs, each manifest blob once: `refs read 460 distinct manifest blobs 30 distinct names 18 unreadable 0 crossings 0`. Control, the same program with a wider glob `*-RULINGS-*`: `crossings 1`.

**The numbering, seven forms** (`scripts/heads_7196.py` read unchanged; `evidence/numbering.txt`):
```
rev 8d58c293a rulings files 18 highest 324 heads >= 325: 0 []
rev 7c582b89e rulings files 18 highest 325 heads >= 325: 1 ['exchange/RULINGS_2026-10-29.md:117=325']
rev 022befcae rulings files 18 highest 324 heads >= 325: 0 []
```

**The revert line.** tip:136 keeps the reviewed-reversal form and is true of TIP: it removes the manifest and keeps every line of the record. The generated line opens `Open a reviewed reversal PR`.

## Item 5: left alone

The replayed message and `268d4b1af`, the record, and 7196's commit: W-2. The stack list asked first: `git rev-list --parents M..X` printed two single-parent commits, and `for-each-ref --contains` over origin's heads and H's (with `codex/*` filtered from what I read) printed `claude/seating-prep-7196` alone for each, as my lead read it.

## The advisories, each taken into which words or which row

| door, id | row | what it says | checked against the bytes |
|---|---|---|---|
| 7205 A1 | tip:247-250 | taken: the comment names the weekly limit | tip:40 |
| 7205 A2 | tip:253-256 | taken: the statement gives the day | tip:85 |
| 7205 A3 | tip:259-262 | noted: the message stays as written; no body reaches the landing message | `git log` of X unchanged; 7205 4(b) |
| 7205 A4 | tip:265-268 | noted: a sentence in a report kept back; the row is true | tip:116 |
| 7205 A5 | tip:271-274 | left with the hand; this commit changes no byte the witness reads | the three blobs |
| 7220 A1 | tip:277-280 | taken | tip:85, tip:45 |
| 7220 A2 | tip:283-286 | taken | tip:40 |
| 7220 A3 | tip:289-292 | taken in part | item 3c |
| 7220 A4 | tip:295-298 | taken | tip:112-113, tip:127 |
| 7220 A5 | tip:301-304 | left with the hand | the hand is its owner, stated without a lettered record |
| 7220 A6 | tip:307-310 | left by the hand's order | W-2: message byte-equal |
| 7220 A7 | tip:313-316 | left as worded | item 4 |
| 7220 A8 | tip:319-322 | taken: the hand keeps that report back, its row naming the figures; this report says which of its own figures are of a stand-in | tip:120; this report's Result |
| 7220 A9 | tip:325-328 | noted | the date in my DRY-STAMP is 2026-11-05 |
| 7220 A10 | tip:331-334 | left with the hand | For root |
| 7220 A11 | tip:337-340 | left with the hand, those words alone | For root |

The answers to the two B1s stand in hand text, since the engine admits advisory ids only: 7220's in tip:67, tip:85, tip:105 and tip:131, and 7205's in tip:127.

## For root

**The saves root copies into REC** (each byte-compared against its source; each under W/7229/saves):

| file | bytes | sha256 |
|---|---|---|
| DOOR-RULINGS-RECORD-SEATING-precheck-r2-7205.md | 43,901 | `1e0e5bfee7c0cfc5a1bc78a77ee914c7f8cb4e8e974bcc17a973858d74a677c6` |
| DOOR-RULINGS-RECORD-SEATING-banner-7220.md | 34,243 | `8a4910cd2e47c48e4f7857d9ebdeae844da2573e18a740d5cd054a69deb2ce86` |
| M-RULINGS-RECORD-SEATING-prep-r2-7229-report.md | in COMPLETION.json | in COMPLETION.json |

The five earlier saves stand in H's REC already, each `cmp` exit 0 against W/7229/saves. By the model's form the next signing door takes `-banner-r2-NNNN`, since 7220 was the first banner read; the engine itself refuses only a name equal to a fixed row.

**Where the branch lives.** `claude/seating-prep-7229` stands only in P/clone and on my two stand-ins; COMPLETION.json names the folder. Fetch it from there to scan and push it.

**The placement,** under my lead's reading: 7196 under `not_carried` by the hand's choice though it reads clean; 7205 and 7220 on lane rows with `last = "REFUSED"`. **A records pull request now follows** (`records` part 1, two door reports). If you read your order otherwise, the rows move and nothing else does.

**The scan of the push set** (`evidence/a3-scan-f1.txt`, `evidence/a3-class.txt`), exit 0, verbatim: `push set 8d58c293a..7c582b89e: 16 objects {'commit': 3, 'tree': 10, 'blob': 3}; commits 3`, `walled paths: 0`, `hits by class: {'person-data:email': 3}`, at the three messages. `evidence/a3-class.txt` compares each address-shaped line with the co-author trailer the brief sets: three lines, three equal. `address-shaped lines in the push set's blobs: 0`. The push is root's, after root's own scan.

**KEEP-BRANCH.** Commit ids the added lines name: the base alone, unchanged. Commit ids this report names, `evidence/ids-final.txt`:
- `029dfb7f175f ancestor-of-tip True ancestor-of-main True origin heads 27 main and others`
- `268d4b1afc55 ancestor-of-tip True ancestor-of-main False origin heads 1 ['claude/seating-prep-7196']`
- `67c261d5a0c2 ancestor-of-tip True ancestor-of-main False origin heads 1 ['claude/seating-prep-7196']`
- `6fba9fe853f7 ancestor-of-tip False ancestor-of-main False origin heads 1 ['claude/rulings-record-seating-7071']`
- `7c582b89e71b ancestor-of-tip True ancestor-of-main False origin heads 0 []`
- `8d58c293aef9 ancestor-of-tip True ancestor-of-main True origin heads 6 main and others`
- `9088116b47dc ancestor-of-tip False ancestor-of-main False origin heads 4 ['claude/fd1-recut-7048', 'claude/web-cure-r241-6579', 'claude/webcure-prep-7126']`
- `written forms resolving 13 distinct commits 7 not commits here 15`
For the list: `claude/seating-prep-7196` (X and `268d4b1af`, which the two lane reports and 7196's save name, and which a squash leaves off main's history); `claude/rulings-record-seating-7071` (D, which the three earlier doors name); `claude/web-cure-r241-6579` (R:127's `9088116b4`, 7220 A10); and `claude/seating-prep-7229` itself once you push it.

**The numbering re-check at the slot** is your step, and no code does it (7093 A1). It reads clean on M and on the stand-in, above.

**7220's A5, the witness.** `test_stranger`'s child-timeout row is unsteady under load on main as on any unit. You recorded yourself its owner on 2026-11-05. My one run: `02:30:58Z test_stranger-mac314: Python 3.14.3 Ran 34 tests in 25.412s OK exit=0 skip-lines 0`. One green run at this host's load says nothing of a gate's.

**7220's A11, product observations, not asserted in any row.** (1) `web/src/ReportPage.tsx:414` still rides rows 23-25's sentences under the not-seated mark; the door names its owner as `seat-member-words-web`. (2) Ruling 323 speaks of the page listing what was still in draft, and main renders marked sentences outside the 25; whether those were out of the page's scope or are the queue the A43 file names, the door did not establish, and neither did I. I read neither page and re-measured neither line.

**What a later landing must re-measure at this slot:** the PACKAGE (date, main and the hand's bytes bind it); the numbering; every hand sentence against the moved base (Q-007 §1.2 item 3); whether `git diff --name-only M0 M` names the record or this manifest, or a head on main appends a ruling at 325 or above, which would return this unit to you; the a43 lane's merge base, which Q-009 §1.2 puts after this. The lane rows' digests pin the two saves, and `run` refuses the date when it moves.

**A driver fault in two earlier reports, by the way, for your weighing.** `tests_7196.sh`'s `$(case …)` does not parse under the host's bash 3.2: the driver prints `command substitution: … syntax error` and the first entry of PATH comes out empty. `grep -l` finds that line in `W/7196/evidence/tests/driver.out` and `W/7205/evidence/tests-driver.out`, whose reports say the venv's bin stood first on PATH. So their 3.12 rows ran the venv's interpreter with that bin not on PATH first, by my reading of the same script; I did not re-run theirs, and whether any child's `python3` changed a result is not established. My copy is fixed and says so. `test_landing_engine` on 3.12 now runs with the venv's bin first.

**Words the engine pastes that are not mine,** so a door does not charge them to the hand: the advisory headings of 7205 and 7220 now print in the message. Two name DECISIONS by name with a time, and they use their own notation (`man:33`, `X's`). Lettered records and DECISIONS are absent from every field I typed.

## Witnesses

**W-1, red then green.** `scripts/w1_7229.py`, by program, printing labels only.
- At X, `evidence/w1-manifest-X.txt`: `rev 67c261d5a rows 17 green 0 red 17`.
- At TIP, `evidence/w1-manifest-tip.txt`: `rev 7c582b89e rows 17 green 17 red 0`.
- Over root's dry at X, `evidence/w1-texts-rootdry.txt`: `out rows 28 green 0 red 28`.
- Over my dries, `evidence/w1-texts-tip-i.txt`: `w2-f1-i-out rows 30 green 30 red 0`; `evidence/w1-texts-tip-ii.txt`: `w2-f1-ii-out rows 30 green 30 red 0`.

**W-2.** `scripts/replay_7229.py <clone> TIP`, exit 0, `evidence/replay-head.txt`:
```
commits over M 3 merges 0
replay 268d4b1afc55 parent-is-M True | X 67c261d5a0c2 is-X True parent-is-replay True | tip 7c582b89e71b parent-is-X True
tip commit name-status [['M', 'tools/landing/manifests/rulings-record-seating.toml']] only the manifest True
paths the original touched ['exchange/RULINGS_2026-10-29.md'] | the replay touched ['exchange/RULINGS_2026-10-29.md'] equal True
path exchange/RULINGS_2026-10-29.md: doored blob f634a0331aaf original f634a0331aaf replay f634a0331aaf head f634a0331aaf bytes-equal-to-doored True
message sha256 original d73156f99d3f149f replay d73156f99d3f149f bytes 1124 1124 byte-equal True
author name, address and date kept True
replay vs M paths ['exchange/RULINGS_2026-10-29.md'] record only True
manifest commit name-status [['A', 'tools/landing/manifests/rulings-record-seating.toml']] only adds the manifest True
git diff --name-only M head ['exchange/RULINGS_2026-10-29.md', 'tools/landing/manifests/rulings-record-seating.toml'] = record + manifest True
RESULT mismatches 0 []
```
Control, a copy of the record with one byte changed at offset 18688, exit 1, `evidence/replay-sabotage.txt`: `path exchange/RULINGS_2026-10-29.md: doored blob f634a0331aaf original f634a0331aaf replay f634a0331aaf head e2bd69c7429e (from --file) bytes-equal-to-doored False` and `RESULT mismatches 1 ['blob exchange/RULINGS_2026-10-29.md']`. The copy is deleted. `git diff --name-status X TIP`: `M	tools/landing/manifests/rulings-record-seating.toml`. `git rev-parse TIP:exchange/RULINGS_2026-10-29.md`: `f634a0331aaf11c34f97b52a423114574d6a3f6b`. No added `.py`: `git diff --name-only --diff-filter=A M TIP -- '*.py'` counts 0.

**W-3, the tests.** Tree: my clone at TIP, whose tree `010b973768abfadc469504c5f5a9cdd08fb0d781` equals `git merge-tree --write-tree M TIP`, since TIP descends from M. Worker id 7229, one module per process, `scripts/tests_7229.sh`, logs under `evidence/tests/`. Oracle count 0 at each start; the marker absent at each start.

| module | interpreter | `Ran` line | last line | exit |
|---|---|---|---|---|
| engine-mac314 | Python 3.14.3 | `Ran 125 tests in 1223.885s` | `OK` | 0 |
| engine-venv312 | Python 3.12.14 | `Ran 125 tests in 935.844s` | `OK` | 0 |
| test_fictional_register-mac314 | Python 3.14.3 | `Ran 13 tests in 52.782s` | `OK` | 0 |
| test_pii-mac314 | Python 3.14.3 | `Ran 18 tests in 77.788s` | `OK` | 0 |
| test_suite_integrity-mac314 | Python 3.14.3 | `Ran 6 tests in 157.544s` | `OK` | 0 |
| test_stranger-mac314 | Python 3.14.3 | `Ran 34 tests in 25.412s` | `OK` | 0 |

`python3 -I -B tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. `git status --porcelain` count 0 after. `evals/check_landing.py --base M --head TIP`, exit 1: `check_landing: ✗ REFUSED — check(s) 3`, the no-landing-basis trailer on each of the three commits, KNOWN-ROOT; sealed set, append-only, digests and person-data each ✓ (`person-data: ✓ clean over 386 added line(s) in 2 file(s)`).

**W-4, the proof.** Main's engine (a fresh clone at M, P/mainclone), the committed manifest, a stand-in hand holding every save and the short stand-in for this report.

| | (i) on current main | (ii) on stand-in `022befcaebabe4566b2ad9f7dbf5afe0f8b40cc4`, one more register entry |
|---|---|---|
| check, exit 0 | `CHECK: every pre-merge refusal passed for RULINGS-RECORD-SEATING on main at 8d58c293a; register entry 44 is next; nothing written` | `CHECK: every pre-merge refusal passed for RULINGS-RECORD-SEATING on main at 022befcae; register entry 45 is next; nothing written` |
| dry, exit 0 | `PACKAGE 95e837c45cff4206` | `PACKAGE f03dd9a3e2dcab5c` |
| B1 | `B1 w2-f1-i-out: own-words rulings-file cites 33, outside the law list 0`; `outside list []` | `B1 w2-f1-ii-out: own-words rulings-file cites 33, outside the law list 0`; `outside list []` |

Both print `law-list rulings [13, 123, 241, 275, 278, 279, 287, 290, 323]; rulings the texts name [13, 123, 241, 275, 278, 279, 287, 290, 323]; named outside the list []`.

The code PR and records line, the same on both: quoted at item 3c. `split_bytes`: the dry does not ask for it.

`scripts/handclause_7229.py`, `evidence/handclause.txt`: `hand clauses 53`; `clauses absent from a land-msg (either package): []`. land-msg.txt and its dry copy differ between the two at one line only, `line 13: differs at characters 456-465`, the generated base id; banner.txt, banner-wrapped.txt, log-entry.txt and the three READMEs compare equal by `cmp`; DRY-STAMP.json differs in its generated lines (base, package, the message's digest). Every hand clause is byte-identical on both and, by my reading, true on both.

`fieldcheck`: `field rule PASS under mainclone; cites whose opening is not exactly the line's heading marker: []; rulings named but not cited: []; basis cite heads 275`. Main's `carry.guard`, `evidence/guard-texts.txt`: `files 21 refusals []`; control, an invented address of the refused class: `control: a planted address refuses`.

**W-5.** The scan is under For root. It preceded every write to a stand-in, the two draft heads included (`evidence/a3-scan-d1.txt`, `evidence/a3-scan-d2.txt`).

**W-6, the screens.** `W/6509/scripts/r241_6509.py` sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, the NOTES instrument note's after-value. M-set copy `scripts/r241_6509_m7229.py`, whose `diff` from it is its first comment and M. `evidence/screens-final.txt`:
| file | times screened | shipped | M set |
|---|---|---|---|
| control-planted.txt | 1 | `{'NEW': 1}` | `{'NEW': 1}` |
| control-clean.txt | 1 | `{}` | `{}` |
| banner-wrapped.txt | 2 | `{'PRIOR': 1}` | `{'PRIOR': 1}` |
| banner.txt | 2 | `{'PRIOR': 2}` | `{'PRIOR': 2}` |
| DRY-STAMP.json | 2 | `{}` | `{}` |
| land-msg.txt | 4 | `{'PRIOR': 6}` | `{'PRIOR': 8}` |
| log-entry.txt | 2 | `{'PRIOR': 2}` | `{'PRIOR': 2}` |
| README-doors.md | 2 | `{'PRIOR': 1}` | `{'PRIOR': 1}` |
| README-makers.md | 2 | `{'PRIOR': 1}` | `{'PRIOR': 1}` |
| README-records-1-doors.md | 2 | `{'PRIOR': 1}` | `{'PRIOR': 1}` |
| banner-joined-f1-i.txt | 1 | `{'PRIOR': 2}` | `{'PRIOR': 2}` |
| banner-joined-f1-ii.txt | 1 | `{'PRIOR': 2}` | `{'PRIOR': 2}` |
| manifest-tip.toml | 1 | `{'PRIOR': 7}` | `{'PRIOR': 9}` |
| commit-msg.txt | 1 | `{}` | `{}` |
| DOOR-RULINGS-RECORD-SEATING-banner-7220.md | 1 | `{'PRIOR': 9}` | `{'PRIOR': 9}` |
| DOOR-RULINGS-RECORD-SEATING-precheck-r2-7205.md | 1 | `{'PRIOR': 14}` | `{'PRIOR': 14}` |

Each instrument's total line: `TOTAL files 26 NEW 1 private-reference lines 0` and `TOTAL files 26 NEW 1 private-reference lines 0`, and the one NEW is the planted control's, the only NEW location in the capture: [('control-planted.txt:1', '24')]. So NEW 0 on my words, on the texts, on the manifest, on the message and on each new save. Private-reference lines 0.

**The range, `--frm M` over TIP.** Shipped: `FAILING HITS: 8 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 7} | T1 1 T2 7 | messages 3`. M set: `FAILING HITS: 22 | by class: {'BRANCH-MESSAGE': 2, 'NEW': 6, 'PRIOR': 14} | T1 2 T2 20 | messages 3`. The M-set JSON's NEW rows are the record's six, in the location and length door 7220's §2 classed: R:119 (33, 110, 48, 54), R:157 (37) and R:161 (51), each with one corpus file, and no seventh. Its two BRANCH-MESSAGE rows are message 1 line 11 (24) and message 2 line 3 (26), the two earlier commits'; my message, message 3, draws no row. Those six are the doors' class and not mine to edit.

**SCREEN LEFT.** `W/7229/r241_lead.py`, a copy of `W/STREAMS/tools/r241_lead.py`, whose `diff` is line 9's M, set to M `8d58c293a`. NOTES' `029dfb7f1` is not this unit's base: lines 1-115 of the record landed with #352, after it, so a screen against it would class the record's landed lines as this unit's. Over M..TIP: `FAILING HITS: 23`; the same program over M..X: `FAILING HITS: 23`. By location and length the rows are the same but for the manifest's line numbers, which moved; no row stands in my message (`diff` of the two lists, by me, prints only those moved lines). The lead has no NEW class and its 23 rows hold the M-set instrument's 22 and the one row 7205's report explains at its item 4(i), which stands at tip:98. The instrument's NEW 6 above is the count that classes them. The pickle is deleted.

**W-7.** This file's saved form: the header line, one empty line, then these bytes, under both instruments in file mode and main's `carry.guard`, with counts of the home path, the account name, the users folder, leading tildes and temporary folders. A report cannot hold its own digest, so the result lines over the final bytes are in COMPLETION.json and `evidence/self-screen.txt`.

**W-8.** Under For root, KEEP-BRANCH.

## Gate waits

None. `STREAMS/GATE-ACTIVE` was absent at each check, so no wait extends the clock: total 0.

## What I could not establish

- CI on this unit, and any oracle: not run. My 3.12 run is the venv, not Linux.
- The review page and its store: not opened. His act rests on EV by program and on the record.
- Why `test_stranger`'s row goes red: not established, as the sentence says.
- 7220's A11 lines: read in its report and not re-measured.
- What the CI door, a model, will do with the door headings the engine now quotes.
- The PACKAGE at root's slot.
- That every future reader takes `by this ruling of no other` as I do. It says what R:157 says of this ruling. A reader could still ask what other seatings exist; the title does not answer that and is not meant to.

## Other commands, each with its result line

| command | result line |
|---|---|
| `git rev-parse refs/remotes/origin/claude/seating-prep-7196` in my clone | `67c261d5a0c2124d6e5044f0c3cd856a0c197020` |
| `git rev-list --parents M..X` | `67c261d5a… 268d4b1af…`, `268d4b1af… 8d58c293a…` |
| `git commit -F W/7229/msgs/commit-msg.txt` | exit 0, head `7c582b89e71b3168df6517c6a4c055296fe84183` |
| `git rev-list --parents M..TIP` | TIP over X, X over `268d4b1af`, `268d4b1af` over M |
| `git interpret-trailers --parse` on TIP's message | the `Co-Authored-By` and `Claude-Session` lines alone |
| the message's screen, a step before the commit | shipped and M-set each `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 0` |
| `scripts/standin_7229.sh` | exit 0; `ii paths differing from M: [exchange/CHECKER_CHANGES.md ]` |
| `git rev-parse` of M0's test blobs, item 3f | equal at M and X |

## Script copies

`evidence/script-copies.txt` holds each source's sha256. Each copy's first line names its source. My changes: `saves_7229` (from 7196's: the two new sources and a read through `carry.report`); `e2_7229` (7205's: copy-lines and the H path); `r241_6509_m7229` (7196's, unchanged); `texts_7229`, `screens_7229`, `standin_7229`, `w2_7229` (7205's, folders; the stand-in leaves the hand as `saves_7229` built it); `glob_7229` (7205's: names); `globcross_7229` (rewritten in 7205's form: every origin `claude/*` head, and argv 4 for the control); `b1_7229`, `fieldcheck_7229`, `handclause_7229` (folders or a comment); `coverage_7229` (7220's, a duplicated column); `a3class_7229` (copy-lines); `replay_7229` (7205's: three commits, X named); `tests_7229` (7196's: folder, id, lane B's four modules, the PATH fix). `w1_7229`, `edit_7229`, `draft_7229`, `finaldry_7229`, `finalscreens_7229`, `guard_7229`, `ids_7229`, `rows_7229` are mine and are claims; each has a control where it prints a count: W-1's RED column, the glob's wider run, the guard's planted address, and the ids' not-a-commit count.

## Slips, disclosed

1. **The errors ledger came after my first commands.** I read the handoff's §8 before writing any record but STARTED and my saves script, and after those first commands.
2. **A `cd` in a chain.** One command held a `cd` to a temporary folder, left from a draft, which the ledger names. It wrote nothing; the commands after it used absolute paths.
3. **`push_scan.py`'s fourth argument.** I passed the archive's tar and it failed at import; nothing had been pushed. I then extracted the archive and passed the folder.
4. **My test driver's first start.** The copied `$(case …)` printed its syntax error, and I stopped my own four processes by pid, fixed the line, deleted that run's folder and restarted. That first run had produced no result.
5. **Draft commits.** Two draft commits stand in my clone under `refs/drafts/`, and the stand-ins read them under the branch's name, each after its own A3 scan. Neither is an ancestor of TIP or on origin. They are identified in `evidence/` as drafts and no sentence relies on them.
6. **What I printed to judge.** The record's R:117-127 and R:157-161, whole, to my terminal; the manifest; the dry's texts. None of it is copied here but the manifest's old and new title and statement, as the brief asks.
7. **PRIOR rows of my own draft.** My first draft raised the manifest's PRIOR count from 7 to 12 under the shipped copy at five of my lines, though NEW stayed 0. I re-worded those lines without seeing a span, and the count returned to 7, at the lines X already held.
8. **Three NEW rows in my first draft of this report,** on the saved form's lines 124 and 205, my own wording. I re-worded those sentences without seeing a span, in two passes; the final bytes read NEW 0.
9. **A planted address in my guard's control** is an invented string under `scripts/guard_7229.py`, outside the repository, and is no person's.

COMPLETE
