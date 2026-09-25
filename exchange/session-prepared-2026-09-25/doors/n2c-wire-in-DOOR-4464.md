# DOOR 4464 · N2c: the wire sealed on the move in; the seams asked before the fence

**Door:** worker 4464 (Claude Opus 5.5), an independent checker. I built none of this, spawned no agents, and wrote only this report. Ruling 89 applies: only a BEHAVIOUR or SECURITY finding blocks. Date: 2026-09-24.

## 0 · Tip pinned

- **Branch:** `claude/n2c-wire-in-4461` @ **`298078c50978ff17093d8d305ef65995a5f15d33`**, checked with `git rev-parse HEAD` in `/Users/deepankerseth/Work/.libration-platform-worktrees/n2c-4461`. It is one commit over `acf9e123` (N2b).
  - `git diff --stat acf9e123 HEAD` gives `4 files changed, 238 insertions(+), 73 deletions(-)`: `send.py | 101`, `test_living_loop.py | 33`, `test_notice_page.py | 3`, `test_send_worker.py | 174`.
- **`origin/main` after `git fetch origin`** (item 6 required the fetch; it was the only network use): `98c1fdd54618d5db9a0437498bcdfc1ad0a7721e`. Neither `e42126ca`, `acf9e123` nor `298078c5` is an ancestor. N2 landed on main as `dc4e613b`.
- **The reviewed worktree was never written.**
  - `git status --porcelain` was empty before and after every run.
  - The `--ignored` listing had 20 entries before and 20 after (`diff` identical).
  - No `.pyc` file is newer than my first script: every run used `PYTHONDONTWRITEBYTECODE=1`.
- **The two instructions conflicted, as they did for door 4457.** The brief says the worktree is read-only ("write nothing there") and also asks for sabotages "in place" restored with `git checkout`. I kept the wall:
  - tests and drives ran read-only in the reviewed worktree;
  - sabotages ran in a detached scratch worktree of the same commit `298078c5` (identical bytes), each restored with `git checkout -- packages/spine/notify/send.py` and followed by an empty `git status --porcelain`.
  - I created and removed both scratch worktrees. `git worktree list | grep -c door4464` gives `0`.
- **Database:** `SPINE_TEST_WORKER=4464` means container `spine-intake-test-pg-4464` on port `5501+4464 = 9965` (`db_util.py:24-27`). Every script asserts both values before it connects.

---

## 1 · Behaviour

### 1a. Each of the four refusal sites claims, moves and seals nothing (measured by drive)

The script is `scratchpad/door4464/door_drive.py` and its log is `logs/door_drive.log`.

`world()` compares, before and after each call:
- **every column** of every notice, outbox item and delivery row in the tenant (`SELECT to_jsonb(x) … WHERE tenant_id = %s`);
- the staged-seal count (`spine.event_staging … WHERE tenant_id = %s`);
- the sealed-chain count (`spine.events … WHERE tenant_id = %s`).

`changed=[]` means all five were equal before and after. Verbatim:

```
[1] before: {'notice': 'approved', 'outbox': ('pending', None, 0), 'rows': []}
[1a run_send bare EMAIL] ValueError: the email seam declares no visible `wire`: … | changed=[] | staged 3->3 events 0->0
[1b run_send bare SMS] ValueError: the sms seam declares no visible `wire`: … | changed=[] | staged 3->3 events 0->0
[1] after: {'notice': 'approved', 'outbox': ('pending', None, 0), 'rows': []} | bytes: [] [] []
[1] declared pair, same item: {'accepted': 4, …} {'notice': 'notice_active', 'outbox': ('executed', 'door-4464', 0), …}
[2] stranded: {'notice': 'dispatching', 'outbox': ('executed', 'door-4464-b', 0), 'rows': [('sms', 'gateway_accepted'), ('sms', 'queued')]}
[2a resume_send bare SMS] ValueError: … | changed=[] | staged 18->18 events 0->0
[2b resume_send bare EMAIL] ValueError: … | changed=[] | staged 18->18 events 0->0
[2c resume_send bare SMS, NO SUCH notice] ValueError: the sms seam declares no visible `wire` … | changed=[] | staged 18->18 events 0->0
[3a release_deferred bare SMS] ValueError: … | changed=[] | staged 18->18 events 0->0
[3b release_deferred bare EMAIL] ValueError: … | changed=[] | staged 18->18 events 0->0
[3] control release_deferred declared, freeze on: [{'notice_id': '295ac89b-…', 'epoch_refused': 'the tenant send FREEZE is live: …'}]
[3] control changed: ['deliveries', 'staged'] | new staged literals: [('delivery.release_refused', 1)]
[4a _drive_queued direct, bare SMS] ValueError: … | changed=[] | staged 19->19 events 0->0
[4b _drive_queued direct, declared SMS + bare EMAIL] ValueError: … | changed=[] | staged 19->19 events 0->0
[4] thawed, declared resume: {'accepted': 1, …} {'notice': 'notice_active', …}
```

