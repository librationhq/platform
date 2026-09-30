# MAKER 4770 — OV-1-W: the WITNESSES for "the flood queue is never deleted from" (the founder's ruling 160: mark and scrub), red first

**Read `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/briefs/STANDING-BUILD-BRIEF-r17.md` whole first — it binds you.** Your id is 4770 (worker id, container `spine-intake-test-pg-4770`, scratch `<S>/4770/`). **You are the witness maker, not the builder:** no product byte, no migration.

## Read, whole (in C under `exchange/session-prepared-2026-09-25/`)
1. **The plan:** `investigations/ov1-ov2-flood-queue-PLAN-INV-4754/PLAN.md`. OV-1's witnesses (W1, W2(a) to (e), W3) and §8's cut are yours. OV-2 (W4 to W7, the render receipt) is not.
2. **The plan door's report:** `doors/ov1-ov2-flood-queue-PLAN-DOOR-4761/REPORT.md` (SAFE, advisories A1 to A11). Its scripts under `<S>/4761/runs/` are claims you may re-run.
3. **The founder's ruling 160 and the hand's reading:** `exchange/RULINGS_2026-09-30.md`, BATCH 10, on `main` since `85434a0e`.

## The hand's decisions (THIS governs)
- **D1 to D12:** the plan's first recommendation on each, as door 4761 judged it.
- **A1 is taken.** The store ties a report-less finish to its dead letter: a deferred constraint trigger refuses, at commit, a row marked finished with `report_id` NULL unless a quarantine row exists for it. 0110's index serves the lookup.
  - **Your witness W-A1, red first:** as `spine_app`, `UPDATE … SET drained_at = now(), payload = '{}'` on an active row with no report and no dead letter is refused at commit, and the row stays active with its words.
  - Door 4761 measured that UPDATE succeeding (`rowcount 1`) on r17 with the plan's design applied. Measure the base yourself.
- **A11:** finish-first in the poison arm is accepted in writing (0110's UniqueViolation belt), with no witness. The builder's prose says so.
- **A9:** your done list includes `test_schema_immutability` and the full `test_tenant_coherence`.
- **Placement (D4, A10):** the classes go in the incumbent modules, as the plan's D4 says. If you must add a module, measure its shard by the runner's own `partition()`. The door measured the moved-module count at 0 to 148 of 153 depending on the name, not the plan's "52 to 100".
- **Waits:** real 61-second waits where the plan says (D5). Never rewrite receipt times backwards.
- **The restricted role:** every witness that claims the runtime runs as `spine_app`, proven in the run (the door's re-drive shows `current_user=spine_app`, `rolsuper=false`, `rolbypassrls=false`).

## Base, branch, worktree
- **Base:** r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`. OV-1 is migration-bearing and lands in the stack's queue.
- **Worktree:** `git -C "<W2>" worktree add -b claude/ov1-never-deleted-witness-4770 "$HOME/Work/.libration-platform-worktrees/ov1-never-deleted-witness-4770" d3c31be4c45adb9e415cb00cef0437f7988480dd`.
- Root every run in your worktree, and print `packages.__file__` once.
- **Never touch `db/apply_harness.py`'s shared `spine-scratch-pg` container.**

## Evidence, pasted from tool output
- Each witness red at its named first assertion at the base, or at a named ERROR; say which, truthfully. Show the restricted role in each run.
- The incumbent tests of each touched module unchanged in outcome, except the named new reds. The seven incumbent moves the plan lists are the builder's, not yours; say which of your reds depend on them.
- `test_suite_integrity`, `test_fictional_register` and `test_tenancy_guard`.
- `python3 -B tools/archmap.py --check`.
- The partition.
- Your container gone.
- **For the builder's brief:** each witness's sabotage once the build is green, and any hunk no witness catches (door 4761's A11 finish-first is already known).

Do not push. The trailer paragraph: `Landing-Basis: founder 2026-09-30 · ruling 160 (exchange/RULINGS_2026-09-30.md, on main since 85434a0e) · the hand's plan OV-1 and its door`, then exactly one `Claude-Session: https://claude.ai/code/session_013AbZj4T1ENzVnQQK4eUre6`, then `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
