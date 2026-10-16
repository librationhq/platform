*Saved verbatim by the orchestrating hand from worker 5049's SubagentHandback message (DOOR-APPEALS-a round 2, the ordinary door over the appeals' round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:29 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5049: ordinary door over round 2 of the appeals unit (`758fafd42..8a8d15817`, branch `claude/appeals-4976`)

I am worker 5049 and I built none of this. I worked report-only: no commit, push, fetch, gate or pull request, and no tracked byte of W changed. All times are IST from `date`: I started at 19:45:34 and finished at 20:26:36 on Sun Oct 11 2026.

## Measured state, before and after

- **W's HEAD:** `8a8d15817fa7097dc44b6273b21ddbf5d9c959b2` on branch `claude/appeals-4976` at 19:45:34, and the same at 20:26:36.
- **Porcelain lines:** 0 at the start and 0 at the end (`git status --porcelain | wc -l`).
- **Ignored files, and a write into W that I caused and then removed.**
  - At the start, `status --porcelain --ignored` listed 3 directories: `packages/__pycache__`, `packages/spine/__pycache__` and `packages/spine/statespec/__pycache__`. They held 5 `.pyc` files dated 18:49:52, which predate me.
  - At 20:25:03 it listed 13 directories. 65 `.pyc` files (cpython-314) were all stamped 20:08:48, which falls inside my journey 4 run (20:08:06–20:08:59).
  - The cause: `test_journey_4_maintainer_recovers.py:208-213` starts `python3 -m packages.spine.worker --once` with `cwd=REPO` and an environment of only PATH, SPINE_DATABASE_URL and SPINE_TENANT_ID. `PYTHONDONTWRITEBYTECODE` therefore never reaches that process, so it wrote bytecode into W.
  - I deleted exactly those 65 files (`find W/packages -name '*.pyc' -newermt '2026-10-11 19:45' -delete`) and then the directories left empty. Afterwards the ignored list is the original 3 directories holding the original 5 files.
  - Journey 4 is on the brief's list. A door that runs it against a shared worktree writes into it.
- **Containers:** at the start, 10 containers belonged to other workers and none carried 5049. `docker ps -a --format '{{.Names}}' | grep -c 5049` answered 0 at the start, 0 after each drive and 0 at 20:26:36. I touched no other container.
- **The export:**
  - `git -C W archive --format=tar 8a8d15817 -- . ':(exclude)sheets' ':(exclude)exchange/founder-lane' ':(exclude)exchange/sealed-lane' ':(exclude,glob)**/*DOSSIER*' ':(exclude,glob)crucible/ANSWERS*' ':(exclude,glob)**/.env'` exited 0.
  - Walled names in the tar listing: 0. It was extracted to `/private/tmp/claude-501/5049/x`.
  - I took a sha256 manifest of its 1,758 files before any drive. `cmp` against it after the drives and again after the sabotages showed no difference.
  - The whole scratch directory was deleted at 20:26 (`ls` answered "No such file or directory").
- **A slip of mine:** I ran the first drive with `python3 -P -E`, and `-E` drops `PYTHONDONTWRITEBYTECODE`. That wrote 16 `__pycache__` directories into the export (not into W). I removed them, the manifest `cmp` came back 0, and every later script ran with `-B`.
  - `-I` could not be used: fastapi and psycopg live in the user site-packages (`python3 -I -c 'import fastapi'` gives ModuleNotFoundError). I used `-P -E -B`, with the scripts in a separate scratch directory and the export put on `sys.path` by the script.
