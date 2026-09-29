*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the door did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed. The scratch files beside this file are the door's own.*

# DOOR 4687: the plan for the SMS distress card (investigator 4683), read against the bytes and measured

## Basis
- **Who and how.** Door 4687, Claude Opus 5.5. The brief says my definition pins xhigh effort and the founder asked for high. I ran as defined and cannot observe the setting myself. I built nothing, edited no worktree but my own scratch one, and committed nothing.
- **Interrupted and resumed.** A network failure stopped me at about 01:02 IST. On resume (01:05:50 IST) I measured:
  - `git -C $WT status --porcelain` printed nothing; HEAD was `276fde735d2e0a0aef960a2f956c703a3ca380c2`.
  - `docker ps -a --filter name=spine-intake-test-pg-4687` printed nothing.
  - The scratch directory held only `wt`.
  - Nothing had been applied and no run was in flight, so every measurement below was taken after the resume.
- **The tree.** `$WT` = `…/scratchpad/4687/wt`, a detached worktree at `276fde73`, added from the platform-landing repository.
  - `git diff --stat 2360c011 276fde73` → `ARCHITECTURE_MAP.md | 5 ++---` only.
  - Every performer anchor the plan cites matched at `276fde73`: `_UNDISCOVERED` :837, `_discover` :985, the pass-1 loop :1493-1494, the pass list :1423, the `discovered` definition :1442-1443, `_fictional` call :1487, `_INVALID` :822, `_DUE` :894, `_PAGE_OWED` :904, `_UNPAGED` :910, `_page_owed` :1326, `_isolated` :1377, `_nominate` :1403.
  - Trivial drift elsewhere: `BEAT_SECONDS` is worker.py:343 (the plan says :341, a W2 anchor); the legacy SMS test is test_governed_handoff.py:1818 (plan :1817); its `member_sms` literal is :1823 (plan :1822).
- **Read.** The plan whole. PR-126 whole (`PRESUMED_RULINGS.md:1413ff` in the records checkout at `598832b0`). Contract 4650's lines 13, 43 and 65. THE_HANDOFF §8 with the 8.8 index.
- **Runs.** Worker 4687, container `spine-intake-test-pg-4687`, port 10188 (5501+4687). Every run was `SPINE_TEST_WORKER=4687 PYTHONPATH=$WT python3 -P …`.
  - `-P` keeps the continuation checkout's `packages/` off `sys.path`. My probe printed that `handoff.py` was imported from `$WT`.
  - Python 3.14.3, Docker 29.8.1.
- **Slip, disclosed.** One read-only command began `cd /tmp && git -C … show 276fde73:<path> | grep -n …`, which is a `cd` in a chain against the brief's wall. It wrote nothing and read only committed blobs.
- **Walls.** No walled path was opened. The Holds sentences file is cited from `web/src/console/Holds.tsx:88` by path only.
- **Closure.**
  - `git worktree remove --force $WT` → exit 0; `git worktree list | grep -c 4687` → 0.
  - `docker ps -a` has 0 containers matching `pg-4687`.
  - Every removal of my container went through `db_util._RM` (`docker rm -f -v`). The machine's four dangling volumes were created 2026-09-12 to 2026-09-15, none in my window.
  - `git -C <W2> status --porcelain` is empty.
  - My scripts and logs remain only under `…/scratchpad/4687/`.

## Part 1
1. **§0.1: CONFIRMED on all six claims.**
   - An SMS report is `member_sms`: `SMS_CHANNEL` app.py:228, submitted at :789.
   - Every report gets a new card: intake.py:154-176 inserts the card, then the report, then `report.received` in one transaction.
   - Nothing moves a report to another card: the only product `UPDATE spine.reports` is `store/envelope.py:64`, which shreds content.
   - The render route refuses every non-web report: app.py:443-446.
   - Nothing else moves an overlay off `engaged`:
     - app.py:501-503 is the only such writer.
     - `release.py:52-56` moves only from `contact_attempted`.
     - No `commit_action` caller passes an `overlay_*` action (all 18 call sites listed by `git grep "commit_action("`).
     - No SQL writer: `git grep -i "overlay *:\?= *'"` over the migrations finds only reads.
   - The terminal block: `overlay_blocks_terminals` at 0003:69-71.
