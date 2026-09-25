# RECORDS DOOR 4578: records part 9 of 2026-09-26, pull request #258

Door 4578 is a records door. I made nothing in this landing and spawned no agents. The harness serves model `claude-opus-5-5[1m]`. The brief asked for xhigh effort; I did not read the effort back.

## The tip and the bytes

- **The pull request.** #258 is OPEN and MERGEABLE on branch `claude/land-records-9-2026-09-26`. Its tip is `873705b304f04cd2a378944af1aa4209ec6925f0`: one commit, whose parent and merge-base are `3978695a7583fc5cf4118c0bad045e05fc4ea26a` = `origin/main`. I checked this after `git fetch` at 2026-09-25T21:51:50Z. Main and the branch had not moved when I finished.
- **The worktree.** I worked in a throwaway detached worktree at `…/door-4578-records-9`. `git status --porcelain` printed 0 lines after all my runs, and I then removed the worktree (`git worktree remove`, rc 0). My scratch files are under `<my session scratchpad>/4578/`.
- **The shape of the diff.** `git diff --name-status 3978695a HEAD` gives 23 paths, 9 `M` and 14 `A`. `--numstat` gives 3,461 added lines and 12 deleted, all 12 in `exchange/CAPABILITY_LEDGER.md`: in-place row corrections and the counts block. That ledger's law allows row changes; it forbids deleting a row, and no row is deleted.
- **Two names I do not write out.**
  - I never print the build machine's account name.
  - I never print the co-founder's first name (B2). The offering's directory, `evidence/investigations/for-<first name>-2026-09-25/`, is written **EVJ** below.

## Append-only

Command, per file: `n=$(git show 3978695a:<p> | wc -c)`, then `head -c $n <tip> | cmp -s - <main copy>`.

```
exchange/DOCKET-2026-09-26.md                 main=8320    tip=37597   appended=29277  cmp=0
exchange/digests/cost-ledger-2026-09-26.md    main=2073    tip=10650   appended=8577   cmp=0
exchange/TESTING_DOCTRINE.md                  main=24363   tip=26973   appended=2610   cmp=0
evidence/maps/journeys-2026-09-24.md          main=81825   tip=82664   appended=839    cmp=0
./A45_NOTICE_TEMPLATES.md                     main=34447   tip=34714   appended=267    cmp=0
exchange/THE_HANDOFF.md                       main=149068  tip=149650  appended=582    cmp=0
exchange/CAPABILITY_LEDGER_IDS.txt            main=2046    tip=2104    appended=58     cmp=0
session/HANDOFF_LOG.md                        main=116532  tip=116996  appended=464    cmp=0
```

- **The six extensions.** All six figures equal the message's. For every extended file main's bytes are a byte-prefix and nothing is deleted.
- **The three dated notes.** In the journeys map, `A45_NOTICE_TEMPLATES.md` and `THE_HANDOFF.md`, each note begins at main's last byte + 1 with `\n*Dated note, 2026-09-26 03:20 IST` or `\n*Correction, 2026-09-26 03:20 IST`.
- **The log line.** It is one entry at 03:20 IST. It follows the 03:04 IST entry and matches the author date `2026-09-26 03:20:59 +0530`.
- **The docket.** The landed D26 is byte-equal to the evidence branch's copy at `8182f01c` (03:20:07 IST), the commit before the cut's docket line.

## The message, sentence by sentence

