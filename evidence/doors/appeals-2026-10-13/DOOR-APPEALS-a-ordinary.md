*Saved verbatim by the orchestrating hand from worker 5011's structured hand-back through the Workflow runner (DOOR-APPEALS-a, the ordinary door; run wf_8c666110-782, agent a165a09a34e1afed9; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 17:13 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 5011: the ordinary door over `claude/appeals-4976` at `758fafd42` (ruling 252, the appeal)

I am worker 5011 and I built none of this. I ran report-only. I wrote nothing in the subject worktree, made no commit, pushed nothing, fetched nothing and opened no pull request. Times come from `date`, IST, Sun Oct 11 2026: I started at 16:33:33 and finished at 17:10:54.

## Measured state, before and after

- **HEAD:** `758fafd42c06f07db4e6181b4b9064e9a455e859` before (`git rev-parse HEAD` at 16:33:33). At 17:10:54 it was unchanged: `git rev-parse --short=9 HEAD` printed `758fafd42`.
- **Porcelain lines:** 0 before and 0 after (`git status --porcelain | wc -l`). `git status --porcelain --ignored | wc -l` was also 0 after, so no bytecode was left behind. `find … -name __pycache__ -o -name '*.pyc' -newermt '2026-10-11 16:33'` printed nothing.
- **Containers named with 5011:** 0 at 16:33, 0 at 17:10:54 (`docker ps -a --format '{{.Names}}' | grep -c 5011`).
  - test_stale_clock left `spine-intake-test-pg-5011` running, and test_paging left it again. I removed it each time with `docker rm -f -v spine-intake-test-pg-5011`, and each time the count afterwards was 0.
  - My two drive scripts start and stop their own container through `db_util` (`stop_db` sits in a `finally`).
  - I touched no other worker's container.
- **Docker memory:** `docker info --format '{{.MemTotal}}'` read 16,482,107,392 bytes, which is 15.35 GiB (bytes ÷ 2^30), with 10 CPUs. I measured only the VM's total, not the Docker Desktop setting of 15.8 GiB. The setting and the VM total are different figures and I did not reconcile them. No module failed for lack of memory.
- **Scratch:** `/private/tmp/claude-501/5011/` is deleted (`ls` answered "No such file or directory").
- **Walls:**
  - I opened no walled path.
  - The two `git archive` exports carried only `tools packages verifier`. `git ls-tree -r --name-only d79169e68 -- tools packages verifier | grep -i -c 'dossier\|ANSWERS\|\.env'` printed 0.
  - No search printed a line from a walled path.
- **Other doors:** door 5013, ruling 123's second door, answered "NO" with "Verdict: SAFE" over the re-binding (`exchange/session-2026-10-11-claude/appeals/DOOR-APPEALS-c-ruling123.md`). It gave no refusal, so there is none to quote. Its NO says "Ruling 123's first condition, an ordinary door's signature on them, is still owed". **This door refuses, so that condition is not met.**
- **A slip of mine, disclosed (the E-2 class):** I piped my test_appeals run into `tail`, so that run's exit status was tail's, not the test's. I read its verdict line, "Ran 9 tests … OK", and did not re-run it, because the mandate says once each. Every later run went to a log file with `echo "exit=$?"`.
- **The diff:** `git diff --numstat a2eed0dfb 758fafd42` lists 12 files, +1040 −36. Every file's numstat equals the maker's. The merge-base is `a2eed0dfb`. The commits are `d79169e68` (the organ) and `758fafd42` (`exchange/CHECKER_CHANGES.md` +21 and `tools/stranger_sources.json` +2 −2 only, by `git diff --stat d79169e68 758fafd42`).

## Mandate, item by item

