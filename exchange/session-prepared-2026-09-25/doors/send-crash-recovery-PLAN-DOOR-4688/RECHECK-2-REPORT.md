*Saved by the orchestrator from door 4688's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# DOOR 4688 — re-judgment of plan v2 for send-crash recovery AS AMENDED (Amendment 1, PR-136)

## Basis

- **What I read.**
  - Amendment 1, whole: `…/scratchpad/4684/PLAN-V2-AMENDMENT-1.md`, 38 lines by `wc -l`.
  - PR-136: `PRESUMED_RULINGS.md:1493-1499` in checkout C, which is now at `2bcad017`.
  - Plan v2, carried from my previous re-judgment.
- **W2 is unchanged at `1be34465a26686865a02027b66069b2bfc4de706`**, with a clean tree. I read product files with `git show 1be34465:<path>` and ran nothing from W2.
- **I drove the amended locks in my scratch database.**
  - Container `spine-intake-test-pg-4688`, image `postgres:18-alpine`, server 18.6, `read committed`.
  - I started it when `docker ps` showed only one other agent's database (4691) and no root run.
  - Driver: `…/scratchpad/4688/drive_b1_amend.py`. It uses the definitions of my earlier driver plus eight new scenarios, B1–B7, listed below.
  - Log: `…/scratchpad/4688/drive_b1_amend.log`. It ends `DRIVE COMPLETE: 8 scenarios`, rc=0.
  - **Limit of the drive.** Its strand predicate is v2's, without the amendment's new expiry clause. That clause does not bear on lock semantics, and no scenario uses an expiry except B7's read query.
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.
- **I edited nothing in any tree.**

## A. Is the unbounded wait gone on every path?

**On the outbox item lock, yes.** The amended statement 1 is `… AND o.state = 'executed' FOR UPDATE SKIP LOCKED`. Measured:

- **B4 — another reaper holds the item.**
  `B4 two reapers, the second skips :: {"r1_stmt1": [[1]], "r2_stmt1_skip": [], "r2_seconds": 0.002, "r1_rest": [[[1]], 1], "final": {"item": ["pending", null, 1], "notice": "approved", "rows": 0}}`
- **B3 — a claimant past its lock and past its notice update, uncommitted.**
  `B3 … :: {"claimant_lock": [[…]], "notice_cas": 1, "mint": 1, "r_stmt0": 1, "r_stmt1_skip": [], "r_seconds": 0.403, "next_pass_stmt0": 0, "final": {"item": ["executed", "fictional-w1", 0], "notice": "dispatching", "rows": 1}}`
  - `r_seconds` is statement 0 (a plain read, which never waits) plus statement 1, which skipped.
  - After the claimant commits, the next statement 0 does not list the item.
  - A claimant that is instead *waiting* at the notice update also holds the item, and the reaper skips it the same way. The skip depends only on the lock being held.
- **The reaper's other statements cannot wait on the item.** Statement 0 and statement 2 are plain reads. Statement 3 updates a row the reaper already holds. The claimed-arm compare-and-swap meets only single autocommit statements, which the server completes whatever their client does.

**Does skipping make the reaper spare a true strand forever? Only a claimant that never lets go. That case is a ceiling, not a new hole, and the amendment does not state it (A2).**

`B7 a claimant that never lets go … :: {"claimant_lock": [[…]], "reaper_passes_while_held": [{"stmt0": 1, "stmt1_skip": []}, {"stmt0": 1, "stmt1_skip": []}], "listed_by_the_read_while_held": 0, "server_ended_the_idle_transaction": true, "reaper_after": [[[1]], [[1]], 1], "final": {"item": ["pending", null, 1], "notice": "approved", "rows": 0}}`

- While the claimant holds the item, every reaper pass lists it and skips it, and the amended `refused` read does not list it: `attempt_count` is 0 and there is no expiry.
- Only the server ending the session let it go. In my drive that was a 3-s `idle_in_transaction_session_timeout`, set on the claimant's session; the tree sets none (`worker.py:372-400`). The next pass then reset the item.
- This is not a new hole: before the unit, the same item was stranded for good.
- But the claimant may still wake and commit, so skipping it is correct, not a gap.

## B. The claimant skips too — judged as a decision