- **`run_send`** (`send.py:539`, before `claim_for_send` at `:540`): the item stays `pending`, unclaimed, with `attempt_count` 0. The notice stays `approved`, no row is minted and nothing is staged. The same item then goes through the fence with the declared pair.
- **`resume_send`** (`send.py:1065`, the first statement): [2c] refuses by the seam's name for a notice that does not exist, so the check runs before the state read.
- **`release_deferred`** (`send.py:1143`, before the scan).
  - The control shows the check is load-bearing. In the same world, still frozen, a *declared* seam writes the refusal onto the row and seals `delivery.release_refused`.
  - With a bare seam it does neither.
- **The `_drive_queued` belt** (`send.py:868`), asked directly: nothing is moved or sealed, and no bytes leave.

### 1b. The belt is still reachable, but only two ways

1. **A direct call.** The tests import the private function (`test_send_worker.py:56`).
2. **A seam whose `wire` changes between two reads.** A seam whose `wire` property answers `"fake"` and then `""` passes the door and is refused at the belt. That is *after* the fence, which is N2b's old position:
   ```
   [4c] run_send with a flipping wire: ValueError the sms seam declares no visible `wire`: … | wire reads=2 | changed=['notices', 'outbox', 'deliveries', 'staged'] | bytes=[]
   [4c] after: {'notice': 'dispatching', 'outbox': ('executed', 'door-4464-f', 0), 'rows': [('sms', 'queued')]} | new staged on card3: [('impact.assessed', 1), ('notice.approved', 1), ('notice.dispatched', 1), ('notice.drafted', 1)]
   ```
   The new seal is `notice.dispatched`; the other three are the fixture's own. No delivery moves.

No production caller reaches the belt with a stable seam. The three doors are the only non-test callers of `_drive_queued` (`send.py:725`, `:1085`, `:1181`; `grep` over `packages/ verifier/ tools/ evals/ scripts/`), and each passes the same dict it has just checked.

**The belt has no witness** (sabotage S6 stays green, §3). See advisory A1.

### 1c. The predicate refuses every blank or non-string `wire` the same way

Measured with no database (`[P]` in the log), for the **sms** seam with a `None` email seam:

| sms `wire` | result |
|---|---|
| attribute missing, `None`, `''`, `'   '`, `'​'` (ZWSP), `'﻿'` (BOM), `' '` (NBSP), `'\t\n'`, `b'fake'`, `1`, `['fake']` | **REFUSED**, same sentence, `leak=False` |
| `'fake'`, `' fake '` | passes |
| both seams bare | `the email/sms seam declares no visible \`wire\`: …; refusing before this pass claims, moves or seals anything` |

- The predicate is `isinstance(w, str) and has_visible_character(w)` (`send.py:505-506`).
- A `None` seam is skipped (`:504`), so its rows are counted `unroutable`, as before.
- The leak probe was a seam carrying a `secret = "TOKEN-XYZ-4464"` attribute and a custom `__repr__`. Neither appears, because the sentence carries only the sorted channel names.

### 1d. The move in carries exactly the move out's keys, and the fold and both verifiers accept it

**The code.**
- `said = {"wire": wires[channel], "channel": channel}` (`send.py:1004`) is now passed to the `queued → sending` move (`:1005-1007`) and, unchanged, to the three moves out (`:1017-1033`).
- `_move` seals the two keys when `wire` is truthy (`:243-246`).