- **Walls:** I opened no walled path, and no search printed a walled line. I printed no credential (the seat fixture's credential class is at `test_appeals.py:49`).

## Mandate, item by item

**1. Commits and numstat.**
- **Commits:** `git -C W log --oneline a2eed0dfb..8a8d15817` lists 8 commits. `rev-list --count 758fafd42..8a8d15817` gives **6**: `856e29043`, `c87351785`, `45379e52d`, `091192cd9`, `f28cbea00` and `8a8d15817`. The merge-base is `a2eed0dfb`.
- **Per commit:** `git diff --numstat $c^ $c` for each of the six equals the maker's per-commit table row for row (22 file rows).
- **The round as one diff:** `diff --numstat 758fafd42..8a8d15817` is not the sum of the per-commit rows for three files, because lines a later commit rewrote are counted twice in the sums:
  - `appeal.py`: 139/43 in the one diff, against 154/58 summed;
  - `test_appeals.py`: 185/24 against 189/28;
  - `app.py`: 40/12 against 41/13.
  - The other eight rows equal their sums.
- **The whole unit:** `diff --shortstat a2eed0dfb..8a8d15817` gives `15 files changed, 1449 insertions(+), 45 deletions(-)`.
- **Walled paths:** the unit's file list matched against sheets, the two lanes, DOSSIER, ANSWERS and `.env` gave 0.
- **Journey 1's digest:** journey 1's sha256 is `7da094818e21e8c00c91fb6e74c47f5770deaa1e48e76eb2210ea1f0ceaa25f0` at `f28cbea00`, at the tip and in the export, which equals entry 33.

**2. B1, the receipt token.** I drove it on a fresh 5049 database through `TestClient(app)` from the export, with fictional `*.door5049@example.edu` identities. Results, verbatim:
- **Her report:** `B1.dana.disposition: "admitted"`, with a token of type `str` and length 43.
- **What is stored:**
  - `receipt_token_sha256 = sha256(token)` gives `[true, 32]`.
  - The plaintext token appears in 0 `spine.reports` rows (`to_jsonb(r)`) and in 0 staging payloads.
  - Her read carries no token key (true). The open queue serves her id with no session (true).
- **A guessed identity, now refused by the body's shape:**
  - Three ref guesses (lee, kim, dana) with no token each gave `[422, "{\"detail\":\"Invalid report input.\"}", "application/json"]`.
  - Two ref guesses carrying her real token gave the same 422.
  - A ref on a report that does not exist gave the same 422.
  - The 422 does not depend on the guess or on whether the report exists, so the oracle is gone. This is not the 404 the brief names: `ReportIn.an_appeal_carries_who_asks` refuses a `reporter_ref` on an anchored appeal before the handler runs, and `validation_refused` returns one fixed body for `create_report`.
- **A missing or wrong token:**
  - A wrong token, no token, no such report and an empty token each gave `[404, "{\"detail\":\"Nothing to tell on this report.\"}", "application/json"]`.
  - `three_equal_nowhere_read: true`: they are byte-identical, content-type included, to `GET /api/reports/<random uuid>`.
  - Counts of appeals, cards, staging and reports were `[0,1,1,1]` before and after: nothing was written.
- **Another report's token:** used in both directions, it gave `[true, true]` (equal to the read's 404), and the counts were unchanged.
- **The token is never minted for the other paths:**
  - A burst of three identical web reports gave `[["admitted",true],["admitted",true],["queued",false]]`: the queued reply carries no token.
  - The drain (`damper.py:949`), the readmit (`damper.py:1334`) and SMS (`app.py:909`) call `intake_report`/`submit_report` without one; I read this in the code.
  - Driving `intake_report` without a token, as they do, gave a NULL hash (true). A token on that report gave the read's 404 (true), and nothing was written.
  - One precision: `create_report` runs `secrets.token_urlsafe(32)` on every non-appeal web POST. The token is stored and returned only on the admitted path and discarded when the report is queued.
