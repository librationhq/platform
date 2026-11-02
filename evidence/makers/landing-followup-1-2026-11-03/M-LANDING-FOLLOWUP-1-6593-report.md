*Saved verbatim from the report of maker 6593 on LANDING-FOLLOWUP-1; nothing below this line is added or removed.*

#6593 — maker: the landing engine's follow-up, round 1 (engine-followup)

Status: INCOMPLETE, because not every should item and routed advisory is done. Every acceptance line of the spec is met. Musts (a), (b) and (c) are done, each with witnesses: red at the base, green at the head. Should (e) is done and measured by sabotage. Should (d) is partly done: the T14 inconsistency is cured, the count line is recounted by a script, and rows H2, H9 and I10 name new tamper tests. Should (f) is not done, because the brief's own condition holds (section (f)). The routed advisories are not done (section "Not done").

Times are from the system clock (UTC). Start: 2026-10-28T21:53:28Z (W/6593/STARTED). Mandatory stop: 23:23:28Z. FINAL.md was written at 2026-10-28T22:54:07Z.

## Branch, base and commits

- Base: `964299d78c11338a511fc40f236834f342b7ef0b`. At the start, `git ls-remote origin main` printed `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main`, so main had not moved.
- Branch: `claude/engine-followup-6593`, worktree `libration-worktrees/engine-followup-6593`, head `b4dd29bd61975cfb1271e1092b6c695588a4741a`.
- Not pushed. The brief says "No push", which narrows the standing instruction to push. No PR was opened and nothing was landed.
- Revert: `git -C <H> worktree remove libration-worktrees/engine-followup-6593`, then `git -C <H> branch -D claude/engine-followup-6593`. The branch is local only. Once it lands, it is undone by a reviewed reversal PR, as its register entry says.

| commit | files | item |
|---|---|---|
| `a0bd895b7272a8a22eb83389d4b4ce006f4eab23` | tools/landing/texts.py, tools/landing/carry.py, packages/spine/tests/test_landing_engine.py | (a) + (c) |
| `50f00b19103a0f3577a668e94ed838e1a4bbeac9` | tools/landing/texts.py, tools/landing/carry.py, packages/spine/tests/test_landing_engine.py | (b), the sweep's re-wordings, and two more README phrases for (a) |
| `f645c1b5233ba991f885dd2dcb82e314cfa49eed` | packages/spine/tests/test_landing_engine.py, tools/landing/CATALOGUE_MAP.md | (e), and the part of (d) it touches |
| `074d1e77a73cbc0d7fa72454c1034563e3a136f6` | exchange/CHECKER_CHANGES.md | the register entry |
| `b4dd29bd61975cfb1271e1092b6c695588a4741a` | packages/spine/tests/test_landing_engine.py | one comment re-worded (the branch-diff screen found a PRIOR run in it) |

Files at the head (`git diff --numstat 964299d78 HEAD`; lines by `wc -l`; sha256 by `shasum -a 256`, 16 hex):

| path | +/− | lines | sha256 (16) |
|---|---|---|---|
| exchange/CHECKER_CHANGES.md | +13 −0 | 2251 | `2434aad858753347` |
| packages/spine/tests/test_landing_engine.py | +283 −35 | 2107 | `80580d917014dccd` |
| tools/landing/CATALOGUE_MAP.md | +6 −6 | 279 | `d9f3cf5f6d9a9040` |
| tools/landing/carry.py | +17 −14 | 374 | `67ae49b4792cadcc` |
| tools/landing/texts.py | +81 −57 | 660 | `c1f7a1b75cafb0b1` |

Self-check 1: `git diff --name-only 964299d78 HEAD` lists exactly the five paths above. All are in scope, and none is walled. The register diff has 0 removed lines, and its one hunk is `@@ -2236,3 +2236,16 @@`, which adds lines only after main's last line (2238).

## (a) Every generated text in the engine's own words

**Red first.**
- Root's two records-1 renders, screened with W/6509/scripts/r241_6509.py in `--textfile` mode:
  - engine-landing-6319 land-msg: `FAILING HITS: 5 | by class: {'NEW': 1, 'PRIOR': 4}`. The NEW row is at line 3, length 24.
  - its log-entry: `FAILING HITS: 3 | by class: {'PRIOR': 3}`.
  - landing-llc-6319 land-msg: `FAILING HITS: 6 | by class: {'NEW': 1, 'PRIOR': 5}`. The NEW row is at line 3, length 24.
  - its log-entry: `FAILING HITS: 4 | by class: {'PRIOR': 4}`.
  - Evidence: W/6593/evidence/screens/base-root-*.json and *.out.
