*Saved verbatim from the report of maker 7063 on EM-1-J6; nothing below this line is added or removed.*

# 7063 MAKER EM-1-J6: the records placement after door 7059 and maker 7062, one manifest-only commit (COMPLETE)

Worker 7063 (maker, stream L, root 6319). One commit on `claude/em1-j6-prep-7023` over maker 7062's head `ac84fe8ecdedd10f9eff105a302ca595814edad1`: `78f7dd27355ef71a6930180f6fc58a168906f57f`. It changes only `tools/landing/manifests/em-1-j6.toml`. Not pushed, as the brief says.

**Status in one paragraph.** Door 7059's report is now a lane row, pinned at its save's sha256 and typed as ending REFUSED; it passes the three carry screens, so no not_carried row was needed. Maker 7023's report moves from the final maker to the lane at its REC sha256, and maker 7062's report joins the lane. The final maker is now this report, `M-EM-1-J6-prep-r3-7063-report.md`, pinned at dry. Each of 7059's fifteen advisory ids has its own decisions row: two answered by 7062's commits, two routed by the hand, two left as worded or as classed, and nine noted. Held precheck 6575 stays held, and its reason is re-worded so that it is true. The sweep re-worded four header comments that the placement made false or incomplete (section 3). Every screen and engine check the brief names passes on the committed bytes (section 5). With three more reports, the records lane exceeds 650,000 bytes and the engine splits it into two parts (section 4). No manifest sentence claims one part.

Notation. `<H>` is the hand's checkout, `<P>` the prep worktree the brief names, `<S>` my scratch folder, and W the reviews folder. I read only in `<H>`, never in root's ceremony folder, and ran no `check`, `dry`, `run`, `gate` or `records` anywhere. Times are UTC from the system clock. My start file records 2026-11-02T22:33:50Z.

## 0. The tip, the commit, the file

| item | value | command, then result |
|---|---|---|
| brief | sha256 as the caller gave | `shasum -a 256 W/7063/BRIEF.md` printed `794dcf1e04bf49cea690ab720e5910705037f6d848a1012af20f55e040570fba` |
| tip before my commit | `ac84fe8ecdedd10f9eff105a302ca595814edad1`, branch `claude/em1-j6-prep-7023`, worktree clean | `git -C <P> rev-parse HEAD`; `git -C <P> status --porcelain \| wc -l` gave `0` |
| my commit | `78f7dd27355ef71a6930180f6fc58a168906f57f`, parent `ac84fe8ec` | `git -C <P> log --format='%H %P' -1` |
| changed paths | the manifest only | `git diff --stat ac84fe8ec HEAD` gave `1 file changed, 109 insertions(+), 9 deletions(-)`; `git diff --name-only ce5dbacc9 HEAD` (the doored head, rule R1) gave only `tools/landing/manifests/em-1-j6.toml` |
| every prep commit | each changes only the manifest | `git diff --name-only <c>~1 <c>` for `64e476e8f`, `86e19764e`, `b716065f0`, `ac84fe8ec` and `78f7dd273` printed only the manifest, five times |
| trailers | the brief's two lines, last | `git log -1 --format=%B HEAD \| sed '/^$/d' \| tail -2` printed the Co-Authored-By line naming Claude Opus 5.5, then the Claude-Session line naming this session |
| hooks | none would run | `git config --get core.hooksPath` exit 1 |
| commits over the base | 16 | `git rev-list --count 7d9185ace..HEAD` gave `16` |
| origin's head of the branch | `86e19764e54b…` (root's push), so `b716065f0`, `ac84fe8ec` and `78f7dd273` are local only | `git ls-remote origin refs/heads/claude/em1-j6-prep-7023` |

**The file changed.**

| path | before (`ac84fe8ec`) | after (`78f7dd273`) | diff |
|---|---|---|---|
| `tools/landing/manifests/em-1-j6.toml` | 727 lines, 32,567 bytes, sha256 `9a6b2de7230c9297` | 827 lines, 36,470 bytes, sha256 `0c08620c24c4df67` (blob `ca00681b0`) | +109 −9 |

`git show HEAD:<manifest> | cmp - W/7063/evidence/em-1-j6.toml` gave `cmp=0`, so the screened copy is the committed blob.

## 1. The placements, each with its sha256

Each new save is the header line of 7023's saves with the role and unit filled in, one empty line, then the unit's FINAL.md bytes. `W/7063/scripts/make_saves.py` wrote each with exclusive create, read it back, and checked both the whole file and the bytes after the header (`equal True` for both).