**The export** ([A] in the log). I minted it through the story's fold → `checkpoint_card` → `export_card` path, signed by a throwaway local test TSA:
```
[A] run_send: {'accepted': 4, 'failed': 1, 'ambiguous': 1, 'unroutable': 0, 'withheld': 0, 'suppressed': 0, 'deferred': 0, 'withdrawn': 0}
[A] fold={'sealed': 41, 'quarantined': 0} quarantined_total=0 events=41
[A] proof/verify.py verify_export (head pinned): VerifyResult(ok=True, failed_layer=None, detail='4 anchored card(s); all 41 events covered and verified (head pinned and reached)')
[A] verifier/verify_libration_export.py --head rc=0 stdout='GREEN: 4 anchored card(s); all 41 events covered and verified against your CA bundle(s) (head pinned and reached)' stderr=''
[A] moves into sending: 12 | out of sending: 12 | lacking/false wire or channel: []
[A] key sets INTO sending: [('channel', 'delivery_id', 'detail', 'from', 'to', 'wire')]
[A] key sets OUT of sending: [('channel', 'delivery_id', 'detail', 'from', 'to', 'wire')]
[A] actors: [('system_job', 'notify.send')] | any payload with _actor: False
[A] every delivery's move-in and move-out say the SAME wire+channel: True 12
```

**The fold's rule** quarantines only two things:
- a human-act literal without its human (`fold.py:397-412`);
- an `_actor` that is not exactly `{type, ref}` (`:428-430`).

Every other payload key rides into the sealed payload (`:431-432`). `delivery.state_changed` is not in `HUMAN_ACT_LITERALS` (`fold.py:82-…`), and `_seal` stamps `_actor` itself (`send.py:151-156`). No production code parses this literal's payload keys: `grep` finds only `send.py` and the `statespec/model.py:667` literal list.

`test_full_loop_rehearsal` gave `Ran 1 test in 16.392s` / `OK` (§3). Its `verify_export` step runs over these widened moves.

### 1e. The sweep's move out: honest, and no `wire` is owed on it (advisory)

Bundle [B] is a worker death mid-call, then the row aged and swept. The swept delivery's two seals, verbatim:
```
[B] swept delivery's seal (seq 46): {"channel": "sms", "detail": null, "from": "queued", "to": "sending", "wire": "fake"}
[B] swept delivery's seal (seq 47): {"detail": "stuck in sending > 300s", "from": "sending", "to": "outcome_ambiguous"}
[B] proof/verify.py verify_export (head pinned): VerifyResult(ok=True, … '5 anchored card(s); all 47 events covered and verified (head pinned and reached)')
[B] verifier/verify_libration_export.py --head rc=0 stdout='GREEN: 5 anchored card(s); all 47 events covered …' stderr=''
```

- **The export always carries the move in.** It is the full genesis-rooted chain (`export.py:60-62`, `:81-85`, `ORDER BY seq`), and the move in has the lower seq, so every bundle that holds the sweep also holds the same delivery's move in.
- **What an auditor reads,** joining the two by `delivery_id`: this delivery was handed to the **fake SMS wire**, and 300 s later the sweeper, which holds no seam, inferred that its outcome is unknown.
- **That is honest, and it is the same join the DLR moves already need.** Putting a `wire` on the sweep would be the sweeper restating what it never saw. N2b's gap (door 4457 A1) is closed.

### 1f. The old witness name is gone

- `grep -rn "refused_before_ANY_row_moves"` over the whole tree returns nothing. It excluded `sheets/`, `.git/`, `founder-lane/`, `sealed-lane/`, `*DOSSIER*`, `ANSWERS*` and `.env*`.
- The only match for `NO_WIRE_is_refused` is the new name, at `test_send_worker.py:893`.
- The old refusal sentence (``declares no `wire` `` and "refusing before any row moves") is referenced nowhere.

### 1g. The in-place rewrites are proportionate, and no record file was touched

- `git diff --name-only acf9e123 HEAD` gives only `packages/spine/notify/send.py`, `packages/spine/tests/test_living_loop.py`, `packages/spine/tests/test_notice_page.py` and `packages/spine/tests/test_send_worker.py`. Nothing under `exchange/` or `evidence/`, and no root `*.md`.
- **The rewrites.** N2b's sentences in the `_move` docstring (`send.py:164-177`), the `_drive_queued` docstring (`:857-867`), the witness docstring and the living-loop comment were rewritten in place.
- **Why in place is right.** A docstring states what the code does now, and door 4457's A5 was exactly that the old sentence overstated. Law 6's append-only rule binds records, not these.
- The repo's `~~strike~~ — AMENDED <date>` idiom (for example `send.py:1090-1103`) is used where *reasoning* was reversed. These are corrections of a description of current behaviour, so it does not apply.

## 2 · Security and privacy: no finding

