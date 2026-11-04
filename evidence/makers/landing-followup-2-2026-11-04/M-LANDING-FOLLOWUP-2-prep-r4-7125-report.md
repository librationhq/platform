*Saved verbatim from the report of maker 7125 on LANDING-FOLLOWUP-2; nothing below this line is added or removed.*

#7125 — maker, landing prep round 4 of engine-followup-2 (id LANDING-FOLLOWUP-2), the one lifted cure round: one manifest-only commit on 642123fc9 that cures signing door 7123's B1 at its class, on claude/efu2-prep-7125 at e4e718aea07e624b78d3125c32d55591e6729b5c

**COMPLETE.** One commit, `e4e718aea`, changes only the manifest (`git diff --stat 642123fc9 HEAD` lists that file alone). The merge note no longer says anything about what main has changed, and one held report's reason no longer speaks of landed text. Door 7123's report and the third prep's report stand in the lane, and each of the door's six advisories has a row. Under main's engine, check and dry pass on a fresh clone of current main and on a stand-in with one more register entry. The hand's merge paragraph is byte-identical in all four rendered places on both, and the only differences between the two dries are generated (section 3). The B1 measure's outside list is `[]` on both. The screens read NEW 0, the lead reads FAILING 0, and the person-data guard passes. Both test modules are green on macOS under worker 7125. Nothing is pushed to origin.

**One departure from the substitute's text, which root and the next door should read first.** Q-007-SUBSTITUTE-1 §1.1 item 1 describes the engine as printing which files both sides changed, whether a hunk arose, and the entry number. Main's engine prints only the last of those three. Its texts give how many files stand at the tip's blob, which file a row resolves, and the entry's number; they name no both-sides list and do not say whether the register conflicted. Door 7123's A6 says the same of the second. Writing the parenthetical into the merge note would have put a new false sentence into main, so the note states only what the generated lines do say (section 1). This narrows a description. It leaves the decision's bound in place: the hand's text makes no claim about what main changed, no conflict claim, no hunk count and no entry number. Whether the engine should print the two missing facts is the follow-up the substitute's section 6 already names.

Worker 7125 (Opus 5.5), stream L, under root 6319. I checked the brief's sha256 with `shasum -a 256` before reading it; it printed the value I was given. STARTED records `2026-11-03T16:10:58.975377+00:00`, so the mandatory stop is 18:10:58Z and the hard stop 18:20:58Z. Every time below is UTC from `date -u` or a script's clock. The banner lane's count stands at 2 as this round is built, and a refusal of this round is the third.

Notation. `<H>` is the hand's checkout, read only. `<F>` is my folder outside every checkout: `<F>/clone` (a fresh clone of main, whose refs hold the branch for root and which carries no URL rewrite), `<F>/prep` (my worktree), `<F>/origin-i.git`, `<F>/origin-ii.git`, `<F>/origin-iii.git` (stand-ins), `<F>/dry-i`, `<F>/dry-ii`, `<F>/dry-iii` (their clones) and `<F>/merged` (a local merge for the tests, never pushed). `<S>` is my scratch folder. `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to this report's folder in W. B0 is the manifest's base `39432d8cf3698e2c5c53c455cf8a6389da70b460`; P3 is the third prep's head `642123fc9c977ed4572190a3f7dd2ddee174a7f4`; M is main `50c98fca56a8e7582fc20b75118fb3c0e0097103`.

## Built on

- `git ls-remote https://github.com/librationhq/platform.git` at 16:11:16Z printed `claude/efu2-prep-7101` at P3 and `main` at M; again at 16:23:50Z, the same two, and no `claude/efu2-prep-7125`.
- `git clone -q --reference <the hand's object store> --branch main --single-branch https://github.com/librationhq/platform.git <F>/clone`, `clone=0`; `git rev-parse HEAD` printed M.
- `git -C <F>/clone fetch -q origin claude/efu2-prep-7101:refs/remotes/origin/claude/efu2-prep-7101`, `fetch=0`, printing P3.
- `git -C <F>/clone worktree add -q -b claude/efu2-prep-7125 <F>/prep 642123fc9c977ed4572190a3f7dd2ddee174a7f4`, `wt=0`.

## The commit

