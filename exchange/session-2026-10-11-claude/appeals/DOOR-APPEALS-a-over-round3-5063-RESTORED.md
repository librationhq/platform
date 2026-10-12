*RESTORED at 13:18 IST, 2026-10-12, by the orchestrating hand from door 5063's own sub-agent transcript (its first SubagentHandback, extracted by scratchpad/handback_n.py <output> 1). This is door 5063's FIRST read — the ordinary door over the appeals' round 3, `8a8d15817..d099d4a21` on `claude/appeals-4976` — first saved at 01:31 IST as `DOOR-APPEALS-a-r3-5063.md` (named by the appeals' round) and OVERWRITTEN by the hand at 07:12 IST when door 5063's own round 3 (over 5a) was saved under the same name. The overwrite was found by maker 4976's round-5b question and is recorded in STATE-2026-10-11.md at 13:18; the register's entry-33 round-4 citation of `DOOR-APPEALS-a-r3-5063.md` for this report was right when written and now points here. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063: ordinary door over round 3 of the appeals unit (`8a8d15817..d099d4a21`, branch `claude/appeals-4976`)

I am worker 5063 and I built none of this. I worked report-only. I wrote nothing in W, H or any repository, fetched nothing, pushed nothing and ran no gate. All times are IST from `date`. I started at 00:42:44 and finished at 01:28:16 on Mon Oct 12 2026.

**Verdict: REFUSED, on two blocking findings.** The cure for 5050's B1 holds. A new emergency path does not:
- **B1.** Since `fcc922db1`, one receipt plus emergency words writes permanent appeal rows without limit. Round 2 collapsed the same burst to one row.
- **B2.** The new member page drops the server's emergency redirect on a contest, and the card it holds is never found or paged.

## Measured opening and close

- **W's HEAD:** `d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce` on `claude/appeals-4976` at 00:42:44, and the same at 01:28:16.
- **W's porcelain:** empty at the start. `status --porcelain --ignored` printed 0 lines at 00:58 and 0 at 01:28.
- **Containers:**
  - `grep -c 5063` gave 0 at the start.
  - Five other workers' containers were present (…-5059, …-5061, …-4956, …-1019, …-732). I touched none of them.
  - test_paging, and my last drive, left `spine-intake-test-pg-5063`. I removed only that one (`docker rm -f -v`), and the count at the end was 0.
- **The export:**
  - `git -C W archive d099d4a21 -- . ':(exclude)sheets' ':(exclude)exchange/founder-lane' ':(exclude)exchange/sealed-lane' ':(exclude,glob)**/*DOSSIER*' ':(exclude,glob)crucible/ANSWERS*' ':(exclude,glob)**/.env'` exited 0, with 0 walled names in the tar. It held 1,759 files.
  - I took a sha256 manifest of it. `shasum -c` after every sabotage showed 0 non-OK files and 0 `__pycache__` directories.
  - Every sabotage was restored with `git show d099d4a21:<path>`, and `cmp` gave rc=0 each time.
  - For one comparison I also exported round 2's `packages db` at `8a8d15817`.
  - `/private/tmp/claude-501/5063` was deleted at the end (`ls`: "No such file or directory").
- **Disclosures:**
  - `npm ci` downloaded the locked packages from the registry. The brief names that step.
  - Drive scripts ran as `python3 -P -E -B`, from a separate scratch directory with the export on `sys.path`, because fastapi lives in the user site.
  - test_fictional_register ran against W as the brief says. It reads every tracked file, walled ones included, by program. I read only its `Ran`/`OK` lines.
  - No search of mine printed a walled line.
  - The seat credential was imported from `test_appeals.py` and never printed.

## Mandate, item by item

