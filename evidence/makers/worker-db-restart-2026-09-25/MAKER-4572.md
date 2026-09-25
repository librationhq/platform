*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4572: G-J4-d carried onto main, with journey 4's not-walked bullet corrected

Maker: worker 4572 (Opus 5.5, xhigh). I spawned no agents. Worktree `~/Work/.libration-platform-worktrees/worker-db-restart-4572`; branch `claude/worker-db-restart-4572`; container `spine-intake-test-pg-4572` (port 10073), `SPINE_TEST_WORKER=4572`, removed at the end. My scratch files are in `<mine>/4572/`, where `<mine>` = `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad`. None of them is committed.

## 1 · The tip and the two commits

- `git fetch origin main`, then `git rev-parse origin/main` (21:09:12Z) → `e04556f53c33540b384a729d2c4e7f25e55865e0` (#255's main, per the brief). The branch was cut at exactly this sha.
- `git rev-parse origin/claude/worker-db-restart-4559` → `f3051bc205f7b7c2e1d1aab04c45a6262f795255`, the brief's cure sha.
- Pre-check that neither cure file moved on main: `git diff --stat 96a6c051… origin/main -- packages/spine/worker.py packages/spine/tests/test_worker_seams.py` printed nothing, `diff-exit=0`. `merge-base --is-ancestor 96a6c051 origin/main` → `ancestor-exit=0`.
- **Commit 1:** `git cherry-pick -x f3051bc2…` → `cp-exit=0`, no conflict:
  - `e0832680bf3fc4d70a04d2754d06928395431bea` "fix: a standing worker whose database connection dies reconnects — … (G-J4-d; maker 4559)".
  - The message is 4559's, plus `(cherry picked from commit f3051bc205f7b7c2e1d1aab04c45a6262f795255)`. Its trailers are 4559's own: Landing-Basis `… at 96a6c051`, and 4559's session.
  - `git diff --quiet f3051bc2 HEAD~1 -- packages/spine/worker.py packages/spine/tests/test_worker_seams.py` → `cure-files-identical-exit=0`. The two cure files are byte-identical to the doored tip.
- **Commit 2:** `88bd68853f49604f98a4ac9e4f34554bbc501819` "docs: journey 4's not-walked bullet for a database restart says what is now true — walked by the tree (test_worker_seams.StandingWorkerReconnects), not by this rehearsal (G-J4-d; door 4564 A5)".
  - Trailers, contiguous, as parsed by `git interpret-trailers --parse`:
    ```
    Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at e04556f5
    Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>
    Claude-Session: https://claude.ai/code/session_01MFUVHVfGpZ7YgBvUT5U49C
    ```
  - `git cat-file -e e04556f5:exchange/RULINGS_2026-09-25.md` → `rulings-exist=0`.
- **Pushed:** `git push -u origin claude/worker-db-restart-4572` → `push-exit=0`, `* [new branch] claude/worker-db-restart-4572 -> claude/worker-db-restart-4572`.
- `git ls-remote origin refs/heads/claude/worker-db-restart-4572` → **`88bd68853f49604f98a4ac9e4f34554bbc501819`**.

### Files changed, origin/main..HEAD

From `git diff --numstat origin/main HEAD`. The sha256 is the first 16 hex of the file at HEAD, and the lines are `wc -l` at HEAD:

| path | + | − | lines at HEAD | sha256 (16) | commit |
|---|---|---|---|---|---|
| `packages/spine/worker.py` | 18 | 1 | 2236 | `2e8eac4d783b4c10` | e0832680 (matches door 4564's §1 `2e8eac4d783b4c10…`) |
| `packages/spine/tests/test_worker_seams.py` | 129 | 0 | 626 | `2ae9d6397cd3f977` | e0832680 |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | 11 | 8 | 562 | `7dceaaf1fc307cf7` | 88bd6885 |

That is three paths: two from commit 1 and one from commit 2. No migration, no dependency, no sealed path.

## 2 · The bullet, before and after

Only the docstring changed. The span is lines 47–55 at e0832680 and lines 47–58 at HEAD. No assertion, no test line and no other file changed. I did the replace with `str.replace` after asserting that the old text occurred exactly once. I then trimmed one duplicated `G-J4-d` tag in the new text, before the commit.

**Before** (e04556f5 / e0832680, lines 47–55):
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

**After** (88bd6885, lines 47–58):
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

Every clause checked against the bytes:
- **"within `BACKOFF_SECONDS` + 30 s":** `bound = worker.BACKOFF_SECONDS + 30` and `self._moved(dead, bound)` / `self._moved(down, bound)` in the class.
- **"terminates its backend, then restarts its server":** `pg_terminate_backend(pid, 5000)`, then `docker restart db_util.CONTAINER`.
- **"an error on a live one stays that organ's":** `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS`.
- **"③ is the model's":** the legs table's row "③ the model outage (J-4)".
- **"doored SAFE by door 4564":** its report's last line reads `SAFE`.
- **The half-open socket:** the `# ponytail:` comment at the cure, and door 4564's "Could not verify: A pure lost socket".
- **Line length:** I added no line over 79 columns. The file's lines of 80 columns or more are all pre-existing (lines 8, 22–29, 151).

## 3 · The runs

The four test runs were one sequential script (`<mine>/4572/runs.sh`), with `PYTHONPATH=<wt>` and `SPINE_TEST_WORKER=4572`, under `python3 -B -m unittest -v`. Each exit status was written to its own file before the next command ran. The script ran from 21:12:26Z to 21:18:02Z on `Python 3.14.3` (this machine).

| # | what | verbatim result lines | exit | log sha256 (16) |
|---|---|---|---|---|
| 1 | `test_journey_4_maintainer_recovers` alone (its own process) | `Ran 1 test in 24.004s` / `OK` | `run1-exit=0` | `a8a7a7d8590a0e47` |
| 2 | `test_worker_seams` alone | `Ran 15 tests in 100.489s` / `OK` | `run2-exit=0` | `b4412895651fe92d` |
| 3 | `test_living_loop`, `test_journey_4_maintainer_recovers` and `test_worker_seams`, in that order, in one process | `Ran 36 tests in 163.414s` / `OK` | `run3-exit=0` | `ac59df92079cb270` |
| 4 | `test_tenancy_guard` and `test_suite_integrity` (the walls' SQL rule, because the carried cure adds SQL statements in a test file) | `Ran 17 tests in 46.826s` / `OK` | `run4-exit=0` | `870d9fd0d2aad001` |

- In each log, `grep -cE '\.\.\. (FAIL|ERROR|skipped)'` → `0`.
- Run 3's verbose lines include `test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT (…StandingWorkerReconnects…) ... ok` and `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS (…) ... ok`.

The checks, each run as its own command with its exit status read by `echo` straight after:
- `python3 -B <wt>/tools/archmap.py --check` → `archmap-exit=0`, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `python3 -B <wt>/evals/check_landing.py --base origin/main --head HEAD` → `check-exit=0`:
  ```
  check_landing: base origin/main  head HEAD  2 commit(s)  3 path(s)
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
- I pushed only after all six exits above read 0: four test runs and two checks.

Cleanup:
- `docker rm -f -v spine-intake-test-pg-4572` → `rm-exit=0`.
- `docker ps -a --filter name=spine-intake-test-pg-4572` → `0` lines.
- Worker or unittest processes naming `10073` or `4572` → `0`.
- `git status --porcelain` was empty before the push.

## 4 · What the brief asked that I did not do, or did differently

1. **The `Co-Authored-By` line.**
   - The brief spells it `Claude Opus 5.5 <noreply@anthropic.com>`.
   - I wrote `Claude Opus 5.5 (1M context) <noreply@anthropic.com>`. That is the harness's standing attribution instruction for this session, and it is the form on 4559's carried commit.
   - `check_landing` accepts either form, since it checks the trailer by name.
   - The `Claude-Session` is this session's, as the launch message directed, not the one printed in the brief.
2. **The list's heading is untouched, and it is now untrue of this bullet.**
   - The heading reads "**LEGS NOT WALKED — the tree cannot walk them, so they are named, never stubbed:**" (lines 44–45). The corrected bullet says the tree walks it.
   - The brief scoped the edit to the bullet, so I left the heading.
   - It was already untrue in the same way before this change:
     - of G-J4-b: door 4553's A2, which proposed "the recovery is not built" as the true heading;
     - of the "release applied to a database" bullet, which names `test_migration_release` applying it.
   - The bullet itself says "not walked HERE … but walked by the tree", so a reader of the bullet is not misled. A reader of the heading alone still is (§3.15).
   - Recommended one-line cure, for a later unit: "LEGS NOT WALKED HERE — named, never stubbed; where another module of the tree walks one, its bullet names it".
3. **Door 4564 A5's second record is not touched.** The `G-J4-d` row at `exchange/CAPABILITY_LEDGER.md:325` (at this tip) is left alone. The brief said no other file, and the docket (`exchange/DOCKET-2026-09-25.md:335`) makes the row's move the hand's step, with door 4564's A6 edits. Its "Built (f3051bc2)" will need re-pointing at the sha that reaches main, which is not e0832680 either if the landing re-cuts.
4. **Tests beyond the brief:** run 4 (`test_tenancy_guard`, `test_suite_integrity`), added under the walls' SQL rule. I ran no other module.
5. **One order only for run 3** (living_loop → journey 4 → worker_seams). I did not measure other orders or CI's shard composition.
6. **Not established:** CI (`ubuntu-latest`, Python 3.12, Linux Docker). Every run above is this machine's Python 3.14.3.
7. **The worktree is left in place**, clean, at `88bd6885`, for the orchestrator. The brief did not ask me to remove it.
8. **My slip, disclosed.**
   - One read-only command began `cd /tmp;` before a `grep` of five test files for cwd-dependent paths. It was not a worktree and it wrote nothing.
   - It is still a `cd` in a command chain, which the errors ledger names as a paid-for mistake. Every other command used absolute paths or `git -C`.

## 5 · Revert

- Before landing, nothing on `main` changed. The branch is only an unmerged ref, and this maker deletes nothing.
- After landing, with `<doc>` and `<cure>` the two shas that reach main: `git -C "~/Work/Libration AI Platform" revert --no-edit <doc> <cure>`.
- On this branch the shas are `88bd6885` and `e0832680`. Revert the docstring first, or the bullet claims a cure that is gone.

## 6 · Cost

- **Tokens:**
  - The context counter read `14,957,872` left at my first read after the brief. It read `14,880,095` before this write, so about **77,800 tokens**.
  - This is a context-token counter, not an API bill.
- **Tool uses:** about 35, counted by hand (±3).
- **Wall time:** from 21:09:12Z (the fetch) to the write of this report (the clock line at the foot).
  - About 5 min 36 s of that was the database-backed script (21:12:26Z–21:18:02Z).
- **Agents:** none spawned. Nothing delegated.

Written at `2026-09-25T21:19:36Z` (the clock, read in the command that wrote this file). Branch pushed: `claude/worker-db-restart-4572` = `88bd68853f49604f98a4ac9e4f34554bbc501819`.