**Failing closed on a locked item is always safe.**
- The claimant's transaction rolls back before the notice update, so nothing is minted.
- The item stays `executed` under the claimant's own claim, which is the same state as any post-fence strand. The reaper resets it after the lease and the grace.
- Skipping can only remove sends, never add one.
- Only two things can hold the item when a claimant asks for it:
  - a reaper inside its per-item transaction;
  - a same-string claimant after a PID collision, where the notice compare-and-swap still decides who sends.

**Measured:**
- **B1 — the claimant meets a reaper that will reset.**
  `B1 … :: {"r_stmt1": [[1]], "claimant_lock_skip": [], "claimant_seconds": 0.002, "r_stmt2": [[1]], "r_stmt3": 1, "final": {"item": ["pending", null, 1], "notice": "approved", "rows": 0}}`
  The outcome is the same as S1 when the claimant waited, but without the wait.
- **B2 — the S5 double race with both sides skipping, then the later reset and the send.**
  `B2 … :: {"r2_stmt0_before_reset": 1, "r1": [[[1]], [[1]], 1], "fresh_claim": 1, "fresh_fence": 1, "r2_stmt1_skip": [[1]], "fresh_claimant_lock_skip": [], "fresh_claimant_seconds": 0.003, "r2_stmt2": [], "after_the_race": {"item": ["executed", "fictional-w3", 1], "notice": "approved", "rows": 0}, "r3": [1, [[1]], [[1]], 1], "g_claim": 1, "g_fence": 1, "g_lock": [[…]], "g_cas": 1, "g_mint": 1, "final": {"item": ["executed", "fictional-w4", 2], "notice": "dispatching", "rows": 1}}`
  After aging the lease by fixture, one later reset and one mint: late, and sent once.

**Is the stated cost the whole cost?** Yes, with one exception. The plan's `EpochStale` sentence says the item "is no longer this claimant's executed claim — it was returned to re-validation". In B2's case that is false: the item is still this claimant's `executed` claim, only held for a moment (A3).

**Can both sides skip each other forever? No deterministic livelock; the bound is probability, not construction.**
- A claimant reaches its lock only after claiming a `pending` item, which means after a reset.
- A reaper whose statement 0 ran after that fence does not list the item, because its lease is fresh.
- So a claimant can skip only when a reaper listed the item *before* the latest reset, and that reaper's per-item transaction lands inside the claimant's millisecond lock window.
- That reaper touches the item at most once per beat. Each round needs a fresh coincidence, and every round ends with the item sent once, late by about the lease, the grace and a beat.

## C. Statement 2 kept separate

**The amendment is right: `SKIP LOCKED` removes the wait, not the need for a new snapshot.** Measured:

- **B5 — I-B1c's placement: the claimant commits between the reaper's statement 0 and statement 1.**
  `B5 … :: {"r_stmt0": 1, "claimant_lock": [[…]], "notice_cas": 1, "mint": 1, "r_stmt1_skip": [[1]], "r_stmt2": [], "final": {"item": ["executed", "fictional-w1", 0], "notice": "dispatching", "rows": 1}}`
  Statement 1 takes the now-free lock; statement 2's new snapshot spares the item.
- **B5s — σ-B1-3 under `SKIP LOCKED` (statement 2 dropped).**
  `… "r_stmt1_skip": [[1]], "r_stmt3": 1, "final": {"item": ["pending", null, 1], "notice": "dispatching", "rows": 1}`
  The reset lands over the dispatched notice.
- **B6 — the merged form WITH `SKIP LOCKED`.** A `pg_sleep(2)` in its filter placed the claimant's commit between its snapshot and its lock.
  `B6 … :: {"claimant_lock": [[…]], "notice_cas": 1, "mint": 1, "merged": [[1]], "merged_error": null, "stmt3": 1, "final": {"item": ["pending", null, 1], "notice": "dispatching", "rows": 1}}`
  So the merged form is wrong even while skipping. A product witness cannot place that commit without altering the statement, so declaring σ-B1-2 rather than witnessing it is fair. B6 is a better citation for the declaration than S3.

**I-B1c as written drives exactly B5's case.**
- Y pauses at its first per-item BEGIN after the statement carrying `make_interval(secs => %(grace)s)`. That text exists only in the new code: the claim and the sweep spell `%s` (`dispatch.py:727`, `send.py:1767`).
- Its first RED ("Y never pauses") is right.
- One piece of precision is missing (A7).

