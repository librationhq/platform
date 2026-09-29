*Saved by the orchestrator from door 4688's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4688 — re-judgment of plan v2 for send-crash recovery (investigator 4684)

## Basis

- **W2 is at `1be34465a26686865a02027b66069b2bfc4de706`** (`git rev-parse HEAD`), and its tree is clean.
  - `git diff --stat 276fde73 HEAD` names exactly one file: `packages/spine/tests/test_governed_handoff_races.py | 301 +`.
  - The plan's product anchors at `276fde73` therefore hold at the tip. I read every file with `git show <sha>:<path>` and ran nothing from W2.
- **Records checkout C** is at `fced91ea`. There I read PR-129 (`PRESUMED_RULINGS.md:1437-1443`), PR-132 (`:1461-1467`) and PR-134 (`:1477-1483`).
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.
- **I drove the decisive B1 interleavings in a scratch database of my own. The measured output is below.**
  - Container `spine-intake-test-pg-4688`, from the locally present image `postgres:18-alpine` (server 18.6), with no network.
  - I started it only after the root's `statespec_shards.py` run had exited. At that point `docker ps` showed two other agents' databases (4691, 4694) and no root run, which kept me inside PR-126 (8)'s load rule.
  - The tables have the rail's shape. The SQL is the plan's own text.
  - Driver: `…/scratchpad/4688/drive_b1.py`. Log: `…/scratchpad/4688/drive_b1.log`.
- **Nothing edited in any tree.** Scratch contents: the driver, its log, `order.py` from v1, and two volume listings.

## What I read

- **The plan.** `PLAN-V2.md`, whole (707 lines, `wc -l`).
- **Product code at `1be34465`** (identical to `276fde73`):
  - `send.py`: `:125-126`, `:164-251`, `:522-762`, `:803-1046`, `:1049-1067`, `:1119-1245`, `:1750-1775`.
  - `dispatch.py`: `:154-221`, `:244-452`, `:455-634`, `:704-1059`.
  - `worker.py`: `:372-400`, `:833-872`, `:1646-1770`.
  - `lifecycle.py`: `:217-300`, `:560-595`.
  - `cascade.py`: `:65-91`, `:129-170`.
  - `correction.py`: `:425-474`.
  - `handoff.py`: `:46-47`, `:203-213`, `:749`.
  - `tools/stranger_sources.json`.
  - Migrations 0094 `:30-120` and 0120/0121 (`subject_kind`).
- **Tests.** Every incumbent test the plan's §4 names, at its line. Also the apparatus in `test_governed_handoff_races.py:280-340` and `:700-742`, and `test_send_deferral.py`'s structure.
- **Census greps.** Every production statement that locks or writes `spine.outbox` or `spine.notices`:
  - `git grep -nE "(UPDATE|INSERT INTO) spine\.outbox"`
  - `git grep -nE "FOR (UPDATE|SHARE|NO KEY UPDATE|KEY SHARE)" -- packages`, non-test
  - `grep -n "REFERENCES spine.outbox" db/migrations/*.sql` → none

## A. B1 — is the reset now single-winner against a claimant already past the fence?

**By reading, yes.**
- The claimant's lock is to be the FIRST statement inside `run_send`'s dispatch transaction (`send.py:650-651`), before the notice update (`:659`). So a claimant holds nothing when it asks for the item.
- The reaper's statement 1 opens its own transaction, so the reaper also holds nothing when it asks.
- Statement 2 is a later statement, so under READ COMMITTED it reads a snapshot taken after statement 1 obtained the lock.

**Measured.** Server 18.6, `read committed`, from `drive_b1.log`; the ids are random UUIDs. Each line is quoted, then read:

- **S1 — the claimant's lock arrives while the reaper holds the row.**
  `S1 reaper locks first :: {"stmt0": [[…, "executed"]], "stmt1": [[1]], "stmt2": [[1]], "stmt3": 1, "claimant_waited": ["Lock", "transactionid", "active"], "claimant_lock": [], "claimant_error": null, "final": {"item": ["pending", null, 1], "notice": "approved", "rows": 0}}`
  The claimant waited. After the reaper committed, PostgreSQL re-checked the updated row, found `pending`, and returned no row, so the claimant minted nothing.
