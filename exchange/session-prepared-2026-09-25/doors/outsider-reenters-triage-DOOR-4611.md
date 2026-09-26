# DOOR 4611: J-1.outsider. A reopened not-campus card with no dispatched audience re-enters triage, and the reporter's read says so (the maker was 4596; ruling 117)

*Written 2026-09-26 06:4x IST (`date` read 06:41:22 IST, 01:11:22 UTC). Door 4611, Opus 5.5. I spawned no agents. I made nothing, landed nothing, and touched neither main nor the branch. Every run used `SPINE_TEST_WORKER=4611`, so the container was `spine-intake-test-pg-4611`. I removed it at the end (`docker rm -f -v`, exit 0), and `docker ps -a --filter name=spine-intake-test-pg-4611` then counted 0. My throwaway worktree was `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4611`, detached at the tip. `git status --porcelain` counted 0 lines before and after the runs, and `git worktree remove` then exited 0. I sabotaged and drove only scratch copies of the tip (`git archive HEAD`) under `…/383a960a-…/scratchpad/4611/`, never a worktree. Those copies are deleted now. The outputs, the runner (`sabotage_4611.py`) and the two drive modules (`test_door4611_drive.py`, `test_door4611_gate.py`) are kept there. I read THE_HANDOFF §2, §3, §5 and §8 (including the §8.8 index) and TESTING_DOCTRINE §1–§3 and §8 before any command chain.*

## 1. The tip and the bytes

- `git ls-remote origin` gives `refs/heads/claude/outsider-reenters-triage-4596` = `437b09c679e2532cc5d839cdb3a51c7e88a9f2cf` and `refs/heads/main` = `df55890c781f5954432f26716b53dc9af962d1c4`. There is one commit on main: `437b09c6 outsider: a reopened not-campus card …`.
- `git diff --numstat df55890c HEAD` gives: `ARCHITECTURE_MAP.md` 5/2 · `api/app.py` 65/0 · `notify/correction.py` 3/1 · `test_journey_1_member_reports.py` 134/26 · `test_journey_2_operator_accepts.py` 4/2 · `test_verification.py` 86/12 · `worker.py` 126/23. That is seven files, and it matches the brief and the maker's §0.
- Lines and sha256 (first 16) at HEAD, measured with `wc -l` and `shasum -a 256`, all equal the maker's table: worker.py 2351 `913cc1f255990ef3` · app.py 1468 `ca3a839e0e9fac39` · correction.py 440 `ebde36de75245f6d` · journey 1 789 `71968b6c5312470c` · test_verification 1123 `dc8b653702bb5e50` · journey 2 831 `668cad28aeef339e` · ARCHITECTURE_MAP.md 1425 `1844cfc5b58faa3b`.
- The trailers are contiguous: `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df55890c`, then Co-Authored-By, then Claude-Session.

## 2. The condition and the performer, driven

**Checked against the statespec by reading.**

- `reopen_verdict_error` (`statespec/model.py`, the act after `reterminalize`) has the guard `base is REOPENED_FOR_CORRECTION and prior_terminal is CLOSED_NOT_CAMPUS and not live_notice(s)`, and the effect `base=TRIAGED, prior_terminal=None`. REFINEMENT maps it to `card.reterminalized`. `_REENTRY = _literal("reopen_verdict_error")` is that word.
- **Only a named human's reopen with a reason gets a card in:**
  - `reopen_for_correction` has one production caller, `console_reopen_for_correction`, which is `Depends(require_operator)`. It refuses a blank reason with a 422, and the store refuses one too.
  - `git grep 'reopen_for_correction('` over `packages/*.py` without tests returns that route and the definition, and nothing else.
- `git diff df55890c HEAD -- packages/spine/statespec/ db/` counts 0 files. So there is no new state, no new act, no new literal and no migration.

**Checked against Guard note G-4 (ARCHITECTURE.md:1458, "the decidable predicate is 'a dispatched audience-of-record exists'").**

