*Saved by the orchestrator from door 4771 (LK-1 and LK-2 plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4771: PLAN door on LK-1 and LK-2 (investigator 4762's PLAN.md)

## Basis
- **Who I am.** I am door 4771, running as Claude Opus 5.5. My definition pins extra-high effort. The founder asked for high. I ran as defined.
- **Independence.** I made none of what I judge: not the plan, not G-1, not D10, not the prior-art branches, and none of the doors' records. I spawned no agents and delegated nothing.
- **Clock (machine, `date`).** I started Wed Sep 30 23:28:11 IST 2026 and ended Thu Oct 1 00:00:03 IST 2026. The drives ran 23:42:51–23:43:13. Vitest ran 23:51:03–23:52:04.
- **Tips.**
  - r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`: my detached worktree `<S>/4771/wt` was built from W2's store at this commit and has since been removed.
  - `origin/main` `85434a0e`: `git diff --stat aec4670b 85434a0e -- packages web db tools` prints nothing, so the product tree is `aec4670b`'s.
  - The old LK-1 branch is `0c304ea0` (base `555d21e4`). I read its commits `9e5d39cb`, `e18e76f1` and `1cc8f97d` as diffs.
  - C was at `959dccb1` when I read it.
- **What I read whole.**
  - My brief and the standing door brief.
  - The plan (782 lines).
  - The planner's brief.
  - Rulings 64, 70, 89 and 92 (C `exchange/RULINGS_2026-09-24.md`), and 122–170 with the hand's readings (C `exchange/RULINGS_2026-09-30.md`).
  - PR-180, PR-188 and PR-189.
  - THE_HANDOFF §8.
  - Door 4437's report.
  - The r17 bytes for everything I cite.
- **What I read in part.**
  - IF-2 plan v5, §1.1–§1.7.
  - EM-1 v2 and its Errata 1: the migration and landing-order lines.
  - The program's LK entries and queue.
  - Door 4436: §1 and its advisories only.
- **What I ran.**
  - One Postgres container, `spine-intake-test-pg-4771` (port 10272), for one drive script, `<S>/4771/drive_lk1.py`. It uses the product's own functions and routes. The only hook is a pause wrapper around `compose.rendering_artifact`.
  - The D10 v3 census over r17's surfaces, run in memory.
  - Vitest on the two web witnesses.
  - The r17 word guards.
  - `partition()` from `evals/statespec_shards.py`, imported read-only; I never called its `main()`.
  - `check_source()` at r17.
- **Toolchain.** Node v26.0.0 (CI uses Node 22). TypeScript 5.9.3. `web/node_modules` was copied from the 4721 worktree after I confirmed the lock files' sha256 are equal (`b30a7670…` on both sides). I ran no `npm ci`.
- **My slips, disclosed.**
  1. One `cd` in a command chain: `cd /private/tmp && echo ok`, appended to the heredoc that wrote `measure_d10.py`. It changed nothing.
  2. zsh's `$c:w…` modifier broke one `git show` loop, which printed false "0" counts. I discarded them and re-ran with `${c}`.
  3. I temporarily placed two web witnesses in my scratch worktree: D10's ConsoleShell test delta via `git apply -C1`, and G-1's `ApprovalReview.test.tsx`. I restored both with `git checkout --` and `rm`, then confirmed `git status --porcelain` showed 0 lines before removing the worktree.

## Findings by charge

### 1 · The race and its cure
- **The window is open at r17. I drove it** (`drive_lk1.log`):
  - An instruction was typed through the route while `record_approval` sat between its render and its lock:
    - `D2 edit mid-approval: 200 ; approval recorded: True ; notice state approved ; notice instruction == signed? False`
    - (signed "Use the Hargrove Hall entrance until this is cleared." | notice now "Use the Cadwell Commons entrance.")
  - A newer ordinary snapshot was sealed in the same window:
    - `D3 approval recorded: True ; signed snapshot is newest? False ; newest==sealed-mid-approval? True`
  - So the plan's §0.1 is true of the bytes.
- **The one-transaction design and the lineage → card → notice order are sound against the card-first writers.**
  - The writers are `lock_notice_parent`'s callers (`compose.py:788`, `lifecycle.py:236`, `reassess.py:310`), `draft.py:123`, `protect.py:133` and `route/apply.py:95`.
  - Seals happen outside card-lock transactions:
    - `draft.py:275` seals in its own transaction, before the `:120` card-lock transaction.
    - The worker calls `assess_and_draft` at top level (`worker.py:665`, `:1087`).
    - `reassess.py:273` seals outside its `:304` parent lock, and has no production caller.
    - C1a (`confession.py:1363`) runs in its own transaction.
  - The card `FOR UPDATE` holders are `api/app.py:438`, `assign/store.py`, `ride_back.py:403,523`, `triage/handoff.py:765,953`, `triage/ratify.py:274`, `verification.py:358` and `workorder/store.py:474,776`. By grep, none of them calls the seal, the approval or the review.
- **One transaction does hold a card lock and then call the approval, and the plan misses it.** It is C1b, `compose_and_approve_confession`:
  - It takes the card `FOR NO KEY UPDATE` through `commit_action` (`confession.py:492` → `route/apply.py:94-95`).
  - It then calls `record_approval` in the same transaction (`confession.py:588`).
  - Under the plan, that call takes the harm-correction lineage lock after the card. The console's review and approve take lineage then card, and `locked_review_terms` takes its locks before the state check.
  - The plan's §1.2 sentences "the advisory lock is … always first" and "Every card lock taken before it in any transaction is KEY SHARE (… C1b)" are false against `route/apply.py:95`.
  - **I simulated the two statement orders in SQL on my database:** `D5 C1b-order transaction: granted` / `D5 console-order transaction: DeadlockDetected: deadlock detected`.
  - **How it can be reached.** The console asks for a review only for draft or pending_approval notices, and no confession notice is ever in those states outside C1b's own transaction: `reassess.py:196-215` refuses confessions, and IF-2 v5 keeps an ended confession `approved`. So the console half is reachable only by an operator's direct request naming a confession notice on a card during a confession act.
  - **What it costs.** PostgreSQL aborts one of the two (40P01). If the confession act is the victim, it fails after C1a has sealed its irreversible snapshot. Nothing false is sealed and nothing is sent.
  - This cycle is new to the re-cut. At the old base, neither C1b's card lock nor `record_approval`'s parent lock existed: `git show 555d21e4:…/confession.py` has no `commit_action`, and `compose.py` has no row lock.
  - The cure is **A1**.
- **LK-2's token INSERT cannot wait, as the plan says, but its stated reason is incomplete.** The `approvals` INSERT earlier in the same transaction already holds the tenant row's KEY SHARE (the FK to `spine.tenants`, `0006`). The tenant `FOR UPDATE` holders (`triage/handoff.py:277,313`) take no card lock.
- **§1.2's line "the edit waits on the notice lock and then applies" is false.**
  - `0106`'s `forbid_notice_content_change_after_approval` (`0106:178-186`, ENABLE ALWAYS `:241-246`) refuses the waiting UPDATE once the approval has committed. The route answers 409 for it.
  - G-1's own witness 14 asserts `assertRaises(psycopg.DatabaseError)` on exactly that edit (G-1 `test_approval_review.py:434-435`).
  - See A14.

### 2 · The D10 v3 re-cut, instrument by instrument (measured at r17 with v3's own `human_records` over `tools/console_strings.cjs`)

**Census per surface** (parser records / regex strings):

| Surface | Parser records | Regex strings |
|---|---|---|
| CaseRoom | 167 | 41 |
| ConsoleShell | 163 | 31 |
| Escalations | 71 | 18 |
| Quarantine | 80 | 20 |
| **Ruled total** | **481** | |
| LateDisposition | 100 | 93 |
| Dispatch | 186 | |
| Holds | 153 | |
| Ledger | 122 | |
| Storm | 51 | |
| Entry | 8 | |

- **Panel-sentence census (tooth 4).**
  - It goes from regex to parser, per-surface equality, a whole-file sha256 binding, and the count `LEGACY_SOURCE_UNITS + Σ scan_units`.
  - It sees strictly more. Of the 481 records on the ruled surfaces:
    - 175 are covered by TABLE and the shell docket;
    - 306 are not, and all 306 are `literal` or `template` (no `jsx`).
  - Only 3 of the 306 are outside the old catalog's fragments:
    - ConsoleShell's `the switch was refused (${r.status})`, which D10's cure rewrites;
    - Escalations' `'string'` ×2, the W-1 typeof literal (machine).
  - So the plan's catalog of 6 founder-adopted, 7 routine and 4 machine entries fits r17.
  - It exempts nothing the regex refused, apart from the inline-identifier shape door 4437 named; the byte binding refuses that shape instead.
- **Seated words.**
  - LEGACY reproduces at **175** at r17 before LK-1.
  - v3 does change TABLE:
    - `sign:kicker` gains `parts.push('harm correction')` (door 4437 §1.4).
    - Measured: with r17's 87 fragments, CaseRoom:139 `'harm correction'` is uncovered (covered count 174); with v3's 88 fragments it is covered (175).
  - The fragment is therefore required, and the plan's "TABLE … and teeth 1–3 are unchanged in v3" is false (4437 §1.1 marks teeth 1 and 3 as "Input changed"). See A6.
- **`FALLBACK_SITES`.** No `??` among the added lines of the three old commits (`grep -c '^+.*??'` → 0, 0, 0). Untouched.
- **`READER_SITES` / `_GUARDED_THROW`.**
  - The scan stays default-deny.
  - `_code_of` strips comments, so a `COPY` marker between the `const detail` line and the `throw` is lawful (`test_console_lexicon.py:1174-1178` says "nothing between them but whitespace and comments").
  - One row changes and one is added. That is a pin move, as the plan says.
- **`SHELL_DOCKET`.** The 26 strings are unchanged. The matching becomes the 37 shell pieces, and the docket tail becomes a substring test (4437 §1.4). The plan does not carry that disclosure (A6).
- **`UNRULED_SURFACES`.** r17's six entries stay. `validate_entry` refuses a catalog entry on an unruled surface.
- **`LATE_DISPOSITION_PENDING` re-derived under the parser (the measurement the planner could not make).**
  - 100 ordered records against the regex docket's 93.
  - 32 exact strings are shared; 42 unique strings are parser-only; 5 are regex-only (all compound-regex artefacts, including the known false positive `if (!read …`).
  - **Noisier.** By my own classification, 49 of the 100 are code values: `'object'`, `'string'`, `'number'`, `'boolean'`×5, enum keys, `'mono'`×15, `'escrefused'`, the fetch URL template, and similar.
  - **Stricter.** It newly bounds visible copy the regex docket never held: `Read unavailable (${r.status}).`, `Read unavailable. Obligations are unknown.`, `present` / `not present`, `open task`, `· high need`, `· abandoned locally`.
  - This changes what the docket refuses, so it is an instrument change. See A7.
- **Controls I ran at r17.** Both word guards: `Ran 33 tests in 0.585s` / `OK`, reproducing the planner's figure.

### 3 · LK-2's ceiling and the ending
- **Every road to the wire at r17, all confirmed:**
  - `worker.py:862` `run_send` → `claim_for_send` (`send.py:545`) → `proceed_to_wire` (`:547`) → `_drive_queued` (`:730`);
  - `worker.py:883` `release_deferred` → `verify_hold_epoch` (`:1191`) → `_drive_queued` (`:1193`);
  - `resume_send` → `verify_hold_epoch` (`:1096`), which has no production caller.
  - The only provider calls are `send.py:1022` and `:1025`, inside `_drive_queued`. `ride_back.py:636` is a separate rail. IF-2 v5 adds "no new call to a wire" (v5 §1).
  - Direct `_drive_queued` calls exist only in tests (`test_send_worker.py:790,822,865`). D-2(a) leaves those unchecked, which is the plan's stated trade.
- **The SQL leg.**
  - The existing live-token list compare (`dispatch.py:853-860`) already catches revocation, deletion and replacement between the recompute and the UPDATE.
  - The new leg's own contribution is `ct.digest = ca.snapshot_digest`, the kind, and the pinned id. It is what closes a re-key in that window. Confirmed by reading.
- **The null pin never matches.** Measured: `D6 null pin compare: (False, False)`, for a JSON null pin and for an absent key.
- **W-L2c as designed cannot witness the leg.**
  - Its `_race` helper (`test_notify_dispatch.py:208-224`) lands the mutation right after `current_epoch` returns.
  - The plan puts `load_case_token` after the recompute, so the Python courtesy refuses the re-key first, and W-L2c's σ ("drop the digest predicate") stays green. See A2.
- **Beat by beat for a pre-token ordinary approval** (IF-2 v5 §1.2–§1.7):
  - **Beats 1–3.** Recover finds nothing due. The drain claims and pins `case_token_id: null`. `proceed_to_wire` loads, refuses, and `_release` counts the refusal: 1, 2, 3. `dispatch.refused[i].refused` carries the sentence. No wire call. The notice stays `approved`.
  - **Beat 4.** `_recover_sends` runs first. `_DEAD_LETTER_DUE` holds (≥3 and the approval ≥1,800 s old). The item goes to `dead_letter`; the notice goes `approved → pending_approval` with `approval_id` cleared; `notice.send_ended` is staged; the on-call is paged (arm 4).
  - **Then.** A named human reviews and signs through the product's route. `record_approval` mints the case token.
  - **Next beat.** The re-arm admits the item only because `approved_at > dead_lettered_at`. The claim pins the new token, the fence passes, and the notice sends.
  - **A confession** stays `approved`, with last-inch tasks and a page (rulings 131, 154). This agrees with v5.
- **F-2's held rows** are refused every beat until the notice's expiry sweep. The dispatch transaction sets `expiry = COALESCE(expiry, now() + interval '7 days')` when a notice goes to `dispatching`, so the refusals are bounded. They are still sealed once per beat (A13).

### 4 · Ruling 163 against the plan
- Nothing mints for an old approval, backfills, or machine-re-approves.
  - The one new writer is `record_approval`, for the row it just inserted.
  - There is no production writer of `revoked_at` (grep `revoked_at\s*=` outside tests: empty).
  - E-L2's `DELETE` is test-only.
- I found no road by which a pre-token approval can send after LK-2 (the §3 roads, plus IF-2's reset of stranded items back into the fence).
- **The seven modules that insert case tokens:**
  - The token inserts at `test_confession:434`, `test_console_approve:375`, `test_notify_dispatch:91`, `test_walk_join:290`, `test_walking_skeleton:192`, `test_epoch_hold:171,392,588` and `test_q34_q35:113` all follow `record_approval`. Once the product mints, each would hit 0064's index or `issue_token`'s live-token refusal.
  - The fake-digest raw inserts (`b"q33-witness-digest"`, `b"q3435-digest"`) would also be refused by `load_token`'s digest check (`token.py:361-366`).
  - Reading the minted token instead keeps each assertion's meaning: the revocation tests revoke the minted token, and `test_console_approve:380`'s second assertion stays.
  - Nothing weakens a witness, provided the builder does not touch the witness classes (A8).
  - `test_notify_token` mints over raw approvals, so it does not collide.

### 5 · The four re-bindings
- My grep of `/approve` at r17 (`git grep -c`) matches the planner's counts exactly:
  - console_approve 1, reject 1, full_loop_rehearsal 5, lifecycle 3, reason_visible 1, store_hold_api 1, verification 1, walked_reach 1;
  - bound: living_loop 8, journey_2 2, journey_3 1, journey_4 1;
  - web: `CaseRoom.test.tsx` 7. `a11y.test.tsx`'s 2 hits are task names, not the route.
- Of the fourteen bound files in `tools/stranger_sources.json`, LK-1 changes exactly those four.
- By grep, no bound file references tokens or raw approvals, so LK-2 should touch none.
- The ceremony (one digest per changed file, refusal first, bypass door, register) follows entry 23 (`exchange/CHECKER_CHANGES.md:398-411`).
- `check_source()` passes at r17 (it returned a dict; no refusal).

### 6 · The migration and the queue
- **Instruments applied to G-1's 0125 text.** With r17's `strip_comments` and the regexes: `_WEAKENING []`, ALWAYS 0, RLS 0, `_COLUMN_VOCABULARY []`, CREATE shapes `[]`. `test_each_migration_records_itself` keys on `'<version>'` from the file name. `0116` grants are table-level (`GRANT SELECT, INSERT, UPDATE ON ALL TABLES`), so the new column needs nothing.
- **Queue.** PR-180 (2) reads "IF-2 → IF-6 → EM-1 → EM-3 → IF-6b → the program's order thereafter", and the program has LK-1 next. PR-188 does not restate an order, so citing it is loose.
- **EM-1 does not belong in the migration queue.** Its v2 is "## §1 The design (no migration)" and "## §4 The paths (13 files; no migration; no anchor moves)"; its S-2 is only an alternative. Errata 1 puts it behind EM-2 and PII-1 on `main`, and the program's own queue (`PROGRAM-PHASE-1.md:763`) omits it. See A12.

### 7 · The witnesses
- **Predicted first reds I drove at r17:**
  - The review GET returns 404 without a session and with one (`D1 … 404` / `404`). This confirms E-L1 step 2, W-L1-3 ("404 where 401"), and the first red of every carried test that calls `_review` first.
  - A reason-only approve returns **200** (`D7`). This confirms W-L1-2's 422-versus-200.
  - An approve body carrying `review_commitment` gets 422 at r17 (extra=forbid).
- **W-L1-16's prediction is false.**
  - Measured: `D4 B blocked on A's card lock within 5 s: True`; `A then locked the notice without waiting: 0.001s`; `B result: approved`.
  - r17's `record_approval` already takes the card before the notice (PR-38), so the witness is green at the base (A3).
- **W-L1-10** first fails at the base with an error (no `review_opening` column), not with the GET's 404 (A5).
- **W-L1-12** asserts `"Nothing was approved"`, which is G-1's sentence and not D-8(a)'s (A4).
- **Web witnesses under vitest at r17:** `Test Files 2 failed (2)` / `Tests 24 failed | 68 passed (92)`.
  - `ApprovalReview.test.tsx` has two reds, the first `expected '"Old public read."' to contain 'Use the accessible entrance.'`.
  - The switch witness is red: `expected 'the switch was refused (503)' to be 'The switch returned an error response…'`.
  - The malformed-seat cases are red (21).
  - The three "preserves unavailable" cases are **green at r17** (A10).
- **Shards (my run of `partition`).** 153 modules, sizes `[26, 26, 26, 25, 25, 25]`, `check_complete` `[]`. Every shard the plan names is reproduced. With `test_approval_review` added, it lands in S4 and 144 of 153 modules move; governed_handoff moves 6→1 and its races module 1→2. This is exactly as the plan says.
- **Seconds.** Not measured by me (see Could not verify).

### 8 · What the old doors' verdicts are still worth
- The checklists carry: door 4436 §1 (a)–(d), and door 4437's before-and-after table and routes.
- The verdicts do not carry.
  - At `555d21e4`, neither C1b's card lock nor `record_approval`'s parent lock existed. So G-1's lock order was never judged against a card-first world, and the C1b cycle (charge 1) is new to the re-cut.
  - All four surface pins moved (r17 = `7697c8ae21ca4ea6` / `b75f2ca3972c514a` / `46c55d85ae9fb042` / `25f0d355fc31cd47`, reproduced).
  - The ConsoleShell and Escalations bytes differ.
  - The reviewer records bind old entry digests.
- Door 4437's two named guard changes (the TABLE fragment and SHELL_DOCKET's matching) must be re-judged on the re-cut. The plan omits both (A6).

### 9 · Buildability and the forks
- Makers can build from the plan once the advisories below are applied. Without them, they would meet:
  - a green "red-first" witness (A3);
  - a σ that cannot bite (A2);
  - a regex against the wrong sentence (A4);
  - a missing borrowed helper (A9);
  - witness files shared with the builder (A8);
  - an unstated lock step in C1b (A1).
- The forks are the founder's and nothing of his is resolved by the plan.
- F-1 reaches him without a first and a second recommendation. PR-181's own test ("no element added or moved") points toward the mark being owed on LK-1's CaseRoom, which adds elements (A11).

## What a person sees
- **Operator (LK-1).**
  - The sign panel comes from one authenticated review, with W1–W6 ("Audience summary", attribution, limit, "Reload review", "The review could not be verified…", "The review is unavailable.").
  - A stale review gets a 409 sentence in a status line, a fresh review, a cleared reason, and no retry.
  - A colleague's mid-approval edit is refused with 0106's 409, not applied.
- **ConsoleShell.** A malformed seat reads "the seat could not be read". A 503 on the switch reads "The switch returned an error response (503)."
- **Operator (LK-2, pre-token approval).**
  - Beats 1–3: "signed" with nothing sent.
  - Beat 4: the notice is back at "awaiting signature" with Sign and Refuse. No reason sentence appears in the case room (the plan's draft is null); the reason appears on the on-call page (facts only) and on IF-2's rail and Holds surfaces.
- **Recipient.** Nothing until a fresh signature; then the reviewed words. A confession's harmed people are reached by a human (IF-2).
- **Verifier.** `notice.approved` carries `review_commitment` and `review_terms`, with no opening and no digest. Tokens are not in the chain; the plan states this as a limit.

## BLOCKING
**None.**

## Advisory
- **A1. The C1b lock order: apply before any LK-1 maker starts.**
  - Add `lock_lineage(cur, tenant_id=…, card_id=…, harm_correction=True)` as the first locking statement of `compose_and_approve_confession`'s transaction, before `commit_action` (`confession.py:439-492`).
  - Correct §1.2's "advisory always first / only KEY SHARE before it".
  - Add a witness: C1b paused after its card lock while a review of a confession notice on the same card takes the lineage lock asserts no 40P01. Its σ moves the lineage lock back after `commit_action`.
  - Evidence: charge 1 D5, `DeadlockDetected`.
- **A2. W-L2c must land its re-key after `load_case_token` returns.**
  - Either hook the name `dispatch` calls, or put `load_case_token` before the recompute.
  - With `_race`'s `current_epoch` hook, the Python check refuses first and the SQL leg has no witness whose σ bites.
- **A3. Re-state W-L1-16 as green by design at the base (drive D4).**
  - Its signal is its σ, notice-before-card.
  - It is red at the base only through a TypeError if it passes G-1's new keywords, which is not the failure mode it names.
- **A4. W-L1-12 must assert the sentence the build will carry.** Under D-8(a) that sentence contains no "Nothing was approved".
- **A5. W-L1-10's first failure at the base is an error.** Its `SELECT review_opening` has no column at r17. The plan's "404 except where stated" should state it.
- **A6. §1.3 must carry v3's two changes to the incumbent instrument.**
  - The 88th TABLE fragment on `sign:kicker` is required (measured 175 against 174).
  - SHELL_DOCKET's 37-piece matching and its substring tail.
  - Both belong in the register entry and in the bypass door's charge.
- **A7. The LateDisposition docket re-derivation gets its own register entry** (the plan's §8 step 7 has one). The bypass door should be given these numbers:
  - 100 records against 93;
  - 49 of 100 code values, by my classification;
  - 42 parser-only strings, including visible copy never bounded before.
- **A8. Name how "witnesses untouched by the builder" is checked where witness and fixture share a file.**
  - The shared files are `test_console_approve`, `test_notify_compose`, `test_notify_dispatch` and `test_epoch_hold`.
  - Use 4648's AST comparison of the witness tests, or give the fixture repairs and the rewrite of the existing race witness to the witness maker.
  - Remove `ConsoleShell.test.tsx` from LK-1c's list: it is also under LK-1a, and LK-1c builds the cure it witnesses.
- **A9. Add `_understanding` to E-L1's and E-L2's borrowed LivingLoop helpers.**
  - `_beat` calls it (`test_living_loop.py:558-566`).
  - Journey 3 borrows it (`test_journey_3_recipient_guided.py:221`).
- **A10. Name the three ConsoleShell "preserves unavailable" cases as green-by-design regression guards.** They pass at r17 (measured).
- **A11. Give F-1 a first and a second recommendation now.**
  - The plan's no-mark default leans on PR-181, whose own test (no element added or moved) points the other way for a CaseRoom that gains a summary, attribution, limit, reload and status line.
- **A12. EM-1 takes no migration slot.**
  - Its v2 has no migration, and the program's queue line 763 omits it.
  - EM-3 depends on EM-1 (`PROGRAM-PHASE-1.md:740`), and EM-1 waits on PII-1 landing on `main`. So LK-1 should take the slot when ready (the program's own mitigation), not wait behind EM-3.
  - Cite PR-180 (2), not PR-188, for the order.
- **A13. F-2's refusal is sealed once per beat per held notice until its expiry sweep.** That is up to seven days when the dispatch transaction set the expiry. Name the volume (seed count 0).
- **A14. Correct §1.2's "the edit waits … and then applies".** 0106 refuses it after the approval commits (409), as G-1's witness 14 asserts.
- **A15. Text corrections.**
  - The ledger path is `exchange/CAPABILITY_LEDGER.md`.
  - "Anchors 106 and 64" are r17's values; by LK-1's base IF-2's guard trigger will have moved the ALWAYS anchor. The claim that holds is "LK-1 moves neither".
  - "Cannot wait" should cite the tenant FK's KEY SHARE, already held by the `approvals` INSERT.
- **A16. Narrow the plan's could-not-establish items.**
  - §9 item 6: `test_console_ledger.py:226` pins `notice.approved` payload keys `["approval_id","notice_id"]`, but on a direct `record_approval` call with no review (`:187`), so G-1's optional keys leave it intact.
  - §9 item 4: of the eight raw-approval modules, five have no wire call (grep). `test_send_worker`'s raw approval feeds direct `_drive_queued` calls. Only `test_terminal_organ` and `test_verification` remain to be run.
- **A17. The review GET takes the card and notice with write-strength locks for a read.** Each case-room load then serializes with every card-first writer on that card. This is acceptable under D-5(a); state the ceiling.

## Could not verify
- Every seconds figure, including E-L1, E-L2, `ApprovalReview`, the guard with Node, and the shard additions. The r17 web-witness wall times are timeouts, not measurements.
- LEGACY, the machine instances and the catalog on LK-1's **built** bytes. I measured only r17 before the build.
- CI, Linux and Node 22.
- IF-2's names and payload. They are unbuilt, so the beat-by-beat account in charge 3 rests on v5's text.
- The LK-2 witnesses' first reds at LK-2's base (LK-1 and IF-2 integrated).
- Which transaction PostgreSQL would abort in a production run of the C1b cycle.
- Whether `test_terminal_organ` and `test_verification` reach the wire.
- The design door's call on the mark.
- Door 4436 read whole. I read §1 and its advisories.
- The fictional seed's approval count. I did not repeat the planner's measurement; my database held only my drives' four approvals and 0 tokens.

## Closure
- **Container.** `spine-intake-test-pg-4771` was created and removed by `db_util.start_db` / `stop_db` (`docker rm -f -v`). `docker ps -a --filter name=spine-intake-test-pg-4771` prints nothing.
- **Volumes.** The machine's four dangling volumes are dated 2026-09-12 and 2026-09-15. They are not mine and I did not touch them.
- **Processes.** No process of mine is running.
- **Worktree.** Removed. `git worktree list | grep -c 4771/wt` → 0, and porcelain was 0 before removal.
- **Scratch files.** Written only under `<S>/4771/`:
  - `drive_lk1.py`, `drive_lk1.log`
  - `measure_d10.py`, `ld_parser.json`, `uncovered_r17.txt`
  - `vitest_witnesses.log`
  - `g1.diff`, `d10.diff`, `cr.diff`, `d10_shelltest.patch`
  - `v3_guard.py`, `console_strings.cjs`, `g1_test_approval_review.py`, `g1_mig.sql`, `ApprovalReview.test.tsx`
- **Harness refusals.** The harness refused nothing.

SAFE
