*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the maker did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed. The scratch files beside this file (red_tip.log, green1.log, green/, sigma/, ast/, shards/, volumes_*.txt) are the maker's own.*

# MAKER 4680: the cure of both refusals of the Cut C performer (PR-125, R1–R7)

Maker 4680 (Claude Opus 5.5). My definition pins xhigh effort; the founder asked for high. I ran as defined. I spawned no agents. The harness refuses a sub-agent's report file, so no file was written and this message is the whole report.

## Basis
- **Tip check (first command).** `git -C ".../gh-cut-c-performer-4677" rev-parse HEAD` printed `419912b4d656bd05387c81cd1ee55fede789f59e`. The same command at closure printed the same sha, and `status --porcelain` counted 0 lines. I never edited that worktree.
- **WT:** `~/Work/.libration-platform-worktrees/gh-cut-c-performer-cure-4680`.
- **Branch:** `claude/gh-cut-c-performer-cure-4680`, created off 419912b4.
- **Final tip:** `276fde735d2e0a0aef960a2f956c703a3ca380c2`. Nothing was pushed: `ls-remote --heads origin` for the branch returned 0 lines. No pull request.
- **Worker:** 4680. Container `spine-intake-test-pg-4680`, port 5501+4680 = 10181.
- **Read before building:** both door reports; PR-125, PR-119 and PR-123; the performer code; 0127's `eh_episode_guard` (manual and `seam_restored` branches) and `eh_page_guard`; psycopg 3.3.4's `transaction.py`; THE_HANDOFF §8 and §8.8.
- **TC, read after the orchestrator's correction** (TRANSITION-CORRECTION.md, S2 at :53, U1 at :24, U8 at :32). **No collision found.**
  - S2 says what an *allowed* restoration writes. R5 declines one case, which 0127's guard cannot write lawfully today anyway (it reads the latest attempt: observed/refused, so it admits only `awaiting_human`). E-19 records the lift.
  - R6 sends the non-IDLE case into the closed-connection path that PR-119 A5 already ruled. U1's clause "recovery discovers a committed unresolved claimed generation" then covers it: D does a lookup after the lease, and there is never a second accept.
- **The root's byte claims.** I found nothing that contradicts them. `page_emergency_handoffs` had exactly one caller (`sweep`) and one other mention (the map).

## Files changed (419912b4 → 276fde73; `git diff --numstat` names only permitted paths)
| path | numstat | lines at HEAD | sha256 (16 hex) |
|---|---|---|---|
| ARCHITECTURE_MAP.md | 2 3 | 1589 | 0ec5d2ddd1226cf0 |
| packages/spine/paging.py | 0 91 | 337 | 48f60d0db8489b60 |
| packages/spine/tests/test_governed_handoff_races.py | 449 0 | 2025 | a80c06197bfccb37 |
| packages/spine/triage/handoff.py | 175 16 | 1521 | 48521c0fd316aa80 |
| packages/spine/worker.py | 21 2 | 2419 | d915e2da58f0114f |

- **Witnesses appended at the end.** The races module's diff is one hunk, `@@ -1576,0 +1577,449 @@`, and the old file had 1576 lines. `test_governed_handoff.py` was not used.
- **paging.py is back to its 9887e5b5 bytes.** `git diff --quiet 9887e5b5 -- packages/spine/paging.py` → 0.

## Commits (local only)
1. **`d683da3f90b9c0016c2f188e520e2b0fb2e8481f`** (tree 224f7aac9e020bde9fd14c47b70d64c4ed571d73)
   - Subject: `test: the performer's enclosure, isolation, report and restoration witnesses — red on the performer's tip (doors 4679 B1/A4/A5, 4678 B1/A3)`
   - Manifest: `449 0 packages/spine/tests/test_governed_handoff_races.py`
2. **`2360c01182caf70b08b7f98855fc0b6a2a4f0f72`** (tree acfda5be467cffc6d16661278687546a05a782ea)
   - Subject: `fix: the performer's pass 5 inside the fictional enclosure, …`
   - Manifest: `0 91 paging.py` · `175 16 handoff.py` · `21 2 worker.py`