| report | save name (REC) | source FINAL.md | save bytes | save sha256 | placed |
|---|---|---|---|---|---|
| door 7059 (banner, REFUSED) | `DOOR-EM-1-J6-banner-7059.md` (the name 7059's own brief gives) | 74,409 bytes, sha256 `af14dd6288ca0e55` | 74,513 | `08c71bbbd074b79f3e96bcae81ee7dc51d51e779271b29914d2e06d4fde018e0` | lane, `last = "REFUSED"` (manifest :264) |
| maker 7062 (cure of 7059's B1-B4) | `M-EM-1-J6-prep-r2-7062-report.md` (7023's form, `prep` layer, its second round) | 34,104 bytes, sha256 `1bf4d5e89f83eb2a` | 34,209 | `57edb4f40a18205c5c8aa9629da52c7155d0deea65e8765ec0f11035592ecd15` | lane (:265) |
| maker 7023 (the prep) | `M-EM-1-J6-prep-7023-report.md`, unchanged, already in REC | 48,439 bytes, sha256 `b8bf01ef18c0989a` | 48,544 | `bea52fae71e3412f44ae357105264d7f8e047c5c5cdbc3c0ba12e0d74b22c3f1` | lane (:263), no longer the final maker |
| maker 7063 (this report) | `M-EM-1-J6-prep-r3-7063-report.md`, the name the brief gives | this file | in COMPLETION.json | `at-dry` | `final_maker` (:253) |

- 7059's save sha256 equals the save-form digest 7059 recorded in its own COMPLETION.json.
- 7023's REC save and its copy in W/7023/saves both hash to `bea52fae…` (`shasum -a 256` of both). Its name does not change, so I prepared no new save for it.
- My own save is written after this file is final, as the brief orders. Its digest and screens are in W/7063/COMPLETION.json, not here.
- The lane rows are ordered by time of writing after the earlier eight: 7023, then 7059, then 7062. A maker row types no `last`, as the earlier maker rows do not.
- **6575 stays not_carried** (:283). Its reason now says that it writes one path in the system's temporary folder, outside every folder the hand's private-reference rule names, and that the hand keeps it back for now. I quote none of the report. The class came from a test that printed booleans and a length, never the path (`tokens 1`; not under the session scratchpad, no home or account, no campaign folder, no walled name; 17 characters, 3 segments). Rule E2-P (DECISIONS, 2026-10-27T12:54Z) names those folders and calls a generic mention of a system directory no private reference. The old words, "a private location", were therefore false.

## 2. The decisions rows: door 7059, round 1 (manifest :738-827)

The round is the one the save's name gives (no `-rN-`, so the engine reads the first), and the engine's own `texts.advisories` accepted every row (section 5). Each id has its own row. My script's count printed: `advisory ids in the report 15 True | ids in rows 15 True | duplicates 0`.

| id | 7059's advisory, in my words | disposition's form | what makes it true |
|---|---|---|---|
| A1 | the title compresses the clock and the claim | noted | 7059 found the title true as a summary of what the body states |
| A2 | the register's entry 32a basis line overstates the trailers | routed by the hand, to the next records landing, as a dated note on that basis line | root's placement ruling 3 in the brief; the register is not in this manifest |
| A3 | 6487's held reason misstated where the guard reads | answered by commits `b716065f0` and `ac84fe8ec` | `git diff 86e19764e b716065f0` re-words 6487's reason to read over the code without this unit; `git diff b716065f0 ac84fe8ec` re-words it again to the form at :277, with the same claim |
| A4 | 6575's held reason called its path private | routed by the hand: the report stays held, and its reason is re-worded | root's ruling 3; this commit's :283 |
| A5 | the lane paragraph said both clock-out doors stopped before reading the unit | answered by commit `b716065f0` | `git diff 86e19764e b716065f0` changes that clause to say the clocks ran out before either finished its review (:35) |
| A6 | a fifth 2026-10-01 blob holds one leading-tilde line | noted | what the blob holds belongs to the hand's own account of the push; the manifest describes those folders by folder, count, worker and name prefix (:60-64) |
| A7 | the engine's phrase for the unit's own commits counts the prep | left as worded | the phrase is the engine's own, and 7059 found both counts true by its definition |
| A8 | no generated text says 6568's B1 was cured | noted | the engine has no field for a cure |
| A9 | 7023's verdict cell points to a revert note | noted | the cell is the engine's rule for a last line that is no verdict word |
| A10 | the behavioural claims rest on others' work | noted | 7059 read at diff level and ran no test |
| A11 | investigator 5116's lock bundle is outside both name forms | left as the door classed it | the folder's names hold no `-EM1-` or `-J6-` (`ls` of that REC folder, then a count, gave `0`), so the earlier record's patterns do not reach it |
| A12 | a brief placed the resolved files in the wrong console | noted | the same form as the existing row for 6442's A4 |
| A13 | the lead tool lacks root's two citation classes | noted | the tool is the hand's, and 7059 classed the extra rows itself |
| A14 | the bridge's disclosure goes to the pull request's body | noted | as 7059 says |
| A15 | for root: never the signing door; name it in the next manifest | noted | this manifest's records table names the report in the lane, never as `signing_door` |

The disposition texts are the manifest's own. Each passed main's field rule (no two-digit run, no sha shape outside double quotes, no carry word, no banned word). The two shas stand in double quotes, which the corpus of 7062's report, now in the lane, holds verbatim. No row claims an answer by my commit, and no row claims an answer the diff does not show. 7062's commits answer only A3 and A5. I checked A6 and A11 against `git diff b716065f0 ac84fe8ec`: that commit's new earlier-record comment does not mention either matter, so neither is called answered.

## 3. The sweep: every comment, field and row at `78f7dd273`

Made false or incomplete by the placement, and cured:
- **:15-16, the signing door.** The paragraph described the signing door as a banner door that reads a dry run's PACKAGE line. Door 7059 is such a door, and it now sits in the lane. Added: a banner door whose report ends REFUSED signs nothing, and 7059's report, on an earlier package of this manifest, is named in the lane like the other door reports. This matches `checks.inputs`, which admits a signing door only when its report ends SAFE.
- **:18-23, the final maker.** It said 7023's report is and stays the final maker. It now names this report, says its commit adds the placement as it now stands and re-words the sentences that placement made false, and keeps the at-dry clause. It names the earlier prep commits, each changing only this manifest: 7023's added it, the hand's followed, and 7062's two came after. Section 0 measures both claims.
- **:27-31, the save names.** The layer list named only `em1`, `j6` and `cure`. 7023's save already used `prep`, and the new saves add a second and third `prep` round and a `banner` name. Added: `prep` for the landing prep's commits on this manifest, and `banner` for a banner door's reading of a package, in the signing door's name form. With this, "So a round number is a layer's own" holds for the prep rounds (7023 first, 7062 r2, 7063 r3) and for the banner.
- **:33-39, the lane paragraph.** It said two door reports are held for another reason. With 6575's reason made true, a third door report is clean on all three screens and still held. I kept lines :34-37 byte-identical and added :38-39, which name the third and its reason.
- **:283, 6575's reason** (section 1).

Read and true as they stand:
- **:1, :3-8** (the unit, the id and the glob). The glob still matches only this unit's saves, 7059's and 7062's among them (section 5, the inputs control).
- **:10-11** (`tip = "self"`) and **:24-25** (the save form). The form is true of the three saves added and of the 27 already in REC.
- **:41-42** (the basis), **:44-47** (the settings row), **:76-78** (`[deps]`) and **:99-101** (the map): untouched by the placement.
- **:49-66** (the earlier record). Its closing sentence says the reports the texts count are those in the records table: the lane, the not_carried rows, the final maker and the signing door. That still holds, and the three new reports are in that table.
- **:238-251** (`split_bytes`). Its figures are dated to 7023's measurement (7062's B3 cure) and stay true as dated. The allowance A covers the code PR's two reports. Those are now this report and the next signing door's, and this report is far below the 114,238-byte maker allowance (its size is in COMPLETION.json). "The same value splits the records lane" is now true in act: two parts (section 4).
- **The 20 cites, `[unit]`, `[merge]`, `[basis]` and `[substance]`.** No field speaks of the final maker, the lane, the doors or a count of reports.
- **The 71 earlier decisions rows.** Those that touch this prep or the placement still hold: 6487 A5 (the engine places reports by the records table); 6581 A1 (fresh doors read the same head); 6583 A10 and A11 (owed beyond this prep); 6568 A1-A5 and 6575 A1-A4 unchanged.
- **The not_carried rows other than 6575's:** unchanged, and none speaks of 6575 or the lane.