- **No real adapter, credential, network or address.**
  - The one added import is `from packages.spine.reasons import has_visible_character` (internal).
  - Scanning the added lines for `@`, `+1…`, `555` and `http(s)://` finds nothing. The words `requests`, `socket`, `boto`, `token`, `secret`, `password` and `environ` do not appear. (My scan also matched "passes" and "refuses" on `ses\b`; those are false hits.)
  - The new tests reuse the pre-existing fixture's `+1555010{i:02d}` endpoints (555-01xx). My own drives added only `d1-x1-0N@example.edu` / `d1-x4-0N@example.edu`.
- **The refusal names only the channel(s).** See §1c, `leak=False`.
- **`wire` never enters `_actor`.** In [A], `actors: [('system_job', 'notify.send')] | any payload with _actor: False`.
- **Each SQL statement the maker wrote carries `tenant_id = %s`.** In `test_send_worker.py`:
  1. `:349-353` event_staging (`tenant_id = %s AND card_id = %s`), in `test_a_TRANSPORT_DEATH`
  2. `:918-920` outbox, before
  3. `:922-923` event_staging count, before
  4. `:950-952` outbox, after
  5. `:956-958` delivery_projections count
  6. `:961-962` event_staging count, after
  7. `:1005-1006` `world()` notices
  8. `:1007-1008` `world()` outbox
  9. `:1009-1011` `world()` delivery_projections
  10. `:1012-1013` `world()` event_staging

  `send.py` adds no SQL.
- **Two pre-existing statements the new tests lean on lack the tenant leg.** They are not the maker's (advisory A7): the `_deliveries` helper (`:213-218`, called at `:993`), and the aging `UPDATE` (`:340-342`).
- **`test_tenancy_guard`:** `Ran 11 tests in 16.449s` / `OK`.
- **My scripts:** every statement carries `tenant_id = %s`, or the column on INSERT.

## 3 · Tests (worktree root, `SPINE_TEST_WORKER=4464`, one module per process)

**The thirteen mandated modules, on `298078c5`**, verbatim `Ran` lines from `logs/tip/_summary.txt`:
```
test_tenancy_guard        rc=0 | Ran 11 tests in 16.449s | OK
test_suite_integrity      rc=0 | Ran 6 tests in 24.437s  | OK
test_send_worker          rc=0 | Ran 20 tests in 17.142s | OK
test_send_deferral        rc=0 | Ran 9 tests in 16.526s  | OK
test_confession           rc=0 | Ran 53 tests in 21.847s | OK
test_notice_page          rc=0 | Ran 18 tests in 19.635s | OK
test_cascade_wire         rc=0 | Ran 12 tests in 16.552s | OK
test_epoch_hold           rc=0 | Ran 10 tests in 47.016s | OK
test_stop_during_hold     rc=0 | Ran 7 tests in 16.233s  | OK
test_revoked_during_hold  rc=0 | Ran 7 tests in 15.668s  | OK
test_full_loop_rehearsal  rc=0 | Ran 1 test in 16.392s   | OK
test_third_party_verifier rc=0 | Ran 10 tests in 16.316s | OK
test_living_loop          rc=0 | Ran 18 tests in 25.197s | OK
```

**Adjacent modules, not mandated, on the tip.** These are every other module that drives the send doors or reads these seals:
```
test_channel_suppressions rc=0 | Ran 13 tests in 47.236s | OK
test_consent_carveout     rc=0 | Ran 2 tests in 15.846s  | OK
test_policy_floors        rc=0 | Ran 5 tests in 16.358s  | OK
test_q34_q35              rc=0 | Ran 3 tests in 16.471s  | OK
test_cascade_cancel       rc=0 | Ran 20 tests in 17.643s | OK      (reads delivery.state_changed payloads)
test_console_freeze       rc=0 | Ran 15 tests in 17.196s | OK      (calls _move queued → sending directly)
test_lifecycle            rc=0 | Ran 17 tests in 16.929s | OK
```
Worktree status was `[]` before and after, and the ignored listing was identical.

**Sabotages**, in the scratch worktree of `298078c5`, from `logs/sab/_sabotage_summary.txt`. Each was restored and followed by `post-status []`.

