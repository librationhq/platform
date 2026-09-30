*Saved by the orchestrator from door 4699's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

## Basis
- I am door 4699 (Claude Opus 5.5). My definition pins extra-high effort and the founder asked for high; I ran as defined. I wrote none of this plan and I built nothing.
- **What I read:**
  - `S/4703/PLAN-E27-CURE-V2.md`, whole;
  - `S/4703/witness_scratch_v2.py`, whole;
  - the summary lines and durations of `v2tip1..3.out` and `v2amd.out`, and the P4 log lines;
  - PR-150 and PR-155, whole (`C/exchange/PRESUMED_RULINGS.md:1606–1613` and `:1647–1653`);
  - M, H, `release.py` and the fixtures as in my first two reports, re-checked at the lines cited below.
- **The tips.**
  - W2 is at `8e9a12daa1a1e827421a13e04ec698b807828b31`, clean (`git rev-parse HEAD`; `git status --short` counts 0).
  - The amendment branch `claude/gh-0127-amendment-2-4706` is at `ca85a7dfaf1ba5b64058f19e5306095fda300622`; `8e9a12da` is its ancestor (`merge-base --is-ancestor` exits 0).
  - `git diff --numstat 8e9a12da ca85a7df` gives M 2/1, races 261/33 and `handoff.py` 14/21.
- **What I ran (worker 4699, container `spine-intake-test-pg-4699`, port 10200; one container at a time, sequentially):**
  - A detached scratch worktree at `ca85a7df`.
  - `S/4699/v2/patch_4699.py` applies ONE of the plan's hunks, as its text is written, to that scratch tree only.
  - `S/4699/v2/drive_v2_4699.py` is the planner's v2 script re-pointed to 4699, with two changes:
    - a signature-tolerant `_uncertain` call (see A1);
    - a new probe P5 (the confirmation).
  - Seven configurations, from 06:43:43 to 06:46:09 IST, each `Ran 11 tests in 19.671–20.486s`: `+a`, `+a+`, `+a++`, `+a++misplaced`, `+c`, `+d`, `+b`.
  - After each run, `git checkout --` and then `git diff --quiet` exited 0.
- Locally I ran Python 3.14.3 and psycopg 3.3.4; CI pins 3.12.

## Findings
**1. B1 is cured.**
- Hunk (a++) sits in `eh_outbox_guard`'s claimed branch: after `epoch:=spine.eh_current_epoch(…)` it locks the tenant row, re-reads the clock, then calls `eh_budget`.
- Between (a+)'s re-read and (a++)'s, the claimed branch uses no clock:
  - the `OLD.state<>'pending'…` checks read no clock;
  - `eh_current_epoch` reads its own clock after its locks (M:441).
- Every later use in the branch reads the fresh value: the budget window (M:1177), `lease_expires_at`, `last_observed_at`, the `lease_claimed`/`lease_reclaimed` fact, and M:1307–1312.
- `eh_budget`'s own `FOR UPDATE` (ca85a7df M:1176) now re-takes a lock this transaction holds.
- Lock order is unchanged. The tenant row is taken at the point `eh_budget` already took it, after `eh_current_epoch`'s card, head and episode locks.
- **Measured:** `+a++` alone turns W6 green. `+a+` alone leaves W6 red, which shows the top re-read does not cover this wait.

**2. The "waits that remain" are complete and fixture-only for product callers, with one worker or two (by reading).**
- Every `FOR UPDATE` holder of the tenant row is serialized against the organ's product writers:
  - `eh_budget` callers, behind the head row;
  - ratify and revoke, behind their head-table ROW EXCLUSIVE, which conflicts with `_pre`'s SHARE (H:274–278, :311–314).
- The holders are exactly: M:495, M:600, M:1175 (ca85a7df :1176), H:277 and H:313.
- So no product attempt, outbox, permit or discovery write meets a tenant-row wait after its re-read.
- **Per hunk:**
  - **(a):** the remaining waits are the head row via `eh_current_epoch` and the outbox row (both held by ROWS), plus the after-trigger foreign-key checks (tenant, and the episode row this transaction holds).
  - **(a+), other branches:** no lock is taken between the re-read and M:1258, M:1275 or M:1286. The confirmation's outbox moves run inside a transaction that already holds the card and a KEY SHARE on the tenant row.
  - **(c):** in the product, the claim earlier in the same `_intent` transaction holds the tenant row. The after-trigger checks on the attempt row are held by ROWS. The check on `emergency_handoff_settings` meets an immutable table.
  - **(d):** discovery's `_pre` serializes it with ratify; the head row serializes it with `eh_budget` callers.
  - **(b):** after its UPDATE nothing waits.
  - The episode guard's unchanged UPDATE branch reads its clock after the statement's row lock. Its internal locks (M:877, M:937) are held by product callers; the claim's and the confirmation's branches take none.