3. **`276fde735d2e0a0aef960a2f956c703a3ca380c2`** (tree dd4372a7ce6a727b1219271ec1a81d9fd0cf5a29)
   - Subject: `chore: ARCHITECTURE_MAP.md regenerated for the cured emergency_handoff organ`
   - Manifest: `2 3 ARCHITECTURE_MAP.md`

**Trailers.** Each commit's `interpret-trailers --parse` prints four lines: the brief's Landing-Basis, Claude-Session and Fable Co-Authored-By, plus a disclosed fourth, `Co-Authored-By: Claude Opus 5.5`. In every commit, the `Work manifest:` block equals `git show --numstat`.

## Witnesses: RED on 419912b4, then ok after the cure
All ten are in one appended class, `GovernedHandoffCutCPerformerCure`, with one new apparatus class, `CutCUnsentCommit`. On the performer's tip plus the witness commit: `Ran 10 tests in 99.388s / FAILED (failures=9)`, no ERROR, rc=1. Every FAIL is at its docstring's named first assertion:

- **E-W1** (R:1734) — `None != 'HandoffRefused: This handoff unit serves the fictional enclosure only.'`
  - The construction is a typed discovery with no head: manual_required/artifact_missing, not_due, and the first deadline more than 10 s away. So passes 1–4 nominate nothing; the docstring gives the reason pass by pass.
- **E-W1b** (R:1759) — `Tuples differ: ([(1,)], [(1,)]) != ([(0,)], [(0,)])`: a page and its page.sent were written.
- **E-W2** (R:1781) — `None != 'HandoffRefused: …'`
- **E-W3** (R:1801) — `[('manual_required','artifact_missing','unconfigured_contact',None)] != [(…,'not_due',None)]`
- **E-W4** (R:1832) — `'emergency_handoff' not found in {'errors': {'emergency_handoff': "LookupError: send_policy carries no 'oncall_page_ack' row — …"}, …`
- **E-W5** (R:1878) — `True is not false : ('the beat waited for the held row lock', {… 'pages': {'sent': 2, …`
- **E-W6** (R:1919) — `Tuples differ: ('awaiting_human', None, 1) != ('manual_required', 'adapter_missing', 1)`
- **E-W6b** — `ok` on the tip, **by construction**. The docstring and the red-first commit body both say so. Its σ is below.
- **E-W7** (R:1979) — the beat returned instead of raising. The RED tuple reads `(True, False, 'INTRANS', {… 'claimed': 1, 'entered': 1, 'accepted': 0 …})`.
  - What I observed on the tip: the A5 probe ran as a SAVEPOINT inside the uncommitted fence, was refused `eh_attempt_immutable` by its own uncommitted outcome, and logged "outcome ACK uncertain; attempt … already observed".
  - So the tip concluded the fence had committed when it never did. `uncertainty_cause` was *not* written: the probe was refused.
  - The beat carried on INTRANS. `last_inch` errored: "requires an idle AUTOCOMMIT connection".
- **E-W7b** (R:2016) — the beat returned: `(True, False, 'INTRANS', {… 'claimed': 0 …})`. The U8 log line was printed.

**After the cure (2360c011):** `Ran 10 tests in 90.456s / OK`. On the final tip, the class ran again inside the module run.

## R1–R7: mechanism chosen, and why
- **R1 — entry check** (`sweep`, after `_connection`)
  - The hunk: `with conn.cursor() as cur: assert_session_tenant(cur, t); _fictional(cur, t)`
  - `_fictional` is the enclosure's refusal: the same sentence and code, extracted from `_start`. `_start` still calls it where it did, under its table locks, so it is a pure extraction.
  - Why a plain read and not a `_pre` transaction: it adds no lock and no new contention or configuration failure class to passes 1–4.