| commit | tree | parent | message |
|---|---|---|---|
| `e4e718aea07e624b78d3125c32d55591e6729b5c` | `7b566e5d20c3d5c9ce9ca0f21b38775327530b87` | P3 | `msgs/m1.txt` (raw commit body equals the file: `msg cmp=0`), ending with the brief's two trailer lines |

- `git diff --stat 642123fc9 HEAD`: `tools/landing/manifests/landing-followup-2.toml | 60 +++++++++++++++++++++----` and `1 file changed, 52 insertions(+), 8 deletions(-)`.
- The message holds no Landing-Basis line.
- **Branch sha pushed:** none to origin, as the brief orders. To my local stand-ins only. The branch lives in `<F>/clone`'s refs.

## Files changed

| path | over P3 | lines | bytes | sha256 (16) | blob (12) |
|---|---|---|---|---|---|
| `tools/landing/manifests/landing-followup-2.toml` | +52 −8 | 580 | 29267 | `cb9cada97fa96b6e` | `6ec8ca4cf5ac` |

Outside the repository, under W/7125: `saves/` (two saves), `scripts/`, `evidence/`, `msgs/m1.txt`, this report and COMPLETION.json.

## (1) The cure of door 7123's blocking finding

The manifest's `merge_note` (now line 158, rendered at land-msg.txt line 26, its dry copy, banner.txt and the wrapped banner) dropped the two false clauses and the clause standing on them. Its whole new text:

> Each of the unit's original commits was made again, one for one, on the merge base, as the manifest's header comment says, and each later commit changes only the unit's manifest. The register of checker changes has its own row, a register append, which holds whichever way the file merges, clean or through a conflict: the result is the other side's register, whole, with the unit's added lines after it, unchanged, no line dropped, and the landing note the merge generates numbers the entry; any other shape refuses. This paragraph says nothing of what the other side has changed. The engine's own lines, generated at each dry, say how many files stand at the tip's blob and which file the row resolves, and give the entry's number.

Each clause, against the code or a measure:
- The first sentence: `replay_7125.py` at my head (section 4).
- "holds whichever way the file merges": `merge.py`'s `register_append` handles both a conflicted file and a clean one, and `clean_ok` admits the file in either set (the `must`/`may` test in the merge). I witnessed both cases. On (i) and (ii) `git merge-tree --write-tree --name-only` exits 1 and names the register. On the extra stand-in (iii), at the earlier main `95510fb1c`, it exits 0, and `check` and `dry` pass there too.
- "the result is the other side's register, whole …": `res = rh + x`, then the generated note, on either path.
- "any other shape refuses": the same function refuses more than one hunk, a main side that would drop a line, a tip side that is not the addition, and a clean file that is not that result.
- The last sentence, in every rendered place: the banner's "A MERGED STATE" gives the count at the tip's blob and names the resolved file; land-msg.txt lines 21-23 give the count, the list and the resolved file; "The numbers" gives the entry's number in both.

I did not take door 7123's first offered form (state what is measured at the base); the substitute's decision rejects it.

## (2) The sweep: every hand sentence asserting anything about main's state since the base

I searched the whole manifest, comments included, for `conflict`, `clean`, `moved`, `since`, `next`, `main`, `trunk`, `other side`, `landed`, `before`, `after`, `already`, `now`, `hunk`, line and byte figures and every run of two or more digits, then read each hit and each field by eye. Line numbers are at my head.

**Changed:**
- 158 `merge_note`: section (1). It asserted which files main changed and that the register does not conflict.
- 134 `not_carried`, maker 7045's reason: "in no landed text" asserted something about main's whole landed corpus, which a later landing could change. It now reads that the screen finds two runs of its text in a rulings record and classes them as new, which is what the screen does (`NEW 2` under both instrument copies, section 6).

**Changed to stay true of the population, not of main's state:**
- 13-15: the third prep's sentence now also names a fourth, and each one's cause is a signing door's refusal of the prep before it.
- 36-38: the lane comment now names the first three preps' reports and the two banner doors' after the second's and the third's. Line order in the lane: 7078, 7091, 7097, 7101, 7123.
- 40-43, added: a comment saying what the merge paragraph states, what it does not, and that those facts stand in the engine's lines only "so far as the engine prints them".
- 48 `[unit].branch`, 113 `final_maker`, 128-129 the two new lane rows.