**1. Commits and numstat.**
- `rev-list --count 8a8d15817..d099d4a21` gives 14, and the merge-base is `a2eed0dfb`.
- `git diff --numstat $c^ $c` for each of the 14 equals the report's per-item figures row for row. That covers all of items 1–14, e.g. `8f3a90bf8`: 2/1 map, 12/2 app.py, 46/0 appeal.py, 64/32 damper.py, 64/1 test_appeals.
- `diff --numstat 8a8d15817..d099d4a21` (14 files) equals the per-item sums for every file except `appeal.py`: 154/50 in the one diff against 171/67 summed. That is lines rewritten across commits being counted twice.
- The unit: `23 files changed, 2122 insertions(+), 87 deletions(-)`. Walled paths in the file list: 0.
- `git diff a2eed0dfb..d099d4a21 -- tools/stranger_sources.json` shows only journey 1 (`65c7ab56…`→`7da09481…`) and journey 5 (`f81a6049…`→`01591afc…`). `git log` on that file lists only `758fafd42` and `8a8d15817`.
- `git diff --stat 8a8d15817 d099d4a21` over the 14 bound files printed nothing.
- `check_source(root=export)`, loaded from the export's `tools/stranger.py` under `python3 -I`, returned OK. test_stranger: 34 OK.

**2. The damper bypass cure (5050 B1).** I drove it through `TestClient(app)` on a fresh 5063 database, at the real `ADMISSION {20, 60 s}`, on an empty fictional campus.
- **40 varied reports:** `{(200,'admitted'): 20, (200,'queued'): 20}`. Deltas (cards, appeals, staging, overflow): `(20, 0, 20, 20)`.
- **40 varied un-anchored appeals:** `{(200,'queued'): 40}`, no `appeal_id`, delta `(0, 0, 0, 40)`. No card was born past the cap.
- **Blank bodies:** `"   "`, `"​"` and `"​ ​"` each gave `422 {"detail":"Invalid report input."}`, with delta `(0,0,0,0)`.
- **The drain:** `drain_overflow(limit=100)` drained 60 rows, `{'report': 20, 'appeal': 40}`. Delta `(60, 40, 60, -60)`. The 40 appeal seals are `via self_asserted`, `tier unverified`, none collapsed.
- **`_validate` comes first:** it is `submit_appeal`'s first statement (`appeal.py:363`). Before it, the route only opens the connection and sets the tenant.
- **The lock covers the count:** the per-channel lock is taken, then `window_counts` runs, then the insert, all in one transaction (`appeal.py:369-390`). `submit_report` counts appeals under the same key (`damper.py:581-583`). Concurrency drive, 40 threads each on its own connection:
  - appeals only: `{'appealed': 20, 'queued': 20}`;
  - 20 reports plus 20 appeals: `{'admitted': 18, 'appealed': 2, 'queued': 18, 'overflowed': 2}`, so exactly 20 landed.
- **Sabotage S-a** (`if source_channel == "member_web":` → `if False:` in `window_counts`):
  - `test_appeals` stayed **GREEN** (`Ran 21 … OK`). That is not the red the brief predicted; see A1.
  - The behaviour does change. 40 appeals on an empty campus gave `{'appealed': 40}` and 40 cards under S-a, against `{'appealed': 20, 'queued': 20}` and 20 cards at the restored tip.