- **R2 — pass 5 inside the enclosure.** I chose "the loop lives where the prelude lives".
  - Pass 5 is now three module constants and two per-row functions in handoff.py:
    - `_PAGE_OWED`: eh_page_guard's admission.
    - `_UNPAGED`: nomination. With no contact it nominates only not_due rows.
    - `_STALE`: nomination.
    - `_page_owed`: PRE(t), then ROWS(ep), then the owed re-read, then `_page` nested, or the unconfigured UPDATE.
    - `_page_stale`: PRE(t), then ROWS of the subject episode, then an UPDATE whose WHERE re-reads unacked/unsealed/overdue with RETURNING, then the staging insert.
  - The `_ack_minutes` and on-call reads stay plain reads before the loop.
  - `page_emergency_handoffs` is deleted: its only caller moved, and dead code that pages outside the enclosure is a hazard. paging.py returns to its pre-Cut-C bytes.
  - handoff.py imports paging's private `_page` and `_ack_minutes`. **Disclosed:** I found no precedent for importing a private name in product code (grep over `packages/spine/*.py`, tests excluded, returned nothing). The alternative was passing both a prelude and an isolator into paging, which is more indirection.
  - paging imports nothing of handoff. Importing paging alone leaves handoff unloaded (`False`).
- **R3 — per-row isolation.** Each owed row goes through `_isolated(..., classify=False)`, and each stale page through `_isolated(..., label="page_id", classify=False)`. `pages` keeps the shape `{sent, unconfigured, stale}`.
- **R4 — report beside the error.**
  - `sweep(..., out=None)` writes its counts into a caller's dict. `worker._handoff` passes one.
  - When an exception escapes after entry, with the connection open and the dict non-empty, it raises `_Partial(report, f"{type(exc).__name__}: {exc}")`.
  - An entry refusal leaves the dict empty and stays a plain error. A closed connection is re-raised untouched into the world path.
  - The organ statement stays a bare top-level `organ("emergency_handoff", lambda: _handoff(…))` before `understanding`, with no seam argument. The map's Runs cell is now `_handoff`.
- **R5 — restoration arm.**
  - `_CURRENT = "(a.attempt_id IS NULL OR a.contact_index=h.contact_index)"` is used in both `_RESTORABLE` (its lateral now also selects `attempt_id, contact_index`) and `_restore`'s re-read under ROWS.
  - The attempt it reads is the latest one, which is the one 0127 reads, and it must be at the current index or absent.
  - One constant, so each σ is one hunk. A `ponytail:` comment names the lift: E-19's reviewed 0127 amendment.
- **R6 — IDLE check.** `_unless_idle(conn)` is called first in the `_intent` U8 branch (after the log line, which does not touch the connection) and in the `_enter` A5 branch. If the connection is open and not IDLE, it calls `conn.close()`. The existing `if conn.closed: raise psycopg.OperationalError(f"… ACK uncertain for attempt {id}")` then fires.
- **R7 — counts defined.** `sweep`'s docstring now defines every key of the return value and of `pages`, `held`, `manual` and `failures`:
  - `entered` counts inside the fence before the outcome write (door 4679 A7; A5).
  - `accepted` / `refused` also count known history from the lookup (door 4678 A2).
  - `recovered` counts every lookup appended.
  - `pages` is present once pass 5's configuration reads succeed. In E-W4 it is therefore absent.
  - Every count is taken before its transaction's COMMIT, except `claimed`, `accepted`, `refused` and `unknown`.
  - No count's code changed and no key was renamed. The dict literal is identical and moved into `out.update`.

