## M-ACT0-2 cure round (worker 4870, continued): the three advisories are cured, both new witnesses went red first and then green, and every listed module is green

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file:** not written; this harness refuses sub-agent report files. Please save this text verbatim.

**Clock:** IST, read from `date`. Start 04:57:14, end 05:13:28.
**Built on:** `a9294a148fdc7b1eea98232729044e61fd8b5859`, on branch `claude/act0-product-4870`, in W = `/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870`.
**New tip:** `cbf3fcd89a30d218792445c83afe0a18bfe8a4ec`. **Pushed:** nothing.

I read both door reports whole: 4881 (`DOOR-ACT0-b-race-privilege.md`) and 4880 (`DOOR-ACT0-a-ordinary.md`). I wrote nothing under either door's scratch directory. I re-checked the doors' load-bearing citations against the bytes:
- `handoff.py:212` sets `lock_timeout = '250ms'`.
- `:953` (`_rows`) takes the card `FOR UPDATE`.
- In 0127, the card is locked at `:1228` and the tenants row `FOR UPDATE` at `:1276`.
- `console_api.py` returns 503 `temporarily_unavailable` ("Read or replay this request identifier") for 55P03, 40P01, 40001 and 57014.

### 1. Commits
| sha | subject | numstat |
|---|---|---|
| `f2cabc3a3bc136fbc9ee27afac25dbc3cab7d1ca` | ACT-0: name the selection refusal and lock contention; refuse an aborted transaction by name | `31 5 packages/spine/enclosure.py` · `77 0 packages/spine/tests/test_terminal_organ.py` · `35 9 packages/spine/worker.py` |
| `cbf3fcd89a30d218792445c83afe0a18bfe8a4ec` | ACT-0: regenerate the architecture map after the enclosure header | `1 1 ARCHITECTURE_MAP.md` |

- I made one commit for all four items. Both witnesses live in one test file, and splitting it would need interactive staging.
- Both commits end with the trailer paragraph (`Claude-Session: libration-phase-1-784211`, then `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`).
- Cumulative `150d47a7..cbf3fcd89`: `11 2 ARCHITECTURE_MAP.md` · `105 0 packages/spine/enclosure.py` · `14 0 packages/spine/ride_back.py` · `77 0 packages/spine/tests/test_terminal_organ.py` · `63 16 packages/spine/worker.py`.

### 2. sha256 at the tip
| File | Lines | Bytes | sha256 (16) |
|---|---|---|---|
| packages/spine/enclosure.py | 105 | 5493 | 89091a723eec75be |
| packages/spine/worker.py | 2514 | 145529 | d16c160d56c5c563 |
| packages/spine/tests/test_terminal_organ.py | 1729 | 97299 | c532c9b89b228eee |
| ARCHITECTURE_MAP.md | 1627 | 91409 | dde6fe288bf9aa5b |
| packages/spine/ride_back.py (unchanged this round) | 931 | 45997 | a7a3f3537c0e0d88 |
| packages/spine/tests/test_activation_enclosure.py (accepted witness, untouched) | 463 | 25999 | 32163f196525d504 |

`test_terminal_organ.py` is not a bound file. I checked the 14 `files` in `tools/stranger_sources.json` and it is not among them.

### 3. What changed
**A2: the selection refusal is named.**
- `_terminal` now asks `require_enclosure(..., purpose="terminal_select")` itself.
- When that refuses, `closable` is not called. The terminal dict then carries `"enclosure": "<code>"` in both of its returns, present only when the refusal fires (the shape of `closed`/`recalled`).
- `errors` is unchanged, so E1's `_beat_errors` still passes.
- `closable` keeps its own guard for direct callers; E1 line 230 and E4 still witness it.

**A1: lock conflicts are labelled `contention`.**
- `except (psycopg.errors.DeadlockDetected, psycopg.errors.LockNotAvailable)` now records layer `contention`, with detail `"<Type>: <message>"`. The move has already rolled back whole, and the next beat retries it.
- The `ponytail:` comment now says:
  - the campus row is taken before the card row, because E3 needs it held at `commit_action` entry;
  - that is the inverse of the handoff performer's `_intent`, which takes the card `FOR UPDATE` and then the campus row `FOR UPDATE` in 0127's outbox and permit guards;
  - two processes on one campus and one card can close that cycle; PostgreSQL aborts one side, a terminal victim holds at `contention`, and the next beat recovers;
  - a flip and another worker's `_mark_beat` wait out the close, but a handoff writer gives up at its 250 ms `lock_timeout` (55P03), and the console answers with a replayable 503;
  - the upgrade path: move the openssl walk out from under the lock if the wait is ever measured; the order itself is E3's.
- The lock order itself is unchanged, as you directed.

**A5: aborted transactions, and non-autocommit connections.**
- `require_enclosure` now refuses `INERROR` first, raising `ValueError("{capability} ({purpose}): this transaction is aborted; roll it back before asking the enclosure")`.
- Why `ValueError`: `closable` answers `{}` only to `EnclosureRefused`, so it can never read an aborted transaction as an empty campus. `ValueError` is also the guard's own class.
- **The old misleading text came from `tenancy.assert_session_tenant`, the one guard. I left the guard and its text untouched and made no copy of it.**
- I documented in the docstring that on a connection that is not autocommit, `transaction_required` cannot fire, because the guard's own `SELECT` opens the implicit transaction. The `FOR SHARE` still holds until the caller ends that transaction.

