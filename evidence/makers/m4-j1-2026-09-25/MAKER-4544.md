*Landed copy: 8 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER REPORT — M-4, journey rehearsal 1 of 5: Member, reporting a problem (worker 4544)

Maker: Opus 5.5 (xhigh), worker 4544. I spawned no agents. I judge nothing here: this is a claim, for a door.

## The tip

- **Built on `origin/main` = `9cda4210a37651d7d04307e6afe46e7abb8083de`**, pinned at start (`git -C "~/Work/Libration AI Platform" fetch origin main` → `fetch_exit=0`; `git … rev-parse origin/main` → `9cda4210a37651d7d04307e6afe46e7abb8083de`; clock `2026-09-25T06:51:26Z` from `date -u`).
- **U11i check:** `packages/spine/notify/correction.py` at that sha defines `RETURN_HOLDS`. I counted its words from the syntax tree: `git … show 9cda4210…:packages/spine/notify/correction.py | python3 -c "<ast: len(RETURN_HOLDS.elts)>"` → `RETURN_HOLDS words: 9 ['reopen_not_sealed', 'correction_not_sealed', 'correction_unreadable', 'awaiting_confession', 'last_inch_open', 'never_sent', 'no_last_inch', 'unreached', 'reach_unreadable']`.
- Worktree `~/Work/.libration-platform-worktrees/m4-j1-4544`, branch `claude/m4-j1-member-reports-4544`, made with the brief's command (`HEAD is now at 9cda4210 …`).
- **`origin/main` moved while I worked**: at `2026-09-25T07:25:56Z` it read `8ca02dcf68a0a7fdb2d042ea5f2190495794faa2`. That is two records commits, `d107ad49` and `8ca02dcf`, both "the seventh records landing … exchange/investigations/". `git diff --stat 9cda4210..8ca02dcf -- ARCHITECTURE_MAP.md packages db exchange/CAPABILITY_LEDGER.md exchange/TESTING_DOCTRINE.md verifier tools evals` printed nothing (`exit=0`), so neither commit touches anything this unit depends on. `git log --oneline origin/main..HEAD` still lists only my commit. A two-dot `git diff origin/main..HEAD` now shows those records files as "deleted". They are main's additions, not my edits; my commit's own diff is below.

## The unit

One module: `packages/spine/tests/test_journey_1_member_reports.py`, with one class `JourneyOne` and one method `test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG`. It tells one fictional evening on the living loop's campus (Loop Hall), reusing the living loop's campus, stub answers, fake wire, sign-in, local authority and skeptic. After the fixture it calls no organ:
- every member act and every human act goes through its HTTP route;
- every machine act is a `worker.beat`;
- everything else is a read, or one refusal probe that writes nothing.

The whole run ends in the route's export, verified by `verifier/verify_libration_export.py` in its own process with `--ca` and `--head` pinned. The same stranger then refuses the file once the member's report is re-attributed.

**Reuse, not invention** (no new mechanism, dependency, config or migration):
- **Bound whole from `test_living_loop.LivingLoop`:** `_sign_in`, `_authority` and `_skeptic`. `_skeptic` is the CLI-in-a-subprocess helper: route export → file → `[sys.executable, VERIFIER, path, "--ca", ca, "--head", "SEQ:HEX"]`, asserting exit 0, `GREEN:` and `head pinned and reached`.
- **Imported:** `living._confident`, `living._scripted_prompt`, `living.FakeWire`, and the campus constants (`HALL`, `ANNEX`, `DESK`, `NOW`, `SEAT`, `EP`, `RELEASE`). `VERIFIER` comes from `test_third_party_verifier`. `_resolved` (the app's served route table) comes from `test_console_route_guard`, as `test_capability_ledger` already imports it.
- **Lifted with attribution:** the campus fixture (graph release, hall/annex/desk nodes, the route edge, four residents with SMS contacts), from `test_living_loop.py`'s `setUpClass`. It is not importable.
- **Two stub answers derived from `_confident`:** `_ambiguous` (U3 gives the hall 0.55 and the annex 0.50, a gap under `min_candidate_gap` 0.15) and `_off_campus` (U1 `campus_relevant=False`, `emergency_like=True`).

**The legs, each with the property and the refusal it asserts:**

| leg | organ crossed | property asserted | refusal asserted |
|---|---|---|---|
| ① receipt, web | `POST /api/reports` | the receipt's `card_id`/`report_id` match a `received` card and a report sealed `member_web` / `unverified` | a body asserting `verification_tier` → `422 {"detail": "Invalid report input."}` exactly (echoes nothing); zero reports written |
| ② receipt, SMS | `POST /webhooks/sms/inbound` | the reply is exactly `"Your report was received. " + SMS_SAFETY_LINE` (the standing 911 line); provenance `relay`, tier `unverified`, `endpoint_matched` true for a resident and false for a visitor | a body with an extra field → `400 {"detail": "Invalid inbound message."}`, nothing written; the visitor's (unregistered number) whole response equals the resident's (no directory oracle) |
| ③ distress, Spanish, SMS | same | `emergency_redirect` true; the reply starts with `SMS_EMERGENCY_REDIRECT`; card `(received, engaged)`; after BEAT 1 this card is row 0 of the desk's queue | — (the tripwire is the refusal: a model-free floor) |
| ④ interrupted member | `POST /api/reports` again; the served route table | a second report is a second card and report, and both report rows read back unchanged, in order | the served table under `/api/reports` is exactly `POST /api/reports` and `POST /api/reports/{report_id}/deflection-rendered`: no read-back door for her or anyone holding the id |
| BEAT 1 | `worker.beat` (stub mind) | 5 understood and 5 drafted; every notice is `draft` and owned by the desk | the machine signs nothing; the open queue (`GET /api/console/queue`) lists every card and no reporter's contact in its bytes; `GET …/cards/{id}/ledger` without a session → 401 |
| ⑤ ambiguity | BEAT 2 · `POST …/ratify` · BEAT 3 | `to_a_human` 1 and card `triage_review`; after ratify, `triaged`; BEAT 3's organ reports `{"routed": 1, "drafted": 1, "unclaimed": 0, "failures": []}` and the card is `active` | no `route.resolved` staged (no guess); ratify without a session → 401; ratify with `actor_ref` in the body → 422 |
| ⑥ distress, English, web | report · `POST /api/reports/{id}/deflection-rendered` · BEAT 4 · `…/handoff-confirmed` · `…/not-campus` | redirect → `engaged`; the render seals once → `contact_attempted`; the gated beat gives `triage_review`; the handoff releases `by` the session's seat; closed `closed_not_campus` / `handoff_confirmed` | handoff without a session → 401; handoff before the render → 409; a render for the ordinary card → 409 with no seal staged; a second render → `already_sealed`, one seal; not-campus while the hold is live → 409 naming the live overlay, base unchanged |
| ⑦ appeals | route table; `spine.appeals` | after a verdict against her report: no served route contains "appeal", and the table holds 0 rows for the tenant | `TRUNCATE spine.appeals` → `psycopg.errors.RaiseException` carrying 0112's "none can remove it" |
| ⑧ the stranger | BEAT 5 (fold + anchor) · `GET …/export` · the CLI in another process | GREEN with the head pinned; all 7 cards of the evening are in the verified chain; each card begins `report.received`; her report's actor is `(human, okafor@example.edu)`; ⑤'s card in order `report.received → claim.ratified → route.resolved → notice.drafted` with `claim.ratified` by `(human, dean-rivera)`; ⑥'s card in order `report.received → redirect.deflection_sealed → redirect.contact_attempted → redirect.handoff_confirmed → report.dispositioned` with the handoff by `(human, dean-rivera)` | her `report.received` re-attributed (`actor_ref` changed) → the CLI exits 1 with `RED [canonical]` |

**Red-first, measured.** The product already existed, so "red first" is sabotage:
- **How each was run:** 14 one-hunk sabotages, each applied in my worktree only (uncommitted), this module run alone on container 4544, and the file restored and re-hashed before the next. Driver: `<scratchpad>/4544/sabotage_j1.py`, never committed.
- **What was left untouched:** no sealed path and no migration.
- **The module's bytes during the run:** the final run was on the committed bytes, module sha256 `179edb5a081abb83a2ea2443b2fc05692db04b1f9e11c128456e16d31ba46677`, recorded before and after the run.
- **The result, 14 = 13 red + 1 survived:**

| σ | one-hunk sabotage | result (exit, test line, first assertion) |
|---|---|---|
| S1 | `ReportIn` `extra="forbid"`→`"ignore"` (app.py) | exit=1, line 281: `(200, {...admitted...}) != (422, {'detail': 'Invalid report input.'})` |
| S2 | report no-echo special case removed (`if endpoint is create_report:`→`if False:`) | exit=1, line 281: `(422, {'detail': [{'type': 'extra_forbidden', …}]}) != (422, {'detail': 'Invalid report input.'})` |
| S3 | ordinary SMS reply drops `SMS_SAFETY_LINE` | exit=1, line 313: reply `'Your report was received.'` ≠ expected-with-911 |
| S4 | SMS receipt varies with `matched` (`" (on file)" * bool(matched)`) | exit=1, line 313: `'… (on file) If this is an emergency…' != …` |
| S5 | `"humo"` removed from the tripwire stems | exit=1, line 334: `False is not true` (no redirect) |
| S6 | an unauthenticated `GET /api/reports/{report_id}` added | exit=1, line 344: `['GET /api/reports/{report_id}', …] != ['POST /api/reports', …]` |
| S7 | the ledger route loses `Depends(require_operator)` | exit=1, line 384: `200 != 401 : the read that names the reporter answered a stranger` |
| S8 | `_ambiguous` gap check → `return False` (pipeline.py) | exit=1, line 403: `0 != 1` (`to_a_human` 0; the card was routed and drafted) |
| S9 | ratified organ selects `base = 'triage_review'` (worker.py) | exit=1, line 424: `{'routed': 0, 'drafted': 0, …} != {'routed': 1, 'drafted': 1, …}` |
| S10 | deflection seal allowed for overlay `none` | exit=1, line 448: `200 != 409 : a deflection was sealed for a card that never had one` |
| S11 | handoff CAS accepts `engaged` (release.py) | exit=1, line 444: `200 != 409 : a handoff was confirmed before the deflection was ever shown to her` |
| **S12** | `early_not_campus` guard drops `terminals_unblocked` (statespec/model.py) | **exit=0 OK: SURVIVED.** Predicted from code: 0003's `overlay_blocks_terminals` CHECK is the belt, and `_a_refusal` maps it to the same sentence. This module cannot tell which layer refused. I did not measure whether another module catches S12 |
| S13 | handoff seal's `_actor.ref` → a constant (release.py) | exit=1, line 522: `('redirect.handoff_confirmed', 'human', 'dean-rivera') not found in […]`. Only the verified export catches it (the route's `by` still says the seat) |
| S14 | the published verifier skips its canonical layer | exit=1, line 544: `0 != 1 : GREEN: 7 anchored card(s); all 110 events covered …` |

