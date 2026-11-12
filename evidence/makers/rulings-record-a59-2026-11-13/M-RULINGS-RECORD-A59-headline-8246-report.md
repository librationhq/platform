*Saved verbatim from the report of maker 8246 on RULINGS-RECORD-A59; nothing below this line is added or removed.*

#8246 — MAKER, RULINGS-RECORD-A59 headline cure, round 1

The head line of exchange/DIALOG_2026-11-11.md corrected to five withheld spans, with the record, as one commit over the unit's head.

**Status: COMPLETE at NEW, in my clone; nothing pushed.** No stop for root.

Names: W the campaign folder; P = `libration-worktrees/rulings-a59-headline-8246` beside it; C = P/clone; S = P/s. TIP = `e011c27560e63aac1a464616a5f959763d468665`; B = `f6ff7827d4310b646b99ca85c844839db2f30fdc`; BASE = `c6663adb0052e9f73a803e6d7faa188678e1d136`; M = `f12f9f05b9a7434fd88d871be35e5e61111ab777`; NEW = `9f4a3a79279601b86c0598cabf79a5660174aec0`; L = `ecdbb8cbf57eb21637db99742010cd1446232299`, M merged with NEW (tree `f0a96e57d0af0c65…` of `git merge-tree --write-tree M NEW`, parent M), the tree the tests ran on. Clock start `2026-11-12T21:59:28.231165+00:00` (W/8246/STARTED). Programs under W/8246/scripts/, evidence under W/8246/ev/. No line here holds a word of his, of what he was shown, of a ruling's text or of the mandate: locations are file, line, column and length.

## 0. Sources, main, clone, stack

- Brief: `shasum -a 256` equal to the task's (`d0ff9b2f…`).
- S1: `aa349700e5c7adcbd1cfa09aca3b5a81c991cfd0b0325ac6ac5344390699e9d0`, 43271 bytes (`shasum -a 256`, `wc -c`): equal to the brief's.
- Tools: r241_screen.py `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (installed, unpinned), push_scan.py `9e80d041…`, wall_paths.py `ec76e45b…`, person_terms.py `2187bec7…`: each equal to the brief's. The screen's corpus line read `founder files 29` at 22:05Z, `30` at 22:16Z and 22:29Z, `31` at 22:31Z (root wrote founder files while I worked; I wrote no pin).
- Clone by the brief's recipe: `git init`, alternates to the founder repository's store, origin added, `remote.origin.fetch` unset before the fetch (`--get-all` rc 1, before and after), the four explicit refspecs (`fetch rc=0`); `git for-each-ref | grep -c 'refs/[^ ]*/codex/'` → `0` (581 refs). `refs/remotes/origin/claude/rulings-record-a59-8222` = TIP, `…-8211` = B, `origin/main` = M. Branch `claude/rulings-record-a59-headline-8246` created at TIP; porcelain `0`.
- Main, `git ls-remote`: at start (22:01:09Z) `f12f9f05b9a7434fd88d871be35e5e61111ab777	refs/heads/main` (ev/lsremote-start.txt); before the first dry (22:31:02Z, local date 2026-11-13) the same (ev/prep-DRAFT.txt); before the final pair: ev/final-dries.txt.
- Stack check (ev/stack.txt): `git rev-list BASE..TIP` → exactly TIP and B (TIP's parent B, B's parent BASE). Refs containing TIP: my branch, `refs/origin-heads/claude/rulings-record-a59-8222` and its remote ref; containing B: those and `claude/rulings-record-a59-8211`. All this unit's own; no other head. `git merge-base TIP M` → BASE.
- Both-sides set (both_8246.sh, `LC_ALL=C comm -12`): on M `main paths 18 head paths 7`, none, `both-sides without a row: 0`; on stand-in ii the same (ev/prep-DRAFT.txt; final: ev/final-dries.txt).

## 1. NEW

| | value |
|---|---|
| sha | `9f4a3a79279601b86c0598cabf79a5660174aec0` |
| parent | TIP `e011c27560e63aac1a464616a5f959763d468665` |
| author, committer | `Claude Opus 5.5 <noreply@anthropic.com>` |
| subject | `exchange: correct the head line of the 2026-11-11 dialog to the withheld spans it holds, and bring the record's manifest up to date` |
| trailers | the brief's two lines; `git interpret-trailers --parse` reads exactly `Co-Authored-By` and `Claude-Session`. The harness's attribution reminder gives the same Co-Authored-By line; the brief's Claude-Session line is added as the brief orders |

`git diff --name-status TIP NEW`: `M exchange/DIALOG_2026-11-11.md`, `M tools/landing/manifests/rulings-record-a59.toml`. Numstat `1 1` and `5 2`.

| path | at TIP: lines, bytes, sha256 (16) | at NEW |
|---|---|---|
| exchange/DIALOG_2026-11-11.md | 799, 29175, `52bb46e8b64ec02a` | 799, 29248, `4ac7316ba2848912` |
| tools/landing/manifests/rulings-record-a59.toml | 40, 2271, `fdecb606d1dd5ae4` | 43, 2816, `b4e9074057924d6a` |

Mojibake grep (the a-circumflex byte pair) over both at NEW: 0 each. The commit object's message body is `cmp`-equal to the file screened before the commit (ev/commit-msg.txt).

## 2. Item 1, what S1 proves