**A3: the enclosure header is corrected.**
- The first line now reads `THE COMMON CAMPUS ENCLOSURE (ACT-0), with one declared capability so far.`
- **Your addendum said "the two existing readings". The bytes show more, so I named all of them.**
  - In Python, the readers of `synthetic` outside `enclosure.py` and the tests are: `ride_back._fictional` (via `askable`), `ride_back.receivable`'s join, `ride_back._LIVE_TOKEN`, `triage/handoff.py::_fictional`, and `claim_handoff`'s operator join.
  - In the database, there are 0127's handoff guards.
  - Source: `git grep -n synthetic -- 'packages/spine/*.py' ':!packages/spine/tests'`, read by hand.
- The thin wrappers are now the named upgrade.

### 4. Red and green
All runs used `SPINE_TEST_WORKER=4870`, `PYTHONDONTWRITEBYTECODE=1`, Python 3.14.3, and were redirected to a file followed by `echo "exit=$?"`.

**The two new witnesses**, `TheTerminalHolds.test_a_campus_NOT_FICTIONAL_is_NAMED_by_the_terminal_and_only_then` and `test_a_LOCK_CONFLICT_holds_the_card_as_CONTENTION_then_it_SEALS`:
- **Red, before the product change** (`exit=1`): `Ran 2 tests in 17.040s` / `FAILED (failures=3)`.
  - `AssertionError: {'resolved': 0, 'returned': 0, 'held': []} != {'resolved': 0, 'returned': 0, 'held': [], 'enclosure': 'not_fictional'}`
  - `AssertionError: Lists differ: [{'ca[53 chars]r': 'seal', 'detail': 'DeadlockDetected: deadlock detected'}] != [{'ca[53 chars]r': 'contention', ...`
  - `AssertionError: Lists differ: [{'ca[53 chars]r': 'seal', 'detail': 'LockNotAvailable: cance[32 chars]ut'}] != [{'ca[53 chars]r': 'contention', ...`
- **Green, after** (`exit=0`): `Ran 2 tests in 17.846s` / `OK`.

**A5 has no committed witness, because you asked for two.** Instead I ran a scratch probe (`scratchpad/4870/probe_a5.py`, on my own container):
- At the prior tip a9294a148: `ValueError: this session's \`app.tenant_id\` is not a readable tenant id (InFailedSqlTransaction): …`
- At the cure: `ValueError: ride_back.terminal (terminal_select): this transaction is aborted; roll it back before asking the enclosure`, and the same text for `terminal_commit`.
- In both versions, `terminal_commit` on a non-autocommit IDLE connection returned `None` with status `INTRANS`, and `pg_locks` showed `[('RowShareLock',)]` on `spine.tenants`.

**σE1 still bites at the new tip.** I re-ran it on an archive of cbf3fcd89 with closable's enclosure replaced by the guard: E1 only, line 230, `Ran 8 tests in 39.068s` / `FAILED (failures=1)`.

### 5. Module results
The working tree's code equalled f2cabc3a3 for every run; the map commit changes no code.

| Module | Result line |
|---|---|
| test_activation_enclosure | `Ran 8 tests in 39.942s` / `OK` (eight `... ok`) |
| test_terminal_organ | `Ran 30 tests in 23.062s` / `OK` (28 + 2) |
| test_tenancy_guard | `Ran 11 tests in 17.678s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 37.842s` / `OK` |
| test_archmap, at f2cabc3a3 | `Ran 13 tests in 5.271s` / `FAILED (failures=1)` (F1 drift: enclosure.py's first docstring line) |
| test_archmap, after regeneration | `Ran 13 tests in 5.178s` / `OK` |
| `tools/archmap.py --check`, at cbf3fcd89 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| test_verification | `Ran 47 tests in 183.004s` / `OK` |
| test_living_loop | `Ran 20 tests in 37.066s` / `OK` |
| test_cascade_wire | `Ran 11 tests in 19.232s` / `OK` |
| compileall (caches sent to scratch) | `compileall_exit=0` |

### 6. Not done, and open items
- **Not done:**
  - no change to the lock order or to the accepted witness;
  - no A4 correction record for the witness prose; that is a record for the hand;
  - no `Landing-Basis:` trailer (4880 A8), which belongs to the landing commit;
  - no push and no landing.
- **The intermediate commits are still red on their own** (4880 A5). f2cabc3a3 has map drift until cbf3fcd89, so the branch should land as one unit.
- **A7 (scope) still stands:** only `ride_back.terminal` asks the enclosure.
- **Not the same oracle:** I used Python 3.14.3, not CI's 3.12, and did not run the full suite.

### 7. Containers and tree
- I used only `spine-intake-test-pg-4870`, and it is removed.
- `docker ps -a` at the end also showed `-4883` and `-4887` running. They belong to other workers and I did not touch them.
- W is clean: `git status --porcelain --ignored` printed nothing.
- I opened no walled path.

### 8. Revert
To undo only this round, keeping the branch:
```
git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870" revert --no-edit cbf3fcd89 f2cabc3a3
```
To drop all of it (nothing was pushed):
```
git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870"
git -C "/Users/deepankerseth/Work/Libration AI Platform" branch -D claude/act0-product-4870
```

Scratch evidence is in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4870/`:
- `cure_red.txt`, `cure_green.txt`, `cure_*.txt`
- `probe_a5.py`, `probe_a5.txt`, `probe_a5_prior.txt`
- `sab2-E1.txt`
- `msg5.txt`, `msg6.txt`
- `ARCHITECTURE_MAP.regen2.md`