| # | claim | measurement | holds? |
|---|---|---|---|
| 0 | Subject: docket and register, §8.9, night handoff and 09:00 digest, the offering, dated notes, ledger corrections and five gap rows | the 23 paths | holds |
| 1 | "cut from main 3978695a" | parent = merge-base = `3978695a` | holds |
| 2 | "Files extended under cmp …: 6", with the six byte figures | cmp table above | holds |
| 3 | "New files through copy-report.py: 14 — 3 … redacted and disclosed on the copy's first line (…: 1; …: 1; …: 1)" | 14 `A` paths. Night note, DOOR-4579 and transfer note each equal `header + redact(source)`, where the sources are the evidence worktree's two files, the hand's scratch copy of 4579 and the transfer folder | holds |
| 4 | "11 with none to redact and no disclosure line" | Nine of the 11 carry a first-line account-name disclosure of their own, and a tenth carries a first-line "does not appear" | **false (B3a)** |
| 5 | "The cut's guard scanned the added lines of the 20 staged files … found it in none" | true of its 20 (6 + 14). My count over all 23 files' 3,461 added lines: 0 case-sensitive, 0 in any case, 0 for the given-name part | holds (A9) |
| 6 | "exchange/THE_HANDOFF.md carries it from before, in main's bytes … the digest's fork 1" | main's copy: 7 occurrences, at lines 188, 1064, 1853, 1879, 2125, 2142 and 2453. The appended 582 bytes carry 0. Fork 1 is the account name | holds |
| 7 | "Doctrine §8.9 … admits the five essential-journey rehearsals to E\* (195 + 5 = 200) by §8.8's own line" | §8.8's line is verbatim ("admitted by their own dated append once all five are on main"). None of the five was already in E\* (0 hits in main's doctrine and in the inventory). **One of the five names does not exist, and three door attributions are wrong** | **false in part (B1)** |
| 8 | "a correction restores door 4533's clause "and the carve-out list" (B13)" | `evidence/doors/m2-capability-ledger-2026-09-25/DOOR-4533.md:318` has the quotation verbatim apart from the backticks on `OK`. The corrected sentence is `TESTING_DOCTRINE.md:108` | holds (A8) |
| 9 | "Door 4579's record … OpenSSL 3.0.13 on ubuntu 24.04 … its emulation residue named" | DOOR-4579: 19 mentions of `3.0.13`, `:23` and `:29` (24.04), `:150-151` (A2, emulation), last line `GREEN` | holds |
| 10 | "at his word: "make the final write-up I can send to <first name>"" | Carried in the record at D26:26 and at the transfer note, line 85, as the branch session's relay | holds as a quotation. It names a real person (B2) |
| 11 | "carried as redacted evidence copies under EVJ: its seven investigations, its door's three rounds, its hand runs, its cross-check …, and its transfer note holding the hand's dispositions verbatim" | 11 copies. 10 are byte-identical to the transfer folder's files, and the note equals header + redaction. DOOR-JP-8 holds three rounds: REFUSED at :194, REFUSED at :292, SAFE at :330 | holds as to content. The directory name is B2. Nine were redacted by the offering and one by this cut (A10) |
| 12 | "every number in them is the account's, measured at 96a6c051 (… b0a3bc54; … e04556f5)" | Each copy's first line says so. All three shas are commits | holds |
| 13 | the ledger step's printed line | A mechanical row diff with the module's own `parse()`. Changed: L-S2, L-S5, AC-6, G-A15-b, J-3, I-7. New: G-A14-d, R-S1.sms-help, G-A14-e, R-S1.overflow-delete, G-J3-f. Removed: none. State moves: G-A15-b RED→AMBER only. Plus the header correction | holds |
| 14 | "The counts after: rows: 211 · …" | Equal item by item to `python3 -m packages.spine.tests.test_capability_ledger`, and to the ledger's counts block. The unittest run gave `Ran 3 tests … OK` | holds |
| 15 | "Each correction is the cross-check's, verified by the hand on main before the cut (the docket's 01:1x IST line … names what was verified)" | All seven are the cross-check's (B3–B7, B14). D26:22 names five; it names neither B7's `send.py:952-958` nor B14's acknowledge route | not established for two (A6) |
| 16 | "each NEW row is RED with the account's copy as evidence" | the five rows: RED, mechanism `—`, evidence under EVJ | holds |
| 17 | "G-A15-b moves RED to AMBER on U11i's landing (#233, door 4525 SAFE) with door 4525's landed report as evidence" | #233 MERGED as `eb0ede4b`. DOOR-4525 ends `SAFE` | holds. The row's stated reason for AMBER is false (B5) |
| 18 | "Dated notes are appended, never edits: the journeys map (B1, C7), A45… (C7), THE_HANDOFF.md §0.4 (B10)" | cmp, and the notes' facts (see "The notes") | holds |
| 19 | "The night handoff note and the 09:00 digest are the founder's reading …" | a description | holds. Contents: B4, B6, advisories |
| 20 | "The log line is this part's only other change; no product, test or map file moves." | `evidence/maps/journeys-2026-09-24.md` gains 839 bytes | **false (B3b)**. The sidecar is unnamed (A9) |
| T | `Landing-Basis: unattended · rulings 89 99 100 110 · the review: records door 4578 · …` | `git interpret-trailers --parse` gives 3 trailers, and the checker is named | holds |
| L | the log line | its facts are the message's, and it rests on §8.9's five (B1) | holds. It omits DOOR-4579 (A9) |
| P | PR title and body | the title equals the subject. The body equals the message without its subject and trailers, plus the footer | holds |