## Verification (final tip 276fde73, sequential, one container, `SPINE_TEST_WORKER=4680 python3 -B -m unittest -v packages.spine.tests.<m>` from WT)
The beat-caller grep matched 16 modules, all run below: archmap, confession, both governed modules, journeys 1–5, living_loop, paging, process_export, terminal_organ, triage_exits, walked_reach and worker_seams.
```
test_governed_handoff rc=0 wall=632s | Ran 91 tests in 630.786s | OK
test_governed_handoff_races rc=0 wall=340s | Ran 42 tests in 339.736s | OK
test_living_loop rc=0 wall=34s | Ran 20 tests in 32.977s | OK
test_paging rc=0 wall=16s | Ran 12 tests in 16.021s | OK
test_journey_1_member_reports rc=0 wall=21s | Ran 1 test in 19.682s | OK
test_archmap rc=0 wall=5s | Ran 13 tests in 4.954s | OK
test_confession rc=0 wall=22s | Ran 53 tests in 21.132s | OK
test_journey_2_operator_accepts rc=0 wall=19s | Ran 1 test in 18.958s | OK
test_journey_3_recipient_guided rc=0 wall=28s | Ran 1 test in 27.365s | OK
test_journey_4_maintainer_recovers rc=0 wall=26s | Ran 1 test in 25.286s | OK
test_journey_5_verifier_establishes rc=0 wall=19s | Ran 1 test in 18.643s | OK
test_process_export rc=0 wall=18s | Ran 1 test in 17.841s | OK
test_terminal_organ rc=0 wall=23s | Ran 28 tests in 22.135s | OK
test_triage_exits rc=0 wall=17s | Ran 36 tests in 16.200s | OK
test_walked_reach rc=0 wall=18s | Ran 7 tests in 18.124s | OK
test_worker_seams rc=0 wall=105s | Ran 19 tests in 104.361s | OK
test_migrations rc=0 wall=1s | Ran 10 tests in 0.405s | OK
test_tenancy_guard rc=0 wall=17s | Ran 11 tests in 16.612s | OK
test_suite_integrity rc=0 wall=35s | Ran 6 tests in 34.820s | OK
test_access_matrix rc=0 wall=16s | Ran 6 tests in 16.385s | OK
test_assignment_words rc=0 wall=18s | Ran 5 tests in 17.129s | OK
test_console_lexicon rc=0 wall=0s | Ran 17 tests in 0.356s | OK
test_console_design rc=0 wall=0s | Ran 20 tests in 0.142s | OK
test_human_act_actor rc=0 wall=19s | Ran 10 tests in 18.018s | OK
test_notice_templates rc=0 wall=100s | Ran 47 tests in 99.840s | OK
```
- **Governed logs:** 91 and 42 `ok` lines, 0 FAIL/ERROR. The Walking test (`test_cut_b_ready_folded_authority…`) is `ok`, as are the 9 C-W methods in the handoff module and the 21 in the races module.
- **Map:** `python3 -B tools/archmap.py --check` → "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0, after regeneration. Before regeneration it printed exit 1 at line 15, 476 → 475 symbols.
- **AST cmp of `_page` and `sweep_pages`** (source segments extracted by `ast.get_source_segment` at 419912b4 and HEAD):
  - `cmp _page rc=0` — 2278 bytes, sha256 281df6f06f1532f6 at both.
  - `cmp sweep_pages rc=0` — 8054 bytes, sha256 65eed30c7ebf13c4 at both.
- **Untouched paths:**
  - `git diff --quiet 419912b4 HEAD -- db/migrations handoff_fake.py release.py console_api.py store/fold.py statespec/model.py tests/test_governed_handoff.py` → `untouched_rc=0`. Each path exists at HEAD (`cat-file -e` yes ×7).
  - The sealed set plus `exchange` → `sealed_and_exchange_rc=0`.

## σ (detached scratch worktree at 276fde73; one exact replacement each; `diff -U0 | grep -c '^@@'` = 1 for all eight)
Each σ was run with its witnesses, then journey 1 and the living loop (the E\* pair door 4678 used), then `git checkout` and `diff --quiet` → 0.