Counts, doors, REFUSED and the split. The manifest's comments type no count of reports, doors, REFUSED or parts, so the added rows falsify none there. The engine generates the counts. Section 7 gives what it should print, derived and labelled as such.

## 4. The records lane against the 650,000 split

Measured with main's `carry.lanes` (signing placeholder) and `carry.part_bytes` over the scratch copy of REC (`W/7063/evidence/engine-check-standin.txt`):
- `records lane: reports 11 save bytes 663830 carried bytes 664396`. The save bytes are the sum of the eleven saves; the carried bytes include the four disclosed `<HOME>` headers of 6340, 6442, 6527 and 6572.
- `whole lane as one part, part_bytes 686515`. That is over the 650,000-byte threshold, so the engine splits.
- `lanes: ... | records parts 2 [9, 2] | limit 650000 cap 800000`
- `part 1: 9 files, part_bytes 576332`: the earlier eight, then 7023's report.
- `part 2: 2 files, part_bytes 122853`: 7059's and 7062's reports.

Each part is under the threshold. No sentence in the manifest says the lane is one part.

## 5. The screens and the engine, each with its verbatim result line

The gate marker was absent at each check: at 22:42:20Z `ls` found no such file, and at 22:52:44Z `test -e` exited 1. The oracle count printed `0` at 22:42:20Z. I ran no test, module or container.