## The ledger corrections against their sources

- **I-7, L-S2 and AC-6.** `evals/records/the-47-split-2026-08-28.json` reads `ran_at 2026-08-29T04:42:04Z`, `cases_run 59`, `passed 28`. `the-62-final.json` reads `2026-08-26T20:23:54Z`, 59 and 12. No record under `evals/records/` has a later `ran_at`. **Holds.**
- **J-3.** `send.py:952-958` is the comment on the per-person link "appended HERE, at the wire, OUTSIDE the signed bytes". The module asserts:
  - bound == shown at `test_journey_3_recipient_guided.py:264-266`;
  - wire words == bound at `:287-288`;
  - the link path == `/n/<her token>` at `:291-293`.

  The duplicated sentence is removed. **Holds.**
- **L-S5.** `test_console_dispatch.py:422`, in `class Dispatch` (`:87`), POSTs `/api/console/assignments/{assignment_id}/acknowledge` and asserts 200 and `assignee_acknowledged`. It **drives the acknowledge route**. **Holds.**
- **G-A15-b.**
  - #233's files are worker.py, holds.py, correction.py, migration 0125, MAKER-4523, DOOR-4525, three test modules and the log line.
  - DOOR-4525 records REFUSED ×3, then SAFE at its third re-check on `27eca118` (`:1118`).
  - `packages.spine.notify.correction::correction_holds` imports and is callable.
  - Both witnesses exist: `test_terminal_organ.py:876` in `TheTerminalHolds` (`:100`), and `test_living_loop.py:2646` in `LivingLoop`.
  - Both are U11i's. `git log -S` finds their first commits at `51fbac9d` and `897792fb`, both inside #233's range.
  - **Holds, except its AMBER sentence (B5)**, and see A7.
- **The header correction, both claims.**
  - The map and the inventory are on main at `exchange/investigations/capability-map-INV-4526.md` and `testing-inventory-INV-4507.md`, both added by `d107ad49` (part 7c).
  - All 18 listed trees are commits. `git merge-base --is-ancestor <tree> origin/main` returned rc=1 for **each of the 18**.
  - **Holds.**

## The five new RED rows

- **G-A14-d.**
  - `RULINGS_2026-09-02.md:20` is ruling 9, "ADD BOTH CATEGORIES": self-harm and sexual violence as tripwire categories.
  - `RULINGS_2026-09-03.md:41` is ruling 23: six person-danger classes in one tripwire release, with the stems drafted by the hand for his strike-and-amend.
  - A `git grep -i -E 'self.harm|sexual.violence|suicid|stalk|hazing'` over `packages` and `db/migrations` at the tip finds nothing.
  - I re-drove the tripwire at the tip. `wc_A_the_person_in_danger…json` gives 16 cases and 0 fire. `tripwire_hit('i want to die')` returns False, and a fire control returns True.
  - AC-14 is "the emergency floor without the model".
  - **Holds.**
- **R-S1.sms-help.** `RULINGS_2026-09-02.md:34` is ruling 19, "REPLY AND FILE A CARD". `api/app.py:668-669` returns `SmsInboundOut(reply=SMS_HELP_REPLY, disposition="help")` before intake, and nothing is filed on that path. **Holds.**
- **G-A14-e.** Ruling 14 (`RULINGS_2026-09-02.md:27`) loosens the leading anchor. `intake/tripwire.py:291-293` compiles `r"\b" + …` for `_EXACT` and for `_STEMS`. **Holds.**
- **R-S1.overflow-delete.**
  - `0116:50` grants SELECT, INSERT, UPDATE on schema spine.
  - `damper.py` carries `DELETE FROM spine.intake_overflow` at 977, 1012 and 1100, and `DELETE FROM intake_meta.content_keys` at 1037.
  - `BOOK_V_THE_GAP_LIST.md:1581` carries "WHOLLY LOST … Latent today … arms on the Gate-A `spine_app` swap", and `:945` is dated "DRIVEN 2026-09-01".
  - But `0116:60` (and `:77-78`) grant spine_app **DELETE on intake_meta**, and `test_access_matrix.py:411-418` asserts `DELETE: True` there ("DELETE is lawful HERE and only here").
  - The row's clauses are each literally true, and the capability owed is not contradicted. Its grouping of `:1037` with the loss is wrong, and the digest's fork 8 builds a false premise on it (B6).