## D. The re-cut witnesses

- **I-B1b.**
  - With the build, Y's beat returns: every organ Y runs either skips X's item or cannot see X's uncommitted work.
  - The first RED at (2), read with `.get`, fails rather than errors, which is right.
  - **σ-B1-skip ends cleanly** if the cleanup releases X *before* joining Y with a bound. Once X commits, the waiter returns — measured as S2 in my first drive. `addCleanup` runs last-registered first, so register the join before the release; and make both threads daemons, or a σ run can leave a thread that keeps the process from exiting (A8).
  - **σ-B1-hold's named red is wrong.** With a plain-read statement 1, statement 2 finds a strand and statement 3's UPDATE *waits* on X's lock. So it turns red at (1), not (3), and the reset lands only after the cleanup releases X (A6).
- **I-B1c.** Sound: measured as B5 and B5s. One precision is needed (A7).
- **I-B1d.**
  - Its construction omits aging X's lease. Without that, Y's statement 0 never lists X's fresh item, Y never enters a per-item transaction, and the witness cannot be built as written. v2 §5's general aging rule covers it, but the construction should say so.
  - "A third, ordinary beat sends it" is wrong: Y's own drain, later in the same beat, claims and sends the reset item (A5).
  - The σ (drop the claimant's `SKIP LOCKED`) turns red at "X's beat returned", which is right; the same cleanup order is needed.
- **The merged-statement σ, declared.** Fair — see C.
- **I-B2 S5 (rotated token).**
  - The fixture is lawful. 0064's index is partial on live tokens (`approval_tokens_one_live_per_kind … WHERE revoked_at IS NULL`, `0064:26-28`), so revoking a token and issuing a new live one is admitted.
  - S5 must be reset, and its re-claim pins the live list and flies.
  - The σ that drops the "no live token" half spares S5 → red. Right.
- **I-B2 S6 (expired approval).**
  - Lawful only if its past expiry is written *after* the strand forms. A past expiry before the claim makes `current_epoch` refuse before any write (`dispatch.py:325-352`, `:722`): no strand, and the σ has nothing to reset.
  - The write itself is lawful. Only `expiry_in_flight` constrains the column (`0006:173-174`, `notice_active` only). 0106's trigger seals only the four content columns and the approval pointer (`0106:181-207`). The tree writes it by SQL in six tests (`test_epoch_hold.py:525`; `test_living_loop.py:1418`, `:1477`; `test_notice_page.py:400`, `:566`; `test_console_notices.py:163`).
  - In production only a confession is `approved` with an expiry. `compose` inserts none (`compose.py:547-553`), ordinary notices get theirs at dispatch (`send.py:658-660`), and the only other writer is `confession.py:1386`. An ordinary S6 is therefore a fixture-only shape (A9).
- **Every wait is bounded:** 60-s joins, and `_until` (`races:736-741`).

## E. §3 — the expiry clause and the read's new class

- **`n.expiry IS NULL OR n.expiry > now()` is the exact complement** of `current_epoch`'s `expired = (n.expiry IS NOT NULL AND n.expiry <= now())` (`dispatch.py:262`), on the same database clock. `verify_hold_epoch` spells it the same way (`:527`).
- **Going beyond A4's letter is right.**
  - An `approved` notice past its own expiry is refused at every claim before any write (`dispatch.py:325-352`).
  - Nothing machine-side ends it: `expire_due_notices` reads `notice_active` only (`lifecycle.py:486`), and `_ACTS["expire"]` leaves `notice_active` only (`:129`).
  - Its only exits are a human's withdraw or a fresh notice (`dispatch.py:350-352`).
  - Listing it is the read's purpose.
- **Can it list an item NOT in need of a human?** Only transiently: a claimant that fenced before the expiry and is dispatching after it shows for the milliseconds before its commit. I found no other case.
- **The population in production is confessions** (see S6). That includes journey 3's ⑦ apology: the gravest send, now shown.
- **The read's contract sentence is wrong on one item (A4).** It says "a claim refused for a reason other than expiry (a cap, a freeze, a revoked token) leaves no count". The cap and the freeze are right: `current_epoch` refuses them outright before any write (`:421-441`). A revoked token is wrong on both counts:
  - a revocation *before* the claim is not refused at all. The claim pins an empty live list, and the fence compares lists (`:362-366`, `:853-860`), so it flies — the pre-existing hole §2 names;
  - a revocation *between* claim and fence is refused at the fence, which `_release`s it and increments `attempt_count` (`:780-791`, `:1046-1048`), so it IS counted.

## F. §4 — the invariant as restated, sentence by sentence

- **"Every waiter on an outbox item's row lock holds nothing": TRUE.**
- **"After this amendment there are no such waiters at all": NOT LITERALLY TRUE (A11).** Several single autocommit writers of `pending`/`claimed` rows can wait on one another for a moment: the claim (`:725`), the fence (`:833`), `_release` (`:1046`), the claimed-arm compare-and-swap, `complete_recalls` (`lifecycle.py:585`, called top-level at `worker.py:1477`), and `_arm_approved`'s unique-index INSERT. Each such waiter holds nothing, and each holder is one statement the server completes whatever its client does.
- **"The reaper and the claimant both skip a locked item": TRUE** of the amended texts.
- **"Every other statement that writes an `executed` row is a single autocommit statement whose qualifier is false on it": TRUE in substance.**
  - No foreign key references `spine.outbox` (grep: none).
  - No other production statement locks it FOR UPDATE or FOR SHARE (grep).
- **"The claimant … may wait at the notice update and at its inserts": TRUE.**
- **"Nothing it waits for is held by a transaction that wants an outbox row": TRUE in effect, broader than shown.**
  - The confession arming transaction wants an outbox row: it holds its notice and inserts a new row (`confession.py:1386`, `:1416`).
  - It is harmless because an INSERT never waits on an existing row's lock. Say that.
- **The conclusion — no cycle through an outbox row — stands.**

## G. What the founder is told

- **F-1 (a)** is now true: a claim refused before any write is never counted, and "show only" shows an expired approval and nothing else refused at the claim.
- **F-2 (a)'s one quotation is a splice (A10).** "a ratified clock ran out … from ACTUAL DISPATCH" joins two separate 0094 comments with an ellipsis: the column comment (`:114-116`) and the CHECK's arm comment (`:90-91`). The splice is mine, from my v2 A5, and the amendment copied it. "No clock ran out" is verbatim (`:45`).
- **The rest of F-2 (a)'s addition** is true to the bytes: the allowlist was widened rather than the word stretched (`:44-47`), and the sweep's threshold A is provisional.

## H. What the amendment opens, and what I missed

- **The same unbounded-wait shape remains in two other recovery steps, and I missed one of them in my v2 report.** Detail and recommendation in A1.
  - The ambiguity sweep's `_move` (`send.py:214-228`) can wait forever on a peer frozen inside its own `_move` transaction on the same `sending` row. The sweep's population — rows `sending` longer than A — is exactly a stalled peer's work, as the reaper's was.
  - `activate_stranded`'s `_activate` (`:1053-1058`) can wait on a peer frozen inside `restore_reach`'s notice lock (`restore_reach.py:760`).
- **The class also exists in the tree before this unit, with a wider window.** Every beat's fold takes `chain_state … FOR UPDATE` for the whole fold (`store/fold.py:229-237`), so a peer frozen mid-fold halts every other worker's chain organ today.
  - My v2 B1 was accurate about the dispatch window, but its premise overstated what the tree guarantees: the property "a frozen peer never stalls a healthy worker" does not hold anywhere in it today.
  - PR-136's principle — "an unbounded wait anywhere in a beat is the same defect, whichever side waits" — is therefore met neither by the tree nor by the amended unit.
- **I judge this ADVISORY, not blocking.**
  - The unit's remaining windows are a two-statement `_move` (milliseconds) and a single-statement notice update.
  - The pre-existing fold exposure is at least as wide.
  - The amendment removed the unit's one structural member, the reaper waiting on the dispatch transaction, which is the widest window the unit added.
- **Other new or residual things:** the claimant's `EpochStale` sentence (A3); the frozen-claimant ceiling (A2); the read contract's revoked-token clause (A4).

## BLOCKING

**None.**

## Advisory

- **A1. Bound the sweep's and the activation's lock waits, or record the ceiling; and correct two overstatements, PR-136's and mine.**
  - Unit members: the sweep's `_move` and `_activate`. Pre-existing member: the fold's `chain_state` lock.
  - The Cut C precedent is `SET LOCAL lock_timeout` in the step's transaction (`triage/handoff.py:212-213`, `:749`). `mark_ambiguous` could lock its row `FOR UPDATE SKIP LOCKED` in its own transaction before moving it, or `_move` could take a lock-timeout argument.
  - If not built, §1.6 should state the ceiling beside the fold's.
  - PR-136's principle sentence should be narrowed to what the unit meets: no wait on the rail item.
- **A2. State the frozen-claimant ceiling.**
  - A claimant that never lets go strands its item until its session ends (B7).
  - The reaper's `contended` count, each beat, is the only signal, and the read does not list the item.
  - The database's own bound is `idle_in_transaction_session_timeout` on the worker's role, a deployment decision.
- **A3. The claimant's `EpochStale` sentence is false when the item is merely held (B2).**
  - Reword it to cover both cases: "returned to re-validation, or held by another process at this moment; this dispatch mints nothing".
- **A4. The read contract's list of uncounted claim refusals must drop "a revoked token"** (see E).
  - A pre-claim revocation flies (§2's named hole). A claim-to-wire revocation is a counted fence refusal.
  - As written, the sentence tells an operator a revoked send is held when it is not.
- **A5. Fix I-B1d's construction.**
  - Add "age X's lease by SQL", or Y's statement 0 never lists X's item.
  - Replace "a third, ordinary beat sends it once" with "Y's own drain sends it once, in the same beat".
- **A6. σ-B1-hold turns red at (1), not (3).**
  - Statement 3's UPDATE waits on X's lock, and the reset lands only after the cleanup releases X.
  - If a red distinct from σ-B1-skip's is wanted, release X under a bounded join and then assert (3).
- **A7. I-B1c needs one more step.**
  - Release Y only after X's whole run has returned, not merely its dispatch commit.
  - Otherwise Y's `release_deferred` can drive X's queued rows, and "never on Y's wire" fails for a reason the witness does not name.
- **A8. Thread hygiene for σ runs.**
  - Register "join Y (bounded)" before "release X", so the release runs first.
  - Make the threads daemons as a belt, so no σ run leaves a blocked thread holding the process alive.
- **A9. Pin S6's shape and order.**
  - Write the past expiry after the strand forms.
  - Say that in production only a confession is `approved` with an expiry, so §3's clause and the read's `expired` class bite only on confessions.
  - Build S6 as a confession if the fixture allows it, or state that the ordinary S6 is a fixture-only shape.
- **A10. Quote 0094's two comments separately** in F-2 (a) (`:114-116` and `:90-91`). The splice originated in my own v2 A5.
- **A11. Say §4's invariant as it holds.**
  - "No waiter on an `executed` item's lock; every other outbox-row wait is between single autocommit statements that hold nothing."
  - Add that the confession's INSERT cannot wait on a row lock.

## Could not verify

- **The real schema.** Both drives ran on shaped tables: no RLS, triggers or foreign keys to tenants and cards. The build's I-B1a to I-B1d are the witnesses of record.
- **The amended expiry clause in a drive.** Its correctness rests on reading `dispatch.py:262`.
- **The suite image's minor version** (`pgvector/pgvector:pg18`) against my 18.6.
- **Every witness's first RED and σ outcome** on the real schema. Predicted by the plan; checked by reading apart from B1–B7.
- **That a confession-shaped S6 can be constructed** by the living campus's fixtures. Not tried.
- **The sweep's and the activation's lock waits.** Reasoned from the statement texts, not driven.

## Closure

- Container `spine-intake-test-pg-4688`: removed with `docker rm -f -v`. `docker ps -a --filter name=spine-intake-test-pg-4688 | wc -l` → 0.
- Its volume `3de51d780eb8964096f46aed0fd124b8c12f5a5138bbb2e0ce5108884e7ea96a`: `docker volume inspect` → rc=1 (gone).
- `comm` of the volume lists taken before and after: 0 volumes added.
- Port 55488: not listening. No `drive_b1` process alive.
- I touched no other worker's container.

SAFE