| what | command (abridged) | verbatim result line |
|---|---|---|
| tool copies | `W/STREAMS/tools/r241_lead.py` copied as `W/7063/r241_lead.py` with M = `ac84fe8ecdedd10f9eff105a302ca595814edad1` (sha256 `39b6dfc162be2fc1`); `W/6509/scripts/r241_6509.py` (sha256 `52c7294d196ffd55`) copied as `W/7063/r241_6509_M7849c9f91.py` with M = `7849c9f919081552296af1bccaf2abe4dd27a43c` (sha256 `ffd0783d6fff061f`) | `diff` of each pair shows one changed line, the M assignment (line 9; line 13) |
| lead screen over my commit | `python3 -I -u -c "<chdir to <S>, run_path>" W/7063/r241_lead.py <H> 78f7dd273…` (exit 0) | `FAILING HITS: 0`. T1: one run passes as `session URL`. T2: five pass as `path`, at :253, :263, :264, :265 and :283 |
| 6509, the whole manifest | `python3 -I -u W/7063/r241_6509_M7849c9f91.py <H> ac84fe8ec… --textfile W/7063/evidence/em-1-j6.toml` (exit 0) | `FAILING HITS: 19 \| by class: {'PRIOR': 19} \| T1 0 T2 19 \| messages 0`. **NEW 0.** The rows sit at :4, :14, :34, :113, :125, :131, :149, :247, :248, :271, :291 (twice), :292, :301, :302, :306, :309 (twice) and :587, and none is on a line my commit adds or changes |
| 6509, my commit in range mode | `… <H> 78f7dd273… --frm ac84fe8ec…` (exit 0) | `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 1` |
| 6509 on 7059's save | `… --textfile W/7063/saves/DOOR-EM-1-J6-banner-7059.md` (exit 0) | `FAILING HITS: 15 \| by class: {'PRIOR': 15} \| T1 0 T2 15 \| messages 0` |
| 6509 on 7062's save | `… --textfile W/7063/saves/M-EM-1-J6-prep-r2-7062-report.md` (exit 0) | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11 \| messages 0` |
| 6509 on 7023's REC save | `… --textfile <H>/exchange/session-2026-10-11-claude/M-EM-1-J6-prep-7023-report.md` (exit 0) | `FAILING HITS: 15 \| by class: {'PRIOR': 15} \| T1 0 T2 15 \| messages 0` |
| 6509 on the earlier eight lane saves, at this M | the same, each (exit 0 each; `W/7063/evidence/r241_lane8.txt`) | NEW 0 in all eight: 6340 PRIOR 15, 6442 13, 6480 20, 6527 16, 6568 14, 6572 15, 6583 14, 6584 31 |
| carry.guard at main's engine | `PYTHONDONTWRITEBYTECODE=1 python3 -I -B W/7063/scripts/guard_saves.py <S>/main-clone <S>/hand <the eleven lane paths>` (exit 0; `evidence/guard_lane11.txt`) | `guard pass` on all eleven. The three new: 7059 `kind door agent 7059 round first \| subs 0 \| carried bytes 74513 … last 'REFUSED' \| B headings 4 \| guard pass`; 7062 `kind maker agent 7062 round 2 \| subs 0 \| carried bytes 34209 … guard pass`; 7023 `kind maker agent 7023 round first \| subs 0 \| carried bytes 48544 … guard pass` |
| E2-P scan, new saves | `python3 -I W/7063/scripts/e2p_scan.py <save>` (counts and line numbers only) | 7059: `no hit on any pattern`; 7023: `no hit on any pattern`; 7062: `system temporary folder (generic): 2 at lines [63, 171]`. Both are the bare name of the system's folder written in backticks in 7062's own prose (its FINAL.md :61 and :169), not under the scratchpad and holding no home path or account. Under E2-P that is no private reference |
| E2-P scan, the eleven carried forms | the same over each lane report's `carry.carried_bytes` (`evidence/e2p_lane11_carried.txt`) | home path, account name, tilde and absolute home-rooted path: 0 in all eleven. Folder-name lines: every one in 6340, 6442, 6527, 6572, 6583 and 6584 stands on a line holding `<HOME>`. 6568 has one such line without it (:154), and 6480 has three (:28, :67, :206): 7059's section 8 judged those to be lists of scan patterns, and I did not re-judge them |
| TOML | `python3 -I -c "import tomllib; …"` | `tomllib: parsed` |
| main's engine | a fresh shared clone of main at `7849c9f919081552296af1bccaf2abe4dd27a43c` in `<S>` (clean, HEAD verified; no `__pycache__` after), imported with `PYTHONDONTWRITEBYTECODE=1 python3 -I -B W/7063/scripts/engine_check.py … 78f7dd273… 2026-11-03` (exit 0) | `load: ok; digest f281c2de71a5b518d9932a8a268a545eeeeb6b4b7e6db8c803d6ab37b7c96de0`; `rows: lane 11 not_carried 18 decisions 86 cites 20 final_maker M-EM-1-J6-prep-r3-7063-report.md at-dry`; `checks.inputs: ok`; `checks.substance (field rule): ok`; `texts.advisories: ok; 86 rows, 37 quote a heading, 49 id-only (held)` |
| inputs over the glob | the same engine, a scratch copy of REC (the 27 REC saves, `shasum -c` OK 27 of 27, plus the two new saves and a stand-in for mine), then a control copy with one more unnamed file under the glob (`evidence/inputs-glob.txt`) | `hand \| glob matches 30 \| named rows 30 \| matched and named 30 \| matched, unnamed 0 \| checks.inputs: ok`; control: `checks.inputs: REFUSED: saved for this unit and neither carried nor named not-carried: ['exchange/session-2026-10-11-claude/DOOR-EM-1-J6-control-0000.md']` |

