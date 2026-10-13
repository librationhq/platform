*Saved verbatim by the orchestrating hand from door 5060's round-6 SubagentHandback message (DOOR-TERM1-a round 6: the ordinary door over TERM-1's round 6); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5060, round 6: the ordinary door over TERM-1's round 6, `a9e3f5363..ba3b9e7a7` on `claude/term1-correction-hold-5056` (sixteen commits; `git diff --shortstat` gives `13 files changed, 1030 insertions(+), 45 deletions(-)`). Report-only: nothing written in W or in any repository, no fetch, no push, no `gh`. Fictional seats only (RideBack's campus, seat `dean-rivera`). The harness refuses report files, so this message is the report.

**Verdict: REFUSED.** Every performer works as claimed and clears its own hold and only that one. The fourth shape is closed at the route. Every module, the vitest, archmap and the person-data guard are green. But the new re-issue act lets a seat answer a harm correction whose harmed people the record can read by re-issuing it to *other* people. Once that re-issue is confessed, the card closes with the original named people never reached, tasked or walked to (B1). I drove it: two named people, a re-issue naming one different person, and the card ends `resolved` with 0 tasks and 0 delivery rows for the two.

## Measured opening and close (times from `date`, IST)
- **Opening, 2026-10-13 07:19:54.**
  - W at `ba3b9e7a7cb7bdc0190b532ac3b0aebe44970cc2`, branch `claude/term1-correction-hold-5056`, porcelain 0 lines, `.pyc` 0, containers matching 5060: 0.
  - `web/node_modules` is present in W from the maker's runs. It is ignored and is not mine.