- **Every file restored:** each line of `<scratchpad>/4544/sabotage3.log` ends `restored sha256 <16 hex> ✓`.
- **Tree after the run:** `git status --porcelain` showed only the new module (before commit).
- **S7's earlier run:** in the first sabotage run, S7 reddened with `404 != 401`, because at leg ④ the card had no sealed entries yet, so the route answered 404 rather than exposing anything. I moved the ledger check to after BEAT 1, and S7 now reddens with `200 != 401`: the real exposure. All 14 numbers above are from the final run on the final bytes.

## Legs not walked (row, missing mechanism)

- **J-1.outsider (ruling 117):** nothing performs the statespec's `reopen_verdict_error` (`reopened_for_correction → triaged`), and nothing tells a reporter that their card re-entered triage.
  - Command: `git grep -n "reopen_verdict_error" -- packages web`.
  - Hits: `statespec/TRANSITIONS.generated.md:28`, `statespec/model.py:342` and `:817`, `tests/test_verification.py:976,981` (comments), and `worker.py:885`, a comment reading "It has no performer today".
  - Ruling 117 says "one unit after U11i's return lands". U11i is at this tip, so that unit is owed. ⑥'s closed-not-campus card is exactly the card it would carry.
- **J-1.appeals:** there is no producer of `spine.appeals` rows. No served route contains "appeal" (leg ⑦ asserts it), and there is no organ and no member door. ⑦ witnesses only the empty, unremovable container. I made no fake appeal.
- **J-1.distress, the missing half:** the SMS deflection seal, the retry ladder, the ten lanes and SEC-5.
  - `git grep -n "overlay = 'contact_attempted'" -- packages`, outside tests, gives `api/app.py:461` (the web surface's `deflection-rendered`, which seals `surface: member_web`) and `triage/release.py:55` (the handoff CAS reading it). So nothing advances an SMS emergency card past `engaged`, and `confirm_handoff` refuses from `engaged`.
  - My consequence, **from reading the code; this module does not assert it:** an SMS tripwire card (③'s) has no path to any terminal.
- **J-1.interrupted's cure (G-A13-a):** there is no member session and no status door. ④ walks the one path there is (report again).
- **Built, but no card of this evening reaches them:**
  - the breaker's elevation of the 911 line (§5.1a(iii), `GET /api/intake/safety-posture`; the story's breaker stays closed);
  - the manual route door `POST …/cards/{id}/route` (only from `routing_exception`; the desk always answers here).

## Ledger (proposed verbatim; the hand applies it; I did not edit `exchange/CAPABILITY_LEDGER.md`)

No state moves are proposed.
- **J-1, J-1.distress, J-1.ambiguity and J-all.privacy stay AMBER.** The rehearsal drives the verifier's OpenSSL path, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x. By the ledger's uniform hedge, this witness cannot earn GREEN.
- **J-1.interrupted, J-1.appeals and J-1.outsider stay RED.** Their mechanism is `—`.
- No row is added, so `## Counts` is unchanged.
- The `<…>` evidence cell is the door's report path once it lands. I cannot name a tracked file that does not exist yet.

```
| J-1 | journey | Member, reporting a problem (essential journey 1). The member can report by web or by SMS and gets a receipt. The member cannot follow up: no member route reads a report back. M-4's rehearsal walks the journey as one story, from both receipts to the route's export verified by the published verifier in its own process; it drives the verifier's OpenSSL path, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x | route:POST /api/reports; route:POST /webhooks/sms/inbound | tests/test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/maps/journeys-2026-09-24.md; evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.distress | journey | Failure path, distress (J1). Built: the tripwire (English and Spanish), the standing 911 line, the web deflection seal and the handoff hold. Missing: the retry ladder, the SMS deflection seal, ten lanes and SEC-5. M-4's rehearsal walks the built half from real reports: English on the web through the seal, the hold's refusal of a terminal and the handoff; Spanish by SMS to the reply's redirect | route:POST /api/reports/{report_id}/deflection-rendered; route:POST /api/console/cards/{card_id}/handoff-confirmed; packages.spine.intake.tripwire::tripwire_hit | tests/test_console_holds.py::Holds::test_THE_LOOP_CLOSES; tests/test_sms_inbound.py::SmsInbound::test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/u2e-sms-webhook-2026-09-24/DOOR-4455.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.ambiguity | journey | Failure path, ambiguity (J1, J2). U3's ambiguity or abstention lands in `triage_review`, and a human ratifies or routes by API; there is no screen. M-4's rehearsal walks it from a real report: U3's ambiguity to `triage_review`, ratified by the route, carried on by the next beat's `ratified` organ | route:POST /api/console/cards/{card_id}/ratify; organ:ratified | tests/test_triage_exits.py::TriageExits::test_the_ratify_route_REFUSES_without_a_witnessed_session; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.interrupted | journey | Failure path, interrupted session for a member (J1). There is no member session and no status door, so an interrupted member can only report again (G-A13-a). M-4's rehearsal witnesses that one path: no read-back route in the served table, and a second report is a second card with the first unchanged | — |  | n/a |  | RED |
| J-all.privacy | journey | Failure path, privacy boundaries (every journey). Built: RLS and the tenancy guard, the shield's read half, the no-echo refusals and the shred home (0124). Missing: an elevation producer. The export is the whole tenant chain. M-4's rehearsal walks J1's member-side boundaries from real reports: both intake doors refuse flat and echo nothing, the SMS receipt is the same to a stranger's number, the open queue names no reporter, and the ledger refuses a stranger | migration:0124_a_shreddable_home_for_ai_prose.sql; packages.spine.store.envelope::shred_envelope | tests/test_tenancy_guard.py::TenancyGuard::test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED; tests/test_notice_page.py::NoticePage::test_the_page_carries_NO_OTHER_PERSONS_ANYTHING; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/n2c-wire-in-2026-09-24/DOOR-4464.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.appeals | journey | Failure path, appeals (J1, J5). The appeal table cannot be removed (0004, 0112), but nothing produces an appeal (AC-13). M-4's rehearsal witnesses the absence: no served route, zero rows after a not-campus verdict, and 0112's refusal of TRUNCATE | — |  | n/a |  | RED |
| J-1.outsider | journey | Failure path, the outside reporter (ruling 117): a card with no dispatched audience re-enters triage with the reporter told so; the reporter is never left with silence. One unit after U11i's return lands. U11i is on `main`; nothing performs the statespec's `reopen_verdict_error` yet, so M-4's rehearsal does not walk it | — |  | n/a | exchange/RULINGS_2026-09-25.md | RED |
```

Checker-side recommendations. These are not mine to make; each is a change for another hand:
- **(a)** Add `test_journey_1_member_reports` to `HEDGED` in `packages/spine/tests/test_capability_ledger.py`. That module's ceiling (e) says a new witness on the same OpenSSL path is not caught until it is added.
- **(b)** E\* admission needs a dated append to `exchange/TESTING_DOCTRINE.md` §8. By §2's letter, the public entries here are the member routes, the worker's beat and the stranger's CLI, and the artifact is the CLI's verdict. A door reads that, not the maker.
- **(c)** L-S1's text says "The SMS path walks the same damper, witnessed only in isolation (I-2)". This rehearsal now walks the SMS path into a verified export, which the hand may cite after a door.

## Evidence

**Files changed** (commit `124e2d97`; `git diff --numstat 9cda4210..HEAD`; lines and sha256 of each file at HEAD via `git show HEAD:<f> | wc -l` / `shasum -a 256`):
| file | added/removed | lines at HEAD | sha256 (16) |
|---|---|---|---|
| `packages/spine/tests/test_journey_1_member_reports.py` | +551 / −0 (new) | 551 | `179edb5a081abb83` |
| `ARCHITECTURE_MAP.md` | +2 / −1 | 1417 | `20a3ca144c7693e9` |

All runs below used `SPINE_TEST_WORKER=4544 PYTHONPATH=<worktree> python3 -m unittest packages.spine.tests.<module>` on Python 3.14.3, container `spine-intake-test-pg-4544` (port 10045), with OpenSSL `OpenSSL 3.6.3 9 Jun 2026` at `/opt/homebrew/bin/openssl`. Each exit status was read directly, never through a pipe (`<scratchpad>/4544/greens.sh` → `greens.status`).

1. **The module green:** `test_journey_1_member_reports exit=0`, then `Ran 1 test in 26.819s` / `OK`.
   **The three base modules:**
   - `test_full_loop_rehearsal exit=0`: `Ran 1 test in 24.138s` / `OK`
   - `test_living_loop exit=0`: `Ran 20 tests in 47.824s` / `OK`
   - `test_walk_join exit=0`: `Ran 1 test in 20.542s` / `OK`

   **The SQL law's two:** my module adds SQL statements (reads, and the TRUNCATE probe).
   - `test_tenancy_guard exit=0`: `Ran 11 tests in 21.465s` / `OK`
   - `test_suite_integrity exit=0`: `Ran 6 tests in 29.037s` / `OK`

   **Person-data guard:** `packages.spine.pii.non_fictional_pii` over the branch's 553 added lines (`git diff origin/main..HEAD | grep '^+' | grep -v '^+++'`). 553 = 551 + 2, exactly my commit's added lines per the numstat below; main's later records would appear only as `-` lines in that diff printed `added lines: 553 · non_fictional_pii kinds: []`. All data is fictional: `@example.edu`, and `+1555015x`, the 555-01xx range.
2. **Discovery.** I did **not** run `python3 evals/statespec_shards.py` as a command. Its `main()` runs the whole `spine-statespec` suite, which is the oracle's row, and the walls forbid the full oracle. I called the runner's own functions instead: `python3 -c "sys.path.insert(0,'<wt>/evals'); import statespec_shards as s; m=s.discover(); sh=s.partition(m, 6); …; s.check_complete(m, sh)"`. CI's `SPINE_SHARDS` is 6 (`ai-code-gates.yml:88`). Output, verbatim:
   ```
   modules discovered: 126 · journey module discovered: True
   shard 1/6: 21 modules
   shard 2/6: 21 modules
   shard 3/6: 21 modules
   shard 4/6: 21 modules
   shard 5/6: 21 modules
   shard 6/6: 21 modules  <- test_journey_1_member_reports
   check_complete problems: []
   ```
   **The map:** `python3 tools/archmap.py --check`, before regeneration, gave `exit=1`: `ARCHITECTURE_MAP.md differs from regeneration at line 838` (committed `**131 files** … 125 match test*.py`, generated `**132 files** … 126 match test*.py`). The map counts `*.py` files in the tests directory, so a new test module moves it, and "expect unchanged" did not hold.
   - I regenerated it with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`.
   - Diff: line 838 changes `131 files … 125 match` → `132 files … 126 match`, and one line `- \`test_journey_1_member_reports.py\`` is added at line 903.
   - No removed line carries ⌁ or ⚑ (`… | grep '^-' | grep -c '[⌁⚑]'` → `0`).
   - Then `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` / `archmap --check exit=0`.
3. **The separate-process verification**, captured by `<scratchpad>/4544/show_stranger.py`. It wraps `subprocess.run` and runs the module unchanged (`Ran 1 test in 25.019s` / `OK`, `show_stranger exit=0`):
   ```
   COMMAND: /opt/homebrew/opt/python@3.14/bin/python3.14 ~/Work/.libration-platform-worktrees/m4-j1-4544/verifier/verify_libration_export.py /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-proof-34ry2lzs/proof.json --ca /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-tsa-w_p4gxip/ca.crt --head 110:3c2c32bb0b1f5a5282976478a3bdc31fca592a7de2dfed9b78f7f83d76dd8c99
   EXIT: 0
   VERDICT: GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)
   COMMAND: /opt/homebrew/opt/python@3.14/bin/python3.14 ~/Work/.libration-platform-worktrees/m4-j1-4544/verifier/verify_libration_export.py /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-journey-1-shyy8yl8/re-attributed.json --ca /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-tsa-w_p4gxip/ca.crt --head 110:3c2c32bb0b1f5a5282976478a3bdc31fca592a7de2dfed9b78f7f83d76dd8c99
   EXIT: 1
   VERDICT: RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns
   ```
   - **What the figures mean:** "7 anchored cards" are the evening's 7 cards (5 before BEAT 1, plus ⑤'s and ⑥'s). "110 events" is the verifier's own count of the exported tenant chain.
   - **Stability:** it was 110 in both observed runs (the first observer run also printed `110`). The head hash differs per run, because payloads carry times.
   - **The GREEN run printed 8 stdout lines:** the verdict plus one `anchored:` line per card.
4. **Tree and branch:**
   - After the commit, `git -C <wt> status --porcelain` printed nothing (`status exit=0`; re-measured later, `wc -l` → `0`).
   - `git log --oneline origin/main..HEAD` → `124e2d97 test: essential journey 1 — a member reports a problem, walked as one story to a stranger's verified export (M-4, maker 4544)`.
   - Push: `git -C <wt> push -u origin claude/m4-j1-member-reports-4544` → `push exit=0`; remote line: ` * [new branch]        claude/m4-j1-member-reports-4544 -> claude/m4-j1-member-reports-4544`.
   - `git ls-remote origin refs/heads/claude/m4-j1-member-reports-4544` → `124e2d977e8b9afb8d1091456f8853e58ebd1ed0`.
   - Container: `docker ps -a --format '{{.Names}}' | grep -c "spine-intake-test-pg-4544$"` → `0` (removed by `db_util.stop_db()` in each module's tearDown).
5. **Every other figure** carries its command where it appears above. The sabotage table is copied from `<scratchpad>/4544/sabotage3.log`, whose last lines are `exit=0` (the driver's own exit) and the module's sha256 `179edb5a…`.

**Branch sha pushed: `124e2d977e8b9afb8d1091456f8853e58ebd1ed0`** on `claude/m4-j1-member-reports-4544`.

**Revert:** `git revert 124e2d977e8b9afb8d1091456f8853e58ebd1ed0`, or the revert of whatever sha the landing cherry-picks it to. It removes the module and restores the map's 131/125 counts together.

## What the brief asked that I did not do, and why

- **`python3 evals/statespec_shards.py` as a command:** not run. Its `main()` runs the whole spine-statespec suite (the oracle row), which the walls forbid. I used its `discover`/`partition`/`check_complete` instead (evidence 2).
- **"Prefer one long test method per leg-group":** I wrote one method for the whole story, not one per leg-group. Every beat is campus-wide, so a leg in its own test would be walked by another test's beat, and the final export must carry every leg. The ceiling this buys is marked `ponytail:` in the code: the first red leg hides the legs after it; the upgrade path is per-leg-group methods, each on its own tenant with its own export.
- **"archmap … expect unchanged":** it changed, because the map counts test files. I regenerated it and explained the diff (evidence 2).
- **The ledger:** not edited (the brief's wall); proposals above.
- **`evals/check_landing.py`:** not run. It is the landing's checker, needs a `Landing-Basis` the hand declares, and reads git from its cwd. I ran its check-5 guard function (`pii.non_fictional_pii`) over the added lines instead (evidence 1).

## Cost

- **Tokens:** about 418,600, by the session counter's "total_tokens left" (15,000,000 at my start; 14,581,417 at `2026-09-25T07:26:47Z`, before this report was written). That is the counter's remaining-budget figure, not a per-call meter.
- **Tool uses:** about 115, counted by hand from this transcript, not instrumented.
- **Wall time:** about 36 minutes to the last measurement, `2026-09-25T06:51:26Z` → `07:26:47Z` by `date -u`, plus the time to write this report.
- **Module runs on container 4544:** 1 failed first run and 1 green run while building; 2 observer runs; 29 sabotage runs (14 + 1 re-run of S7 + 14 final); 6 final green module runs.

## Open concerns

1. **An SMS emergency card appears to have no path to a terminal.** Only the web surface advances the overlay past `engaged`, and the handoff CAS refuses from `engaged`. This is from reading the code (`api/app.py:461`, `triage/release.py:55`), not asserted by this module. The ledger names the SMS seal as missing; I did not find the consequence named, so a door or the hand should confirm it.
2. **The export is the whole tenant chain.** A holder of Okafor's card's export reads every reporter's contact on the campus (`report.received`'s actor is the reporter). That is what is built, and the route answers only a witnessed seat. It is stated in the module's docstring and already in J-all.privacy's text.
3. **S12 survives this module** (defence in depth: the CHECK stands behind the statespec guard). I did not measure whether any other module catches the statespec half alone.
4. **Coupling by reuse.** The class binds `LivingLoop._sign_in`, `_authority` and `_skeptic`, and imports `_confident`, `_scripted_prompt`, `FakeWire` and the campus constants from `test_living_loop`. A change there changes this rehearsal. That is intended (no duplicate helpers), and a door should know it.
5. **The OpenSSL hedge applies.** This module's GREEN was measured on OpenSSL 3.6.3 only; CI's `ubuntu-latest` OpenSSL 3.0.x path is not verified by me (the hedge of doors 4506/4510, carried as could-not-verify).
6. **The unit lands in shard 6 of 6** at this tree's partition. Locally the module ran in `Ran 1 test in 26.819s`, plus its container start; I did not measure CI's cost.
7. **`origin/main` moved** to `8ca02dcf` during the work (records only, no overlap measured). The landing should cherry-pick onto the then-current main. The map's counts stay right unless another test module lands first; `test_archmap` would say so.

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/m4-j1-member-reports-MAKER-4544.md

---

## Cure for door 4550's refusal (B1) — appended 2026-09-25, last measurement 08:18:03Z

The door's report: `<scratchpad>/doors/m4-j1-member-reports-DOOR-4550.md`. I read it whole. The coordinator's brief for this cure: widen the assertion over every session-less read, narrow the words to that truth naming the declared posture (R3, C2-3, Q-13), fold in the door's measurements of my open concerns, change no product file, and add one new commit.

**B1, in the door's words.** "Leg ④'s refusal is narrower than the docstring claims, and the docstring's claim is false on the tip's served table." My assertion read only the census rows under `" /api/reports"`, while `GET /api/console/queue`, `…/cards/{card_id}/evidence` and `…/cards/{card_id}/notices` answer anyone. The door's plant D10, an unauthenticated `GET /api/console/reports/{report_id}`, left the module green: `exit=0 Ran 1 test in 30.290s OK`. The door was right; the fault was my words and my assertion's scope.

**What changed in the module** (the commit touches only this file; product, map and ledger untouched):
- **Leg ④ now claims only the member surface.** `/api/reports` has no route that reads a report back. The docstring, the comment and the assertion's message say that and no more. The message is "the member surface grew a route: a read-back door for a report, with no member session behind it".
- **A new block after BEAT 1.** Every session-less GET the app serves is taken from its own table: `_resolved()` rows whose dependant `_is_gated` says is ungated, both imported from `test_console_route_guard`.
  - The set is pinned to a literal `OPEN_READS` of 13 routes, measured on this tree: the 6 console reads (queue, evidence, notices, send-posture, oidc start, oidc callback), the intake safety posture, `GET /n/{token}`, `GET /healthz`, and FastAPI's four schema pages.
  - The SPA shell `GET /{spa_path:path}` exists only when `web/dist` is on disk, so it is set aside by name, with its reason in a comment.
  - A new session-less read turns the module red. D10 does, and so do S7 (ledger ungated) and S15 (export ungated).
- **Each open read is asked with her card and report ids**, with no session. The pins:
  - no open read's body contains any of the evening's four reporter contacts;
  - exactly one open read serves her words: `{"GET /api/console/queue"}`;
  - exactly two carry her ids: the queue, and the notices, which echo the card id;
  - the queue row's 20 field names, and her row's `report_id`, `source_channel`, `content_withheld` and `content_text` (her words, verbatim);
  - the evidence rows' 9 field names, and that they are U1–U8;
  - the one notice's 11 field names, and its `(state, owner_ref, recipient_count, approval)` = `("draft", seat-loop-desk, 4, None)`;
  - `…/ledger` and `…/export` answer 401 to no session. That is the door's A7: the export's gate is now asserted, not leaned on.
- **Where the pins come from.** I measured the field lists and the with-words/with-ids sets first, with a scratch probe (`<scratchpad>/4544/probe_open_reads.py`, never committed). The eight steps came from one measuring run: `AssertionError: Lists differ: ['u1', 'u2', 'u3', 'u4', 'u5', 'u6', 'u7', 'u8'] != []`, from the `STEPS_SEEN = []` placeholder. The pins record what the tree serves today. They are not a judgment that it is right: the posture is ruled (Q-13; `test_console_route_guard`'s RATIFIED_PUBLIC for the queue and evidence, DOCKETED_OPEN for the notices).
- **The docstring, folded from the door's advisories:**
  - It names the SMS dead end the journeys map records (`evidence/maps/journeys-2026-09-24.md`, "SMS: dead end", under J-1.distress's missing half), "named here, not asserted".
  - It names the walkable legs left out (A4): U3 abstention, the SMS reserved words (reply-only), and a web tripwire report the damper queues.
  - It names the stub window, `WINDOW`, standing for `window.py::assemble_window` (A5).
  - ①'s comment now says "a body claiming a tier" (A8).

**My open concerns, against what the door measured:**
- **Concern 1 was not new** (§3.6). The journeys map that J-1 already cites names the SMS dead end. It now sits in the J-1.distress row text below and in the docstring.
- **Concern 3 (S12).** By the door's measurement, S12 is caught elsewhere: `test_statespec` (7 failures), `test_overlay_release` (`test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE`, 1 error) and `test_console_holds` (`…THE_STORE_LETS_A_CARD_PAST_THEM`, 1 failure). `test_triage_exits` does not catch it. These are the door's runs, relayed, not mine.
- **Concern 2 (the export's reach):** the door's own measurement is folded into the J-all.privacy row below as the door's.

### Proposed ledger rows, re-proposed

These replace my earlier text for four rows. J-1, J-1.appeals and J-1.outsider stand as proposed above. No state moves. `<…>` is the door report's landed path.

```
| J-1.distress | journey | Failure path, distress (J1). Built: the tripwire (English and Spanish), the standing 911 line, the web deflection seal and the handoff hold. Missing: the retry ladder, the SMS deflection seal, ten lanes and SEC-5 — so an SMS tripwire card keeps `engaged` and can reach no terminal (the journeys map's "SMS: dead end"). M-4's rehearsal walks the built half from real reports: English on the web through the seal, the hold's refusal of a terminal and the handoff; Spanish by SMS to the reply's redirect | route:POST /api/reports/{report_id}/deflection-rendered; route:POST /api/console/cards/{card_id}/handoff-confirmed; packages.spine.intake.tripwire::tripwire_hit | tests/test_console_holds.py::Holds::test_THE_LOOP_CLOSES; tests/test_sms_inbound.py::SmsInbound::test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/u2e-sms-webhook-2026-09-24/DOOR-4455.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.ambiguity | journey | Failure path, ambiguity (J1, J2). U3's ambiguity or abstention lands in `triage_review`, and a human ratifies or routes by API; there is no screen. M-4's rehearsal walks the ambiguity half from a real report on a stub model's answer: `triage_review`, ratified by the route, carried on by the next beat's `ratified` organ; U3 abstention is not walked | route:POST /api/console/cards/{card_id}/ratify; organ:ratified | tests/test_triage_exits.py::TriageExits::test_the_ratify_route_REFUSES_without_a_witnessed_session; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.interrupted | journey | Failure path, interrupted session for a member (J1). There is no member session and no status door, so an interrupted member can only report again (G-A13-a). M-4's rehearsal witnesses that one path: the member surface `/api/reports` has no route that reads a report back, and a second report is a second card with the first unchanged. The console's aggregate reads are open by declared posture (Q-13): anyone holding her ids reads her words on the open queue, the mind's claims on her card and the draft about it; the ledger and the export answer only a witnessed seat (R3, C2-3) | — |  | n/a |  | RED |
| J-all.privacy | journey | Failure path, privacy boundaries (every journey). Built: RLS and the tenancy guard, the shield's read half, the no-echo refusals and the shred home (0124). Missing: an elevation producer. The export is the whole tenant chain. M-4's rehearsal walks J1's member-side boundaries from real reports: both intake doors refuse flat and echo nothing; the SMS receipt is the same to a stranger's number; every session-less read is enumerated and none names a reporter's contact, but the open queue serves each card's `report_id` and `content_text` (Q-13); the ledger and the export refuse a caller with no session. Door 4550 measured the gated export carrying, to any seat, each reporter's contact, SMS `endpoint_matched` and `tripwire.hit` | migration:0124_a_shreddable_home_for_ai_prose.sql; packages.spine.store.envelope::shred_envelope | tests/test_tenancy_guard.py::TenancyGuard::test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED; tests/test_notice_page.py::NoticePage::test_the_page_carries_NO_OTHER_PERSONS_ANYTHING; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/n2c-wire-in-2026-09-24/DOOR-4464.md; <M-4 J1 door report, at its landed path> | AMBER |
```

### Evidence

All runs: `SPINE_TEST_WORKER=4544 PYTHONPATH=<worktree> python3 -m unittest packages.spine.tests.<module>`, Python 3.14.3, OpenSSL 3.6.3. Each exit status was read on its own line, never through a pipe.

**1. Red first on the door's D10.** The plant is one hunk in `packages/spine/api/app.py`: `@app.get("/api/console/reports/{report_id}") def read_back(report_id: uuid.UUID) -> dict: return {"report_id": str(report_id)}`, inserted before `@app.post("/api/reports", …)`. That is my S6, one prefix over, as the door describes its D10. The door did not publish its hunk, so this is my reconstruction. Driver: `<scratchpad>/4544/sabotage_j1.py D10`. Failure, verbatim from `<scratchpad>/4544/out-D10.log`:
```
  File ".../packages/spine/tests/test_journey_1_member_reports.py", line 436, in test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG
    self.assertEqual(open_reads, OPEN_READS,
AssertionError: Items in the first set but not the second:
'GET /api/console/reports/{report_id}' : a session-less read was added or removed — say what it gives a holder of a member's ids
----------------------------------------------------------------------
Ran 1 test in 22.781s
```
The plant was restored: `restored sha256 3aad9168b05ef45b ✓`. That run was on the module's pre-rewrap bytes (`4c110043…`). The same plant on the final bytes is D10 in the table below: red at line 437, the same assertion.

**2. All 16 plants on the final bytes.**
- Module sha256 `55a369466402ccc8bc7d22097dd692a12813491f783519200d8e9b0fb66553c5`, recorded before and after the run (`<scratchpad>/4544/cure-sabotage.log`, first and last lines).
- The count: 16 plants = the 14 earlier ones + D10 + S15 (the export loses `Depends(require_operator)`). 15 red + 1 survived (S12, as before, and caught elsewhere per the door).
- Every file restored: each row ends `restored sha256 … ✓`, and the driver's own `exit=0`.

| σ | exit · test line · first assertion |
|---|---|
| S1 | 1 · 323 · `(200, {…admitted…}) != (422, {'detail': 'Invalid report input.'})` |
| S2 | 1 · 323 · `(422, {'detail': [{'type': 'extra_forbidden', …}]}) != (422, {'detail': 'Invalid report input.'})` |
| S3 | 1 · 355 · `'Your[15 chars]eived.' != '… call 911 or campus safety now.'` |
| S4 | 1 · 355 · `'… (on file) If this is an emergency…' != …` |
| S5 | 1 · 376 · `False is not true` |
| S6 | 1 · 388 · `['GET /api/reports/{report_id}', …] != ['POST /api/reports', …]` |
| S7 | 1 · 437 · set differs: `'GET /api/console/cards/{card_id}/ledger'` |
| S8 | 1 · 492 · `0 != 1` (`to_a_human`) |
| S9 | 1 · 513 · `{'routed': 0, 'drafted': 0, …} != {'routed': 1, 'drafted': 1, …}` |
| S10 | 1 · 537 · `200 != 409 : a deflection was sealed for a card that never had one` |
| S11 | 1 · 533 · `200 != 409 : a handoff was confirmed before the deflection was ever shown to her` |
| **S12** | **0 · OK — survived** |
| S13 | 1 · 611 · `('redirect.handoff_confirmed', 'human', 'dean-rivera') not found in […]` |
| S14 | 1 · 633 · `0 != 1 : GREEN: 7 anchored card(s); all 110 events covered …` |
| **D10** | 1 · 437 · set differs: `'GET /api/console/reports/{report_id}'` |
| S15 | 1 · 437 · set differs: `'GET /api/console/cards/{card_id}/export'` |

The three set items are quoted from `<scratchpad>/4544/out-{D10,S7,S15}.log`.

**3. Green after, on the same bytes** (`<scratchpad>/4544/cure-greens.status`):
- `test_journey_1_member_reports exit=0`: `Ran 1 test in 26.480s` / `OK`
- `test_full_loop_rehearsal exit=0`: `Ran 1 test in 23.497s` / `OK`
- `test_living_loop exit=0`: `Ran 20 tests in 49.609s` / `OK`
- `test_walk_join exit=0`: `Ran 1 test in 21.467s` / `OK`
- `test_tenancy_guard exit=0`: `Ran 11 tests in 22.102s` / `OK`
- `test_suite_integrity exit=0`: `Ran 6 tests in 28.195s` / `OK`

**The stranger, observed** (`show_stranger exit=0`, `Ran 1 test in 27.830s` / `OK`):
```
EXIT: 0
VERDICT: GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)
EXIT: 1
VERDICT: RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns
```
Both runs were `--ca …/ca.crt --head 110:86e1a0007f2cee33ffde8fc45d0451be6dc7b9c233d9d136637caef8d1472708`.

**Map and container:**
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. No new file, so the map is unchanged by the cure.
- `docker ps -a … | grep -c "spine-intake-test-pg-4544$"` → `0`.

**4. check_landing.**
- **Over this push's range:** `python3 evals/check_landing.py --base 124e2d97… --head 97bb1f45…` → exit 0, `check_landing: ✓ all five checks clean`:
  - sealed set ✓;
  - append-only ✓;
  - trailers ✓ (`97bb1f4 declares: unattended · rulings 89 99 · exchange/RULINGS_2026-09-24.md at 9cda421`);
  - digests ✓;
  - person-data ✓ (`clean over 126 added line(s) in 1 file(s)`).
- **Over the whole branch:** `--base 9cda4210… --head 97bb1f45…` → **exit 1, `✗ REFUSED — check(s) 3`**. The refused commit is `124e2d9`: "no landing-basis trailer". Every other check is clean, including person-data over 642 added lines in 2 files.
  - **That is my first commit's defect.** Sibling maker commits carry the basis trailer: `65ed4135` (M-4 j5, "Landing-Basis: unattended · rulings 89 99 · … at 9cda4210") and `27eca118` (U11i, cherry-picked to main unchanged). I missed it.
  - `124e2d97` is pushed, and I do not rewrite pushed history. The hand's landing (cut from main and cherry-picked) must carry the basis on that commit's content: for example `git cherry-pick -n 124e2d97 97bb1f45` committed once with the trailer, or a reworded pick. **I have not established that the hand will do this; it is flagged here.**
- **Disclosure: I amended one local commit.** The cure was first committed as `5b66db3e91d22e4d235baeee28bda6127f52c801`, without the trailer and never pushed. The remote still read `124e2d97` at that moment (`ls-remote` printed before the amend). I amended its message once, adding the `Landing-Basis` line into the trailer block, so this push would pass check 3. The tree is identical: `git diff --stat 5b66db3e 97bb1f45` printed nothing, exit 0. This is a local, unpublished change, stated so that no reader meets `5b66db3e` elsewhere and wonders.

**5. The commit and the push:**
- `git log --oneline 9cda4210..HEAD` →
  ```
  97bb1f45 test: journey 1's leg ④ says only what it proves — every session-less read enumerated, what each gives a holder of her ids pinned (door 4550 B1; maker 4544)
  124e2d97 test: essential journey 1 — a member reports a problem, walked as one story to a stranger's verified export (M-4, maker 4544)
  ```
- The push was gated on the checker's own exit status in the same command (`if [ $rc -eq 0 ]`): `push exit=0`. Remote line: `   124e2d97..97bb1f45  claude/m4-j1-member-reports-4544 -> claude/m4-j1-member-reports-4544`.
- `git ls-remote origin refs/heads/claude/m4-j1-member-reports-4544` → `97bb1f4558b44016c301417f55e0ae856a12e59f`.
- `git status --porcelain | wc -l` → `0`.

**Files changed by the cure commit** (`git diff --numstat HEAD~1..HEAD` on `5b66db3e`, tree-identical to `97bb1f45`): `packages/spine/tests/test_journey_1_member_reports.py` +126/−37. **At HEAD:** 640 lines, sha256 `55a369466402ccc8`. **Branch total over `9cda4210..HEAD`:** module +640/−0, `ARCHITECTURE_MAP.md` +2/−1 (unchanged by the cure).

**Branch sha pushed: `97bb1f4558b44016c301417f55e0ae856a12e59f`.**

**Revert:**
- `git revert 97bb1f4558b44016c301417f55e0ae856a12e59f` removes the cure alone, restoring the refused words.
- `git revert 97bb1f45 124e2d97` removes the whole unit (module and map), or revert whatever the landing cherry-picks them to.

### What the door raised that this cure does not do, and why

- **A1–A3 (S12, D6, D3):** out of this module's claims.
  - S12 is caught elsewhere (the door's runs).
  - D6 (the verifier's head check) belongs to `test_third_party_verifier`: not run by me, and not run by the door under D6.
  - D3 (expiry) lies outside a journey that sends nothing.
- **A9 (six `report.stale_escalated` and six `understand.abstained` events in the chain that the story does not narrate):** I did not trace them, so the docstring does not explain them; not established.
- **A10:** the door's own disclosure; nothing for me to do.
- **Concern 1's qualification** (the unauthenticated render route could seal a false `surface: member_web` deflection on an SMS card, by `report_id` taken from the open queue): read from code by the door, and not driven by me. It is a product finding for J-1.distress, owed to the hand. I did not change the product.

### Cost of the cure

- **Tokens:** about 73,000. The counter read 14,565,258 when the coordinator's message arrived and 14,492,297 at `08:18:03Z`. That is the remaining-budget figure, not a per-call meter.
- **Tool uses:** about 40, counted by hand from this transcript.
- **Wall time:** the start was not read from a clock. The first measured moment is the probe's database timestamp, `2026-09-25T08:00:05Z`; the last measurement is `08:18:03Z`.
- **Module runs on container 4544:** 1 probe, 1 measuring run (red on the placeholder), 1 green, 2 D10 runs, 16 plants, and 7 greens (6 modules plus the observer).

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/m4-j1-member-reports-MAKER-4544.md

---

## Cure for door 4550's second refusal (B2) — appended 2026-09-25, last measurement 11:04:47Z

I read the door's new dated section whole (`<scratchpad>/doors/m4-j1-member-reports-DOOR-4550.md`, "Re-check of the cure, tip 97bb1f45"). It found B1 cured (D10 red at `:437`) and refused on **B2**, in its words: "the words claim every session-less read, and the assertion covers GETs only." Its plant D11c, a new session-less `POST /webhooks/reporter/{report_id}` returning her contact, left the module green (`Ran 1 test in 24.822s OK`). So did its D12b, a session-less `POST /api/intake/reports/{report_id}` returning her words (`Ran 1 test in 25.923s OK`). The door was right. My re-proposed J-all.privacy row carried the same overstatement.

**What changed in the module** (one new commit, a fast-forward of `97bb1f45`; the module only; the map is unmoved, per `archmap --check` exit 0; no product file):
- **The pinned set.** `SESSIONLESS` pins every session-less route of every method, by method and path, from the app's own table: `_resolved()` rows that `_is_gated` calls ungated. That is 19 = 13 GETs + 6 POSTs.
  - The GETs are round two's thirteen.
  - The POSTs: `POST /api/reports`, `POST /api/reports/{report_id}/deflection-rendered`, `POST /webhooks/sms/inbound`, `POST /webhooks/email/events`, `POST /api/console/session/login`, `POST /api/console/session/logout`. These are the door's six, which it measured at the tip.
  - The SPA shell `GET /{spa_path:path}` is still set aside by name; it is mounted only with a web build.
- **Red by membership.** A new session-less route of any method turns the module red by set membership, without being called. D11c, D12b and D10 each now fail at that one assertion (line 453).
- **The GETs are still asked** with her card and report ids, and serve what is pinned, exactly as round two did.
- **The words now say exactly that**, in the docstring, the table row, the comment and the message:
  - the session-less routes are pinned by method and path, so no other session-less route exists without the module going red;
  - the GETs are asked with her ids and serve what is pinned;
  - the member's two doors and the render seal have their answers pinned in legs ①–⑥;
  - the seat's sign-in and sign-out and the mail provider's callback are not probed for what they return, "and for those three the pin sees a new or removed route, never a changed answer". The door named that limit.
- **A11 (the posture citations).**
  - The ledger's gate is now cited as "gated 2026-08-27 on the R3 and C2-3 precedent" (`console_api.py:872-879`), and the export's as C2-3. My "R3 and C2-3 gated the two that name people" is gone.
  - The docstring says the queue "needs no ids" and serves every card's words beside its card and report ids.
  - `console_api.py`'s stale header (`:14-21`, which still lists the ledger as open) is a product docstring. I left it untouched: owed to the hand.
- **A12 (the SMS dead end).** The docstring now says "reaches no terminal by any lawful path". It adds the door's read-only note that the session-less render route, keyed by a `report_id` the open queue serves, could advance an SMS card and seal a false `surface: member_web` deflection: "Not a lawful path, and not driven here."

### Proposed ledger rows, re-stated verbatim

These are the rows this unit proposes now. The four below replace every earlier version of themselves in this report. J-1, J-1.appeals and J-1.outsider stand as first proposed. No state moves. `<…>` is the door report's landed path. The door's A13 applies: these rows were not checked against main's new `test_capability_ledger` rules 21–24 (`d96e4277`), and neither did I check them.

```
| J-1.distress | journey | Failure path, distress (J1). Built: the tripwire (English and Spanish), the standing 911 line, the web deflection seal and the handoff hold. Missing: the retry ladder, the SMS deflection seal, ten lanes and SEC-5 — so an SMS tripwire card keeps `engaged` and can reach no terminal by any lawful path (the journeys map's "SMS: dead end"); door 4550 read, and did not drive, that the session-less render route, keyed by a `report_id` the open queue serves, could advance one and seal a false `surface: member_web` deflection. M-4's rehearsal walks the built half from real reports: English on the web through the seal, the hold's refusal of a terminal and the handoff; Spanish by SMS to the reply's redirect | route:POST /api/reports/{report_id}/deflection-rendered; route:POST /api/console/cards/{card_id}/handoff-confirmed; packages.spine.intake.tripwire::tripwire_hit | tests/test_console_holds.py::Holds::test_THE_LOOP_CLOSES; tests/test_sms_inbound.py::SmsInbound::test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/u2e-sms-webhook-2026-09-24/DOOR-4455.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.ambiguity | journey | Failure path, ambiguity (J1, J2). U3's ambiguity or abstention lands in `triage_review`, and a human ratifies or routes by API; there is no screen. M-4's rehearsal walks the ambiguity half from a real report on a stub model's answer: `triage_review`, ratified by the route, carried on by the next beat's `ratified` organ; U3 abstention is not walked | route:POST /api/console/cards/{card_id}/ratify; organ:ratified | tests/test_triage_exits.py::TriageExits::test_the_ratify_route_REFUSES_without_a_witnessed_session; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.interrupted | journey | Failure path, interrupted session for a member (J1). There is no member session and no status door, so an interrupted member can only report again (G-A13-a). M-4's rehearsal witnesses that one path: the member surface `/api/reports` has no route that reads a report back, and a second report is a second card with the first unchanged. The console's aggregate reads are open by declared posture (Q-13): the open queue answers anyone, with no ids, with every card's words beside its card and report ids; the evidence and the notices answer anyone holding a card id; the ledger (the founder's ruling of 2026-08-27, on the R3 and C2-3 precedent) and the export (C2-3) answer only a witnessed seat | — |  | n/a |  | RED |
| J-all.privacy | journey | Failure path, privacy boundaries (every journey). Built: RLS and the tenancy guard, the shield's read half, the no-echo refusals and the shred home (0124). Missing: an elevation producer. The export is the whole tenant chain. M-4's rehearsal walks J1's member-side boundaries from real reports: both intake doors refuse flat and echo nothing; the SMS receipt is the same to a stranger's number; the app's session-less routes are pinned by method and path, so no other session-less route exists; the GETs among them are asked with a member's ids, none names a reporter's contact, and only the open queue serves her words (it serves every card's `report_id` and `content_text`, Q-13); of the session-less POSTs, the member's two doors and the render seal have their answers pinned, while sign-in, sign-out and the mail provider's callback are not probed for what they return; the ledger and the export refuse a caller with no session. Door 4550 measured the gated export carrying, to any seat, each reporter's contact, SMS `endpoint_matched` and `tripwire.hit` | migration:0124_a_shreddable_home_for_ai_prose.sql; packages.spine.store.envelope::shred_envelope | tests/test_tenancy_guard.py::TenancyGuard::test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED; tests/test_notice_page.py::NoticePage::test_the_page_carries_NO_OTHER_PERSONS_ANYTHING; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/n2c-wire-in-2026-09-24/DOOR-4464.md; <M-4 J1 door report, at its landed path> | AMBER |
```

### Evidence

All runs: `SPINE_TEST_WORKER=4544 PYTHONPATH=<worktree> python3 -m unittest packages.spine.tests.<module>`, Python 3.14.3, OpenSSL 3.6.3. Each exit status was read on its own line, never through a pipe.

**1. Red first on the door's D11c, D12b and D10.**
- **The hunks are the door's own**, copied into my driver `<scratchpad>/4544/sabotage_j1.py` with attribution. A byte comparison of the old/new pairs against the door's driver `<scratchpad>/4550/sab4550b.py` printed:
  - `D10 identical to the door's hunk: True`
  - `D11c identical to the door's hunk: True`
  - `D12b identical to the door's hunk: True`
- **Run on the final module bytes**, sha256 `b4c8da0ee4c5eb90cce3e1b4a9ed8f26d2f69d02fc5dab9c8af23836f4820fa2` (`<scratchpad>/4544/b2-red.log`). Failures, verbatim from `out-D11c.log`, `out-D12b.log` and `out-D10.log`:
```
== D11c
  File ".../packages/spine/tests/test_journey_1_member_reports.py", line 453, in test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG
    self.assertEqual(sessionless, SESSIONLESS,
AssertionError: Items in the first set but not the second:
'POST /webhooks/reporter/{report_id}' : a session-less route was added or removed — say what it gives a holder of a member's ids
Ran 1 test in 26.871s
== D12b
AssertionError: Items in the first set but not the second:
'POST /api/intake/reports/{report_id}' : a session-less route was added or removed — say what it gives a holder of a member's ids
Ran 1 test in 24.118s
== D10
AssertionError: Items in the first set but not the second:
'GET /api/console/reports/{report_id}' : a session-less route was added or removed — say what it gives a holder of a member's ids
Ran 1 test in 25.496s
```
- **Restored:** each plant ends `restored sha256 3aad9168b05ef45b ✓` (app.py), and the driver's own `exit=0`.

**2. All 18 plants on the same final bytes** (`<scratchpad>/4544/b2-plants.log`; the module sha256 `b4c8da0e…` was recorded before and after the run).
- The count: 18 = round two's 16 + D11c + D12b. 17 red + 1 survived (S12, caught elsewhere per the door's round one).
- `grep -c "restored sha256 .* ✓"` → `18`, and the driver's `exit=0`.
- The census plants (S7, D10, S15, D11c, D12b) all fail at line 453. The rest fail where round two's table says, shifted by this commit's lines: S1/S2 at 338, S3/S4 at 370, S5 at 391, S6 at 403, S8 at 508, S9 at 529, S10 at 553, S11 at 549, S13 at 627, S14 at 649.

**3. Green after, on the same bytes, with every plant restored** (`<scratchpad>/4544/b2-greens.status`):
- `test_journey_1_member_reports exit=0`: `Ran 1 test in 28.396s` / `OK`
- `test_full_loop_rehearsal exit=0`: `Ran 1 test in 26.834s` / `OK`
- `test_living_loop exit=0`: `Ran 20 tests in 52.183s` / `OK`
- `test_walk_join exit=0`: `Ran 1 test in 22.807s` / `OK`
- `test_tenancy_guard exit=0`: `Ran 11 tests in 27.889s` / `OK`
- `test_suite_integrity exit=0`: `Ran 6 tests in 28.644s` / `OK`

**The stranger, observed** (`show_stranger exit=0`, `Ran 1 test in 24.928s` / `OK`), both runs `--head 110:a5928af2eb7cc2da5dc06a860bfacc9ee83900c2139895b7b3be61fd624a7210`:
```
EXIT: 0
VERDICT: GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)
EXIT: 1
VERDICT: RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns
```

**Map and container:**
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- `docker ps -a … | grep -c "spine-intake-test-pg-4544$"` → `0`.

**4. check_landing over the range.**
- `python3 evals/check_landing.py --base 97bb1f45… --head b29ca96a…` → exit 0, `check_landing: ✓ all five checks clean`:
  - sealed set ✓;
  - append-only ✓;
  - trailers ✓ (`b29ca96 declares: unattended · rulings 89 99 · exchange/RULINGS_2026-09-24.md at 9cda421`);
  - digests ✓;
  - person-data ✓ (`clean over 48 added line(s) in 1 file(s)`).
- **The first commit's missing trailer still stands.** Round two's note is unchanged: over `9cda4210..HEAD` the checker refuses check 3 on `124e2d97` only (measured in round two). The landing's cherry-pick must carry the basis for that commit's content.

**5. The commit and the push.**
- **Commit:** `b29ca96a46dd8436d2f9a6fed1924f9cc5127583`.
  - A fast-forward: `git merge-base --is-ancestor 97bb1f45 HEAD` → 0.
  - `Landing-Basis`, `Co-Authored-By` and `Claude-Session` are contiguous in the trailer block. The session line is this session's, per its attribution notice.
- **Files:** `git diff --numstat HEAD~1..HEAD` → `48 32 packages/spine/tests/test_journey_1_member_reports.py`. At HEAD the module is 656 lines, sha256 `b4c8da0ee4c5eb90`. Branch total over `9cda4210..HEAD`: module +656/−0, `ARCHITECTURE_MAP.md` +2/−1.
- **Push:** gated on the checker's own exit status in the same command. `push exit=0`, remote line: `   97bb1f45..b29ca96a  claude/m4-j1-member-reports-4544 -> claude/m4-j1-member-reports-4544`.
- **Remote:** `git ls-remote origin refs/heads/claude/m4-j1-member-reports-4544` → `b29ca96a46dd8436d2f9a6fed1924f9cc5127583`.
- **Log:** `git log --oneline 9cda4210..HEAD` → `b29ca96a`, `97bb1f45`, `124e2d97`.
- **Tree:** `git status --porcelain | wc -l` → `0`.

**Branch sha pushed: `b29ca96a46dd8436d2f9a6fed1924f9cc5127583`.**

**Revert:**
- `git revert b29ca96a46dd8436d2f9a6fed1924f9cc5127583` removes this cure alone.
- `git revert b29ca96a 97bb1f45 124e2d97` removes the whole unit (module and map).

### What this cure does not do

- **A changed answer from an existing session-less POST.** The pin cannot see one: for example, an SMS reply that began echoing a prior report, or a sign-in answer that grew a field. The member's two doors and the render seal are pinned exactly in ①–⑥. Sign-in, sign-out and the email callback are not probed for what they return. Both halves are said so in the docstring and the J-all.privacy row.
- **A13's rows against `d96e4277`'s rules 21–24:** not checked, by me or by the door.
- **A1–A3 and A9:** stand as round two said. A9's twelve unnarrated events are not traced.
- **A11's product half,** `console_api.py`'s stale header: not mine, owed to the hand.

### Cost of this cure

- **Tokens:** about 32,000. The counter read 14,481,958 when the coordinator's message arrived and 14,449,668 at `11:04:47Z`, the remaining-budget figure.
- **Tool uses:** about 22, counted by hand.
- **Wall time:** the start was not read from a clock; `11:04:47Z` is the last measurement.
- **Module runs on container 4544:** 1 green, 3 red-first plants, 18 plants, and 7 greens (6 modules plus the observer).

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/m4-j1-member-reports-MAKER-4544.md

---

## Cure for door 4550's third refusal (B3) — appended 2026-09-25, last measurement 11:45:33Z

I read the door's "Third check, tip b29ca96a" section whole. It found B2 cured as to its plants: D11c, D12b and a new PUT/DELETE route D13 all red at `:453`. It refused on **B3**, in its words: "The cure's session-less clause is again wider than its pin." Three shapes left the module green, and the door live-probed each serving her words with no session. The door's probe lines are copied below; I did not re-run its probes:
- **D14**, an OPTIONS-only route: `OPTIONS /api/intake/reports/{report_id} -> 200 · words served: True`, and the census rows at that stem were `[]`.
- **D15**, an opaque ASGI mount at `/exports`: `GET /exports/{report_id} -> 200 · words served: True`, and the census refusals were `['/exports']`.
- **D16b**, a GET catch-all under the SPA shell's key, placed above the mount call: `GET /status/{report_id} -> 200 · words served: True`.

The door was right. My words ("no other session-less route exists") claimed more than the census reaches.

**What changed, taking the door's bounded cure exactly.** One new commit, a fast-forward of `b29ca96a`, with the trailer. The module only. The map is untouched, per A16: the landing regenerates it. No product file changed.
- **(1) The words now state the census's reach, once**, in the docstring's refusal-first paragraph, the comments and the messages:
  - every session-less route that the route guard's census classifies is pinned by method and path. That is `_resolved()`'s rows, over every method but HEAD and OPTIONS, which its `verbs()` drops;
  - an OPTIONS- or HEAD-only route is not seen. That is "a blindness of the shared census named and not fixed (door 4550's A15)";
  - opaque mounts are listed apart, and none is allowed but the console build's `/assets`, whose contents are not seen;
  - the SPA shell's key is counted against the build and otherwise set aside by name.

  **Leg ④ is narrowed the same way**, since it also reads the census: "the route census finds no route under the member surface … that reads a report back". So is ⑦: "no route in the census offers one".

  **A18 is taken in the words:** the web receipt is "pinned by its disposition, redirect flag and ids", not whole. The SMS reply and the render answers are pinned whole.
- **(2) The two teeth:**
  - `[path for path, _ in _resolved()[1]] == (["/assets"] if app.CONSOLE_DIST.is_dir() else [])`, with the message "an opaque mount the census cannot see into".
  - `sessionless.count("GET /{spa_path:path}") == int(app.CONSOLE_DIST.is_dir())`, with the message "a route under the SPA shell's key that the console build did not mount". It is a count, not a presence test, so a second route under that key should also be seen when a build is present. **That case was not driven:** this tree has no `web/dist`.

### The door's seven plants, and two more, on the final bytes

The hunks are the door's own. D10, D11c and D12b were byte-compared in round three (all `True`). D13, D14, D15, D16b, D16 and D17 are loaded from its `<scratchpad>/4550/sab4550c.py` by exec'ing its header, so they are its bytes by construction. Driver: `<scratchpad>/4544/sabotage_j1.py`. Module sha256 `519b096d848cef34dbbb48110c4b57f32956df01549e40f562b0dd1f02a122e0`, recorded before and after (`b3-plants.log`).

| plant | result on the module | what the narrowed words say |
|---|---|---|
| **D10** session-less `GET /api/console/reports/{report_id}` | **red** · `:476` · set differs: `'GET /api/console/reports/{report_id}'` | inside the pin |
| **D11c** session-less `POST /webhooks/reporter/{report_id}` → her contact | **red** · `:476` · set differs: `'POST /webhooks/reporter/{report_id}'` | inside the pin |
| **D12b** session-less `POST /api/intake/reports/{report_id}` → her words | **red** · `:476` · set differs: `'POST /api/intake/reports/{report_id}'` | inside the pin |
| **D13** PUT and DELETE at `/webhooks/reports/{report_id}` | **red** · `:476` · set differs: `'PUT /webhooks/reports/{report_id}'`, `'DELETE /webhooks/reports/{report_id}'` | inside the pin |
| **D14** OPTIONS-only at `/api/intake/reports/{report_id}` | **green**, `exit=0 OK` | **outside the pin, named.** The census's `verbs()` drops OPTIONS; the blindness belongs to the shared census (A15). Door's probe: `-> 200 · words served: True` |
| **D15** opaque ASGI mount at `/exports` | **red** · `:466` · `Lists differ: ['/exports'] != [] : an opaque mount the census cannot see into` | the new tooth; mounts beyond `/assets` are refused, but no mount's contents are seen |
| **D16b** GET catch-all under the SPA key, above the mount call | **red** · `:472` · `1 != 0 : a route under the SPA shell's key that the console build did not mount` | the new tooth |
| D16 (extra) the same catch-all, registered last | **red** · `:472` · the same assertion | the new tooth; `test_health_seam` also catches it, per the door |
| D17 (extra) OPTIONS-only at `/api/console/reports/{report_id}` | **green**, `exit=0 OK` | outside the pin, named (A15). Door's probe: `-> 200 · words served: True`; the route guard also stays green |

**Red first, on D15 and D16b, with the teeth.** Failures verbatim from `out-D15.log` and `out-D16b.log`, first run in `b3-red.log` on the same bytes:
```
== D15
  File ".../test_journey_1_member_reports.py", line 466, in test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG
    self.assertEqual([path for path, _ in opaque],
                     ["/assets"] if build else [],
                     "an opaque mount the census cannot see into")
AssertionError: Lists differ: ['/exports'] != []
- ['/exports']
+ [] : an opaque mount the census cannot see into
Ran 1 test in 28.753s
== D16b
  File ".../test_journey_1_member_reports.py", line 472, in test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG
    self.assertEqual(sessionless.count("GET /{spa_path:path}"),
                     int(build), "a route under the SPA shell's key "
                                 "that the console build did not mount")
AssertionError: 1 != 0 : a route under the SPA shell's key that the console build did not mount
Ran 1 test in 28.739s
```

**All 24 plants on the final bytes:** 21 red + 3 green.
- **Green:** S12 (caught elsewhere, per the door's round one), and D14 and D17 (OPTIONS-only, named outside the pin).
- **Red:** everything else. S1–S11 and S13–S14 fail where round three's table says, shifted by this commit's lines. S7, S15, D10, D11c, D12b and D13 all fail at `:476`.
- **Restored:** `grep -c "restored sha256 .* ✓"` → `24`, and the driver's `exit=0`.

### Green after, with every plant restored (`b3-greens.status`)

- `test_journey_1_member_reports exit=0`: `Ran 1 test in 34.840s` / `OK`
- `test_full_loop_rehearsal exit=0`: `Ran 1 test in 27.446s` / `OK`
- `test_living_loop exit=0`: `Ran 20 tests in 53.649s` / `OK`
- `test_walk_join exit=0`: `Ran 1 test in 27.317s` / `OK`
- `test_tenancy_guard exit=0`: `Ran 11 tests in 26.103s` / `OK`
- `test_suite_integrity exit=0`: `Ran 6 tests in 28.783s` / `OK`

**The stranger** (`show_stranger exit=0`, `Ran 1 test in 33.543s` / `OK`), both runs `--head 110:e3c3f05db5e52a534b68a6afaaae2f2cf5d40aade0c2302f7bfdd177bbd6a95d`:
- `EXIT: 0`, `VERDICT: GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)`;
- `EXIT: 1`, `VERDICT: RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns`.

**Map and container:**
- `python3 tools/archmap.py --check` → `byte-equal to regeneration`, exit 0, on this branch's tree.
- `git diff --stat -- ARCHITECTURE_MAP.md` before the commit → nothing.
- No container `spine-intake-test-pg-4544` remains (`grep -c` → 0).

### check_landing, the commit, the push

- **check_landing:** `python3 evals/check_landing.py --base b29ca96a… --head 706582f5…` → exit 0, `check_landing: ✓ all five checks clean`:
  - sealed ✓;
  - append-only ✓;
  - trailers ✓ (`706582f declares: unattended · rulings 89 99 · exchange/RULINGS_2026-09-24.md at 9cda421`);
  - digests ✓;
  - person-data ✓ (`clean over 75 added line(s) in 1 file(s)`).
- **Commit:** `706582f569b80c00e38d13674971527a4ae9c400`. A fast-forward: `merge-base --is-ancestor b29ca96a HEAD` → 0. `git diff --numstat HEAD~1..HEAD` → `75 50 packages/spine/tests/test_journey_1_member_reports.py`. At HEAD the module is 681 lines, sha256 `519b096d848cef34`.
- **Branch over `9cda4210..HEAD`:** module +681/−0, `ARCHITECTURE_MAP.md` +2/−1 (from `124e2d97`, untouched since).
- **Push:** gated on the checker's exit status in the same command. `push exit=0`, remote line: `   b29ca96a..706582f5  claude/m4-j1-member-reports-4544 -> claude/m4-j1-member-reports-4544`.
- **Remote:** `git ls-remote origin refs/heads/claude/m4-j1-member-reports-4544` → `706582f569b80c00e38d13674971527a4ae9c400`. `git status --porcelain | wc -l` → `0`.

**Branch sha pushed: `706582f569b80c00e38d13674971527a4ae9c400`.**

**Revert:**
- `git revert 706582f569b80c00e38d13674971527a4ae9c400` removes this cure alone.
- The whole unit: `git revert 706582f5 b29ca96a 97bb1f45 124e2d97`.

**For the landing (A16, the door's measurement, not re-run by me):** `origin/main` is `94a280e3`, and a merge of this branch conflicts in `ARCHITECTURE_MAP.md`. The landing must regenerate the map (`python3 tools/archmap.py > ARCHITECTURE_MAP.md`) rather than take `124e2d97`'s map hunk. `124e2d97`'s missing `Landing-Basis` still stands (round two), so the landing's pick must carry the basis.

### Proposed ledger rows, restated verbatim

These replace every earlier version of themselves in this report. J-1, J-1.outsider and J-1.distress stand as last proposed; the distress row is repeated below for completeness. J-1.appeals is narrowed the same way ("no served route" → "no route the route census classifies"). No state moves. `<…>` is the door report's landed path. None of these rows were checked against `test_capability_ledger` at `94a280e3`, by me or by the door.

```
| J-1.distress | journey | Failure path, distress (J1). Built: the tripwire (English and Spanish), the standing 911 line, the web deflection seal and the handoff hold. Missing: the retry ladder, the SMS deflection seal, ten lanes and SEC-5 — so an SMS tripwire card keeps `engaged` and can reach no terminal by any lawful path (the journeys map's "SMS: dead end"); door 4550 read, and did not drive, that the session-less render route, keyed by a `report_id` the open queue serves, could advance one and seal a false `surface: member_web` deflection. M-4's rehearsal walks the built half from real reports: English on the web through the seal, the hold's refusal of a terminal and the handoff; Spanish by SMS to the reply's redirect | route:POST /api/reports/{report_id}/deflection-rendered; route:POST /api/console/cards/{card_id}/handoff-confirmed; packages.spine.intake.tripwire::tripwire_hit | tests/test_console_holds.py::Holds::test_THE_LOOP_CLOSES; tests/test_sms_inbound.py::SmsInbound::test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/u2e-sms-webhook-2026-09-24/DOOR-4455.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.ambiguity | journey | Failure path, ambiguity (J1, J2). U3's ambiguity or abstention lands in `triage_review`, and a human ratifies or routes by API; there is no screen. M-4's rehearsal walks the ambiguity half from a real report on a stub model's answer: `triage_review`, ratified by the route, carried on by the next beat's `ratified` organ; U3 abstention is not walked | route:POST /api/console/cards/{card_id}/ratify; organ:ratified | tests/test_triage_exits.py::TriageExits::test_the_ratify_route_REFUSES_without_a_witnessed_session; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <M-4 J1 door report, at its landed path> | AMBER |
| J-1.interrupted | journey | Failure path, interrupted session for a member (J1). There is no member session and no status door, so an interrupted member can only report again (G-A13-a). M-4's rehearsal witnesses that one path: the route census (the route guard's `_resolved()`, every method but HEAD and OPTIONS) finds no route under the member surface `/api/reports` that reads a report back, and a second report is a second card with the first unchanged. The console's aggregate reads are open by declared posture (Q-13): the open queue answers anyone, with no ids, with every card's words beside its card and report ids; the evidence and the notices answer anyone holding a card id; the ledger (the founder's ruling of 2026-08-27, on the R3 and C2-3 precedent) and the export (C2-3) answer only a witnessed seat | — |  | n/a |  | RED |
| J-1.appeals | journey | Failure path, appeals (J1, J5). The appeal table cannot be removed (0004, 0112), but nothing produces an appeal (AC-13). M-4's rehearsal witnesses the absence: no route the route census classifies offers one, zero rows after a not-campus verdict, and 0112's refusal of TRUNCATE | — |  | n/a |  | RED |
| J-all.privacy | journey | Failure path, privacy boundaries (every journey). Built: RLS and the tenancy guard, the shield's read half, the no-echo refusals and the shred home (0124). Missing: an elevation producer. The export is the whole tenant chain. M-4's rehearsal walks J1's member-side boundaries from real reports: both intake doors refuse flat and echo nothing; the SMS receipt is the same to a stranger's number; every session-less route the route guard's census classifies (its `_resolved()` rows, every method but HEAD and OPTIONS) is pinned by method and path, the census's opaque mounts must be none but the console build's `/assets`, and the SPA shell's key must be the build's alone; an OPTIONS- or HEAD-only route and the contents of a mount are not seen (the shared census's blindness, door 4550's A15, named and not fixed); the pinned GETs are asked with a member's ids, none names a reporter's contact, and only the open queue serves her words (it serves every card's `report_id` and `content_text`, Q-13); of the pinned POSTs, the member's two doors and the render seal have their answers pinned (the web receipt by its fields, the SMS reply and the render answers whole), while sign-in, sign-out and the mail provider's callback are not probed for what they return; the ledger and the export refuse a caller with no session. Door 4550 measured the gated export carrying, to any seat, each reporter's contact, SMS `endpoint_matched` and `tripwire.hit` | migration:0124_a_shreddable_home_for_ai_prose.sql; packages.spine.store.envelope::shred_envelope | tests/test_tenancy_guard.py::TenancyGuard::test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED; tests/test_notice_page.py::NoticePage::test_the_page_carries_NO_OTHER_PERSONS_ANYTHING; tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/n2c-wire-in-2026-09-24/DOOR-4464.md; <M-4 J1 door report, at its landed path> | AMBER |
```

### What this cure does not do

- **The HEAD/OPTIONS blindness (A15)** is the shared census's, in `test_console_route_guard.verbs()`. Every consumer of `_resolved()` shares it: the route guard, this module, and `test_capability_ledger`. Fixing it is a checker change for the hand to dispatch. D14 and D17 stay green here, and are named.
- **What is inside a mount** (the build's `/assets`, or any allowed mount) is not seen. Only a new mount is refused.
- **A changed answer from an existing pinned POST** (sign-in, sign-out, the email callback) is not seen, as round three said.
- **A1–A3, A9, and A11's product half** (`console_api.py`'s stale header) stand as before.

### Cost of this cure

- **Tokens:** about 32,000. The counter read 14,440,814 when the coordinator's message arrived and 14,408,077 at the last measurement, `11:45:33Z`. That is the remaining-budget figure, not a per-call meter.
- **Tool uses:** about 20, counted by hand.
- **Module runs on container 4544:** 1 green, 2 red-first plants, 24 plants, and 7 greens (6 modules plus the observer).

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/m4-j1-member-reports-MAKER-4544.md