**(8) Modules, once each.** Each ran in its own shell call as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5011 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.<module>`. The interpreter was Python 3.14.3, not CI's 3.12.

| module | Ran | verdict | exit | wall |
|---|---|---|---|---|
| test_appeals | 9 | OK | masked by the pipe (above) | 22.837 s |
| test_api | 23 | OK | 0 | 41.628 s |
| test_damper | 57 | OK | 0 | 34.590 s |
| test_tenancy_guard | 11 | OK | 0 | 38.222 s |
| test_access_matrix | 6 | OK | 0 | 33.576 s |
| test_journey_1_member_reports | 1 | OK | 0 | 68.459 s |
| test_verification | 47 | OK | 0 | 321.104 s |
| test_human_act_actor | 10 | OK | 0 | 50.846 s |
| test_suite_integrity | 6 | OK | 0 | 45.305 s |
| test_stale_clock | 21 | OK | 0 | 33.171 s (container left; removed) |
| test_paging | 12 | OK | 0 | 48.643 s (container left; removed) |
| test_fictional_register | 13 | OK | 0 | 16.391 s |

`python3 -P tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` with exit 0. `ROOT` comes from the script's own path (`tools/archmap.py:43-44`). Every count the maker gives for these modules equals mine. The maker did not list test_fictional_register.

**(2) Driven on the fake.** I drove a fresh 5011 database through `TestClient(app)`, with tenant `db_util.TENANT` plus a second synthetic tenant that has no on-call contact and no seats. The seat and policy constants were imported from `test_appeals.py:49-50`, and no credential is printed here. All data is fictional (`*.door5011@example.edu`). Results, verbatim from the run's output:

- **A stranger's anchored appeal** (`reporter_ref` wren…, on okafor's report):
  - It answered `[404, {"detail": "Nothing to tell on this report."}]`. That equals the read of a random id: `[404, {"detail": "Nothing to tell on this report."}]`.
  - Counts before and after (`count(*)` of `spine.appeals`, `spine.event_staging` and `spine.cards` for the tenant) were both `{"appeals": 0, "cards": 1, "staging": 1}`. **Nothing was written.**
- **Her own anchored appeal:**
  - It answered `200`, with `"disposition": "appealed"`, an `appeal_id` and `"words": "You said this was wrong. A named human holds that: ops-lead."`.
  - The staged `appeal.opened` payload was `{"_actor": {"ref": "okafor.door5011@example.edu", "type": "human"}, "appeal_id": …, "concerns": {"kind": "report", "report_id": …}}`.
  - The staged `appeal.routed` payload was `{"_actor": {"ref": "appeal.route", "type": "system_job"}, …, "to": "ops-lead"}`.
  - The row read `state routed`, `routed_to ops-lead`, `opened_by` = her identity (true), and `concerns {"description": "Door5011 the lounge stayed dark for two nights", "report_id": …}`.
  - **Her words in seal payloads: 0.** `SELECT count(*) FROM spine.event_staging WHERE payload::text LIKE '%Door5011%'` gave `[[0]]`, and the same over `spine.events` gave `[[0]]`.
- **Un-anchored `{where, when}`:**
  - It answered `200` with `report_id null`. Cards went up by 1, and the new card reads `received/none/none/none` with 0 reports on it.
  - `appeal.opened` carries `"concerns": {"kind": "uncovered_claim"}`. The row's `card_id IS NULL` is `false`, and its concerns are `{"uncovered_claim": {"description": …, "when": "Tuesday evening", "where": "Loop Annex"}}`.
- **Routing:**
  - With an assignee, the words say "…holds that: dean-rivera." and the appeal is routed to `["dean-rivera"]`.
  - With the on-call only, it is routed to `["ops-lead"]`.
  - With neither (the second tenant), the words are "You said this was wrong.", the row is `[["opened", null]]`, and there are 0 `appeal.routed` seals and 1 `appeal.opened`.
  - With an inactive on-call (`UPDATE spine.operators SET active=false` on `ops-lead`), the words are "You said this was wrong." and the row is `[["opened", null]]`.
- **The member read**, by report id and by appeal id:
  - While contested, both gave `{"mark": "DRAFT, not locked", "state": "contested", "words": "You said this was wrong. A named human holds that: ops-lead."}`.
  - After a witnessed seat answered, both gave `{"mark": "DRAFT, not locked", "state": "answered", "words": "You said this was wrong. A named human holds that: ops-lead. Answered: you were correctly not covered. Door 5011 answer."}`.
- **The console list:**
  - With no session it answered 401.
  - Signed in, the keys are `["appeal_id", "card_id", "concerns", "held_by", "opened_at", "state"]`. No identity I used appears in the body (`false`).
  - The SQL selects `appeal_id, card_id, state, routed_to, concerns, created_at` (`appeal.py:274-278`), with no `opened_by`.
- **The answers.** All four outcomes answered 200. Each sealed `{"_actor": {"ref": "dean-rivera", "type": "human"}, "appeal_id", "outcome", "reason"}`, and record_expired added `"policy"`. The read then showed:
  - "…Answered: you were covered. The outage notice reached this address."
  - "…Answered: you should have been covered, and a correction follows. The notice missed the second floor."
  - "…Answered: you were correctly not covered. The outage was in the annex only."
  - "…Answered: the record has expired under retention/v0:notice-delivery (fictional). The desk can still tell you it lasted one evening."
- **Refusals:**
  - record_expired with no policy: 409 "record-expired cites the retention policy the record lawfully expired under, and no other answer cites one".
  - A policy the campus does not run: 409 "this campus runs no retention policy by that name, so no record expired under it".
  - **A date as the policy (`"2026-01-31"`):** 409 with that same sentence.
  - A date field `expired_on`: 422 `extra_forbidden`.
  - A policy on `covered`: 409.
  - **A body naming a human** (`by`, `answered_by`, `operator`): 422 `extra_forbidden` for each.
  - Answer seals after all refusals: 0. A second answer: 409.

**(3) The sentences.** These are verbatim in `appeal.py:84-94` and equal the maker's list:

- `HELD = "You said this was wrong. A named human holds that: {who}."`
- `UNHELD = "You said this was wrong."`
- `ANSWERED = "Answered: {outcome}. {reason}"`
- The four outcome words: "you were covered"; "you should have been covered, and a correction follows"; "you were correctly not covered"; "the record has expired under {policy}".

The read carries `mark: "DRAFT, not locked"` (`ride_back.DRAFT_MARK`). **The POST response's `words` carries no mark** (A2). The console line exists in no byte of the diff, so there is nothing to mark (A2). Ruling 215 is answered in A1: showing the seat id is not admitted by it, and it does not narrow a promise.

**(4) The maker's fork.** My reading is in A4. The choice is sound against the published verifier. What must move is 0004's comment and 0003's F-4 record, not the verifier. The fork is the hand's.

**(5) The clock cure (F14) and the narrowed predicate.** Driven on the second tenant (nobody holds the appeal), with the bare card back-dated two days:

- `sweep_stale` returned `{"ack_tasks": 0, "card_tasks": 0, "notice_tasks": 0, "routed_tasks": 0}`, with no task on the card and the appeal still `[["opened", null]]`.
- A plain bare card of the same age with no appeal was taken (`"card_tasks": 1`).

So the exclusion at `escalation.py:205-208` (`AND NOT EXISTS (… a.concerns ? 'uncovered_claim')`) is what spares it. **An appeal nobody holds has no holder and no clock** (A5).

**(6) The two console sentences.** Both are found and confirmed false, and owed (A3).

**(7) Entry 32**, line by line:

- **Heading:** the number is provisional, as it says.
- **Journey 1 (+127 −15):** the numstat matches. The fixture inserts `(T1, SEAT)`, where `SEAT = living.SEAT = "dean-rivera"` (`test_living_loop.py:109`). The five base assertions, verbatim from the diff, before and after:
  1. `self.assertEqual([v for v in served if "appeal" in v], [])` became `self.assertEqual([v for v in served if "appeal" in v], ["GET /api/console/appeals", "POST /api/console/appeals/{appeal_id}/answer"])`, plus a new `self.assertTrue(all(_is_gated(dep) for v, dep, _ in resolved if "appeal" in v), "an appeal route is open")`.
  2. `self.assertEqual(cur.fetchone()[0], 0)` became `self.assertEqual(cur.fetchone()[0], 0, "a refused appeal was written")`. It is now taken after the stranger's refused POST.
  3. `self.assertLessEqual(set(evening) | {wren, fire}, set(by_card),` became `self.assertLessEqual(set(evening) | {wren, fire, bare},`.
  4. Fire's story list `… "card.reterminalized", "claim.reratified", "route.resolved"])):` became `… "route.resolved", "appeal.opened", "appeal.routed", "appeal.answered"])):`.
  5. Fire's act list `("claim.reratified", "human", SEAT)):` became `… ("claim.reratified", "human", SEAT), ("appeal.opened", "human", OKAFOR), ("appeal.routed", "system_job", "appeal.route"), ("appeal.answered", "human", SEAT)):`.
  - All five are true as the entry states them, with two wording points in A9.
- **Journey 5 (+5 −2):** docstring only. True.
- **The census counts:** `HUMAN_ACTOR_SITES` 18 → 19, `_HUMAN_ACT_PAYLOADS` 24 → 26 and `HUMAN_ACT_LITERALS` 24 → 26. True: I counted elements by `ast` at `a2eed0dfb`, `d79169e68` and `758fafd42`.
- **The digests:** `shasum -a 256` of each journey file at the three commits gives journey 1 `65c7ab56…` (main) then `1b5b2d8d…` (both branch commits), and journey 5 `f81a6049…` then `01591afc…`. These equal the entry and the json. `reviewed_base` is `ac26388c…` at both. Required ids number 6 at both, and files number 14 at both, so 12 digests are unchanged.
- **Ruling 123's conditions:**
  - (1) This door refuses.
  - (2) Door 5013 has since answered NO. The entry's "not yet; owed" was true when written.
  - (3) True.
  - (4) I reproduced the refusal myself. `check_source()` over an export of `d79169e68` printed `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, and over an export of `758fafd42` it printed `source contract OK`.
  - (5) The entry and the revert are present; the digest is owed after landing.