- **Export.** `git archive ba3b9e7a7` with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` (plus `*DOSSIER*`, `crucible/ANSWERS*`, `.env`), extracted to `<scratch>/5060/r6/tip`. All three walled directories were absent.
- **Delta.** `git log` lists sixteen commits, and `--numstat` equals the hand's list exactly:
  - correction.py 300/15, the witness 315/0, console_api.py 89/3, Holds.test.tsx 75/13;
  - restore_reach.py 65/0, CHECKER_CHANGES 61/0, Holds.tsx 45/4, SHEET-DRAFTS.md 23/0;
  - worker.py 22/0, AC-15 13/7, text_boundary 9/0, the map 8/2, ratify.py 5/1.
  - Nothing under `tools/`, `evals/`, `scripts/`, `.github/` or `db/migrations`, no `stranger_sources`, nothing walled (count 0).
- **Close, 07:45:07.**
  - W HEAD unchanged, porcelain 0, `.pyc` 0, containers 0 (no module of mine left one).
  - The export, the indexed copy, the variants, the archive and the export's `node_modules` are deleted. Captures and drivers remain in `<scratch>/5060/r6/{runs,drv}/`.
- **Read whole:**
  - the maker's round-6 report;
  - `exchange/RULINGS_2026-10-13.md` (259 classes 3 and 10, 265, 267);
  - founder batch item 42 and its addenda (`FOUNDER-BATCH-2026-10-11.md:291–294`, `:360–364`, `:380–384`);
  - for `exchange/SHEET-DRAFTS.md` in H, only its two headings (`:5`, `:15`).

## Item 1: each performer, driven end to end (`drv/door6_5060.py`, one fresh 5060 database on RideBack's apparatus)
**The last inch.** For each word I built a card holding that word and a second, different hold, plus a single-hold control card.
- `never_sent` and `no_last_inch` were set up on one confession of two people, one person each.
- `reach_unreadable` was a tied confession whose snapshot cannot be read (2 people named by its correction), beside a second, unconfessed correction.
- **Holds before:**
  - the never_sent card: `[never_sent 1 id, no_last_inch 1 id]`;
  - the no_last_inch card: the same two words;
  - the reach_unreadable card: `[awaiting_confession 1 id, reach_unreadable 2 id]`.
- **The act**, `POST /api/console/notices/{notice}/last-inch/{word}` with a reason, signed in as `dean-rivera`:
  - `200 {"hold":"never_sent","opened":1}`; then the holds read `[last_inch_open 1, no_last_inch 1]`;
  - the same act again: `409 "no person on this confession holds as 'never_sent': nothing was opened"`;
  - the escalations resolve (`200`), then the holds read `[no_last_inch 1]`.
- **Only that hold clears, every time:** no_last_inch left `[never_sent 1]`; reach_unreadable opened 2, both resolved, and left `[awaiting_confession 1]`.
- **The seals.**
  - `restore_reach.opened`: actor `system_job notify.restore_reach`; payload `{hold: "never_sent", requested_by: "dean-rivera", request_reason: "I will walk to them at the hall desk", reason: "endpoint_suppressed", high_need: false, member_ref, notice_id, task_id}`.
    - For no_last_inch, the payload reason is `unreached_timeout`.
    - For reach_unreadable, `high_need: true` on both seals.
  - `restore_reach.resolved`: actor `human dean-rivera`; payload `{resolved_by: "dean-rivera", resolved_reason: "told in person at the hall desk", opened_reason, high_need, member_ref, notice_id, task_id}`.
- **The organ:** `{"resolved": 3, "returned": 0}`.
  - All three single-hold cards ended `resolved`.
  - The three two-hold cards were held at `correction`, each by its remaining word (`no_last_inch`, `never_sent`, `awaiting_confession`), and stayed `active`.
- **Refusals,** quoted. After all of them, the holds were unchanged and 0 tasks existed.
  - No session, and a forged cookie, each give `401 "this seat has no witnessed session — an operator must sign in …"`.
  - An empty reason gives 422 `string_too_short`; a blank reason gives `422 "opening the last inch carries its reason — why this seat takes these people on"`.
  - No body gives 422 `missing`; a body naming an actor gives 422 `extra_forbidden`.
  - A word the route does not serve (`unreached`) or a made-up word (`everyone`) gives 422 `literal_error` on the path.
  - A word nobody holds gives `409 "no person on this confession holds as 'reach_unreadable'…"`.
  - The guidance notice, which is not a confession, gives `409 "… is not a harm correction's confession whose honest end is sealed …"`.
  - An unknown notice gives `404 "no such notice"`; another tenant's harm notice (its own tenant `…5062`) also gives `404 "no such notice"`.

**The re-issue.** Three shapes, each card also carrying a second, ordinary unconfessed correction.
- **Before:**
  - `sealed_unreadable`, a harmed field that is not a list: `[awaiting_confession 1, correction_unreadable 0 id]`;
  - `quarantined`, no `_actor`: `[awaiting_confession 1, correction_unreadable 0 None]`;
  - `no_notice`, the legacy shape: `[awaiting_confession 1, awaiting_confession 2]`.
- **The act** on the corrections route with `answers_…`: `200 {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}`.
- **After the fold,** the answered hold is gone and the re-issue holds `awaiting_confession` beside the second hold. After the re-issue's confession, only the second hold stands, and the organ held all three cards at `correction` on it.
- **The seals,** each actor `human dean-rivera`:
  - seq 44, `answers {correction_event_id, hold: "correction_unreadable"}`;
  - seq 48, `answers {quarantine_id, hold: "correction_unreadable"}`;
  - seq 53, `answers {correction_event_id, hold: "awaiting_confession"}`.

## Item 2: the fourth shape
- **Harmed people, no notice:** `422 … "a harm correction names the notice whose guidance harmed these people: corrects_notice_id is required when harmed_recipients is not empty"`, with 0 staged.
- **With a notice:** `200 {"staged":true,"harm_correction":true}`.
- **No harmed people and no notice,** and also `harmed_recipients: []`: `200 {"harm_correction":false}`, unchanged behaviour. 3 rows staged in all.
- **Callers.**
  - Production: the route is the only caller of `CorrectionIn`. `web/src` has no corrections form; a grep for `/corrections` outside tests prints nothing.
  - Tests: every module that posts to the route is green at the tip — living_loop, journeys 2, 3 and 5, reason_visible, text_boundary, AC-15 and the witness module (table below).
  - The maker ran neither living_loop nor journeys 2 and 5; I did.
  - Not broken, but one witness in `test_reason_visible` now passes for the wrong reason (A2).

## Item 3: the re-issue's answer rule
- **Which rows it may answer.** A sealed `correction.issued` on this card matching `UNCONFESSABLE` (a harmed field that is not an array, or no `corrects_notice_id`), or an unreconciled quarantined `correction.issued` row on this card. Only one of the two per re-issue, and only if no sealed or staged re-issue already answers it. The re-issue itself must name harmed people and a notice. The read keeps its own `UNCONFESSABLE` guard (`correction.py`'s `named` query), so even a sabotaged write could not release a confessable correction.
- **Refusals, all 409 and nothing staged** (0 after):
  - a confessable correction: `"… a correction with a confessable path is answered by its confession, never by a re-issue"`;
  - no harmed people: `"a re-issue must itself be a harm correction naming its notice …"`;
  - both ids: `"a re-issue answers ONE record …"`;
  - another card's record: refused with the confessable-path sentence;
  - an unknown quarantine row: `"… is not an unreconciled correction quarantined on this card"`.
- **Already answered:** a second re-issue while the first was staged gave `409 "record … is already answered by a re-issue on this card"`, and the same after it was sealed.
- **The bypass witness, by sabotage.** I replaced `"AND " + UNCONFESSABLE` in `_answers` with `"AND true"` in my export. `test_a_reissue_cannot_ANSWER_a_correction_whose_confession_CAN_run` gave `AssertionError: 200 != 409 : {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}` / `FAILED (failures=1)`. Restored with `cmp` OK, then `diff -rq` against a fresh extract: exit 0.
- **What the rule does not check:** who the re-issue names (B1).

## Item 4: modules (once each, one per call, `SPINE_TEST_WORKER=5060`, export on `PYTHONPATH`)

| module | result |
|---|---|
| test_terminal_organ | `Ran 28 tests in 27.124s` / `OK` |
| test_correction | `Ran 7 tests in 17.837s` / `OK` |
| test_confession | `Ran 53 tests in 26.036s` / `OK` |
| test_restore_reach | `Ran 16 tests in 18.656s` / `OK` |
| test_terminal_correction_hold | `Ran 11 tests in 71.152s` / `OK` |
| test_console | `Ran 54 tests in 19.397s` / `OK` |
| test_console_text_boundary | `Ran 8 tests in 23.597s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 89.791s` / `OK` (`48 named assertions: 27 measured, 21 not-applicable by citation`) |
| test_human_act_actor | `Ran 10 tests in 22.920s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 31.162s` / `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 33.613s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 45.957s` / `OK` |
| test_fictional_register (indexed copy: `git init` + `git add -A` of a fresh extract, 1758 files, equal to the tip's tracked files minus the walls) | `Ran 13 tests in 14.430s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 24.115s` / `OK` |
| test_living_loop (a corrections caller) | `Ran 20 tests in 54.952s` / `OK` |
| test_journey_2_operator_accepts (a caller) | `Ran 1 test in 27.844s` / `OK` |
| test_journey_5_verifier_establishes (a caller) | `Ran 1 test in 28.751s` / `OK` |
| test_reason_visible (a caller) | `Ran 22 tests in 47.242s` / `OK` |

- **Web:** `npm --prefix <export>/web ci` exit 0, then `npm --prefix <export>/web test`: `Test Files  11 passed (11)` / `Tests  383 passed (383)`.
- **Archmap:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Person-data guard** over the added lines of `a9e3f5363..ba3b9e7a7`: `added lines scanned: 1030 | lines with kinds: 0 | whole-text kinds: []`.

## Item 5: the record (`ba3b9e7a7`, and `141a2f65c`)
- **The note is append-only:** `+61 −0`, no `-` lines, one hunk `@@ -816,3 +816,64 @@` after the old file's last line (818 lines at `a9e3f5363`).
- **It cites rulings 64, 89, 235, 259, 265 and 267,** and says "The decision is the hand's, not the founder's".
- **Every red** of the maker's report is quoted.
- **The changed assertions, before and after, match the diff:**
  - the six re-pins (five `toHaveLength(1)` → `(0)`, counting the unreadable-word loop's two cases, plus the face case's mark assertions → `toHaveLength(0)`);
  - the five titles;
  - AC-15's stray-card `_post` → `issue_correction`;
  - the text-boundary fixture under the T-1 precedent.

  `git diff a74588899..ba3b9e7a7` shows no later deletion in `Holds.test.tsx`.
- **The revert line** names fourteen code commits, newest first, and matches `git log` with the records `141a2f65c` and `ba3b9e7a7` excluded.
- **The note carries no record of B1, A1 or A2** below.

## BLOCKING
**B1. The re-issue act lets a card close over people a harm correction names.** `_answers` (`correction.py:149ff`) checks what the answered record *is*: unconfessable, on this card, not yet answered. It never checks who the re-issue *names*. Once the re-issue is sealed, `correction_holds` releases the answered correction, and the re-issue's own confession is the only thing still holding the card.
- **For the legacy notice-less shape and for a quarantined row, the original's harmed list is readable** (on the sealed event, and in `staging_row->payload` respectively), yet the re-issue may name anyone.
- **Driven** (`3.coverage`): a legacy correction naming `[rt-1cf80937, rt-5623fc90]` with no notice, answered by a re-issue naming only `[rt-290f5863]`.
  - The re-issue's confession ended with `rt-290f5863` gateway-accepted, and the holds read `[]`.
  - The organ returned `resolved: 1`, and the chain reads `58 correction.issued`, `59 correction.issued`, `60 notice.resolved`, `61 card.proof_finalized`.
  - Restore-reach tasks plus delivery rows for the two originally named people: **0**.
- **The maker's own witness does the same in all three shapes,** re-issuing to a fresh random resident. My quarantined run did it with a readable two-person list.
- **Why this is the class TERM-1 exists to refuse.** Everywhere else in the machine, a named harmed person leaves the guard only by being reached or by a named human resolving their last inch, one person at a time. One re-issue drops any number of them, without naming them. That is a closing over a known harm, and it narrows what those people are promised (ruling 101's line), which ruling 265's delegation does not reach.
- **The cure is the hand's to dispatch:**
  - refuse (409) a re-issue whose `harmed_recipients` do not include every person the answered record readably names — the sealed list, or the quarantined `staging_row` list. Only the genuinely unreadable shape is left to the seat's list, named as such;
  - add a witness that goes red with a dropped person;
  - reconcile AC-15 (A1).

## Advisory
- **A1. AC-15's `no lost obligation` invariant counts every card closed through a re-issue as a lost obligation, even when the re-issue names the same people.**
  - I ran its terminal-seal query, copied verbatim from `test_ac15_worst_night.py`, after two re-issue closures (`4.ac15`). Same people `[a, b]`: flags the original at `card.proof_finalized` seq 9. A different person: flags it at seq 10. Both cards were `resolved`.
  - The confession is tied to the re-issue's id, never the original's. AC-15 drives no re-issue, so its green is silent on this.
  - The floor invariant and the new performer disagree. It needs a recorded reconciliation (a checker change, the AC15-1 family) together with B1's cure.
- **A2. `test_reason_visible`'s `test_a_correction_refuses_an_all_INVISIBLE_harmed_name` now passes for the wrong reason.** Its body carries no `corrects_notice_id`, so the new model validator returns 422 whether or not the member-ref rule refuses the invisible name.
  - With `_each_ref_is_a_member_ref`'s check disabled (`if False:`): on the tip, `Ran 1 test … OK`, a green under sabotage; on `a9e3f5363`'s `console_api.py`, the same sabotage gives `FAILED (failures=6)`, each `404 != 422`.
  - `test_console_text_boundary` still witnesses that rule for NUL and surrogate refs, because its fixture now names a notice, but no longer for invisible names.
  - The cure: give the body a notice and assert the member-ref sentence.
- **A3. A legacy notice-less harm correction on a card that never drafted a notice still has no performer.** That is AC-15's stray-card shape and the V1/V2 shapes; the re-issue must name a notice on the card.
  - `ratify.py`'s new clause says "where one exists", which is honest.
  - But `_terminal`'s round-6 paragraph says "An `active` card held by any of these words therefore HAS an exit", which overclaims for that shape.
  - The round-4 ceiling text at `worker.py:1535` still reads "(optional in `api/console_api.py::CorrectionIn`)" beside the round-6 paragraph that says the route now requires it.
- **A4. The panel offers the last-inch act for an untied `reach_unreadable`.** The filter is `LAST_INCH.has(reason) && notice_id`, but the route refuses that shape every time ("no person … holds"), which is the named ceiling. Gate the act on `correction_event_id` too. P3, a matter for door 5084 as well.
- **A5. `exchange/SHEET-DRAFTS.md` exists twice.** The branch creates it with its own header and section 3. The hand's untracked file at the same path holds sections 1 and 2 (02:19 IST). The landing must merge the two by hand, as the branch copy says. P3.
- **A6. The read-before-lock race is unchanged** and now also sits in `open_last_inch_for_hold`'s read and in `_answers`. The maker names it.

## Could not verify
- **A last-inch resolve on a `resolved_pending_proof` card** ("the last-inch act needs no reopen") was not driven, nor a re-issue on a pending card, which needs the reopen.
- **The console act's face and the new DRAFT words** are door 5084's. The vitest totals above are all I measured.
- **Real concurrency for A6** was not driven.
- **`test_full_loop_rehearsal`** names the route only in its docstring and was not run.
- **Doors 5061's and 5084's round-6 reports** were not seen.
- **Token cost** was not measured.

## Slips, disclosed
- **My driver bound `test_terminal_organ.TheTerminalHolds` as a module-level name,** so the loader also collected its 28 tests in my first driver run: `Ran 31 tests in 63.020s` / `OK`, 3 of mine plus 28 of the organ's. Later runs named my test explicitly.
- **Patches only inside my export,** each restored and checked against W with `cmp`, then `diff -rq` against a fresh extract (exit 0):
  - two sabotages of the member-ref rule — on the tip, and on `a9e3f5363`'s `console_api.py` swapped in;
  - one sabotage of `_answers`.
- **No `cd` in any chain, no `&`, no shell variable named `path`, no walled path opened, no other worker's container touched, fictional seats only.**

REFUSED