| # | sabotage (one edit to `send.py`) | module | verbatim result |
|---|---|---|---|
| S1 (mandated) | drop `**said` on the move into `sending` (`:1005-1007`) | `test_send_worker` | `Ran 20 tests in 16.650s` / `FAILED (failures=1)` — `FAIL: test_a_TRANSPORT_DEATH_is_outcome_ambiguous` / `AssertionError: Items in the first set but not the second:` |
| | | `test_living_loop` | `Ran 18 tests in 25.215s` / `FAILED (failures=1)` — `FAIL: test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` / `AssertionError: Items in the first set but not the second:` |
| S2 (mandated) | remove `run_send`'s head call (`:539`) | `test_send_worker` | `Ran 20 tests in 16.328s` / `FAILED (failures=1, errors=1)` — `FAIL: test_a_seam_that_declares_NO_WIRE_is_refused_BEFORE_THE_FENCE` / `AssertionError: 'dispatching' != 'approved'`; `ERROR: test_a_BLANK_wire_is_NO_wire_refused_by_name` / `EpochStale: notice '…' is 'dispatching' with approval …` |
| S3 | remove `resume_send`'s head call (`:1065`) | `test_send_worker` | `Ran 20 tests in 16.483s` / `FAILED (errors=1)` — `ERROR: test_RESUME_and_RELEASE_ask_the_seams_FIRST_too` / `EpochStale: the tenant send FREEZE is live: a held send does not outlive the kill switch` |
| S4 | remove `release_deferred`'s head call (`:1143`) | `test_send_worker` | `Ran 20 tests in 17.067s` / `FAILED (failures=1)` — `FAIL: test_RESUME_and_RELEASE_ask_the_seams_FIRST_too` / `AssertionError: ValueError not raised : release_deferred` |
| S5 | predicate back to truthiness (`isinstance(w, str) and w`) | `test_send_worker` | `Ran 20 tests in 17.305s` / `FAILED (failures=1)` — `FAIL: test_a_BLANK_wire_is_NO_wire_refused_by_name` / `AssertionError: ValueError not raised : '   '` |
| S6 | remove the belt (`:868` → an unchecked dict) | `test_send_worker` | **`Ran 20 tests in 16.775s` / `OK`**: the belt is unwitnessed (A1) |

**Container.** `docker ps -a --filter name=spine-intake-test-pg-4464` was checked twice:
- After the drives, it listed `spine-intake-test-pg-4464 Up 40 seconds`. I removed it with `docker rm -f -v spine-intake-test-pg-4464` (rc 0).
- The adjacent run recreated it (`Up 36 seconds`). I removed it again (rc 0).

The listing is now empty (`… | wc -l` gives `0`). I touched no other container.

## 4 · The worker consequence

**The code path.**
- `main()` hands `run_forever` no seam (`worker.py:1721-1734`: `worker: wires unconfigured — sms (no provider), email (no provider)`).
- The dispatch organ is gated on the SMS seam alone (`:1196-1199`). `organ()` returns `{"unconfigured": …}` when `seam is None` and never calls `fn` (`:1175-1177`).
- **So under `main()`, `release_deferred` is never called at all**, with or without a seam.

Measured (`door_worker.py`, fresh database):
```
[W0 no seam (main()'s shape)] errors.dispatch = None | 'dispatch' in beat: True -> {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}
[W1 bare SMS, nothing pending, nothing due] errors.dispatch = "ValueError: the sms seam declares no visible `wire`: …" | 'dispatch' in beat: False
[W2.1 bare SMS, one item pending] item: (('pending', None, 0), 'approved', 0) | staged literals changed: False | bytes: []
[W2.2 bare SMS, one item pending] item: (('pending', None, 0), 'approved', 0) | staged literals changed: False | bytes: []
[W3] declared SMS: errors.dispatch = None | dispatched = [{'accepted': 1, …}] ; item: (('executed', 'spine.worker:32934', 0), 'notice_active', 1)
[W4 declared SMS + bare EMAIL] errors.dispatch = "ValueError: the email seam declares no visible `wire`: …" ; item: (('pending', None, 0), 'approved', 0)
[W5 no SMS seam + bare EMAIL] 'dispatch' in beat: True -> {'unconfigured': …}
```

**The maker's claim holds.** A beat handed a bare seam errors every beat, even with nothing due: `release_deferred`'s head refusal escapes `_dispatch` (`:802-803`, uncaught) and lands in `errors["dispatch"]` via `organ()` (`:1180-1181`). The item stays `pending` and is retried each beat.

**It is strictly better than N2b.**
- Under N2b the same beat claimed the item, moved the notice to `dispatching` and left it there even after recovery (door 4457 [D]).
- Now nothing moves, and the first declared beat drives the item to `notice_active` ([W3]).
- The error is logged on every beat (`_log_beat`, `:1597-1608`).