- **S2 — the reaper's lock arrives while the claimant holds the row and has not yet updated the notice.**
  `S2 … :: {"claimant_lock": [[…]], "reaper_waited": ["Lock", "transactionid", "active"], "notice_cas": 1, "mint": 1, "stmt1": [[1]], "stmt1_error": null, "stmt2": [], "final": {"item": ["executed", "fictional-w1", 0], "notice": "dispatching", "rows": 1}}`
- **S2b — the claimant is past its lock, and has updated the notice and minted a row, both uncommitted, when the reaper arrives.**
  `S2b … :: {…, "reaper_waited": ["Lock", "transactionid", "active"], "stmt1": [[1]], "stmt2": [], "final": {"item": ["executed", "fictional-w1", 0], "notice": "dispatching", "rows": 1}}`
  Statement 1 returned only after the claimant's commit, and statement 2 saw the rows, so the item was spared.
- **S3 — σ-B1-2, statements 1 and 2 merged into one `… FOR UPDATE`.**
  `{…, "reaper_waited": ["Lock", …], "reaper_first_stmt": [[1]], "stmt3": 1, "final": {"item": ["pending", null, 1], "notice": "dispatching", "rows": 1}}`
  This is the v1 defect, reproduced: the reset lands over a dispatched notice.
- **S3b — σ-B1-3, statement 2 dropped.**
  `{…, "stmt3": 1, "final": {"item": ["pending", null, 1], "notice": "dispatching", "rows": 1}}`
  The same defect.
- **S4 — two reapers.**
  `{"r1_stmt1": [[1]], "r1_stmt2": [[1]], "r1_stmt3": 1, "r2_waited": ["Lock", "transactionid", "active"], "r2_stmt1": [], …, "final": {"item": ["pending", null, 1], …}}`
  One reset, and one reaper contended.
- **S5 — a second reaper, whose statement 0 listed the item before the reset, against a fresh claimant.**
  `{…, "fresh_claim": 1, "fresh_fence": 1, "r2_stmt1": [[1]], "fresh_claimant_waited_on_r2": ["Lock", "transactionid", "active"], "r2_stmt2": [], "fresh_claimant_lock": [[…]], "stale_w1_lock": [], "fresh_notice_cas": 1, "fresh_mint": 1, "final": {"item": ["executed", "fictional-w3", 1], "notice": "dispatching", "rows": 1}}`
  The lease leg of statement 2 spares a fresh claim. The fresh claimant proceeds, and the stale claimant's lock returns nothing.
- **S6 — the claimant rolls back after taking its lock.**
  `{…, "reaper_waited": ["Lock", …], "stmt1": [[1]], "stmt2": [[1]], "stmt3": 1, "final": {"item": ["pending", null, 1], "notice": "approved", "rows": 0}}`
  The item is reset, which is correct: its dispatch never committed.
- **S7 — statement 1 with `SKIP LOCKED` while the claimant holds the item.**
  `{"stmt1_skip_locked": [], "stmt1_seconds": 0.002, "final": {"item": ["executed", "fictional-w1", 0], …}}`
- The run ended on its summary line: `DRIVE COMPLETE: 9 scenarios`, rc=0.
- This also answers the plan's §9.9: on 18.6, a row-lock wait reads `wait_event_type='Lock'`, `wait_event='transactionid'`.

**The no-deadlock argument, judged against every production statement that locks an outbox row or a notice row.**

Outbox rows are locked only by:
- the claim, the fence, `_release` and `complete_recalls` — each a single autocommit UPDATE (`dispatch.py:725`, `:833`, `:1046`; `lifecycle.py:585`). `complete_recalls` runs top-level (`worker.py:1477`). Each one's qualifier is false on an `executed` row's committed version, so none waits on the new lock.
- two INSERTs of new rows (`worker.py:793`; `confession.py:1416`). A unique-index check does not wait on another transaction's row lock.
- the plan's new statements.