- **G-J3-f.** `DOOR-4551.md:137-138` shows D1 (`approver_ref="dean-rivera"` for `operator.handle`, `console_api.py:1761`, which matches the tree) and D2 (no `require_operator`), each **GREEN**, not caught. INV-JP-2 §4, item 1 says "Whether any other test refuses D1: not established". Item 2 says nothing on other tests for D2 (A6). **Holds.**

## The offering's copies

- **Byte copies.** Against `~/Work/libration-campaign/for-<first name>-2026-09-25/transfer/`, read-only:
  - INV-JP-1 to INV-JP-7, DOOR-JP-8, HAND-RUNS and CROSSCHECK are **byte-identical** (10 of 10).
  - TRANSFER-NOTE equals copy-report.py's header plus the redaction of its 1 occurrence (`-Users-<user>` ×1).
  - README.md is not carried, and nothing claims it is.
- **The build machine's account name.** 0 occurrences in any copy, in any case.
- **The offering's own first-line counts** (INV-JP-1…7, DOOR-JP-8 and HAND-RUNS, stating 0, 2, 0, 2, 1, 0, 1, 2 and 0) are each ≤ the `~/` tokens in their file. That is consistent, not proven (see Could not verify).
- **Real persons.** The founder's given name and surname: 0. The co-founder's surname: 0. **The co-founder's first name: present (B2).**
- **Other checks.** Nothing is hold-close: the vault is named only as a wall or as a path. The data is fictional (`example.edu`, `555-01xx` shapes), and `non_fictional_pii` finds 0 hits.

## The notes

- **The journeys map.**
  - Lines 605, 623 and 687 carry the quoted words (markup aside).
  - G-J4-d's maker is 4559 (`DOOR-4564.md:3`; commit `d5bc8390`), with door 4564.
  - The ceiling "a half-open socket is not detected" is the G-J4-d row's own.
  - **Holds.**
- **A45_NOTICE_TEMPLATES.md.** Lines 15–16 read "The words are not yours yet, so nothing can send them". `0104` seats them as FOUNDER_RATIFIED and supersedes v0. **Holds.**
- **THE_HANDOFF.md.**
  - §0.4's exclusion 3 is at THE_HANDOFF:159-161, and `test_walk_join.py:18-24` repeats it.
  - `0084` is headed "Q-18 ratified" (card 9, 2026-08-09).
  - L-S5 is GREEN, and #245 is journey 2 with door 4552.
  - **Holds.**
- **The night handoff and the digest.** Their shas, PR numbers and counts were checked against `gh` and the tree. These hold:
  - #224–#245 as the twelve merged on 2026-09-25 IST;
  - every PR named closed is CLOSED;
  - #253 → `b0a3bc54`, #255 → `e04556f5`, #256 → `12c32372`, #257 → `3978695a`;
  - `bc351064` is on main;
  - `03422817`, `755d8797`, `f3051bc2`, `8bc3e5fb`, `a40ed397`, `c2ed568c`, `135e65bc`, `beadafd0`, `2b96f669` and `e163e359` are commits;
  - the makers of the shares are 4555, 4557, 4554 and 4556;
  - the ledger at `96a6c051` (204; 54/58/62/12/12/2/3/1);
  - 895 commits to `96a6c051`;
  - `app.py:1188-1189` against `0104:63`;
  - 468.6 s and 414.2 s (MAKER-4561:103-104);
  - 327, 1,073, 328 and 1,088 (DOOR-4562 A13);
  - the 2026-09-26 register at `14d88f7d`: 10 rows, 9 with harness figures summing to 3,873,292.

  Failures: B4, B6, and A1–A5.
- **Docket spot checks.**
  - D26:17's counts at `a7a938a2` hold (206; 54/58/64/12).
  - D26:22's citations hold (HANDOFF_LOG:1466 "EDIT if a cure followed"; console_api:338-345).
  - D26:29's dry-run arithmetic holds (211; 54/59/68, which becomes 54/60/67 after G-J4-d).
  - D26:21 fails (B4).