**It can arise only from a code defect in a seam class,** so it is advisory. A future `main()` would have to hand `beat` a seam object whose class declares no visible `wire`. The Protocols declare `wire: str` with no default (`sms.py:44`, `email.py:52`). No configured campus can reach it today: there is no seam to configure.

**Measured beyond the maker's claim (A3):** `_dispatch` arms before it refuses (`door_arm.py`):
```
[arm] before: outbox rows = 0 | notice: approved
[arm] bare beat: errors.dispatch = ValueError: the sms seam declares no visible `wire`: … | 'dispatch' in beat: False
[arm] after: outbox rows = [('pending', 1)] | notice: approved
[arm] declared beat: armed = 0 | dispatched = [1] | notice: notice_active
```
The `_arm_approved` INSERT (`worker.py:777`) is lawful and idempotent. But on a bare-seam beat its count is dropped with the rest of `_dispatch`'s return, so that write is never reported by any beat.

## 5 · Outside the unit

**`notify/sms.py:37-43` is stale** (confirmed). It says the wire is "sealed on every answer out of `sending`" and that "a seam without it is refused before any row moves (`send._drive_queued`)". After N2c:
- it is sealed on the move **into** `sending` too (`send.py:1005-1007`);
- it is refused by `send._declared_wires` (`send.py:486-514`) at the three doors, before the fence (`:539`, `:1065`, `:1143`), with `_drive_queued` as the belt (`:868`);
- the test is now "visible" (`reasons.has_visible_character`), not merely non-empty.

**`notify/email.py:49-51` is not itself false.** It defers to "`sms.py`'s rule", so it inherits the staleness by pointer.

**The cure, for the unit that wires the first real adapter.** Rewrite the `SmsAdapter.wire` comment to say:
- the wire is sealed on every move the drive makes into and out of `sending` (N2b, N2c), so the export says which wire took each send and which answered it;
- it is `"fake"` on a fake and the provider's own name (`"twilio"`) on the real adapter, declared as a class constant, never defaulted, never read from configuration, and visible by `reasons.has_visible_character`;
- a seam without one is refused by `send._declared_wires` at `run_send`, `resume_send` and `release_deferred` before the fence claims anything, with `_drive_queued` asking again as the belt;
- a default on the Protocol would be inherited by any fake that subclassed it, sealing a provider's name over a fake's accept.

Point `EmailAdapter.wire`'s comment at the same rule, naming `"ses"`. The real adapter's own test should pin its `wire` and assert that `_declared_wires` accepts it. The same unit should decide A3 (ask the seams at the head of `_dispatch`).

**`REHEARSAL.md` also moved under N2c** (A4; measured with `door_rehearsal.py` / `door_rehearsal2.py`):
```
[frozen, wire = 'fake' added] REFUSED: the tenant send FREEZE is live (§5.6.3's kill switch): no wire proceeds while it holds
[frozen, as written] UNCAUGHT by the block's `except EpochStale` -> ValueError: the sms seam declares no visible `wire`: …
[frozen, as written] BYTES WENT TO: 0 endpoint(s) | outbox/notice: ('pending', 'approved')
[lifted, as written] UNCAUGHT … -> ValueError: … | outbox/notice: ('pending', 'approved')
[lifted, wire = 'fake' added] BYTES WENT TO: 2 endpoint(s) | outbox/notice: ('executed', 'notice_active')
```

## 6 · Landing

The scratch worktree is `origin/main` @ `98c1fdd5`, which I created and then removed.
- `git cherry-pick --no-commit acf9e123` gave `Auto-merging packages/spine/tests/test_lifecycle.py` and `cp1 rc=0`.
- `git cherry-pick --no-commit 298078c5` gave `cp2 rc=0`.
- **No conflict:** `git diff --name-only --diff-filter=U` is empty. `git diff --cached --stat` gives `18 files changed, 349 insertions(+), 18 deletions(-)`.
- **17 of the 18 files are byte-identical to the tip:** `git diff --cached --stat 298078c5 -- <17 files>` is empty.
- `test_lifecycle.py` differs from the tip only by main's own D-6 lines, and N2b's `wire = "fake"` landed on main's single `class Adapter` (`@@ -66,6 +66,8 @@ ROUTED = …`). Main's `test_lifecycle.py` defines no other seam, and `test_console_dispatch.py` (also changed on main) drives no seam.