- **Her own appeal:** 200. The seal is `_actor {human, reporter-of:<her report>}`, `tier "unverified"`, `via "receipt_token"`, on her card (all true). The reply carries words "You said this was wrong. A named human holds that." and mark "DRAFT, not locked".
- **Journey 1's stranger probe:** the old probe was a guessed `reporter_ref` (WREN) expecting 404. It is replaced by two token probes, no token and another report's token, each expecting `(404, nowhere.json())`. The ref-guess leg now lives in `test_appeals` only.
- **Witness bite:** sabotage S-B1 (`AND (receipt_token_sha256 = %s OR true)`) turns `test_a_GUESS_at_a_receipt…` RED with `Lists differ: [(200, …)] != [(404, …)]`. The file was restored byte-equal (true).

**3. B2, the collapse keyed on (identity, report).**
- **The A/B drive:** `B2.y_status_distinct_reports_B: [200, true, true]`.
  - Rows naming B: 1. B's seal is on B's card (true).
  - B's read: `{"state":"contested","words":"You said this was wrong. A named human holds that.","mark":"DRAFT, not locked"}`.
  - A's token on B gives the 404 (true).
- **The cure is right but no test guards it (see A1).** Sabotage S-B2 (`(concerns->>'report_id' IS NOT DISTINCT FROM %s OR true)`) leaves the B2 witness green (`Ran 1 test … OK`), the whole of `test_appeals` green (`Ran 13 tests … OK`) and journey 1 green (`Ran 1 test … OK`).
- **What that line protects:**
  - My drive 3 at the tip: identical words "This was wrong." on two reports open two appeals (`true`), the second reply names its own report (`true`), and its read is 200.
  - Under S-B2: `false`, `false`, and the second report's read is `404`, which is door 5011's B2 harm exactly.