- **Revert both-or-neither:** true by construction. Reverting only `758fafd42` leaves journey bytes that the old digests refuse. Reverting only `d79169e68` leaves new digests over main's bytes.
- **The guard's non-refusal and sabotage S1–S12:** not verified (see Could not verify).

**(9) Person-data.**

- `non_fictional_pii` over every added line (lines beginning `+`, excluding `+++`, of `git diff --unified=0 a2eed0dfb 758fafd42`, 1,040 lines, which equals the numstat's total) gave 0 line hits, and `[]` over the joined text.
- **Logs:** during the whole drive, 8,898 bytes were captured through `logging.basicConfig(level=DEBUG, force=True)`. None of the appellant's word strings and no `Door5011` appear in them.
- **Seals:** 0 payloads in staging or events contain the words.
- **The console list:** the words reach it, by design (`concerns.description`). That differs from the brief's expectation and is reported in A7, not as a defect.
- The appellant's identity is in `spine.appeals.opened_by` and in `appeal.opened`'s `_actor.ref`. That is the same posture as `report.received` (`intake.py:141`). It is never in the console list.

## BLOCKING

**B1. The anchored appeal is a public oracle on who filed a report, and a correct guess opens an appeal in the reporter's name that swallows her own.**
- **Driven on the fake:**
  - dana.door5011@example.edu files a report. With no session, `GET /api/console/queue` answered 200, and her report's id is in the body (`true`).
  - Three POSTs of `{"reporter_ref": <guess>, "content_text": "Door5011 a guess", "appeal": {"report_id": <her id>}}` answered `lee… 404 "Nothing to tell on this report."`, `kim… 404 "Nothing to tell on this report."` and `dana… 200 "appealed"`.
  - The correct guess wrote appeals +1 and staging +2: an `appeal.opened` sealed with `_actor {human, dana…}`, and an `appeal.routed`.
  - Her own appeal then came inside the window. It answered 200, collapsed into the guess. The only appeal on her report still holds `"Door5011 a guess"`, and her words are stored nowhere: `SELECT count(*) FROM spine.appeals WHERE concerns::text LIKE '%genuine words%'` gave `[[0]]`.
- **The exact lines:**
  - `appeal.py:145-151`: `"AND report_id = %s AND reporter_ref = %s"`; a miss raises `NotYours`, which `app.py:745-746` turns into the 404. Success is a 200. The difference between the two is the oracle.
  - `appeal.py:158-169`: the collapse that hands the reporter's window to whoever guessed first.
- **Why it blocks:** the read route's own docstring on this tree bounds what an id-holder may learn. It says "anyone holding an id learns what the queue does not show — that the card went back to triage — and nothing more: no person" (`app.py:588-592`). AC-13's floor carries an anti-enumeration clause (INV-4964 §AC-13), and journey 1's own stranger message is "a stranger contested her report, or learned that it exists".
- **What this does NOT establish:**
  - It is not new reach for witnessed operators. The gated export already carries `report.received`'s actor: journey 1 asserts at `test_journey_1_member_reports.py:869-871` that the verified chain names the reporter.
  - Filing a report under any self-asserted ref was already possible (`intake.py:141`, tier `unverified`).
- **What is new:**
  - An unauthenticated confirmation of a guessed identity against any report id the open queue serves.
  - The capture of the real reporter's collapse window, which drops her words.
- **The provenance gap:** `appeal.opened` records no verification tier, while `report.received` carries `"tier"`.
- **The ceiling misses this:** the maker's ceiling (`appeal.py:48-54`, "a stranger must know both") treats the ref as a barrier. The ref is what gets guessed, and the open queue serves the other half.
- **The cure is the hand's to choose.** One example is an opaque per-report token from the receipt in place of `reporter_ref`, the F-009 (A) pattern the read's own ponytail already names.

**B2. The identity-only collapse swallows a contest of a different report and answers it with the first report's ids.**
- **Driven:**
  - One identity files reports A and B. Appealing A gives appeal X with `report_id` A.
  - Appealing B answers 200 "appealed", with `appeal_id` X and `report_id` A, not B. The words are "You said this was wrong. A named human holds that: ops-lead.".
  - Rows naming B: `[[0]]`. `GET /api/reports/<B>` answers `[404, {"detail": "Nothing to tell on this report."}]`. There are no appeal seals on B's card.
- **The exact line:** `appeal.py:158-164`: `"WHERE tenant_id = %s AND opened_by = %s AND state <> 'answered' AND created_at > now() - make_interval(secs => %s)"`. It keys on the identity alone. Line 167 then returns `open_[3]`, the first contest's report id, as the reply about B.
- **Why it blocks:**
  - Ruling 252's promise ("it lands as a sealed event on the card … the receipt shows the contest") is false for B, while the person is told she appealed.
  - Canon's throttle is "content-and-identity" (`ARCHITECTURE.md:1090`), and "a genuine appellant is never blocked, a burst from one identity collapses to one reviewable item" (`:1097-1098`). The held item carries nothing of B, so B is not reviewable. Canon does name an "identity-keyed collapse", but a collapse that drops the subject and answers with another report's id is not what it describes.
  - Under ruling 101, a narrowing of what a person is promised never presumes.
- **The suite pins the behaviour:** `test_appeals.py:139-148` asserts that the second, different appeal is collapsed into the first.

**B3. The appeal branch skips the report door's damper, and its only throttle keys on a self-asserted identity: identical words from varied refs are written without limit into tables nothing may delete.**
- **Driven, 30 POSTs of identical words, each with its own fictional ref:**
  - Sent as reports: dispositions `{"admitted": 2, "queued": 28}`.
  - Sent as un-anchored appeals: `{"appealed": 30}`, 30 distinct appeal ids, and deltas `{"appeals": 30, "cards": 30, "reports": 0, "staging": 60}`. All 30 were routed to the campus's one on-call seat.
- **The exact lines:**
  - `app.py:689-690`: `if body.appeal is not None: return _appeal(body)` returns before `submit_report` (the damper) is reached.
  - `appeal.py:156-164`: the lock and the collapse both key on `opened_by` alone.
  - 0112 refuses DELETE and TRUNCATE on `spine.appeals`, and every un-anchored appeal births a permanent card.
- **Canon:**
  - `ARCHITECTURE.md:1090`: "content-and-identity throttled".
  - `:1980`, the threat row "scripted appeal floods aimed at the named-humans registry", mitigated by a "content-and-identity rate limit".
  - The content leg is absent.
- **The maker's claim is false:** `appeal.py:55-57` says "a flood cannot grow a table 0112 makes permanent". That is false for a flood that varies the ref (driven above). The maker named varying the identity as a ceiling (`appeal.py:51-52`), but named neither the missing content key nor the damper bypass.

**B4. An emergency written into an appeal gets the 911 line and nothing else: no engaged overlay, no tripwire priority, and no recorded hit.**
- **Driven:** an un-anchored appeal reading "Door5011 there is smoke and someone is trapped in the Loop Annex elevator":
  - It answered 200 with `emergency_redirect: true`.
  - Its card's overlay reads `"none"`, and the `appeal.opened` payload has no tripwire field.
  - The same words posted as a report answered `admitted`, `emergency_redirect: true`, overlay `"engaged"`.
- **The exact lines:**
  - `app.py:728-752` (`_appeal`). Its docstring says "an appeal engages no overlay, so nothing is held and no deflection is sealed", and its only safety act is `emergency_redirect=tripwire_hit(body.content_text)`.
  - `appeal.py:171-172` inserts the bare card with the default overlay.
  - Compare what the report path does at `intake.py:112-113` (`overlay = "engaged" if hit`) and `:138` (`"tripwire": {"version", "hit"}` sealed).
- **Canon:**
  - `ARCHITECTURE.md:258`: "`emergency_like` … fires §5.8 immediately (and understanding continues — redirect is a state, not an exit)". Here the redirect is an exit.
  - §5.1a(iv): tripwire-first triage.
- **Why this case matters:** the un-anchored appeal ("I believe I should have been covered for X") is exactly where a person who was never warned of a live hazard will say so. For an un-anchored appeal no deflection seal can be staged, because there is no report id. So the record cannot show that the 911 line was rendered.
- **Bound, said plainly:** §5.1a(ii)'s literal clause "fires §5.8 on match" is met at the response. The finding is that the same words through the same door lose the card-side safety state. That is person-risk in this campaign's own severity scale (LAW 5, P0).

## Advisory

- **A1. Ruling 215: the seat id shown to the member is not admitted by it, and it does not narrow a promise. A fork for the hand before landing.**
  - Ruling 215's reading (`RULINGS_2026-09-30.md:506`) says "the notice page, the status door and any member-facing surface show that and never the internal handle". What the receipt shows is `spine.operators.handle`, which 0092 calls "the seat's login name" (`0092_the_seat_gets_a_witnessed_name.sql:44-47`).
  - It does not narrow what the member is promised; it shows more than a published name would. Showing nobody instead would narrow ruling 252's "who holds it", and under ruling 101 that cannot be presumed. Hence a fork.
  - Precedent on main: the notice page already renders `Approved by {approver_ref}` (`app.py` `_notice_html`), and `approver_ref=operator.handle` (`console_api.py:1850`). So the class is already owed under MB-1 F-4, and this adds a second member surface to it.
  - The new reach: the receipt is keyed by the report id that the unauthenticated queue serves (measured above). Any outsider can read a seat's login name for any appealed report, and the contest's state and the answer's free-text reason as well (the docstring at `app.py:600-606` discloses this). `ARCHITECTURE.md:1980` also says appeals route "never to a person directly addressable by the abuser".
- **A2. The DRAFT mark is missing on the door's own reply, and the console line is not built.**
  - `ReportOut` gained `appeal_id` and `words` but no `mark` (`app.py:406-407`). The driven POST reply's keys are `appeal_id, card_id, disposition, emergency_redirect, report_id, safety_line_elevated, words`. The member's sentence reaches her unmarked there, against ruling 147 and ruling 251's reading.
  - The console line ("Appeal · held by <seat> · …") is in no byte of the diff. `git diff --name-only a2eed0dfb 758fafd42 -- web` is empty, and the maker writes "would show". The seat reads raw JSON.
- **A3. The two console sentences are confirmed false and owed (ruling 147).**
  - `packages/spine/console/disposition_read.py:70`: `appeal: Literal["unavailable"] = "unavailable"`.
  - `web/src/console/LateDisposition.tsx:95`: "Reporter return and appeal are not available for this disposition."
  - Both are pinned:
    - `LateDisposition.tsx:53`, whose validator requires `appeal === 'unavailable'`
    - `LateDisposition.test.tsx:16,27`
    - `test_console_panel_sentences.py:220,253`
    - `test_disposition_preflight.py:184`
- **A4. The fork on the un-anchored card is sound as chosen. The record must move, not the verifier.**
  - 0004's column comment is `card_id uuid,  -- NULL = the un-anchored standing question` (`0004_intake_and_cures.sql:213`). 0003's F-4 says "un-anchored appeals seal card-less with scope" (`0003_cards_and_tuple.sql:20-22`, and the `card_scope` CHECK at `:28-40` admits that).
  - The published verifier refuses that. `verify_libration_export.py:45-46` ("every event lies under a verified card … Nothing rides unanchored") and `:587-593` (`RED [coverage]`). `proof/export.py:19-22` names card-less events as an unbuilt residual.
  - The verifier is a bound file (`tools/stranger_sources.json`), so moving it is an instrument change, and it owes a per-tenant checkpoint first.
  - So the choice stands, and the discriminator is now `concerns ? 'uncovered_claim'` (used at `escalation.py:208`).
  - 0004's comment and the F-4 record become stale. Migrations are append-only, so the correction is a later migration's `COMMENT ON COLUMN` or a records pointer. Under ruling 236 that is reversible and outside the six boundaries, so the hand can proceed with the fork recorded.
  - A consequence for B3: every un-anchored appeal births a permanent card.
- **A5. An appeal nobody holds has no clock.**
  - Driven above: no task, still `opened`. The F14 predicate excludes every card born by an un-anchored appeal, the unheld ones included. An inactive on-call also gives "nobody", as driven.
  - The only surface for such an appeal is `GET /api/console/appeals`.
  - Canon wants "unanswered appeals age into the same visible-escalation machinery" (`ARCHITECTURE.md:1111`), which the maker names as owed. Narrowing the exclusion to routed or answered appeals would keep the waiting clock on an unheld one.
- **A6. "Re-opens it" is read, not built.**
  - Ruling 252's option text says the appeal "re-opens it to a named human". The card's tuple is untouched (`appeal.py:30-37`), and the routed row stands in for the re-opening.
  - The maker's reasoning (no statespec edge; `stale_blocks_terminals`) is recorded in the code. The hand should record that reading against the ruling, or bring it to him.
- **A7. The appellant's words are permanent and outside the shield. This is inside ruling 236's privacy boundary.**
  - `concerns` is immutable (0112's trigger) and no shred reaches it. The maker names this (`appeal.py:58-62`: "it needs a ruling"). The report's own content is scrubbed by `envelope.py`'s `UPDATE spine.reports SET content_text = ''`.
  - A person-data choice halts for him under ruling 236. The hand should bring it to him rather than land past it.
  - The console list shows the words whatever the anchored report's `shield_level` or shred state. `console.queue` withholds content for `elevated` (`0015_console_read_path.sql:125-127`).
  - The `elevated` gap is latent: `git grep -n "UPDATE spine.reports"` outside tests finds only the shred's scrub, and intake never writes `elevated`.
  - The brief expected the words never to reach the console list. They do, by design, because the seat must read what it holds, as the queue shows report text.
- **A8. The seat's appeals read runs on the app connection, not under `spine_console_reader`.**
  - `open_appeals` selects from `spine.appeals` directly (`appeal.py:272-278`), so the only shield is the column list.
  - `console/queue.py`'s header warns that "a projection type with no reporter field is a good type and a weak shield".
- **A9. Entry 32's wording, and the receipt's holder.**
  - "Four docstring passages are struck": I measured three struck passages in the module docstring and one struck code comment at ⑦'s head (`git diff -U0 … | grep -n '^+.*~~'` gives four places over five lines, one span wrapping). One docstring passage was corrected by addition without a strike.
  - "the fire card's ordered story": the check is `assertIn` per literal over the card's events, which tests membership, not order. This predates the branch.
  - The receipt names the holder, not the answerer. A different witnessed seat may answer an appeal routed to another seat: in the drive dean-rivera answered appeals held by ops-lead, and the read said "holds that: ops-lead. Answered: …".
- **A10. Record-expired accepts a paused clock's policy.** I read this from the code and did not drive it. `appeal.py:225-227` checks only that some `retention_clocks` row has the `policy_ref`. The column is `state … CHECK (state IN ('running','paused'))` (`0007_retention_and_residue.sql:183-184`). The brief's "running" is not enforced.
- **A11. The red-first evidence is partial, by the maker's own account.** The maker writes "A corrected run against main was not captured", and "Journey 1's red was not captured before the build". Its teeth rest on sabotages S1–S12, which I did not re-run.

## Could not verify

- **CI's oracle:** I ran Python 3.14.3 only, never 3.12. I did not run the full oracle or the shards (the never-line).
- **The maker's claims about its own session:** I did not run sabotage S1–S12 or the maker's red runs; the mandate did not name them. I could not verify the guard's non-refusal of the `stranger_sources.json` edit ("sed exited 0").
- **Cards with no report:** I did not enumerate every consumer of `spine.cards` that might assume a card carries a report. I checked the worker's pick (`worker.py:441-476`) and `console.queue`, and both JOIN `spine.reports`, so a bare card is invisible to them.
- **The flood drive's card count:** 30 identical reports gave 11 new cards although 28 were answered `queued`. I did not trace the drain.
- **The SMS variant of B1** (a web appeal anchoring on an SMS report by its phone-number ref): I read it from the SQL, which has no channel predicate at `appeal.py:145-148`. I did not drive it.
- **Docker Desktop's setting:** whether the 15.8 GiB setting corresponds to the measured 15.35 GiB MemTotal. I measured only the latter.
- **Whether `elevated` is ever written in production:** I established its absence by grep only. A grep can miss an aliased writer, which the errors ledger records as an absence badly proved.

REFUSED