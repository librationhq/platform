*Saved verbatim from the report of door 6588 on living-loop-clock; nothing below this line is added or removed.*

#6588 DOOR-ENGINE-banner: the signing door's read of the landing package of living-loop-clock at tip 4eb5a151b over main e8f0f0e6b

PACKAGE fca4be3c01d5e73e

Door 6588 (Opus 5.5, xhigh effort), the banner door that ruling 13 and the engine's `run` and `gate` require for this unit, under root 6319. I judged no earlier round of living-loop-clock and built none of it. I am none of doors 6518, 6520 and 6521, and none of the doors the manifest names. The final maker's report, which I read whole, is `M-LIVING-LOOP-CLOCK-prep-6563-report.md` (26,110 bytes, sha256 `cefcf4fe9ef750aeb2594c7f2697adad428b1c31d8857a58430bed19546e09b3`, equal to the dry stamp's `final_maker` pin). My clock started at 2026-10-28T02:31:59Z. Every time below is UTC and comes from the system clock.

Notation. "The clone" is root's clone of main for this unit, at `e8f0f0e6b`, holding the engine. "The hand's checkout" is the session checkout where the unit's reports are saved. "The out directory" is where the dry wrote its texts. Repository paths are relative to a tree root. I wrote nothing in the clone, the out directory or the hand's checkout. I made no push, and I ran no `run`, `gate` or `records`.

## 1. The subject, measured

| item | measured | equal to the brief |
|---|---|---|
| tip on origin | `git ls-remote origin` printed `4eb5a151bb4388d7a7ec10261de3cd64eee79246 refs/heads/claude/living-loop-clock-prep-6563` (the tab shown as a space; at 02:53:36Z, and earlier in the run) | yes |
| main on origin | the same read printed `e8f0f0e6b189539ad700b822bfcbb543ec9a2ee6 refs/heads/main` | yes |
| clone HEAD | `git rev-parse HEAD` printed `e8f0f0e6b189539ad700b822bfcbb543ec9a2ee6`; `git status --short` printed nothing | yes |
| the unit's commits over `7d9185ace` | `009577aab` (test), `c11bdb845` (tools: contract digest and register entry), `4eb5a151b` (tools: the manifest), each with one parent | yes |
| DRY-STAMP.json | 1,069 bytes, sha256 `e5f4defe92156e08a1823b27ac97769b56a82f9747f2059e7aa628c84174ee92` | yes |
| the stamp's fields | date 2026-10-28, base `e8f0f0e6b…`, tip `4eb5a151b…`, final_maker `cefcf4fe…`, manifest `904469d9…`, package `fca4be3c01d5e73e` | yes |
| the eight texts | each file's sha256 equals its entry in the stamp: 8 of 8. The package digest, recomputed by the engine's formula (sha256 over the sorted names and texts, first 16 hex), is `fca4be3c01d5e73e` | yes |
| the manifest copy | 8,422 bytes, sha256 `1770812f39a68e44deab882864ec261d2b022e72ecda88d9fd6723ef39173e81`; `cmp` against the tip's `tools/landing/manifests/living-loop-clock.toml` printed nothing (equal). The engine's own `manifest.digest` over it printed `904469d934de529031ddb3ef66ed41f72ad9330506db57fe5aac8a9499d450d2` | yes (the file's sha256 is not the digest. The digest is the engine's typed-field digest, and it equals the stamp) |
| the dry's own land message | the copy in the dry's subfolder is byte-equal (`cmp`) to `land-msg.txt` | n/a |

The dry's console names no refusal. It printed the final maker pin, the tip from `--tip` by ls-remote, the register's resolution rule, the DRY RUN line (61 banner lines plus 1 blank at fix_plan.md line 19, longest line 78; the code pull request 66,999 bytes against the 400,000 threshold; records lane 3 reports in 1 part) and the PACKAGE line.

## 2. Every sentence of every text, against its source

The texts are `land-msg.txt` (66 lines, 12,658 bytes), `banner.txt` (one line, 4,325 bytes), `banner-wrapped.txt` (61 lines plus a trailing blank, 4,449 bytes), `log-entry.txt` (3,594 bytes), `README-doors.md` (2,521), `README-makers.md` (2,247), `README-records-1-doors.md` (1,869) and `README-records-1-makers.md` (2,037). The signing-door placeholders (`__SIGNING_NAME__` and the like) are the engine's, as designed for a dry.

**What it is (land message lines 3-5, banner, log entry).** These are the manifest's `[substance].what_it_is`, pasted. Each clause holds at the tip:
- One helper, `_quiet_window_covering`, and one constant, `CAMPUS_TZ`, are added. The fixture's tenant-timezone write now passes `CAMPUS_TZ` where it passed a literal, and the helper's `tz` defaults to `CAMPUS_TZ`.
- The leg's policy write now takes `json.dumps(_quiet_window_covering(datetime.now(timezone.utc)))` in place of the fixed literal window, which ran from midnight to the last minute of the day. The leg sits in `test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it`, which is the "expired-apology test".
- The witness class `QuietWindowHoldsAtEveryCampusMinute` needs no database. It calls `plan_channels` from `packages.spine.notify.cascade` with routine urgency at four instants. Two are campus 23:59:30 on a daylight-time night (2026-10-27T06:59:30Z) and on a standard-time night (2026-11-03T07:59:30Z). The other two are campus 01:30 before and after the clocks go back (2026-11-01T08:30Z and 09:30Z). Each instant has a 5-second margin added. This matches "half a minute before midnight in daylight time and in standard time, and on both sides of the repeated autumn hour".
- The contract's one changed line is the digest for `packages/spine/tests/test_living_loop.py`, and it equals the sha256 of that module at the tip (my comparison printed `MATCH`). The register gains one heading, which opens `## 34 (provisional, living-loop-clock) · 2026-10-26`.
- "Used to write a fixed window that cannot hold the last minute … failed whenever it ran in that minute". The fixed window is in the base bytes. That the product's quiet end is exclusive, and that the leg went red in that minute, are the measurements of doors 6520 and 6521. I re-read them and did not re-run them (Could not verify).

**What it does not do (lines 7-10).** The unit changes four paths: the test module, the contract, the register and the manifest. None is product code. The beat's single send clock is the separate BEAT-CLOCK unit: root's beat-clock briefs give one send clock per beat, read from the wall clock, with this leg as a witness. The other suite's failure, with a one-minute early-morning window, is door 6520's A6. Each bullet is true. On the label "as the code names it", see A6.

**The checker moves (lines 12-14).** The contract diff is `+1 −1`, and its keys (`files`, `required_ids`, `reviewed_base`) are unchanged. The module gains one helper function and one test class. My AST comparison found 305 assertion calls in 28 functions at the base, and every one stands byte for byte in the same function at the tip. The tip holds 307; the 2 new ones are in the new test. No existing assertion is edited, removed or loosened.

**What changes (line 16).** These counts were recomputed in the clone:
- `rev-list --count 7d9185ace..4eb5a151b` → `3`, and `--merges` → `0`.
- Each of the 3 commits carries one Co-Authored-By trailer naming Claude Opus 5.5.
- `git diff --numstat --no-renames 7d9185ace 4eb5a151b` → `18 0` register, `57 2` test module, `165 0` manifest (status A), `1 1` contract. That is 4 files (1 added, 3 modified), +241 −3. The text lists the same four rows, largest first.
- The base is main at `e8f0f0e6b`.

**The merge (lines 18-23; banner "A MERGED STATE").** Main's changes since `7d9185ace` (23 paths) meet the unit's 4 paths only at `exchange/CHECKER_CHANGES.md` (`comm -12` printed that one path). So 3 files land at the tip's blob, 0 merge clean with both sides' patches, and 1 is resolved. The unit's register change is one hunk, `@@ -2200,0 +2201,18 @@`, with 18 added lines and no removed line: "main's file whole, then the unit's 18 lines … no line dropped". The unit adds `tools/landing/manifests/living-loop-clock.toml` beside main's `landing-engine.toml`. It touches no path that the engine's landing added or changed except the register: "changes no file the engine adds or regenerates".

**The numbers (line 25; banner "THE NUMBERS").**
- Entry 38. Main's register holds fixed entries 1-31, then provisional headings. Since the fixed 31, main's first-parent commits that add a numbered heading to the register are #327 HARDENER-1, #332 AC-10, #334 STAGING-1, #336 MB-1, #339 and #345 LANDING-ENGINE, which read as 32-37. #323 added none, and PII-1 added the fixed 31. So the next number is 38, matching root's CHECK.
- No migration. Main's last migration is `0132_the_appeal_count_has_an_index.sql`, last touched by #339, and the unit's diff holds no `db/` path.
- The anchors 112 and 64. The engine's regexes read 112 and 64 from main's `test_migrations.py`, and the tip's copy is byte-equal. Main's own `sqltext.strip_comments` over main's 132 numbered migrations counts `ALWAYS 112 RLS 64`.
- The contract binds 14 files, and of them the unit touches `packages/spine/tests/test_living_loop.py` only.
- The register's earlier lines are all kept (0 removed lines).
- Tests: the AST count gives 20 at the base and 21 at the tip, the one added being `QuietWindowHoldsAtEveryCampusMinute.test_the_window_holds_a_routine_notice_at_each_instant`.
- The contract changes and the capability ledger does not.
- Sealed paths: main's `tools/session.py` lists 12, and their intersection with the landing's paths (the four plus `fix_plan.md` and `session/HANDOFF_LOG.md`) is empty, and none of the 12 lies under `evidence/`.

**The law (lines 27-38).** Each of the 11 cited lines on main at `e8f0f0e6b` opens with the heading of the ruling or rule it names. These are rulings 123 (`RULINGS_2026-09-30.md:15`), 64 (`RULINGS_2026-09-24.md:78`), 235 (`RULINGS_2026-10-11.md:5`), 286 (`RULINGS_2026-10-14.md:31`), 13 (`RULINGS_2026-09-12.md:262`), 278, 279, 287 and 290 (`RULINGS_2026-10-14.md:7`, `:9`, `:33`, `:43`), and rules 36 and 38 (`STANDING_AUTHORITY.md:143`, `:158`). I read the manifest's four cited rulings (123, 64, 235 and 286) and ruling 287 at those lines, and the heading paragraphs of rulings 13, 278, 279 and 290. Each gloss is a true short statement of its ruling. I quote none of them. I also read ruling 282 (`RULINGS_2026-10-14.md:19`) for the manifest's `[deps]` comment, which agrees with it.

**The doors (lines 40-42; banner "THE DOORS").**
- "2 door reports carried, of the 4 door reports on this unit, 2 ending SAFE": the carried two are door 6520 and the signing door; the 4 are 6518, 6520, 6521 and the signing door. See section 5, and A1 and A2.
- 6520's quoted opening equals the first heading line of its report (210 characters, so it is not truncated).
- Its verdict, SAFE, is its last line, and "in the records lane, part 1" is right.

**The records (line 44; banner; log entry; READMEs).**
- The commit carries 4 files: the two reports and two generated READMEs. The records lane carries 3 of the other 5 (1 door, 2 makers) in 1 part.
- The cap of 800,000 is `tools/door.py`'s `MAX_DIFF_BYTES` on main. The part's three carried files total 125,264 bytes, under the 400,000 threshold.
- Using the engine's `carry.report` and `carried_bytes`, I find home-path replacements in 3 carried records, 5 replacements in total (6520: 2, 6510: 1, 6515: 2). Every carried form opens with its disclosure line, and the README rows give each original digest (table in section 4).
- The two reasons for not carrying are true. 6518 writes three working-folder locations with a leading tilde, and 6521 writes two. I counted these by pattern and did not print them, and the engine's one replacement does not reach that form.

**The advisories (lines 46-56).**
- 5 rows quote 6520's headings, and all 7 of its headings appear byte-equal in the message. 5 rows give ids only for the held 6518 and 6521, with the engine's held clause.
- Each disposition is true of the record:
  - 6520 A1/A2: the prep commit adds only the manifest.
  - 6520 A3: ruling 123 names both doors, and the A3 row's cite resolves on main to ruling 123.
  - 6520 A4: branch messages do not enter main on the engine route.
  - 6520 A5: root's beat-clock design keeps this leg as a witness.
  - 6520 A6/A7: the unit touches neither that suite nor `cascade.py`.
  - 6518 A1: 6520 measured a margin of at least 3,541 s against a gap of 0.036-0.094 s.
  - 6518 A2/A4: no text quotes a merge-tree id (the texts hold three full ids, each a commit by `git cat-file -t`, and neither tree id 6518 printed), and PRIOR rows are listed, never blocking.
  - 6518 A3: 6520's self-screen matched both number forms.
  - 6521 A1: that door's own report says the cure is right under either cause.
  - 6521 A2/A3: no deletion is proposed, and the misnamed path is a brief's.
- The 10 rows decide all 14 advisories of the three doors: 6520 has 7, 6518 has 4 and 6521 has 3.

**What does not change, the reversal and the basis (lines 58-66).**
- Line 58 holds (see "The checker moves" and "The numbers").
- The reversal scope is `[substance].revert`.
- The Landing-Basis statement is a true statement, in the unit's own words, of ruling 123 as I read it at `RULINGS_2026-09-30.md:15-19`, and it quotes nothing.
- The trailers are `[basis].session` and `[basis].co_author`.

**The banner, the wrapped banner and the log entry** repeat the facts above. The wrapped banner's words equal the banner's: 657 against 657 once the `> ` prefixes are stripped. It has 61 non-empty lines, the longest 78 characters, as the dry printed. The log entry's last sentence claims every ruling cited with its line and every refusal in its door's words. The first part holds (see the law list). The second is vacuous, see A7.

**The READMEs.**
- The rows' bytes and digests equal my recomputation: 6563 is 26,110 bytes, `cefcf4fe9ef750ae`, not redacted. 6520 is 50,163, `33d3aa1bf7e887e1`, original `d5b91d184c6d5975`. 6510 is 38,954, `af3a1b09651e0919`, original `c6847cae92128cfa`. 6515 is 36,147, `9b5c9b068db0aede`, original `57145c6c46b4e49a`.
- The verdict cells are right: 6520's last line is SAFE, and each maker's last line is prose, so its cell reads "in the report".
- "Round first" for 6510 and 6563 is the engine's reading of names that carry no round.
- The manifest-digest sentence matches `__main__.py`: `run` refuses a changed digest, and `records` compares the README's digest.

## 3. The ruling-241 screen of the texts

Instrument: worker 6509's `r241_6509.py` (sha256 `afeb9cab67ed7a908f7b8a27b5d5118d574ef3330d7a87db10f0bd13b04604f0`), `--textfile` mode, one file per run, against the hand's checkout. Result lines, verbatim, with the RSS and seconds fields left out:
- `land-msg.txt`: `FAILING HITS: 14 | by class: {'PRIOR': 14} | T1 0 T2 14 | messages 0`
- `banner.txt`: `FAILING HITS: 6 | by class: {'PRIOR': 6} | T1 0 T2 6 | messages 0`
- `banner-wrapped.txt`: `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0`
- `log-entry.txt`: `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0`
- `README-doors.md`: `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0`
- `README-makers.md`: `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0`
- `README-records-1-doors.md`: `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0`
- `README-records-1-makers.md`: `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0`
- the manifest copy: `FAILING HITS: 9 | by class: {'PRIOR': 9} | T1 0 T2 9 | messages 0`

Per class over the eight texts: NEW 0, PRIOR 47, and no other class. The manifest has NEW 0 and PRIOR 9. Class for class, these counts equal the final maker's counts over its stand-in dry's eight texts and over the committed manifest. I printed no span.

The same instrument over the six reports' carried forms, built by the engine's `carried_bytes`, all NEW 0: 6563 PRIOR 11, 6520 PRIOR 16, 6510 PRIOR 21, 6515 PRIOR 19, 6518 PRIOR 20, 6521 PRIOR 17.

Further checks on the eight texts and the six carried forms:
- Private paths, in the eight texts: a line count of tilde paths, the account's home, the system's private and temporary folders, the reviews folder, the worktrees folder and the cloud backup folder is 0 in each text. The only matches were the bare `<HOME>` token word in prose. The carried forms are covered in section 2 and in A5.
- Person data: main's `packages/spine/pii.py` `non_fictional_pii` returns nothing for every text and every carried form.
- The engine's other guard shapes: 0 receipt-shaped 43-character runs, 0 digest-claim lines, and the account name absent.

## 4. The named reports, with bytes and digests

| report (in `exchange/session-2026-10-11-claude/`) | saved bytes | saved sha256 | carried form | placement |
|---|---|---|---|---|
| `M-LIVING-LOOP-CLOCK-prep-6563-report.md` (maker 6563, final maker) | 26,110 | `cefcf4fe9ef750aeb2594c7f2697adad428b1c31d8857a58430bed19546e09b3` | 26,110, no substitution | code lane |
| `DOOR-LIVING-LOOP-CLOCK-ordinary-r2-6520.md` (door 6520) | 50,004 | `d5b91d184c6d5975ee3fb99a9c3c2154b072728315d9311420627978c0680b0f` | 50,163, `33d3aa1bf7e887e1`, 2 substitutions | records part 1 |
| `M-LIVING-LOOP-CLOCK-6510-report.md` (maker 6510) | 38,782 | `c6847cae92128cfaff2bbd0643e3f91cac9d66200ac84969d257dbf5e3f5d098` | 38,954, `af3a1b09651e0919`, 1 substitution | records part 1 |
| `M-LIVING-LOOP-CLOCK-r2-6515-report.md` (maker 6515) | 35,988 | `57145c6c46b4e49a447f7b4c341321d98291888c868e8da8c02b0eeab6ea9232` | 36,147, `9b5c9b068db0aede`, 2 substitutions | records part 1 |
| `DOOR-LIVING-LOOP-CLOCK-precheck-r2-6518.md` (door 6518) | 49,245 | `fc30bc56a16e305c8223cd54177a0eabbb4d7cd119e27feff3f86e83bae9023e` | held | not carried: three working-folder locations with a leading tilde |
| `DOOR-LIVING-LOOP-CLOCK-bypass-r2-6521.md` (door 6521) | 35,514 | `2b28da715d59d99ee1f049d513dbe9172c4e4dd56ea5a4f075ff84ab5863ca1e` | held | not carried: two working-folder locations with a leading tilde |

The lane's three pins in the manifest equal the saved sha256s. Each of the six saves equals its worker's own report bytes under the save's one header line and one empty line (6 of 6). I quote no word of the two held reports. I read their last lines only for the verdict, as the engine does, and both verdicts are SAFE. I read their advisory sections only to test the dispositions.

## 5. The population, measured by myself

- Search 1: every unit folder of the reviews folder (`ls -d */ | wc -l` → `1734`), for briefs and reports naming living-loop-clock. 29 briefs and 17 reports name it, in 35 units in all.
- Search 2: each unit's heading. 9 units are about this unit: makers 6510 (round 1) and 6515 (round 2); precheck 6518 and doors 6520 and 6521 (round 2); prep makers 6561, 6562 and 6563; and this door, 6588.
- The other 26 mention it in passing. They are the web-cure doors on the landing order, the BEAT-CLOCK makers that run its leg as a witness, the engine's rounds and banner doors that list it in their populations, one AC-5 maker that names its run form, five J-2 prechecks, and one PG-1 precheck.
- 6561 and 6562 each hold a RETIRED note that says they were registered and never started, and neither has a report.
- The hand's checkout holds exactly six files matching the manifest's glob, the six above. No other file under `exchange/` or `evidence/` has living-loop-clock in its name.
- GitHub: `gh pr list --state all --head claude/living-loop-clock-prep-6563` and the same for `claude/living-loop-clock-6510` each printed `[]`. There is no pull request of this unit yet, so there is no CI review to save.
- Result: six reports (6510, 6515, 6518, 6520, 6521 and 6563), each saved, each carried or named, plus the signing door's to come. Root's measure is equal.
- Door reports on the unit: 6518, 6520, 6521 and the signing door, which makes 4. The unit's reports other than the two in the code lane: 6510, 6515, 6518, 6520 and 6521, which makes 5. Both equal the texts.
- No report is unsaved or unnamed.

## 6. My sweep of counts and universals

Each row is measured over its whole population, reports written later included.

| claim (text) | population and measure | verdict |
|---|---|---|
| 3 commits, none a merge (land message, banner, log entry) | rev-list 3, merges 0 | true |
| 3 carry a Co-Authored-By trailer naming Claude Opus 5.5 | 3 of 3 | true |
| 4 files, 1 added and 3 modified, +241 −3 | numstat | true |
| 3 at the tip's blob, 0 clean, 1 resolved | intersection with main's 23 changed paths | true |
| the unit's 18 lines, no line dropped; every earlier register line kept; the unit only appends | 1 hunk, 18 added, 0 removed | true |
| the only file both sides change | 1 path | true |
| the unit's one entry | 1 heading added | true |
| changes no file the engine adds or regenerates | none but the register, which the merge note names | true |
| entry 38; the provisional entries 32-37 in landing order | 6 first-parent landings since the first provisional heading | true |
| no migration; 0132 (#339) stays last | no `db/` path; last file `0132_…` | true |
| 14 bound files, one touched | contract `files` 14 | true |
| 1 `def test_` of the module's 21 | AST 20 → 21 | true |
| no sealed path; no capability-ledger row | intersections empty | true |
| every ruling in the law list on main at the base (11 rows) | 11 of 11 heading lines | true |
| 2 door reports carried, of the 4 on this unit, 2 ending SAFE (message, banner) | carried 6520 and signing door; on the unit 6518, 6520, 6521 and signing door | true as of the commit; A1, A2 |
| 4 files under rule 38; two reports; a README in each directory | engine's code lane | true |
| 3 reports, 1 door and 2 maker, of the unit's other 5, in 1 pull request; part 1, 3 files | lane 3, held 2, parts 1 | true as of the commit; A1 |
| each split under the 400,000 threshold | one part, 125,264 bytes of carried files | true |
| each carried file the hand's saved bytes | 3 of 3 equal under the disclosed header | true |
| 3 carried records, 5 substitutions | 2 + 1 + 2 | true |
| both not carried named with the hand's reason | 2 of 2 in line 44 | true |
| 5 rows quote headings; 5 rows ids only; each held | 5 + 5 of 10 | true |
| no assertion changes; each earlier assertion stands in its own test | 305 of 305 | true |
| every ruling cited with its line; every refusal in its door's words (log entry) | 11 of 11; 0 refusals on the unit | true; the second is vacuous (A7) |
| README: of the unit's other 5, 3 follow and 2 not carried; 1 pull request | as above | true as of the dated generation; A1 |
| every save opens with the header line, then one empty line, then the bytes unchanged (manifest comment) | 6 of 6 | true |
| the lane names the reports whose carried bytes screen clean, with no private reference and a passing guard (manifest comment) | lane 3 clean, NEW 0, guard passes; held 2 fail on tilde paths | true under root's rule E2-P; A5 |
| each of the two held reports spells a working-folder location with a leading tilde (manifest comment and `why`) | 3 and 2 | true |
| `signing_door` absent at dry (comment) | no such key in the copy | true |
| "three" and "two" working-folder locations (not_carried `why`) | 3 and 2 | true |
| one helper, one constant, one test class, the one digest, one entry (`[substance]`) | 1, 1, 1, 1, 1 | true |
| every other field of the contract stays as it was | `+1 −1`, keys unchanged | true |
| ten decision rows decide 6520 A1-A7, 6518 A1-A4 and 6521 A1-A3 | 14 ids in 10 rows; the engine refuses an id with no heading, and the dry passed | true |
| the title's "every campus minute" | the witness's four instants; door 6520's swept minimum holding gap of 3,541 s (a door's measurement) | true on the record |

No count or universal holds only under a qualifier that is not stated in the text, as I read the texts. The four rows marked "as of the commit" are dated texts that speak as of their landing, and I give my reasoning in A1 because it is the closest call in this review.

## 7. The prep commit

- `git diff --name-only c11bdb845 4eb5a151b` → `tools/landing/manifests/living-loop-clock.toml`, one line, and `--stat` → `1 file changed, 165 insertions(+)`. The tree is otherwise equal.
- `4eb5a151b` has tree `8b62d3a52ae457d32ce8428940d95a5b867b7671`, the same tree as maker 6563's `55ae912933b54feaef065e4d152a8403ed26aef3` (read from the hand's object store), so root's rebuild changed the message only.
- `python3 -I -B tools/archmap.py --check`, run in a `git archive` extract of the tip, → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

