*Saved verbatim by the orchestrating hand from worker 5050's SubagentHandback message (DOOR-APPEALS-b round 2, the ruling-64(b) bypass vantage over both rounds of the appeals unit; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:15 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5050: ruling-64(b) bypass vantage over `claude/appeals-4976`, `a2eed0dfb..8a8d15817` (both rounds)

I am worker 5050. I built none of this, and I worked report-only. I wrote nothing in W or in any repository, fetched nothing, pushed nothing and ran no gate. Times are from `date`, IST: started 19:45:35, finished 20:13:29, Sun Oct 11 2026.

## Measured opening

- **W HEAD:** `8a8d15817fa7097dc44b6273b21ddbf5d9c959b2` at the start and at the end (`git -C W rev-parse HEAD`). `git -C W status --porcelain | wc -l` printed 0 at the end.
- **Exports:** each made with `git archive` under `/private/tmp/claude-501/5050/`.
  - The tip, with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`. `ls x8a/sheets` answered "No such file".
  - main: `packages db tools verifier evals`.
  - Round 1: `packages`.
  - `git ls-tree -r --name-only 8a8d15817 | grep -i -E 'DOSSIER|crucible/ANSWERS|(^|/)\.env'` matched nothing (rc=1).
  - I confirmed that imports resolve to the export: `appeal.__file__` is `/private/tmp/claude-501/5050/x8a/packages/spine/appeal.py`.
- **Containers named 5050:** 0 at the start and 0 at the end. test_stale_clock left `spine-intake-test-pg-5050` (my own), and I removed it with `docker rm -f -v`.
- **Scratch:** `/private/tmp/claude-501/5050` was deleted (`rm` rc=0; `ls` answered "No such file or directory").
- **Disclosures:**
  - I ran test_fictional_register in the archive export. It errored 5 times on `git ls-files` (exit 128, because an export is not a git checkout) and read no file. I did not re-run it in W, because it reads every tracked file, walled paths included.
  - The brief's "+26/−14 over the rounds" for journey 1 is the round-2 figure. Main→tip is +139/−15 (round 1 +127/−15). test_human_act_actor is +16/−0 in round 1 and +2/−1 in round 2.

## 1. Pre-existing checker files

`git diff --name-status a2eed0dfb..8a8d15817 -- packages/spine/tests evals tools scripts .github` (rc=0):
`A test_appeals.py · M test_human_act_actor.py · M test_journey_1_member_reports.py · M test_journey_5_verifier_establishes.py · M tools/stranger_sources.json`.

I enumerated assertion sites with an `ast` walk: calls named `assert*`, `fail*`, `skipTest` and `subTest`, bare `assert`, `raise AssertionError`, and skip decorators. Sites were compared as multisets of `(function, ast.unparse)`.

- **test_human_act_actor:** 49 → 49 sites, none removed or added, no skips. The only changes are data:
  - `HUMAN_ACTOR_SITES` gains `"appeal.py": (2, ("appeal.opened","appeal.answered"))`.
  - `_HUMAN_ACT_PAYLOADS` gains two payloads. Round 2 adds `"tier","via"` to one of them.
  - `fold.py`'s `HUMAN_ACT_LITERALS` gains the same two literals. That tightens the fold: those literals were in the default lane before.
  - Entry 32 and entry 33 quote all of this.
- **test_journey_5:** 36 → 36 sites. The change is docstring only, struck and corrected.
- **test_journey_1:** 96 → 112 sites at round 1, then 112 → 112 at round 2. Removed verbatim, main → tip:
  1. `self.assertEqual([v for v in served if 'appeal' in v], [])` became the two-route list plus `assertTrue(all(_is_gated…))`.
  2. `self.assertEqual(cur.fetchone()[0], 0)` became the same count with a message, taken after the stranger probes.
  3. `self.assertLessEqual(set(evening) | {wren, fire}, …)` became `{wren, fire, bare}` (a superset).
  4. Round 2: the reply key-set assertion gained `'mark'`.

  The other 16 are new assertions. They replace nothing.
  - Data changes, quoted verbatim in entry 33: `held`, `kept` (gains SEAT), the `appeal.opened` actor, the contest body, and two token probes replacing the one ref probe. The ref-bearing anchored appeal is now a 422, refused by its shape. Its witness moved to test_appeals' named-guess assertions, which assert no 200, all answers alike and nothing written.
  - The fixture gains an on-call row. It cannot make an earlier leg pass vacuously; on-call appears nowhere else in the file.
  - Every quote in entries 32 and 33 matches the diff (`git diff 758fafd42..8a8d15817`, read line by line).
- **stranger_sources.json:** only two digests moved. `shasum -a 256` at the tip gives `7da094818e21…` for journey 1 and `01591afc7dd4…` for journey 5, equal to the json. `git diff a2eed0dfb..8a8d15817 --stat -- tools/stranger.py packages/spine/tests/stranger_capture.py verifier` is empty.

**Verdict on part 1:** no existing assertion was removed, loosened, skipped or made vacuous without being quoted in the register with its reason.

## 2. Product hunks against main's refusals and guards

- **`app.py:710-711` `if body.appeal is not None: return _appeal(body)` comes before `submit_report`.** On main `ReportIn` is `extra="forbid"`, so an `appeal` body was a 422 and every write on this route passed the damper. **This bypasses the damper's structural cap and its `_validate`. See B1.**
- **The overflow path:** the token rides the fast path only (`damper.py` hunk). Queued, drained and readmitted reports store NULL. Neither `damped` nor `_validate` changed.
- **The fictional-register guard:** the guard file is unchanged. My own scan covered 1,351 added lines (`^+[^+]` of `git diff --unified=0`, walled pathspecs excluded). Every email domain is `example.edu`, apart from two decorator false-positives (`router.get`/`router.post`). No phone-shaped string is a number; every hit was a date or a uuid.
- **The tenancy guard:** every new statement carries `tenant_id = %s`, and `open_appeal`, `answer_appeal` and `open_appeals` call `assert_session_tenant`. `test_tenancy_guard` at the tip: `Ran 11 … OK`, exit 0.
- **The 404 shape:** the read's 404 now uses the shared `NOTHING_TO_TELL` constant. The appeal refusal is the same `HTTPException(404, …)` (`app.py:773`). The read gains a contest branch first (`app.py:632`). For an appealed report it answers 200 to any id-holder, with no token. This is the ruled receipt and is disclosed at `app.py:619-627` (A7).
- **The tripwire engage guard:** the anchored compare-and-swap (`appeal.py:254-261`) equals `overlay_engage`'s guard: `overlay NONE`, base not in `TERMINALS`, which matches `statespec/model.py:46-48,416`. 0003's I2 CHECK backs it.
- **The seal:** `HUMAN_ACT_LITERALS` grows. Migration 0129 is a new nullable column. The diff touches no migration from 0001 to 0128.
- **`escalation.py:194-209`:** this is an edit to an existing guard, the waiting-card clock. It excludes only cards that carry an un-anchored appeal row, and such a row always points at the card it was born with (`appeal.py:242-247`). No card that main clocked loses the clock. Its boundary has no witness (A4).

## 3. test_appeals.py

There are 13 tests and 73 assertion call sites (71 in tests, 2 in helpers). By class:

| class | sites |
|---|---|
| B1 guess and refusal | 7 |
| B3 thirty identical | 3 |
| B4 emergency | 9 |
| collapse (F4 burst 9, B2 different report 8, answered 3) | 20 |
| answers (F6 four answers 5, refusals 8) | 13 |
| F7 foreign campus | 5 |
| holder (F2 nobody 6, assignee 3) | 9 |
| F14 clock | 1 |
| F15 seat read | 4 |
| helpers | 2 |

Baseline at the tip: `Ran 13 … OK`, exit 0.

**Sabotage table.** Each sabotage was applied in the export by exact single-occurrence replacement and then restored. `cmp` against `git show 8a8d15817:<path>` was 0 after every restore. Each module ran in its own shell call.

| id | form | witness run | result |
|---|---|---|---|
| S1 | the token check admits a report whose stored hash is NULL (`coalesce(receipt_token_sha256 = %s, true)`) | test_appeals; journey 1 | GREEN, GREEN |
| S2 | the refusal's 404 keeps its body, but a header says whether the report exists (`x-seen: 0/1`) | test_appeals; journey 1 | GREEN, GREEN |
| S3 | the collapse's content leg crosses anchors (`(same report AND identity) OR same content`) | test_appeals; journey 1 | GREEN, GREEN |
| S4 | the window is measured as `make_interval(mins => …)`, so 24 h becomes 60 days | test_appeals; journey 1 | GREEN, GREEN |
| S5 | a tripwire hit keeps the identity leg (`None if hit else by` → `by`) | test_appeals | **RED**: `test_an_EMERGENCY…`, "the emergency was held behind a quieter appeal" |
| S6 | the anchored engagement drops the terminal guard (`AND overlay = 'none'` only) | test_appeals; journey 1; my drive | GREEN, GREEN. Drive at the tip: 200, `emergency_redirect True`, appeal written. Under S6: **500**, 0 appeals, no 911 line in the reply |
| S7 | the clock exclusion is widened to every card that has an appeal | test_appeals; test_stale_clock | GREEN (13), GREEN (21) |
| S8 | the receipt token is one random byte (`token_urlsafe(1)`) | test_appeals; journey 1 | GREEN, GREEN |

The S7 grep printed 0 for "appeal" in each of the other sweep callers: test_paging, test_living_loop and test_console_dispatch. No test outside test_appeals has an appeal row, so S7 cannot reach them.

What each green means for the appeals' promise:
- **S1:** the reports given no receipt are the overflow-queued ones (the flood case), readmitted ones and SMS ones. Under S1, any holder of such a report's id could open an appeal on it with any token.
- **S2:** the "byte-identical 404" is pinned on status, body and content-type only.
- **S3:** two members who contest different reports in the same words would be merged into one appeal. This is B2's harm, reached through content. The B2 witness uses different words for A and B ("A was wrong." / "B was wrong too.", `test_appeals.py:314-315`).
- **S4:** only window 0 is tested.
- **S6:** the terminal guard is unwitnessed. Dropping it turns an emergency-worded contest of a closed report into a 500, with no 911 line in the reply.
- **S7:** see A4.
- **S8:** nothing pins the token's strength.

## 4. Ceilings

- **Named in both the code and entry 33:**
  - B3's open leg (`appeal.py:76-83`).
  - The release of a bare engaged card (`appeal.py:104-108`).
  - The 0004/F-4 record (`appeal.py:45-51`).
  - The clock for an unheld appeal (`appeal.py:109-111`, `escalation.py:194-200`).
- **Named in entry 33 only:** the console sentences, the console reader role, and a paused clock's policy (`appeal.py:313-319` checks only that a row exists).
- **Do any narrow ruling 252's promise as the entry states it?**
  - "Who holds it" now reads "A named human holds that." This is the interim under ruling 215, pending his batch item 26. Entry 33 names it.
  - "Re-opens it" is read as the routed row, with the card's state untouched. This is named in `appeal.py:36-43`, not in entry 33.
  - A web reporter whose report was queued in a flood, readmitted, or sent by SMS has no token and cannot contest that report by anchor. This is named in 0129's header and `appeal.py:109`, not in entry 33 (A9).
  - B1's open leg narrows no promise. It weakens the door's flood guard.

## BLOCKING

**B1. The appeal branch lets something through `POST /api/reports` that the report door's damper holds back: card births past the structural cap, and invisible content that its validation refuses.**
- **On main** `ReportIn` is `extra="forbid"`, so every write on this route passed `submit_report`. That means the per-window cap (`ADMISSION`: 20 unverified per 60 s) and `_validate` (`damper.py:450-452`, invisible content refused).
- **At the tip** `app.py:710-711` returns `_appeal(body)` before the damper, and `appeal.py:221-241` throttles by content and identity only.
- **Driven on a fresh 5050 database at the tip, in one window:**
  - 40 varied reports under 40 fictional refs gave `{'admitted': 20, 'queued': 20}`: cards +20, overflow +20.
  - Then, with the cap full, 40 varied un-anchored appeals under 40 refs gave `{'appealed': 40}`: cards +40, appeals +40 (0112 makes them permanent), event_staging +80. All 40 were routed to the campus's one on-call seat.
  - `"   "` and `"​"` sent as reports gave a 500 with nothing written. `"   "` sent as an appeal gave 200 `appealed`, with appeals +1 and cards +1.
- **Canon and the damper's own words:** the damper says the content key is "the cheap first line; the cap is the backstop" (`damper.py:592`). Canon's promise that "a scripted flood cannot deny-of-service the tenant's named-humans registry" (`ARCHITECTURE.md:1090-1097`) rests on "authenticated identity", and the tip's identity is the self-asserted ref.
- **What this does not establish:**
  - No checker file is edited. What is weakened is the route-level reach of an existing rate limit.
  - The maker names the open leg (`appeal.py:76-83`; entry 33, owed), and door 5011's B3 is this class.
  - I drove the 500 for invisible reports at the tip only, not on main.
- **Why it blocks:** this door's charge is "does this let something through that the old instrument refused?", and the answer is a measured yes.
- **Next step:** the cure is the hand's to choose, for example counting un-anchored appeal card births against the web channel's cap, and passing the appeal through `_validate`. Alternatively the hand takes the open leg to the founder as a fork. This door commissions nothing.

## Advisory

- **A1. S3: the B2 witness cannot see a collapse that crosses anchors by content.**
  - Use the same words for A and B in `test_a_contest_of_a_DIFFERENT_report_is_its_OWN_appeal`, and that sabotage turns red.
- **A2. S1: the anchor check on reports that have no token is unwitnessed.**
  - Every guess in test_appeals and journey 1 targets a report that holds a token.
  - A witness that contests an SMS or overflow report with some token would bite.
- **A3. S6: the terminal leg of the emergency engagement is unwitnessed.**
  - The DB's I2 CHECK backstops it, but the backstop's failure mode is a 500 with no 911 line in the reply.
- **A4. S7: the edit to the existing waiting-card clock has no witness on its boundary.**
  - Widening the exclusion drops the clock from every pre-track report card a member has contested, and every test stays green.
  - The exclusion is correct as written.
- **A5. S2, S4 and S8: the 404's other headers, the window's magnitude and the token's strength are unpinned.**
- **A6. The un-anchored path still allows the second half of door 5011's B1, the capture of the collapse window. This is for the ordinary door.**
  - Driven: an appeal under `jo.door5050@example.edu` was followed by "her" appeal, with different words, place and time. Both came back with the same appeal_id. 0 rows hold her words, and 1 appeal exists.
  - A person's own two different uncovered claims within 24 h collapse the same way.
  - Code names the dropping of later words (`appeal.py:74-75`), but not the case where someone else pre-empts her.
- **A7. The receipt read (`app.py:632`) answers by report id alone.**
  - Any id-holder learns that a report is contested and reads the answer's free-text reason. The open queue serves report ids, as `test_appeals.py:153-154` asserts.
  - The token now exists, so gating the read on it is possible. That choice is a fork with ruling 252's "the receipt shows".
- **A8. A bare engaged card is in no lane except `GET /api/console/appeals`.**
  - The handoff passes need a report (`triage/handoff.py:841-866`), the console queue joins reports, and the clock excludes the card.
  - This is named as owed.
- **A9. Some narrowings are named in code but missing from entry 33.**
  - Missing: the token-less reports (queued, readmitted, SMS), and the "re-opens it" reading.
  - Also unrecorded: a hit that collapses seals no tripwire record for that submission.
- **A10. The two console sentences still stand at the tip and are now false.**
  - `disposition_read.py:70` (`appeal: Literal["unavailable"]`).
  - `LateDisposition.tsx:95` ("Reporter return and appeal are not available…").
  - Both are owed, per entry 33.

## Could not verify

- **test_fictional_register:** it needs a git checkout, and in W it would read walled paths. The maker and door 5011 report 13 OK; I report it as not run.
- **CI and the full oracle:** I ran Python 3 locally, never CI's 3.12. I did not run the full oracle, `check_source()` or `archmap --check`; I checked the digests by `shasum` only.
- **The cause of the S6 500:** it was not captured. I2 is inferred, not established.
- **Main's behaviour for invisible-content reports:** not driven on main.
- **The maker's claims about its own session:** I did not re-run the maker's S1–S12 or its reds.
- **The re-binding:** ruling 123's second door on `7da09481…` is not this door's.
- **The open queue and token-less reports:** I did not drive whether the open queue serves the ids of token-less (SMS or overflow) reports. That matters for how far S1 reaches.

REFUSED
