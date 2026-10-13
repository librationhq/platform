*Saved verbatim by the orchestrating hand from door 5061's round-7 SubagentHandback message (DOOR-TERM1-b round 7 under §4.8b, the ruling-64(b) bypass door over TERM-1's round 8, `0909a80e2..f9948b286`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:33 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5061, round 7 under §4.8b: the ruling-64(b) bypass door over TERM-1's round 8, `0909a80e2..f9948b286` on `claude/term1-correction-hold-5056`. Report-only: in W and in every repository I edited, committed, pushed and fetched nothing, and ran no `gh`.

**Verdict: SAFE.**
- Ruling 273's word is built end to end; both reds re-drove red, and the `derived_reason=None` sabotage bites.
- The one checker change (AC-15's `no lost obligation`) admits exactly the closure the product makes lawful; its coverage clause turns a witness red when sabotaged.
- My round-6 refusal (B1) is cured at this tip: re-driven, the narrowing re-issue is refused 409 and the machine row releases nothing.
- No bound file moved. Every module named is green.

**State, measured (`date`, IST).**
- Opened 13:14:30 on 2026-10-13: W HEAD `f9948b2866a676647d6e1a78c77a634657c24de1`, porcelain 0, containers matching 5061: 0.
- `git log 0909a80e2..HEAD` lists the fourteen commits. Shortstat: `17 files changed, 552 insertions(+), 85 deletions(-)`.
- Closed 13:32:15: HEAD and porcelain unchanged, containers 0, exports deleted. Scripts and captures stay under `<scratchpad>/5061/r7/` (`runs/`, `scripts/`, `drv/test_d5061_r7.py`).

**Method.**
- `git archive` of `f9948b286` and `0909a80e2`, excluding the three walled paths plus `*DOSSIER*`, `crucible/ANSWERS*` and `.env`; the walls were confirmed absent.
- Before the module pass, `diff -rq` of my export against a fresh archive exited 0.
- Read whole: the maker's round-8 report and the round-8 register note.

## My round-6 B1 and A1 at this tip (cured in round 7: `c03182853`, `35bf86dae`, `9bf871d5a`)
My round-6 drive, re-run against this tip (`drv/test_d5061_r7.py`, `Ran 3 tests` / `OK`):
- **The narrowing re-issue is refused.** For the legacy notice-less shape and for the quarantined shape, both naming `rt-named-a` and `rt-named-b`, a re-issue naming only `rt-someone-else` now returns **409** "a re-issue answers the people the record names: 2 of them are not named". The hold stands and no new correction is sealed.
- **The lawful re-issue is admitted.** Naming the original's two people returns **200**.
- **A forged answer releases nothing.** A sealed machine row carrying `answers` and naming nobody leaves the original's hold in place (before and after: `[(…, 'awaiting_confession', 1)]`).
- **R1–R6 are unchanged from round 6.** Confessable: 409. Another card, sealed or quarantined: 409. Another tenant: 409. Non-harm re-issue: 409. Harm re-issue naming no notice: 422. A notice on another card: 404. The same row twice: 409.

## 1 — The act, end to end
- **Only one function moved, plus two docstrings.**
  - Function-level AST, round 7 → tip: in `restore_reach.py` only `open_task_on_request` changed; `open_restore_reach_tasks` and `derive_unreached` (the sweep) are identical.
  - In `correction.py`: `open_last_inch_for_hold` changed, the import line changed, and `_answers` is equal once docstrings are ignored.
  - `worker.py` is equal once docstrings are ignored.
- **The new word is written on both the row and the seal.**
  - `open_task_on_request` writes the literal `'opened_on_request'` into the row's reason, and puts `"reason": "opened_on_request"` and `"derived_reason"` on the seal.
  - `high_need` is computed as in round 6: TRUE for `reach_unreadable`, otherwise the signed snapshot.
- **The renamed witness is green.** `test_a_SEAT_opens_the_LAST_INCH_for_each_word_sealed_OPENED_ON_REQUEST_and_the_card_CLOSES` asserts, for each word:
  - 200 and `opened == 1`;
  - the row's reason `[("opened_on_request",)]`;
  - the seal `{reason, derived_reason, hold, requested_by} == {"opened_on_request", None, word, seat}`;
  - the Escalations reasons `["opened_on_request"]`;
  - then the task walked and every card `"resolved"`.
- **The maker's red-first, re-driven.** I put round 7's `correction.py` and `restore_reach.py` into the tip export and ran the two renamed witnesses: `FAILED (failures=5)`.
  - `409 != 200 : {"detail":"no ruled reason word is true for this person; the reason vocabulary waits on the founder"}` three times, once per word.
  - The cards stayed `active` (one more failure in the same test). That gives your "×4" as 3 + 1.
  - `Lists differ: [('endpoint_suppressed',)] != [('opened_on_request',)]`.
  - Restored, `cmp` equal.
- **The `derived_reason=None` sabotage bites.** `AssertionError: None != 'endpoint_suppressed'` (failures=1). Restored, `cmp` equal.

## 2 — Door 5060's advisories, as applied
- **A1:**
  - In `10ed43a9d` the leg moved into `harm_unconfessed_before` verbatim: the same SQL string and the same parameters, only `T1` passed in as `tenant`.
  - `eed11ee56` then changed it in two ways:
    - (1) a list that is not a list is now counted as a harm correction where it used to raise;
    - (2) a re-issue answers a correction when it is human-actored, names a non-empty list and a notice, carries `answers.correction_event_id`, covers the original's readable list, and has its own confession ended before the terminal seal.
  - Those are `_answered_by_a_seat`'s four clauses, plus the confession.
  - The re-issue witness and the machine-row witness call it (`test_terminal_correction_hold.py:986, 1009, 1147`).
  - **Sabotage, mine:** with AC-15's coverage clause removed, `test_a_MACHINE_row_carrying_answers_releases_NOTHING (shape='human_naming_other_people')` fails with `'…' not found in [] : AC15-1 lets a doctored answer confess the record`. Restored, `cmp` equal.
  - It is registered under entry 32. Whether this is lawful is door 5060's call. In bypass terms, it admits no more than what the product now permits.
- **A2:** the body names a notice. It asserts `"string_too_short" if value == "" else "a harmed-recipient ref is a member ref"`, adding one assertion and removing none.
- **A3:** both dated lines are present and true. The notice-less legacy shape on a card with no notice has no performer, because a re-issue must name a notice on the card. `corrects_notice_id` is optional only for a correction naming nobody.
- **A4: no gate, and the reasoning is sound.**
  - The row filter is `LAST_INCH word && notice_id && people > 0`. An untied `reach_unreadable` has 0 people and gets no row.
  - An untied confession's `never_sent` or `no_last_inch` people are counted, and the act reads the confession's own snapshot, not the correction id. A gate on `correction_event_id` would hide that lawful act.
- **A5:** the +10 lines in `SHEET-DRAFTS.md` sit under a dated heading, with the merge-by-hand note, and the round-7 file is a byte prefix of round 8's.
- **A6:** the race is named, with its guards and upgrade path, in `_answers` (per-card advisory lock) and in the act's round-8 paragraph (the partial unique index, the resolved-already check, a per-notice lock).

## 3 — The migration and its guards
- **The arms.** 0094 is the latest prior definition of `restore_reach_tasks_reason_check`.
  - 0094's arms are `['unreached_timeout', 'endpoint_suppressed', 'channel_failed']`; 0129 has the same three plus `'opened_on_request'`.
  - The non-comment lines are byte-identical except for the appended arm.
- **The header** says the number is provisional, the column comment covers the fourth word, and the constraint keeps its name.
- **`test_migrations`** has the `ALLOWED_WEAKENINGS["0129"] = ["DROP CONSTRAINT"]` block citing ruling 273 and the live probe, and the `KNOWN_WIDENINGS` entry `("0129", …reason, "0094", ("opened_on_request",))`. Its run: `Ran 10 tests` / `OK`.
- **The apply harness, run once** on container `spine-scratch-pg-5061` via `h.CONTAINER = …; h.main()`. Exit 0 with:
  - "• the fourth reason word (0129, ruling 273 2026-10-13): the task's reason allowlist admits `opened_on_request` on a real row and still refuses an unruled fifth by the constraint's own name";
  - "db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL".
  - The container was removed (count 0).

## 4 — The round-7 slip
**`test_console_lexicon` was NOT in my round-6 list, and I did not run it.** My round-6 list was: `test_terminal_correction_hold`, `test_console_route_guard`, `test_human_act_actor`, `test_correction`, `test_confession`, `test_restore_reach`, `test_console`, `test_suite_integrity`, `test_fictional_register`, `test_stranger`, and the web suite.
- The `??` arrived in round 7 (`a34952838`), after the round-6 tip I signed, and I doored no round-7 tip.
- Today it is green: `Ran 17 tests` / `OK`.
- In the same spirit, a disclosure: round 6's route rule left `test_reason_visible`'s invisible-name witness refused by the notice rule, so it was not measuring its claim. I did not catch that in round 6: the module was not in my list and I did not examine it. Door 5060's A2 caught it, and this round restores its teeth.

## 5 — The register's round-8 note
- **Append-only.** One hunk, `@@ -979,3 +979,99 @@`, under entry 32, and the round-7 file is a byte prefix of round 8's.
- **Door 5060's digest checks out.** `exchange/session-2026-10-11-claude/DOOR-TERM1-a-r6-5060.md` hashes to sha256/16 **`c8cca0c007986fbe`**, as the note says.
  - The file is there, **not** under `floors/` as your brief put it; the note's path is the right one.
  - The quoted verdict "REFUSED" is the file's last line, and the B1 sentence is verbatim at its line 132.
- **Every changed assertion is quoted.** Assertion multisets, round 7 → round 8:

| file | before → after | removed | added |
|---|---|---|---|
| `test_terminal_correction_hold.py` | 97 → 104 | 7 | 14 |
| `test_reason_visible.py` | 36 → 37 | 0 | 1 |
| `test_ac15_worst_night.py` | 86 → 86 (its SQL moved, quoted before → after) | — | — |
| `test_migrations.py` | 34 → 34 | — | — |
| `Escalations.test.tsx` | 79 → 85 | 0 | 6 |
| `Holds.test.tsx` | 129 → 129 | — | — |

- The seven removed assertions are exactly the round-7 re-pins the note quotes: 409, `UNRULED`, no task, no seal, the hold standing, cards `active`, `endpoint_suppressed`. No skip or expected-failure markers on either side.
- **The DRAFT sentence's word count is wrong.**
  - The lexicon's sentence (`'A named seat opened this person’s last inch and gave the ' + 'reason.'`) equals ruling 273's sentence except for the apostrophe: `’` versus the ruling's `'`, as the note says.
  - **It is 12 words, not 11** (`split()` gives 12 for both texts). The "Eleven words" in the note, in `SHEET-DRAFTS.md`, in the report and in your brief look like a count of the first of the two string pieces (11).

## 6 — Modules on the round-8 tip, each run once, one per call (`SPINE_TEST_WORKER=5061`)

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 15 tests in 66.222s` / `OK` |
| test_restore_reach | `Ran 16 tests in 17.417s` / `OK` |
| test_correction | `Ran 7 tests in 17.545s` / `OK` |
| test_confession | `Ran 53 tests in 23.795s` / `OK` |
| test_terminal_organ | `Ran 28 tests in 24.972s` / `OK` |
| test_console | `Ran 54 tests in 17.696s` / `OK` |
| test_console_lexicon | `Ran 17 tests in 0.452s` / `OK` |
| test_console_route_guard | `Ran 9 tests in 0.031s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 18.873s` / `OK` |
| test_reason_visible | `Ran 22 tests in 36.016s` / `OK` |
| test_migration_release | `Ran 18 tests in 37.142s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 20.952s` / `OK` (0 `.pyc` written) |
| test_suite_integrity | `Ran 6 tests in 39.229s` / `OK` |
| test_fictional_register (indexed copy: 1759 files = the tip's 1802 − 43 walled names) | `Ran 13 tests in 11.728s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 18.035s` / `OK` |

- `tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- **Person-data guard** over `git diff --unified=0 0909a80e2 f9948b286`: `added lines scanned: 552 | lines with kinds: 0 | kinds: {} | whole-text kinds: []`.
- **Ruling 123:** the round's changed files ∩ the 14 bound files = 0, the json is byte-identical to main, and `check_source` printed **PASS** (14 files, `reviewed_base ac26388c…`).

## BLOCKING

**None.**

## Advisory

- **A1. The DRAFT sentence is 12 words, not 11.** The miscount appears in the round-8 note, in `SHEET-DRAFTS.md`'s new section and in the maker's report. A dated line in each corrects it.
- **A2. DESIGN.md §11-A20's closing claim is now untrue.** It says "the `BUILD_AUTHORED` set is deleted, not emptied … there is no longer a sentence anywhere on the console that is not his", but `BUILD_AUTHORED` returns with `reason:opened_on_request`. The counts in the same row were moved; the claim was not. This is for door 5084.
- **A3. My round-6 advisories still stand.**
  - The opening seal stays the machine's actor, with the seat's name in the payload, which the census cannot see (round-6 A2).
  - AC-15's human-terminal step stages a shape the route refuses (round-6 A3).
  - The read-before-lock race, now named in both places (round-6 A5).
- **A4. One `None` for two different facts.** "No ruled reason is true" and "the derivation refused" both write `derived_reason: None`. The maker's own `ponytail:` says to split it if a reader needs the difference.

## Could not verify

- I did not run the web suite or `tsc`: they were not on this round's list. The Escalations face and the lexicon are from reading the diffs and from `test_console_lexicon`'s green.
- I did not run `test_schema_immutability` or `test_journey_3`.
- Lawfulness of the AC15-1 change is door 5060's call. I judged only that it admits exactly the product's lawful closure.
- My fictional-register run covers 1759 of the tip's 1802 files; the walled files are not in my copy.
- Token cost was not measured.

SAFE
