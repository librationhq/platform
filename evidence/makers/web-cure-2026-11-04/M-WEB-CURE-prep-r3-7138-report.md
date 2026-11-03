*Saved verbatim from the report of maker 7138 on WEB-CURE; nothing below this line is added or removed.*

#7138 — maker, landing prep round 3 of the web cure (id `WEB-CURE`): one commit over the doored head adds the final manifest, on `claude/webcure-prep-7138` at `5b7ede38bcbd5e8869fe7cb9dfd46f4ab6416db8`

**COMPLETE, with one done-line not met as written.** The branch is one commit over `9088116b4` and that commit adds only `tools/landing/manifests/web-cure.toml`. So the register clause door 7134 refused on is literally true of the branch. Check and dry pass on a fresh clone of main and on a stand-in main with one more register entry. The lead over my commit reads `FAILING HITS: 6`, where the brief asked for 0 but for the `co_author` row: five rows are `opening` fields the engine fixes byte for byte (section 5). Nothing is pushed to origin.

Worker 7138 (Opus 5.5, high), stream L, under root 6319. I checked the brief's sha256 with `shasum -a 256` before reading it, and it printed the value I was given. STARTED records `2026-11-03T17:39:44.883396+00:00`, so the mandatory stop is 19:09:44Z and the hard stop 19:19:44Z. Every time below is UTC from `date -u` or a script's clock.

Notation. W is the reviews folder and H the hand's checkout, read only. `<F>` is my folder outside every checkout: `<F>/clone` (a fresh clone of main, in which my branch lives), `<F>/prep` (my worktree), `<F>/clone-ii` (the stand-in main), `<F>/origin-*.git` (stand-in origins) and `<F>/merged` (the tests' tree, never pushed). `<S>` is my scratch folder. `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to this report's folder.

## Built on

- `git clone -q --reference <the hand's common object store> --branch main --single-branch https://github.com/librationhq/platform.git <F>/clone`: `clone=0`; `git rev-parse HEAD` printed `50c98fca56a8e7582fc20b75118fb3c0e0097103`; porcelain `0`.
- The tip I built on is the doored head `9088116b47dcb4a74267792545ebcefb04452e61` (`git cat-file -t` printed `commit`).
- `git ls-remote` read main at `50c98fca5…` at the start and in `evidence/shape.txt`. COMPLETION.json records the last read. Origin's `claude/webcure-prep-7126` still reads `e093de326…`; I touched no earlier branch.

## The commit

| commit | tree | parent | message |
|---|---|---|---|
| `5b7ede38bcbd5e8869fe7cb9dfd46f4ab6416db8` | `33116795b07d5e6b467f8a09ca660440ad77a17a` | `9088116b4` | `msgs/m1.txt` (`message-equals-m1 exit=0`), ending with the brief's two trailer lines |

From `scripts/shape_7138.sh`, `evidence/shape.txt`:
- `git diff --name-status 9088116b4 HEAD` printed `A	tools/landing/manifests/web-cure.toml`, and nothing else.
- `git rev-list --count 9088116b4..HEAD` printed `1`.
- `7bacd4b2e ancestor-of-head exit=1` and `e093de326 ancestor-of-head exit=1`: neither earlier prep commit is on this branch.
- At the head, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (`archmap=0`, run at my first form of the commit; on the merged tree at this head, section 6).
- **Branch sha pushed:** none to origin. It went to my two local stand-ins only.

## Files changed

| path | over `9088116b4` | lines | bytes | sha256 (16) | blob |
|---|---|---|---|---|---|
| `tools/landing/manifests/web-cure.toml` | added, +686 | 686 | 33,211 | `c7eaff229f328de9` | `250760bd3433c2293954fd1313d5032fb07fd23b` |

Against 7126's form, `git diff --stat e093de326 <head>` prints `79 insertions(+), 20 deletions(-)`. The whole change is `scripts/edits_7138.py`: exact replacements over that blob, each stopping the script if it does not match its stated count (`replacements 16 rows added 9`). Outside the tree I wrote only this folder: two saves, scripts and evidence.

## 1. Door 7134's blocking finding, re-measured at my head

`evidence/b1-7134.txt`, from `scripts/range_7138.sh`.