**On the combined bytes** (`logs/land/_summary.txt`):
```
test_send_worker   rc=0 | Ran 20 tests in 16.798s | OK
test_living_loop   rc=0 | Ran 18 tests in 25.998s | OK
test_lifecycle     rc=0 | Ran 21 tests in 17.318s | OK      (main changed it since the base; it calls release_deferred)
test_worker_seams  rc=0 | Ran 4 tests in 16.408s  | OK      (N1, landed on main as fe303489)
```

## 7 · Claims against evidence

| maker claim | verdict | evidence |
|---|---|---|
| the `queued → sending` move carries the same `wire`/`channel` as the three moves out | **Held** | §1d: identical key sets and values, 12 of 12. S1 red in both modules |
| one helper `_declared_wires` holds the refusal: `isinstance(w, str) and has_visible_character(w)` | **Held** | `send.py:486-514`; §1c |
| asked first in `run_send` (before `claim_for_send`), at the head of `resume_send` (before the state read), in `release_deferred` before the scan | **Held** | `:539`, `:1065`, `:1143`; [1a/1b], [2a-2c], [3a/3b] `changed=[]`; S2, S3, S4 red |
| still in `_drive_queued` as the belt | **Held as code; unwitnessed** | [4a/4b]; reachable through a door only by a seam whose `wire` changes between reads ([4c]); S6 green (A1) |
| the refusal reads "declares no visible `wire` … refusing before this pass claims, moves or seals anything" | **Held**, and **true at the three doors** | [P] verbatim; §1a. It overstates only at the belt when reached through a door by a flipping seam (A2) |
| `mark_ambiguous`'s docstring gains one sentence: the sweep carries nothing, the disclosure is on the move in | **Held**, and the sentence is **true** | `send.py:1612-1614`; [B] seq 46/47 |
| renamed witness extended: notice stays `approved`, outbox row unchanged, no delivery row, `event_staging` count unchanged | **Held** | `test_send_worker.py:893-968`; S2 red on `'dispatching' != 'approved'` |
| `test_RESUME_and_RELEASE_ask_the_seams_FIRST_too` | **Held** | S3 → `EpochStale`; S4 → `ValueError not raised : release_deferred` |
| `test_a_BLANK_wire_is_NO_wire_refused_by_name` covers `"   "` and a ZWSP | **Held** | S5 red on `'   '`; ZWSP measured in [P] |
| `test_a_TRANSPORT_DEATH` checks the swept row's seals (move in `fake`/`sms`, sweep carries neither) | **Held** | `:345-359`; S1 red there; my [B] |
| living-loop witness holds every move into and out of `sending` to `(channel, from, to, wire="fake")` | **Held**; strictly stronger than N2b's | `test_living_loop.py:1127-1140`; S1 red |
| `test_notice_page` seal-shape comment | **Held** | `+2/−1`, comment only |
| thirteen modules OK | **Held** | §3, 13 of 13 OK |
| three mandated sabotages plus three extra, each red | **Consistent with my run; the list itself was not seen** | The maker's six are not named in the brief. My five targeted sabotages (S1-S5) are red, and a belt sabotage (S6) is **green**, so if any of the maker's six removed the belt, that one could not have been red |
| in-place rewrites of N2b's docstring sentences, not strike-through | **Held**, and proportionate | §1g |
| answers door 4457 A1, A2, A4, A5 | **Held** | A1 §1d/§1e; A2 §1a and §4; A4 §1c; A5: the new sentence is exact at the doors |
| (outside) `sms.py:37-41` comment now stale | **Held** | §5 |
| (outside) a bare-seam worker beat errors every beat, the item stays `pending` and is retried | **Held** | §4 [W1], [W2.1], [W2.2]. Also: it arms before refusing, unreported (A3) |

## BLOCKING findings

**None.**
- The four refusal sites move, claim and seal nothing: a full-row comparison of every notice, outbox item and delivery row in the tenant, plus both seal counts, is equal before and after.
- Every move the drive makes into or out of `sending` carries the wire and channel. The fold quarantines nothing, and both verifiers are GREEN over bundles that carry the widened move in and a swept row.
- No provider, credential, network path or person-data was added, and every tenant leg the maker wrote is present.
- The unit lands on `origin/main` with no conflict and green tests.

## Advisory (non-blocking under ruling 89)