- `_DISPATCHED` is `dispatching`, `notice_active`, `notice_resolved` and `expired`. Those are the states the model reaches only through `notice_dispatch_` (approved → dispatching → notice_active → resolved | expired).
- The SQL reads the notice's current state, so "not in a dispatched state now" means "never dispatched" only if no writer moves a notice out of those states. None does:
  - `lifecycle.py::_ACTS` moves `withdraw` and `reject` only from draft or pending_approval, `withdraw_approved` only from approved, and `resolve` and `expire` only from notice_active;
  - `reassess.py` has a CAS from `approved` only;
  - `send.py` only moves forward.
- **U11i's `_corrected` and this set cannot meet.** `_corrected` lists a card only when `correction_holds` finds a confession whose `notice.resolved` or `notice.expired` is sealed. Those ends come only from `notice_active`, so the card has a dispatched notice and `_verdict_errors` excludes it.

**Driven, on the terminal organ's own fixtures** (scratch `test_door4611_gate.py`, a subclass of `TheTerminalHolds`; two tests ran, 0 failures). There were four reopened `closed_not_campus` cards, and one GREEN beat with the pinned CA:
```
DOOR GREEN terminal: {'resolved': 0, 'returned': 1, 'held': [{'card_id': '38b0a0a9-…', 'layer': 'guard', 'detail': 'reopen_verdict_error'}]}
DOOR GREEN bare      ('triaged', None)
DOOR GREEN flying    ('reopened_for_correction', 'closed_not_campus')    # notice_active: dispatched, left alone
DOOR GREEN ended     ('reopened_for_correction', 'closed_not_campus')    # expired: dispatched, left alone
DOOR GREEN approved  ('reopened_for_correction', 'closed_not_campus')    # approved, not dispatched: selected, refused at the statespec's guard under the lock
DOOR GREEN returned payloads: [{'verdict_error': True, 'prior_terminal': 'closed_not_campus'}]
```
With a bystander's token flipped (a RED export) the result was:
```
DOOR RED terminal: {'resolved': 0, 'returned': 0, 'held': [{'card_id': '152413b9-…', 'layer': 'timestamp'}]}
DOOR RED card 152413b9-… ('reopened_for_correction', 'closed_not_campus') returned rows: 0
```
So the return rides the proof gate. It is held at the layer that failed, and no word is staged. The committed witnesses do not bite on that property; see Advisory item A1.

**The overlap's witness bites.** This is σ9, which the maker read but did not run. `_verdict_errors` was made to ignore dispatch (`AND n.state = ANY(%s) AND false`), and then `test_terminal_organ.TheTerminalHolds.test_the_RETURNS_to_the_CLOSED_BASES_and_the_OVERLAY_clause` went red (exit 1). The overlay-engaged `closed_not_campus` card, which carries a served confession, was sent back to triage:
```
AssertionError: {'res[18 chars]ed': 4, 'held': [{'card_id': '56f66364-…'[169 chars]r'}]} != {'res[18 chars]ed': 3, 'held': [{'card_id': '56f66364-…'[64 chars]e'}]}
-           {'card_id': 'cd9be767-…', 'detail': 'reopen_verdict_error', 'layer': 'guard'}],
-  'returned': 4}
+  'returned': 3}
```
On the tip that test is green inside the 122-test run (§7). Journey 1 stays green under σ9 (exit 0), as the maker said.

**The export stays GREEN in the published CLI.** Journey 1's ⑧ runs `verifier/verify_libration_export.py` in its own process after ⑥b. It asserts that the smoke card's verified chain carries, as an ordered subsequence, `claim.ratified, report.dispositioned, card.reopened, card.reterminalized, claim.reratified, route.resolved`. It also asserts `("card.reterminalized","system_job","worker.terminal")`. That test is green in my run (§7).

## 3. The ratification