## The walls

- **Sealed set.** `SEALED` (12 entries, `tools/session.py:108`, parsed with `ast`) ∩ the 23 paths = ∅.
- **Walled paths.** No walled path is in the diff. In the added lines, `founder-lane`, `sealed-lane`, `ANSWERS`, `DOSSIER`, `sheets/` and `.env` appear only as wall statements or exclusion arguments. `Libration Docs` appears twice: a wall statement, and the contract's quoted rule.
- **Person-data.** `packages/spine/pii.py::non_fictional_pii` over the 3,461 added lines found **0** hits. The scanner reads email and phone shapes only; the first name is B2.
- **The worktree.** `git status --porcelain` was empty after my runs.
- **What I opened.** I opened no walled path and nothing in the vault. I read the transfer folder only for the byte comparison.

## BLOCKING

**B1. Doctrine §8.9, the E\* list that decides deletions under rulings 99 and 110, admits a test that does not exist and misattributes three doors. Its own sentence "the five names above are copied from the modules' own `class`/`def` lines at the landed tips, not chosen" is refuted.**
- **The journey 3 name.** It reads `test_journey_3_recipient_guided.py::Phones::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them`. At the tip, `Phones` (`:169`) is `class Phones(loop.FakeWire)`, and the test (`:207`) is in `class RecipientGuided(unittest.TestCase)` (`:186`). The ledger's J-3 row names it correctly. The prepared source `doctrine-8.9.md:6` carries the same wrong name, so the name was written by hand, not copied.
- **The doors.** §8.9 gives journey 1 "door 4549", journey 2 "door 4550" and journey 5 "door 4552". The landed reports say journey 1 → DOOR-4550 (`evidence/doors/m4-j1-2026-09-25/`, "rehearsal 1 of 5 … door 4550"), journey 2 → DOOR-4552 (`m4-j2`) and journey 5 → DOOR-4549 (`m4-j5`).
- **What holds.** The PR numbers (#241, #245, #243, #255, #238), journeys 3 and 4's doors, and 195 + 5 = 200.
- **Cure.** §8.9 is not on main, so correct it before landing. Generate the five `path::Class::def` names by a command over each module's AST (the `TestCase` class that encloses the `def`). Take each door from its landed report's title, and keep the command beside the list.

**B2. The landing puts the co-founder's first name, a real person's name, into the repository. It is on main 0 times today (walls excluded).**
- **Where it lands.** 15 occurrences on 14 added lines in 7 files:
  - `exchange/CAPABILITY_LEDGER.md:328-332` (the five evidence paths);
  - `exchange/DOCKET-2026-09-26.md:22`, `:26`;
  - `exchange/HANDOFF-2026-09-26-night.md:23`;
  - `exchange/digests/2026-09-26-0900.md:45`;
  - EVJ/`INV-JP-7.md:265`;
  - EVJ/`DOOR-JP-8.md:7` (×2);
  - EVJ/`TRANSFER-NOTE-2026-09-26.md:9`, `:48`, `:85`.

  It is also in the 11 new paths (EVJ itself) and 13 times in the commit message: the founder's quoted sentence once, and 12 paths.
- **What the brief asked.** It asked me to confirm "no personal name beyond the two roles".
- **The record says the opposite.**
  - The offering's own disclosure on DOOR-JP-8's first line says "the founder's and the co-founder's names are written as their roles", yet its line 7 keeps the name in a path.
  - The transfer note's line 9 says the same.
  - The digest's line 3 says "nothing here names a real person", and its line 45 names him.
- **Class and consequence.** The founder's name was treated as person-data inside the account name (door 4537 B4), and the offering treated both names as person-data. The deterministic checker cannot see names, so this passes CI. The branch is already on the remote (A12).
- **Cure.** This is the orchestrator's to dispatch.
  - Rename EVJ (for example `for-the-co-founder-2026-09-25`).
  - Redact the first name in every added line and every copy, and disclose it with its count on the copy's first line, as the offering did.
  - Render the founder's quoted sentence with the name as its role in brackets, marked as a redaction.
  - Let the ledger's evidence cells follow the path.
- **The founder's call.** Whether a first name alone lies outside the class is his to rule, as fork 1 asks for the handle. It is not a door's.

**B3. Two sentences of template prose in the message are false of the landing's bytes.** Both are outside the generator (`cut-records-9.sh:35`), which is the class of door 4562's B9.
- **(a) "11 with none to redact and no disclosure line".** Nine of those eleven carry a first-line account-name disclosure: INV-JP-1…7, DOOR-JP-8 and HAND-RUNS, the offering's own, e.g. INV-JP-2: "2 occurrence(s) of the build machine's account name … are written as `~` / `<user>` in this copy". CROSSCHECK carries a first-line "The build machine's account name does not appear". Only the digest carries none. The copies had nothing left to redact because the offering had already redacted them, and the sentence tells a reader the opposite.
- **(b) "no product, test or map file moves".** `evidence/maps/journeys-2026-09-24.md` gains 839 bytes, the dated note that the message announces two sentences earlier.
- **Cure.** Generate both from the bytes (for example, "N carry the offering's own first-line disclosure") or drop them. "Map" can be restated as "no product or test file moves; the journeys map gains one dated note".

**B4. A door's could-not-judge is recorded as a pass (THE_HANDOFF §3.17, ledger row E-5's class).**
- **What the record says.** The night note's §1, first bullet (line 8), says "The CI records door approved #255 after the merge (all eleven checks pass)". D26:21 says "all eleven checks pass on the fourth cut".
- **What the door said.** Its review on #255 (`libration-door`, APPROVED, 2026-09-25T19:33:33Z) marks:
  - check 6 **"NOT AVAILABLE"** ("none of check 6's five facts is judged");
  - check 7 **"NOT ESTABLISHED"**;
  - check 8's sealed-path clause **"COULD NOT JUDGE"**;
  - grounds 3, 4 and 6 **"NOT ESTABLISHED"**.

  Its closing reads: "Checks 6 and 7 are recorded as could-not-judge and must not be read as findings that the oracle was green or that the most capable model judged."
