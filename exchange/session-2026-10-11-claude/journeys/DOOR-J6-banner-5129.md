*Saved verbatim by the orchestrating hand from door 5129's round-1 SubagentHandback message (J6's first banner door on the round-13 package: REFUSED on four sentences of the landing texts — B1 a quotation attributed to door 5041's round 10 that it did not write; B2 the message's run figures resting on maker 4956's uncarried round-11 report while the makers README says the texts rest on none of its words; B3 the doors README's banner row naming round 11 as the cut read; B4 a refusal's object retold beside door 5042's round-4 heading — with every fact of the unit, the window and the carry checked, eight advisories, and three slips of its own disclosed, among them the freshening of fifteen existing loose objects' mtimes in the stand-in's store by a merge-tree reproduction, no byte changed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:42 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: the door had not signed this cut before, so ruling 259 class 1 does not exempt the refusal; it is J6's first counted refusal under ruling 237; the cure is maker 4956's round 14 for this door's round 2, and this report is carried as history.*

# DOOR 5129, round 1: the banner door on J6's landing package (maker 4956's round-13 cut)

Worker 5129, report-only. I built none of J6, none of the package, and had read none of it before this round. Model: Opus 5.5 (`claude-opus-5-5`), as my harness states; I cannot see the run's effort.

**Abbreviations.** `<H>` is the hand's worktree; `<W>` is J6's worktree (`claude/j6-recut3-4956`); `<S>` is the session scratchpad; `<L>` = `<S>/4956/land`; `<J>` = `<H>/exchange/session-2026-10-11-claude/journeys`. Line numbers of the texts are those of the pinned templates in `<L>`.

## STATE