2. **§0.2: the surfaces and the quoted Holds sentence are CONFIRMED** (Holds.tsx:365-368, verbatim). **The headline, "no human is told by push that a person in danger texted", is CONFIRMED.**
   - **The detail sentence is WRONG.** The plan says the only push that can ever reach this card is the generic waiting-card page, at least 240 minutes late.
   - In fact the incumbent page organ's arm 1 pages every open escalation task after hours (paging.py:204, :208). `sweep_stale` opens four task kinds on a card:
     - `notice_draft` (escalation.py:188; urgent clock 30 min, 0115:144-145);
     - `card_waiting_<base>` (:204);
     - `assignment_ack` (:242);
     - `card_waiting_owner_assigned` (:306).
   - A routed and drafted SMS card (journey 1's ③ is routed and drafted in BEAT 1) can therefore draw a generic after-hours page from about 30 minutes. None of these pages names danger, so the headline stands.
3. **§0.3: CONFIRMED, by reading and by measurement.**
   - `eh_predecessor` returns `no_compatible_predecessor` when there is no stage (0127:370-380).
   - The INSERT branch is 0127:768-803; the shape check is 0127:173-178; the absorbing branches are as the plan cites.
   - Measured: W1's list item read `manual_required`, `no_compatible_predecessor`, `discovery_only`, `first_due_at` None, `predecessor` None, `artifact_id` None, `unassigned`, `attempts []`, `recorded_seam`.
   - **No migration is needed:** the 11-line hunk alone was green on every run below.
4. **§0.4: CONFIRMED.** By reading of `_MOVABLE`, `_OWED`, `_EXPIRED`, `_RECONCILE`, `_RESTORABLE` and `_DUE`. Measured in W1:
   - BEAT 1's organ: `discovered 1`, `pages {sent 1}`, `manual {}`, `bound 0`, `claimed 0`.
   - BEAT 2: every count 0.
5. **§0.5: CONFIRMED, measured.**
   - The page acknowledgement → 200 with `acknowledged_by: dean-rivera`, and the episode reads `acknowledged_seam`.
   - The claim → 200, owner `dean-rivera`, `active`.
   - The confirmation → **409** with `{"detail":"the overlay is 'engaged', not 'contact_attempted' — a handoff can be confirmed only after the deflection was actually rendered to the person (§5.8's order: engaged → contact_attempted → handoff_confirmed)"}`.
6. **§1.1: CONFIRMED for the four named exclusions.**
   - Measured: W1's never-rendered web control was not taken; W2's mixed card (b) and report-less card (c) were not taken.
   - The queued-web half is excluded by the same clause (reading).
   - **Found:** the clause that separates a danger word from every routine text, `c.overlay='engaged'`, is in the sketch but no witness guards it. See B1.
   - Left out, rightly for this unit:
     - a bare reserved word (S3; see A5);
     - a never-rendered web tripwire card (see A7).
7. **§1.7's bound: WRONG as a bound on pages.**
   - **What is right** is the intake bound, which bounds cards: at most 20 `unverified` reports per tenant × channel per rolling 60 s (damper.py:84-87, :484-488). Both drain paths gate on headroom (damper.py:800-805; intake/worker.py:169). So the long-run average holds at about 1,200 pages an hour.
   - **Pages are not bounded that way:**
     - Pass 5's `_UNPAGED` is unbounded and pass 1b discovers 20 per sweep. A backlog after downtime therefore pages 20 per beat, which is 40 per 60 s at `BEAT_SECONDS = 30`.
     - Episodes accumulated while no on-call contact exists all page in one beat once a contact is configured. Measured in W4: 25 in one beat.
8. **§4's table: CONFIRMED on every row checked.**
   - `test_notice_templates` scans for `spine.notice_templates`, `t.body` and `SELECT body` (:1778-1796); the new SQL contains none of them.
   - `test_suite_integrity`: its AST rule (:282-351) requires `start_db()` in the class. The plan omits that the class also needs `cls.api`; see A4.
   - `test_archmap`: `python3 -B -P $WT/tools/archmap.py --check` with the arm applied → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. The map records only public symbols' first docstring lines (archmap.py:131-162).
   - `test_fictional_register`: the 555-01xx rule is at :882-896.
   - Shards: `partition(discover(), 6)` → 153 modules; `test_overlay_release` is in shard 5 (25 modules) and `test_governed_handoff` in shard 6.
   - Journey 1, terminal organ, triage exits, living loop and C-W3/C-W15/C-W29 are green with the hunk (Part 2).
   - The claim that only journey 1 is an E\* test with an SMS tripwire card and a beat holds. `git grep` finds the other SMS-and-beat modules (journey 3, full-loop, health seam) post only a STOP or an empty body.
9. **S3: I agree with the orchestrator — right in substance, inexact in words.**
   - `tripwire.py` names "emergency" only in comments (:4, :7, :141, :277, :278). No lexicon term is any of the four.
   - Measured `tripwire_hit` → False for `'EMERGENCY'`, `'911'`, `'URGENT'` and `'SOS'`.
   - The plan misses one thing: `forced_redirect` is set only when the whole stripped body equals one word (app.py:749, :766). `'SOS 911'` measured False on the tripwire and is not a keyword, so it gets neither the redirect-first reply nor a hold. See A5.

## Part 2
The two scratch scripts are `…/4687/apply_hunk.py` and `…/4687/drive_w.py`.
- `apply_hunk.py` applies the plan's §1.2 constant and two-line loop, the loop re-indented to `sweep`'s four spaces.
- `drive_w.py` imports `test_governed_handoff as gh` and `test_living_loop as living` and copies no product code.
- After every variant, `git checkout -- packages/spine/triage/handoff.py` and `git status --porcelain` printed nothing.

1. **Journey 1 with the hunk:** `python3 -P -m unittest -v packages.spine.tests.test_journey_1_member_reports` → `Ran 1 test in 20.378s` / `OK`.
   - A probe run (`j1_probe.py`, which reads the DB before teardown) showed ③'s SMS card as `('member_sms','engaged','active','manual_required','no_compatible_predecessor','discovery_only','unconfigured_contact', 1 folded progress event)`, with 0 on-call rows and 0 emergency pages. The export was still GREEN.
   - At the pristine base: `Ran 1 test in 20.625s` / `OK`. So journey 1 does not refuse W1's σ, and W1 has signal.
2. **W1, driven:** `python3 -P drive_w.py` with the hunk → `Ran 4 tests in 18.170s` / `OK`.
   - **Legs 1–10 and 12–13 held as the plan says:**
     - The page's `subject_id` is the episode, its `card_id` the SMS card, its channel `seam`.
     - Privacy: the page row, the `page.sent` payload and every progress payload carry neither the From number, nor its digits, nor the label, nor "smoke".
     - The `page.sent` payload keys are `_actor, ack_deadline, channel, contact (the on-call ref), page_id, subject_id, subject_kind`.
     - Time: `received_at 19:46:38.676587 ≤ origin_at .746286 ≤ sent_at .766489` (UTC).
     - The second campus, with a ratified `fake_auto` artifact and the fake in the seam: `manual_required / no_compatible_predecessor`, artifact None, owner None, no attempts, `cutc_store == ([], {})`.
     - BEAT 2: `discovered 0`, `pages.sent 0`, one episode, one `discovered` fact.
   - **Leg 11 as written fails:** `psycopg.errors.UndefinedTable: relation "spine.deliveries" does not exist`. 0070:139 dropped the table. With `spine.delivery_projections` substituted, it held. See A1.
   - **Leg 14 held, and settles what the plan could not establish.** The published verifier, in its own process, printed: `GREEN: 2 anchored card(s); all 6 events covered and verified against your CA bundle(s) (head pinned and reached)`.
     - The SMS card's verified chain, in order: `report.received` (human; the fictional From number, incumbent) → `redirect.handoff_progress` `discovered` (system_job `emergency_handoff_worker`) → `page.sent` (system_job `paging.sweep`) → `page.acknowledged` (human `dean-rivera`) → `redirect.handoff_progress` `owner_claimed` (human `dean-rivera`).
     - The first progress fact reads `to_phase manual_required`, `reason_code no_compatible_predecessor`, `predecessor null`.
     - `staging_quarantine` rows on the seed campus: 0. Unfolded staging rows on the SMS card: 0.
     - **The fold seals all three facts and quarantines none.**
3. **Bare-engaged modules with the hunk:** `python3 -P -m unittest -v packages.spine.tests.test_terminal_organ packages.spine.tests.test_triage_exits packages.spine.tests.test_living_loop` → `Ran 84 tests in 76.503s` / `OK` (28 + 36 + 20). Also, with the hunk, C-W3, C-W15 and C-W29 → `Ran 3 tests in 96.345s` / `OK`.
4. **The σs, each applied after the hunk and then reverted:**

| σ | what was removed | W1 | W2 | W3 | E\* |
|---|---|---|---|---|---|
| W1's σ (the pristine base) | the pass-1b loop | **FAIL** at the list leg: `Lists differ: [] != ['154faf27-…']` (leg 5, as the plan predicts) | FAIL, taken `[]` | FAIL, `0 != 20` | journey 1 green (item 1) |
| σ1 | the `NOT EXISTS(<>'member_sms')` clause | ok | **FAIL**, taken `['a_sms','b_mixed']` | ok | none has a mixed card (reading) |
| σ2 | the `EXISTS(='member_sms')` clause | ok | **FAIL**, taken `['a_sms','c_reportless']` | ok | terminal organ, triage exits, journey 1 and living loop → `Ran 85 tests in 90.966s` / `OK`: none refuses σ2, which answers the plan's §9 open question |
| σ3 | the `NOT EXISTS emergency_handoffs` clause | ok (BEAT 2's `discovered` stays 0 through ON CONFLICT) | ok | **FAIL**, `20 != 21` | none has 21 SMS cards (reading) |
| **σ4 (mine)** | `AND c.overlay='engaged'` | ok | ok | ok | journey 1 `OK`, while its two ordinary SMS cards became `manual_required / no_compatible_predecessor / unconfigured_contact` → **B1** |

   **W4 (mine, the page bound):** 25 direct-fixture SMS cards and no on-call contact.
   - Beat 1: discovered 20, `unconfigured 20`. Beat 2: discovered 5, `unconfigured 5`.
   - Then one on-call row. Beat 3: `pages {'sent': 25}`, spread `0:00:00.184029`.
5. **Runtime, measured with the hunk:** `drive_w.py --durations 10` → W1 0.894s, W2 0.103s, W3 0.361s, W4 0.591s; the class took `Ran 4 tests in 18.028s`, of which the DB build is about 16.6 s.
   - `test_overlay_release` today: `Ran 8 tests in 15.682s` (`time -p` real 15.91).
   - **The new class adds about 17.4 s to shard 5:** one DB build plus about 1.4 s of W1–W3. The module goes from about 16 s to about 33 s.

## Part 3
- **Can the arm pre-empt a card that could still become eligible? No, by any product path.**
  - An SMS-only card can gain a `member_web` stage only if a web report joined it. Intake makes a new card per report, and the render route refuses non-web reports.
  - Only a future merge performer could do it; D3's ponytail names that trigger.
  - A mis-nominated card would still be recorded truthfully, because the guard derives its reason under the card lock.
- **Starvation.**
  - The arms have separate `LIMIT`s and pass 1 runs first, so neither starves the other.
  - The arm's own self-starvation is guarded (W3, σ3).
  - A campus with many SMS cards and no on-call contact gets at most 20 discoveries per beat, each marked `unconfigured_contact` once. Measured in W4: nothing new after beat 2. The steady state is two scans per beat.
- **What discovery changes that the plan does not say:**
  - No new hold: `git grep emergency_handoffs` finds only `triage/handoff.py` and 0127 reading the table.
  - No terminal is newly forbidden: I2 already forbids it.
  - No queue order changes: the queue reads cards and reports.
  - **The pages multiply:** the immediate emergency page, plus every incumbent after-hours escalation page of the four kinds in Part 1 item 2, plus the burst on configuring a contact (A2).
  - **The open list fills:** `read_handoffs` orders oldest-first with a default limit of 50, and SMS episodes never leave it until FF-8. Old SMS obligations will fill the first page and push a new emergency later (A2).
- **The enclosure is honest.** On a real campus nothing is discovered and no screen claims a page. The only false sentence remains the incumbent Holds one (S2).
- **Privacy: nothing new** carries the sender's number or words (measured, Part 2 item 2). The export's `report.received` actor is the From number, which is incumbent and session-gated. The claim's `reason` is operator free text sealed into the export, which is an incumbent class.
- **The forks.**
  - FF-8's options are real. Option A needs no migration (0127:939-951 keys on the overlay and a human fact).
  - FF-8's options are incomplete (A6).
  - S1's evidence is wrong (A2); S3's is incomplete (A5).
  - Nothing is written as a fork that is ordinary engineering. The one founder matter that could be decided by accident, a new reason word, is correctly put inside FF-8.

## BLOCKING
**B1. The clause that makes this "a danger word" has no witness.** The arm's `AND c.overlay='engaged'` is the only thing that separates a person who texted a danger word from every routine text. The plan enumerates W2's failure modes as a web card, a mixed card, a report-less card and a foreign engaged card. It never names "an ordinary SMS report is taken", and none of W1, W2 or W3 contains an `overlay='none'` SMS card. I measured the sabotage (σ4: drop `AND c.overlay='engaged'`). W1, W2 and W3 stayed green, and so did journey 1 (`Ran 1 test in 19.563s` / `OK`). Meanwhile journey 1's two ordinary texts (② "receipt, SMS") became permanent `manual_required / no_compatible_predecessor` emergency obligations, each owed an immediate window-blind page, and they never leave the open list. No E\* test can refuse it: journey 1 is the only one with ordinary SMS reports and a beat (`git grep`, Part 1 item 8). A maker who follows the plan writes the right clause, but no witness would catch its loss. That is the doctrine's "enumerate the failure, then the witness that bites", unmet on the unit's central distinction. **Cure (one card, one σ):** add to W2 a fourth card (d), an ordinary SMS through the real webhook with no danger word (for example "The fictional study lamp needs a new shade <label>", `overlay='none'`), and assert the taken set is still `{a}`. Its σ4 is "drop `AND c.overlay='engaged'`" → (d) is taken → red. The run above measured that it bites.

## Advisory
- **A1. W1's leg 11 names a table that does not exist.** "No `spine.deliveries` row" errors with `UndefinedTable`, because 0070:139 dropped it.
  - The one delivery truth is `spine.delivery_projections` (0070's header). With it substituted, the leg held.
  - Correct it in the maker's brief. Left as written, W1 errors after the build.
- **A2. §1.7 and S1's figure is an intake rate, not a page bound (Part 1 item 7; W4).**
  - Pass 5 is unbounded. Configuring an on-call contact pages every accumulated SMS distress card in one beat (25 in 0.18 s). Because SMS episodes are unclosable, that means every SMS distress card ever texted on the campus.
  - A backlog pages 20 per beat.
  - S1's option (b) caps discovery and does not bound that burst.
  - The open list is oldest-first (`read_handoffs`, limit 50) and SMS episodes never leave it, so new emergencies sink below old ones.
  - Correct §1.7, §3 (operator) and S1 before S1 reaches the founder.
- **A3. §0.2's "only push" sentence is wrong in detail; the headline holds.**
  - A routed SMS card can draw after-hours pages from `notice_draft` (30 min urgent), `card_waiting_owner_assigned` and `assignment_ack`, as well as `card_waiting_<base>`.
  - §3's "a second, generic waiting-card page" should name all four kinds.
- **A4. Paste-readiness.**
  - The saved sketch's loop is indented 2 and 6 spaces, which will not parse inside `sweep` (4 and 8).
  - W1's class must also set `cls.api = importlib.import_module('packages.spine.api.app')`: `gh.handoff_fixture` reads `case.api.app`, and the plan names only `start_db`.
  - Minor anchor drift: worker.py:343; test_governed_handoff.py:1818 and :1823.
- **A5. S3 is incomplete as founder evidence.**
  - A reserved word inside a longer text (`'SOS 911'`, measured) gets neither the redirect-first reply nor a hold. It gets only the standing line at the end (app.py:749, :766, :826).
  - Also, `tripwire.py` does mention "emergency", in comments only.
- **A6. FF-8 lacks a canon-preserving option.** A named human records their own contact attempt (for example, a call-back), moving `engaged → contact_attempted` by a human act. The incumbent confirm route and contract 4650:27's `contact_attempted` CAS then apply unchanged, and §5.8's enumerated order is kept. Its costs are a human-act route and possibly a surface word, which is his vocabulary. Offer it as option E, so he chooses among complete options.
- **A7. Name the web analogue in the record.** A web tripwire card whose render callback never arrives also sits `engaged`, unpaged, forever: that is contract §1's exclusion (plan v2:224). After this unit the texter is paged and that web reporter is not. §0.2 and the fork list should say so, so that "seen by no one on call" does not read as closed.

## On the orchestrator's provisional answers D1–D8
- **D1, FIRST: agree.** In product the two forms are equivalent (two channels, one report per card). FIRST also keeps a future channel out until someone decides.
- **D2, FIRST: agree.** Neither arm can starve the other, by structure.
- **D3, FIRST with the ponytail comment: agree.** The comment should also say why not re-reading is safe: the guard derives every recorded value under the card lock, so a mis-nomination is recorded truthfully. Name the merge performer (G-A15-a) as the revisit trigger.
- **D4, FIRST: agree.**
- **D5, FIRST: agree.** Measured cost: about +17.4 s to shard 5. The class needs `cls.api` (A4).
- **D6: I would decide FIRST, not SECOND.** After this unit, C-W3's docstring lists "an `engaged`-only card discovered" as a failure mode and "(d) an engaged-only card → no episode" as a leg. Both become false for an SMS card. PR-126(4) itself calls this "a witness expectation changed under this ruling, by a maker, judged by a door". A false witness docstring is the stale-docstring class this campaign has already paid landings for, and amending it costs two words and, under ruling 64's reading, a second door. This is a judgment, not a blocking ground; if SECOND stands, W2's docstring must carry the web-half sentence as the orchestrator wrote.
- **D7, FIRST: agree.**
- **D8, FIRST: agree.** The folded second-campus leg is inside W1's measured 0.894 s.

## Could not verify
- **The 30-minute stale seal of an SMS emergency page.** It is `acceptance_`-only territory and needs a real 30-minute wait; I read it (0120:223; `_page_stale`) and did not run it.
- **The whole of `test_governed_handoff` and `test_governed_handoff_races` with the hunk.** I ran only C-W3, C-W15 and C-W29. Likewise `test_deflection_channel`, `test_sms_help`, `test_sms_inbound`, `test_notice_templates`, `test_suite_integrity` and `test_fictional_register` were not run; they are claimed by reading and grep.
- **σ4 against the entire suite.** Only W1–W3 and journey 1 were run; the other modules are cleared by `git grep` (no ordinary SMS report together with a beat). I did not run the full oracle, by the never-line.
- **The plan's docstring and comment edits.** They were not applied, per the brief. Map stability under them is established by reading `archmap._first`; the `--check` run covered the arm only.
- **CI shard timings.** Local wall times only.
- **Survival of the Cut C cure.** The base `276fde73` is unjudged. If its doors change `sweep`, `_discover`, `_UNPAGED` or `_page_owed`, every measurement here is re-owed.
- **The Holds sentences file.** Walled; not read.
- **My own effort setting.** I cannot observe it.

REFUSED