- **Cure.** Both sites are new in this landing. Carry the door's verdict in its own words (exit 0 → APPROVE; RECORDS SAFE; checks 6, 7 and part of 8 could not be judged): a dated docket line pointing back to D26:21, and the note corrected or given a dated line.

**B5. G-A15-b's reason for AMBER is false under the ledger's own definition.**
- **The row.** It says: "AMBER: its witnesses sit in HEDGED modules (test_worker_seams, test_terminal_organ, test_living_loop) under the OpenSSL could-not-verify".
- **The definition.** `HEDGED` (`test_capability_ledger.py:274-281`; the ledger header, lines 31-38) is the loop-ends test (one test of `test_living_loop`), `test_third_party_verifier`, `test_proof_verify`, `test_tsa_charter` and `test_worker_seams`.
- **The measurement.** The module's own `_hedge()` returns None for both of the row's witnesses. `test_terminal_organ` is not HEDGED, and `test_worker_seams` supplies no witness to the row.
- **Why it matters.** D26:40 schedules a checker unit (maker 4585) that drops the HEDGED entries and "moves the hedged rows' states". This row would be misread by that unit either way.
- **The substance may be true.** The organ test drives a local `openssl` test authority (`test_terminal_organ.py:65`, `:97-111`), but the row names the pinned term falsely.
- **Cure.** The row is not on main, so correct it in place. State the actual reason for AMBER from the bytes, or say the witnesses drive the local test authority's `openssl` path, which the HEDGED pin does not list.

**B6. The digest's fork 8 puts a false premise to the founder, and R-S1.overflow-delete carries the same grouping.**
- **What fork 8 says.** "spine_app is granted SELECT, INSERT, UPDATE and no DELETE (0116:50) while the damper deletes overflow rows (…) and content keys (:1037); test_access_matrix asserts DELETE false as law … either a grant of DELETE on those two tables to spine_app (widening the role against the law the matrix pins — yours) or a damper that never deletes".
- **What the bytes say.** `0116:60` (and `:77-78`) grant spine_app DELETE on every `intake_meta` table, and `test_access_matrix.py:411-418` pins `DELETE: True` there ("the window reset deletes expired keys by design"). The content-keys delete is lawful for the role, and the loss is the three `spine.intake_overflow` deletes alone.
- **Why it blocks.** Option 1 misstates both the grant and the law, and option 2, read over the content keys, would remove a designed window reset. This shapes a founder's decision on a Gate A security matter, so it changes what a reader would do.
- **Cure.** In both files, which are not on main: drop `:1037` from the loss, or state that it is granted by `0116:60`, and restate option 1 as a grant on `spine.intake_overflow` only.

