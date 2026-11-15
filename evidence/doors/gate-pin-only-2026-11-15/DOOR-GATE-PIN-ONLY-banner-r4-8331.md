*Saved verbatim from the report of door 8331 on GATE-PIN-ONLY; nothing below this line is added or removed.*

#8331 — DOOR (banner, the signing door, fourth reading): GATE-PIN-ONLY at be6ed1ae2, PACKAGE on main 2378dbc18

Worker 8331, the signing door of stream L under root 6319 (Opus 5.5, high). In this session I was also workers 8319, 8325 and 8330. As 8330 I signed this same head on main e9eee22d2 (W/8330/FINAL.md). That report is a working read on a main that is gone: it signs nothing and is not saved in the record (REC holds no file naming 8330: `ls | grep -c 8330` → 0). This report stands alone and signs only the package below. I built none of this unit. Brief sha256 checked equal (`055039d7…124965c1e544`). Nothing pushed, no pull request, no `codex/*` ref. The engine's `check` and `dry` ran only against my own stand-in origin.

PACKAGE 75d0a33a6843ff80

- **Began:** 2026-11-15T04:51:59Z (W/8331/STARTED). `git ls-remote` at 04:52Z gave main `2378dbc18…` and `claude/gate-pin-only-recut-8318` at `be6ed1ae2ae1c113ac7e97e8414a23ca6906d210` (TIP, unmoved).
- **Closed:** 2026-11-15T05:05:12Z; main then `2378dbc18` (unmoved); TIP `be6ed1ae2` (unmoved).
- **The final maker's report:** `M-GATE-PIN-ONLY-basis-8329-report.md`, the `final_maker` path `exchange/session-2026-10-11-claude/M-GATE-PIN-ONLY-basis-8329-report.md` in E's manifest copy (byte-equal to TIP's manifest, `cmp`). What I checked of it:
  - its save is its header line, one empty line and W/8329/FINAL.md byte for byte (22,594 bytes, sha256 `65720e95d47c7a87`, the digest the new DRY-STAMP pins);
  - I read it whole, as a claim;
  - I checked again, with programs of my own, what it says of the rulings, of its one commit, of the saves and of the engine's output.

## Verdict in brief

- **One landing since the package I signed:** DB-APPLY-READINESS-RACE (#419). It moved none of this unit's code paths, the engine's code, `evals/check_landing.py`, `tools/session.py`, or either ruling file. It appended register entry 66, so the register is now a both-sides path.
- **The register merge row, re-derived:** main's file whole, then the unit's 15 lines whole, no line dropped. The unit's entry lands as 67, exactly as I said in my earlier reading I expected.
- **My own dry on 2378dbc18:** `PACKAGE 75d0a33a6843ff80`, all ten files byte-equal with root's package. Every changed span from the signed package is generated: the base, the entry number, the provisional list gaining "66 (DB-APPLY-READINESS-RACE #419)", the DRY-STAMP's base, package and digests.
- **The basis sentence:** its judgment against rulings 64 and 330 carries. The manifest and the two ruling files are blob-equal.
- **Runs:** the rows whose inputs #419 moved were re-run on the merged tree, each green on 3.12: three engine tests, `test_capability_ledger`, `test_fictional_register`, `test_session_tool`, `test_corpus` and `test_suite_integrity`.
- **No blocking finding.**

## BLOCKING

**None.**

## Advisory

- **A1. ADVISORY (carried, inputs unmoved): a records part's run stamp is unsigned, so a stamp rewritten by hand can bring any tree to a records gate, a workflow pin included.** This is main's ceiling (`tools/landing/__main__.py:61-62`), not the unit's.
  - Driven on 2026-11-14 (W/8319/runs/d1b-…, d2-…, case h3). TIP's gate delegates where main's gate ran the leg here.
  - Neither gate meets, for that part, a code landing's pre-gate checks (`checks.py:358-360`, the dry, a signing door on the pin). CI's check 1 admits a sealed path under the founder basis every records message declares (`evals/check_landing.py:621-628`, `tools/landing/__main__.py:94`).
  - In the engine's own flow no records part can stage a workflow file: `checks.py:403` refuses a dirty clone, and `gate.py:450-451` refuses a staged change the stamp does not hold.
  - A cure, if root wants one: the records gate refuses any staged path outside the part's destinations.
- **A2. LEDGER (carried): SM2, a records part admitting any workflow file, has no witness in the module; the behaviour is right.** `gate.py:459` calls `ci_defined_moves` the same way for every stamp kind (my drives h4 and h5). The witness would be a records-part twin of the L cases.
- **A3. LEDGER (carried): `tools/landing/CATALOGUE_MAP.md:289`, "(L1 to L19, one subTest each".** Six labels carry several subTests. The CI door's A1 counts 42 cases under 19 labels. Not false about behaviour. Cut cure: delete "one subTest each".
- **A4. LEDGER (carried): `tools/landing/gate.py:182`, "The only paths `pin_only` reads".** `pin_only` also reads `packages/spine/pyproject.toml` (`:332`), as `:186` and its docstring (`:303-309`) state. This is the CI door's A2. Cut cure: "reads" → "judges".
- **A5. LEDGER (carried): the banner's "5 carried door reports read it".** Three of the five read f5b781827, and 8319 read the re-cut on main 1afecee3e. The message's per-door headings say which. This is the engine's generated count, a class root ruled to the wording ledger on 2026-11-11, and the CI door's A3.
- **A6. ADVISORY (re-derived on 2378dbc18: 179 modules, `test_landing_engine` in shard 1 of 6, unchanged since #419 added no module): the engine's module deals to shard 1 of 6.** Shard 1's oracle step took 875 s on #417's run and 980 s and 674 s on main's two newest push runs, against 1,800 s a row (W/8325/ev/oracle-seconds-e9.txt).
- **A7. ADVISORY (carried, inputs unmoved): door 8227's A1 (the exposure class), A2 (the token form) and A3 (shapes that delegate only when main holds them) stand.** Also standing:
  - a pin inside a push-only workflow's install command delegates (my Z2b);
  - a reordering of pins inside one line delegates (Z3b). The register's "Ceilings" bullet names only a move between the command's lines, though the stated conditions admit the reorder. The CI door's A5 is the same point. LEDGER for its wording.
- **A8. ADVISORY (carried): a `.GitHub/` path cannot be driven by writing files on this laptop's case-folding file system.** The predicate-level O12a is the evidence.
- **A9. LEDGER (re-run): the screen's NEW rows** (item 7: manifest and range, file, line, length and class only). Under A58.1.
- **A10.** My first reading's invocation slip (interleaved classes) no longer bears on anything here, so it is dropped.
- **A11. ADVISORY: the old floor of ruling 27 and the cured refusal.** One records refusal of pull request 418 stands in this unit's history; its sole ground was the basis wording, which this commit replaces, and the review is kept on record (item 5).
  - Read over the landing that merges, the floor holds when the records door reads the new pull request without refusing; that is already the gate's condition.
  - Read over the unit's whole history, a fixed refusal could never be cleared, and the founder's A56.3 route of a fix would be empty.
  - Ruling 64's words do not say which reading applies. If root wants it settled, it is the founder's.
- **A12. ADVISORY: ruling 330's risk line.** The line asks for a checker's reading, enforced in the repository, of any change to CI's own files.
  - On main the required status checks are the oracle and the deterministic checker. The deterministic checker enforces the founder's dated basis for the sealed `ai-code-gates.yml`, main's only workflow with an install command.
  - The records door is not a required status check. So for an unsealed workflow file (none holds an install command today) the checker's reading is enforced by ruling, not by GitHub.
  - This holds for every change to a CI file, inside this unit's class or not. The unit does not move it, and the basis sentence does not claim it.
  - It belongs to root's CI-gate work under ruling 330.
- **A13. ADVISORY (main's engine): the banner and the log entry name the held CI review but not its verdict.** The engine gives a held door report's ending only where its last line is exactly `REFUSED`, and the records door ends `RECORDS REFUSED`. The commit message's not-carried reason and the landed manifest carry the verdict, so a reader of main finds the refusal. A wider test (a last line ending `REFUSED`) would put it in the banner too.
- **A14. ADVISORY: ruling 64's register condition names the three doors by report path; the unit's register entry does not.** The landing commit carries the door reports and README files under `evidence/doors/gate-pin-only-<date>/`. Main's recent engine entries (for example the one numbered 65) take the same form. The basis sentence claims only "with its revert path".
- **A15. LEDGER: my first reading (8319) rides the records lane as a door that read the re-cut and ended SAFE.** My second brief had said that report would not be saved. It is saved now with its own heading, "PACKAGE on main 1afecee3e", so a reader sees which main it read. True as carried.

## Could not verify

- CI on the new pull request: the records door's own reading of this package, Linux, and shard 1's time.
- The `<HOME>` counts the texts print (3 records, 8 substitutions). They are generated from the carried files and consistent with the earlier 40 less the 8318 report's 32, but I did not recount them.
- Whether GitHub's settings will change before this unit lands (A12): I read them once, read only, between 04:32Z and 04:34Z by my neighbouring time stamps.
- The real land.sh against GitHub, `gate.hold` on the host, and the merge.

## The short reading: main 2378dbc18

**What moved** (`git diff --stat e9eee22d2 2378dbc18`: 10 files, +617 −22; `W/8331/ev/moved.txt`). #419 moved `db/apply_harness.py`, `exchange/CHECKER_CHANGES.md`, `fix_plan.md`, `packages/spine/tests/test_migrations.py`, `session/HANDOFF_LOG.md`, `tools/landing/manifests/db-apply-readiness-race.toml` and 4 files under `evidence/`.
- **Among the unit's paths:** only the register. These are blob-equal at e9eee22d2 and 2378dbc18 (`git rev-parse <rev>:<path>`):
  - `tools/landing/gate.py` `917d38ba`, the engine's test module `47bb9eb3` and the catalogue map `ab212683`;
  - every `tools/landing/*.py` (the hash of their `ls-tree` lines, `2e5ebc46`);
  - `evals/check_landing.py` `0d0bb803` and `tools/session.py` `7a83b97c`;
  - `exchange/RULINGS_2026-09-24.md` `c53313fe`, `exchange/RULINGS_2026-11-10.md` `e35ec9b8` and `exchange/DIALOG_2026-11-10.md` `c6f2fcb3`.
- **The register** moved from `6ef87b8d` to `790e98a0`. TIP is unmoved, so TIP's blobs are those I read (`c23203…`, `5cab5f2f…`, `2942cb88…`, manifest `63d0e595…`).
- **The inputs of my rows that #419 moved:**
  - `tools/landing/` gained a manifest. Rows that walk it: the engine test `test_the_reversal_names_only_the_change_classes_the_unit_has` (`rglob` of `tools/landing`), and `test_session_tool` (`tools/`).
  - The tracked tree moved. Rows that walk it: `test_corpus`, `test_capability_ledger`, `test_fictional_register`, and the engine test `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone`.
  - `test_migrations.py` changed, so the set of test modules' bytes moved; `test_suite_integrity` walks them. No row of mine counts that module's tests, and the shard deal reads only module names, which are unchanged.
  - The register's text. Row that reads it: the engine test `test_the_engines_own_manifest_loads_and_enters_its_register_entry`, which matches main's register headings (module line 919).
- **No other row's input moved.** The drives, tries, sabotages and witnesses read `tools/landing/*.py`, the test module, `scripts/land.sh`, `evals/`, `.github/`, the pyproject, `tools/session.py` and `packages/spine/pii.py`; none is in the list. Each was run on main 1afecee3e or e9eee22d2 on 2026-11-14 or 2026-11-15, and is carried, inputs unmoved, by this name list and these blob ids.

**The merged tree and the register.**
- `git merge-tree --write-tree --name-only 2378dbc18 be6ed1ae2` exits 1, its one conflicted name being `exchange/CHECKER_CHANGES.md`: the both-sides path the manifest's `register-append` row resolves.
- My program (`W/8331/ev/register.txt`):
  - `TIP starts with B: True | unit tail bytes 5870 lines 15`;
  - `main 2378dbc18 starts with e9eee22d2's register: True | PR 419 appended bytes 3486 lines 17`. #419's part is its entry headed "66 (provisional; …) · 2026-11-15" and its landing note;
  - the row's result is main's file whole plus the unit's tail: `main prefix kept: True | tail kept whole: True | … lines 3906 + 15 = 3921`.
- **The engine prints the same:**
  - E/dry-console's resolution line reads "exchange/CHECKER_CHANGES.md: main's file whole, then the unit's 15 lines over `1afecee3e` whole, no line dropped; a generated landing note numbers the entry";
  - the CHECK reads "register entry 67 is next";
  - the message says "lands as entry 67", with the provisional list ending "65 (BANNER-COPIES-ENDINGS #409) and 66 (DB-APPLY-READINESS-RACE #419)".
- **Beside what I expected** in my earlier reading (its item 9: "register entry 67 is next", the same resolution line, "lands as entry 67", the list gaining 66 for DB-APPLY-READINESS-RACE, and the migration line unchanged because #419 adds no migration): every item holds.
- The other four unit paths are TIP's blobs in the merged tree. #419 touched none of them, and my worktree `wt-m4` is main 2378dbc18 with the four checked out from TIP and the register built by the row.

**My own dry** (`python3 -I W/8331/scripts/dry8331.py <S>`, my earlier program re-pointed at the new E and main; `W/8331/ev/dry.txt`):
- the stand-in hand is a byte copy of H's record folder (`2040 entries, diff -rq rc 0`);
- `CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at 2378dbc18; register entry 67 is next; nothing written`, equal to E's;
- `PACKAGE 75d0a33a6843ff80`;
- `files: mine 10 root's 10 same names True`, every file `EQUAL`, `DRY-STAMP.json` included, `DIFFERING 0`; porcelain 0.

**Against the package I signed** (`E/prev-fcf7cc62e231c0db/`; my word-level diff, `W/8331/ev/textdiff.txt`):
- the message changes only the base word (`e9eee22d2.` → `2378dbc18.`), the entry number (66 → 67, twice) and the provisional list ("… #405) and 65 (… #409)" → "… #405), 65 (… #409) and 66 (DB-APPLY-READINESS-RACE #419)");
- the log entry changes only the entry number;
- the banner changes only the entry number and the list, and gains one wrapped line;
- the four READMEs are byte-equal;
- DRY-STAMP changes only `base`, `package` and text digests. Its date (2026-11-15), `final_maker` (`65720e95…`) and `manifest` (`cc051f80…`) are unchanged.
- Every span is generated; every hand sentence, the basis sentence included, is byte-equal.
- **The sentences that speak of main, a base or a number,** re-read on 2378dbc18:
  - "This landing's base is main at 2378dbc18", "lands as entry 67", and the provisional list: true by the register;
  - "it adds no migration, so 0139 (RA-1 #417) stays main's last": true, since #419 touched no `db/migrations/` file;
  - "2 of the module's 176": the module is unmoved.
- The message is 13,256 bytes (`wc -c`), as root measured, and `git interpret-trailers --parse` prints exactly its three trailers.

**Ruling 241, A59, the counts.**
- The screen's sha256 begins `e71283…` and equals the brief's; the gpo6 pin file's sha256 equals the `--pin-sha256` given (`4a86edf4…`).
- The screens (`W/8331/ev/screen/`): each of the twelve runs (ten texts of E/out, the manifest copy and the range, against main 2378dbc18) exits 0, and each output's first line begins with the brief's pin line (founder files 45; `grep -c` of the prefix = 1 each). The `FAILING HITS` over the texts are: banner-wrapped 0, banner 2, land-msg 5, dry/land-msg 5, log-entry 3, DRY-STAMP 0, README-doors 2, README-makers 1, README-records-1-doors 1, README-records-1-makers 1. Every row is PRIOR, NEW 0. Over the manifest: `FAILING HITS: 6 | by class: {'NEW': 2, 'PRIOR': 4}`, as root read, with NEW rows `gate-pin-only.toml:7` and `:58`, each length 13, QUOTED T2. Over the range `be6ed1ae2 --frm 1afecee3e`: `FAILING HITS: 10 | by class: {'BRANCH-MESSAGE': 1, 'NEW': 1, 'PRIOR': 8}`, with NEW at `tools/landing/manifests/gate-pin-only.toml:58` (length 13), and BRANCH-MESSAGE in the unit's second commit message, which the squash does not land. LEDGER (A9).
- The counts carry. The range is the same two commits, and `git -c core.quotePath=false diff -U0 1afecee3e be6ed1ae2 | shasum` gives `a558d3b8f67bea55`, equal to the digest of the file I counted as 8330: `added lines 462 | beginning with a plus sign 0 | quoted header paths 0`, equal to root's.
- `person_terms.py` in range mode: `NEW 0, INHERITED 0, over 26 new object(s) of 1afecee3e..be6ed1ae2`. In `--file` mode over the eleven texts and the manifest copy: `NEW 0 in 11 file(s)`.

**Runs on the new merged tree** (`wt-m4`, 3.12, `SPINE_TEST_WORKER=8331`, one process per row). My runner checked `W/STREAMS/GATE-ACTIVE`, `W/STREAMS/HOLD-READERS-6319` and the oracle count before each row; both files were absent at each read and no wait was recorded (`W/8331/runs/waits.log`).

| row (3.12, on `wt-m4`) | result |
|---|---|
| the engine tests whose inputs #419 moved: `test_the_reversal_names_only_the_change_classes_the_unit_has`, `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone`, `test_the_engines_own_manifest_loads_and_enters_its_register_entry` | `Ran 3 tests in 77.597s` `OK` |
| `test_capability_ledger` | `Ran 3 tests in 4.678s` `OK` |
| `test_fictional_register` | `Ran 13 tests in 89.850s` `OK` |
| `test_session_tool` | `Ran 186 tests in 373.272s` `OK` |
| `test_corpus` | `Ran 53 tests in 307.782s` `OK` |
| `test_suite_integrity` | `Ran 6 tests in 286.938s` `OK` |

(`W/8331/runs/rows.log`, 04:53:35Z to 05:04:38Z.) The worktree's index holds the four unit files and the register as the merge row builds them (`git status --porcelain`: the register, the test module, the catalogue map and `gate.py` modified, the manifest added), so the `git ls-files` walkers see the merged tree.

No red. 3.14 was not re-run for these rows: they ran green on 3.14 on M2's merged tree in my second reading, and the brief's short reading asks for the rows whose inputs moved, on the CI interpreter first.

**The saves and the record** (`python3 -I W/8331/scripts/record8331.py`, re-pointed at the new manifest copy; `W/8331/ev/record.txt`):
- Every named save equals its header and its source (`BAD 0`); every row's sha256 and `last` agree.
- The CI review's body equals the served body exactly (shown in my earlier reading; the save is unmoved).
- The glob matches ten files, all named (`unnamed: []`).
- The manifest has no `[[decisions]]` row and states no opening line.
- My earlier reading's report is not saved (above).
- Every commit the new texts name is on origin: `1afecee3e`, `2378dbc18` and `f12f9f05b` on main; `be6ed1ae2` on the unit's branch; `f5b781827` on `claude/gate-pin-only-8203`.

**Anything #419 made false.** Where I looked:
- every changed word of the texts (above);
- the hand sentences that name main, a base or a number (above);
- the unit's landed sentences, which are blob-equal and speak of the engine, `.github/` and the pyproject (none moved);
- the register entry's own text, whose provisional heading stays as written while the generated note numbers it 67.

Nothing is false.

**The basis sentence and ruling 64.** My judgment (carried below, item 2) rests on TIP's manifest and on `exchange/RULINGS_2026-09-24.md`, `exchange/RULINGS_2026-11-10.md` and `exchange/DIALOG_2026-11-10.md`. The manifest is unmoved (TIP unmoved) and the three files are blob-equal at e9eee22d2 and 2378dbc18 (above), so it carries with that command. The register entry's revert line and "What the rule gives up" are TIP's bytes, unmoved. My ruling-64 sentence, restated for this package:

I set the old checks on these bytes beside the new ones: one check is weakened, by design and for one class only (the gate's local run of the spine-statespec leg, for a landing whose only change under `.github/` is a workflow file whose whole change `pin_only` admits as declared pins, now left to CI's six shard jobs under the unchanged poll); no other check is weakened, and none is bypassed.

## Carried from my reading on e9eee22d2 (inputs unmoved, as shown above)

These items were established on main e9eee22d2 (the e9eee22d2 drafts of items 6, 7 and 9 are superseded by the section above).

### Item 1. What moved

- `git log 730d0061c..be6ed1ae2` shows one commit, `be6ed1ae2`, single-parent on 730d0061c: "gate-pin-only: the basis states the ruling's own condition, what its door found and the ruling under which the local run is left to CI; the record names the later reports".
- `git diff --stat 730d0061c be6ed1ae2`: `tools/landing/manifests/gate-pin-only.toml | 12 ++++++++----`, one file. I read the diff whole. It changes:
  - `[unit].rulings`, from "64 278 286" to "64 278 286 330";
  - `[basis].statement` (line 29);
  - the `what` of the ruling-330 cite row;
  - `final_maker`, to the 8329 report;
  - one lane row added (`DOOR-GATE-PIN-ONLY-banner-8319.md`);
  - three `not_carried` rows added (the 8318 report, my r2 report, `DOOR-CI-418-libration-door.md`).
- The four other unit paths have the same blob at 730d0061c and at TIP (`git rev-parse <rev>:<path>`): `tools/landing/gate.py` `c23203…`, `packages/spine/tests/test_landing_engine.py` `5cab5f2f…`, `tools/landing/CATALOGUE_MAP.md` `2942cb88…`, `exchange/CHECKER_CHANGES.md` `fb1eae9b…`. Main is unmoved since my second reading (e9eee22d2).
- So every finding, table and row of W/8325/FINAL.md about the code carries with this command, inputs unmoved:
  - the re-cut's proof;
  - the 28 drives under TIP's gate and main's gate;
  - the 86 predicate-level tries;
  - the sabotages (MAIN red in D1 and D2; S14 in L17 and L18; S16 in exactly ten cells);
  - the witnesses and the tests of #387 and #402;
  - the walkers and moved-input engine tests re-run on e9eee22d2's merged tree, all `OK`;
  - the ruling-64 table.
- I ran no test module, as the brief orders. The merged tree's unit paths on e9eee22d2 are TIP's blobs: `git merge-tree --write-tree e9eee22d2 be6ed1ae2` exits 0, and the five paths are the only ones differing from main (my dry's resolution line is unchanged, item 6).

### Item 2. The basis sentence, against ruling 64, ruling 330 and what the doors found

The text under judgment is line 29 of the manifest, `[basis].statement`; item 4 shows the engine copies it unchanged into the trailer and the log entry. Its two semicolons split it into three parts, read in turn below.

**(a) First clause, against ruling 64's own text** (`exchange/RULINGS_2026-09-24.md:78`, through its "Amends or narrows" paragraph at :101-114, read on main e9eee22d2).
- **What the ruling sets.** I give its sense in my words, by the brief's walls. Ruling 27's reservation of checker landings to the founder lifts where four conditions hold:
  - (a) the floor of ruling 27 (`:102-104`): requirements on the oracle, the basis, refusals and the number of checkers who built nothing of it;
  - (b) one more door, of another vantage than the earlier two, whose brief asks it to list each check as it stood and as it stands and to judge weakening and bypass, answering in a single word (`:104-106`);
  - (c) a row in the checker register naming, among other things, the doors by their report paths and how to undo the change (`:106-109`);
  - (d) a later digest for the founder (`:109-110`).
- The ruling also narrows the earlier reservation of any change "weakening or replacing a safeguard" in the same way (:111-113). So a change that weakens a check is within its reach, and the ruling does not make "no check weakened" a condition. The sentence the CI door refused stated that as the condition; it was false of the ruling, and the CI door was right that something was wrong.
- **The new clause, word by word.**
  - "the hand may land a change to one of its own instruments": the ruling's subject. The unit changes `tools/landing/gate.py`, a gate under `tools/`, which the ruling names among instruments (:114).
  - The opening words of the second phrase defer (a) and the rest of (c) without stating them, so they claim nothing beyond the ruling.
  - "a door of a vantage different from the first two, charged to enumerate every check before and after and to say whether any weakens or gains a bypass, has given its one-word verdict": condition (b), in the ruling's sense.
  - "the change is entered in the register of checker changes with its revert path": part of (c). The unit's register entry ends with its revert.
  - "the founder sees it afterwards in his digest": (d).
  - Nothing in the clause goes beyond the ruling's words.
- **How the unit's record stands against the conditions:**
  - **(a) floor.** The green oracle is CI's on the exact head; #418's run passed ten of eleven checks, and the eleventh was the records door. The basis is declared and retrievable (the cites are on main). The checkers who built none of it are 8218, 8226, 8227 and me. The refusal: the CI records door refused pull request 418 on 82cca97c5, one ground, B1, the basis sentence. No checker has refused the code. This commit is the fix of that ground (the founder's answer A56.3: a refusal is fixed or appealed once). The refusal stays in the record: the save `DOOR-CI-418-libration-door.md`, named in the manifest and, with its verdict, in the message's not-carried reasons (item 5). Read over the landing that merges, the floor holds when the records door reads the new pull request without refusing, which the gate already requires. Read over the unit's whole history, no fixed refusal could ever meet it. The ruling's words do not settle which reading applies (A11).
  - **(b).** Door 8227 was charged with the bypass vantage and enumerated the checks. Its answer was "Ruling 64(b): YES — one check is weakened by design…; no other check is weakened, and none gains a bypass", ending `SAFE`. My readings 8319 and 8325 enumerated again on the re-cut and on e9eee22d2 and said the same.
  - **(c).** The register entry names the landing, its basis rulings and its revert path. It does not name the three doors by report path. The landing commit carries the doors' reports and README files at `evidence/doors/gate-pin-only-<date>/`, and main's recent engine entries (for example its entry 65) take the same form (A14).
  - **(d)** is ruling 13's digest; nothing to check here.

**(b) Third clause, against ruling 330's own text** (`exchange/RULINGS_2026-11-10.md:56` and the full text at `exchange/DIALOG_2026-11-10.md:314-392`, read whole on main).
- **The founder's pick** (`DIALOG_2026-11-10.md:318-320`, explanation `:324-353`): the pull request's CI becomes the gate of record; the laptop's long gate and the bridge go; a short pre-check stays on the laptop; a 3.14 leg is to come. The explanation names one danger (`:350-352`), that the CI files themselves become the spot where the gate could be undermined, and asks that any edit to them be read by a checker, with the repository enforcing that.
- **Does that pick reach this class? Yes.** What this unit gives up is the statespec leg of the oracle land.sh runs on the laptop, which is part of the long laptop gate the founder put aside for all landings. Keeping that leg for landings touching `.github/` was root's own addition (root's record of 2026-11-12, 11:19 IST, a lead only). For edits to CI files, the founder's remedy is a checker reading them, not a laptop run. So the sentence's third part says what the ruling says, no more.
- **The line the maker does not claim (the risk line), and what it means for the sentence.** The sentence does not say the risk line is met, and it need not: it names 330 only as the ruling under which the run goes to CI. Does the unit contradict the risk line? I measured whether a declared-pin landing still meets a checker's reading enforced in the repository:
  - main's only workflow holding a `pip install` command, `.github/workflows/ai-code-gates.yml`, is in `SEALED` with `packages/spine/pyproject.toml` (`tools/session.py:108-121`);
  - check 1 of `check_landing.py` (lines 621 to 628 of that file under `evals/`), run in CI by the job named for determinism, moves a sealed path only when each commit carries a dated founder basis;
  - main's branch protection requires that checker (`gh api …/branches/main/protection/required_status_checks` → `["success-condition (the oracle)","the deterministic checker"]`);
  - the engine's `check` refuses a sealed move without `[sealed_moves]` under a founder basis (`tools/landing/checks.py:358-360`);
  - the gate still requires the signing door's SAFE (`gate.py:493-501`).
  - So every declared pin main can hold today needs the founder's own dated word, which the repository checks, a stronger thing than a checker's reading. A future unsealed workflow with an install command would still be read by the signing door and the records door, but GitHub does not require the records door's check, so that reading rests on root's rules alone. The same holds at main for any edit to a CI file, inside this class or outside it, and this unit leaves it as it was (A12).
- **Conclusion:** the ruling reaches this class. It is not a blocking finding.

**(c) Second clause, against what the doors found.**
- **My finding** (W/8325/FINAL.md item 8, carried): the gate's local run of the spine-statespec leg, for a landing of any stamp kind whose only change under `.github/` is a workflow file whose whole change `pin_only` admits as declared pins, is left to CI's six shard jobs under the unchanged poll; no other check is weakened and none is bypassed.
- **The sentence** says the same, with one condition I left implicit, "and that moves none of the files that define what the shard jobs or the delegated oracle run". That condition is the code's: `ci_defined_moves` keeps every `DELEGATION_DEFINED` path a move (`gate.py:349-350`), and the comment above that tuple describes exactly those files (`:177-180`). So the sentence is exact, not wider.
- It drops "of any stamp kind" and "six". "For a landing" covers code runs, records parts and joint parts alike (one call decides for all, `gate.py:459`), so dropping them states nothing wider.
- It is exactly what 8227 and I found, no more and no less.

### Item 3. The refusal's ground, answered or not

- **The comparison.** I set this package's `Landing-Basis` trailer beside my own report, as the CI door did. The CI door's B1 set the ruling-64 condition "found no check weakened and none bypassed" beside my sentence that one check is weakened by design. That condition is gone. The trailer now says, in the same words my report's sentence uses, that the door found one check weakened by design for one class, and names the founder's choice under which it is admitted.
- **The register entry carried in the same commit** ("What the rule gives up") states the weakening.
- **The law list** names ruling 330 with its line (`exchange/RULINGS_2026-11-10.md:56`).
- **Would a reader with only the diff find a contradiction?** I looked for three kinds:
  - **The old contradiction.** It is gone: the trailer, my report, the register entry and the manifest agree.
  - **A ruling cited for more than its words.** The first clause claims only conditions (b), part of (c) and (d), and defers the rest. The third clause claims only that 330 is the ruling under which the run goes to CI; it does not claim the risk line.
  - **A finding stated more widely than the door stated it.** No (item 2(c)).
- **What only main can show.** A reader with the diff alone cannot open the rulings, as the CI door said of itself. Whether the clauses are true of the rulings' words is judged from main (rule 36: each ruling is cited by file and line on main), not from the diff. Everything the diff alone can show is consistent. I have now judged the rulings' words on main (item 2).

### Item 4. What the engine prints

- **The `Landing-Basis` line** of E/out/land-msg.txt holds the manifest statement whole (`statement in trailer: True`). It is followed by " · meeting ruling 13 (…:262) three ways…", the engine's generated tail, unchanged.
- **The log entry's "Its basis:" line** holds it whole too (`True`).
- **The law list** has a row "- ruling 330, the founder's choice that CI on the pull request is the gate, under which this unit leaves one local run to CI (exchange/RULINGS_2026-11-10.md:56);". The subject reads "(rulings 64 278 286 330)".
- **The message was 13,221 bytes on e9eee22d2; on 2378dbc18 it is 13,256** (`wc -c`; the provisional list gained one entry), against 65,535.
- **`git interpret-trailers --parse < E/out/land-msg.txt`** prints exactly three lines: `Landing-Basis: …`, `Claude-Session: …`, `Co-Authored-By: …`. So the last paragraph parses as trailers.

### Item 5. The record

By my own program (`python3 -I W/8330/scripts/record8330.py`, `W/8330/ev/record.txt`):
- **`DOOR-CI-418-libration-door.md`.** I fetched the review myself: `gh api repos/librationhq/platform/pulls/418/reviews`, one review by `libration-door[bot]`, `CHANGES_REQUESTED`, on `82cca97c5…`. The save's body equals the served body exactly (`raw body bytes 16644 | save body bytes 16644 | save body == raw True`; `gh --jq` adds one newline to what it prints, which I took off). Its header names the CI records door, and its last line is `RECORDS REFUSED`.
- **The other named saves** each equal their header line, one empty line and their source byte for byte:
  - `DOOR-GATE-PIN-ONLY-banner-8319.md` (W/8319/FINAL.md, 49,714 bytes, `02b39b08…` = its row);
  - `DOOR-GATE-PIN-ONLY-banner-r2-8325.md` (W/8325/FINAL.md, 41,321 bytes);
  - `M-GATE-PIN-ONLY-basis-8329-report.md` (W/8329/FINAL.md, 22,594 bytes);
  - the earlier seven, unchanged from my second reading (8203, 8216, 8218, 8226, 8227, 8197 and 8318), each equal to its source; each lane row's sha256 and `last` equal its file's.
  - `BAD 0`. A control planting one byte in a save gives a difference.
- **The glob.** `*-GATE-PIN-ONLY-*` matches ten files in REC, and all ten are named (`unnamed: []`). The CI review is named though outside the glob, as main's `gs1-em2.toml` names `DOOR-CI-367`.
- **The not-carried reasons:**
  - "read at this unit's base, the ruling-text screen classes at least one run in its bytes as new". I re-ran the installed screen with reference 1afecee3e over each held save: `M-GATE-PIN-ONLY-recut-8318-report.md` NEW 23, `DOOR-GATE-PIN-ONLY-banner-r2-8325.md` NEW 1, `DOOR-CI-418-libration-door.md` NEW 2 and `INV-GATE-PIN-ONLY-8197.md` NEW 7, so each reason is true. The lane's `DOOR-GATE-PIN-ONLY-banner-8319.md` gives NEW 0 (`FAILING HITS: 10`, all PRIOR), so it is placed in the lane. Each run exits 0 with the pin line (`W/8330/ev/screen/base/`).
  - The CI review's reason adds what it is and how it ends ("ends RECORDS REFUSED on one ground, the basis statement"), which its body bears out.
- **Placements against main's precedent:**
  - a refused CI review under `not_carried` with its verdict in the reason: `gs1-em2.toml:234` for `DOOR-CI-367` (the same form);
  - a door or maker report held under `not_carried` by the screen's verdict: `rulings-record-a56.toml:46`, `t3-trail-ledger.toml:164` and this unit's own 8197 row;
  - my first reading in the lane by the same test (NEW 0).
  - The precedent supports each placement.
- **Can a reader of main still find the refusal?**
  - Yes, from the landed manifest's row and its reason.
  - Yes, from the commit message, whose not-carried paragraph says the review ends RECORDS REFUSED on one ground, the basis statement.
  - The banner and the log entry name the file among those not carried but do not say how it ended. The engine gives a held door report's ending only where its last line is exactly `REFUSED`, and the records door's last line is `RECORDS REFUSED` (A13).
- **Commits the texts and the manifest name** (a `grep` of 7-to-40-hex words over E/out and the manifest, after a fetch of every origin head at 04:30Z): `1afecee3e`, `e9eee22d2` and `f12f9f05b` are on main; `be6ed1ae2` is on origin's `claude/gate-pin-only-recut-8318`; `f5b781827` is on `claude/gate-pin-only-8203`. No landed text names the PR-418 landing commit `82cca97c5` (`grep -c` 0); it appears only in the held review's save.

### Item 8. Ruling 64, in its own words, once more

`gate.py` and the engine's test module are blob-equal at TIP and at 730d0061c (item 1), so my ruling-64 table carries. That table is in W/8325/FINAL.md item 8; I restate its rows here:
- a landing that moves nothing under `.github/` (code, records or joint part): identical;
- any workflow change other than declared pins: identical, the leg here;
- a records part with a workflow change in the engine's flow: refused before or at the gate under both;
- a declared pin: the local statespec run is replaced by CI's six shard jobs on the exact head under the unchanged union poll.

I set the old checks on these bytes beside the new ones: one check is weakened, by design and for one class only (the gate's local run of the spine-statespec leg, for a landing whose only change under `.github/` is a workflow file whose whole change `pin_only` admits as declared pins, now left to CI's six shard jobs under the unchanged poll); no other check is weakened, and none is bypassed.

## Waits, slips, containers

- Waits: none. Both marker files were absent at each of my runner's reads, and the oracle count was 0 (`W/8331/runs/waits.log` is empty).
- Slips: my first draft gave two NEW rows in the ruling-241 screen of this file, in my own words; I re-worded those two lines, and the screen below reads NEW 0.
- Containers: none created (`docker ps -a` names holding 8331: 0). My folders stay: W/8331 and `<home>/Work/libration-worktrees/gpo-sign-8319/` (worktree `wt-m4`, the stand-in dry `dry5`).

## For root

- No blocking finding. The package is `PACKAGE 75d0a33a6843ff80` on main 2378dbc18; its ruling-64 sentence is in the short reading above.
- The register merge row is re-derived and holds; the unit's entry lands as 67.
- Ledger rows: A2, A3, A4, A5, A9, A15. Advisories: A1, A6, A7, A8, A11, A12, A13, A14. These are the same as in my earlier reading; none is new to #419.

## Screens of this file

Over this file as it stood before this section: the installed ruling-241 screen, `--textfile` against main 2378dbc18 with this package's pin, exit 0, NEW 0 (every row PRIOR). `person_terms.py --file`: NEW 0. Main's `carry.guard` and `carry.guard_name` (my clone) pass over it as `DOOR-GATE-PIN-ONLY-banner-r4-8331.md`.

SAFE