- **The beat after the return routes nothing, and the fresh ratification routes one.** In journey 1, b6 is `ratified == {"routed": 0, "drafted": 0, "unclaimed": 1, "failures": []}`. After the fresh ratification, b7 is `{"routed": 1, "drafted": 1, "unclaimed": 0, "failures": []}`. The only `route.resolved` staged on the card is `[("utility.electric_power",)]`. That is green in my run.
- **A card routed on a disowned claim is refused.** This is σ6, re-driven: `r.seq > e.seq AND false`, so the sealed-after clause is dropped. Journey 1 then went red (exit 1) with `Tuples differ: ('routing_exception', 'handoff_confirmed') != ('triaged', 'handoff_confirmed')`. The card was routed on the disowned `condition.environmental`. test_verification's new test also went red (exit 1): "…read back for routing after the card's return to triage was sealed".
- **σ5, re-driven** (`NOT s.folded AND false`, which drops the unfolded-staging clause). test_verification's new test went red (exit 1): "…while the card's return to triage was staged and not yet folded". Journey 1 stayed green (exit 0). Both match the maker's §4.
- **σ2, re-driven** (only the window reverts to "any ratification"). Journey 1 stays green (exit 0), as the maker disclosed. `_route_ratified` skips a `None` claim silently (`if claims is None: continue`), so the failure is starvation once ten or more disowned cards fill the window. No witness catches it.
- **Every reader of ratifications**, found with `git grep` for `_ratified_claims|RATIFICATION_LITERALS|claim.ratified|claim.reratified` over the product code, the verifier and evals, without tests, plus the migrations' views:
  - `worker.py::_ratified_claims`, the `_route_ratified` window and the `unclaimed` count all ask `_LIVE_RATIFICATION`, so all three are covered.
  - `triage/ratify.py`'s choice of word and its `supersedes_seq` count every ratification, including the disowned one. That is correct: the fresh act seals `claim.reratified` pointing at the one it supersedes, and ⑧ shows it.
  - **`verification.py`'s attestation leaf read is not covered.** It takes the newest ratification from staging with no liveness check. By construction it is unreachable with a disowned claim. A returned card leaves `triaged` for `active` only through `_route_ratified`, which needs a live and therefore fresh ratification, and that fresh one is then the newest. `walk.py` routes only cards it has just understood. `manual_route` starts from `routing_exception`, which only `route_card` reaches. My search found no other producer. See Advisory item A4.
  - No DB view, console read or notify module reads claims. The migrations name the literals only in their literal tables (0002, 0123).
  - One note on the SQL: inside `_ratified_claims` the predicate's inner alias `e` shadows the outer `e`. So it asks "does the card carry any live ratification" and then returns the newest ratification. The two are equivalent, because a ratification newer than a live one is also live.

## 4. The read's trust boundary (my judgment)