## 8. Commands and conditions

- The gate oracle count, by the brief's `ps … | awk … | wc -l`, read `2` at 02:36Z and at 02:53Z, and root's gate-window marker file existed, marking a fresh-clone oracle on main. I began no heavy step: no test suite, no group run and no Linux-image run. I ran git reads, the screen instrument and short Python reads, so I had no wait to record.
- The test-agent ceiling did not bind, because I ran no unittest.
- I created no container.

## 9. This report's screen

The same instrument in `--textfile` mode over this file's final bytes printed: `FAILING HITS: 7 | by class: {'PRIOR': 7} | T1 0 T2 7 | messages 0` (NEW 0). The private-path line count (the pattern of section 3, plus any path into the reviews folder, root's ceremony folder or the session scratchpad) over this file is 0. Main's person-data guard, the engine's 43-character, digest-line and account-name shapes, and a `**B<n>.` heading count over this file's saved form (the save header line, one empty line, then these bytes) give: person-data findings 0, 43-character runs 0, digest-claim lines 0, the account name absent, and `**B<n>.` headings 0, so the engine will quote no blocking heading from this report. The heading's agent, read by the engine's `door_of` under the name `DOOR-LIVING-LOOP-CLOCK-banner-6588.md`, is 6588 with no round, which the engine prints as "its first read". The PACKAGE line and the final maker's file name are both present, as `run` requires. The saved form itself screened `FAILING HITS: 7 | by class: {'PRIOR': 7} | T1 0 T2 7 | messages 0`. I quote no ruling text.

