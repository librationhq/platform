# DOOR 4577: G-J4-d carried onto main, and journey 4's docstring corrected (maker 4572; the cure's door was 4564)

I wrote this report on 2026-09-25T21:31:54Z (the clock, read in the command that wrote it). Door: worker 4577 (Opus 5.5, xhigh). I made nothing in this unit and spawned no agents.

- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4577-carry`, detached at the tip. It is removed (`worktree remove` exit 0; `worktree list | grep -c door-4577` → `0`).
- **Container:** only `spine-intake-test-pg-4577` (`SPINE_TEST_WORKER=4577`, port 10078). It is removed.
- **Scratch:** my scratch files are in `<mine>/4577/`, where `<mine>` = `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad`. None of them is committed.
- **Nothing written to the repository:** I wrote nothing to `main` or to the branch under review.

## 1 · The tip

- **The first read:** `git fetch origin`, then `git rev-parse`:
  - `origin/claude/worker-db-restart-4572` = `88bd68853f49604f98a4ac9e4f34554bbc501819`, the brief's tip.
  - `origin/main` = `e04556f53c33540b384a729d2c4e7f25e55865e0`.
  - At `21:29:48Z`, `git ls-remote` still reads the branch at `88bd6885…`.
- **The parents:**
  - `88bd6885`'s parent is `e0832680bf3fc4d70a04d2754d06928395431bea`.
  - `e0832680`'s parent is `e04556f5`.
  - So the branch is two commits on `e04556f5`, as the brief says.
- **Main moved while I worked.** The shared checkout's reflog reads `12c32372 refs/remotes/origin/main@{2026-09-26T02:53:36+05:30}: fetch -q origin: fast-forward`, which is 21:23:36Z. It was a fetch that was not mine.
  - `origin/main` is now `12c32372f789ede7bfac8d35fc22a2e88f0478b7`, three commits past `e04556f5`: the RLS probe landing, `6d638edd`, `10f6921d`, `12c32372`.
  - `git ls-remote` confirms `refs/heads/main` = `12c32372…` at 21:29:48Z.
  - Those three commits touch none of the unit's three paths. `git diff --quiet e04556f5 12c32372 -- packages/spine/worker.py packages/spine/tests/test_worker_seams.py packages/spine/tests/test_journey_4_maintainer_recovers.py` → `overlap-exit=0`.
  - They touch `ARCHITECTURE_MAP.md`, `exchange/CAPABILITY_LEDGER.md` (the R-ALL.tenancy and R-ALL.roles rows only), `packages/spine/tests/test_rls_probe.py`, `session/HANDOFF_LOG.md` and three evidence files.

## 2 · The carry is byte-equal

- **The brief's literal command does not print nothing, and it cannot.** `git diff f3051bc2 e0832680 -- packages/` prints 580 insertions and 1 deletion in `test_journey_4_maintainer_recovers.py` and `test_living_loop.py` (`diff --quiet` exit `1`).
  - The reason: `f3051bc2`'s parent is `96a6c051`, and `e0832680`'s is `e04556f5`.
  - That output is byte-for-byte main's own movement between the two parents: `cmp` of the literal diff against `git diff 96a6c051 e04556f5 -- packages/` → `literal-equals-main-movement-cmp-exit=0`.
  - None of it is the carry's (A2).
- **The forms that test the carry, all equal:**
  - The two cure files: `git diff --quiet f3051bc2 e0832680 -- packages/spine/worker.py packages/spine/tests/test_worker_seams.py` → `cure-files-equal-exit=0`.
  - The patch text: `cmp` of `git diff f3051bc2^ f3051bc2` against `git diff e0832680^ e0832680` → `patch-text-cmp-exit=0`.
  - The patch-id: `git patch-id --stable` gives `021b189435ace10a3be1c28253c0f7050450d39b` for both commits.
  - `--numstat` for both: `129 0 packages/spine/tests/test_worker_seams.py` and `18 1 packages/spine/worker.py`.
- **The -x trailer:** the message differs from `f3051bc2`'s by one added line, `(cherry picked from commit f3051bc205f7b7c2e1d1aab04c45a6262f795255)`. It follows the carried trailers (`diff` of the two messages: `29a30 > (cherry picked from commit f3051bc2…)`).
  - `git interpret-trailers --parse` still reads the three trailers: `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051`, `Co-Authored-By`, and 4559's `Claude-Session`.
- **So door 4564's verdict carries.** It was given on `f3051bc2`'s bytes, and the carry changed none of them. I did not re-drive its sabotages, as the brief instructs.

## 3 · The docstring commit

- **One file.** `git diff --numstat e0832680 88bd6885` → `11 8 packages/spine/tests/test_journey_4_maintainer_recovers.py`, and nothing else. It is one hunk, `@@ -45,14 +45,17 @@`.
- **Docstring only, proved by AST.** `<mine>/4577/astcmp.py` parses both blobs and strips the module docstring. It prints:
  - `non-docstring AST equal: True`;
  - `module docstring ends at line: 126 -> 129`;
  - `docstring changed: True` (exit 0).
  - So no assertion and no test line moved.
- **Before** (`e0832680`, lines 47–55):
  ```
    * **a database restart under a standing worker** (J-4's "restarts are
      handled"): `beat` isolates every organ's exception, the world's
      included, so `run_forever`'s `WORLD` reconnect never fires. Measured
      by the maker's probe on a bare campus, not by this module: with its
      connection terminated under it, a standing worker logged an
      `OperationalError` for every organ it ran and for its mark, on every
      beat, and its mark never moved again (40 s observed, past
      `BACKOFF_SECONDS`). Owed: a world failure inside a beat reaches the
      reconnect;
  ```
- **After** (`88bd6885`, lines 47–58):
  ```
    * **a database restart under a standing worker** (J-4's "restarts are
      handled", G-J4-d): not walked HERE, since this rehearsal's outage leg
      ③ is the model's, not the database's, but walked by the tree:
      `test_worker_seams.py::StandingWorkerReconnects` runs a real
      `python3 -m packages.spine.worker --interval 1`, terminates its
      backend, then restarts its server, and after each the mark moves
      again within `BACKOFF_SECONDS` + 30 s. The cure is keyed on the
      connection's closed state in `beat`'s `organ()` helper: a dead
      connection leaves the beat for `run_forever`'s `WORLD` reconnect,
      and an error on a live one stays that organ's (cured by maker
      4559, doored SAFE by door 4564). A half-open socket psycopg
      has not noticed is walked nowhere (`worker.py`'s ponytail);
  ```
- **The new words are true of the tree**, clause by clause:
  - **"not walked HERE … leg ③ is the model's":** the legs table's row ③ is "the model outage (J-4)". `git grep -n -i -e pg_terminate_backend -e 'docker.*restart' -e restart_db -e stop_db` over the journey 4 module → exit `1`, no match. Its container comes from the `setUpClass` and `tearDownClass` it borrows from `LivingLoop` (lines 183–184); that is not a restart under a standing worker.
  - **"walked by the tree":**
    - `test_worker_seams.py:554-556` starts `[sys.executable, "-m", "packages.spine.worker", "--interval", "1"]`.
    - `:575-580` runs `pg_terminate_backend(pid, 5000)` on every other client backend.
    - `:588` runs `docker restart db_util.CONTAINER`.
    - `:567` sets `bound = worker.BACKOFF_SECONDS + 30`, and `:583` and `:594` assert `_moved(dead, bound)` and `_moved(down, bound)`.
  - **"keyed on the connection's closed state in `beat`'s `organ()` helper":** `worker.py:1543-1545` reads `if conn.closed: raise psycopg.OperationalError(...)`, after `organ()`'s `try/except`. `run_forever:2106-2117` is `except WORLD`, which closes, sets `conn = None`, sleeps `BACKOFF_SECONDS` and reconnects.
  - **"an error on a live one stays that organ's":** `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS` (`:609-622`) witnesses this with an injected `QueryCanceled`. Door 4564's probes P1–P4 measured real ones.
  - **"doored SAFE by door 4564":** that report's last line is `SAFE`.
  - **"A half-open socket … is walked nowhere (`worker.py`'s ponytail)":**
    - `worker.py:1540-1542` is the `ponytail:` line.
    - `git grep -i -e half-open -e 'half open' -e keepalive`, with the walled paths excluded, finds a half-open database socket only there and in this bullet. Every other hit is the model breaker's half-open probe, a validity interval, or an SSE keepalive in `test_client.py`. No walled path printed.
- **The heading above the bullet now contradicts it.** It still says "LEGS NOT WALKED — the tree cannot walk them" (A4). The maker disclosed this in its §4.2.

## 4 · The witness, once

Both runs used `SPINE_TEST_WORKER=4577` and `PYTHONPATH=<worktree>`, under `python3 -B -m unittest -v` on this machine's `Python 3.14.3`. Docker was up (`docker info` → `29.8.0`), and port 10078 was free beforehand. Each exit status was written to its own file before the next command.

| # | what | window (UTC) | verbatim result lines | exit | log sha256 (16) |
|---|---|---|---|---|---|
| 1 | `packages.spine.tests.test_worker_seams.StandingWorkerReconnects`, its own process | 21:23:19Z–21:24:41Z | `Ran 2 tests in 81.335s` / `OK` | `run1-exit=0` | `f1796262046502b1` |
| 2 | `packages.spine.tests.test_journey_4_maintainer_recovers`, a separate process | 21:24:47Z–21:25:14Z | `Ran 1 test in 26.542s` / `OK` | `run2-exit=0` | `b0eca3da4c8e8e3c` |

- **What run 1 shows:**
  - `test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT ... ok`: a real worker process; its backend terminated (`killed ≥ 1`); the server restarted by `docker restart` (exit 0 asserted); the mark moving again within `BACKOFF_SECONDS` + 30 s after each; the same process alive, exiting 0 on SIGTERM, with at least two `the world failed (OperationalError) — reconnecting` lines.
  - `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS ... ok`.
- **What run 2 shows:** `test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night ... ok`.
- **No failures in either log:** `grep -cE '\.\.\. (FAIL|ERROR|skipped)'` → `0` in both.
- **The only stderr noise** in run 2 is the `StarletteDeprecationWarning` about `httpx`.
- **Where the restart runs in the oracle, driven by import:** `statespec_shards.discover()` and `partition(…, 6)`.
  - At the tip, `test_worker_seams` is **position 22 of 22 in shard 4**, and journey 4 is in shard 3.
  - With `test_rls_probe` added (a re-cut on `12c32372`), it is **22 of 22 in shard 5**, and journey 4 is still in shard 3.
  - So F2's `docker restart` still precedes no module in its own shard's process. Door 4564 found the same thing at n = 6 on its tip.

## 5 · The walls

- **`check_landing` against `origin/main`, as the brief words it: REFUSED.**
  - `python3 -B <wt>/evals/check_landing.py --base origin/main --head HEAD` → `check-exit=1`.
  - The output, verbatim: `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.`
  - The cause is §1's movement of main, not the unit's bytes: `merge-base --is-ancestor origin/main HEAD` → `ancestor-exit=1`.
  - CI's door reads `BASE_SHA: ${{ github.event.pull_request.base.sha }}` (`.github/workflows/door.yml:170-172`). So a pull request opened from this branch as pushed would meet the same refusal (A1).
- **`check_landing` against the brief's pinned base: all five checks clean.**
  - `python3 -B <wt>/evals/check_landing.py --base e04556f53c33540b384a729d2c4e7f25e55865e0 --head HEAD` → `check-exit-pinned-base=0`:
  ```
  check_landing: base e04556f53c33  head HEAD  2 commit(s)  3 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
    · 88bd688 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at e04
    · e083268 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 158 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
- **`archmap`:** `python3 -B <wt>/tools/archmap.py --check` → `archmap-exit=0`, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Porcelain:** `git status --porcelain` in the worktree printed nothing after both runs (`porcelain-end` alone).
  - `--ignored` listed `__pycache__/` directories only. The child processes the tests start (`-m packages.spine.worker`) run without `-B` and wrote them.
  - They went with the worktree's removal.
- **The container:** `docker rm -f -v spine-intake-test-pg-4577` → `rm-exit=0`. `docker ps -a --filter name=spine-intake-test-pg-4577` → `0` lines. Processes naming `10078` or `SPINE_TEST_WORKER=4577` → `0`.
- **Fictional data only:** the person-data check is clean over the 158 added lines. The witness uses the seed campus `db_util.TENANT` and no person. This report carries no person-data.
- **No sealed path:** the sealed-set check above covers the unit. I touched no sealed path.

## 6 · The row the landing makes

- **The script:** `<orchestrator scratchpad>/ledger-move.py`. It reads maker 4559's report and takes its one proposed `| G-J4-d |` line (`MAKER-4559.md:184`). It then:
  - fills `<[^>]*door[^>]*>` with the landed door path;
  - prepends the hand's history clause;
  - applies the `old:new` pairs in `argv[8]`, asserting each `old` is in the capability cell;
  - unions witness and evidence with the base row;
  - regenerates the counts and runs `test_capability_ledger`.
- **The dry run.** I ran it twice, in a scratch clone of `12c32372` with the unit's three files overlaid and door 4564's report staged. The clone was `<mine>/4577/dry`, now deleted, and never pushed.
  - The door path `evidence/doors/worker-db-restart-2026-09-25/DOOR-4564.md` is **my assumption**.
  - The history clause `RED at e04556f5 (maker 4547's probe; door 4553)` is **also my assumption**.
- **Dry run (a): the three edits as the brief words them fail, closed.** `argv[8]` = `Built (f3051bc2):Built (e0832680)|no door has run the witness:` → `dry-a-exit=1`, `AssertionError: ('no door has run the witness', 'not in the proposed text')`.
  - The ledger was left untouched (`git diff --quiet` → `0`).
  - The phrase is one of maker 4559's §7 *reasons* (`MAKER-4559.md:177`), not a word of the row. Door 4564's "drop it" is therefore a no-op on the row (A3).
- **Dry run (b): evidence fill and sha re-point only.** `argv[8]` = `Built (f3051bc2):Built (e0832680)` → `dry-b-exit=0`, `module: OK`.
  - Counts: `rows: 206`, `state AMBER: 59`, `state RED: 63`, against main's `58` and `64`.
  - The row it writes, verbatim:
  ```
  | G-J4-d | journey | RED at e04556f5 (maker 4547's probe; door 4553). A standing worker survives a database restart: a world failure inside a beat reaches run_forever's reconnect. Built (e0832680): beat's organ() raises OperationalError out of the beat when its connection is closed, so run_forever reconnects after BACKOFF_SECONDS; every other exception, a live connection's OperationalError included, stays one organ's error. AMBER: the witness is a real worker process whose mark is read back by SQL (no §2 artifact), its module is HEDGED, and a half-open socket is not detected (the ponytail ceiling) | packages.spine.worker::beat; packages.spine.worker::run_forever | tests/test_worker_seams.py::StandingWorkerReconnects::test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT; tests/test_worker_seams.py::StandingWorkerReconnects::test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS | n/a | evidence/doors/worker-db-restart-2026-09-25/DOOR-4564.md | AMBER |
  ```
- **Against what the witness proves: true.**
  - **The capability sentence** is the target. The "Built" clause narrows it correctly: only a *closed* connection leaves the beat. Every other exception stays one organ's error, including an `OSError` or `MemoryError`, which are in `WORLD` (`damper.py:138-139`) but leave the connection live. This matches `worker.py:1532-1545` and the two tests.
  - **The three AMBER grounds hold:**
    - The mark is read by SQL (`test_worker_seams.py:531-535`).
    - The module is `HEDGED`: `"tests/test_worker_seams.py": _OPENSSL` in `test_capability_ledger.py`'s `HEDGED`.
    - The ponytail ceiling is not driven.
  - **The old parenthetical is dropped.** "today beat's organ isolation catches it … the mark never moves again", the second record door 4564's A5 named, is replaced by the proposal's text. The history clause keeps the prior state beside it.
- **The history clause:** I did not see the hand's. I cannot judge its words.
- **"Built (<landed sha>)" cannot be written inside the landing** (A3).
  - Main's merges rewrite shas. Measured: `origin/claude/land-rls-probe-2026-09-25`'s `1bd9d607`, `2ca77478` and `f1ca13fa` reached main as `12c32372`, `10f6921d` and `6d638edd`. Same author times; committer time `02:53:31+05:30` on all three.
  - So `e0832680`, or a re-cut's sha, is not the sha that reaches main.

## BLOCKING

**None.**

## Advisory

- **A1. The branch as pushed cannot land.** Main moved to `12c32372` at 21:23:36Z, mid-review, and `check_landing --base origin/main --head HEAD` refuses: `ancestor-exit=1`, `check-exit=1`.
  - CI's door passes `pull_request.base.sha` (`door.yml:170-172`), so it would refuse the same way.
  - This is landing mechanics, not the unit's bytes, which is why it is advisory: against the pinned base `e04556f5` all five checks are clean.
  - The landing is cut from current main and cherry-picked, per the landing-branch rule. Main's movement touches none of the three paths (`overlap-exit=0`), so a clean cherry-pick reproduces these bytes, and this verdict covers them.
  - A re-cut that changes any byte of the three paths is not covered.
- **A2. The brief's item-1 command cannot print nothing.**
  - `git diff f3051bc2 <commit 1> -- packages/` compares trees across different parents (`96a6c051` against `e04556f5`). It prints main's own movement, byte-equal by `cmp`.
  - The forms that test a carry are the patch text (`cmp` 0), the patch-id (equal), or the diff restricted to the cure's files (exit 0). All three hold here.
- **A3. Door 4564's three row edits need rewording for the hand's script.**
  - **"no door has run the witness"** is not in the row. As an `argv[8]` pair it makes `ledger-move.py` assert and exit 1, writing nothing (dry run (a)). Omit the pair; the drop is already true of the row.
  - **The evidence fill** works (dry run (b)).
    - Consider unioning this report's tracked path as well: it is the door that ran the witness on the carried bytes, `88bd6885`, where door 4564 ran it on `f3051bc2`.
  - **"Re-point Built (f3051bc2) at the sha that reaches main"** cannot be done inside the landing, because main's merge rewrites shas (§6, measured).
    - One option: keep `Built (f3051bc2, carried by cherry-pick)`. The `(cherry picked from commit f3051bc2…)` line travels in the landed message.
    - The other: re-point in a later records landing, once the landed sha exists.
    - Writing `e0832680`, or the re-cut's sha, would name a commit that is not on main.
- **A4. Journey 4's heading now contradicts its first bullet (§3.15).**
  - "**LEGS NOT WALKED — the tree cannot walk them, so they are named, never stubbed:**" (lines 44–45) heads a bullet that now says "walked by the tree".
  - It was already untrue of the "release applied to a database" bullet, which names `test_migration_release` (line 78). The maker disclosed this (its §4.2).
  - The maker's one-line cure is a later unit's: "LEGS NOT WALKED HERE — named, never stubbed; where another module of the tree walks one, its bullet names it".
- **A5. My own slip, disclosed.**
  - One read-only command began with `cd` into my scratch directory: the `statespec_shards` partition import. It wrote nothing, and it was not a worktree.
  - It is still a `cd` in a command chain, the class §8's E-3 names. Every other command used `git -C` or absolute paths.
- **A6. What I wrote outside my scratch directory, disclosed.**
  - My `git fetch origin` at the start updated the shared checkout's remote-tracking refs. It found no change: the reflog's later movement is not mine.
  - The scratch clone's checkout physically carried the tracked walled directories. I opened none of them, and the clone is deleted.
  - The worktree's ignored `__pycache__/` were written by the tests' child processes and went with the worktree.

## Could not verify

- **CI.** I did not observe `ubuntu-latest`, Python 3.12 or Linux Docker. Both runs are this machine's Python 3.14.3. Door 4564's 28.8–29.8 s slack was likewise measured on this machine only.
- **The re-cut.** I did not see it. That its three paths equal these bytes rests on `git diff --quiet e04556f5 12c32372 -- <three paths>` → `0`, read before 21:29:48Z. Main may move again.
- **The row as the hand will write it.** The history clause, the tracked door path and the `argv[8]` pairs are the hand's, and I did not see them. Dry run (b) used my assumptions for all three.
- **The sha that reaches main.** It cannot be known before the merge.
- **Door 4564's sabotages.** By instruction, I did not re-drive them. Its verdict rests on `f3051bc2`'s bytes, which the carry preserved (§2).
- **S2** (whether an E\* test also refuses the cure's sabotages): not measured by the maker, by door 4564 or by me.
- **The two modules in one process, or in their real shards.** I ran each once in its own process. I did not run them together, run the full oracle, or run a shard.

## Cost

- **Tokens:** the context counter read `14,987,335` left after I read the brief, and `14,860,350` before this write. That is about **127,000 tokens**, from a context-token counter, not an API bill.
- **Tool uses:** about **64**, counted by hand (±4). There is no machine counter.
- **Wall time:** from `21:21:58Z`, the first clock read (the fetch just before it), to this write; the clock is in the first paragraph.
  - The database-backed runs took about 1 min 49 s (81.335 s + 26.542 s of test time).
- **Agents:** none spawned. Nothing delegated.

SAFE