**Kept, each with why:**
- 7-8 (the first follow-up's head merged as one squashed commit), 17-20 (the landed manifest of the landing engine, its glob, the names it matches): facts about landings before the base, which no later landing changes.
- 13 "once the record heading ruling 320 was on the trunk": the one case the substitute's item 2 names as staying. Ruling 320's heading is on main.
- 28-31 (every save's form; none a disclosed-substitution save): true of all 20 saves (section 5), and about the saves, not main.
- 54 `[deps]` comment: what the unit adds and moves, not what main holds.
- 68-108 the `[[basis.cites]]` rows' file, line and opening: `check` reads each against the cited line on the main it dries on, so a stale cite refuses instead of going false. Check passed on both stand-ins.
- 90, 108 "now guards", "now reads": "now" means the engine after this unit, not main today.
- 147 and 150 what it does not do: about the unit's save tool and about earlier texts. 149 "adding its entry after the register's last line": what the row does, on any base (`rh + x`).
- 152 `what_does_not_change`: what this unit leaves alone. It is about the unit's diff and holds whatever lands first.
- 154-155 `checker_moves`: 154 is about the unit's diff, and 155 is the row's rule, with no number in it.
- 132, 133, 135 the three prechecks' reasons: about those reports' text.
- 448 (7058's A5, "the base moved after the precheck read the unit"): a move before the base was chosen, in the past of every landing order. Its statement about the register is 7097's cure, untouched.
- All other rows: each is about a door's finding, the save tool or the unit's own makers. None names a file main changed, a conflict, an entry number (the manifest holds no `41` or `42`: the search above finds neither outside shas) or a byte count the dry prints.
- Comments and rows naming "the later maker's change" or "no prep changes a line of the entry": about the unit's own history.

**Left under R1, not manifest text:** the register entry's own italic note says ruling 320 is cited from main once the record numbering it has landed, before this unit. Door 7123 read it as true, it holds on every order since #352 landed, and R1 forbids a line of the entry.

No sentence of the class needed an engine byte or a line of the entry, so the substitute's INCOMPLETE case does not arise.

## (3) The witness: two dries under main's engine

`scripts/standin_7125.sh`: (i) `<F>/origin-i.git` with main at M and a fresh clone of it. (ii) `<F>/origin-ii.git` with main at `3e648ed6fd8e4e4b16d47ec7d87c8d77770f275a`: one single-parent commit on M, in the `land:` subject form, whose only change appends a fictional register entry and its landing note (`1 file changed, 6 insertions(+)`, 7090's form applied to a bare entry). Each clone reports porcelain 0 before and after. Both hands hold `<H>`'s 18 saves for this unit and my two (`20`). Nothing here reaches GitHub, and the engine says each origin is a stand-in.

Verbatim lines, with this report's real save in place, are in COMPLETION.json, because a report cannot hold the digest of its own saved form. With a provisional save of the same head, `evidence/w2-t1-*.txt` and `evidence/w2-t2-*.txt`:
- `t1 check exit=0: CHECK: every pre-merge refusal passed for LANDING-FOLLOWUP-2 on main at 50c98fca5; register entry 42 is next; nothing written`
- `t1 dry exit=0: PACKAGE b14bacb4a19702ff — the texts are in <S>/w2/w2-t1-out; the signing door's report must quote this line.`
- `t2 check exit=0: CHECK: every pre-merge refusal passed for LANDING-FOLLOWUP-2 on main at 3e648ed6f; register entry 43 is next; nothing written`
- `t2 dry exit=0: PACKAGE 223e63e592e3de62 — the texts are in <S>/w2/w2-t2-out; the signing door's report must quote this line.`

**The merge sentences compared** (`scripts/witness_7125.py`, `evidence/witness-t.txt`; the wrapped banner read with its prefixes stripped and its lines joined). The same result on the final rehearsal is in `evidence/witness-f.txt`:
- `land-msg.txt: i a2fd1d48e25dc346 ii a2fd1d48e25dc346 i==ii True ==merge_note True chars 733`
- `dry/land-msg.txt`, `banner.txt` and `banner-wrapped.txt (joined)`: the same digest, `True`, `True`, 733.
- `merge paragraph byte-identical in all four and equal to the manifest: True`
- `refused clauses or an entry number in the merge paragraph: []`
- `hand fields 76; not found whole in land-msg i [] ii []`: all six substance fields and all seventy decision rows stand whole in the message on both.

**Where the generated lines differ, every word difference:**

| text | (i) | (ii) |
|---|---|---|
| land-msg.txt and its dry copy, the What changes line | `50c98fca5.` | `3e648ed6f.` |
| land-msg.txt, its dry copy, both banners, The numbers | `42,` | `43,` |
| the same, the landing-order list | `#348) and`, `#354);` | `#348),`, `#354) and 42 (STANDIN-7125 ...);` |
| land-msg.txt and its dry copy, the Reversal line | `42` | `43` |
| log-entry.txt | `42,` | `43,` |
| DRY-STAMP.json | base, package, four text digests | the same keys, their values |

The six READMEs are `equal`. Every difference is an engine-generated line, and none is in a hand-fed clause. The hand's clauses are true on both by section (1): the register conflicts on both, and the row's result is the one stated.

**Two extra runs the decision does not ask for:**
- (iii), main at `95510fb1c`, before the register moved: `x3 check exit=0: … on main at 95510fb1c; register entry 41 is next; nothing written` and `x3 dry exit=0: PACKAGE a76e1cfbb8eb4d40 …`. `git merge-tree` exits 0 over that base, and the merge paragraph's digest is the same `a2fd1d48e25dc346`. So the paragraph is measured on a base where the register merges clean and on two where it conflicts.
- My head's engine on (i): `h1 check exit=0` and `h1 dry exit=0: PACKAGE 108cd3c80d0af0ed …`. Same paragraph digest, both banners `equal` to main's engine's, and `hand fields 76; … []`. Under it the texts differ from main's engine's as door 7123's section 5 describes; I did not re-itemise that word by word.

## (4) The replay, re-run at my head

`scripts/replay_7125.py` (`evidence/replay-head.txt`): `originals 21 re-made 21 merges 0`; `register-touching re-made commits 6`; `later e4e718aea parent-is-prev True [['M', 'tools/landing/manifests/landing-followup-2.toml']]`; `prep commits after the replay 4 all only the manifest True`; `unit paths base..head 8 = replay paths + manifest True`; `RESULT mismatches 0 []`.

## (5) Door 7123's report, the other save and the population

- **Door 7123's report**: `saves/DOOR-LANDING-FOLLOWUP-2-banner-r2-7123.md`, 32,480 bytes, sha256 `6491f1cf1f345d600778564bf6c4d4142d014f2753ff4fad4d55ebf51959adbf`. It is the header line, one empty line, then W/7123/FINAL.md (32,365 bytes, sha256 `e5a59983…`, the value in my admission record) byte for byte (`save equal True`). In the **lane**, last, `last = "REFUSED"`.
- **The third prep's report** `M-LANDING-FOLLOWUP-2-prep-r3-7101-report.md` (22,142 bytes, sha256 `353cadbe…`, equal in `<H>` and in W/7101/saves) moves from final maker to the lane, between 7097's and 7123's.
- **The final maker** is this report: `M-LANDING-FOLLOWUP-2-prep-r4-7125-report.md`, `sha256 = "at-dry"`, saved in the same form under `saves/`.
- **How `carry.report` reads each**: door 7123 round 2, maker 7101 round 3, maker 7125 round 4, under main's engine and my head's, each with `guard passes` (COMPLETION.json).
- The generated texts now say `9 door reports carried, of the 12 …; of the carried, 4 ending REFUSED and 5 ending SAFE`, the engine's count, the signing door's placeholder among the SAFE.
- `check` passing means each of the 20 names the glob matches is carried, final maker or named not-carried.

### Door 7123's advisories, one row each (lines 546-580, door 7123, round 2)

- **A1** (KEEP-BRANCH): left with the hand, and the row says so. After this commit the branches to keep include `claude/efu2-prep-7101` and `claude/efu2-prep-7125`.
- **A2** (a count in 7097's report): noted; pinned bytes, and no hand sentence restates it (`grep` of the manifest for that save's id finds only its lane row). Nothing to cure.
- **A3** (the entry's three clauses): left under R1, as the door and earlier doors weighed them.
- **A4** (the records parts' forms): noted, and the row keeps the condition: run from a clone of the merged tree. I did not run `records`; the brief forbids it. My `h1` dry shows that engine's texts, not the records parts' own.
- **A5** (7078's heading): noted; pinned bytes, and its body states the exception. Nothing to cure.
- **A6** (the class): answered by (1) and (2). The row states the form, scoped to hand text about the merge.

## (6) Ruling 241 and the private-reference count

Positions and classes only; no span is printed here or in `evidence/`.

- **File mode, both instruments**: W/6509's `r241_6509.py` run unchanged, and a copy whose only change is its M line set to M (`scripts/r241_6509_m7125.py`; `diff` shows line 13 alone), each through `scripts/texts_7125.py` (`evidence/screens-texts.txt`), over the twelve files of each dry, the two wrapped banners with prefixes stripped and lines joined, the committed manifest, my message and door 7123's save. Each instrument's last line: `TOTAL files 29 NEW 0 private-reference lines 0`.
- Row by row, each the same under both instruments except as stated: land-msg.txt and its dry copy `PRIOR 3` each; banner.txt `PRIOR 2`; banner-wrapped.txt `PRIOR 1` on (i) and `FAILING HITS: 0` on (ii); the joined wrapped banner `PRIOR 2` on both; log-entry.txt `PRIOR 1`; README-doors.md `PRIOR 2`; each of the five other READMEs `PRIOR 1`; DRY-STAMP.json `0`. The manifest `FAILING HITS: 2 | by class: {'PRIOR': 2}`, the two known rows; my message `FAILING HITS: 0`; door 7123's save `FAILING HITS: 8 | by class: {'PRIOR': 8}`. I read the one row differing between the dries as the wrap's, since the joined reading is equal; I did not trace it further.
- **E2-P** (`scripts/e2p_7125.py`, W/6591's pattern): `E2-P lines [] <HOME>-token lines 0` for door 7123's save, the manifest and my message.
- **The lead** (`W/STREAMS/tools/r241_lead.py` copied with only M set to P3, `scripts/r241_lead.py`) over my commit: `T1 lines 16 T2 added non-empty lines 46`, `rulings files 18 founder files 17`, `FAILING HITS: 0`.
- The manifest's 7045 row, re-measured on that held save's bytes (`evidence/screen-7045.txt`), each instrument: `FAILING HITS: 6 | by class: {'NEW': 2, 'PRIOR': 4}`, the two NEW rows at its lines 85 and 86, length 24 each. So the row's "classes them as new" holds under both. That save stays held.
- This report, its save, door 7123's save and 7101's save, screened last: COMPLETION.json's rehearsal lines.

## (7) The person-data guard

`scripts/priv_7125.py` runs main's `carry.guard` over both dries' 24 text files, the manifest, the 20 saves and the 25 commit messages (`evidence/priv-t.txt`, and `evidence/priv-f.txt` with this report's save):
- `items 70 texts 24 saves 20 messages 25`, `guard refusals []`.
- Home path 0, account name 0, temporary folder 0, e-mail other than the trailer's no-reply address or example domains 0, phone shape 0.
- Leading-tilde paths and the users-folder shape occur only in the three held prechecks. The bracketed folder name occurs in lane saves 7022, 7029, 7050 and 7097 and in held 7045, each a name standing for a folder (door 7123's A2 and section 8).
- No member-facing words are in the package, and I wrote none. Nothing to seat.

## (8) The B1 measure on both

`scripts/b1_7125.py` is W/7101's, re-pointed, reading each dry's texts, the joined wrapped banner and the committed manifest (`evidence/b1-t1.txt`, `evidence/b1-t2.txt`, and `-f1`, `-f2` on the final rehearsal). Each of the two:
- `own-words rulings-file cites 33, outside the law list 0`
- `law-list rulings [13, 64, 123, 278, 279, 286, 287, 290, 320]; rulings the texts name [13, 64, 123, 278, 279, 286, 287, 290, 320]; named outside the list []`
- `outside list []`

## (9) Tests

`scripts/tests_7125.sh` ran on `<F>/merged`, local merge commit `dd6bc4a1c835`, whose parents are M and my head, with the register resolved by the row's rule (`scripts/merged_7125.sh`, `evidence/merged.txt`: `merge=1 conflicted [exchange/CHECKER_CHANGES.md ]`; never pushed), with SPINE_TEST_WORKER = 7125. Before it began, the oracle count read 0 and the gate marker was absent; each log opens with `oracle 0 gate-active no`. Verbatim summary lines (`evidence/tests-summary.txt`):
- `engine-mac314: Python 3.14.3 Ran 125 tests in 551.989s OK 16:30:00Z engine-mac314 exit=0 skip-lines 0`
- `fictional-mac314: Python 3.14.3 Ran 13 tests in 23.002s OK 16:21:11Z fictional-mac314 exit=0 skip-lines 0`
- `containers-7125 [] porcelain-lines 0`: no container of mine exists, and the merged tree is clean.

## What the brief asked that I did not do, and what is not established

- I did not write the substitute's parenthetical into the merge note (the departure at the head of this report).
- I did not push to origin, run `run`, `gate` or `records`, write in `<H>`, save into REC, or land.
- I ran no 3.12 or Linux-image run; the brief names macOS for the two modules, and a local pass does not prove CI.
- **Not established:** root's own dry with this report's real save in REC; CI's run; whether a signing door reads the re-worded sentences as I do; the truth of the hand's sentences on a base other than the three I dried (the argument for any base is the row's code in section (1), not a measure).
- The stand-in (ii) is one register entry alone. A real landing also adds evidence files, a banner and a log entry. Main at (i) has such a real landing past the base, and that is the reach of this witness.

## For root

1. The branch is in `<F>/clone`'s refs only, and its objects are partly borrowed from the hand's store through the clone's alternates. Root's scan comes before any push. KEEP-BRANCH now covers `claude/efu2-prep-7101` and `claude/efu2-prep-7125` beside `-7091` and the unit's own branches.
2. REC needs two new saves, each byte for byte from `saves/`: `DOOR-LANDING-FOLLOWUP-2-banner-r2-7123.md` and this report's.
3. The next signing door's report must be named `DOOR-LANDING-FOLLOWUP-2-banner-r3-NNNN.md`, as the substitute's item 6 says. Its count: 2, a refusal being the third.
4. Before any re-dry on a moved main, the hand's sentences to re-read are the merge note at 158 and the reason at 134 (the substitute's 1.2 item 3). By this round's measure they should read the same; that is a claim until you read them.
5. The lift's other conditions in the substitute's 1.2 (the signing window, the lapse on Saturday) are root's and I took no step on them.

## Revert

The branch exists in `<F>/clone` and my stand-ins only. To drop it: `git -C <F>/clone worktree remove <F>/prep`, then `git -C <F>/clone branch -D claude/efu2-prep-7125`; P3 and `claude/efu2-prep-7101` are untouched. To undo only my commit on the branch: `git -C <F>/prep revert e4e718aea07e624b78d3125c32d55591e6729b5c`. After a landing, the landing commit's own reviewed reversal applies.

## Slips, disclosed

1. My first commit was `23f1528ad17f7399d5841be40a1d8f069b74c646`. After its first dries, reading the rendered text, I found two sentences of my own that said too much. The merge note said it held "nothing about any one base" while its first sentence names the merge base, and A6's row said the merge facts the engine measures stand in its lines, when the engine measures a conflict and does not print it. I re-worded both and amended my single commit, giving `e4e718aea`, then rebuilt the stand-ins (the script deletes and re-creates them), so no ref was force-updated. Nothing of the old head reached origin. Its captures are under `evidence/old-head-23f1528ad/` and witness nothing about the final head.
2. To re-word, I stopped my own module runs and my own texts screen, which had just begun on the old head, and removed my merged tree. They had printed no result I claim. My first stop used a process lister with a shell-variable bug, so it missed some of mine. I listed again, by arguments and parent, and stopped the rest each by its own process id. That listing also showed another worker's screen process over its own clone (a different unit's folder); I left it alone. No container of mine existed (`docker ps -a` with my id's name filter printed nothing).
3. A zsh `$HD:tools/…` spec without braces lost its first character to the `:t` modifier, a known zsh trap I should have braced against. So the first copy of the manifest for screening was empty, and the first screen's `landing-followup-2.toml` rows measured nothing. I re-extracted it braced (`show=0`, `cmp=0` against the worktree) and screened again. Those captures are in the old-head folder too, and section 6's rows are from the re-extracted file.
4. My clones and worktrees check out whole trees, walled folders included. I opened none, and every search named its own files.
5. The test and screen drivers start with `nohup … &` as the brief's test rule names, and the test driver backgrounds one module with `&` inside the script, as 7101's did.
6. The commit and the local test merge use the repository's configured identity or a fixed fictional one for the stand-ins; no file I wrote holds the former.
7. Two dries beyond what the decision asks (section 3's extras). They only read.

COMPLETE