- **No false reason or false refusal is reachable by a product caller after the cure. CONFIRMED by reading.**

**3. The seven witnesses each bite exactly their own hunk. MEASURED, one run per hunk, each hunk applied ALONE to `ca85a7df` as its text is written:**

| hunk applied | green | still red |
|---|---|---|
| (a) | W1r and W1p | W2, W3, W3b, W4, W5, W6 |
| (a+) | W2 only | W6 among the others |
| (a++) | W6 only | W2 among the others |
| (c) | W3 and W3b | the others |
| (d) | W4 only | the others |
| (b) | W5 and W1p | W1r among the others |

- The base is red on all seven (the planner's `v2amd`, 1 of 1).
- The σ side (the cured tree minus one hunk) was not run, because I applied only one hunk at a time. It follows from this table if the hunks are independent, which they are by reading: they sit in distinct functions and branches.
- W3 and W3b bite (c)'s two statements separately:
  - W3 bites a re-read placed before `eh_current_epoch`;
  - W3b bites the tenant lock left out.

**4. The four-tree evidence protocol for the organ's own race is sound in design.** My single-hunk runs agree with its predictions:
- W1p goes green with `+a` alone and with `+b` alone;
- W1p is red on the base.

It cannot run as specified, for two reasons (A1, A2):
- its script is "`test_W1p_organ_waiter`'s core … from `S/4703/witness_scratch_v2.py`", which calls `H._uncertain(A, T, attempt, 'callback_error')`. On all four trees hunk (b) has changed the signature to `(conn, tenant_id, ep, attempt_id, cause)`, so every trial raises `TypeError`;
- its summary line counts false reasons without counting how many races actually ran.

**5. E-32 is correctly described, and the confirmation is unaffected. Both measured, 7 of 7.**
- **E-32 (P4):** the named human's `owner_claimed` was stamped 14.8–20.6 ms before the organ's `permit_reserved`.
  - The claim waited inside `UPDATE spine.emergency_handoffs SET owner_operator…`, with a granted `tuple` lock on `spine.tenants` and an ungranted `transactionid` ShareLock.
  - That is a stale stamp only: M:839 ran before the wait, and the wait is bounded by the claim's 250 ms (H:749).
- **The confirmation (my P5, new):** `confirm_handoff` for another card, while the organ's `_intent` held the tenant row `FOR UPDATE`.
  - It waited in `INSERT INTO spine.event_staging …`, with the same lock pair.
  - Its `human_confirmed` came 21.6–27.5 ms AFTER the organ's `permit_reserved`, so the guard's clock followed the wait.
  - The staged row's foreign-key check (an AFTER trigger named `RI_ConstraintTrigger_…`) fires before `eh_existing_fact_mirror` in name order, so the episode UPDATE, and its clock, come after the wait.
  - The plan's "not affected, by reading" is now measured.

**6. "The one misplacement no witness bites" is NOT the only one.** It is the only one whose harm a product caller can reach.
- **Confirmed:** `+a++misplaced` (the re-read placed after the budget call) leaves W6 green.
- **Also unbitten, by reading:**
  - **(i)** (c)'s re-read placed after its `eh_budget` call. W3 and W3b assert only `reserved_at`. The M:1334 lease check and the budget count then read the DECLARE clock, which can admit a permit on a lease that expired during the wait. The fence's own check (M:1364) still refuses entry. Reach: fixture-only.
  - **(ii)** (a) or (a+)'s re-read placed between the card lock and the episode lock. W1 and W2's claim holds both locks. The only episode-only holders are the page mirrors, which never advance `last_observed_at`, so the harm is a stale stamp only.
  - **(iii)** (c)'s pair placed before the outbox lock; **(iv)** (a++)'s pair placed before `eh_current_epoch`. Both are fixture-only stale stamps.
  - **(v)** (a)'s re-read placed after the INSERT-branch check (M:1049). No witness drives the attempt guard's INSERT branch through a wait, so that check would still read the stale clock and could refuse `eh_clock_uncertain`. Reach: fixture-only, because the organ's INSERT holds ROWS.
- A3.

**7. Anchors, cost and placement on `ca85a7df`: CONFIRMED.**
- **M** (by `grep -n` on `git show ca85a7df:…`):
  - `eh_attempt_guard` 1029: DECLARE 1033, `initial` 1048;
  - `eh_budget` 1173: tenant lock 1176;
  - `eh_outbox_guard` 1213: DECLARE 1216, `initial` 1225, claimed branch 1266;
  - `eh_permit_guard` 1318: DECLARE 1320, `o:=` 1333, budget 1336;
  - `eh_episode_guard`: DECLARE 762, head lock 772.
- **H:** `lock_timeout` 212, `claim_handoff` 743, `_PAGE_OWED` 922, `_pre` 940, `_rows` 947, `_uncertain` 995, `_discover` 1003, `_intent` 1169, `_enter` 1243 with calls at 1308 and 1323, `_dispatch` 1333.
- **Races:** the cure class 1629, `_session_gone` 1719, `_probe` 1725, E-W7 2179, E-W7b 2225, the rule 2267, P-W2 2394, σ line 2410.
- **Cost:** the seven cores sum to 2.466 s in `v2tip1.out`'s durations (0.504 + 0.407 + 0.377 + 0.361 + 0.295 + 0.264 + 0.258).
- **Placement:** in shard 1, where the apparatus lives; no module moves.

**8. Tenant-row locks.** The plan's enumeration of the tenant row's `FOR UPDATE` holders agrees with my grep in the first round, and v1's refuted premise is struck.

## BLOCKING
**None.**

## Advisory
- **A1. Hunk (b) changes `_uncertain`'s signature, which W5 and the W1p evidence script call directly. As planned, a maker cannot keep W5 red at commit 1 AND green at commit 2 without editing it in the fix commit. Fix before the maker is briefed.**
  - At commit 1, W5 must call `(conn, t, attempt, cause)` to be red at its assertion. The campaign's red discipline forbids a `TypeError` red.
  - At commit 2 the same call raises `TypeError: … missing … 'cause'`.
  - The evidence script raises the same on all four trees.
  - The simplest cure keeps the signature. `_uncertain` reads its episode, `SELECT episode_id FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND attempt_id=%s` (the attempt's episode is immutable), then calls `_rows`.
  - That leaves `_enter`'s two calls, W5, the evidence script and P-W2's σ line all true on both trees, and the P-W2 dated sentence is then not needed.
- **A2. The W1p evidence summary must count trials whose race ran,** for example `k false of n run, m not run`, and require n = 10 on every tree. A "0/10" made of races that never ran must not read as protection.
- **A3. Name all the unbitten misplacements of finding 6,** or have the ordinary door check each by reading, not only (a++)'s.
  - Optional, cheaper: make `eh_budget` re-read its clock after its own lock. That makes the budget count immune to any caller's placement; the caller's stamps still need their own re-read.
- **A4. The plan's Basis says "the races module +294/−55".**
  - `git diff --numstat 8e9a12da ca85a7df` gives 261/33 for races.
  - 294 is races' changed lines, and 277/55 is the three files' total.
  - Copy figures from their source (THE_HANDOFF §3.18).
- **A5. Record P5's measurement with E-32,** so that "the confirmation is not affected" stands as measured, not as read.

## Could not verify
- **The σ runs on the cured tree:** not run. I applied one hunk at a time to the base; I did not apply the whole cure.
- **The false refusal at the cap's edge:** by reading only. It needs about 70 s of real wait, like `acceptance_C_W22`.
- **One trial per configuration:** each single-hunk result is one run, with no repeats.
- **Reach in real operation:** for W4, W5 and E-32's ratification variant, not established.
- **Shard 1's current wall time:** not measured.

## Closure
- **Container absent.** `docker ps -a --filter name=spine-intake-test-pg-4699` prints nothing; `stop_db` runs `docker rm -f -v` after each run.
- **Volumes, by id.** `docker volume ls -q` gave 9 before and 3 new ids after, each attached to another agent's container (`docker ps -a --filter volume=`): 4696, 4712, 4711. None is mine.
- **Scratch worktree removed.** It was clean (`git status --porcelain` counts 0); `worktree remove --force` exited 0, and `worktree list` shows no 4699 entry.
- **No process or port left.** `pgrep` and `lsof -iTCP:10200` exit 1.
- **Tips untouched.** W2 is at `8e9a12da`, clean, and the amendment branch is at `ca85a7df`. I touched no other agent's container.
- **What remains under `S/4699/v2/`:**
  - `patch_4699.py` and `drive_v2_4699.py`;
  - `run-<config>.out` and `.log` for the seven configurations;
  - `volumes-before.txt`, `volumes-after.txt` and `volumes-new.txt`.

SAFE