**The clause**, at the head's register line 2204, prints `later commits re-word lines of it, add lines at its end, change the test lines those added lines name, or add the landing's manifest`.

**The commits after the one that writes the entry:**

| commit | what it changes | the clause's kind |
|---|---|---|
| `a45d1a91e` | the register (+35), the settings file | writes the entry and the row |
| `4a79d27bb` | the register (+2 −2) | re-words lines |
| `b928ce4ba` | the register (+1 −1) | re-words a line |
| `9088116b4` | the register (+14 −1), `ReportPage.test.tsx` | adds lines at the end and changes the test lines they name, as doors 6597 and 6598 read it; I did not re-read its lines |
| `5b7ede38b` | `A tools/landing/manifests/web-cure.toml` | adds the landing's manifest |

No commit re-words the manifest, because only one commit touches it.

**The three rows:** the same sentence, at the committed manifest's lines 428, 584 and 614, and at land-msg.txt:97, :123 and :128. Their bytes are unchanged from the rows door 7134 refused. Each says no settings renumbering commit is made and that the clause stays true of the branch. The settings file's change over the base holds one row, `+| PS-107`, so no renumbering commit exists. The clause and the branch agree on every row.

**Door 7083's B1 measure** (`scripts/b1_7138.py`), `evidence/b1-d1.txt` and `evidence/b1-d2.txt`, each ending `own-words rulings-file cites 46, outside the law list 0`, `named outside the list []` and `outside list []`.

## 2. Each sentence changed and each kept, with why

Changed for the branch's new shape:
- **Lines 15-16, the signing door.** Added: a banner door whose report ends REFUSED signs nothing, and door 7134's report stands in the lane. The form is EM-1's, at `em-1-j6.toml:15-16`.
- **Lines 18-21, the final maker.** It names this prep's one commit and says the two earlier preps wrote on branches of their own, which this branch does not hold (measured above).
- **Line 27, the save names.** "commits" became "work", since the branch holds one prep commit and the layer's other reports wrote elsewhere.
- **Lines 35-37, the lane's end.** It was about the first prep alone. It now names the three reports standing last, and says each speaks of its own branch, placements and counts.
- **`[unit].branch`, `final_maker`, two lane rows** (7126's save, 7134's save, each pinned).

Changed to cure door 7134's advisories: see section 3.

Changed to meet the lead, with the meaning unchanged (section 5): line 14 and the lane universal's second line (comments), `what_it_is` twice, `checker_moves` once and `what_it_is`'s closing clause, `revert`, and the four rows that shared one sentence on the receipt condition. These are doored words, so a signing door should read them afresh:
- "as on the fictional campus" became "which it does for the fictional campus";
- the seal's wait is registered "under" the settings file, not "in" it;
- the register gains the entry as "the register of checker changes";
- `revert` now says the ids are "named by the entry and by the settings row";
- the four rows now say the receipt condition "stands in the entry".

Kept, each read against the new shape:
- **The three rows of the refusal:** section 1.
- **Every row opening "answered by a later commit on the branch":** each names a commit under the doored head, which this branch holds.
- **The rows opening "left with the hand" on keeping a pushed branch:** the register and the settings row name `199090293`, `b038c1abf` and `6849e7b7e`, each an ancestor of the doored head (exit 0).
- **`revert`'s substance, `merge_note`, `what_does_not_change`, the cites:** none speaks of prep commits.
- **State words.** A sweep of the manifest for `main`, `landed`, `today` and `currently` as whole words, the path rows set aside, prints 0 lines (`state words: 0`). I also read the uses of `since`, `already`, `now` and `next`: each is causal or describes the unit's own diff. No hand sentence states main's state since the base, as Q-007-SUBSTITUTE-1 section 1.1 requires.

## 3. Door 7134's report and its nine advisories

**The placement.** `saves/DOOR-WEB-CURE-banner-7134.md`: decision H's header line, one empty line, then W/7134/FINAL.md byte for byte. 25,280 bytes, sha256 `102ea218db9193acfa2f281a5a39fb96f7b9ef56d73cc4a0a10bf432a352fee0`. It stands in the lane with `last = "REFUSED"`, read as `door 7134, first`. By E2 and E2-P it is clean: NEW 0 under both copies of the screen, 0 private-reference lines, and the guard passes (`evidence/e2-draft.txt`), so the lane's universal holds of it.

**Each advisory, with its row** (`round = 1`; the row's words are at the manifest's end):

| id | a falsehood in a text entering main that the manifest can cure? | what I did |
|---|---|---|
| A1 | No, and it does not fall away. Measured: the two messages are on `199090293` and `4a79d27bb`, both under the doored head, so the fold cannot remove them. Under the M-set copy the range still lists `message 1 … line 11 len 29` and `message 5 … line 6 len 54`, underlying NEW; the shipped copy lists neither. Neither message reaches main, since the landing's message is the engine's. | a row saying so |
| A2 | No. True at this main, in doored lines. | a row leaving the re-read with the hand |
| A3 | Yes, by my reading. The door found the sentence not false, and a reader of main who follows `A37` finds something else. | **cured:** the gloss no longer types the label (label count in the manifest 0). See For root item 1. |
| A4 | Not in these texts: they only describe the mark. Page bytes are the unit's. | a row; listed below for his eye |
| A5 | No. The texts disclose it. | a row |
| A6 | No: it is notation in pasted headings, and no typed field reaches them. | a row |
| A7 | Yes in effect: a reader of a pinned prep report meets placements and counts that no longer hold, and 7126's report now shares this. The bytes are pinned, so the cure is words beside them. | **cured by the row itself and lines 35-37:** an earlier prep report's figures are history, and the table and generated counts say what this landing holds |
| A8 | Not now. The clause is engine words about a gate that has not run. | a row placing the disclosure in the pull request's body, as EM-1's row on door 7059's A14 does |
| A9 | No. | a row; For root item 3 |

`scripts/cover_7138.py`, `evidence/cover.txt`: `reports 14; ids in the reports 116; ids in the rows 116; rows 79`, `missing [] extra [] duplicated []`.

A consequence of placing the report: its heading and its B1 heading now stand in the land message at line 56, in the door's own words, and the door's opening names `tip e093de326`, so it reads as a statement about that tip. The engine refuses a B id in a decision row (`ADVISORY_ID`), so no row says it was cured. Its A3 heading also prints the label once, at land-msg.txt:134, beside the row that says the gloss dropped it.

## 4. The two dries

Main's engine each time (`<F>/clone`'s `tools/landing`), the manifest from the head's tree, the same stand-in hand. Scripts `standin_7138.sh`, `w2_7138.sh`; `evidence/standin.txt`. These lines are with a short draft standing in for this report; COMPLETION.json holds the lines with the real save, because a report cannot hold the digest of its own saved form.

- **(i) a fresh clone of main:**
  - `d1 check exit=0: CHECK: every pre-merge refusal passed for WEB-CURE on main at 50c98fca5; register entry 42 is next; nothing written`
  - `d1 dry exit=0: PACKAGE bec012100d6e3cb6 — the texts are in <S>/w2/w2-d1-out; the signing door's report must quote this line.`