## Advisory

- **A1. The digest's §0 (line 7) pairs journeys 5, 1, 3 and 2 with doors "(4552, 4549, 4551, 4550)".**
  - The landed reports give 4549, 4550, 4551 and 4552: three of the four are wrong, the same error as B1.
  - It sits in the founder's reading and changes no act, so it is advisory. Cure it with B1.
- **A2. The digest's §0 says "doors 4535 ×10 checks and 4536 ×9".**
  - The 2026-09-25 register holds 11 rows for 4535 (its first check on `d1deb55e` and re-checks 1–10) and 10 rows for 4536, all on M-2b + M-3b.
  - The same digest's §5 says "×11" and "×10". This is door 4562's B3 family.
- **A3. The register figures in the digest's §5 and the night note's §6.**
  - "117 rows, 49 distinct worker ids 4507–4570" is exactly the register at `12f722e0` (23:50:34 IST), except the id range, which ends at 4567 there.
  - "the rows carrying a leading token figure (102 of 117) sum to 20,474,106 context tokens … These are the harness's context counters" counts row 4559's "~173,800 tokens (its own count)", which is the agent's count. Its harness figure, 222,897, is in the same cell. Without it the figures are 101 rows and 20,300,306.
  - The note's "117 rows before midnight": at `fe688869` (23:55:49 IST) the register held 118.
- **A4. Stale and uncounted lines in the digest and the note.**
  - The digest's header promises that "the send line names what changed", and no send line exists.
  - §0 ("refused twice … the third cut (#250) is with the door's third round") and §5 ("refused part 8 twice") are the 23:50 draft's. §1 of the same file gives #249–#252 refused and #253 SAFE on round 6.
  - §2 ("the HEDGED pin … waits for journey 4 to land") and §7's "Doored and ready to land" and "Owed units" list work already landed (journey 4's cut, G-J4-d, the RLS probe, the doctrine append). §7's first bullet is current.
  - The night note's §1, second bullet (line 9): "refused five times — unredacted copies …, three factual errors, then three rounds on the message's own account of itself" enumerates four refusals against five. Rounds 2–5 (B5–B6, B7, B8, B9) were four rounds on the message's account. This is §3.3's class.
- **A5. The digest's §7 has one undefined figure and two loose time labels.**
  - "the hedge on fourteen rows lifts" has no definition. At `3978695a` and at the tip, 15 rows have every witness HEDGED (L-S1, L-S2, L-S3, L-S4, L-S6, L-S7, L-S8, AC-12, I-1, I-3, I-5, I-6, I-11, R-S8.egress, G-J4-d), and 23 have at least one.
  - "(the resume at 02:37 IST)" against D26:27's 02:38.
  - "main `3978695a` at 03:20 IST" against the merge at 21:49:42Z = 03:19:42 IST (D26:43 stamps 03:19).
- **A6. The message's "verified by the hand … (the docket's 01:1x IST line … names what was verified)" is not established for two corrections.**
  - D26:22 names neither J-3's `send.py:952-958` (B7) nor L-S5's acknowledge route (B14). The transfer note's dispositions defer both "at the cut". The substance of both holds (this door drove both).
  - The same dispositions promised two checks at the cut: B11 ("adds a RED row if none" for the safety-posture surface) and C3 ("a Gate A row … if none"). No new row and no line records either outcome.
  - G-J3-f cites INV-JP-2 §4 "items 1-2" for "not established"; only item 1 says so, and only of D1.
- **A7. G-A15-b's "door 4525 SAFE on the second cut".**
  - Door 4525 was SAFE at its fourth round, on `27eca118`, after three REFUSED (`DOOR-4525.md:374`, `:660`, `:877`, `:1118`). #233 is the landing's second cut, and main's `eb0ede4b` says "SAFE on 27eca118 after three refusals".
  - The report names the organ witness only as "…PENDING_PROOF_returns_THERE…" (`:217`). It names the living-loop witness by its earlier name, `test_a_REOPENED_card_RETURNS…` (`:213`, `:241`), which `897792fb` renamed.
  - Under the ledger's law ("a state changes only by a landing whose door cites the witness"), this door cites both here, as existing and as U11i's. It did not run them.