Also:
- No foreign key references `spine.outbox`, so no FOR KEY SHARE is ever taken on it.
- No other production statement selects from it FOR UPDATE or FOR SHARE.

So the only waiters on the item lock are a claimant at its first statement and a reaper at its statement 1, and both hold nothing. No cycle can pass through the new lock. **The argument's conclusion holds.** Its wording does not — see A6.

**What the cure opens.** The reaper's statement 1 waits with no bound. See B1.

## B. B2 — does `_EXECUTED_STRAND` spare every item it must, and only those?

- **Must be spared, and is:**
  - every dispatched item — the notice leg, with the rows leg as a subsumed belt;
  - a strand whose notice was withdrawn, rejected or retouched — the notice leg;
  - a fresh or live claim — the lease-and-grace leg (S5, measured);
  - a strand whose `case` token is revoked with no live one — the revocation clause, carrying `verify_hold_epoch`'s leg (`dispatch.py:580-594`);
  - a non-notice or malformed payload — the join fails.
- **Reset, as it should be:** a genuine strand, approved with zero rows, including one re-approved under a new approval.
- **I-B2's population and σs match the clauses** (it is sound):
  - D1–D3 are dispatched (rows exist);
  - S1 is withdrawn with zero rows;
  - S2 is a real strand;
  - S3 is revocation-only;
  - S4 has a fresh lease.
  - "Drop `n.state='approved'`" reddens only S1, because D1–D3 are spared by their rows.
  - "Drop both legs" reddens D1–D3.
  - "Drop lease" reddens S4.
  - "Drop revocation" reddens S3, which then flies: its re-claim pins an empty token list, and the fence compares lists (`dispatch.py:853-860`).
  - The rows leg alone survives its σ and is declared subsumed, which is right: the only writer of `'approved'` is `compose.py:859-866`, from `draft`/`pending_approval` only.
  - Making the strands with a hook that raises at the notice UPDATE works before and after the build. After the build, the lock is taken first and then rolled back.
- **Clauses with no witness** (A3):
  - the constant's own `o.state = 'executed'`, which is subsumed by statement 1's state leg;
  - the revocation clause's "no live `case` token" half, and its `kind = 'case'` legs. A rotated token — revoked, then re-issued live — must be reset; dropping that half would spare it forever, and nothing turns red.

## C. B3 — does the read now show the retry loop the reset creates?

**Yes.** `refused` now reads `o.state IN ('pending','claimed','executed') AND attempt_count >= N AND n.state='approved'` (§1.4).

