# DOOR 4659 — re-check of investigator 4656's Cut C plan v2 (the door that refused v1, context intact)

*Door 4659, Claude Opus 5.5, run at its defined effort (xhigh; the brief notes the founder asked for high). Report-only; written 2026-09-29.*
- No database, Docker, SQLite write, network or edit anywhere.
- The only process run inside a worktree was `tools/archmap.py --check`, which is read-only (mandate item 3). I ran it with bytecode writing off, and `git status --short` stayed empty.
- Scratch only under `…/scratchpad/4659/`. My v1 report (`REPORT.md`) is unchanged.

## Basis (re-derived)

- **v2** is `…/scratchpad/4656/C-PLAN-v2.md`: 117,686 bytes over 876 lines (`wc -c -l`). **v1** is untouched: 103,618 bytes, sha256 prefix `73fc2fb8`, the value v2 states at v2:874.
- **Integrated tree I** = `~/Work/.libration-platform-worktrees/integrated-ce911f40`.
  - `git -C I rev-parse HEAD` → `ce911f40d3ffa47e56d1c5d1e768f2dca62046a7`.
  - `git -C I status --short | wc -l` → 0 before and after my checks.
  - `git -C I log --oneline` shows four commits after `fa196756`: `f1ad1d30` (mirror), `d7fba52a` (F2b), `7306e28c` (4652's names), `1eb8a901` (census), plus `ce911f40` (map).
- **Record checkout C** HEAD → `3301f44f92d9798d9e4e50a16f96b3cb8e04e169`; `PRESUMED_RULINGS.md` is 253,257 bytes with sha256 prefix `d9c78aa2a630`. Both equal v2's §0.
- **My v1 report** is 44,925 bytes, sha256 prefix `413fe4eb35e0c603`, equal to v2's §0.
- **The 0127 migration at I** is 1,968 lines, sha256 prefix `5325bca19fdcd7da`, equal to v2's §0.

## Mandate item 1 — B1, B2, B3

**B1 (drift vs invalid authority) — corrected, complete, and correct against the guards and the contract.**
- **R5 is split into two rows** (v2:486–487).
  - R5a, invalid authority: manual with the exact reason, and the claimed row is `cancelled` by D.
  - R5b, drift: the fence refuses; D settles `pending` at g with `recovery_completed`; the episode stays `queued` with no reason; each later B is held as `held.drift`; the claim reclaims at g+1 once the drift lifts, and at once after a cap change.
- **The settle rule is stated as the guard's own**, quoted from I (v2:429): `(NEW.state='pending' AND reason IS NOT NULL) OR (NEW.state='cancelled' AND reason IS NULL)` is at `I/db/migrations/0127…:1259`, and `eh_invalid_reason` (`0127:1172–1190`) is unchanged at I.
- **B's handling of `eh_entry_authority` splits on the reason** (v2:332–334): a null `eh_invalid_reason` is a hold; a non-null one manualizes.
- **The rest of the plan is consistent with the split.**
  - §6 says "Freeze and cap are not reasons" (v2:545), and "manualize a drift" is on the list of what the machine may not do (v2:588).
  - C-W16 (v2:701) builds both sets and both orders, and asserts `pending` at g=1, `queued`, NULL reason, `held.drift`, and `lease_reclaimed` at g=2 after the lift.
- **The traces agree with the guards at I.**
  - A campus freeze is a first `tenant_send_freeze` INSERT through `set_freeze(…, tenant_id=…)`. A global freeze is an `UPDATE` of the single `global_send_freeze` row: `notify/freeze.py:35–106`, and `send_policy.policy_key` is the PRIMARY KEY (`0067_the_kill_switch_and_the_cap_are_stored.sql:22–29`). A cap change is therefore an in-place UPDATE whose version is bumped by trigger.
  - Under a freeze: the fence refuses through `eh_current_epoch`'s freeze predicate; D does not call the epoch; D settles `pending`; B refuses at the claim. After the lift, B claims g+1.
  - Under a cap change: the fence refuses `eh_entry_claim` on the pinned epoch, and B reclaims at once.
  - This matches contract "Epoch drift before entry" (contract:195).

**B2 (confirmation between B and C) — corrected, complete, and correct.**
- R7 (v2:489), C-W23(b)/(d) (v2:708) and the §4 paragraph (v2:449–454) all say the same thing: the row is `claimed`, the mirror makes it `reconcile` with P true (`0127:944`, `0127:1458` at I), zero calls, and after lease expiry D does `not_seen` → `cancelled` (`eh_invalid_reason` = `human_confirmed`) → `recovery_completed`, and P closes.
- `eh_existing_fact_mirror` is outside every fa196756→ce911f40 hunk.
- The `release.py` cure route is deleted (v2:605): "never met by a `release.py` change that would cancel a possibly-entered claim".
- Pass 3's reconcile arm carries no phase filter, so a confirmed episode with P is nominated (v2:244–247).
- One small inaccuracy, which is advisory: it is C.2's Python re-read that refuses first (A9).

**B3 (selection) — corrected: the silent drop is closed. One narrower residual remains, advisory A3.**
- The single `LIMIT 20` query is replaced by passes over actionable work (v2:215–258).
- Pass 4 selects only due, unheld-by-intent `queued`/`awaiting_human` work in `(next_due_at, origin_at, episode_id)` order (v2:251), which is contract §6's "oldest due items".
- Passes 2a and 2b each mirror the admission of the guard branch they feed. I checked every arm against `eh_episode_guard` at I (binding, manual, `deadline_missed`, `origin_corrected`), and each drains.
- Pass 5's owed predicate is `phase='manual_required' OR first_due_at < clock_timestamp()` (v2:553). That is `eh_page_guard`'s own admission (`0127:1422` at I), so every episode that nobody can move is still paged. It pages independently of every other pass.
- There is a new failure row R20 (v2:502) and a new witness C-W29 (v2:712): twenty real `artifact_missing` episodes, then a 21st that must be dispatched in its beat.
- The residual (A3): pass 3's restoration and reconcile arms can nominate rows that cannot move, and its "stuck" ordering covers lookup results only. With 20 or more such rows, expired-claim recovery is delayed. Pass 5 still pages those episodes, so this is not the silent drop B3 named.

## Mandate item 2 — v1's advisories, one line each

- v1-A1 (basis predates PR-111..113): **addressed**. The basis is ce911f40; PR-111..115 were read; PR-114's pending `handoff.py` cure is E-13 (v2:72, 827).
- v1-A2 (register requirements): **addressed**. v2:623–630 and FF-3 (v2:803–811) carry the five requirements, family 14, PR-81, and the two precedents. I re-verified the precedents: `git -C I show e7cfdbb1 -- …/test_living_loop.py | grep -c -E '^\+ +"terminal",'` → 1, and the same for `13efd834` with `"workorder"` → 1. The register grep → only line 151.
- v1-A3 (E-8 amends the contract): **addressed**. The PR-115 decision is reflected, with a design question for the amendment unit (v2:824).
- v1-A4 (`_log_beat`): **addressed** (v2:144).
- v1-A5 (psycopg `isolation_level`): **addressed**. Entry check 1 is at v2:153, plus C-W13(iv). psycopg 3.3.4 has `IsolationLevel.READ_COMMITTED`.
- v1-A6 (C-W13 string): **addressed**. The exact strings are at v2:165 and 698, and they match `handoff.py:184, 186` and `worker.py:1667`.
- v1-A7 (`waiting_proof` with no artifact): **addressed, with a residual on reason fidelity** (A6 below).
- v1-A8 (role): **addressed** for C-W10, C-W11 and C-W17. The others use the owner role and say so (v2:683).
- v1-A9 (family variants): **addressed**. §8.3 gives a row or a stated reason for each variant (v2:732–751).
- v1-A10 (σ bites):
  - addressed for C-W12 (dropped, with the doctrine reason), C-W24 (the new σ "skip the advance after a refused outcome" bites state), C-W4 (σ dropped) and C-W27 (a feasible construction under drift; I traced it through `zz_eh_episode_mirrors` and the outbox guard);
  - **still open for C-W10** (the new pause deadlocks, A1) **and C-W11** (the new σ still cannot redden it, A2).
- v1-A11 (RED on B): **addressed**. There is a "first RED on B" column, and C-W22 and C-W23(a)–(c) are labelled with σ-based RED. C-W23(e) has no σ and is not disclosed (A8).
- v1-A12 (E\* column measured): **addressed** (v2:661–668).
- v1-A13 (collision with the mandatory list): **addressed with a stated reason** (v2:753–762). F2/F3 and R14 are folded in and disclosed as having no σ of their own.
- v1-A14 (settings): **addressed**. All 14 keys are listed and queue-age is argued as subsumed (v2:517–534). The consequence for paging is A7 below.
- v1-A15 (minor slips): **addressed** (v2:60–64, 498, 716, 11–12, 638). The C-W5/C-W25 attribution is the author's own: v1's text never mapped those numbers, so it cannot be checked against v1.
- v1-A16 (attempt id on U8): **addressed**. The log line and exception message carry record ids only (v2:342–343). `run_forever` logs only the exception class (`worker.py:2245–2246`), as v2 says.

## Mandate item 3 — every cited 0127 function as it stands at ce911f40

- `git -C I diff fa196756 ce911f40 -- db/migrations/0127…` → 7 hunks (`grep -c '^@@'` → 7), touching:
  - `eh_episode_guard` (the `predecessor_seq` immutable clause);
  - `eh_attempt_guard` (two hunks: the immutability check moved before the episode lookup);
  - `eh_permit_guard` (F2b's unlocked pre-read, `0127:1301–1305` at I, before `eh_current_epoch`);
  - the new `eh_episode_mirrors()` (`0127:1485…`) and `zz_eh_episode_mirrors AFTER UPDATE`, ENABLE ALWAYS (`0127:1892–1893`);
  - `eh_staging_guard`'s `eh_progress_binding` spelling.
- v2 §0.1 (v2:78–85) states exactly these. Every function it lists as unchanged lies outside all seven hunks.
- The mirror's own comment says a claimed row under invalid authority is "unmirrored". v2's R5a relies on exactly that.
- The map: `PYTHONDONTWRITEBYTECODE=1 python3 -B I/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- `git -C I diff --stat 76ba356a ce911f40` → "13 files changed, 6682 insertions(+), 16 deletions(-)". Restricted to `worker.py`, `release.py` and `paging.py`, it prints nothing. Restricted to `handoff.py`, `handoff_fake.py`, the three C product paths and both governed test modules, fa196756→ce911f40 prints nothing. All as v2:67–70 says.

## Mandate item 4 — PR-115 reflected

- **E-8.** The second recommendation is recorded (v2:41, 824). It is to be built by the amendment unit, not the C maker, which matches PR-115: "the hand takes the second recommendation instead … made reachable in the 0127 amendment unit beside E-2 and E-3".
- **E-1/FF-3.** The register's five requirements, family 14, PR-81's words and the two earlier list additions are all carried (v2:623–630, 803–811).
- **PR-113's §6/§7 slip** is noted as corrected (v2:819).
- **FF-1..3 stay his.** v2 decides none of them.

## Mandate item 6 — the plan's own counts, re-counted

- **Failure rows.** `grep -c -E '^\| (\*\*)?[FR][0-9]+[ab]?(\*\*)? \|'` → 31, listed as F1–F10, R1–R4, R5a, R5b, R6–R20. v2's "31 rows … 10 + 21" is TRUE.
- **Witness rows.** `grep -c -E '^\| \*\*C-W[0-9]+\*\*'` → 25. They are C-W2–4, C-W6–11, C-W13–24, C-W27–30, which matches v2:720's list. C-W5, 12, 25 and 26 are absent, each with its reason (v2:716–718).
- **Changes table.** 19 rows (B1–B3 and A1–A16).
- **Paths.** Six C paths (#2, #5, #7, #10, #11, #15). With the path table: 13 of the 16 are touched at I and 3 are not. TRUE.

## Mandate item 5 — new errors the revision introduced

None of these touches product behaviour or security the way v1's three did. They are listed under Advisory as A1–A10.

## BLOCKING

**None.**

## Advisory

- **A1. C-W10's new pause deadlocks as specified: new in v2, from the v1-A10 fix.**
  - v2:696 pauses the loser "before its first `INSERT INTO spine.emergency_handoffs` until the winner's beat returns". That INSERT is issued inside A's transaction after `PRE(t)` (v2:262), so the paused loser holds `SHARE` on `spine.tenants` (`handoff.py::_start`).
  - The winner's beat ends with `_mark_beat`'s `UPDATE spine.tenants SET last_beat_at = now()` (`worker.py:1620–1621`). That needs ROW EXCLUSIVE, which conflicts with SHARE.
  - No lock or statement timeout is set outside the performer's `SET LOCAL` (`grep -n 'lock_timeout\|statement_timeout'` over `worker.py` and `store/fold.py` prints nothing).
  - The winner therefore waits forever on a lock the loser holds, while the loser waits in Python for the winner's beat to return. PostgreSQL cannot see that cycle, so the test hangs until the sealed 1800-s cap kills the shard.
  - Suggested fix: release the loser on a condition the test observes (the winner's episode row committed, polled from the test thread, or a signal from a wrapped `sweep` return), not on the winner's whole beat. Or pause before `PRE(t)`.
  - C-W21(c)'s "wrapper pause" (v2:706) names no pause point. Any pause inside a performer transaction has the same hazard.
- **A2. C-W11's replacement σ still cannot turn it red: v1-A10 remains open.**
  - The σ is "read B's precondition before `ROWS(ep)`" (v2:697), with the loser paused "after its pass-4 SELECT until the winner's beat returns". Under the σ there are two readings, and neither reddens the witness:
    - If the precondition is read freshly after the pause, it sees the winner's committed `awaiting_human` episode and skips, so the witness is green.
    - If the nomination snapshot is trusted instead, the loser's attempt INSERT meets `eh_current_epoch` first. At I `eh_attempt_guard` computes the epoch at `0127:1043`, before the slot predicates at 1044–1051, so the refusal is `eh_entry_authority` for a non-`queued` phase, not the `eh_attempt_slot` v2 predicts. §3.4 (v2:332–333) then classifies an `eh_entry_authority` with a null `eh_invalid_reason` as `held.drift`, not a failure, so "both `failures == []`" still holds.
  - Suggested fix: define the σ as "skip the re-read under `ROWS(ep)` and trust the nomination", and assert `held == {drift: 0, cap: 0}` as well as `failures == []`. This case also shows that §3.4's drift label can absorb a race that lost; in correct code the re-read prevents that.
- **A3. Pass 3 can be filled by rows that cannot move, which delays expired-claim recovery.** This is B3's pattern in a narrower, visible form.
  - The restoration arm (v2:247) and the reconcile arm (v2:246) require only that "`fake` is present". They do not require the fake's `store_uuid` to equal the attempt's `expected_store_uuid`.
  - §4 says that with another store the performer "does not look up and does not append" (v2:419). So after a store change, every old-store seam-manual episode, and every old-store `reconcile` row, is nominated every beat and does nothing.
  - S2 restorations refused by drift (`eh_current_epoch(…, recoverable=true)` under a freeze), or by a refused artifact proof (E-12), also do nothing each beat.
  - None of these gets the "stuck" flag, which keys only on the last lookup being `unavailable`/`conflict` (v2:249). They sort by `origin_at`, oldest first.
  - With 20 or more of them, the `LIMIT 20` never reaches newer expired `claimed` rows. Those episodes keep a claim (pass 4 excludes them), no known outcome is recorded, and no next contact starts. Pass 5 still pages them once `first_due_at` passes, so nothing is silent.
  - v2's statements "each pass predicate mirrors the guard it feeds" (v2:20, 236) and "Pass 3 puts stuck rows last" (v2:258) do not hold for these arms.
  - Suggested fix: add the store match (or no attempt) to both arms, and order the expired-claim and reconcile arms before restoration, or flag a refused S2.
- **A4. §3.7 contradicts adopted E-9.**
  - E-9's first recommendation, recorded as adopted (v2:825), keeps `not_fictional` "an organ error: loud".
  - But §3.7 sends every per-episode `HandoffRefused` to `failures`, and only the entry refusal or a closed connection to `errors` (v2:409–410). `_start`'s `not_fictional` fires inside the per-card and per-episode transactions (`PRE(t)`), so under §3.7 it lands in `failures`.
  - Two makers would build this two ways. Say which.
- **A5. The U1 row and §3.5 disagree on an uncertain outcome ACK with a live connection.**
  - U1 (v2:434) writes `uncertainty_cause='outcome_commit_ack_uncertain'` in "C.2 then a new transaction".
  - §3.5 (v2:392) says "If the fence's COMMIT ACK is uncertain, nothing more happens in this invocation".
  - Both are safe. If the fence did commit, the UPDATE refuses `eh_attempt_immutable` (the attempt is `observed`, judged first at I). But the plan should pick one.
- **A6. Pass 2a's "truthful manual" arm sometimes records a different reason from the rule v2 states.**
  - The arm (v2:233) writes `artifact_missing` whenever the tenant has no artifact head.
  - v2:292 defines the true reason "as the discovery branch … computes it: the source status first, then the head artifact". Under that rule:
    - an awaiting-fold source stays `waiting_proof` (the INSERT branch maps `awaiting_fold` to `waiting_proof` whatever the artifact, `0127:780–782` at fa196756, unchanged);
    - a quarantined, ambiguous or incompatible source would record its own reason.
  - So v2:293's "the two agree in exactly one case" is inaccurate. The arm records `artifact_missing` earlier, and sometimes instead of the source reason.
  - Both outcomes are absorbing manual and both are paged; only the recorded reason differs. State the choice, or restrict the arm to a source that is `eligible` (or leave the stage `awaiting_fold`).
- **A7. The new owed-page predicate also pages an episode whose first contact was on time.**
  - v2 discloses this (v2:555). The predicate is the one my v1 B3 suggested.
  - Contract §4 names "Immediate manual state or any overdue first/next deadline". With one page per subject, the page fires at `first_due_at`, which is (`entry_at` − `origin_at`) seconds before the next deadline is overdue, and never again at the real overdue instant.
  - v2 reads this as contract §6's "queue-age60s", measured from `origin_at`. That is a defensible reading, but it should be recorded as a design reading for the orchestrator, not as mere subsumption (v2:527).
- **A8. C-W23(e) has no σ of its own and does not say so.**
  - Its assertions (confirm after `ladder_exhausted`; confirm while `awaiting_human` means no contact 1, v2:708) are enforced by SQL: pass 4 excludes `human_confirmed`, and `eh_current_epoch` refuses it.
  - Disclose it as v2 does for F2/F3/R14 (v2:762).
- **A9. Minor points.**
  - The B2 paragraph (v2:454) says "The fence then refuses: `eh_current_epoch` requires …". C.2's Python re-read (`outbox.state='claimed'`, v2:361) refuses first, before `fake.lookup` and `eh_validate_entry`. Zero calls either way.
  - §3.4's drift parenthetical "a campus or global freeze, or a cap change" (v2:333) is imprecise. A valid cap change does not refuse B, because `eh_current_epoch` validates only the cap's shape; at the fence it refuses `eh_entry_claim` (pinned-epoch mismatch), as R5b correctly says.
  - C-W29's σ "v1's selection" (v2:712) is not a one-hunk change of v2. A one-hunk equivalent that bites: drop pass 4's `h.phase IN ('queued','awaiting_human')`, which lets the 20 old manual episodes take the batch.
- **A10. C-W18 names no release point for its lock holder.** This was already present in v1; I did not flag it there.
  - The child's second connection holds `SHARE` on `spine.event_staging` (v2:703).
  - Unless something closes it after the fence rolls back, the same child's later `chain` organ blocks on it: `fold_staging` updates `event_staging`, and neither `fold.py` nor `worker.py` sets a lock timeout. The child then hangs on its own lock.
  - Suggested fix: name the release, for example a timer thread that closes the second connection about 1 s after the call.

## Could not verify

- **Nothing was run against a database.** Every v2 prediction I endorse above is read from 0127 and the Python at ce911f40, not measured:
  - B1's drift path;
  - B2's reconcile path;
  - that passes 2a/2b drain;
  - the C-W27 trace through `zz_eh_episode_mirrors`;
  - the A1 deadlock;
  - the A2 classification.
- **Not seen:** the walking test's RED on ce911f40 (PR-114 schedules that run), and maker 4660's `handoff.py` cure.
- **Not traced:** whether any organ other than `_mark_beat` also conflicts with a paused loser's `SHARE` locks. `_mark_beat` alone suffices for A1.
- **Not re-run:** the precedents and the register grep (two commands, re-run above) were the only history re-derivations. I did not re-derive v2's C-W5/C-W25 attribution to v1, which v1's text does not state.
- **Effort:** run at my defined effort (xhigh); the brief notes the founder asked for high.

SAFE