My own program, item1_8246.py (`python3 -I -B`, the json module, imports nothing of 8211's, 8222's, 8228's or 8238's; prints JSON paths, offsets, counts and lines only; ev/item1-TIP.txt). Main's marker read by program from `exchange/DIALOG_2026-11-10.md:798` at M as the one bracketed span of that line S1 also holds: 46 characters, sha256 `a2732e3f663ca567`, written to ev/marker.txt (not quoted).

- **The fourteen markers and the seven strings** (`S1 markers: 14 in 7 strings`, of 309 strings and keys walked):

| JSON path | length | markers | offsets |
|---|---|---|---|
| `$.sets[0].questions[0].header` | 54 | 1 | 0 |
| `$.sets[0].questions[0].question` | 511 | 1 | 208 |
| `$.sets[0].questions[0].options[0].preview` | 1044 | 2 | 148, 529 |
| `$.sets[0].questions[1].question` | 547 | 2 | 190, 304 |
| `$.sets[0].result_text` | 3036 | 5 | 244, 754, 1135, 1843, 1957 |
| `$.sets[0].answers.<key 0>` | 511 | 1 | 208 |
| `$.sets[0].answers.<key 1>` | 547 | 2 | 190, 304 |

- **The copy groups.** Two markers are one group when the 40 characters before and the 40 after are equal, each side clipped where either string ends, with at least 20 characters compared in all (union of matching pairs; every group then re-checked pairwise: `pairwise equal True` each). A second, independent check: for each marker-holding string, every other string that holds it whole, and whether its markers fall at the same places there (`True` in each of nine cases). Result: 6 groups, sizes `[1, 2, 2, 3, 3, 3]`, sum 14:
  - G1 (1): the first question's header, its one marker (offset 0). The containment check finds no other string holding the header whole, so its size is 1 by both checks.
  - G2 (2): the first option's preview, marker 1 (148), with `result_text` marker 2 (754).
  - G3 (2): that preview's marker 2 (529), with `result_text` marker 3 (1135).
  - G4 (3): the first question's text (208), `result_text` marker 1 (244), answers key 0 (208).
  - G5 (3) and G6 (3): the second question's two (190, 304), each with its `result_text` copy (1843, 1957) and answers key 1's (190, 304).
  So door 8238's reading is CONFIRMED by my own count: 1 for the header, 3 for the first question's text, 3 and 3 for the second question's two, 2 and 2 for the preview's two.
- **Which landed line carries which marker** (at TIP; matched by the clipped context, and where a line's context is too short, by the S1 string's own line around its marker, newline to newline, standing whole at the same distance from the marker):

| landed marker | column | S1 string and marker | group | how matched |
|---|---|---|---|---|
| DIALOG_2026-11-11.md:7 | 9 | first question's header, marker 1 | G1 | line segment (54) |
| DIALOG_2026-11-11.md:9 | 219 | first question's text, marker 1 | G4 | context 40/40 |
| DIALOG_2026-11-11.md:23 | 6 | first option's preview, marker 1 | G2 | line segment (51); context 5/0 too short |
| DIALOG_2026-11-11.md:31 | 18 | first option's preview, marker 2 | G3 | context 17/8 and line segment (71) |
| DIALOG_2026-11-11.md:88 | 201 | second question's text, marker 1 | G5 | context 40/40 |
| DIALOG_2026-11-11.md:88 | 315 | second question's text, marker 2 | G6 | context 40/40 |
| RULINGS_2026-11-11.md:5 | 10 | first question's header, marker 1 | G1 | line segment (54) |
| RULINGS_2026-11-11.md:20 | 217 | second question's text, marker 1 | G5 | context 40/40 |
| RULINGS_2026-11-11.md:20 | 331 | second question's text, marker 2 | G6 | context 40/3 |

  Each landed marker matches exactly one group, and the six dialog markers are the header's one (line 7), the first question's one (line 9), the preview's two in that order (lines 23, 31) and the second question's two (line 88), as the brief says. The rulings file's three come from the header (line 5, the heading of ruling 363) and the second question's two (line 20); none is a preview marker. `DIALOG_2026-11-12.md` and `RULINGS_2026-11-12.md`: 0 markers.