`checks.inputs` read my stand-in at the final maker's path: a two-line file, sha256 `c75e33911ee46749`, which the at-dry rule does not compare. The real save is written after this file. Its re-run of the same check is recorded in COMPLETION.json.

**Before the commit.** The screens refused three drafts, and each was re-worded before anything was committed:
- Main's field rule refused the word `lane` in A5's first disposition.
- The 6509 file screen found one NEW run of 26 characters in A13's first disposition.
- Lead-screen trials refused PRIOR runs in my changed lines. One was a line I had re-wrapped in the lane paragraph; I then left that line byte-identical and added two lines instead. The others were in A2's and A6's first dispositions; A2 took three re-wordings before it screened clean.

The trials ran the lead tool unchanged over commits made in a sparse scratch clone of the tip, under a fictional example.edu identity; section 9 lists them. The only commit in the branch's history is `78f7dd273`.

## 6. What the brief asked that I did not do, and what is not established

- **My own save's screens are not in this file.** The brief orders the save written after this file is final, so its sha256, size, 6509 result, E2-P scan and guard are in W/7063/COMPLETION.json. They will also be in my hand-back.
- **No new save for 7023.** Its name does not change, so its REC save stands as pinned.
- **Not run (the brief forbids them or they are root's):** `check`, `dry`, `run`, `gate`, `records`, the push, and any test.
- **Not established:**
  - the generated texts and their counts, since no dry ran (section 7 derives the counts from the rows);
  - the code PR's bytes with this report and the next signing door's report;
  - whether the four folder-name lines in 6480 and 6568 that hold no `<HOME>` are scan-pattern lists, as 7059 judged.

## 7. For root

1. **Saves to copy into REC:** `W/7063/saves/DOOR-EM-1-J6-banner-7059.md` and `W/7063/saves/M-EM-1-J6-prep-r2-7062-report.md` (digests in section 1), and, after this file, `W/7063/saves/M-EM-1-J6-prep-r3-7063-report.md` (digest in COMPLETION.json). Until all three are in REC, `check` refuses on missing rows.
2. **The push.** Origin holds the branch at `86e19764e`. Three local commits wait for the A3 scan and your push: `b716065f0`, `ac84fe8ec` and `78f7dd273`.
3. **The next signing door** must end SAFE and must carry a name other than 7059's (for example `DOOR-EM-1-J6-banner-r2-NNNN.md`). It must also name `M-EM-1-J6-prep-r3-7063-report.md` by its file name. `checks.inputs` refuses a signing door whose name is a fixed row.
4. **The counts the texts should print, derived from the rows by the engine's code and not measured from a dry:**
   - door reports named: 21 (6 in the lane, 14 held, and the signing door);
   - door reports carried: 7, of which 2 end REFUSED (6568 and 7059) and 5 end SAFE, the signing door among them;
   - other reports: 29, of which 11 are in the records lane in 2 parts and 18 are held.
5. **Carried words that now read as dated claims.** Three carried reports say things the placement has overtaken:
   - 7023's report says it enters main in the code lane as the final maker;
   - 7059's opening heading calls it the signing door's reading of the second dry package;
   - 7062's report says the final maker stays 7023's.

   Each was true when written, and a carried report's bytes never change. The manifest's comments at :15-16 and :18-23 say where each report stands now. A door may weigh whether the texts need more.
6. **A2** is routed to the next records landing by your ruling; the register is untouched here.
7. **6575** stays held. Its reason no longer calls the path private. Carrying it later is your call under E2-P's note.

## 8. Files written

- In the repository: one commit in `<P>`, which wrote objects to the shared store and moved the branch ref. `<P>` is clean afterwards.
- In W/7063 (beside the brief, registration and admitted-sources files I was given):

| file | role |
|---|---|
| `STARTED` | the start file |
| `r241_lead.py`, `r241_6509_M7849c9f91.py` | the screen tools, M set |
| `saves/DOOR-EM-1-J6-banner-7059.md`, `saves/M-EM-1-J6-prep-r2-7062-report.md` | the new saves |
| `scripts/make_saves.py`, `guard_saves.py`, `e2p_scan.py`, `engine_check.py`, `lead_trial.sh`, `locate_run.py` | the save writer, the guard, the E2-P scan, the engine check, the lead trial, and an offset locator for my own lines |
| `evidence/commit-msg.txt` | the commit message |
| `evidence/em-1-j6.toml`, `evidence/em-1-j6.pre.toml` | the committed manifest, and an earlier draft |
| `evidence/r241_*`, `guard_lane11.txt`, `e2p_lane11*.txt`, `engine-check-standin.txt`, `inputs-glob.txt` | the outputs |
| `FINAL.md` | this report; then its save and COMPLETION.json |

- In `<S>`: a shared clone of main, a sparse shared clone of the tip with my trial commits, a scratch copy of REC's unit saves with a stand-in and a control copy, the lead tool's working folder, and the carried forms of the lane.
- Nothing in `<H>` or root's ceremony folder.

## 9. Slips, disclosed

- **A `cd` in a command, three times.** One `cd` into my evidence folder came before the first save screens, and two `cd` commands sat inside subshells joined by `&&` for a `shasum` check of the scratch copy of REC. None wrote anything outside my folders. Later commands used absolute paths and `git -C`, and the lead tool's working folder was set inside its Python wrapper.
- **A full checkout of main in `<S>`.** My shared clone of main checks out the whole tree, which includes any file under a walled name. I opened none, and no search named one. The later clone of the tip was sparse, with only the manifests folder checked out.
- **Trial commits.** I made five trial commits in the sparse scratch clone's own store, under a fictional example.edu identity, to run the lead tool before the real commit. They are on no branch of the shared store, and none was pushed.
- **Pipes.** Several read-only outputs went through `grep`, `sed`, `cut` or `wc`. Where an exit status mattered (every screen, the engine, the commit), I printed it directly.
- **Held reports.** I class-tested 6575's one temporary-folder token, printing booleans and a length. I listed the names in REC's lock-bundle folder to test A11. I printed no word of any held report.

## 10. Revert

`git -C <P> revert --no-edit 78f7dd27355ef71a6930180f6fc58a168906f57f` (a new commit; nothing pushed, nothing rewritten). The branch sha pushed: none.

COMPLETE
