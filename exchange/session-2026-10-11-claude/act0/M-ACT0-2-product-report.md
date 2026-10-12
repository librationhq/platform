## M-ACT0-2 (worker 4870): the ACT-0 product. The accepted witness is GREEN at my tip, and all four plan-§5 sabotages bite

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file:** I did not try to write `exchange/session-2026-10-11-claude/act0/M-ACT0-2-product-report.md`. This harness tells sub-agents not to write report files, and your memory note `libration-subagent-report-files-refused` records the same refusal. Please save this text verbatim.

**Clock:** IST, read from `date`. Start 04:13:59, end 04:31:41.
**Tip I built on:** `150d47a7896677bc4e08c0a3846c74b70bc63bca`, which is one commit on main `a2eed0dfb`.
**Worktree W:** `/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870`, branch `claude/act0-product-4870`.
**Branch tip:** `a9294a148fdc7b1eea98232729044e61fd8b5859`. **Pushed:** nothing, as the brief says.

### Headline
- **Before my change, at 150d47a7, in my own run:** `Ran 5 tests in 34.908s` / `FAILED (failures=6, errors=1)`.
- **After, at a9294a148:** `Ran 8 tests in 35.234s` / `OK`. All of E1–E4, Q01 and P01–P03 pass.
- **The witness file is untouched:** sha `32163f196525d504`, 25999 B.

### 1. Commits (numstat)
| sha | subject | numstat |
|---|---|---|
| `f4ddf868e5a7afd4a553062b5d43e7f0af89e716` | ACT-0: the common campus enclosure, and closable keeps to it | `79 0 packages/spine/enclosure.py` · `14 0 packages/spine/ride_back.py` |
| `c0008258aa57eafc71b256d408311a33b1a6631b` | ACT-0: the terminal asks the enclosure again, under the campus row's lock | `28 12 packages/spine/worker.py` |
| `c845e93113254320875c6fec5f9cbd3b151a9c9e` | ACT-0: regenerate the architecture map | `11 2 ARCHITECTURE_MAP.md` |
| `a9294a148fdc7b1eea98232729044e61fd8b5859` | ACT-0: name the ceiling of the terminal close's lock | `5 0 packages/spine/worker.py` (a comment only) |