**Driven** (scratch `test_door4611_drive.py`, which is journey 1 run whole with every GET under `/api/reports/` logged beside the card's base and whether a verdict-error return is staged; 1 test, OK):
```
DRIVE report#1 card=None                                -> 404 len=44 body={"detail":"Nothing to tell on this report."}   # an id that names no report
DRIVE report#2 card=('received', False)                 -> 404 len=44 …same bytes                                        # her first report (④)
DRIVE report#2 card=('active', False)                   -> 404 len=44 …same bytes                                        # the session-less loop, her ids
DRIVE report#3 card=('triaged', False)                  -> 404 len=44 …same bytes                                        # never went back
DRIVE report#3 card=('closed_not_campus', False)        -> 404 len=44 …same bytes
DRIVE report#3 card=('reopened_for_correction', False)  -> 404 len=44 …same bytes
DRIVE report#3 card=('triaged', True)                   -> 200 len=305 body={"state":"reentered_triage","words":"Your report was looked at again. …"}
DRIVE report#3 card=('active', True)                    -> 404 len=44 …same bytes                                        # has since left triage
```
**My judgment: it tells exactly "went back to triage" and nothing else. This is the open queue's existing posture, which the founder holds; it is not a new leak.**

- **The body cannot carry anything else.** The 200 body is two constants (`state`, `REENTERED_TRIAGE`) and nothing from a row is interpolated. The 404 is one fixed sentence, byte-identical (44 bytes) for an unknown id and for every known id that is not returned. The query reads no reporter column. Journey 1 asserts that the 200 names none of `OKAFOR`, the seat, "boiler", "smoke" or the card id. The reopening human's reason cannot appear, because nothing is read from the row.
- **What an id-holder learns beyond the queue.** Q-13's open queue already serves `report_id`, `card_id`, `base` and the report's words beside every card to anyone with no session (journey 1's `QUEUE_ROW`, and the ledger's J-1.interrupted text). The read adds one bit: that this triage stretch began with a verdict-error return. A card can re-enter `triaged` only through `reopen_verdict_error`, so that bit is exactly "went back to triage".
- **The seated register expects a different key.** The §3 table of `exchange/SEATED_SENTENCES_2026-09-24.md` is headed "the same token-page pattern", meaning F-009 (A)'s opaque per-ask token. This read is keyed by the report id. The maker's `ponytail:` names the token as the upgrade.
- **The census.** The new route is in journey 1's `SESSIONLESS` census, which the test pins by set equality over `_resolved()`, and it is judged there. `test_console_route_guard`'s census covers `/api/console` only, by its own header. Its 7 tests are green in my run.

## 5. The words a reporter reads

Here is each clause against the bytes:

1. **"Your report was looked at again"** is true. A named human's reopen is the only way in.
2. **"The campus had decided it was not something the campus can act on"** is true. The performer requires `prior_terminal = closed_not_campus`, and the phrase is the seated §3 not-campus row's own.
3. **"and that decision was wrong"** is the one inference. It follows ruling 117's selection ("a card with no dispatched audience re-enters triage") and the act's own meaning ("when the not-campus verdict itself was the error"). See A6.
4. **"It is back with the campus, and a person will look at it next"** is true. The card is `triaged`, and only a named human's ratification moves it: b6 routes 0 and counts it `unclaimed`.
5. **"We do not know yet who will handle it"** is true. There is no owner while `triaged`, and the read goes silent once one exists.
6. **"You do not need to report it again"** is true. The card is live.

Who is answerable: the campus. What she can do next: nothing she must do. The words claim no earlier telling ("had decided", never "we told you"), and I found no send on the not-campus act that would make one. The data is fictional.

The maker calls the words a seating under ruling 100 that is his to strike. See A6 for ruling 101's line.

## 6. Red first, and the sabotages

**Red on main's bytes.** I used a scratch copy of the tip with `worker.py`, `app.py` and `correction.py` taken from `df55890c` and the tests from the tip. I ran journey 1 and the two named test_verification tests: `Ran 3 tests in 31.533s`, `FAILED (failures=2)`, exit 1.
```
AssertionError: Lists differ: ['POST /api/reports', 'POST /api/reports/{r[26 chars]red'] != ['GET /api/reports/{report_id}', 'POST /api[58 chars]red']
AssertionError: {'urgency': 'urgent', 'entities': ['asset-opener-aspen-w'], 'issue_class': 'access.entrance', 'safety_adjacent': False, 'ratification_reason': 'the west door opener, as reported'} is not None : the disowned ratification was read back for routing while the card's return to triage was staged and not yet folded
```
Both messages equal the maker's §3. The hand-written rewind test stays green on the base, and its body is unchanged.

**⑥b's own red on main's bytes.** The maker had this only by sabotage. I got it in the same scratch copy, with ④'s census pin and the `SESSIONLESS` pin bypassed in the scratch test only: `Ran 1 test in 18.006s`, `FAILED (failures=1)`, raised at line 675:
```
AssertionError: {'resolved': 0, 'returned': 0, 'held': []} != {'resolved': 0, 'returned': 1, 'held': []}
```

**Green on the tip** is §7.

**Sabotages.** Each is one hunk on a scratch copy of the tip, restored and sha-checked (`restored … 913cc1f255990ef3` / `ca3a839e0e9fac39` after each), with the runner at `EXIT=0`. They ran 06:32:28–06:36:48 IST.

| σ | hunk | journey 1 | other | maker's §4 |
|---|---|---|---|---|
| s1 | `reentering = []` | **exit 1** `{'resolved': 0, 'returned': 0, 'held': []} != {… 'returned': 1 …}` | — | same |
| s2 | only the window ignores both live clauses | exit 0 OK | — | same (not caught) |
| s5 | `NOT s.folded AND false` | exit 0 OK | test_verification new test **exit 1** ("…staged and not yet folded") | same |
| s6 | `r.seq > e.seq AND false` | **exit 1** `('routing_exception', 'handoff_confirmed') != ('triaged', 'handoff_confirmed')` | test_verification new test **exit 1** ("…after … was sealed") | same |
| s7 | the read drops `c.base = 'triaged'` | **exit 1** `(200, {'state': 'reentered_triage', …}) != (404, {'detail': 'Nothing to tell on this report.'})` | — | same |
| s8 | the read's `EXISTS` made moot (`true OR EXISTS …`) | **exit 1**, same shape | — | same |
| s9 | `_verdict_errors` ignores dispatch | exit 0 OK | test_terminal_organ closed-bases test **exit 1** (`returned` 4 ≠ 3), §2 | read by the maker, not run |
| s10 | the verdict-error move skips `if not verdict.ok` | exit 0 OK | test_terminal_organ **23 tests OK** | not in the maker's list |
| s11 | `_verdict_errors` drops `prior_terminal = 'closed_not_campus'` | not run | test_terminal_organ **23 tests OK** | not in the maker's list |

That is six sabotages red (s1, s5, s6, s7, s8, s9). s2 is the maker's disclosed gap, confirmed. s10 and s11 are new gaps (A1, A2). I did not re-drive s3 or s4.

## 7. The runs (one process, the brief's eight modules)

`SPINE_TEST_WORKER=4611 PYTHONPATH=<worktree> /usr/bin/time -p python3 -m unittest packages.spine.tests.test_journey_1_member_reports packages.spine.tests.test_journey_2_operator_accepts packages.spine.tests.test_verification packages.spine.tests.test_statespec packages.spine.tests.test_console_route_guard packages.spine.tests.test_terminal_organ packages.spine.tests.test_living_loop packages.spine.tests.test_worker_seams` (`date` gave 06:25:06 before the run and 06:28:42 after):
```
Ran 122 tests in 215.109s

OK
real 215.98
MAIN_EXIT=0
```
The loader's counts per module sum to 122: journey 1 has 1, journey 2 1, test_verification 21, test_statespec 33, test_console_route_guard 7, test_terminal_organ 23, test_living_loop 20 and test_worker_seams 16. Those match the maker's counts for the four modules it ran (1, 21, 33, 16). The terminal organ and the living loop, which the maker did not run, are green, and so is the living loop's organ-order pin.

## 8. The checker, the map, the tree and the walls

- **`python3 evals/check_landing.py --base df55890c --head HEAD`** was run as its own command, and its exit status was read directly:
  ```
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  • trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 423 added line(s) in 7 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
  check_landing: ✓ all five checks clean
  CHECK_LANDING_EXIT=0
  ```
- **`python3 tools/archmap.py --check`** printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` and `ARCHMAP_EXIT=0`. The map's diff holds only the new route and its section: `393 → 395 public symbols` (`class ReportReadOut`, `def report_read`), `50 → 51 routes`, `api/app.py::app 9 → 10`, and the one route row.
- **`git status --porcelain`** counted 0 lines, both before and after the runs.
- **No migration, and the statespec is untouched.** `git diff df55890c HEAD -- packages/spine/statespec/ db/` counts 0 files.
- **The walls.**
  - Every repository-wide `git grep` I ran excluded `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*` and `crucible/ANSWERS*`. None printed a walled path.
  - I opened no walled file, no `.env` and nothing in the vault.
  - The diff touches no sealed path.
  - Everything the drives use is fictional.

## 9. The ledger delta (the maker's §7)

- **J-1.outsider, RED → AMBER.** The witness `tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG` exists and is E\* (doctrine §8.9). `tests/test_verification.py::Attestation::test_a_card_RE_ENTERED_by_the_ACT_attests_on_its_FRESH_ratification` exists. The mechanisms `worker::_verdict_errors`, `_terminal` and `_ratified_claims` exist, and so does the route. Against the bytes, the row's clauses hold:
  - driven: the predicate, the engine, the proof gate, the seal, the disowning and the wait `unclaimed`, and the flat 404 elsewhere, including after triage;
  - by reading: "no screen links to the read and no SMS or email carries it". The diff has no `web/` change and adds no send. `ReportPage.tsx` fetches only `POST /api/reports` and `…/deflection-rendered`.
  - by reading: "the card's holds read says `awaiting_confession` until the return" (correction.py, `if not since and not holds: holds.append(_hold(None, None, "awaiting_confession", 0))`).

  The reasons it is not GREEN are named: the OpenSSL hedge, the words, and no channel.
- **J-1.interrupted: the text only.** The proposed replacement ("answers her report exactly as it answers an id that names no report") is true of an ordinary report, driven byte-for-byte above. Two sentences a person reads stay contradicted by the new route; the delta leaves them (A5).
- **The ceilings are true of the bytes**: no link on the receipt page, no channel, the flat 404 after triage, the id-keyed read, and the words his.
- **④'s restated census pin is a restatement, not a weakening.** The pin is still exact list equality over the member surface, so any further route turns it red. It adds a behavioural equality (her report's read equals the unknown id's 404) that the property J-1.interrupted rests on needs more than a route's absence.

## 10. The report's figures against my captures

Everything I re-derived matches the maker's report:

- the tip, the base and the numstat;
- the seven line counts and sha prefixes;
- the check_landing lines, including "423 added line(s) in 7 file(s)";
- archmap's 393 → 395 and 50 → 51;
- the per-module counts (1, 21, 33, 16);
- the two base-red messages, verbatim;
- σ1, σ2, σ5, σ6, σ7 and σ8 as tabled;
- σ9's predicted "returned would read 4, not 3", now driven.

I did not re-derive the maker's own wall times or tokens, the green-first `Ran 3 tests in 38.115s`, the four-module `Ran 71 tests in 139.861s`, or the law run's `Ran 17`. Those are its runs, not mine.

## BLOCKING

**None.**

## Advisory

- **A1. The proof gate on the verdict-error return has no witness that bites.**
  - σ10 exempts `reopen_verdict_error` from `if not verdict.ok`, and test_terminal_organ (23 tests, OK) and journey 1 (OK) both stay green.
  - On the tip the behaviour is right. My scratch drive's RED export holds the card at `timestamp`, with no return staged and the card still reopened (§2).
  - The maker's "through the proof gate" is therefore true by reading and by my drive, and no committed witness bites.
  - F7a (`test_a_FLIPPED_BYTE_holds_a_RETURNING_card_and_stages_NO_WORD`) witnesses this only for U11i's `reterminalize`. A sibling for a no-audience not-campus card would close the gap, as the doctrine's red-first rule asks.
- **A2. Two more of the predicate's clauses carry no witness.**
  - σ11 drops `prior_terminal = 'closed_not_campus'`, and test_terminal_organ stays green. It is fail-safe: the statespec's guard refuses under the lock, so the only effect would be a `held` entry per beat for reopened cards from other terminals.
  - σ2 (starvation of the window) is the maker's disclosed gap, confirmed not caught.
- **A3. A sentence a stranger reads that the bytes now contradict: `verifier/EXPORT_FORMAT.md`.**
  - The section "Reading a supersession" says: *"The claims in force on a card are those of the ratification event with the highest `seq`."*
  - After this unit, a `card.reterminalized{verdict_error}` sealed after that ratification means no claims are in force until a later ratification. That is `_LIVE_RATIFICATION`, and routing refuses the disowned claim (σ6).
  - The unit does not touch the spec. One sentence there would restore it.
- **A4. `verification.py`'s attestation leaf read is the one reader the live predicate does not cover.**
  - Its docstring ("by `worker.py::_ratified_claims`'s rule — the newest … wins") and its comment ("(`worker.py::_ratified_claims`'s rule)") now name a rule it no longer follows exactly.
  - The divergence is unreachable in this tree (§3): every path from a returned card to `(active, work_done)` passes a fresh, newest ratification.
  - Naming the difference beside the read would keep the sentence true.
- **A5. Ledger sentences that the new route contradicts, and that the delta leaves.**
  - J-1 (`exchange/CAPABILITY_LEDGER.md`:219) says "The member cannot follow up: no member route reads a report back." One member route now reads back one state.
  - J-1.interrupted (:227) begins "There is no member session and no status door". The new read is a narrow status door.
  - The maker's §7 replaces only J-1.interrupted's witness clause. Both sentences want restating in the ledger landing that moves the row.
- **A6. The words: every clause is true of the bytes, but one rests on an inference and two sit close to a promise.**
  - **"and that decision was wrong".** This is the machine's reading of a named human's reopen on a no-audience card. It is carried by ruling 117's selection and by the act's own words ("when the not-campus verdict itself was the error").
    - Canon's G-4 keeps a conditional: "re-entering triage if the matter was in fact ours".
    - A human who reopens to *look again* would produce the same words before anyone decided the verdict was wrong. No console surface today tells the reopening human that a no-audience reopen means "the verdict was the error".
  - **The two clauses closest to a promise** are "a person will look at it next" and "You do not need to report it again".
    - Ruling 101 says "a change to a promise to a person never presumes and always waits for your word".
    - THE_HANDOFF §2.2 says a sentence that does not exist is a fork for him.
    - My recommendation: the hand puts the words to him on the digest as a question, rather than only recording them as a presumed ruling under ruling 100.
  - **The read's key differs from the seated register.** The seated §3 pattern is an opaque per-ask token page, and this read is keyed by the report id. The maker's `ponytail:` names it.
- **A7. Ruling 117's "the reporter is never left with silence" is reached only when she asks.**
  - She has to ask `GET /api/reports/{report_id}` with an id that no page links to.
  - The proposed row says so ("Not built: no screen links to the read and no SMS or email carries it").
  - Whether that is AMBER or RED is the hand's reading to state on the digest. Today a reporter would in practice hear nothing.
- **A8. A future hazard for the predicate.** `_verdict_errors` reads only the card's own notices.
  - Canon says a merged card's obligations transfer to the survivor and that harm correction reopens *through the survivor*.
  - `merge` has no performer today. `git grep` finds it only in the statespec, so this cannot arise now.
  - The day merge is performed, a survivor carrying a husk's dispatched audience would re-enter triage instead of confessing. That is §5.6's shape, a state that cannot distinguish the cases. It should be named where merge lands.
- **A9. A race I read and did not drive (it is fail-safe).**
  - `ratify` stages at its transaction's start (`created_at`, which ratify.py already discloses).
  - A ratification whose transaction began before the return's, and which blocked on the card lock, would fold ahead of the return and be disowned with it.
  - The card would then wait, counted `unclaimed`, until another ratification. No card is routed on a disowned claim this way.
- **A10. The holds read and the card-wait clock, read and not driven.**
  - **The holds read.** It says `awaiting_confession` for a reopened no-audience not-campus card until the return. That is one beat when the organ is configured, and forever when it is not, as on journey 2's beats. The maker names this. It is an operator-facing word that is untrue for such a card.
  - **The card-wait clock.** `escalation.py`'s card-wait clock measures `triaged` from `created_at`, so a returned old card is escalated on the next sweep. That is consistent with "a person will look at it next", but it is worth knowing.

## Could not verify

- **σ3 and σ4 (the maker's)** I did not re-drive. The maker's lines for them are its own.
- **`test_tenancy_guard` and `test_suite_integrity`** (the SQL law's two modules) are not in the brief's run list, so I did not run them. The maker's `Ran 17 … OK` is its claim. By reading, every new statement carries `… tenant_id = %s` or a `x.tenant_id = c.tenant_id` join leg.
- **The corner the maker named as a `ponytail:`** is not driven: a harm correction staged on a no-audience card before the beat, which then goes back to triage with the card.
- **The verifier's OpenSSL path on CI's OpenSSL 3.0.x** stays under doors 4506 and 4510's could-not-verify, in their words. Journey 1 drives it, and my runs are local only (Apple arm64, `python3` 3.14).
- **The maker's own figures:** its wall times, its token count, and the runs I did not repeat (§10).

## Cost

- **Wall time:** worktree created at 06:22 IST (`date` read 06:22:03), report written at 06:4x IST. About 25 minutes.
- **Test wall time inside that:**
  - the eight-module run, 215.98 s real;
  - the base red, 32.23 s;
  - ⑥b's base red, 18.61 s;
  - the sabotage runner, 06:32:28–06:36:48 IST;
  - σ9's full re-drive, about 18 s;
  - the two scratch drives, 40.4 s.
- **Tool uses:** about 70, by my count.
- **Tokens:** about 275,000 by the session counter (15,000,000 at the start, about 14,725,000 at report time). That is read from the counter, not measured per call.
- **Agents:** none spawned.

SAFE