- The base's fixture texts: 89 texts rendered by W/6593/scripts/render_6593.py with texts.py and carry.py at 964299d78, into W/6593/evidence/rendered/base/, then screened file by file. The rows are in the base screen table below.
- The corpus test at the base's texts.py and carry.py: `FAIL: test_every_generated_text_copies_no_ruling_in_its_own_words`, with unittest reporting "First list contains 227 additional elements." (W/6593/evidence/red-ac.txt).

**The change.** Each of these fixed strings is re-worded in the engine's own words, keeping what it says:
- the records message's opening sentence (texts.py:646-649) and its correction paragraph (texts.py:652-655);
- the code message's reversal paragraph, its accountability clause (texts.py:498);
- both basis statements (texts.py:286-288 for records, :292-294 for code);
- the records statement (texts.py:270) and ruling 287's gloss (texts.py:265);
- the redaction sentence (texts.py:251);
- the log entry's and the records entry's basis label (texts.py:580, :631);
- the witness sentence (texts.py:411, :413) and the "neither ... nor" clause (texts.py:93);
- paths in the numstat and merge lists, now in backticks so that a path reads as one token (texts.py:29, :107, :110, :112);
- in carry.py: the carried-file header (:95), the README role lines (:216-217), the rule line (:240-243), the verdict cell's fallback phrase (:181) and the reviewer line (:249-251).

**Spans left in place, each with the checker that parses it:**
- In the basis trailer: its key, Landing-Basis, and the `founder <date>` prefix after it. evals/check_landing.py:241 (BASIS_FORMS) parses that prefix, and read_basis (:466-492) reads the trailer by its key.
- The Co-Authored-By and Claude-Session trailers, read at evals/check_landing.py:246-248.

No checker on main parses the records message's "Correction:" line or the code message's "Reversal:" line; a `git grep` over evals, tools, scripts and .github found none. Both were re-worded. The module's own assertions on them now assert the same elements in the new words: part k; a dated correction or superseding record pointing back; the reports it touches; keep the reports, their READMEs and the session-log history; scope, reason, authority and independent review; and no `git revert`.

**The witness.** `test_every_generated_text_copies_no_ruling_in_its_own_words` uses two module-level helpers, `every_text` and `r241_runs`.
- `every_text` renders 89 texts from the class's dry run:
  - land-msg, banner, log entry and both code-lane READMEs, for seven record-fact branches: none, held-one, held-two-refused-one, held-refused-two, bare-one, bare-two, held-and-bare. With nothing held it also renders a one-door form;
  - door_count in banner form, refusal_sentence and not_carried in each branch;
  - the advisories' head with held rows;
  - the records entry, and the records message with both size lines (under, remainder);
  - the door, reviewer and maker records READMEs;
  - the redaction sentence with none, one and two substitutions.
