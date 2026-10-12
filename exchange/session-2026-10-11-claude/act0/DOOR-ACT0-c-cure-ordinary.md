## DOOR-ACT0-c (ordinary), worker 4894: the ACT-0 cure delta `a9294a148..cbf3fcd89`

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file:** not written. The harness tells sub-agents not to write report .md files, and memory note `libration-subagent-report-files-refused` records the same refusal, so I did not try `exchange/session-2026-10-11-claude/act0/DOOR-ACT0-c-cure-ordinary.md`. Please save this text verbatim.

**Clock:** IST, read from `date`: 05:17:00 to 05:36:25. **Subject:** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870`, tip `cbf3fcd89a30d218792445c83afe0a18bfe8a4ec`, linear on a9294a148 (`git log --format='%H %P'`). Local `main` = merge-base = `a2eed0dfb`. Interpreter Python 3.14.3, psycopg 3.3.4. CI uses 3.12, so **this is not the same oracle**. Scratch: `scratchpad/4894/` (`prior/`, `tip/`, `sabE1/`, `sabT/` exports; `probes/`; `runs/`).

### 1. The delta
- `git diff --numstat a9294a148 cbf3fcd89` → `1 1 ARCHITECTURE_MAP.md` · `31 5 packages/spine/enclosure.py` · `77 0 packages/spine/tests/test_terminal_organ.py` · `35 9 packages/spine/worker.py`. f2cabc3a3 holds the last three lines and cbf3fcd89 holds only the map line. This matches the brief.
- I parsed `SEALED` (12 entries) with `ast` from `tools/session.py`, and the 14 `files` from `tools/stranger_sources.json`. Their intersection with the changed set is ∅ for both, and `test_terminal_organ.py` is not bound.
- No path under `db/`, `api/` or `triage/` changed, and neither did `session/HANDOFF_LOG.md` or any LAW-3 canon file.
- `git diff --quiet a9294a148 cbf3fcd89 -- packages/spine/tests/test_activation_enclosure.py` → exit 0. At the tip the witness is 25999 B, sha256 `32163f196525d504…`.
- `tenancy.py` is unchanged since main: `git diff --quiet a2eed0dfb cbf3fcd89 -- packages/spine/tenancy.py` → 0.
- The sha256 prefixes of the tip files equal the maker's table: `89091a723eec75be`, `d16c160d56c5c563`, `c532c9b89b228eee`, `a7a3f3537c0e0d88`, `dde6fe288bf9aa5b`.

### 2. The two new witnesses (read whole)
- **Witness 1** (`test_terminal_organ.py:1652–1679`) uses a fictional campus with no card, then flips it `synthetic=false`.
  - The real `worker.beat` must return exactly `{"resolved":0,"returned":0,"held":[],"enclosure":"not_fictional"}` (:1672–1674).
  - It is flipped back, and the next beat must return exactly the dict without the key (:1675–1679).
- **Witness 2** (`:1681–1724`) uses a card at the gate. `mock.patch.object(worker, "commit_action")` (:1711) raises `DeadlockDetected` and then `LockNotAvailable` for `seal_proof` only, and calls the real function for every other action.
  - Each subtest asserts: errors `{}`; `held` equals exactly one entry at layer `contention` with the error named (:1716–1718); base `resolved_pending_proof`; `_sealed == 0`.
  - A final un-injected beat must give `resolved == 1` and base `resolved`.
- **Do they pass vacuously?** No.
  - Both assert whole dicts or lists, so a terminal that never ran, or an empty hold list, fails.
  - `_sealed` counts staged `card.proof_finalized` rows, and fold only sets `folded = true` (`store/fold.py:480,506`, no DELETE), so 0 is a real count.
  - The patch takes effect because `_terminal` resolves `commit_action` from worker's globals at call time.
- **Red, driven by me.** Export of a9294a14 with the tip's test file dropped in (`diff -rq` against the tip export shows only `enclosure.py` and `worker.py`). Exit 1, `Ran 2 tests in 16.254s` / `FAILED (failures=3)`:
  - `AssertionError: {'resolved': 0, 'returned': 0, 'held': []} != {'resolved': 0, 'returned': 0, 'held': [], 'enclosure': 'not_fictional'}`
  - `AssertionError: Lists differ: [{'ca[53 chars]r': 'seal', 'detail': 'DeadlockDetected: deadlock detected'}] != [{'ca[53 chars]r': 'contention', …`
  - `AssertionError: Lists differ: [{'ca[53 chars]r': 'seal', 'detail': 'LockNotAvailable: cance[32 chars]ut'}] != [{'ca[53 chars]r': 'contention', …`
- **Green on the tip export:** exit 0, `Ran 2 tests in 16.393s` / `OK`.
- **σT, my own signal check.** In a copy of the tip I replaced the terminal's select ask (worker.py:1527–1533) with `fenced = None`.
  - Witness 1 went red with the same first assertion line.
  - E1 alone, with `verifier/` present, stayed green: `Ran 1 test in 30.996s` / `OK`.
  - So witness 1 is the only check that refuses this sabotage, which gives it signal under the doctrine.
  - My first σT run had no `verifier/` in the export, so E1 raised `FileNotFoundError` at line 238, after the assertions that bear on the sabotage. That was an export artefact, which I re-ran and cured.

### 3. The product changes, against the bytes
**(a) The select ask.**
- `_terminal` asserts the tenant on its cursor (worker.py:1513–1514). It then calls `require_enclosure(..., purpose="terminal_select")` on the same cursor (:1527–1530), which asserts the same tenant again through the one guard (enclosure.py:91). On refusal `closing = {}` and `closable` is not called (:1534).
- `enclosure` is added only `if fenced`, in both returns (:1569 and :1679).
- **Absent on fictional beats:**
  - The early-return path is shown absent by witness 1's second beat.
  - The full path is shown absent by existing exact-dict assertions on fictional campuses (`test_terminal_organ.py:514, :680, :871`, e.g. `{"resolved": 1, "returned": 0, "held": []}`), which are green in the 30-test run.
- **σE1 still bites at the tip.** In a copy of cbf3fcd89, closable's enclosure (ride_back.py:506–511) was replaced by `assert_session_tenant(cur, tenant_id)`, matched exactly once. Exit 1, `Ran 8 tests in 36.362s` / `FAILED (failures=1)`: E1 only, line 230, `AssertionError: '<card>' unexpectedly found in {…}`.
  - E1's terminal-path lines 226–228 no longer catch this, because the terminal now guards itself. The two guards are witnessed separately: σE1 by E1:230, σT by witness 1.

**(b) `contention`.**
- The `except` clauses (worker.py:1651–1668) sit outside `with conn.transaction():` (:1631). The connection is autocommit (worker.py:394), so the exit of that block issues ROLLBACK, covering the enclosure read, the move and the payload's `_checkpoint_over`, before `held.append`.
- Only the two exact classes are caught. In psycopg 3.3.4, `DeadlockDetected.__subclasses__()` and `LockNotAvailable.__subclasses__()` are both `[]`.
- The clause sits after `EnclosureRefused` and before `ActionRefused`, `_Unsealable` and `Exception`. No other class changes label. 40001 and 57014 still read `seal` (A3).
- On main, no reader outside tests consumes the terminal's `layer`: `git grep` over `packages` and `web/src` found only the producer at worker.py:1658 and handoff's own unrelated `out["contention"]`.

**(c) Aborted transaction.**
- `probes/probe_inerror.py` ran on my container, with `SELECT 1/0` to reach status `INERROR`.
- **Tip:**
  - `require_enclosure` select → `ValueError: ride_back.terminal (terminal_select): this transaction is aborted; roll it back before asking the enclosure`.
  - commit → the same with `(terminal_commit)`.
  - An unknown capability → the same ValueError, not `DeclarationError` (A6).
  - `ride_back.closable` → **RAISED** the same ValueError, never `{}`.
  - Control after rollback: select → `None`, closable → `{}`.
- **Prior export:** every call raised the guard's `ValueError: this session's \`app.tenant_id\` is not a readable tenant id (InFailedSqlTransaction)…`.
- The guard is untouched (above) and not copied: `git grep -n "current_setting\|app.tenant_id\|InFailedSqlTransaction" cbf3fcd89 -- packages/spine/enclosure.py` → exit 1. `test_tenancy_guard` → `Ran 11 tests` / `OK` (§4).

**(d) The header's readers.** I ran `git grep -n synthetic cbf3fcd89 -- 'packages/spine/*.py' ':!packages/spine/tests'`. The code readers outside enclosure.py are:
- ride_back.py:181 (`_fictional`);
- :288 (`receivable`, def :280);
- :806–812 (`_LIVE_TOKEN`);
- triage/handoff.py:203 (`_fictional`);
- :756 (inside `claim_handoff`, def :743).

These are exactly the five the header names (enclosure.py:6–10). The other hits are prose (ride_back.py:38, :499; handoff.py:1440) or the unrelated `synthetic-campus-ontology` string in `understand/*`.

Beyond the brief's glob:
- Repo-wide `*.py` outside `packages/spine`: only writers and prose (`db/apply_harness.py:1033,2394`, …).
- `git grep -n -i synthetic cbf3fcd89 -- db/migrations`: the readers are only 0127:455 and :496. 0001 declares the column and seeds it.
- No reader is missed. One route is unlisted (A5).

**(e) The `ponytail:` comment (worker.py:1618–1630).**
- handoff.py:212 is `SET LOCAL lock_timeout = '250ms'` in `_start`.
- :953 is `_rows`' card `FOR UPDATE`, reached from `_intent` at :1183, after `_pre` at :1182 → `_start` (:942).
- 0127:1228 is the card `FOR UPDATE` and :1276 the tenants `FOR UPDATE` in the outbox guard. The permit guard takes tenants `FOR UPDATE` at :1347.
- console_api.py:3551 maps `40001/40P01/55P03/57014` (or any `OperationalError`) to `_handoff_http`. That returns 503 `temporarily_unavailable`, "Read or replay this request identifier" (:3530–3536).
- The inverted order and the 250 ms give-up are stated truly. The 503 holds only for console-reached writers (A2).

### 4. Runs on W at the tip
`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4894 PYTHONPATH=W python3 -P -m unittest -v`, sequential, each redirected to a file with its own exit file. Every run exited 0, and no run printed a skip or an expected failure.

| Module | Result line |
|---|---|
| test_activation_enclosure | `Ran 8 tests in 40.566s` / `OK` |
| test_terminal_organ | `Ran 30 tests in 27.152s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 19.903s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 40.499s` / `OK` |
| test_archmap | `Ran 13 tests in 5.282s` / `OK` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0) |
| test_verification | `Ran 47 tests in 186.498s` / `OK` |
| test_living_loop | `Ran 20 tests in 39.464s` / `OK` |
| test_cascade_wire | `Ran 11 tests in 18.640s` / `OK` |
| test_journey_4_maintainer_recovers | `Ran 1 test in 32.731s` / `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 32.430s` / `OK` |

Nothing was red, so no export of main was needed. HEAD after the runs was `cbf3fcd89…`.

### 5. Disclosure
- **Added lines.** I scanned the 144 added lines (31+35+77+1) with main's `pii.py` (unchanged: `git diff --quiet a2eed0dfb cbf3fcd89 -- packages/spine/pii.py` → 0), plus account-path, URL, hostname and credential patterns. Nothing on any pattern.
- **Commit messages.** One email-class hit and one hostname-class hit per message, ×2. Both are the `Co-Authored-By: Claude Opus 5.5 <noreply@…>` attribution trailer (`grep -a -c` of the exact trailer → 2).
- **Author identity.** Both commits carry the repository owner's configured git identity (a person-email class), the same as 16 of main's last 20 commits. It is not a new disclosure.
- **The map.** `python3 -P tip/tools/archmap.py` to scratch, then `cmp` with `git show cbf3fcd89:ARCHITECTURE_MAP.md`, gives exit 0: 91409 B, sha256 prefix `dde6fe288bf9aa5b`, header `**99 modules · 498 public symbols**`. The committed diff is the one docstring line. f2cabc3a3's sources equal the tip's, so its committed map drifts by that line. I derived that; I did not run it.

### 6. What the landing message may claim (re-derived)
**Commit structure:**
- `150d47a78..cbf3fcd89` is **6 commits**: **four** product/test commits (f4ddf868 `79/0 enclosure, 14/0 ride_back`; c0008258 `28/12 worker`; a9294a14 `5/0 worker`, comment only; f2cabc3a) plus **two** map regenerations (c845e931 `11/2`, cbf3fcd8 `1/1`).
- From main (`a2eed0dfb..cbf3fcd89`) it is 7 commits, adding the witness commit 150d47a7 (`463/0`).

**Numstats:**
- Cumulative from `150d47a7`: `11 2 ARCHITECTURE_MAP.md · 105 0 enclosure.py · 14 0 ride_back.py · 77 0 test_terminal_organ.py · 63 16 worker.py`.
- From main: those five plus `463 0 test_activation_enclosure.py`, i.e. 6 files, 733 insertions, 18 deletions.

**Other claims it may make:**
- "the enclosure and its first capability": enclosure.py:1 and `CAPABILITIES` with one entry (:58–63).
- The witness is unchanged.
- The new witnesses went red then green (counts as quoted above).
- σE1 still bites, and σT is refused only by witness 1.
- The map is byte-equal.
- The eleven rows in §4 are green on 3.14.3 at the tip.

**It may NOT claim:**
- that ACT-0 is complete;
- a single implementation of the campus reading (the header now disclaims it);
- that handoff writers "wait out" a close;
- that each commit is green;
- that CI or Python 3.12 has passed;
- that a live deadlock or lock timeout against the terminal is in the committed suite (A4);
- that the enclosure fences the whole terminal (A7).

## BLOCKING
**None.**

## Advisory
- **A1. The brief's commit count does not match the bytes.** It says "six product/test commits plus two map regenerations". The truth is four plus two over 150d47a7, or five (with the witness) plus two over main (§6). Do not carry the brief's figure into the landing message.
- **A2. The `ponytail:` comment's 503 clause is half-true** (worker.py:1626–1629).
  - The console-reached writers do get the 503 (console_api.py:3551 → :3530–3536).
  - The handoff performer `_intent` also gives up at 250 ms (`_pre` → `_start`, handoff.py:1182, :942, :212). But `_isolated` counts that 55P03 as `contention` and moves on (handoff.py:1413–1414). No 503 is involved.
- **A3. The terminal's contention set is narrower than the performer's.**
  - The terminal labels only 40P01 and 55P03 (worker.py:1654–1655). The performer's `_CONTENTION` also includes 57014 and 40001 (handoff.py:800).
  - The terminal sets no statement_timeout and runs READ COMMITTED, so the gap is unlikely to matter. It is noted for consistency.
- **A4. Witness 2 is mock-level.**
  - A constructed exception is raised by a patched `commit_action` (test_terminal_organ.py:1711). No server-side lock conflict occurs.
  - The docstring's "as PostgreSQL raises it inside the move's transaction" (:1693–1695) over-reads that.
  - The label is witnessed. The live deadlock and timeout paths were driven only in door 4881's scratch probes, not in the suite.
- **A5. Two small prose gaps in enclosure.py.**
  - The header's route list for `ride_back._fictional`, "approve, send, a YES, the housekeeping's withdraw" (enclosure.py:6–7), omits `attestation_refusal` (ride_back.py:477, via `askable`). The reader itself is named.
  - The `CAPABILITIES` comment at enclosure.py:60 still names only `ride_back.closable` for `terminal_select`, though worker.py:1528–1530 now asks it too.
- **A6. An aborted transaction outranks the declaration check.** On `INERROR`, an undeclared capability gets the aborted-transaction `ValueError`, not `DeclarationError` (enclosure.py:88–97; my probe). It still refuses, and nothing is read.
- **A7. The `enclosure` key names only the close leg's refusal.** On a refused campus, `seal_proof`, `reterminalize` and `reopen_verdict_error` still run in the same beat (worker.py:1584–1598; door 4881 A7). Nobody should read the key as "the terminal is fenced".
- **A8. Journey 4 again wrote bytecode.**
  - Its subprocess passes only PATH and a few other variables in `env` (test_journey_4_maintainer_recovers.py:208–211), so `PYTHONDONTWRITEBYTECODE` does not reach it.
  - It left 13 ignored `__pycache__/` directories in W: 70 `*.cpython-314.pyc` files, born 05:31:19–20, inside my J4 run (05:30:58–05:31:32).
  - I removed exactly those directories, asserting each held only those files. `git status --porcelain --ignored` now prints nothing.
- **A9. Carried forward.**
  - The intermediate commits are red (f2cabc3a by the map derivation in §5; earlier ones per door 4880 A5), so land as one unit.
  - Neither commit carries `Landing-Basis:` (`%(trailers:key=Landing-Basis)` → 0 lines). The landing commit must.
  - A4 of the earlier doors (the witness prose at test_activation_enclosure.py:322–323) remains a record for the hand.

## Could not verify
- **Not run:** CI, Python 3.12, the full oracle, `evals/check_landing.py` and modules outside the named list.
- **Intermediate commits:** I did not run f2cabc3a3's `test_archmap` red myself. Its drift is derived (§5).
- **A live lock conflict against the terminal under the cure:** not driven. Both new labels were exercised only through the mock.
- **Whether two processes per campus is a supported deployment shape:** not established, and nothing I found enforces "one campus per process".
- **Slip disclosed:** one read-only command chained `cd /private/tmp && python3 -I …` for the sealed and bound check. The `cd` took, and nothing was written. **Walls:** I opened no walled path, every export was limited to `packages db tools evals verifier`, and no search printed a walled line.
- **Containers:** I used only `spine-intake-test-pg-4894`, and `docker ps -a` shows it gone. Containers `-4875`, `-4876`, `-4883` and `-4899` belong to others and I did not touch them. W is clean at `cbf3fcd89`.

SAFE