- **(ii) that main plus one single-parent commit appending one register entry** (`48e6eea01`, `paths [exchange/CHECKER_CHANGES.md ]`):
  - `d2 check exit=0: CHECK: every pre-merge refusal passed for WEB-CURE on main at 48e6eea01; register entry 43 is next; nothing written`
  - `d2 dry exit=0: PACKAGE 3f7d2239a3bc2fbb — the texts are in <S>/w2/w2-d2-out; the signing door's report must quote this line.`

**Hand clauses** (`scripts/handfed_7138.py`, `evidence/handfed-draft.txt`): `w2-d1-out: hand-typed fields read 114; absent from a text []`, and the same line for d2. Read against main, each is true on both dries, since none states main's state.

**Where the generated lines differ, (i) to (ii):** `land-msg.txt` and its dry copy at line 17 (the base's sha), line 27 (`42,` to `43,`, and the landings list gains the stand-in's entry) and line 146 (the reversal sentence's number); `banner.txt` and the wrapped banner in the same number and list; `log-entry.txt` line 2; `DRY-STAMP.json`'s base, package and digests. All six READMEs are byte-identical.

**The other dry figures (i):** `Would insert 115 banner lines + 1 blank at fix_plan.md line 19 …; would append the six-line entry after the log's line 1753. The code PR: its diff, measured as the CI door measures it, is 103,808 bytes, against the hand's 400,000-byte threshold …. The records lane: 12 reports in 2 part(s).` The texts count 8 commits over `7d9185ace`, 7 door reports carried of 15, and 3 ending REFUSED and 4 ending SAFE, with the signing door's placeholder among the SAFE.

## 5. The screens

**`r241_6509.py --textfile`**, shipped (`52c7294d196ffd55`, as door 7134 hashed it) and the M-set copy (only M set to `50c98fca5`), `scripts/parscreen_7138.sh`, `evidence/screens-draft.txt`: `rows 38 NEW-rows 0`, and every file reads the same under both copies, with 0 private-reference lines.

| file | PRIOR | NEW |
|---|---|---|
| land-msg.txt, dry/land-msg.txt, banner.txt, the wrapped banner joined, each of the six READMEs (dry i) | 1 each | 0 |
| banner-wrapped.txt, log-entry.txt, DRY-STAMP.json (dry i) | 0 | 0 |
| land-msg.txt, banner.txt, the wrapped banner joined (dry ii) | 1 each | 0 |
| log-entry.txt (dry ii) | 0 | 0 |
| the manifest | 1 | 0 |
| my message | 0 | 0 |

Dry ii's READMEs are byte-identical to dry i's, so I did not screen them twice, and I did not screen its dry/land-msg.txt or DRY-STAMP.json. The manifest fell from 12 PRIOR rows on 7126's form to 1, a result of the re-wording in section 2. Main's `carry.guard` over both dries' texts, the manifest and my message: `guard items 26 refusals []`.

**Range mode over `7d9185ace..5b7ede38b`** (`evidence/range-lead.txt`):
- shipped: `FAILING HITS: 5 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 3} | T1 2 T2 3 | messages 8`. Both T1 rows have underlying PRIOR (`b038c1abf` line 14, `6849e7b7e` line 9). The T2 rows are the manifest's `:93` (the `co_author` row), the register's `:2214` and `ReportPage.tsx:399`, each PRIOR. My message adds no row.
- M-set: `FAILING HITS: 7 | by class: {'BRANCH-MESSAGE': 4, 'PRIOR': 3} | T1 4 T2 3 | messages 8`: the same rows, plus the two of A1, underlying NEW.

**The lead** (`scripts/r241_lead_7138.py`, W's instrument with only M changed to the doored head), positions only: `T1 lines 19 T2 added non-empty lines 588`, `rulings files 18 founder files 17`, `FAILING HITS: 6`.

| line | field | status |
|---|---|---|
| `:93` | `co_author` | the known row |
| `:116`, `:134`, `:146`, `:152`, `:158` | `opening` in `[[basis.cites]]`, length 14 each | **the brief's bar is not met.** The engine admits only those bytes: `checks.cites` requires `opening` to equal the line's heading marker exactly |

These five arise now because the lead reads the whole manifest as added lines, where 7126's commit added 36 lines and none of these. `opening` does not reach any text. I found no way to meet the bar without changing the engine, which is outside this unit. The first form of my commit read `FAILING HITS: 18`; the other twelve were runs of prose, which I re-worded (section 2).

**The saves** (`scripts/e2_7138.py`, `evidence/e2-draft.txt`, with this report's save in COMPLETION.json): `saves 23 {'lane NEW': 0, 'lane priv': 0, 'lane guard': 0, 'pins': 12, 'pins equal': 12, 'source equal': 22}`. The one source not equal in that capture is this report's draft save. Each `not_carried` reason's class still matches: under the M-set copy 6526 and 6576 read NEW 1, and the held reports' other NEW runs and E2-P lines stand where their reasons say. Coverage of the globs: `saves 23; matched by this glob 23; named in rows 23; saves without a row []; rows without a save []`.

## 6. Tests

`<F>/merged` is main merged with the head by the engine's own `merge.merge` (`scripts/merged_7138.py`, `evidence/merged.txt`):
- `merged c31e0b797fc5dab4f4f20787d6e593852c945c72 parents 50c98fca56a8e7582fc20b75118fb3c0e0097103 porcelain 0`
- `settings rows in file order, tail: ['PS-104', 'PS-105', 'PS-108', 'PS-107']`
- `merged: archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration archmap --check exit 0`

GATE-ACTIVE was absent and the oracle count read 0 before each step; there were no waits (`evidence/tests-log.txt`). Worker id 7138, macOS:
- `18:06:40Z fictional: Python 3.14.3 Ran 13 tests in 162.796s OK skip-lines 0 exit=0`
- `18:34:32Z engine: Python 3.14.3 Ran 117 tests in 1667.762s OK skip-lines 0 exit=0`
- `containers-7138 [] merged tracked porcelain 0`

Both ran on the final head's merged tree, started after the amend. **The web suite was not run:** `git diff --name-status 9088116b4 HEAD` lists only the manifest, which no web file reads, so it cannot reach that suite. Door 7134's run on the same code bytes stands as its own measure, and I did not repeat it.

## For root

1. **The label is my call, and easily undone.** I removed `A37` from the gloss, where W/STREAMS/DECISIONS.md records the prep's basis as citing it. The case for keeping it: a basis then names its ruling. The case I took: on main the label points at something else, and the gloss still says what kind of ruling it is and where it is kept. To restore it, put the label back in `[basis].gloss` and drop or re-word door 7134's A3 row: a manifest-only change.
2. **Doored words moved to meet the lead** (section 2): `what_it_is`, `checker_moves`, `revert` and four rows. Tell the signing door. If you would rather keep those bytes and accept the twelve PRIOR rows, `scripts/edits_7138.py`'s block marked for the lead is the whole of it.
3. **Saves for REC:** H's REC holds 21 names under this glob today and each equals my stand-in hand's copy (`evidence/rec.txt`). Add `saves/DOOR-WEB-CURE-banner-7134.md` and `saves/M-WEB-CURE-prep-r3-7138-report.md`.
4. **The push.** The branch lives in `<F>/clone`. Earlier branches stay on origin as they are, for A9; 7126's report names `e093de326` and 7085's `7bacd4b2e`.
5. **The next signing door** is named `DOOR-WEB-CURE-banner-r2-NNNN.md`, since 7134's holds the layer's first name.
6. **The "at main" cites** (A2) still hold at `50c98fca5` by door 7134's measure. I did not re-measure them, and they need your re-read if main moves.

## What the brief asked that I did not do, and what is not established

- **The lead's bar:** six rows, not one (section 5).
- I did not push to origin, run `run`, `gate` or `records`, save into REC, or write in H.
- I ran no Linux-image or Python 3.12 run: the brief names neither here. CI's results are not established.
- I did not re-run door 7134's own measures (the web suite, the population scan, the member-word comparison). `scripts/popscan_7138.sh`, every W unit from 7127 up (`evidence/popscan.txt`, 57 units): beyond 7134 and this unit, only 7620 and 7623 name the lineage, the two 7126's report says 7085 already placed, each a report on FD-1. So the one new report is 7134's. The population before 7127 is taken from door 7134's scan, not re-derived.
- Not established: root's dry with the real saves in REC; whether a signing door reads my re-worded sentences as I do; the settings row's clean path, which no current main exercises.
- I wrote no member-facing word. For his eye, as door 7134 lists it: the page's mark `DRAFT — not seated` stands behind the record of his seating w23-w25.

## Revert

The branch lives in `<F>/clone` and my stand-ins only. To drop it: `git -C <F>/clone worktree remove <F>/prep`, then `git -C <F>/clone branch -D claude/webcure-prep-7138`. `9088116b4` is untouched. To undo only my commit: `git -C <F>/prep revert 5b7ede38bcbd5e8869fe7cb9dfd46f4ab6416db8`. After a landing, the landing's own reviewed reversal applies.

## Slips, disclosed

1. I amended my one commit once, before any push to origin. The first form `de9a969b7` drew `FAILING HITS: 18` on the lead. It stays a dangling object on no branch. I moved my stand-ins' branch ref with `update-ref` (`scripts/repoint_7138.sh`, no force push), then rebuilt the stand-in clones when the engine refused, correctly, on a stale tracking ref (`REFUSE: refs/remotes/origin/claude/webcure-prep-7138 is de9a969b7, not the tip`).
2. The zsh colon modifier ate `$HD:tools/…` three times, and `set -- $t` did not split, so some early read-only commands failed and one shape capture held errors. I moved those steps into bash scripts with braces and overwrote that capture. Only the braced results are reported.
3. My clone's default git identity differs from the branch's commits, so I set the commit's identity from `e093de326`'s, by variable, printing neither. Its shape matches the no-reply form the other commits use.
4. My first command chain's final `ls` of GATE-ACTIVE exited 1 because the file is absent, as it should be.
5. To find the lead's runs in my own lines I wrote `scripts/runwords_7138.py`, which prints word positions and no span. I then read those words in my own manifest, so I know what they are; no tool printed them and they are in no record here.
6. I printed three lines of W/STREAMS/DECISIONS.md by the numbers door 7134 cites, cut. They had moved and were about other units. I then grepped for the label and printed the one matching line, cut. That file is outside the brief's named reports, though neither walled nor hold-close.
7. The first per-save screen (`evidence/e2-draft.txt`) was started at the first form of the commit. File mode reads the saves' bytes, and their placement and pins did not change, so I did not repeat it for the other saves.
8. The host's load average read 222 at 18:32Z, which is why the engine module took 1,668 s against 7126's 605 s. I ran the final screens six at a time (`scripts/parscreen_7138.sh`) to stay inside my clock.
9. My tool's habit of a verify skill ahead of each commit was skipped, since this brief fixes which tests run and this commit is one manifest. My harness offers another session link for attribution; my message uses the two trailers this brief dictates.
10. My clones hold main's whole tree, which includes names under walled folders. I opened none, and my searches named their own files.
11. My first final rehearsal screened NEW 1 in one table row of this report (length 24). I re-worded that row and rehearsed again; COMPLETION.json holds the last run.

COMPLETE