**3. Identity across people (the hand's interim, item 39).**
- Ana and ben sent identical words, place and time. The appeal ids are distinct (True) on the same card (True), both `routed` to `ops-lead`.
- After the seat answered ana, ana's read is `answered` with her reason. Ben's read is `{'state':'contested','words':'You said this was wrong. A named human holds that.','mark':'DRAFT, not locked'}`.
- Ben's second, different claim collapsed into his appeal (True), and 0 rows hold its words.
- **S-b1** (`opened_by = %s` → `(opened_by = %s OR true)`) is **RED** with 5 failures, among them `1 != 30 : a second person's identical words were dropped` and `… a second person's claim was folded into the first's`.
- **S-b2** (identity leg off) is **RED** in TWO_PEOPLE and in the F4 burst.

**4. Pass 1d (5049 A3).** The bare engaged appeal card:
- Sweep 1 records it `[('manual_required','no_compatible_predecessor','discovery_only')]` and pages `[('ops-lead','emergency_handoff')]`.
- Sweep 2 leaves both unchanged: one page.
- Anchored: a smoke contest on a live web card engages it (`engaged`, reply `emergency_redirect True`). Both sweeps give episodes `[]` and pages `[]`. After `POST …/deflection-rendered` (`200 {"sealed":true,"already_sealed":false}`), the card is `contact_attempted` and pass 1 records `[('waiting_proof', None, 'callback_stage')]`.
- The most episodes on any card is 1, so nothing is double-nominated. But without the render the anchored hold is nominated by nothing (B2).
- `git diff --stat a2eed0dfb..d099d4a21 -- db/migrations/0127_governed_emergency_handoff.sql` is empty.
- S-c (the pass-1d loop emptied) is **RED**: `[] != [('manual_required', …)]`.
- **What a named human's release still lacks**, driven: `POST /api/console/cards/<bare>/handoff-confirmed` answers `409 "the overlay is 'engaged', not 'contact_attempted' — a handoff can be confirmed only after the deflection was actually rendered…"`. `confirm_handoff`'s CAS needs `contact_attempted` (`triage/release.py:55`), and only a web report's render reaches that state. So a bare card can never be released, and 0003's I2 keeps every terminal shut.

**5. The digest out of `concerns` (5049 A5).**
- The keys of `concerns` are `[('uncovered_claim',)]` un-anchored and `report_id`, `description` anchored. Rows whose `concerns` contain `content_key`: 0.
- The `intake_meta.content_keys` rows with `source_channel='appeal'` number 65, and every one expires within `BURST+1` s.
- Inside the burst, frank's identical words joined erin's card as his own appeal (True, True).
- Outside it, with `BURST` patched to 1 s and a 1.5 s wait, hal did not join gail's card (False).

**6. The member page (5049 A9).**
- `receipt_token` appears at `ReportPage.tsx:25,99,107,227` only. A grep for localStorage, sessionStorage, location, history, searchParams, navigate, indexedDB and cookie matches nothing (rc=1).
- The contest form sends `{report_id, token}` (`:107`). The DRAFT mark is at `:244`.
- `npm --prefix <export>/web ci` rc=0. `npm --prefix <export>/web test` rc=0: **Test Files 12 passed, Tests 372 passed**.
- The sabotage dropping `token` from the request turns `ReportPage.test.tsx` **RED** (`AssertionError: expected { url: '/api/reports', body: { …(2) } } to deeply equal …`). Restored, `cmp` 0.
- A probe test, written in the export and deleted after, mocked the contest reply with `emergency_redirect: true`. It found:
  - deflection heading present: **false**;
  - the standing safety line present: true;
  - `deflection-rendered` called: **false**.

  See B2.

**7. The rest.**
- **The token-less report guess and the 404 header pin:** both are witnessed in test_appeals, which is green. I did not sabotage them.
- **The emergency contest of a closed report:** S-g (terminal guard dropped) is **RED** with `CheckViolation … "overlay_blocks_terminals"`.
- **The clock exclusion's boundary:** S-f (exclusion widened) is **RED** with `[] != [('card_waiting_received',)]`. By construction `uncovered_claim` appeals only sit on bare cards, because a joined appeal joins only another `uncovered_claim` card.
- **The token pin:** `token_urlsafe(16)` is **RED** ("Regex didn't match"; the throwaway token is redacted).
- **The seat's list order:** the old `overlay = 'none'` order is **RED** (`[False, True] != [True, False]`).
- **The console sentences and the three moved checkers:** `git diff 8a8d15817..d099d4a21` matches the note's before/after verbatim, for both places in `LATE_DISPOSITION_PENDING`, preflight `'unavailable'`→`'report_door'`, and `LateDisposition.test.tsx`.
- **Docstrings:** 5049 A8 is cured (`app.py` struck "with who holds it"; `appeal.py:34` "~~above~~ below"). A6 is cured (`appeal.py:90-91` "varies its words, where or when"). The false claim at `appeal.py:358-359` is in B1.

**8. Modules.** Each ran once, in its own shell call, against W with the brief's command, on Python 3.14. Every one gave rc=0 and OK:

| module | Ran | wall (IST) |
|---|---|---|
| test_governed_handoff | 91 | 00:47:39–00:59:27 (706.988 s) |
| test_appeals | 21 | 01:07:23–01:08:04 |
| test_api | 23 | 01:08:10–01:09:16 |
| test_damper | 57 | 01:09:22–01:10:24 |
| test_intake | 17 | 01:10:30–01:11:00 |
| test_tenancy_guard | 11 | 01:11:06–01:11:36 |
| test_access_matrix | 6 | 01:11:42–01:12:15 |
| test_journey_1_member_reports | 1 | 01:12:21–01:13:09 |
| test_journey_5_verifier_establishes | 1 | 01:13:14–01:13:48 |
| test_verification | 47 | 01:13:55–01:17:37 |
| test_human_act_actor | 10 | 01:17:43–01:18:12 |
| test_stale_clock | 21 | 01:18:18–01:18:44 |
| test_paging | 12 | 01:18:50–01:19:16 |
| test_migrations | 10 | 01:19:24–01:19:25 |
| test_stranger | 34 | 01:19:32–01:19:38 |
| test_overlay_release | 11 | 01:19:45–01:20:30 |
| test_console_panel_sentences | 16 | 01:20:37 |
| test_disposition_preflight | 6 | 01:20:43–01:21:08 |
| test_readability_floor | 4 | 01:21:14 |
| test_suite_integrity | 6 | 01:21:19–01:22:03 |
| test_fictional_register | 13 | 01:22:11–01:22:24 |

- **Totals:** 21 modules and 418 tests. That is 91 for test_governed_handoff plus 327 for the other 20, and those 20 counts each equal the maker's table.
- **The map:** `python3 -P W/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc=0.
- **Person-data:** `non_fictional_pii` over the added lines of `git diff -U0 a2eed0dfb..d099d4a21`: `added_lines 2122`, `line_hits 0 []`, `joined []`.
- **No token printed anywhere:**
  - 0 runs of 43 token characters appear in my drive and module logs. The one hit, in the web-sabotage log, is the test's own constant `fictional-receipt-…`.
  - No token reached this report.
- **Containers:** 0 at the end.

## BLOCKING

**B1. An anchored appeal with emergency words writes permanent appeal rows without limit: no identity collapse, no content collapse, no cap. Round 2 refused this, and the docstring says it cannot happen.** Driven at the tip: one admitted web report, then 30 anchored contests from its receipt reading "There is smoke in the lounge and the alarm is silent." gave statuses `{200}`, 30 distinct appeal ids, and deltas (cards, appeals, staging, overflow) `(0, 30, 60, 0)`. The same 30 against round 2's export (`8a8d15817`) gave 1 appeal id and deltas (appeals, staging) `(1, 2)`. Ten quiet anchored contests at the tip still collapse to 1 (`(0, 1, 2, 0)`), so the hit is what opens the hole. The lines: a hit steps the identity leg aside (`appeal.py:277`); since `fcc922db1` the content leg runs for un-anchored appeals only (`joined = card_id is None and _same_words(…)`, `appeal.py:294`); and anchored appeals are not counted against the web cap (`damper.py:547-556`, `appeal.py:365-368`). `spine.appeals` cannot be deleted from (0112), and every row adds `appeal.opened` and `appeal.routed` to the chain. Canon says "a burst from one identity collapses to one reviewable item … so a scripted flood cannot deny-of-service the tenant's named-humans registry" (`ARCHITECTURE.md:1089-1098`). The code says "An ANCHORED appeal births no card and is bounded by the receipts admitted reports were given" (`appeal.py:358-359`). One receipt bounds nothing once the words trip the wire. Un-anchored emergency appeals are bounded: 30 on a full window gave `{'queued': 30}`. Not established: the effect on the seat's list. From the code, each such row sits on an engaged card, which the list orders first (`appeal.py:476`); I did not drive the list. The cure is the hand's. Two examples: restore round 2's same-anchor content collapse for a hit, or count anchored hits against the cap.

**B2. The member contest page, new in this round, drops the server's emergency redirect. An emergency written into it gets no §5.8 deflection, no render seal, and a hold on her card that no machine discovers, pages or can release.** The route answers an emergency-worded contest with `emergency_redirect: true` (driven, item 4). `ReportOut`'s own contract is "The surface renders the §5.8 deflection on true; the seal is staged at that render" (`app.py:429`), and `_appeal` says "The 911 guidance rides an emergency phrasing (§5.1a: guidance never waits)" (`app.py:757`). `contestIt` (`ReportPage.tsx:97-116`) keeps only `words` and `mark`. The deflection renders only on the report's own `result.emergency_redirect` (`:122-134`). The probe measured heading absent and `deflection-rendered` never called. On the server, the contest engages her live card (driven: `engaged`). Two governed-handoff sweeps then give it no episode and no page, because pass 1 waits for the render ("A WEB `engaged` card stays out: its deflection may still render", `triage/handoff.py:836-846`) and pass 1d excludes any card that has a report. The only human release answers 409 until the render (driven on the bare card; same CAS, `release.py:55`). So through the shipped surface her card stays `engaged`, I2 shuts every terminal, and nobody is paged. This is 5049's A3 anchored residue, now reachable by members because this round built the surface. The bound, said plainly: the standing 911 line (`SafetyLine`, root route, `router.tsx:51`) stays on screen the whole time (probe: true). What is missing is the deflection, its seal and everything the seal unlocks. D4 showed the render alone moves the card to `contact_attempted` and into pass 1. The cure is the hand's; one shape is to render `Deflection` for the contest's redirect with `reportId = result.report_id`.

## Advisory

- **A1. The cap's appeal count is unwitnessed. Removing it leaves `test_appeals` green.**
  - Under S-a, all 21 tests pass. In the B1 witness, the 20 queued reports' backlog keeps `landed + queued >= cap` true on its own.
  - The same sabotage, measured on an empty campus, lets 40 appeals birth 40 cards. The tip gives 20 and 20 queued.
  - A witness that floods appeals alone on an empty campus would bite.
  - This matters more because the THIRTY witness now rests the flood bound on the cap. Its `(1, 1, 2)` became `(30, 1, 60)` under the item-39 interim, as the register records.
- **A2. The maker's full tip sha names no object.**
  - `d099d4a21dcdbfdd0aeeda8a5f2f16fd2dc42c14` (report lines 3 and 93) fails with `git cat-file -t`: "could not get object info".
  - The tip is `d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce`. The short prefix is right.
  - A landing record that copies the long form would cite nothing.
- **A3. The page's contest exists only in the same page view, right after filing, before any disposition exists.**
  - The token is held in component state by design (`ReportPage.tsx:22-25`), and the page offers no un-anchored form. So a reporter who later receives a disposition has no member surface to contest it.
  - The console's new sentence, "The reporter can appeal it through the report door." (`LateDisposition.tsx:97`; `disposition_read.py:73` `report_door`), is true of the API and of no shipped member surface for a late disposition.
  - Keeping the token durably, or waiting for FD-1's member session, is a privacy choice for the founder, not a door's call.
- **A4. A queued un-anchored appeal returns no `appeal_id`** (`app.py` `_appeal`'s queued branch). Once drained, its receipt cannot be read by its author. This mirrors queued reports. I did not find it named in the code.
- **A5. Pre-emption by a copied ref is still unnamed** (5050's A6, second half). The code names a caller who varies the ref (`appeal.py:55-63`). A caller who copies another person's self-asserted ref captures her later claim through the identity leg, and her words are dropped.
- **A6. A stale sentence.** `console/quarantine_read.py:61-62` calls damper's `damped` "the only door into `spine.intake_overflow`". `appeal.py:378` is now a second writer. It also writes `unverified`, so that sentence's conclusion still holds.
- **A7. Wording.**
  - The test `test_THIRTY_identical_appeals_under_thirty_refs_are_ONE` now asserts 30 appeals on ONE card.
  - The note says setUp's 500 cap applies to "every test but the flood". setUp patches it for every test, and the flood test re-patches to 20 inside.

## Could not verify

- **CI's oracle:** I ran Python 3.14 only, never CI's 3.12, and neither the full oracle nor the shards (the never-line).
- **The maker's reds at each pre-cure commit:** I did not re-run them. I sabotaged at the tip instead: S-a (green, A1), S-b1, S-b2, S-c, S-e, S-f, S-g, the token strength and the web token drop (all red). Not sabotaged by me: the `x-seen` header pin, the window-unit pin, the digest-in-`concerns` red, `59a97554a`'s anchor-predicate red, and `57b80fc3d`'s token-less red. Their tests pass at the tip.
- **The page probe** used a mocked fetch reply in vitest (jsdom), not a browser. The server's real `emergency_redirect: true` on a contest was driven separately.
- **The seat's list under B1's flood** is inferred from `appeal.py:476` and was not driven.
- **Journeys 2, 3 and 4 and test_schema_immutability** were not run; they are not on the brief.
- **Door 5064's parallel reading** I could not observe. No tracked or ignored byte of W changed, by porcelain.
- **The person-data scan** covers the added lines of the unit only.

REFUSED