- `r241_runs` screens `texts.unquoted` of each text, normalized line by line, in 24-character windows against `exchange/*RULINGS*` at the top level. It builds the set of the rendered windows and scans the corpus against it.
- A maximal run is excused only when it is wholly a citation, path, hex id, session URL or code identifier, or `ruling N`; when it has no letter or digit (a markdown table's rule line); or when it lies on a Co-Authored-By or Claude-Session line or in the Landing-Basis's parsed prefix.
- On failure the test prints only text name, line and length.
- A comment says that the W/6319 FOUNDER files are outside the tree, so the test cannot see them. Item a4's instrument screens cover them.
- Red at base: above. Green at head: inside the module runs below.

**Item a4: the fixture renders at the head.** 89 texts in W/6593/evidence/rendered/head/, each screened with the instrument: `files 89; rows by class {'PRIOR': 45}` (W/6593/evidence/screens/head/, SUMMARY.tsv beside the JSON). Every row is PRIOR, and none is NEW. The PRIOR rows that remain, grouped:

| text kind | line | length | class | kind | renders |
|---|---|---|---|---|---|
| README-doors | 9 | 24 | PRIOR | RUN | 1 |
| README-doors.md | 11 | 24 | PRIOR | RUN | 8 |
| README-makers | 9 | 24 | PRIOR | RUN | 1 |
| README-makers.md | 11 | 24 | PRIOR | RUN | 8 |
| README-records-1-doors.md | 9 | 24 | PRIOR | RUN | 8 |
| README-records-1-makers.md | 9 | 24 | PRIOR | RUN | 8 |
| README-reviewers | 9 | 24 | PRIOR | RUN | 1 |
| land-msg.txt | 42 | 29 | PRIOR | RUN | 1 |
| land-msg.txt | 45 | 29 | PRIOR | RUN | 5 |
| land-msg.txt | 46 | 29 | PRIOR | RUN | 2 |
| message-remainder | 14 | 29 | PRIOR | RUN | 1 |
| message-under | 14 | 29 | PRIOR | RUN | 1 |

Why each kind of row is left in place:
- **Landing-Basis lines** (land-msg line 42, 45 or 46 and records message line 14, length 29): the trailer key and the `founder <date>` prefix that evals/check_landing.py:241 parses. These are not engine words.
- **README table rule lines** (line 9 or 11, length 24): `|---|...|`, markdown syntax with no letter or digit, which the corpus test excuses for that reason. This is my own judgment, not a checker's parse, and I disclose it as such.
Nothing else remains. Between the screen of the (a) commit's renders (W/6593/evidence/screens/head-ac: `files 89 totals {'PRIOR': 81}`) and this one, the README's QUOTED verdict-cell phrase (length 13) and the reviewer line's run from a founder file (README-reviewers line 14, length 24) were re-worded away in 50f00b19.

**Item a5: the real renders, the spec's witness.**
- Clones: `git clone --quiet --branch main --single-branch https://github.com/librationhq/platform.git` into libration-worktrees/efu-rec-engine-6593 and efu-rec-llc-6593. Each exited 0, and each HEAD was `964299d78c11338a511fc40f236834f342b7ef0b`.
- From the worktree, `python3 -B -m tools.landing records --manifest <root's copy> --clone <clone> --hand <H> --out W/6593/evidence/rec-<x> --part 1` printed:
  - engine: `READY — records part 1 of 2 staged in <path>; its diff, measured as the CI door measures it, is 538,641 bytes, against the hand's 550,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it.`
  - living-loop-clock: `READY — records part 1 of 1 staged in <path>; its diff, measured as the CI door measures it, is 136,476 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it.`
- Screens:

| render | result line |
|---|---|
| rec-engine land-msg.txt | `FAILING HITS: 1 \| by class: {'PRIOR': 1}` (line 28, length 29, the Landing-Basis prefix) |
| rec-engine log-entry.txt | `FAILING HITS: 0 \| by class: {}` |
| rec-llc land-msg.txt | `FAILING HITS: 1 \| by class: {'PRIOR': 1}` (line 12, length 29, the Landing-Basis prefix) |
| rec-llc log-entry.txt | `FAILING HITS: 0 \| by class: {}` |

- Afterwards the clones held 22 and 6 staged paths, with HEAD unmoved. Neither was committed from or pushed from. Both were deleted with `rm -rf`, and `ls libration-worktrees | grep -c efu-rec` printed `0`.
- The records diff of the engine's part 1 moved from root's 538,668 bytes to 538,641; living-loop-clock's moved from 136,467 to 136,476. The carried-file header and the README lines changed length.

## (c) The log entry claims only what named_rulings lists

**Change.** `refusal_sentence` (texts.py:182-207) now says that the law list carries every ruling the message's own words cite, and that a ruling named only inside a quotation or a pasted heading is not listed. When no carried report ends REFUSED it says so plainly; otherwise it names the quoted, retold and held refusals. Its docstring says what the code does.

**Witnesses.**
- `test_a_ruling_named_only_in_a_quoted_heading_is_not_claimed_as_listed`: a door heading names ruling 64, quoted in the message and absent from the law list.
- `test_with_no_carried_refusal_the_entry_says_so_plainly`.
- At the base's texts.py and carry.py both are `FAIL` (W/6593/evidence/red-ac.txt: `Ran 3 tests in 8.071s` / `FAILED (failures=3)`, together with the corpus test). At the head both are green.

## (b) The counts say what they count

**Change.**
- `texts.SAVED` and `texts.LATER` (texts.py:160-161) name the population: the reports the hand saved and this manifest names, as of the landing commit.
- `door_count` (texts.py:164-179) counts the door reports carried against those reports, says that a report written after the commit, such as the CI door's review, is not counted, and says that its verdicts count the carried reports.
- `lane_counts` (texts.py:212-245), the banner's lane sentence (texts.py:560-561), `not_carried` (texts.py:259) and the code-lane README (carry.py:219-227) count against the same population.
- The message's doors label (texts.py:467-468) no longer claims the reports' own words. It says what each door line gives.
- I fixed the docstrings of door_count, lane_counts (new), refusal_sentence and banner_text. banner_text's old docstring said the banner names no carried file, which was false: it names a refused carried report.

**Witnesses.**
- New: `test_the_counts_name_what_they_count_with_nothing_held`, which covers banner and message with nothing held.
- Updated to the new words: the held test `test_a_not_carried_refused_report_is_named_in_the_refusal_sentence` and the bare-refusal test `test_a_refused_report_with_no_B_heading_is_retold_never_refused`.
- Red: with texts.py and carry.py at 964299d78, and again at a0bd895b7, the three are `FAIL`, giving `Ran 3 tests in 7.771s` / `FAILED (failures=3)` and `Ran 3 tests in 7.780s` / `FAILED (failures=3)` (W/6593/evidence/red-b-*.txt). Green at the head.

**The sweep.** W/6593/evidence/universals.tsv has 29 rows: 17 RE-WORDED and 12 TRUE as worded. Each row gives its location, its whole population with later reports included, and its mark. The re-worded ones found too wide:
- "each split under the threshold" was false at ruling 290's one-file remainder. It now reads "each part under ... unless it is one file over it alone".
- ruling 290's gloss (texts.py:266) had the same remainder fault.
- "Each carried file is the hand's saved bytes" was false for a redacted file. It is now qualified by the disclosed redaction, in texts.py:243 and carry.py:237.
- the records statement said every other report follows, which is false for a held report.
- the law list's head said every row is on main, which is false for a cite typed `at = "hand"`.
- the advisories' head said "the carried reports", which is false for a decision whose file is on main.

## (e) Tamper witnesses for H2 and H9 (and I10)

**Tests.**
- H2: `test_a_merge_tree_that_prints_no_tree_refuses`. Real git's merge-tree is handed a merge base that names no object, fails and prints no tree.
- H9: `test_a_re_keyed_migration_left_staged_refuses`. The re-keyed old migration is put back in the index just before `merged.after`.
- I10: `test_a_stray_staged_path_refuses_at_the_staged_set_compare`.

**Sabotage.** As in 6551's §(a), each check was disabled in place (`if False:`) and the named test was run. Each file was then restored by copying the saved original. I ran the named witness only, not the whole module, under each sabotage, which differs from 6551's whole-module runs.
- H2 (merge.py:248): `FAIL: test_a_merge_tree_that_prints_no_tree_refuses …` / `FAILED (failures=1)`. Restored: `restored: d773efa221a96d36 committed: d773efa221a96d36 porcelain: []`, then `Ran 1 test in 1.941s` / `OK` (W/6593/evidence/sabotage-H2.txt).
- H9 (merged.py:61, `if staged != want:`): `FAIL: test_a_re_keyed_migration_left_staged_refuses …` / `FAILED (failures=1)`. Restored: `restored: 6766904f51b82965 committed: 6766904f51b82965 porcelain: []`, then `OK` (sabotage-H9-rekey.txt).
- I10 (the same line): `FAILED (failures=1)`. Under that sabotage the dry refused later, on the architecture-map check. Restored: same digests, `porcelain: []`, then `OK` (sabotage-I10-stray.txt).

**Map.** Rows H2, H9 and I10 of CATALOGUE_MAP.md name the tests.

## (f) carry.guard's hex-run phone matches: not done, by the brief's condition

**Established.**
- CI's scanner applies the same pattern to every tracked file. packages/spine/tests/test_fictional_register.py:100 imports `PHONE` and `ALLOWED_PHONE` from packages/spine/pii.py. Its `test_every_telephone_number_is_in_the_fictional_register` (:925-939) runs `_PHONE.findall` over every file `git ls-files` names, evidence/ included (:400), and admits a hit only when ALLOWED_PHONE matches it or `_VERBATIM_RECORD` (:300) names its path and digest.
- carry.guard (carry.py:283-307) calls `pii.non_fictional_pii` (pii.py:170-182), which runs the same `PHONE.findall` and `ALLOWED_PHONE`.
- So a digit run the guard flags in a report would be flagged by CI once carried, unless a `_VERBATIM_RECORD` row named it, and that register is not L's file.

**Consequence.** carry.py's guard is unchanged. The count of releasable held reports from W/6512's inventory was not taken, because no cure is made here. The cure belongs in files this unit does not own: pii.py's pattern or the fictional register.

## (d) CATALOGUE_MAP.md: partly done

- **T14.** The count paragraph no longer lists T14 among the rows reached only by E2E. It says that T14 and T15 are reached by every dry run, because `__main__.one_pass` calls `basis_reads` (__main__.py:89).
- **Recount.** W/6593/scripts/mapcount_6593.py reproduces the base's figures on the base map: `rows 148 | dropped 1 · generated away 31 · implemented 116` and `implemented 116: witnessed 74, none 42`. On the head map it prints `implemented 116: witnessed 77, none 39`, which the count line now states, with 6 rows reached only by E2E.
- **Rows made true.** The two rows describing the texts (:231, :269) now hold of the re-worded engine.
- **Not done.** The "why no tamper reaches it" sentence for the other 14 thin rows (H10, H11, H18, H21, H24, H27, I12, T14, T15, W2, W3, W5, W6, W7). Each needs its own tamper analysis, and the clock went first to the musts and (e).

## The register entry

One entry is appended at the end of exchange/CHECKER_CHANGES.md under the provisional heading `## 39 (provisional, engine-followup) · 2026-10-28 — …`, in the form of main's last entry.
- It says what the engine's code now does differently and names the seven witnesses.
- It names no door, no verdict and no count of reports.
- Its added lines, screened as a text file: `FAILING HITS: 0 | by class: {}`.
- The number is left to the landing (ruling 286).

## Screens of what this unit writes

- The commit messages, each composed fresh and screened in file mode, gave `FAILING HITS: 0 | by class: {}` for every one (W/6593/commit-msgs/1-ac.txt, 2-b.txt, 3-e.txt, 4-register.txt, 5-comment.txt).
- The branch's whole diff and messages over the base (`r241_6509.py <H> claude/engine-followup-6593 --frm 964299d78…`, at f645c1b plus the register commit) gave `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 4`. The rows:
  - six QUOTED rows of length 1 to 3 that span two Python source lines: quote marks pairing across string literals in texts.py, not words;
  - test_landing_engine.py:407, length 24: a comment. Re-worded in b4dd29bd and re-screened by probe;
  - test_landing_engine.py:840, length 32: the end-to-end test's assertion of the Landing-Basis's parsed prefix.
  - NEW 0, and T1 0, so no message hit.

## The base screen of the fixture texts (item a1), by text, line and length

The 89 base renders, made with texts.py and carry.py at 964299d78 (W/6593/evidence/rendered/base/, screens in W/6593/evidence/screens/base/): `files 89; rows by class {'NEW': 2, 'PRIOR': 306}`. The NEW rows are the records message's opening sentence, line 3, length 24, in both size forms: root's defect, reproduced on the fixture. Grouped by text kind (the branch prefix of each file name dropped), line, length, class and kind, with the number of renders holding the row:

| text kind | line | length | class | kind | renders |
|---|---|---|---|---|---|
| README-doors | 9 | 24 | PRIOR | RUN | 1 |
| README-doors | 15 | 13 | PRIOR | QUOTED | 1 |
| README-doors | 15 | 25 | PRIOR | RUN | 1 |
| README-doors | 15 | 32 | PRIOR | RUN | 1 |
| README-doors.md | 5 | 25 | PRIOR | RUN | 8 |
| README-doors.md | 11 | 24 | PRIOR | RUN | 8 |
| README-doors.md | 15 | 13 | PRIOR | QUOTED | 8 |
| README-doors.md | 15 | 25 | PRIOR | RUN | 8 |
| README-doors.md | 15 | 32 | PRIOR | RUN | 8 |
| README-makers | 9 | 24 | PRIOR | RUN | 1 |
| README-makers | 14 | 13 | PRIOR | QUOTED | 1 |
| README-makers | 14 | 25 | PRIOR | RUN | 1 |
| README-makers | 14 | 32 | PRIOR | RUN | 1 |
| README-makers.md | 5 | 25 | PRIOR | RUN | 8 |
| README-makers.md | 11 | 24 | PRIOR | RUN | 8 |
| README-makers.md | 15 | 13 | PRIOR | QUOTED | 8 |
| README-makers.md | 15 | 25 | PRIOR | RUN | 8 |
| README-makers.md | 15 | 32 | PRIOR | RUN | 8 |
| README-records-1-doors.md | 9 | 24 | PRIOR | RUN | 8 |
| README-records-1-doors.md | 15 | 13 | PRIOR | QUOTED | 8 |
| README-records-1-doors.md | 15 | 25 | PRIOR | RUN | 8 |
| README-records-1-doors.md | 15 | 32 | PRIOR | RUN | 8 |
| README-records-1-makers.md | 9 | 24 | PRIOR | RUN | 8 |
| README-records-1-makers.md | 14 | 13 | PRIOR | QUOTED | 8 |
| README-records-1-makers.md | 14 | 25 | PRIOR | RUN | 8 |
| README-records-1-makers.md | 14 | 32 | PRIOR | RUN | 8 |
| README-reviewers | 9 | 24 | PRIOR | RUN | 1 |
| README-reviewers | 13 | 13 | PRIOR | QUOTED | 1 |
| README-reviewers | 13 | 25 | PRIOR | RUN | 1 |
| README-reviewers | 13 | 32 | PRIOR | RUN | 1 |
| README-reviewers | 14 | 24 | PRIOR | RUN | 1 |
| banner.txt | 1 | 24 | PRIOR | RUN | 8 |
| banner.txt | 1 | 34 | PRIOR | RUN | 8 |
| entry | 6 | 24 | PRIOR | RUN | 1 |
| entry | 6 | 29 | PRIOR | RUN | 1 |
| entry | 6 | 32 | PRIOR | RUN | 1 |
| land-msg.txt | 8 | 28 | PRIOR | RUN | 8 |
| land-msg.txt | 11 | 28 | PRIOR | RUN | 8 |
| land-msg.txt | 11 | 31 | PRIOR | RUN | 8 |
| land-msg.txt | 15 | 24 | PRIOR | RUN | 8 |
| land-msg.txt | 15 | 34 | PRIOR | RUN | 8 |
| land-msg.txt | 23 | 25 | PRIOR | RUN | 8 |
| land-msg.txt | 31 | 25 | PRIOR | RUN | 1 |
| land-msg.txt | 34 | 25 | PRIOR | RUN | 7 |
| land-msg.txt | 40 | 25 | PRIOR | RUN | 1 |
| land-msg.txt | 42 | 29 | PRIOR | RUN | 2 |
| land-msg.txt | 42 | 32 | PRIOR | RUN | 1 |
| land-msg.txt | 43 | 25 | PRIOR | RUN | 5 |
| land-msg.txt | 44 | 25 | PRIOR | RUN | 2 |
| land-msg.txt | 45 | 29 | PRIOR | RUN | 10 |
| land-msg.txt | 45 | 32 | PRIOR | RUN | 5 |
| land-msg.txt | 46 | 29 | PRIOR | RUN | 4 |
| land-msg.txt | 46 | 32 | PRIOR | RUN | 2 |
| log-entry.txt | 6 | 24 | PRIOR | RUN | 8 |
| log-entry.txt | 6 | 25 | PRIOR | RUN | 8 |
| log-entry.txt | 6 | 29 | PRIOR | RUN | 8 |
| log-entry.txt | 6 | 32 | PRIOR | RUN | 8 |
| message-remainder | 3 | 24 | NEW | RUN | 1 |
| message-remainder | 12 | 25 | PRIOR | RUN | 1 |
| message-remainder | 14 | 29 | PRIOR | RUN | 2 |
| message-remainder | 14 | 32 | PRIOR | RUN | 1 |
| message-under | 3 | 24 | NEW | RUN | 1 |
| message-under | 12 | 25 | PRIOR | RUN | 1 |
| message-under | 14 | 29 | PRIOR | RUN | 2 |
| message-under | 14 | 32 | PRIOR | RUN | 1 |
| redaction-one | 1 | 25 | PRIOR | RUN | 1 |
| redaction-two | 1 | 25 | PRIOR | RUN | 1 |

## The module runs (self-check 2)

The command, from the worktree: `SPINE_TEST_WORKER=6593 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.test_landing_engine`.
At the final head b4dd29bd (W/6593/evidence/tests/final-314-312.txt and final-linux.txt):
- macOS: `Python 3.14.3`, then `Ran 101 tests in 120.735s` / `OK`;
- Python 3.12, run as /opt/homebrew/bin/python3.12 directly: `Python 3.12.14`, then `Ran 101 tests in 106.634s` / `OK`;
- Linux, the local image `spine-linux-5154` at tag u2404-py31215, never pulled, in container spine-scratch-pg-6593 with `--rm`: `Python 3.12.15`, then `Ran 101 tests in 281.265s` / `OK`.

At 074d1e77, which differs from the head by one comment line (W/6593/evidence/tests/run314.txt, run312.txt and runlinux.txt):
- `Python 3.14.3`, then `Ran 101 tests in 167.273s` / `OK`;
- `Python 3.12.14`, then `Ran 101 tests in 166.859s` / `OK`;
- `Python 3.12.15` (Linux), then `Ran 101 tests in 331.622s` / `OK`.

N = 101. `def test_` occurs 105 times in the head's module: 101 are test methods on the test class (AST count), and 4 sit inside fixture strings (`test_one`, `test_two`, `test_in_a_string` and the migrations file's `test_anchor`). The base had 98 occurrences, which is 94 tests plus the same 4. The 7 new tests take 94 to 101.