**I-R's construction holds against the bytes:**
- `plan_channels` refuses a held class without a clock: `held_class and tenant_timezone is None` returns `refused=True` (`cascade.py:163-166`).
- `routine` is held: it is not in `OVERRIDES_QUIET` (`:65`) and not unplaced (`:82-84`).
- The worker drafts with the walk's own `safety_adjacent` (`worker.py:664-668`). On this campus a routine notice is held; the living loop's held leg shows it (`test_living_loop.py:1448-1466`).
- The fixture exists (`test_cascade_wire.py:442-452`).
- So E raises at `send.py:633-638` before the dispatch transaction, and the new lock is never reached.
- Each cycle, the item is reset (+1), re-claimed, re-fenced and refused again. It rests `executed`.
- The first RED (E's `attempt_count == 1`) is right.
- The σ "drop `executed`" turns E red, and C, retouched to `pending_approval`, is excluded.

**It does not show** claim-time refusals (A4). P's exact count depends on construction order (A8).

## D. The incumbent assertions §4 says still hold — verified from each test's bytes

- **`test_confession.py:531, :548, :584, :605, :607, :648`.** `_drive` (`:443-453`) claims and fences only, so it never reaches the lock. The class's only beat is `:1723`.
  - **The item the plan left open, now settled by reading: #10 holds whether or not the reset fires.**
  - #9 (`test_a_STALE_membership…`, `:2920-2982`) has no sleep, no beat and no subprocess (grep). So #8's strand cannot pass lease + R before #10's beat on any ordinary machine.
  - Even if it did, a reset item's `run_send` refusals go to `refused`, never to `errors`. Every other assertion of #10 is scoped to `orphan`, `real` or `ev` (`:1724-1797`), and `sms` is a separate adapter from the beat's `sweep`.
- **The fence-only tests hold.** `test_notify_dispatch.py:168, :386, :588`; `test_send_policy.py:166, :395`; `test_walk_join.py:310`; `test_walking_skeleton.py:209`. None of them beats.
- **Journey 4 holds.**
  - `:404` `pending` holds: the freeze refuses at `current_epoch`, before any write.
  - `:426` `pending` holds: `_release`.
  - `:438` `executed` holds: the resumed beat's own claim finds its own lock.
  - The held beat (`:416`) cannot reap the 1-s claim (`:413`) unless its dispatch organ starts more than 31 s later.
  - `:457` spawns a real worker process with `python -m packages.spine.worker` (seen in my `sed` of `:455-512`, not traced further). By the plan's reading, a worker started from its entry point carries no adapter, so no recovery runs; I did not trace `main` to confirm this.
- **`test_terminal_organ.py` holds.** `:1532` `pending` is a draft's arm. `:1574` `claimed` has a 600-s lease. `:1588` and `:1647` are `dead_letter`. The beat at `:1580` runs recovery, but its item is `pending` by then.
- **Counts only:** `test_living_loop.py:1536-1652`, `test_console_reject.py:497`, `test_lifecycle.py:1133`, `:1209`.
- **Census.** Every incumbent assertion of an outbox rail state is on the plan's list. Command: `git grep -nE '"(pending|claimed|dead_letter)"\)|…'` plus the v1 `"executed"` grep. The `test_governed_handoff` hits are `emergency_handoff_outbox`, a different table.
- **No test patches `claim_for_send` or `proceed_to_wire`.** The grep returned nothing.

## E. The witnesses' finiteness and honesty

- **Every wait is named and bounded:** W1's poll (120 s); the children (`timeout=120`); every `_until` (60 s) and join (60 s). `_until` is `self.fail`-bounded (`races:736-741`).
- **No skip, no clock override, no trigger disablement.**
- **Aging by SQL is lawful where the plan uses it:**
  - on `spine.outbox.lease_expires_at`, a table with no trigger;
  - on `delivery_projections.updated_at` at the same state, which 0089's trigger admits (`:84-87`, `:151`).
- **W1's one real wait (about 60 s) is justified:** it is the end-to-end witness and E\* candidate, so the sweep's age leg is exercised on the database's own clock.
- **Two defects in witness shape** (A1, A2): I-B1b's expected `recovered` dict is racy, and I-B1a's precondition misses one class of leftover.

## F. The bound files

- `tools/stranger_sources.json` binds 14 files (listed by a JSON walk).
- None of them is in the plan's path list (§4, §8).
- D10's two passages — journey 4 `:58-66` and journey 3 `:78-85` — are left untouched and docketed.

## G. What the founder is told

- **F-1.** The canon quote is verbatim (`ARCHITECTURE.md:909-911`). Each option's migration cost is true: `pages.subject_kind` is CHECK-bound (`0120:108`; widened once by `0121:28-29`). (b)'s foreclosure is true, since 0097's index covers `dead_letter`. (a) and (c) are said to depart from canon's letter, correctly.
- **F-2 (a) needs one addition** (A5): the tree has already refused once to stretch `unreached_timeout` to a fact no clock describes.
- **F-3** is true.

## H. What v2 does that v1 did not foresee