## Slips, disclosed

1. To run archmap, I extracted the whole tip tree by `git archive` into my scratch folder, and that placed 3 walled entries there. I did not open or list them by content, and I deleted them unread (`rm -rf` on the matched names; the recount printed `0`). archmap reads only `packages/spine/`, `db/migrations/` and the map.
2. One read printed the unit's commit author field (person data, by class) to my console. It is in no file I wrote.
3. Several read-only commands began with `cd <dir> &&`, which is a `cd` in a command chain. Each used absolute paths and wrote nothing.
4. One command's `echo =====` was taken by zsh as an expansion and errored. The comparison it was meant to separate ran again cleanly.
5. One private-path survey printed masked fragments of the held reports' tilde paths (folder names, with the rest masked) to my console, never to a file.

## BLOCKING

**None.**

## Advisory

- **A1. The texts' counts of reports on this unit leave out the CI door's review of this landing's pull requests, and no sentence in this commit says so.**
  - "Of the 4 door reports on this unit" and "the unit's other 5" equal my measure today (section 5). The CI door's review of the code pull request will exist before the merge, and its review of records part 1 will exist after it. The engine's own register entry on main names such reviews among the reports on a unit.
  - I read these counts as true as of the commit, because every text is dated (the message is the landing commit's, the banner and log entry carry 2026-10-28, and each README says it was generated at landing). That is how banner door 6587 (its A1) and the CI door's review of #345 (its A5) read the same shape. Unlike the engine's landing, though, no register sentence in this commit says that the counts leave those reviews out.
  - If root wants the qualifier written, one sentence in the manifest's typed substance would carry it. That is a manifest-only change, and it would mean a new dry and a new banner door.
- **A2. The verdict count "2 ending SAFE" covers just the pair that is carried; 6518 and 6521, held, end SAFE as well.**
  - The message's "of the 4 door reports on this unit, 2 ending SAFE" and the banner's "read it: 2 ending SAFE" attach the verdict count to the carried reports, so each is true as worded. A reader could take it as 2 of 4, which understates the record. All four end SAFE, once this report signs.
- **A3. Ruling 123's second-door condition, and ruling 64's door of a different vantage, rest on bypass door 6521's report, which is held from the record.**
  - The texts name 6521 as not carried, with its reason, but they do not say it carries that written answer. Main will not hold the answer until the founder rules on the tilde form. Root's decisions log already records this under the held-reports wait. No text claims the answer is carried, so nothing here is false.
- **A4. The manifest comment "saved by the hand after this manifest's commit" is true of maker 6563's commit and not of the rebuilt tip.**
  - `55ae912` (committed 2026-10-27T14:02:44Z) comes before the save's last write (14:43:47Z by its file time), and the save comes before the rebuilt `4eb5a151b` (14:45:37Z). The two commits hold the same tree.
  - The same convention, in nearly the same words, stands in main's `landing-engine.toml` and `checks.py`, and the comment's point holds: the manifest cannot pin a report written about its own commit.
- **A5. The manifest comment "with no private reference" holds under root's rule E2-P, which carries ruling 287's `<HOME>`-token form.**
  - The lane's three carried forms still name token-form paths: into the worktrees folder (6510 on 1 line, 6515 on 2) and into the reviews and worktrees folders (6520 on 1 line).
  - The comment's next sentence draws the line at the tilde form that the one replacement cannot reach, so I read the qualifier as stated. These three reports reach main in the records part, not in this commit.
- **A6. The engine's label "What it does not do, as the code names it" is wider than this unit's code.**
  - The code names the window's exclusive end (the leg's comment) and the send path's own wall clock (the witness's docstring).
  - It does not name the separate beat-clock unit or the other suite's failure, which come from door 6520's A5 and A6.
  - Each bullet is true. The label is the engine's template, already on main.