- **Cumulative 150d47a7..HEAD:** `11 2 ARCHITECTURE_MAP.md` · `79 0 packages/spine/enclosure.py` · `14 0 packages/spine/ride_back.py` · `33 12 packages/spine/worker.py`.
- **Message format:** each subject begins `ACT-0:`. Each message ends with the unbroken paragraph `Claude-Session: libration-phase-1-784211` followed by `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Commit 1 carries the red and intermediate lines; commit 2 carries the green line.
- **The fourth commit is not on the brief's list.** I added it after commit 2 so that the lock-span ceiling carries a `ponytail:` comment. I did not amend, so history stays append-only. `tools/archmap.py --check` was byte-equal afterwards.

### 2. Touched files at the tip
| File | Lines | Bytes | sha256 (16 hex) |
|---|---|---|---|
| packages/spine/enclosure.py (new) | 79 | 3736 | 4911e9a031a4bfd2 |
| packages/spine/ride_back.py | 931 | 45997 | a7a3f3537c0e0d88 |
| packages/spine/worker.py | 2488 | 143934 | 8237d2fed16eebc7 |
| ARCHITECTURE_MAP.md (generated) | 1627 | 91411 | de105b47ba1f6677 |
| packages/spine/tests/test_activation_enclosure.py (unchanged) | 463 | 25999 | 32163f196525d504 |

### 3. What was built
**`enclosure.py`**
- `CAPABILITIES = {"ride_back.terminal": {"terminal_select": False, "terminal_commit": True}}`. Each purpose maps to whether it holds the campus row `FOR SHARE`.
- `require_enclosure(cur, *, tenant_id, capability, purpose)`:
  1. Calls `tenancy.assert_session_tenant(cur, tenant_id)` first. That is the one guard, not a copy.
  2. Raises `DeclarationError(LookupError)` for an unknown capability or purpose.
  3. For `terminal_commit`, raises `EnclosureRefused("transaction_required")` unless the connection's `transaction_status` is `INTRANS`.
  4. Runs `SELECT synthetic FROM spine.tenants WHERE tenant_id = %s`, adding ` FOR SHARE` for `terminal_commit`. Anything other than `True` raises `EnclosureRefused("not_fictional")`.
  5. Returns `None`. The refusal sentence is `"{capability} ({purpose}): {code}"`, so it carries names only.
- There is one `ponytail:` comment, naming the one capability/one gate ceiling and ACT-1 as the upgrade.

**`ride_back.closable`**
- Calls `require_enclosure(..., purpose="terminal_select")`. On `EnclosureRefused` it returns `{}`.
- The guard's `ValueError` propagates. Its unset, malformed and mismatch messages all contain "tenant", as E4 requires.
- The return shape is unchanged. I added a docstring paragraph and kept the existing sentences.

**`worker._terminal`**
- Each move now runs inside `with conn.transaction():`. `commit_action`'s own transaction becomes a savepoint within it.
- For `close_unverified`, `require_enclosure(cur, tenant_id=…, capability='ride_back.terminal', purpose='terminal_commit')` runs before `commit_action`. Because the lock is already held when `commit_action` is entered, E3's barrier sees the flip blocked by the owner.
- `except EnclosureRefused as exc:` records `{'card_id', 'layer': 'enclosure', 'detail': exc.code}` in `held`. The rollback means no move, no staging, no ask touched and no event.
- The other three moves (seal_proof, reterminalize, reopen_verdict_error) have the same outcome as before: either both levels commit or neither does. `test_terminal_organ` is green over them (see §5).
- The E1 behaviour the brief asked to keep holds. The error set is exactly the handoff literal, the terminal runs, and `closable` returns `{}`, so the card stays ACTIVE with no seal. The witness asserts both legs and they pass: the restore beat closes the card with exactly one `verification.unobtainable` event, and the standalone verifier check also passes.

### 4. Red and green (witness, `SPINE_TEST_WORKER=4870 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_activation_enclosure -v`)
Every run was redirected to a file with `; echo "exit=$?"`. No pipe hid an exit status.

**(a) Red at 150d47a7** (`red.head` = 150d47a7…), `exit=1`:
- `Ran 5 tests in 34.908s` / `FAILED (failures=6, errors=1)`
- E1: `AssertionError: Tuples differ: ('closed_unverified', 'closed_unverified', 'protect_complete') != ('active', 'work_done', 'protect_complete')`
- E2: `AssertionError: Tuples differ: ('closed_unverified', 'closed_unverified', 'protect_complete') != ('active', 'work_done', 'protect_complete')`
- E3: `AssertionError: False is not true : E3: real flip backend never waited on terminal owner`
- E4, all three contexts: `AssertionError: ValueError not raised`
- P class: `ModuleNotFoundError: No module named 'packages.spine.enclosure'` → `packages.spine.tests.test_activation_enclosure.SetupBindingDebt: primitive interface unimplemented`
- Q01: `ok`.

**Intermediate, after commit 1 only:** `Ran 8 tests in 35.251s` / `FAILED (failures=2)`. E2 failed at line 269 and E3 at line 328. Everything else passed.

**(b) Green:**
- At c0008258a: `Ran 8 tests in 34.585s` / `OK`.
- At the tip a9294a148: `Ran 8 tests in 35.234s` / `OK`. Eight `... ok` lines: E1, E2, E3, E4, Q01, P01, P02, P03.

### 5. Law tests and neighbouring modules (all `SPINE_TEST_WORKER=4870`, run from W)
| Module | Commit run at | Result line |
|---|---|---|
| test_tenancy_guard | c845e9311 | `Ran 11 tests in 18.288s` / `OK` (exit 0) |
| test_suite_integrity | c845e9311 | `Ran 6 tests in 35.318s` / `OK` (exit 0) |
| test_archmap, before regenerating | c0008258a | `Ran 13 tests in 5.175s` / `FAILED (failures=1)`, F1: committed bytes are not a fresh regeneration |
| test_archmap, after | c845e9311 | `Ran 13 tests in 5.836s` / `OK` |
| `tools/archmap.py --check` | a9294a148 (after the comment commit) | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| test_console_route_guard (see §7) | c845e9311 | `Ran 9 tests in 0.025s` / `OK` |
| test_verification, whole module | c845e9311 | `Ran 47 tests in 182.556s` / `OK` (exit 0) |
| test_living_loop | a9294a148 | `Ran 20 tests in 58.153s` / `OK` |
| test_cascade_wire | a9294a148 | `Ran 11 tests in 16.278s` / `OK` |
| test_terminal_organ (see §7) | a9294a148 | `Ran 28 tests in 23.206s` / `OK` |
| `PYTHONPYCACHEPREFIX=<scratch>/pycache python3 -m compileall -q packages/spine` | c845e9311 | `compileall_exit=0` (caches redirected so W stays clean) |

- **The map was regenerated, not hand-edited** (`python3 tools/archmap.py > ARCHITECTURE_MAP.md`). The diff adds `enclosure.py`; the header goes from 98 to 99 modules and 495 to 498 public symbols.
- The regeneration also adds `tests/test_activation_enclosure.py`. That file came in with the witness commit 150d47a7 without a regeneration, so I infer test_archmap was already red at 150d47a7. I did not run it there.
- Nothing was weakened or skipped, and no pre-existing test went red.

### 6. Sabotage table (each in its own scratch copy)
Each copy is `git archive` of tip a9294a148 with one edit, asserted to match exactly once. The script is `scratchpad/4870/sabotage.py` and the diffs are `sab-*.diff`. Every row is one run of the witness.

| σ | Edit | Red legs (line) | Result line |
|---|---|---|---|
| **E1** (plan σ4, closable half) | closable's `require_enclosure` replaced by `assert_session_tenant(cur, tenant_id)`: enclosure gone, tenant guard kept | **E1 only** (230, `assertNotIn … closable`) | `Ran 8 tests in 34.298s` / `FAILED (failures=1)` |
| E1-crude | the whole call deleted from closable | E1 (230) and E4 ×3 (375) | `Ran 8 tests in 35.245s` / `FAILED (failures=4)` |
| **E2** as the brief words it | the `terminal_commit` recheck block deleted from worker | E2 (269) **and E3** (328) | `Ran 8 tests in 34.571s` / `FAILED (failures=2)` |
| E2-narrow | the recheck still runs and locks, but `EnclosureRefused` is swallowed | **E2 only** (269) | `Ran 8 tests in 34.751s` / `FAILED (failures=1)` |
| **E3** | ` FOR SHARE` dropped; the read and the transaction rule stay | **E3 only** (328) | `Ran 8 tests in 34.985s` / `FAILED (failures=1)` |
| **E4** | `assert_session_tenant` removed from `require_enclosure` (closable's only assertion, see §8) | **E4 ×3 only** (375) | `Ran 8 tests in 34.346s` / `FAILED (failures=3)` |

Read with the rows:
- The literal E2 sabotage also turns E3 red, because E3's lock lives inside the recheck it deletes. The narrow variant shows E2's assertion has a bite of its own.
- In σE1, E1's card-state assertions stayed green, because the terminal recheck held the card. Only the direct `closable` call at line 230 catches the selection sabotage.

### 7. What the brief asked that I did not do, or did differently, and why
- **`test_route_guard` does not exist** in W (`ls` returned "No such file or directory"). I ran `test_console_route_guard`, the console's route-authorization census and the nearest match. My change touches no route.
- **I ran `test_terminal_organ` beyond the three enumerated modules.** I read it as within the brief's own class, "the modules that already exercise the terminal". My outer transaction wraps all four terminal moves, and that module is the one that covers seal_proof, reterminalize and reopen_verdict_error. If that reading is wrong, the run is extra evidence, not a cure.
- **I did not take the thin wrappers (plan §6.1, item 4).** The diff would not shrink: each `_fictional` body is 4–6 lines and a try/require/except wrapper is the same or longer. Routing them through `require_enclosure` would also need two more declared capabilities (handoff's and the ride-back ask's), beyond the brief's one. All three call sites already assert the session tenant before they call `_fictional`. Both functions, their exception types, and the literal `HandoffRefused: This handoff unit serves the fictional enclosure only.` are unchanged.
- **I left out owner and gate data from `CAPABILITIES`.** Nothing reads it yet. It can land with the inventory unit (the `ponytail:` comment says so).
- **Not touched:** the sheet, the generator, `test_activation_inventory.py`, ACT-1, `api/app.py`, the worker's wires, migrations, the 14 source-contract files, sealed files, and the witness. I ran no oracle, `land.sh`, `session.py`, push or PR.

### 8. Open concerns
1. **E4's sabotage target.** `closable` has no separate assertion: its session-tenant check is the enclosure's rule 1. An explicit second `assert_session_tenant` in closable would be dead code, since no sabotage of it could bite. So σE4 removes the assertion inside `require_enclosure`, which also removes it from the `terminal_commit` path. No leg covers that second path's tenant check on its own; the worker asserts on the same cursor at worker.py:1513 before `closable` anyway.
2. **The witness comment at lines 322–323 is not quite accurate.** It reads "Owner is paused in Python, with no concurrent SQL". In fact the poll at 324 runs `self._q` on `self.conn`, the owner's own connection, inside the owner's open transaction. The verdict is still sound, because `wait_event_type` and `pg_blocking_pids` are read live. That is a finding about the witness's prose, not a fix; the file is untouched.
3. **Lock span (marked `ponytail:`).** The tenant row is held `FOR SHARE` for the whole close, including `_checkpoint_over`'s openssl walk. A flip, another worker's `_mark_beat` UPDATE, or a handoff writer's `FOR UPDATE` on the row (0127:495 and others) waits out one close. **Not established:** whether some cross-process lock order (tenant row, then card row, against a writer that takes the card row before the tenant row) can deadlock. PostgreSQL would abort one side, and the worker would hold that card at layer `seal` until the next beat.
4. **Not established for the production role.** `FOR SHARE` needs UPDATE privilege, which `spine_app` holds per `0116_the_role_that_rls_binds.sql:50`. The tenants policy is a single `USING` clause. Every run of mine used the test superuser, so the NOSUPERUSER path was not exercised.
5. **The `held` list gains a new layer, `enclosure`.** I found no consumer outside tests (`git grep` for `"layer"`).
6. **Not the same oracle.** I used Python 3.14.3; CI uses 3.12. The full suite and CI were not run, so modules outside §5 are not established.

### 9. Containers and tree
- **Container:** I started and removed only `spine-intake-test-pg-4870` on port 10371; each class's cleanup removed it.
- **Final check:** `docker ps -a` showed only `-1019` and `-732`, the same as at start; both exited three weeks ago and are not mine. The final `docker rm -f -v spine-intake-test-pg-4870` returned 0.
- **W:** clean. `git status --porcelain --ignored` printed nothing.
- **Walls:** I opened no walled path, and no search printed a line from one.

### 10. Revert
Nothing was pushed. To drop all of it:
```
git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870"
git -C "/Users/deepankerseth/Work/Libration AI Platform" branch -D claude/act0-product-4870
```
To undo the commits while keeping the branch:
```
git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870" revert --no-edit a9294a148 c845e9311 c0008258a f4ddf868e
```

### Scratch evidence
Everything is in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4870/`:
- **Witness runs:** `red.txt`, `red.head`, `mid1.txt`, `green1.txt`, `green_final.txt`, `green_final.head`
- **Module runs:** `tenancy.txt`, `integrity.txt`, `archmap_before.txt`, `archmap_after.txt`, `route_guard.txt`, `verification.txt` (with `.start` and `.exit`), `living_loop.txt`, `cascade_wire.txt`, `terminal_organ.txt`
- **Sabotage:** `sabotage.py`, `sab-*.diff`, `sab-*.txt`, and the `sab-*/` copies
- **Commit messages:** `msg1.txt`–`msg4.txt`
- **Map:** `ARCHITECTURE_MAP.regen.md`