- **A1 · The belt has no witness.** S6, which deletes it, leaves `test_send_worker` `OK`. Only a direct call can witness it, since every door asks first with the same dict. The cure, if wanted, is one leg in `test_send_worker`: `_drive_queued(…, adapters={"sms": Undeclared()})` on a `dispatching` notice raises `ValueError` and leaves the world unchanged (my [4a] shape).
- **A2 · The belt's sentence overstates when reached through a door.** A seam whose `wire` changes between reads passes the door and is refused at the belt *after* the fence. The fence has claimed the item, the notice is `dispatching`, `notice.dispatched` is sealed and the row is minted ([4c]), yet the sentence says "before this pass claims, moves or seals anything". Only a pathological seam gets there. If wanted, thread the door's `wires` dict into `_drive_queued` so the seam is read once per pass.
- **A3 · A bare-seam beat arms, then drops the count.** `_dispatch` arms approved notices (`worker.py:777`) before `release_deferred` refuses, and the beat's output then carries only `errors.dispatch`. The INSERT is lawful and idempotent, but no beat ever reports it ([arm]: `outbox rows = [('pending', 1)]`, then `armed = 0` on the next beat).
  - The cure, for the first real adapter's unit, is to put `send._declared_wires({"sms": adapter, "email": email_adapter})` as `_dispatch`'s first line. Then a bare seam arms nothing and the beat says one thing.
  - It is only reachable through a seam-class defect, since `main()` passes no seam (§4).
- **A4 · `REHEARSAL.md` §8 moved under N2c.**
  - As written, with `class Wire:` at `:532` and no `wire`, the frozen leg now raises an **uncaught `ValueError` before the fence**. The documented output (`:549-552`) is the freeze's `EpochStale`. Under N2b it still printed the freeze refusal (door 4457 [C]).
  - The good news: every block is now idempotent. The item stays `pending` and the notice `approved`, so door 4457's A3 `resume_send` recovery is no longer needed.
  - The dated note before each of the three blocks (`:305`, `:356`, `:527`) now only has to say "add `wire = "fake"` to `class Wire`". With that one line, the frozen leg prints exactly the documented refusal and the lifted leg sends (measured).
  - The file is crucible-bound (`BOOK_0_MANIFEST.md`), so expect stamp drift.
- **A5 · The stale comment.** `sms.py:37-43` (and `email.py:49-51` by pointer); the cure paragraph is in §5.
- **A6 · The shared predicate's ceiling.** `has_visible_character` counts U+3164 (HANGUL FILLER), U+115F and U+2800 (BRAILLE PATTERN BLANK) as visible (measured `True`), so a seam class could declare a blank-looking wire. The predicate is pre-existing and shared with the fold's human-ref check, and only a seam class sets `wire`. The first real adapter should declare an ASCII provider name as a class constant, and its test should pin it.
- **A7 · Two pre-existing SQL statements without a tenant leg.** `_deliveries` (`test_send_worker.py:213-218`) is reused by the new RESUME witness, and the aging `UPDATE` is at `:340-342`. Neither is the maker's, and both are scoped by a UUID in a one-tenant fixture. Trivia.
- **A8 · Refusal order under a live freeze.** A bare seam on a frozen tenant now gets the seam refusal, not the freeze's. Both refuse and nothing moves; noted only because of A4.

## Could not verify

- **The maker's report and logs were not given to me**, so the identity of the maker's "three extra" sabotages is unknown. Every maker claim above was re-measured, not read.
- **I did not run the full oracle** (walled). I ran:
  - 13 modules on the tip, plus the adjacent modules listed in §3;
  - 4 modules on the combined bytes.
- **Sabotages ran in a scratch worktree of the same commit**, not in the reviewed worktree, to keep the read-only wall. The bytes were identical (`git diff --stat 298078c5 HEAD` was empty there).

## Scratch artefacts (outside the repository; fictional data only)

`/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/door4464/`:
- **scripts:** `door_drive.py`, `door_worker.py`, `door_arm.py`, `door_rehearsal.py`, `door_rehearsal2.py`, `sabotage.py`, `run_mods.sh`, `run_sabotage.sh`;
- **logs:** `logs/{tip,adjacent,sab,land}/`, plus `logs/door_*.log`;
- **exports:** `export-out/export-A.json` and `export-out/export-B.json`, signed by a throwaway local test TSA.

Both scratch worktrees are removed, and no container named for 4464 remains.

SAFE