## Guard suites and the map (self-check 3, macOS 3.14, one at a time)

- test_fictional_register: `Ran 13 tests in 19.692s` / `OK`
- test_pii: `Ran 18 tests in 37.990s` / `OK`
- test_archmap: `Ran 13 tests in 5.947s` / `OK`
- test_suite_integrity: `Ran 6 tests in 50.956s` / `OK`
- test_capability_ledger: `Ran 3 tests in 0.780s` / `OK`
- `python3 tools/archmap.py --check`: exit 0. ARCHITECTURE_MAP.md is untouched.

These ran on the tree at 074d1e77. b4dd29bd changes one comment in the engine's test module only.

## Not done, with reasons

- (f): CI's own scanner would flag the same digits, so the brief's rule leaves carry.py unchanged (section (f)).
- (d): the why-sentences for the 14 remaining thin rows (section (d)).
- Routed advisories: 6532 A1 (held-route id words), 6578 A6 (the `**B1 — BLOCKING.**` heading shape), 6588 A6 (the "as the code names it" label), 6534 A6 (the entry's checker-moves label), 6534 A1 / 6546 A6 (__init__.py:18-21), 6571 A3 (the comments citing a rule not on main), 6578 A5 (ruling 241's gloss), 6531 A1 (the network witness's argv), 6532 A2, 6532 A3. Each needs its own change and witness, and the clock went to the musts, (e) and the validations.
  - 6531 A2 (the cap sentences at the remainder edge) is touched only in part by the (b) sweep: texts.py:240-241 and ruling 290's gloss (texts.py:266) are now true at the remainder. carry.size_line is unchanged, and there is no witness of its own, so I do not claim it.
  - texts.py:478 and :482 (the advisories' heads, the 6532 A2 region) changed only by the (b) sweep's re-wording.
- No change by design: 6557 A3, 6531 A3 and CI #345 A4 (the landed register entry is append-only); 6557 A2 / 6585 A2 (held reports never land); 6546 A1-A3, 6578 A2-A4 and 6588 A3-A5 (records-part, manifest or founder matters, not engine code).

## The re-dry note

The texts move: the message, banner, log entry, READMEs, carried-file header and records texts all differ from what main's engine renders. Every package dried before this lands must be dried again once it is on main, including K1's landing prep, which is in flight on main's current engine. The records batch (the engine's parts 1-2 and living-loop-clock's part 1) must be re-staged with the landed engine. Item a5 shows that both part-1 renders screen NEW 0 under this head.

## What I could not establish

- Whether the code-landing texts (land-msg, banner and log entry of a real unit's dry or run) screen NEW 0 on real units. Only fixture renders and the two real records part-1 renders were measured.
- The founder files are outside the tree, so the corpus test cannot see them. Only the instrument screens of the 89 fixture renders, the two real renders, the messages, the entry and this report cover them.
- Whether the PRIOR rows that remain (the Landing-Basis prefix, the table rule line, and the QUOTED pairing artifacts in source) are accepted by the doors as left in place. I justify them above, but the table rule line rests on my judgment, not on a checker's parse.
- The whole module was not run under any sabotage. Only each named witness was.

## Slips, disclosed

- One whole-module run was started with `(… nohup … &)` (at 22:34Z), a form the brief names for long runs. That run was under nine minutes, and the walls forbid chaining with `&`. Later runs used the harness's background flag.
- A zsh `$rev:t` modifier turned `git show $rev:tools/...` into an invalid revision, so two red runs imported empty engine files (`ERROR … _FailedTest`). I discarded them, re-ran with `${rev}`, and restored the head's files, checked by sha256 (`a549b15a2af80381` and `7eeab961a129deaf` before and after).
- The I10 sabotage evidence was first written as sabotage-H9.txt and then renamed sabotage-I10-stray.txt.
- I deleted my own intermediate render folder W/6593/evidence/rendered/head-b.
- While locating runs I printed, in my own console only, the 12 to 20 characters before a run, never the run, and once a masked form of a wordless run (`|---|`). No span text is in any file I wrote.
- The guard suites and the first three-platform runs ran at 074d1e77. The head then moved by one comment commit, b4dd29bd, and the final runs are listed under "The module runs".

## Commands and result lines (in order; each verbatim result line is quoted above in its section)

- `shasum -a 256 W/6593/BRIEF.md` printed `b100ba852b1203fa66371ab4b6b78e8168f09da4461ca7078fcbb398116eb2ed`, which matches.
- `python3 -I -c "…open('W/6593/STARTED', 'x')…"` wrote `2026-10-28T21:53:28.782127+00:00`.
- `git -C <H> ls-remote origin main` printed `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main`.
- `git -C <H> worktree add -b claude/engine-followup-6593 libration-worktrees/engine-followup-6593 964299d78…` printed `HEAD is now at 964299d78 land: …`.
- GATE-ACTIVE was absent at every check (22:20Z, 22:27Z, 22:34Z, 22:42Z), and the oracle check `ps … | wc -l` printed `0`, so there was no wait.
- The instrument runs, the renders, the records runs, the red runs, the sabotage runs, the module and guard runs, `archmap --check`, the map recount and the commit-message screens are each given with their result lines in the sections above. Their outputs are under W/6593/evidence/.
- `git commit -q -F W/6593/commit-msgs/<n>.txt` ×5 produced the shas in the commit table.
- `docker run --rm --name spine-scratch-pg-6593 -v <worktree>:/w:ro -w /w -e SPINE_TEST_WORKER=6593 -e PYTHONDONTWRITEBYTECODE=1 -e PYTHONPATH=/w <image> sh -c "python3 --version; python3 -P -m unittest packages.spine.tests.test_landing_engine"` is 6551's line with only the worker id and name changed; `<image>` stands for the local image `spine-linux-5154` at tag u2404-py31215, which was not pulled. Afterwards `docker ps -a --format '{{.Names}}' | grep -c pg-6593` printed `0`: no container of mine remains, and no other container was touched

Member-facing words: none written. Fictional data only: every fixture uses the module's existing fictional values (example.edu and example.org addresses, and the fictional home directory the module already used), and no new number was invented. A count of the added lines of `git diff 964299d78 HEAD` holding a home-directory prefix or the account's name printed `0`. Every construct used exists in Python 3.12, and the 3.12 run is green.

This report, screened with the instrument in file mode before this line was added: `FAILING HITS: 4 | by class: {'PRIOR': 4}`. The rows are the commit table's path lists at lines 16 and 17 (length 31) and two markdown table rule lines at lines 79 and 198 (length 24). NEW 0. `carry.guard`, run over it as a carried report would be (W/6593/scripts/guard_final_6593.py), printed `carry.guard: passes`.