**4. B3, the throttle on content and identity.**
- **The 30-POST drive:** statuses and dispositions `[[200,"appealed"]]`; distinct appeal ids `1`; deltas of appeals, cards, staging and reports `[1, 1, 2, 0]`.
- **The key** (`appeal.py:221`, `:226-236`): `content_key(" ".join(words, where, when))`. Inside `APPEAL_BURST` (24 h, seed #19), an appeal joins the open, unanswered appeal on the same anchor (`IS NOT DISTINCT FROM`) whose `opened_by` matches, or whose `concerns->>'content_key'` matches.
- **The open leg** is named in `appeal.py:74-82`, in entry 33 ("Varied words under varied refs (B3's open leg)") and in the report ("an appeal has no queue that would not itself be a permanent row"). The why is stated.
- **Measured breadth of the open leg:** the same words with only `when` varied, under 30 refs, gave 30 distinct ids and deltas `[30, 30, 60, 0]` (A6).
- **Witness bite:** S-B3 turns the witness RED with `30 != 1 : identical words under varied refs opened many appeals`; restored byte-equal.

**5. B4, a tripwire hit holds the appeal's card.**
- **The smoke drive:**
  - Un-anchored: `[200, true, "engaged"]`. The sealed `tripwire` is `{"hit": true, "version": "v1.6"}`.
  - The same words sent as a report: `["admitted", true, "engaged"]`.
  - A quiet appeal, then an alarming one, from the same identity: `[true, "engaged", false]`. The alarm was not held behind the quiet one, and the quiet one's hit is false.
  - Anchored on a live web report: the overlay was `"none"` before, then `[200, true, "engaged", true]`.
- **The CAS** (`appeal.py:256-261`): `overlay = 'none' AND base NOT IN (resolved, closed_unverified, closed_not_campus, merged)`. That equals `statespec/model.py` `overlay_engage`'s guard (`overlay is NONE and base not in TERMINALS`, `:46-48`, `:413-419`).
- **The identity leg steps aside on a hit:** `None if hit else by` (`:235`).
- **The ceilings, driven** (cards set by fixture SQL; each answer gives the overlay before, the status, the overlay after, the sealed hit and the redirect):
  - `handoff_confirmed`: `[["received","handoff_confirmed"],200,["received","handoff_confirmed"],true,true]`;
  - `contact_attempted`: the same shape, unchanged;
  - `engaged`: unchanged;
  - `closed_not_campus`: `[["closed_not_campus","none"],200,["closed_not_campus","none"],true,true]`.
- **Witness bite:**
  - S-B4a (the bare card always born `none`) turns it RED with `'none' != 'engaged'`.
  - S-B4b (the CAS disabled) also turns it RED with `'none' != 'engaged'`.
  - Both restored byte-equal.
- Further measurements are in A3 and A4.

**6. Item 5, the member's sentence.**
- **The sentence:** `appeal.py:138` reads `HELD = "You said this was wrong. A named human holds that."`. `app.py` `_appeal` returns `words=appeal.HELD if held else appeal.UNHELD` and `mark=ride_back.DRAFT_MARK`. The read carries the mark (`report_read`).
- **The drive:** the handles `ops-lead` and `dean-rivera` appear in none of six member texts (two replies, the smoke reply, the anchored reply and two reads): `[]`.
- **Grep:** in the unit's added product lines, `held_by` only chooses between HELD and UNHELD on member surfaces. The handle reaches the sealed `appeal.routed{to}` and the gated `GET /api/console/appeals` only. The refusal sentences ("Invalid report input.", "Nothing to tell on this report.") carry none.
- **Witness bite:** S-I5 (the handle appended to the words) turns `test_the_ASSIGNEE…` RED with `('You[19 chars]g. A named human holds that. dean-rivera', 'DRAFT, not locked') != (…)`; restored.
- A stale docstring is in A8.

**7. `concerns` (door 5011's A7).**
- **Left for him:** it is batch item 32 (`exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md:231-233`), entry 33's "Not done and owed", and the report's "goes to the founder".
- **The words:** round 2 does not change how the words are stored (`description` in `concerns`, as in round 1). The console list still shows them to any witnessed seat, and now strips `content_key` (`appeal.py:372-376`; driven: no `content_key` in the list, true).
- **What round 2 adds:** a permanent derivative of the words to that same immutable column. Nothing he has to choose is decided, but his choice now has more to undo (A5).

**8. Modules, once each.** Each ran in its own shell call with the brief's command (`SPINE_TEST_WORKER=5049`, `PYTHONPATH=W`) on Python 3.14.3. Every one gave `OK` and exit 0:

| module | Ran | wall (from `date`) |
|---|---|---|
| test_appeals | 13 | 19:59:55–20:00:25 |
| test_api | 23 | 20:00:31–20:01:21 |
| test_damper | 57 | 20:01:26–20:02:02 |
| test_intake | 17 | 20:02:08–20:02:31 |
| test_journey_1_member_reports | 1 | 20:02:36–20:03:08 |
| test_journey_5_verifier_establishes | 1 | 20:03:13–20:03:41 |
| test_human_act_actor | 10 | 20:03:46–20:04:10 |
| test_migrations | 10 | 20:04:15–20:04:16 |
| test_schema_immutability | 5 | 20:04:21–20:04:52 |
| test_tenancy_guard | 11 | 20:04:57–20:05:27 |
| test_access_matrix | 6 | 20:05:32–20:05:59 |
| test_stranger | 34 | 20:06:05–20:06:10 |
| test_suite_integrity | 6 | 20:06:17–20:07:01 |
| test_fictional_register | 13 | 20:07:06–20:07:19 |
| test_journey_3_recipient_guided | 1 | 20:07:24–20:08:00 |
| test_journey_4_maintainer_recovers | 1 | 20:08:06–20:08:59 |

- **Against the maker's table:** every count the maker gives for these modules equals mine. The maker did not run test_schema_immutability or journeys 3 and 4.
- **The map:** `python3 -P W/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Person-data:** I ran `non_fictional_pii` over the added lines of `git diff -U0 a2eed0dfb..8a8d15817`: `added_lines 1449`, `line_hits 0 []`, `joined []`.
- **No token printed anywhere:**
  - My drive minted 12 tokens, and 0 of them appear in 14,774 bytes of DEBUG logs.
  - In the 16 module logs and the drive logs, every run of 43 or more token-alphabet characters is either a unittest 70-dash separator (one per module log) or one of my own key names.
- **Containers:** 0 at the end. I did not run test_paging.

**9. The 0129 collision.**
- **The header names it:** `0129_the_receipt_holds_a_token.sql:4-6` reads "NUMBER PROVISIONAL: other unlanded units also carry an 0129…".
- **The count:** across `for-each-ref refs/heads refs/remotes` (732 refs), 25 refs carry an `0129_*` file: 22 branches and 3 remote-tracking refs.
  - **12 distinct `0129_*` names** across those 22 branches. 3 of the 12 are also on remote-tracking refs: `the_chain_has_a_head`, `the_flood_queue_is_never_deleted_from` and `the_living_audience_is_compared`.
  - Main `a2eed0dfb` ends at `0128_the_reporter_is_asked.sql`.
- **Registration:** the `schema_migrations` row's placeholder matches every other migration (129 files carry it).

**Ruling 123:** this SAFE is an ordinary door's signature over the tip's bytes, including journey 1 at `7da09481…`. The second door's question is not mine.

## BLOCKING

**None.**

## Advisory

- **A1. B2's cure has no test that refuses its removal.**
  - S-B2 removes the anchor predicate. The B2 witness, all 13 of `test_appeals` and journey 1 all stay green under it.
  - Yet drive 3 shows that predicate is all that stops identical words on two reports collapsing, with the second report's read going 404.
  - The witness uses distinct words, so since `c87351785` gave each report its own identity (`reporter-of:<id>`), it passes for that reason and not because of the predicate.
  - The maker's "red at `758fafd42` … green at `856e29043`" was true for that commit. The fix is one witness with identical words on two reports.
- **A2. The content leg collapses two different people's identical un-anchored claims (a candidate fork under ruling 252's "lands as a sealed event" and ruling 101).**
  - Driven: ana and ben each send "Not told." / "Two Hall" / "Monday". Ben gets ana's `appeal_id` (true), and the deltas for both people are `[1, 1, 2, 0]`, so nothing of ben is written.
  - After a seat answered ana, ben's read by the id he was given showed ana's answer: "Answered: you were correctly not covered. Door5049 the outage was in the annex only."
  - Entry 33 (`CHECKER_CHANGES.md:779`) records changing the foreign-campus fixture's words "so that the content leg does not join it to the unrouted test's appeal". That is this collision, avoided in a fixture rather than named.
  - The damper's own law says "collapsing a second independent witness is the expensive mistake" (`damper.py:101-104`, `identical_tolerance: 2`, window 60 s). The appeal collapses the second identity at once, for 24 h, and drops it.
  - It is canon-adjacent (a content-and-identity throttle), and the maker names a corroboration count as the upgrade. Whether a second person's identical contest may leave no record is his call, not a door's.
- **A3. B4's residue: the hold reaches no machine escalation for an un-anchored appeal.**
  - Driven: the bare engaged smoke card is in neither handoff nomination (`handoff._UNDISCOVERED` needs `contact_attempted`; `_SMS_ONLY_ENGAGED` needs an SMS report), `[false, false]`. Its appeal row is excluded from every clock (A5 of door 5011).
  - The anchored engaged web card is also not nominated (`false`) until `POST /api/reports/{id}/deflection-rendered` is called. That call gives `200 {"sealed":true,"already_sealed":false}`, then `contact_attempted`, then nominated `true`. No appeal surface calls it.
  - Door 5011's B4 ground, in its words: "the record cannot show that the 911 line was rendered". It stays open for the un-anchored path.
  - The code calls this "its release is owed" (`appeal.py:105-108`). The measurement says no discovery and no page, not only no release.
  - The 911 reply, the engaged overlay and the sealed hit are all present, which meets B4's three named misses.
- **A4. The seat's list does not put a live hold first when a released one is older.**
  - `ORDER BY c.overlay = 'none'` (`appeal.py:370`) groups `handoff_confirmed` (released) with live holds.
  - Driven: the order read `["handoff_confirmed","engaged","none","none","none"]`.
  - The comment "an engaged card leads the list" (`:363`) is false here, on the one surface where a bare engaged card is seen. The fix is one predicate (`overlay IN ('engaged','contact_attempted')`).
- **A5. The throttle's digest is stored permanently in the immutable `concerns`, against 0011's own discipline for it.**
  - `0011_content_keys.sql` keeps this unsalted digest in `intake_meta`, "EXPIRES WITH THE BURST", and warns that "a surviving digest would be a residue of shredded content".
  - Round 2 writes it into `spine.appeals.concerns` (0112: no UPDATE, DELETE or TRUNCATE) for good, although it is needed for 24 h.
  - It decides nothing of batch item 32. But under item 32's option (1) it is one more thing the treatment must undo, and 0112 refuses that rewrite. It should be named in item 32's evidence.
  - Relay note: item 32's question ("stored as written … or must pass the intake damper's treatment") does not carry door 5011's main ground, "`concerns` is immutable (0112's trigger) and no shred reaches it".
- **A6. The open leg is wider than the words "varied words" suggest.**
  - The key covers where and when, so identical words with only `when` changed escape it. Driven: 30 refs gave 30 appeals, 30 cards and 60 seals.
  - Keying where and when is defensible. The disclosure at `appeal.py:77-82` should say "words, where or when".
- **A7. One identity's second, different un-anchored claim is swallowed.**
  - Driven: "annex outage" and then "North Gym flooded" from the same ref gave the same `appeal_id` (true). 0 rows hold the gym words.
  - This is canon's identity collapse ("a burst from one identity collapses to one reviewable item"), and it is disclosed ("drops a later submission's words"). Recorded so the hand weighs it with A2.
- **A8. Stale sentences after item 5.**
  - `report_read`'s docstring still says the read shows the contest "with who holds it" and "the seat that holds it" (`app.py:622`, `:626`). Since `f28cbea00` it names no seat.
  - `appeal.py:33` says ruling 215's interim is "above"; it is below (`:132-137`).
- **A9. The shipped member page drops the token.**
  - `web/src/ReportPage.tsx` reads `report_id` (`:21`, `:96`) and never `receipt_token`, which `git grep` finds 0 times under `web/src`.
  - The token is returned once. So a report filed through the shipped page can never be contested by anchor, and the anchored path is API-only.
  - The member's appeal surface is owed and must keep the token.

## Could not verify

- **CI's oracle:** I ran Python 3.14.3 only, never CI's 3.12, and neither the full oracle nor the shards (the never-line).
- **test_verification, test_stale_clock and test_paging:** not run, because they are not on my list. The maker reports them OK at the tip.
- **The maker's reds at each pre-cure commit:** not re-run. I tested each witness's teeth by sabotage at the tip instead. B1, B3, B4 (both legs) and item 5 bite; B2's does not (A1).
- **The drain and readmit legs:** read in the code, and driven only by calling `intake_report` without a token as they do. My `drain_overflow` call drained 0 rows, because the queued third report was deferred. SMS was read at `app.py:909` and not driven through the webhook.
- **The guard:** I could not verify the maker's "the guard did not refuse … (exit 0)".
- **Readers of the new column:** grep found no `SELECT *` or `to_jsonb(r)` over `spine.reports`. I did not enumerate every reader, and a grep can miss an aliased one.
- **Paging of a bare engaged card:** not driven beyond the two nomination queries. Handoff pass 5's paging was read, not run.
- **Doors 5050 and 5051:** I could not observe whether they read W at 20:08:48 or during my removal of the 65 bytecode files. No tracked byte of W changed, by porcelain.
- **Door 5012:** its record holds no findings (withheld), so there is nothing to cross-check.

SAFE