- **A8. The B13 correction's "fifteen GREEN rows rest on carve-out tests with no E\* witness" is the account's figure (INV-JP-4 §7(a), at `96a6c051`).**
  - The doctrine states it without attribution or tree.
  - Its label "Correction under §8.x" reads as unfilled. The sentence it corrects is §8.7's correction bullet, at line 108.
- **A9. What the message does not name.**
  - It never names `exchange/CAPABILITY_LEDGER_IDS.txt`, the 23rd path (+58 bytes, byte-prefix, written by `ledger-part9.py:48`).
  - The log line omits DOOR-4579.
  - The guard's 20 files exclude the ledger, the sidecar and the log line, which were written after it (`cut-records-9.sh:24-25`, `:43`). This door's scan of all 23 files found 0.
- **A10. The offering's own words, carried as copies (not editable; worth a docket line).**
  - The transfer note's line 9 enumerates eleven files as "ten files".
  - DOOR-JP-8's disclosure is incomplete as to the first name in its line 7 (part of B2).
  - The message's "redacted evidence copies": this cut redacted one; the offering had redacted nine.
- **A11. The ledger header correction sits unbulleted inside the list of eighteen trees.**
  - It is placed between the 4522 bullet and the August-records bullet, so CommonMark renders it as a lazy continuation of the 4522 bullet.
  - It carries a date and no time.
- **A12. Outside this diff, the branch `claude/land-records-9-2026-09-26` is already on the remote with B2's name in its paths and text.**
  - This is door 4562's A10 shape.
  - What a re-cut leaves on the remote is the orchestrator's and the founder's to weigh.

## Could not verify

- **The offering's stated redaction counts** (0, 2, 0, 2, 1, 0, 1, 2, 0). The originals are not available. Each count is ≤ the `~/` tokens present, which is consistent but not proof.
- **"fifteen GREEN rows rest on carve-out tests"** (A8). I did not re-derive E\* and carve-out membership for the 54 GREEN rows.
- **The CI records door's "eleven" checks on #255.** Its review as `gh` returns it begins mid-word at its ninth line, so checks 1–5 are not visible. B4 rests on the door's closing words and its grounds table, which are visible.
- **The hand-back figures.** These are the digest's §3 table (the makers' totals), the register's harness figures for rows 4563–4587, and the transfer note's claim that §2 is the hand's message "copied whole and unchanged" (the message is not in the repository).
- **"the five commits cherry-pick cleanly onto main"** (the night note's §2, third bullet (line 16); the digest's §3). Not run.
- **Door 4562's sixth round.** The brief says six rounds are on main. The landed `DOOR-4562.md` holds five, ending `REFUSED` at line 687. Round 6 (SAFE on #253) is carried only by D26:13 and the register's L7.
- **Runs I did not make.** I did not re-run door 4579's harness, nor G-A15-b's two witnesses. The brief named existence and origin, not a run.
- **The docket.** I did not check D26:12–43 line by line beyond the lines named in "The notes".

## Cost

- **Tokens.** About 346,000 by my session counter: it read 14,987,343 at the first read and about 14,654,000 at writing. That is the counter's reading, not a harness figure; the harness's figure governs.
- **Tool uses.** About 80, by my own tally.
- **Wall time.** 2026-09-25T21:51:50Z to about 22:20Z.
- **What I did not do.** No agents spawned; no push, merge, comment or pull-request action; I did not run the oracle, the gate or `check_landing`.
- **Runs I did make.** The ledger module (`-m`, and unittest 3/3 OK), `tripwire_hit` on fictional inputs, `pii.non_fictional_pii` over the added lines, and read-only `gh` and git queries.
- **Slips, disclosed.**
  - One read-only command began with `cd /dev/null` in a chain. It failed, and no directory changed.
  - `ugrep` refused one context search on complexity, and I redid it in Python.
  - zsh's `:e` modifier mangled one `$c:exchange/…` loop, which I redid as `${c}:…`.
  - My tool outputs, never this report, printed EVJ's real path. The name is masked here.

REFUSED