- **The new lock makes one worker's reaper wait, with no bound, on exactly the process it exists to recover from.** See B1.
- Four smaller things:
  - I-B1b's expectations race (A1);
  - claim-time refusals stay invisible, and the reset adds expired strands to them (A4);
  - a revoked strand now rests `executed`, listed nowhere, for good — named in §2;
  - a symmetric, much narrower wait (A7).

## BLOCKING

**B1. The reaper's statement 1 waits without bound on the item lock, and the process holding that lock is the stalled claimant the reaper exists to recover from.** Statement 1 (§1.3) is a plain `FOR UPDATE`. The reaper only reaches it for items whose lease passed more than R ago with no dispatch committed, so any holder of that lock is a claimant stalled inside its dispatch transaction. If that claimant is frozen rather than dead — a paused container, a stopped or suspended process — its session and its lock stay alive, because the host kernel keeps answering TCP keepalives for the process. No worker connection sets `lock_timeout` or `statement_timeout` (`worker.py:372-400`), so the other worker's reaper waits indefinitely. Measured: `"reaper_waited": ["Lock", "transactionid", "active"]` in S2 and S2b, released only when the holder ended. Its whole beat stops with it, and so do every beat after: the next beats' emergency-handoff pages, the last inch, the chain and the liveness mark, which nothing watches. Before this unit, a frozen claimant in that window made the healthy worker wait on nothing I could find, and the tree's newest worker organ already bounds its own lock waits for this reason: `SET LOCAL lock_timeout = '250ms'` (`triage/handoff.py:212-213`, `:749`). The cure is one clause, and correctness is kept either way. (i) `SKIP LOCKED` on statement 1: measured to return nothing in 0.002 s while the claimant holds the item (S7). A locked item is by construction not a strand to reset at that moment, and after a rollback it is reset on the next beat. Or (ii) `SET LOCAL lock_timeout` in the reaper's per-item transaction, with the timeout counted as contention. Under (i), I-B1b must be re-cut: "Y blocked" becomes "Y skipped while X held"; σ-B1-3 stays witnessable by pausing the reaper between statement 0 and its per-item BEGIN while X commits; and σ-B1-2 becomes a declared belt rather than a witnessed one. Under (ii), I-B1b stands as written, provided X is released inside the timeout. §1.3 must also state the ceiling that remains, and A7's symmetric case. The preconditions are narrow — two workers on one campus, which the plan itself analyses, and a freeze inside a sub-second window — but the effect is a healthy worker halted with no end. The fix is small, and it is not the maker's choice to make.

## Advisory

- **A1. I-B1b's expected `recovered` dict will race.**
  - Once X is released and commits, Y's `activate_stranded` runs within milliseconds while X is still in `_drive_queued`. It will usually find X's notice `dispatching` and activate it, giving `activated: 1`, not `0`.
  - Y's `release_deferred` can also race X's rows. The row compare-and-swap holds once-only, but the loser either raises out of X's `run_send` or seals a `delivery.release_refused`.
  - Assert only the reaper's part (`executed_strands == 0`, and the reaper's contention), or hold X at its next BEGIN until Y's beat ends and assert Y's activation explicitly.
- **A2. I-B1a's precondition misses one class of leftover.**
  - Y pauses at its first `UPDATE spine.outbox SET state = 'claimed'`, and the hook sees only the statement's text (`races:286-291`).
  - Any leftover `pending` item whose notice is `approved` would be claimed first. Y would then pause before the build and the first RED would not be red.
  - Add that class to the precondition read.
- **A3. Undeclared, unwitnessed clauses in `_EXECUTED_STRAND`.**
  - `o.state = 'executed'` is subsumed by statement 1's own state leg: declare it.
  - The revocation clause's "no live `case` token" half and its `kind='case'` legs have no witness. A rotated token must be reset; dropping that half would spare it forever.
  - Witness it, or declare it with the reason. There is no production writer of `revoked_at` (grep).