- **A7. The log entry's "every refusal in its door's own words" is vacuously true: no door on this unit refused.**
  - 6518, 6520 and 6521 each end SAFE, and the message carries no refusal.

## Could not verify

- The real run's texts, with this report in place of the placeholders, do not exist yet. I screened this report, including its heading, which the run will quote, but not the run's rendered message. I also built a simulation, which puts this report's name, number and heading into the dry's land message in place of the placeholders, and it screened `FAILING HITS: 14 | by class: {'PRIOR': 14} | T1 0 T2 14 | messages 0`. That is my approximation, not the engine's rendering.
- I recomputed the dry's staged set from git, not from the dry's temporary clone, which the engine removes. That the commit carries exactly the 4 branch paths, the 4 records, `fix_plan.md` and `session/HANDOFF_LOG.md` rests on reading the engine's code. That the gate's commit is one commit on main rests on `land.sh` and on how the hand merges.
- I did not re-run the doors' measurements: the leg red at campus 23:59 on the base, the product's exclusive end, the margin sweep, and the green runs on both interpreters. I verified the code's structure, the assertions' survival and the witness's instants statically.
- I ran no test module. The brief names none for this door, and a gate window was open.
- The screen's PRIOR class is measured against main's text at `7d9185ace`, which is fixed in the instrument, not at `e8f0f0e6b`.
- Whether the CI door will read A1 as an advisory, as it did on #345, is its decision.

SAFE