- **The arithmetic.** Root's figure (DECISIONS 2026-11-12 14:56 IST, the bullet on the withhold tool): 10 replacements by rule A and 2 by rule B, in 7 strings: 12. I read the tool's text (W/6319/tools/withhold_dialog.py, sha256 `d8ba7b72c89ac8c0`; not run): each rule is one `subn` pass, rule A then rule B over rule A's output, and each replacement writes the marker exactly once; by my reading of the tool's text (the same reading as door 8238's), rule B cannot match inside a marker or across one rule A wrote. So 12 markers were written, and 14 − 12 = 2 stood before the tool ran. By enumeration over the group sizes (a pre-existing marker and its copies form whole groups): `sets of whole groups summing to 2: [['G2'], ['G3']]`, `each a single group of size 2: True`. The only sets are one of the preview's two markers, in its preview copy and its `result_text` copy. Door 8238's argument is CONFIRMED.

**What rests on root.** WHICH of the preview's two markers was the one already there is root's finding from the raw source (DECISIONS 2026-11-13 03:21 IST); nothing I could open shows it. My count narrows it to G2 (line 23) or G3 (line 31) and no further; I opened no raw source, no transcript and no tool's run.

## 3. Item 2, the cure

Line 3 of `exchange/DIALOG_2026-11-11.md`, the one sentence that counts the withheld spans and its line list, rewritten by cure_8246.py (hand prose only; the sentence located by door 8238's measure and checked by its fixed opening and closing before the change): the count six to five, the list to lines 7, 9, 31 and 88 (the list's own form, naming line 88 once), and one clause, as root's ruling orders, naming line 23's marker as part of what he was shown and not a withholding. The clause says that and nothing more.

- Columns and lengths (ev/item2-bytes-cand.txt, the committed blob `cmp`-equal to the candidate): line 3 at TIP 274 characters, the sentence at column 121, length 89, its list at column 185, length 24; at NEW 347 characters, the sentence (clause included) at column 121, length 162, its list at column 186, length 20.
- (a) `git diff --numstat TIP NEW -- exchange/DIALOG_2026-11-11.md` → `1	1`. By program over every line: `lines (split on LF) TIP 800 NEW 800` (799 LF-ended lines each), `lines that differ: [3]`.
- (b) Line 3: `common prefix 120 | common suffix 66 | changed span TIP col 121 len 88 | NEW col 121 len 161`; the changed span lies inside TIP's sentence at column 121, length 89 (`True`). The sentence's closing full stop and everything after it are the common suffix.
- (c) Markers at TIP and NEW by program: `[(7, 9), (9, 219), (23, 6), (31, 18), (88, 201), (88, 315)]` both, `same True`: 6 at the same lines and columns.
- (d) Every line but 3 is byte-equal, and on line 3 the first 120 and last 66 characters are TIP's, so no word of his, of what he was shown, of a ruling or of the mandate moved: the only changed characters are columns 121 to 208 at TIP (88) and 121 to 281 at NEW (161), inside the hand sentence.
- The screen of the candidate line alone, `--textfile`, reference M (screen/cand-line3.out; corpus `founder files 29`): `FAILING HITS: 2 | by class: {'NEW': 2}`, exit 0; the same two rows as TIP's line (screen/tip-line3.out, `FAILING HITS: 2 | by class: {'NEW': 2}`); by locate_8246.py against the rows' corpus files at M, at TIP and at NEW alike: column 1, length 26 (`exchange/RULINGS_2026-10-11.md`) and column 94, length 25 (`exchange/RULINGS_2026-09-12.md`). The screen reports these as 26 and 25 in `--textfile` mode and as 27 and 25 in range mode; door 8238's L2. No row falls inside columns 121 to 282.
- person_terms.py `--file` over the committed dialog file, the manifest and the commit message: `person terms: NEW 0 in 3 file(s)`, rc 0 (ev/pt-new.txt).

**The witness** headwit_8246.py (own; reads line 3, takes the count word, the listed lines and the line the clause names; compares with five, [7, 9, 31, 88] and 23; checks that the markers on the listed lines sum to the count, that the named line holds exactly one marker and is not listed, and that no marker stands on a line neither listed nor named). On the committed blobs (ev/item2-3-5-NEW.txt):
- TIP, exit 1: `FAIL count 6, expected 5` / `FAIL listed lines [7, 9, 23, 31, 88], expected [7, 9, 31, 88]` / `FAIL named line None, expected 23` / `HEAD RED: 3 failures`.
- NEW, exit 0: `head reads: count 5 | lines [7, 9, 31, 88] | named 23 | file markers 6 by line {7: 1, 9: 1, 23: 1, 31: 1, 88: 2}` / `HEAD GREEN`.
- Plants (plants_8246.py; each a copy of NEW's file under W/8246/plants/<name>/ with one change on line 3), **red 6 of 6**, each exit 1:

| plant | result lines |
|---|---|
| p1 the count six restored | `FAIL count 6, expected 5` / `FAIL markers on the listed lines 5 != count 6` / `HEAD RED: 2 failures` |
| p2 the count four | `FAIL count 4, expected 5` / `FAIL markers on the listed lines 5 != count 4` / `HEAD RED: 2 failures` |
| p3 line 23 put back in the list | `FAIL listed lines [7, 9, 23, 31, 88], expected [7, 9, 31, 88]` / `FAIL markers on the listed lines 6 != count 5` / `FAIL named line 23 is also listed` / `HEAD RED: 3 failures` |
| p4 line 31 dropped | `FAIL listed lines [7, 9, 88], expected [7, 9, 31, 88]` / `FAIL markers on the listed lines 4 != count 5` / `FAIL markers on lines neither listed nor named: [31]` / `HEAD RED: 3 failures` |
| p5 the clause removed | `FAIL named line None, expected 23` / `FAIL markers on lines neither listed nor named: [23]` / `HEAD RED: 2 failures` |
| p6 the clause naming line 31 | `FAIL named line 31, expected 23` / `FAIL named line 31 is also listed` / `FAIL markers on lines neither listed nor named: [23]` / `HEAD RED: 3 failures` |

## 4. Item 3, the bytes of the rest

`git diff --name-status TIP NEW` is the two paths above. `git diff --quiet TIP NEW --` each of `exchange/DIALOG_2026-11-12.md`, `exchange/RULINGS_2026-11-11.md`, `exchange/RULINGS_2026-11-12.md`, `exchange/INTEGRATION-MANDATE-AND-PARALLEL-BUILD-2026-11-11.md`, `exchange/T3_TRAIL.md`: rc 0, 0, 0, 0, 0. With section 3 (a) and (b), the byte proofs of makers 8211 and 8222, check 8228 and door 8238 over these bytes carry to NEW; I did not re-run them.

## 5. Item 4, the sweep

Every landed sentence of the unit that counts or lists withheld spans or markers, judged against section 2's counts. Wrap-safe: sweep_8246.py strips line prefixes and joins lines, over NEW's files and each dry's generated texts (ev/sweep-DRAFT.txt; the final pair's in ev/final-dries.txt). countwords_8246.py lists every withholding word outside the marker in the unit's seven files at TIP (ev/countwords-TIP.txt).
- `exchange/DIALOG_2026-11-12.md:3` (85 characters): whose words are whose; no count, no list. Not false.
- Line 3 of each of the two rulings files (106 and 102 characters): whose words are whose; no count. Not false. The 11-11 rulings file's three markers come from the header (G1, line 5) and the second question's two (G5, G6, line 20); none is the unreplaced one (G2 or G3).
- `exchange/T3_TRAIL.md:66` (row 35's act, 170) and `:67` (row 36's, 146): no count or list of spans; no withholding word (countwords: 0 in the trail). Not false.
- The manifest: `[unit].title` (131), `[substance].what_it_does_not_do` (218) and `[basis].statement` (357): no withholding word. `[substance].what_it_is` (460): its one withholding phrase (`:39`, columns 95 to 115) says the withheld spans are marked in place, with no count; true at NEW (the five are marked in place). Not false.
- NEW's line 3: five, lines 7, 9, 31 and 88, and line 23 named; equal to section 2 and to the file's markers (the witness). True.
- The other withholding words in the unit's files stand on lines of what he was shown or of his selections and on two lines of the mandate (countwords: DIALOG_2026-11-11.md lines 11, 13, 18, 25, 64, 84, 406, 564, 573, 609, 624; RULINGS_2026-11-11.md 9, 11, 14, 118; the mandate 169, 181). They are his or the orchestrator's shown words, not the record's sentences; I count and locate them and judge none.
- The generated texts (both DRAFT dries): the head lines and the row acts are carried in no generated text; the withholding words in them are `what_it_is`'s phrase (banners, land-msg, log entry), the records READMEs' column heading, the land message's fixed sentence that no carried report is a save with withheld spans (true: none of the five saves is), and door 8238's B1 heading as the engine quotes it. None counts or lists the dialog's withheld spans.

No second false count or list of withheld spans: no stop.

## 6. Item 5, what else moves

Main's evals/t3_trail.py at M: `FIELDS ['seq', 'act date', 'captured', 'actor', 'cliff', 'act', 'citation', 'record', 'prev']`; `row(fields)` is `"| " + " | ".join(fields) + " |"`; `verify` checks the fields' form, the sequence, the dates' order, a founder row's record (`null` or a 64-hex loop-record hash) and `prev` against `row_hash` (the SHA-256 of the previous row's line). So a row's text is a function of its nine fields, and the chain of the previous row's hash; no field holds a digest or a byte count of a cited file (the record field is `null` in rows 35 and 36).
trail_8246.py (ev/item2-3-5-NEW.txt): `trail TIP 14013 bytes NEW 14013 | byte-equal True | verify TIP 36 NEW 36`; `row 35: fields 9 | row(fields) == line True | prev == row_hash(row 34) True | record null | hash 7368431e4d92c791…`; `row 36: … True | … True | record null | hash 2207ad9f95457c47…`; row 35 cites `exchange/DIALOG_2026-11-11.md:5-712`: at TIP and at NEW `lines 799 | line 5 opens [Set:] | line 712 opens [Selected:]`, lines 5 and 712 equal. `python3 -B evals/t3_trail.py` in NEW's tree (incwd_8246.py): `t3_trail: exchange/T3_TRAIL.md verifies: 36 row(s), last row sha256 2207ad9f95457c47aa5dfd842316b99e1a57f1006c722bde2acc6620340109d7`, `exit=0`, the same as at TIP. Nothing else moves: the trail is not changed, and no row field depends on the dialog file's bytes.

## 7. Item 6, the record

- Generator: gen_manifest_8246.py (8222's, rewritten to change only `[unit].branch` and the `[records]` rows of TIP's bytes; asserts every other table equal). `diff` TIP NEW (ev/manifest-diff.txt): line 4 the branch; line 32 `final_maker`; three lane rows added after 8211's row. manifest_8246.py (ev/manifest.txt): `tomllib loads True | keys B 36 NEW 37 | only in B [] | only in NEW ['records.lane[].last']`; `scalar keys whose value differs from B's: ['records.final_maker.path', 'unit.branch']` (here "B" is TIP's manifest, the program's label); `manifest.load passes; records lane [the four] not_carried [] | final_maker M-RULINGS-RECORD-A59-headline-8246-report.md at-dry`; `BANNED hits 0 over 32 string fields | over the three prose fields 0`. The new key is the door rows' `last`, the form main's precedents use (rulings-record-a43.toml, rulings-record-a56.toml, fd1-recut.toml, gate-poll-union.toml).
- `final_maker`: `exchange/session-2026-10-11-claude/M-RULINGS-RECORD-A59-headline-8246-report.md`, `sha256 = "at-dry"`. rnames_8246.py (ev/rnames.txt): `door_of (8246, None) | longest run 41 | 43-character runs 0 | guard_name passes`; the four other names likewise pass, `door_of` 8211, 8222, 8228, 8238, round None; `NAMES: 5 failures 0`.
- The history (hist_own_8246.py over W, pattern widened to `rulings-record-a59-headline` and my branch; ev/history.txt): rows 8211 (MAKER, INCOMPLETE), 8222 (MAKER, COMPLETE), 8228 (PRECHECK, SAFE), 8238 (DOOR, signing, REFUSED) and 8246 (me, a draft); `HIST: rows 5 with FINAL 5`. Four other briefs name the unit in their body only (7408, 7409, 7410, 8239: other units' makers, whose headings name their own units). Cross-check, W/STREAMS/L/LEDGER.md: 8211 :732-733, 8222 :747, 8228 :754-755, 8238 :765, 8246 :773; C and P: none of these. Control (W/8246/plants/hist/9999/BRIEF.md): `9999 | MAKER | … | save NONE`, `HIST: rows 1` (listed). No report root's ruling does not name.
- The lane test (lanes_8246.sh running lane_8246.py, main's engine at M, the installed screen in `--textfile` mode with reference M, `carry.guard`, person_terms `--file`; ev/lanes.txt), each `placed lane`:
  - 8211: `carry.report passes | read as maker 8211 None | last INCOMPLETE | screen rc 0 ["FAILING HITS: 10 | by class: {'PRIOR': 10} …"] | NEW 0 | guard passes | tilde-path lines 1 [56] | … | person_terms rc 0 | home substitutions at carry 0`.
  - 8222: `… maker 8222 None | last COMPLETE | screen rc 0 ["FAILING HITS: 18 | by class: {'PRIOR': 18} …"] | NEW 0 | guard passes | tilde-path lines 1 [48] | … person_terms rc 0`.
  - 8228: `… door 8228 None | last SAFE | screen rc 0 ["FAILING HITS: 22 | by class: {'PRIOR': 22} …"] | NEW 0 | guard passes | tilde-path lines 0 | … person_terms rc 0`.
  - 8238: `… door 8238 None | last REFUSED | screen rc 0 ["FAILING HITS: 17 | by class: {'PRIOR': 17} …"] | NEW 0 | guard passes | tilde-path lines 0 | … person_terms rc 0`.
- The headings through main's `write.wrap_banner`, as the engine reads them (`carry.report`'s heading, set inside a sentence; wrap_8246.py, ev/wrap.txt): 8211 41 characters, longest token 19; 8222 48, 18; 8228 75, 18; 8238 97, 18; each `wrap_banner passes`. Every heading token is under 60 characters.
- What the DRAFT dry printed for the four (README-records-1-makers.md:11-12, README-records-1-doors.md:11-12; the final pair's in ev/final-dries.txt):
  - `` | `M-RULINGS-RECORD-A59-8211-report.md` | maker 8211 | first | see its last line | — | 51,805 | `5cefa2af122f5c7e` | — | — | — | ``
  - `` | `M-RULINGS-RECORD-A59-8222-report.md` | maker 8222 | first | see its last line | — | 43,150 | `9d79b02ac3ac464a` | — | — | — | ``
  - `` | `DOOR-RULINGS-RECORD-A59-precheck-8228.md` | door 8228 | first | SAFE | — | 51,301 | `9c9f2f2a9bb8fd0e` | — | — | — | ``
  - `` | `DOOR-RULINGS-RECORD-A59-banner-8238.md` | door 8238 | first | REFUSED | — | 40,087 | `6bf6da87f87347f0` | — | — | — | ``
  The land message lists 8238's report by its heading, `REFUSED`, its B1 heading quoted, "in the records lane, part 1"; the doors paragraph reads "1 ending REFUSED and 2 ending SAFE" (the third being the signing row's placeholders). Main's precedents read the same way (#384's message lists each REFUSED door of RULINGS-RECORD-A43 by heading, REFUSED, its B headings and its lane). No generated line names a round that answers a refusal, in this dry or in those precedents: what answers 8238's B1 is this round's report as the final maker, not a cell of 8238's row.

## 8. Item 7, the saves

Under W/8246/saves/, each `cmp`-equal to its header line, one empty line and its FINAL.md (a one-byte control fails for each; mksaves_8246.py and a by-program check):

| save | bytes | sha256 | made or carried |
|---|---|---|---|
| M-RULINGS-RECORD-A59-8211-report.md | 51805 | `5cefa2af122f5c7ea2efe662fe3076120b66a6fd09d2fa19f0f2bad7bdd4c02d` | carried byte for byte from REC (`cp -p`; `cmp` REC rc 0; `cmp` W/8211/saves rc 0) |
| M-RULINGS-RECORD-A59-8222-report.md | 43150 | `9d79b02ac3ac464ab926522f1a532547d071b693ef58f5929c1aac347e7a2ccd` | carried byte for byte from REC (`cmp` REC rc 0; `cmp` W/8222/saves rc 0) |
| DOOR-RULINGS-RECORD-A59-precheck-8228.md | 51301 | `9c9f2f2a9bb8fd0e66027340de8ea1afa6dd5bbe9793b94822d4350d884efc16` | made by me (REC holds no file of that name: `ls` rc 1); header "door 8228", the form of REC's `DOOR-RULINGS-RECORD-A56-precheck-8092.md` line 1 |
| DOOR-RULINGS-RECORD-A59-banner-8238.md | 40087 | `6bf6da87f87347f084241adbc27afd0844a3ab6bdf6becacd7a9ae5612b5c14c` | made by me (REC holds none: `ls` rc 1); header "door 8238" |
| M-RULINGS-RECORD-A59-headline-8246-report.md | in COMPLETION.json | in COMPLETION.json | made by program after this file's last byte (ev/final-dries.txt) |

Each FINAL.md's sha256 equals the brief's admitted digest (8211 `4e193960…`, 8222 `d066d3c7…`, 8228 `92088845…`, 8238 `a5965d98…`). person_terms `--file` over every save, this file and the commit message: ev/final-dries.txt.

## 9. Item 8, the dries

- Stand-in hand (ev/hand.txt): `DOSSIER/.env names under REC: 0`; `cp rc=0`; `diff -r rc=0`; 2754 files; then the two door saves (`cmp` rc 0 each; REC already holds the two maker saves) and my save.
- **DRAFT** (ev/dries-DRAFT.txt; over a DRAFT save of this file as it stood at 22:31Z, 232 bytes, sha256 `9c6f7e6dcf0f4aed…`; local date 2026-11-13; main M):
  - (i) `DRAFT-i check exit=0: CHECK: every pre-merge refusal passed for RULINGS-RECORD-A59 on main at f12f9f05b; register entry 57 is next; nothing written`; `DRAFT-i dry exit=0: PACKAGE 8a108d7f77ae03f6`; FINAL MAKER `exchange/session-2026-10-11-claude/M-RULINGS-RECORD-A59-headline-8246-report.md at sha256 9c6f7e6dcf0f4aed, pinned at this dry run (the manifest says at-dry)`.
  - (ii) main `747004d1a5847195d55580edf1f6237c68797072` (M plus one `land:`-form commit appending one fictional register entry, identity standin-8246 at example.edu, date 2026-11-10; scanned first: `walled paths: 0`, `hits by class: none`, `wall paths: 0 of 1 changed paths; control-character paths: 0`): `DRAFT-ii check exit=0: … on main at 747004d1a; register entry 58 is next; nothing written`; `DRAFT-ii dry exit=0: PACKAGE 297fdd56bf15879d`.
  - guard_texts_8246.py: `guard passed over 10 texts`, each. Porcelain after each `0`. Open pull requests before the pair: none (`gh pr list` empty); GATE-ACTIVE absent.
- **The final pair**, after this file's last byte: ev/final-dries.txt and COMPLETION.json (`final_dries`).
- Main's `evals/check_landing.py` (from a scratch clone at M; ev/landing-shapes.txt, with the DRAFT (i) message; the final run with the final (i) message is in ev/final-dries.txt):
  - landing-shaped `63d23f1bc7d3fdbc…` (tree of `git merge-tree --write-tree M NEW`, parent M): sealed `✓ none of the 12 sealed paths touched`; append-only `✓ 2 path(s) checked`; trailers `✓ 1 commit(s)` (the generated Landing-Basis); digests `✓ 0 claim(s) added`; person-data `✓ clean over 1338 added line(s) in 7 file(s)`; T3 trail `✓ chain verifies over 36 row(s) at head (34 at base, its bytes kept as a prefix); 2 governed path(s) touched`; `check_landing: ✓ all six checks clean`, `exit=0`.
  - the same with the trail at M's bytes: `• T3 trail: ✗ REFUSED — 2 governed path(s) touched, and the trail holds 34 row(s) at base and 34 at head …`, `check_landing: ✗ REFUSED — check(s) 6`, `exit=1`; with the last row removed: `✓ chain verifies over 35 row(s)`, `✓ all six checks clean`.
  - Over BASE..NEW as committed (ev/check-landing-maker.txt): every check clean but `• trailers: ✗ REFUSED 3 commit(s)` (KNOWN-ROOT: no maker commit carries a Landing-Basis trailer), `check_landing: ✗ REFUSED — check(s) 3`; T3 trail `✓ chain verifies over 36 row(s) at head (34 at base …)`. Over TIP..NEW: the same, check 3 alone (`REFUSED 1 commit(s)`), T3 trail `✓ … (36 at base …); 0 governed path(s) touched`, person-data `✓ clean over 6 added line(s) in 2 file(s)`. Check 1 reads the sealed list, check 2 the append-only paths, check 4 digest claims in added lines, check 5 the added lines through pii.py, check 6 the trail against the governed paths.
  - M..NEW as committed: `✗ REFUSED — git did not confirm base f12f9f05b9a7 as an ancestor of head 9f4a3a792796` (NEW rests on BASE, as TIP does).
- The trail plants of landing_shapes' (d) are not this round's (the trail does not change); the script printed `MISSING plant` for each and ran none of them.

## 10. Item 9, the tests

On L, the 3.12 venv (W/6406/venv312/bin/python, 3.12.14), one invocation each, `SPINE_TEST_WORKER=8246`, by run1_8246.py through queue_8246.sh (runs/queue.txt; logs runs/t3-312.log, runs/word-312.log); before each start no GATE-ACTIVE, the oracle count 0, the ceiling read:

| row | start, end (UTC) | unittest procs, Docker probe at start | result | exit |
|---|---|---|---|---|
| `packages.spine.tests.test_t3_trail` whole | 2026-11-12T22:22:35Z, 22:22:56Z | 3 (runner's own read 4), 1.397854 s (runner's 1.333701 s) | `Ran 17 tests in 0.935s` `OK` | 0 |
| `…test_landing_engine.LandingEngine.test_every_generated_text_copies_no_ruling_in_its_own_words` | 2026-11-12T22:22:56Z, 22:25:20Z | 4 (runner's 4), 0.905737 s (runner's 1.735783 s) | `Ran 1 test in 118.660s` `OK` | 0 |

No red, so nothing to class. `python3 -B tools/archmap.py --check` on L: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit=0`. The unit adds no test. NEW's diff over TIP holds no test, verdict or count another unit could move: the head line's count is of this file's own markers, and the manifest's new values are the four saves' digests and my save's name. What other unlanded units can move is unchanged from TIP: the trail rows' seq and prev (LOGIN-LOG-1 also writes a row 35), the register entry the dries name next (57 on M, 58 on stand-in ii) and the dries' digests. Origin heads whose diff over their merge base with M touches the two paths NEW changes or the trail (ev/heads-touching.txt; `heads 577`, 11 touching): the two paths only this unit's own two heads; the trail also `claude/keep-t3-pr370`, `claude/login-log-1-recut-7352`, `-7355`, `-7376`, `-7388`, `claude/rulings-record-a43-recut-8178`, `claude/rulings-record-a56-recut-8133`, `claude/t3-prep-7249`, `claude/t3-trail-ledger-7026`.

## 11. Item 10, the three scans and the screen

From C, each with its usage line's arguments (ev/scans.txt; ev/a3-u0.txt):
- BASE..NEW (what lands): push_scan.py `<repo> <old> <tip> <engine> <main>` → `push set c6663adb0..9f4a3a792: 30 objects {'commit': 3, 'tree': 15, 'blob': 12}; commits 3`, `walled paths: 0`, `hits by class: {'person-data:email': 3}` at the three commit messages, rc 0; a3class: each message `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`. wall_paths.py → `wall paths: 0 of 7 changed paths; control-character paths: 0`, rc 0. person_terms.py `<repo> <old> <tip>` → `person terms: NEW 0, INHERITED 0, over 30 new object(s) of c6663adb0..9f4a3a792`, rc 0.
- TIP..NEW (what root pushes): `push set e011c2756..9f4a3a792: 8 objects {'commit': 1, 'tree': 5, 'blob': 2}; commits 1`, `walled paths: 0`, `hits by class: {'person-data:email': 1}` at `message 9f4a3a792` (its Co-Authored-By line, by a3class); `wall paths: 0 of 2 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 8 new object(s) of e011c2756..9f4a3a792`.
- Added lines (u0_8246.py): BASE..NEW `added lines 1338 | added lines whose text begins with a plus sign 0`; TIP..NEW `added lines 6 | … 0`.
- The installed screen, range mode, pin none (rscreens_8246.sh; ev/rscreens.txt; every exit 0):
  - BASE..NEW: corpus `founder files 30`; `FAILING HITS: 69 | by class: {'NEW': 62, 'PRIOR': 7} | T1 0 T2 69 | messages 3`. By file: DIALOG_2026-11-11 NEW 13, DIALOG_2026-11-12 NEW 9, the mandate NEW 18 and PRIOR 4, RULINGS_2026-11-11 NEW 10 and PRIOR 1, RULINGS_2026-11-12 NEW 12, the manifest PRIOR 2 (`:21` QUOTED 15, `:27` RUN 30). The same counts by file as door 8238's range over BASE..TIP. NEW rows on hand prose: `exchange/DIALOG_2026-11-11.md:3` column 1 (27) and column 94 (25), `exchange/RULINGS_2026-11-11.md:3` column 1 (27), and the message headings' fixed title (8238's L2, unchanged). The rest are on his words, what he was shown and the mandate: door 8238's L1, LEDGER, 55 rows.
  - TIP..NEW: corpus `founder files 31`; `FAILING HITS: 2 | by class: {'NEW': 2} | T1 0 T2 2 | messages 1`, both on `exchange/DIALOG_2026-11-11.md:3` (26 and 25), at columns 1 and 94 (section 3), outside the changed sentence. The message: no row (the `--textfile` run before the commit: `FAILING HITS: 0 | by class: {}`, exit 0, corpus `founder files 30`).

## 12. Self-check

- A byte of the dialog file moved outside line 3, or inside it outside the sentence and its list: no (section 3 (a), (b)).
- A word of his, of what he was shown, of a ruling or of the mandate moved: no (section 3 (d)).
- A marker added, removed or moved: no (6 at the same lines and columns).
- The clause saying more than the ruling orders, or describing what any marker stands for: no; it names line 23's marker as part of what he was shown and not a withholding, and nothing else.
- A string of S1 printed, or S1 opened other than through the json module: no; item1_8246.py prints paths, offsets and counts.
- The raw source, the transcript or a tool run opened: no.
- TIP, B or BASE rewritten: no (NEW's parent is TIP).
- The trail changed: no (`git diff --quiet` rc 0; section 6).
- A manifest key outside TIP's set or a `BANNED` word: only the door rows' `last`, the precedents' form; `BANNED hits 0`.
- A save in REC re-made: no (8211's and 8222's carried by `cp -p`, `cmp` rc 0).
- A save not byte-equal to its report: no (section 8; mine in ev/final-dries.txt).
- A dry over a draft save presented as final: no (labelled DRAFT).
- A dry dated before 2026-11-13: no (local date 2026-11-13).
- A test or dry while GATE-ACTIVE existed or a pull request was open: no (absent and none at each check).
- His words or a failing span printed into a file I keep: no; slip 1 is a console print of a tool's text.
- The person-terms pattern copied: no. A `codex/*` ref fetched: no. A source this brief does not admit opened: no.

## 13. Slips, disclosed

1. I read W/6319/tools/withhold_dialog.py's lines 1 to 40 to my console, where the brief admits lines 18 to 23. The text printed holds the marker's wording (main's, also on main's dialog file) and rule B's pattern; it entered no file I keep, and I copied neither.
2. My first heading test passed each save's raw first line, leading `#` included, to `wrap_banner`, and all four read REFUSED (a line opening with `#` is a banned opener). The engine reads a heading through `carry.report`, which drops the `#`, and sets it inside a sentence; the corrected test passes all four (section 7). Only the second run is used.
3. One listing command (the scripts' digests) began with `cd` into my scripts folder before a loop; it wrote only ev/scripts-sha.txt.
4. The person_terms run over the two candidate files was read through `tail`, so its printed `rc` was tail's; the later run without a pipe (ev/pt-new.txt) gives rc 0.
5. The founder-file count of the screen's corpus changed three times while I worked (29, 30, 31); each run's count is given with its result.
6. My first save failed the lane test: the screen read 3 NEW rows on three lines of this file (24, 29 and 25 characters). I cut or narrowed those three lines and closed again; the earlier closes' outputs are kept as ev/close-1.txt, ev/close-2.txt and their final-dries files, and only the last close (ev/close.txt, ev/final-dries.txt) is used.

## 14. Waits

No GATE-ACTIVE marker and no open pull request at any check; no wait; my deadline is unchanged (00:59:28Z).

## 15. What I could not establish

- Which of the preview's two markers stood in the source before the withhold tool ran: root's reading (section 2), not mine.
- That the withhold tool I read is byte for byte the one that made S1 (door 8238's point; no digest of the version run is on record that I found).
- CI's Linux result (the 3.12 venv reproduces the interpreter only).

## 16. What the brief asked that I did not do, and why

- "show … that it names this round as what answers it": the generated records lines for 8238 do not name an answering round, and main's precedents' REFUSED rows do not either (section 7). I report what they print.
- The trail: not changed (item 5 shows no field moves), as the brief expects.
- No push, registration, pin or copy into REC: root's.

**Revert:** nothing is pushed or landed. In C, `git worktree remove --force` S/m-wt, S/new-wt and S/L, then delete P. After a landing, the reversal is the reviewed-reversal form the engine generates; the record stays.

**Branch sha pushed:** none.

**Programs:** every program under W/8246/scripts/ by lines and sha256 (16) in ev/scripts-sha.txt; each copy's first line names its source and the source's sha256; changes in scripts/SOURCES.txt. Root's four tools ran in place.

## For root

1. **No stop.** S1's sha256 and size equal; my count confirms the groups and the two-unreplaced argument and places every landed marker as the brief says; no second false count; no person-terms hit; no both-sides path; no other unit stacked; main unmoved (f12f9f05b) through my DRAFT pair; archmap unchanged.
2. **The corrected line**, `exchange/DIALOG_2026-11-11.md:3`: at TIP 274 characters, the sentence at column 121 length 89, its list at column 185 length 24; at NEW 347 characters, the sentence and clause at column 121 length 162, the list at column 186 length 20. Witness at TIP `HEAD RED: 3 failures` (exit 1), at NEW `HEAD GREEN` (exit 0); plants red 6 of 6.
3. **Saves** (all in `lane`; none in `not_carried`): 8211 51805 `5cefa2af122f5c7e…` and 8222 43150 `9d79b02ac3ac464a…` (carried from REC); 8228 51301 `9c9f2f2a9bb8fd0e…` (`last = "SAFE"`) and 8238 40087 `6bf6da87f87347f0…` (`last = "REFUSED"`) (made by me); mine, the final maker, in COMPLETION.json.
4. **KEEP-BRANCH:** `claude/rulings-record-a59-headline-8246` at NEW `9f4a3a79279601b86c0598cabf79a5660174aec0`, in C only. Root pushes TIP..NEW: `walled paths: 0` (one address hit, the Co-Authored-By trailer), `wall paths: 0 of 2 changed paths; control-character paths: 0`, `person terms: NEW 0, INHERITED 0, over 8 new object(s) of e011c2756..9f4a3a792`. BASE..NEW: walled 0 (three trailer hits), `wall paths: 0 of 7`, `person terms: NEW 0 … over 30 new object(s)`.
5. **The final pair's CHECK and PACKAGE lines**, with main and the local date: ev/final-dries.txt and COMPLETION.json (made after this file).
6. **Wording points** (none false): `exchange/DIALOG_2026-11-11.md:3` column 1 (26 or 27) and column 94 (25), unchanged from TIP (door 8238's L2); NEW's clause takes its verb from root's ruling as the brief gives it, and a reader may take that verb in a second sense; the generated records lines carry no cell saying what answers 8238's REFUSED (section 7).
7. **Where my method chose between readings:** the context width (40 characters a side, 20 compared at least) and the line-segment match for markers whose line context is short; the clause's wording (taken from the ruling and the brief as they give it, nothing added); the new sentence joined to the old by a semicolon so the sentence keeps one full stop; the door saves' header form from REC's precedent; all four reports in `lane` by the lane test, in history order; the heading wrap tested on `carry.report`'s heading; the lane test's reference main as it stands.

COMPLETE