- **A4. Claim-time refusals are never counted, and the reset feeds one kind into that class.**
  - `claim_for_send` refuses in `current_epoch` before any write (`dispatch.py:722` vs `:724`), so an expired or over-cap notice retries every beat at a fixed `attempt_count` and never reaches `refused`. Journey 3's ⑦ is one today.
  - D1 turns an expired `executed` strand into this class: it is reset to `pending` (+1) and then refused forever.
  - Say so in the read's contract and in F-1 (a). Or spare expired notices in `_EXECUTED_STRAND` (`n.expiry IS NULL OR n.expiry > now()`).
- **A5. F-2 (a) must tell the founder what 0094 already decided.**
  - The reason column's own comment defines `unreached_timeout` as "a ratified clock ran out … from ACTUAL DISPATCH" (`0094:88-93`, `:114-116`).
  - 0094 widened the allowlist rather than let that word stretch to a fact no clock describes: "Recording either as `unreached_timeout` would tell the human working the last inch that a clock ran out. No clock ran out" (`:44-47`).
  - A is provisional, so for a swept row no ratified clock has run out.
  - This is his judgment, and he should make it with that precedent in front of him.
- **A6. State the no-deadlock argument as the invariant that actually holds.**
  - "The only transaction that ever waits while holding is the claimant, at the notice UPDATE" is imprecise.
    - The claimant can also wait at its inserts, where their foreign keys' KEY SHARE locks meet Cut C's `FOR UPDATE` on tenants and cards (`handoff.py:277`, `:313`, `:765`, `:935`).
    - `_end_notice` and `reassess` also wait while holding locks.
  - What holds, and what the bypass door should attack: every waiter on the item lock holds nothing, and nothing else locks an `executed` outbox row.
- **A7. The symmetric wait is narrow, but name it.**
  - A claimant waits without bound on a reaper frozen between its statements 1 and 3.
  - The window is milliseconds, and the waiting claimant is a stale one or a re-claimer.
- **A8. I-R's exact count for P depends on construction order.**
  - The beat that first strands E also fence-refuses P.
  - State the order, so that "P (pending, 3)" is exact.
- **A9. My drive shows PostgreSQL's semantics, not the build.**
  - It ran on shaped tables: no RLS, no triggers, no foreign keys to tenants or cards.
  - The server was `postgres:18-alpine` 18.6. The suite's image is `pgvector/pgvector:pg18`, whose minor version I did not check.
  - I-B1a and I-B1b, run by the build's maker and doors, remain the witnesses of record.

## Could not verify

- **The real schema under the drive.** I drove shaped tables, not the 127 migrations. The build's I-B1a and I-B1b drive the real schema; none has been run.
- **Every first RED and σ outcome of the witnesses.** They are predicted by the plan, and I checked them by reading only, apart from S3 and S3b above, which measure σ-B1-2 and σ-B1-3's database semantics.
- **The suite image's exact minor version.** Not checked.
- **Journey 4's real worker process (`:457`).** That it carries no adapter — so no recovery runs — is the plan's reading of `main`. I did not trace it.
- **The class's runtime** (the plan projects about 140 s) and shard 4's resulting time.
- **The tip's oracle state.** The root's whole-shard run on `1be34465` (`runs/shards-whole-1be34465-20260930/whole-output.txt`) ended `statespec-shards: RED ❌ · 153 modules · 2897 tests`. Shard 1 shows `FAILED (errors=44)`, and the source-contract message appears 4 times (`grep -c`). That is consistent with PR-132's cause. I did not establish that it is the only cause.
- **Whether a zero-row dispatched notice can exist.** Not established; the notice leg covers it regardless.

## Closure

- Container `spine-intake-test-pg-4688`: removed with `docker rm -f -v`. `docker ps -a --filter name=spine-intake-test-pg-4688 | wc -l` → 0.
- Its volume `35876f898d6bc3c0f7c52c4c2a3e9b2ad694b91e6d1d07c2cbb455727542831a`: `docker volume inspect` → rc=1 (gone).
- `comm` of the volume lists taken before and after my run: 0 volumes added.
- Port 55488: not listening. No `drive_b1` process alive.
- I touched no other worker's container.

REFUSED