| σ | witness RED line | E\* pair |
|---|---|---|
| R1: drop the entry check | E-W1 R:1736 `'emergency_handoff' unexpectedly found in {…'HandoffRefused: …'…}`<br>E-W2 R:1781 `None != 'HandoffRefused: …'` | OK / OK |
| R2: `_page_owed` without `_pre` | E-W1b R:1759 `([(1,)], [(1,)]) != ([(0,)], [(0,)])`<br>E-W3 R:1801 `…'unconfigured_contact'… != …'not_due'…`<br>E-W5 R:1878 `True is not false : ('the beat waited…'` | OK / OK |
| R3: owed loop without `_isolated` | E-W5 R:1880 `(0, {'sent': 0, …}, []) != (1, {'sent': 1, …}, [])` | OK / OK |
| R4: organ calls `sweep` directly | E-W4 R:1832 `'emergency_handoff' not found in …`<br>E-W1b R:1763 `None != 1 : what committed before the refusal is reported beside it` | OK / OK |
| R5: `_CURRENT` → `"true"` | E-W6 R:1919 `('awaiting_human', None, 1) != ('manual_required', 'adapter_missing', 1)` | OK / OK |
| R5x: `_CURRENT` → `"false"` (E-W6b's mandatory σ) | E-W6b R:1948 `0 != 1` (restored) | OK / OK |
| R6a: drop `_unless_idle` in `_enter` | E-W7 R:1979, the beat returned | OK / OK |
| R6b: drop `_unless_idle` in `_intent` | E-W7b R:2016, the beat returned | OK / OK |

- **Restored scratch tree:** `Ran 10 tests in 88.950s / OK`.
- **E\* result:** neither journey 1 nor the living loop reddened under any σ, so each witness is the sole refuser among that pair. The full E\* set was not run.

## Runtime and shards
- **Governed modules** (before = door 4678's measurement at 419912b4; after = this run):
  - `test_governed_handoff`: 628.985 s → 630.786 s (unchanged content).
  - `test_governed_handoff_races`: 236.601 s → 339.736 s. That is 32 → 42 tests; E-W6 alone needs about 60 s of real ladder cadence.
- **Shards.** `partition(discover(), 6)`, imported read-only, gives `races` shard 1 and `handoff` shard 6, sizes [26, 26, 26, 25, 25, 25], at both HEAD and 419912b4 (base extracted by `git archive`, `SPINE_TESTS_ROOT`). The two partition JSONs `cmp` equal, rc=0. **No module changed shard.**

## Unwitnessed, and why
- **Pass 5's stale seal under PRE/ROWS, and its per-row isolation.** Built by reading. A stale page needs the unchanged 30-minute `oncall_page_ack` clock. I did not shorten the seeded policy: that is PR-110's acceptance, and I ran no acceptance method.
- **R7.** It is a docstring; there is nothing to witness.
- **E-W7/E-W7b's state is an apparatus construction.** `CutCUnsentCommit` withholds the COMMIT and raises a no-sqlstate `OperationalError`, which leaves libpq INTRANS. I have **not established** that real psycopg or libpq ever reaches that state on its own; R6 guards it defensively.

## What the brief asked that I did not do, or did differently
- **Per-requirement witness runs.** I built R1–R7, then ran the ten witnesses once, not after each requirement. The σ table establishes, hunk by hunk, which requirement turns which witness.
- **E-W2's campus** is a bare `spine.tenants` row created with `synthetic=false`, with no graph copied. It is observed via `cutc_on`.
- **E-W3 flips the flag mid-beat** (after the entry check), so that it witnesses R2's write rather than R1 again.
- **I added E-W7b** (the U8 branch) beside E-W7, so both R6 hunks are witnessed.
- **The `_start` extraction** (`_fictional`) is a small edit to Cut B code, identical in behaviour.

## Found, not mine to cure
- **The incumbent `sweep_pages` stale arm reads no `subject_kind`.** When the `page` organ runs (window seam configured), it seals `emergency_handoff` pages stale outside the enclosure, regardless of the window. It must stay byte-identical (E-5), so I left it. This is for the orchestrator to docket.

## Could not verify
CI/Linux; the acceptance methods; the full E\* set; `check_landing.py` on my commits (not run).

## Revert commands
- **Whole cure:** `git -C "<WT>" revert --no-edit 276fde73 2360c011 d683da3f`
- **Cure only, leaving the witnesses** (they turn red again): `git -C "<WT>" revert --no-edit 276fde73 2360c011`

## Closure (00:36 IST, read from `date`)
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4680` → 0 lines.
- **Volumes:** `docker volume ls -q` before and after `diff` equal (rc=0). The same six ids: 7e6cf19d…, 9cd26430…, 892c55f8…, b68ff35d…, d8b0b02e…, d79c49f5….
- **Processes:** my runners and worker-4680 processes → 0.
- **Scratch worktree** `…/scratchpad/4680/wt`: removed (rc=0), path gone, `worktree list` count 0.
- **WT:** clean (`status --porcelain` → 0) at 276fde73.
- **Scratch evidence** is in `…/scratchpad/4680/`: `red_tip.log`, `green1.log`, `green/`, `sigma/` (the diffs, logs and runners), `ast/`, `shards/` and `volumes_*.txt`.

**Branch sha (local, not pushed): 276fde735d2e0a0aef960a2f956c703a3ca380c2.**