- **Clock** (`TZ=Asia/Kolkata date`): opened 08:12:23 IST, closed 08:36:09 IST, 2026-10-14.
- **`<W>`**: HEAD `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e` at open and at close; `status --porcelain` 0 lines both times.
- **`<H>`**: HEAD `46c6c9fb840807497bba1f7d05680dd825ba21da` at open, `be51283ce9117c9882514b3728825dd6ac018ee6` at close (eight records commits by the hand during my run, `a9935e588` to `be51283ce`); porcelain 0 lines both times. At close I re-ran the carry check: all 42 fixed rows still recompute.
- **GitHub, by `gh` reads only**: `commits/main` = `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`; `branches/claude/j6-recut3-4956` = `07cbe0da2bcccdad282adb5672b4c4f576316bf9`; open pull requests: `0`.
- **What I ran**: no window run, no module, no web suite, no fetch, no container. One `bash -n`. `check_landing.py` once, on my own filled copy. The guard function (`non_fictional_pii`) called directly, as item 7 asks. My scratch was `<S>/5129/`, deleted at close (`rm -rf`, exit 0, and `ls` confirms it is gone).
- **Slips, disclosed.**
  - One command was `cd <L> && shasum -a 256 -c SUMS-j6.txt`: a `cd` in a chain, against the brief. It was read-only and wrote nothing.
  - One helper script listed my own scratch objects with a `cd` inside a command substitution. It was read-only.
  - **I reproduced the two merge-trees on the stand-in** (item 3) with `GIT_OBJECT_DIRECTORY=<S>/5129/obj` and `<L>/sj/.git/objects` as an alternate. The new objects went to my scratch (31 files there; my tree `5e7e9c69d356` is not in the stand-in's store). But git freshens an existing object instead of writing a duplicate, so the mtime of **15 existing loose objects in `<L>/sj/.git/objects`** moved to 08:27:02. All 15 are part of the maker's own merge tree `81b84e709807`. No byte of any file changed: the objects are content-addressed. It is still a metadata write in the package, which the brief forbids, and I say so.
  - One read ran with an empty `GIT_OBJECT_DIRECTORY`; git refused ("not a git repository") and nothing was read or written.
- **Walls.** I opened no walled path. When I compared `<L>/mt13/t` with the throwaway commit, I skipped 43 walled names by path without opening them.

## The eight items

### (1) Pins, `bash -n`, SUMS, the filled copies: hold

- **Every pin equals its file** (`shasum -a 256`, read against the window's `:49–56`):
  - `PIN_BANNER` `bae4e56fed367b7f…` = `banner-j6.txt`;
  - `PIN_LOGENTRY` `cead0eca935d8cfc…` = `log-entry-landing-j6.txt`;
  - `PIN_MSG` `1f4dff051ef9fc9b…` = `land-msg-j6.txt` (73 lines, `__BASE_SHA__` once, `__BANNER_DOOR__` once, no other placeholder);
  - `PIN_README_DOORS` `022e1615211cf10a…` and `PIN_README_MAKERS` `f0045785ea6075df…` = the two READMEs;
  - `PIN_RESOLVER` `e6c8435a095968ee…` = `resolve_4956.py`;
  - `PIN_HANDOFF` `e09b151f7f7db6e0…` = `git show 651ea4037:packages/spine/triage/handoff.py` in `<L>/tw13`, and = `<L>/mt13/t/packages/spine/triage/handoff.py` now;
  - `PIN_RULINGS13` `475970897b525c61…` = main `89416c7b7`'s file and `<H>`'s.
- **The window**: `1d1083abd3319c53…`, 425 lines (`wc -l`). `bash -n` exit 0.
- **SUMS**: `shasum -a 256 -c SUMS-j6.txt` gives 27 of 27 `OK`. SUMS itself hashes `964541ac76f6fc4c…`.
- **The four filled copies**: `filled/land-msg-j6.standin-850569f16.txt`, `controls13/msg-89416c7b7.txt`, `msg-no105.txt` and `msg-ps106.txt`. Each one, with its base sentence and its banner-door path mapped back to the placeholders, hashes to `PIN_MSG` (`maps to pin: True`). `msg-one-word-off.txt` maps to `2ade98c8cb264252`, as its control intends.
- **The carry list**: the window's 42 heredoc rows are identical to `carry-fixed.txt`. All 42 recompute from `<H>` (sha256 and last line; `rows failing sha or last line: 0`). 30 are under `evidence/doors/…` and 12 under `evidence/makers/…`.

### (2) The texts against the bytes: four sentences are false (B1–B4); the rest hold

**The counts and the git facts.** In `<W>`, `git rev-list --count` gives: `a2eed0dfb..ef62f2a2f` 82, of which merges 0; `a2eed0dfb..dc0adf8ee` 28; `dc0adf8ee..ef62f2a2f` 54. `dc0adf8ee` is an ancestor of the tip, and the tip's parent is `07cbe0da2`.
- **The base the message states.** "Over dc0adf8ee J6 is 11 files, all modified, +2,472 −36" (message `:5`). `git diff --numstat --no-renames dc0adf8ee ef62f2a2f` gives 11 `M` files, +2472 −36. Every per-file figure in `:5` matches: 1120/0, 578/0, 324/5, 152/14, 114/8, 78/1, 41/4, 39/2, 16/0, 8/1, 2/1.
- **The carry**: 46 = 42 fixed + the banner door's report + `MAKER_R13` + 2 READMEs. That is 32 under doors (30 + banner + README) and 14 under makers (investigation + 12 maker reports + README); 44 reports. The throwaway commit `651ea4037` (`<L>/tw13`): `59 files changed, 8450 insertions(+), 36 deletions(-)`. Of those, `evidence/` is 46 files, +5922. Outside `evidence/`, `fix_plan.md` and `session/` it is 11 files, +2472 −36. `fix_plan.md` is +50 −0 and the log +6 −0. `ls-tree` gives 32 and 14.
- **The 11 branch-side files**: the window's `:313` asserts it, and the real-run capture prints "branch side over dc0adf8ee: 11 files: 5 at the tip's blob, 2 clean merges, 4 resolved".
- **The round-12 commit** (message `:13`): `git diff -U0 07cbe0da2 ef62f2a2f` changes the PS row, the two corrections and six comments (holds.py 1, the test 1, handoff.py 1, release.py 1, Holds.tsx 2). It appends the dated "Renumbered, J6 round 12" line, and the register is +24 −0.
- **Settings**: main `89416c7b7` has 103 rows, PS-1..PS-103, contiguous. AC-10 `dd03c699c` has PS-1..PS-105; its PS-104 is `SEND_UNKNOWN_SECONDS = 60` and its PS-105 is `RESENDS_ON_AMBIGUITY = 1`. STAGING-1 `fcffe8192`, MB-1 `db89321a7`, the appeals `9d049f2f6` and EM-1 `dc0adf8ee` each have 103 rows. So "only AC-10 adds numbers" holds at their tips.
- **The reflog quote**: `git reflog show --date=iso --abbrev=9 refs/remotes/origin/claude/j6-recut3-4956` gives, verbatim, "07cbe0da2 refs/remotes/origin/claude/j6-recut3-4956@{2026-10-14 03:19:42 +0530}: update by push", plus the 96c551829 row the makers README cites.

**The unit, in its own words, at `ef62f2a2f`.**
- **The witness class.** `NeverRenderedWebCardIsOwnedAndEnds` holds 17 of the module's 33 tests (8 + 4 + 4 + 17). Its docstring, with line breaks read as spaces, opens with the message's quoted sentence exactly. W-J6-1 is `test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT`.
- **release.py's quote** is in its module docstring at `:39–40`, wrapped across the line break: "**(J6, 2026-10-11 — the founder's ruling 246: the same act, for a web card whose page never confirmed the guidance.)**". `UNRENDERED_MINUTES = 2` is there, and `web_unrendered`'s ponytail comment ("spelled twice … if one changes, change the other") is the third "does not do" item.
- **handoff.py.** `:888` "#: Pass 1c (J6, 2026-10-11; the founder's ruling 246)…" says manual_required / no_compatible_predecessor / discovery_only, pass 5 pages "where a contact is configured", and "Nothing is sent.". `_UNRENDERED_ENGAGED` is at `:909`. `:905–906` reads "ponytail: `_discover` does not re-read this predicate under the card lock, pass 1b's ceiling".
- **escalation.py** `:122–126`: "ponytail: constants, not a read of 0127's settings row", then `HANDOFF_MINUTES_PER_CONTACT = 2` and `HANDOFF_ATTEMPTS_PER_RUNG = 3`.
- **holds.py** names `attempt_open`, `rendered_after_attempt`, `unrendered_web` and `unrendered_minutes`. `exchange/PROVISIONAL_SETTINGS.md` has the row `| PS-106 | \`UNRENDERED_MINUTES = 2\``, in a section headed 2026-10-11T09:47:48Z.
- **The appeals' comment** "whichever lands second keeps both" is verbatim at `9d049f2f6:packages/spine/triage/handoff.py:874`.
- **Web tests.** J6-H1 to J6-H13 are in `Holds.test.tsx`, 13 ids. The 389 is `runs/r12-web.txt`; the 376 is in the carried maker rounds 3 and 8.

**Line citations, by `sed -n` at `89416c7b7` unless named.**
- Every one of the window's 18 `CITES` opens as cited: ruling 246 at `RULINGS_2026-10-11.md:49`, 265 at `10-13:21`, 276 at `:51`, 13 at `09-12:262`, 126 at `09-30:37`, 189 at `:428`, 72 at `09-24:425`, 209 at `09-30:490`, 147 at `:174`, 267 at `10-13:27`, 259 at `:7`, 64 at `09-24:78`, 89 at `:989`, 123 at `09-30:15`, 235 at `10-11:5`, 241 at `:29`, and rules 36 and 38 at `STANDING_AUTHORITY.md:143` and `:158`.
- `10-13:27` opens "**267 — Item 48,". Class 7 reads "Provisional settings and migration numbers are the hand's, with the contiguity rule and a dated reason; ruled numbers stay his."
- `STATE-2026-10-11.md:1729` is "item 9, the register's numbering" with "J6 38". Main's copy is 427 lines (`git show 89416c7b7:… | wc -l`).
- `DOOR-J6-b-r4-5041.md:117` is "RULING 123: not engaged (measured)". `DOOR-J6-a-r9-5040.md:96` and `DOOR-J6-b-r9-5041.md:71` are "**None.**".
- `free-tree-window-j6.sh:185–196` is the settings guard, from its comment to its closing `PY`.

**The doors' accounts** (`grep -n -F` of each quoted span in its source):
- door 5042's round-4 verdict line and B1 heading are at `DOOR-J6-c-r4-5042.md:7` and `:116`;
- its round-5 verdict line and B1 heading are at `-c-r5-5042.md:7` and `:117`;
- "**Verdict: SAFE.** My round-5 B1 is cured." is at `-c-r6-5042.md:7`;
- "**Verdict: SAFE.**" is at `-a-r9-5040.md:7`, and "**Verdict: SAFE, nothing blocking.**" at `-c-r9-5042.md:7`;
- the investigator's and maker's titles are each at `:3` of their files.
- Every heading in the doors README's tables is verbatim (5040 r10 `:141`, `:146`; 5041 r10 `:107–110`; 5042 r10 `:53`). Each door, round and delta in the tables matches its report's own heading. All 31 fixed sha16 cells and last-line cells recompute (`mismatches []`).
- The account-name counts are right: 6 door files once each; maker rounds 2–10 once each and round 1 twice (11 in all); round 12, round 13 and the investigation 0. 287 files under `evidence/` at `89416c7b7` carry it (`git grep -l -F … 89416c7b7 -- evidence/ | wc -l`).
- Every maker report has "not pushed", "local only" or "Nothing pushed".

**The four false sentences** are B1 to B4 below. The rest of the message, banner, entry and READMEs held sentence by sentence against the bytes above.

### (3) The window as code: holds

- **The refusals, in order.**
  - Before `cd "$D"` (`:146`): the `H_DRY` switch (`:40`), 42 rows (`:106`), `EXPECT_BASE` 9-hex (`:111`), the message (`:113`), and `MAKER_R13`'s exact path and presence (`:116–117`).
  - Next, the banner-door input: its shape, presence, a last line of SAFE, and not a carried name (`:118–122`).
  - Then each fixed record's presence, sha256 and last line (`:123–127`), the five pins (`:130–134`), no placeholder left (`:135`), and the message mapped back to `PIN_MSG` with each fill exactly once (`:136–145`).
  - In the clone: `main` and `HEAD = EXPECT_BASE` (`:148–149`); the origin anchored, with its insteadOf and push URLs (`:151–166`); the remote's main (`:167`); a clean tree, no merge in progress and no open PR (`:168–170`); the tip and EM-1 present, with their refs (`:172–176`); ancestry (`:177–179`); `LASTMIG` 0132 (`:183–184`); the settings guard (`:188–196`); EM-1's headings, none of J6's 25, no `## 38` (`:197–217`); no J6 evidence directory (`:218`); the contract and ledger unmoved (`:220`); the rulings pin (`:222`); 18 cites (`:223–249`); and the log untouched (`:250`).
  - Every one of these runs before the first write (`:261`). Each is an `||`-refusal, a `!`-form, or a python `sys.exit` under `set -euo pipefail`. I found none that does not bind. The `LASTMIG` assignment would exit unlabelled under `pipefail` if `db/migrations` held no numbered file, which is still a refusal.
- **The settings guard.** It is a top-level `python3 -I - <<'PY'` whose `sys.exit("REFUSE: …")` exits 1, and `set -e` stops the script. It is not in a conditional or a pipeline, so the refusal binds. The regex `^\| PS-(\d+)(?![0-9])` counts the `| PS-28 / HOC01 |` forms. Its two controls print the window's own string and `exit=1`:
  - `controls13/n2-no-ac10-rows.txt` "…(highest 103, missing [104, 105], duplicate [], PS-106 absent)…";
  - `n3-ps106-taken.txt` "…(highest 106, missing [], duplicate [], PS-106 present)…".
  - `n1-main-89416c7b7.txt` refuses earlier, at `LASTMIG` ("0129, not the appeals' 0132").
- **The merge.** `:261` runs `git merge-tree --write-tree --name-only --no-messages --merge-base=$EM1 HEAD $TIP` with merge-style markers. rc must be 1, and the conflicted set must be the four files or the three without the register (`:262–265`). `:267` runs `read-tree -m -u HEAD $TREE`, which leaves no `MERGE_HEAD` (`:271`). The commit has one parent: `rev-list --parents -n1` gives 2 words in tw13.
- **I reproduced the merge-trees** on the stand-in, with objects in my scratch:
  - plain `main ef62f2a2f`: rc=1, **12** conflicted files (the map, the register, the settings, `console_api.py`, `holds.py`, `test_journey_1_member_reports.py`, `test_overlay_release.py`, `handoff.py`, `release.py`, `tools/stranger_sources.json`, `Holds.test.tsx`, `Holds.tsx`);
  - `--merge-base=dc0adf8ee`: rc=1, the **4** files. My tree differs from the maker's `81b84e709807` only because I named the side `main` and the window names it `HEAD`, and the label is written into the conflict markers.
- **The resolver** refuses on:
  - any conflict outside the four;
  - a diff3 base section or a stray marker;
  - a base that is not a byte-prefix of the tip;
  - a hunk that drops a HEAD line;
  - a tip side that is not the addition;
  - J6's or EM-1's headings not exactly once;
  - handoff.py not having exactly four hunks of the asserted texts, or 1c not before 1d;
  - a map with no hunk, a dropped non-count line, a lost migration row, or a tip row missing from the regenerated map.
  - The window then pins handoff.py at `:272`.
- **The carry**: `:334` requires 46 files with 32 under doors. The README fills (`:279–290`) replace `__BANNER_NAME__`, `__BANNER_SHA16__` and `__R13_SHA16__` exactly once each, and refuse on any leftover `__` outside `_COMMIT_TRAILER`.
- **The banner's wrap for my basename.** `grep -c DOOR-J6-banner-5129` gives 0 in the banner, the message, the entry, both READMEs and the window. I wrapped the banner with `__BANNER_DOOR__` = `evidence/doors/j6-2026-10-14/DOOR-J6-banner-5129.md`, using the window's `textwrap` call. That gives 49 lines, longest 78, `bad []`, and the fill on one line ("> door's report, `evidence/doors/j6-2026-10-14/DOOR-J6-banner-5129.md`, are"). It has no "@".
- **The read-back** (`:419–424`): removed lines must be 0, and the porcelain must equal the staged set plus the two ` M` edits. The real run printed "fix_plan: +50 -0   log: +6 -0" and "residue: 59 lines … as expected".

### (4) The runs: the captures are green and red where they should be; the texts' run claim rests on an uncarried report (B2)

- **The captures' last lines** (`grep` of `Ran`, `OK`, `FAILED`, `exit=`, `restored`):
  - `m13-governed` "Ran 91 tests in 614.866s" OK `exit=0`;
  - `m13-overlay` "Ran 33 tests in 1111.823s" OK;
  - `m13-appeals` "Ran 42 tests in 36.861s" OK;
  - `m13-tenancy` "Ran 11 tests in 17.301s" OK;
  - `m13-integrity` "Ran 6 tests in 36.167s" OK;
  - `m13-journey1` "Ran 1 test in 21.042s" OK;
  - `m13-npmci` "added 167 packages" `exit=0`;
  - `m13-web` "Test Files  12 passed (12)" / "Tests  395 passed (395)" `exit=0`;
  - `m13-archmap` "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" `exit=0`.
  - That is nine green.
- **The two sabotages.**
  - `sab13-1c` "FAIL:" on W-J6-1 (its full name is in item 2), "Ran 1 test in 16.830s", "FAILED (failures=1)", "restored True".
  - `sab13-1d` "FAIL: test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine", "FAILED (failures=1)", "restored True".
  - `sab_r13.py` restores the file byte for byte in a `finally` and compares it to the original. The file hashes `e09b151f…` now, so it hashed that after each.
  - `<L>/mt13/t` equals `651ea4037` on all 1884 non-walled tracked paths (blob ids recomputed; 0 differ, 0 missing).
- **The real-H dry run and the real run.** `r13-dry-realH.txt` and `r13-realrun.txt` both end `exit=0`, with "staged: 57 paths = 11 branch-side + 46 carried records". `harness/free-tree-window-j6.realrun.sh` differs from the pinned window in one line, `:157`, where the insteadOf refusal echoes instead.
- **What the texts claim about runs, and whether it is true and sufficient.**
  - The message's run bullets (`:62–66`) state the round-11 figures. They are true against `runs/m-*.txt` (03:41–04:14), which are runs of J6 at `07cbe0da2` merged. `:65` discloses that.
  - They are not sufficient. Doors 5040's and 5041's round 10 named the module runs on the composed file, and door 5041 named the two sabotages, as owed (`-b-r10-5041.md:92–95`, `-a-r10-5040.md:133`). Those runs now exist on the exact merged commit, and the texts state none of them.
  - Seven of the stated figures, and the web pair, exist among J6's records only in maker 4956's **round-11 report**, which is not carried. That is B2.
  - **The round-13 runs report should be stated and carried.** It passes every carry check the window makes: the guard gives raw `[]` and net `[]`, there is no 43-character receipt-shaped run, no digest-claim line and 0 account-name occurrences. Its sha256 is `0d2af7af2bab3159…`, 87 lines, last line "The package is ready for the fresh banner door.". Its own first line says "This file is not carried by the window as pinned", so a carried copy needs that line answered (A6).

### (5) The base shape: the guards would refuse a wrong turn

- **What the stand-in is.** `<L>/sj` main `850569f16` is built on `659efeedd` (HARDENER-1) with probe merges: AC-10 at a pre-`dd03c699c` commit (merge-base `77b93485c`), STAGING-1 `fcffe8192`, MB-1 `db89321a7` and the appeals `051965c62`. The rulings file at `475970897b525c61…` simulates RULINGS-1 (`e7cbf35a3`), and EM-1 is landed by its window. Its last migration is 0132. `89416c7b7`, the real RULINGS-1 commit, is not in it, and neither is R-1.
- **What it is not, and what that changes.** On J6's 11 paths it differs from the tips that will land:
  - in the register: AC-10's `dd03c699c` adds 22 lines over the probe's AC-10, and the appeals' `9d049f2f6` adds 85 over `051965c62`;
  - nowhere in `handoff.py` or the settings: `e7cbf35a3`'s `handoff.py` blob `43be25be3a6c` equals `9d049f2f6`'s, and the stand-in's settings blob `bdb87613bc85` equals `dd03c699c`'s.
  - The register rule is content-agnostic, the map is regenerated, and `PIN_HANDOFF` should hold if those tips land as they stand. If main's `handoff.py` at J6's turn differs, `:272` refuses, after the merge in the real clone, and the clone is discarded.
- **Wrong turns.**
  - Before AC-10: main is at 0129, so `LASTMIG` refuses (control n1). If 0132 were present without AC-10's rows, the settings guard refuses (n2).
  - Before the appeals: the last migration is 0131, so `LASTMIG` refuses.
  - Before EM-1: the EM-1 headings guard refuses.
  - After REG-1 (it re-keys to 0133): `LASTMIG` refuses.
  - After J6 itself: J6's headings, the evidence directory and `## 38` refuse.
  - R-1 (records only) moves no guard.

### (6) Rule 36, rule 38, ruling 241: rule 36 holds; rule 38 fails for the run figures (B2); ruling 241 holds

- **Rule 36.** Every ruling and rule the five texts cite (13, 36, 38, 64, 72, 89, 123, 126, 147, 189, 209, 235, 241, 246, 259, 265, 267, 276) is in the window's 18 `CITES`, and each opens as cited on main `89416c7b7`. The 10-13 file is at `475970897b525c61…` there.
- **Rule 38.** The basis rests on carried reports: doors 5040 and 5041 rounds 9 and 10, and 5042. The run bullets rest on round 11's uncarried report (B2).
- **Ruling 241.** The one span of his words in the three texts is the Landing-Basis's operative clause, "Yes, once it is older than the provisional clock" (`RULINGS_2026-10-11.md:49`). The banner and the entry quote none of his words. "The machine never asserts the contact." (message `:15`, banner) is unquoted and is the unit's own docstring sentence (`release.py:45`).

### (7) The guard: holds

- **The five texts**, using `<H>`'s `packages/spine/pii.py`, which equals main's (`git diff --stat 89416c7b7 -- pii.py check_landing.py test_fictional_register.py` empty):
  - the message (filled): raw `['email']`, net `[]` once the trailer's attribution address is set aside. The second "@" is the reflog's `@{`.
  - the banner (wrapped with my fill), the entry and both READMEs: raw `[]`.
- **The carried files**: all 42 fixed rows and the round-13 report give raw `[]` and net `[]`.
- **The SSH spelling**: the GitHub SSH remote's user-at-host spelling occurs 0 times in the five texts and 0 in the 43 carried files. For comparison, round 11's report gives net `['email']` and holds it once, so the window would refuse it.

### (8) The trailers: hold

- **`check_landing.py`**: `PYTHONDONTWRITEBYTECODE=1 python3 -P <H>/evals/check_landing.py --message <S>/5129/msg-filled.txt` gives exit `0` and prints "founder 2026-10-11 · ruling 246 (exchange/RULINGS_2026-10-11.md:49 — …". My copy has `89416c7b7` and my basename as the fills, and holds 0 `__`.
- **`git interpret-trailers --parse`** gives `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The last blank line is 70 of 73.

## BLOCKING

**B1. The texts attribute "RULING 123: not engaged (measured)" (and "not engaged") to every report of door 5041 from round 4 on, but its round 10, now carried, does not contain those words.** The sentences:
- message `:25`: "door 5041's reports read "RULING 123: not engaged (measured)" from its round 4 on (DOOR-J6-b-r4-5041.md:117)";
- doors README `:12`: "Door 5041 answered the ruling-123 question from its round 4 on, "RULING 123: not engaged (measured)" each time";
- banner: "the latter answering the ruling-123 question "not engaged" from its round four on".

The bytes: `grep -c -F 'RULING 123: not engaged (measured)'` gives 1, 2, 1, 1, 1, 1 for 5041's rounds 4 to 9 and **0 for `DOOR-J6-b-r10-5041.md`**. `grep -c -i 'not engaged'` gives 0 there. Its ruling-123 answer is "**123: nothing re-bound.**" (`:55`). That is a quotation attributed to a door that did not write it (§4.8; §4.7(3)), and it entered at round 13, when round 10 joined the carry. **Cure** (one option): bound the range ("from its round 4 to its round 9"), and give round 10's answer in its own words, "**123: nothing re-bound.**", or name no words for it.

**B2. The makers README says the texts rest on none of round 11's words, but the message's run bullets rest on figures that only round 11's uncarried report holds.** The sentence (makers README `:38`): "**Not carried:** maker 4956's round-11 report, on this landing package's first cut; the texts rest on none of its words." The message quotes "Ran 42 tests in 34.590s", "Ran 1 test in 21.500s", "Ran 34 tests in 4.304s", "Ran 10 tests in 0.399s", "Ran 13 tests in 11.798s", "Ran 11 tests in 17.214s", "Ran 6 tests in 36.169s" and "Test Files  12 passed (12)" / "Tests  395 passed (395)" (`:63–64`), and "twelve files conflict" (`:7`). I grepped each across every J6 record in `<J>`:
- each decimal figure, and "twelve" in the plain-merge sense, occurs only in `M-J6-4956-round11-report.md` (`:18` for "conflicts in 12 files");
- the web pair occurs there and in the uncarried runs report;
- of the round-11 figures, only "609.249" and "1109.313" are also in a carried record (`DOOR-J6-a-r10-5040.md:130`).

The figures are true: they match the round-11 captures, and I measured the twelve myself (item 3). But the landing rests on a report it does not carry (rule 38, `STANDING_AUTHORITY.md:158`), and a pinned, carried README states the opposite. That is the class records door 5127 refused on AC-10 (`floors/DOOR-AC10-records-5127.md:325`). **Cure** (the hand's choice): state the round-13 runs and the two sabotages from `M-J6-4956-round13-runs-report.md` and carry it as a fixed row, which it qualifies for (item 4). Drop the round-11 figures, or keep them only where a carried record holds them. Drop "twelve" or cite a carried source for it, then make makers README `:38` true. Round 11's report cannot be carried as saved: the guard gives net `['email']`.

**B3. The doors README's banner-door row says the banner door read "the landing package, as maker 4956's round 11 left it"; the package it reads is round 13's.** That is doors README `:50`, the column "the unit's round". This round reads the round-13 cut: window `1d1083abd3319c53…`, `PIN_MSG` `1f4dff051ef9fc9b…`, and README pins that equal the round-13 report's §8 table (`M-J6-4956-round13-report.md:126–131`). Round 11's package is the different bytes kept in `<L>/round11/`. The cell is unchanged from round 11 (`round11/README-doors-j6.md:47`, `r12/README-doors-j6.md:47`). It is a carried, pinned README stating a false fact about the read it describes (the 5127 class). **Cure**: "the landing package, as maker 4956's round 13 left it" (or whatever cut the signing door reads).

**B4. Doors README `:52` retells door 5042's round-4 refusal in the maker's words beside the heading it copies.** The sentence: "its round 4, on the task row's kicker, "**B1. The `handoff_unconfirmed` task kicker states a present fact that becomes false once the handoff is confirmed, and the task stays open.**"". The phrase "on the task row's kicker" states the refusal's object in words other than the door's. The door's verdict line says "the new task-row kicker" and its heading "task kicker". The hand's rule of 04:13 (`STATE-2026-10-11.md:1830`) says that beside a door's name and its report's path the only words about a refusal are its heading verbatim, with no count, scope or summary. Door 5120's round 3 refused AC-10's seventh cut on this class: its B2, `floors/DOOR-AC10-banner-r3-5120.md:136`, as its round 4 quotes it at `:8`. **Cure**: delete ", on the task row's kicker", so the sentence reads "its round 4, "**B1. …**", and its round 5, "**B1. …**"".

Under ruling 259 class 1 these are refusals confined to the landing texts, and every fact of the unit, the window and the carry checked. All four cures are text edits plus re-pins, then this door again (§4.8b).

## Advisory

- **A1. The basis's "doors 5040 and 5041 at ef62f2a2f, their rounds 9 and 10" is loose.**
  - Round 9 read `0b219cdfe..07cbe0da2` (their headings); only round 10 read `ef62f2a2f`'s last commit.
  - "at 07cbe0da2 in their round 9 and at ef62f2a2f in their round 10" would be exact. Not false as a cumulative reading.
- **A2. The entry says the two doors "read every round but round 7"; the message and the doors README say "every branch round".**
  - Rounds 11 and 13 made no branch commit. The entry's own parenthesis enumerates correctly.
- **A3. Door 5042's copied verdict lines carry "on one sentence" (message `:40–41`).**
  - The hand's rule names that phrase as its first example of a forbidden summary. Here it is inside the door's own verbatim verdict line.
  - Door 5120's round 4 left the same shape on the hand's word (its A1). Same standing here.
- **A4. The window has no early refusal for a banner-door input the banner already names.**
  - AC-10's round 14b added one. J6's check is the late `assert … FB not in t` at `:395`, after the merge, the carry and the staging in the real clone.
  - My basename occurs 0 times, so this input passes.
- **A5. `:385`'s `python3 -I -` imports the tree's `pii.py` without `-B`.**
  - The real run left `packages/spine/__pycache__/pii.cpython-314.pyc` (ignored) in `<L>/tw13`. `status --porcelain --ignored` gives `!! packages/spine/__pycache__/`. Expect the same in the landing clone.
  - It is harmless to the commit. `-B`, as at `:268`, `:270` and `:295`, would leave the clone as found.
- **A6. If the runs report is carried, its own first line says "This file is not carried by the window as pinned".**
  - The makers README should say how that line reads once it is carried, rather than leave the contradiction to a reader.
- **A7. "a line main's copy of that file predates" (message `:22`) has no run-time guard.**
  - It is true now: 427 lines at `89416c7b7`, and the cited line is 1729.
  - A records landing that carried `STATE-2026-10-11.md` before J6 would make it false. AC-10's practice was a hand check of main's copy before the window.
- **A8. The window's header comment, which is not carried, is stale in two places.**
  - `:3` lists R-1 among the landings before J6, but R-1 is held (`STATE-2026-10-11.md:1834`).
  - `:15` says every maker report the hand saved is carried, but round 11 and the runs report are saved and not carried. `:59–60` is right.

## Could not verify

- **The real window run and the gate** at J6's turn, on the real main, with the real `gh`; the `ls-remote` read at run time.
- **Whether AC-10 (now in its ninth cut), STAGING-1, MB-1, the appeals and EM-1 land as the tips the stand-in models.** If they do not, `PIN_HANDOFF` or the conflicted-set check refuses in the clone (item 5).
- **That the captures came from the commands their reports name.** I read captures; I ran no module.
- **That maker 4956 wrote the 54 commits.** git's author field is the account, not the agent.
- **Hold-close paraphrase inside the 43 carried files**, beyond the guard and the name counts. That is a disclosure door's reading.
- **CI, the records door and the merge.**
- **This report as the hand saves it.** I checked my text before handing it back: guard `[]`, no email-shaped string (its only "@" characters are in the reflog quote and in sentences about "@"), no account name, no home-directory path, no 43-character receipt-shaped run, no digest-claim line. It ends REFUSED, so the window's `:120` would refuse it as an input.

REFUSED
