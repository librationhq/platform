*Saved verbatim by the orchestrating hand from worker 5058's round-2 SubagentHandback message (DOOR-AC2-a round 2, the ordinary door over maker 5005's round-3 delta 34374d566..64f38b349; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:42 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5058, round 2: the ordinary door over AC-2 round 3 (`34374d566..64f38b349`, seven commits). Worker 5058, report only; I wrote nothing in W or H. Times are IST, read from `date`.

**Verdict: SAFE.** Round 3 changes no product logic, and every witness the maker added turns red when its sabotage is applied, as claimed. A5 stays unbuilt, correctly: there is no lawful way to land the red fork cells inside a green gate without the founder.

**State, measured twice**
- **Start (01:24:50):** W HEAD `64f38b349f3947a15c7d44f5daf38d98b7f34d66`, branch `claude/ac2-matrix-5005`, porcelain 0. `/private/tmp/claude-501/5058/` empty: I had deleted the round-1 export at 21:14:41, as that brief said. 0 containers named 5058.
- **Close (01:39:50):** W HEAD the same, porcelain 0, the fresh export and my pristine copies deleted, 0 containers named 5058.

**What round 3 touched**
- `git diff --numstat 34374d566..64f38b349` shows four files:

| file | added | removed |
|---|---|---|
| exchange/CHECKER_CHANGES.md | 16 | 0 |
| packages/spine/notify/dispatch.py | 14 | 0 |
| test_ac2_three_lock_matrix.py | 143 | 14 |
| test_notify_compose.py | 3 | 0 |

- The whole unit is 8 files, +1466/−51.
- The only commit touching `packages/spine/notify/` is f85058473, the docstring correction (+14/−0). So the four cures are byte-unchanged from the round I drove before.
- Walled-path grep → 0. `tools/stranger_sources.json` diff → 0 bytes.
- The fresh export of `64f38b349` (walled pathspecs excluded, the tar listing showed 0 walled entries) was cmp-equal to W on all eight unit files. After every sabotage below I restored the file, and `cmp` against W gave exit 0 each time.

**1. Round-1 A2: the recipient digest inside the seal**
- **Red re-driven.** I removed the digest field from `artifact_hash` (compose.py:371).
  - `test_e_the_DIGEST_rides_INSIDE_the_seal` → `Ran 1 test in 24.559s` / `FAILED (failures=2)`. Both channels say "the outsider nobody signed for was reached". The fictional endpoints are elided here.
  - `TheSignedContent.test_EVERY_content_field_moves_the_hash` → `FAILED (failures=1)`, subtest `field='recipient_digest'`.
- **Green re-driven.** Restored: `test_e` → `Ran 1 test in 31.918s` / `OK`. test_notify_compose was green in the full-module run in item 7.
- **The ceiling is stated truly.**
  - `artifact_hash` is built on `commit_fields`, which is `hashlib.blake2b(digest_size=32)` with no key.
  - `approvals.snapshot_digest` is read only in token.py (`issue_token` / `load_token`), which no production code calls. send.py and dispatch.py never read it.
  - So an owner who rewrites the snapshot, the artifact and `rendering_hash` together is not caught by anything in the code. The docstring says exactly that, and names the triggers and database privileges as the real defence.
- **The witness is what round-1 A2 asked for.** The sabotage that survived five modules then now turns two tests red.

**2. Round-1 A3: the two `current_epoch` witnesses** (`test_f` and `test_g`, run together)
- **Sabotage (a)**, `if any_revoked:` at dispatch.py:384 → `Ran 2 tests in 27.248s` / `FAILED (errors=1)`. `test_f` errors with EpochStale "…has been REVOKED…"; `test_g` stays green.
- **Sabotage (b)**, `kind = 'case'` dropped from the live-token check (dispatch.py:380) → `Ran 2 tests in 48.918s` / `FAILED (failures=1)`. `test_g` fails with "EpochStale not raised : a live POLICY token kept a revoked CASE approval sendable"; `test_f` stays green.
- So each witness bites only its own sabotage, as the maker says.
- **Sabotage (c), my own addition:** `kind = 'case'` dropped from the *revoked* check (dispatch.py:377) → `Ran 2 tests in 32.081s` / `OK`. Nothing catches it (see A1 below).

**3. Round-1 A1: the docstring correction (dispatch.py)**
- It is +14/−0. It opens "**CORRECTED AGAIN 2026-10-12 (door 5058's A1), pointing back to the paragraph above:**", and nothing above it was rewritten.
- The race-leg claim is now stated exactly as measured:
  - "the leg as those trials define it (claim → this UPDATE) is measured and met";
  - the window after the UPDATE and before `adapter.send` "is still NOT to be reported as met: no trial lands an invalidation there".
- The paragraph's by-reading sentence matches my own reading:
  - the dispatch transaction's `UPDATE … WHERE state = 'approved'` (send.py:679–689) catches a withdrawal or un-approval;
  - `_move` adds the freeze checks on each row's move to `sending` (send.py:206–214);
  - `_drive_queued` re-reads neither the approval tokens nor the notice expiry.

**4. Round-1 A4: one definition of "clean", and the printed outbox states**
- The module run in item 7 printed these states for the worker cells:

| worker cell (both channels) | verdict | outbox |
|---|---|---|
| render hash changed | REFUSED | executed |
| recipient set changed | REFUSED | executed |
| identity swapped | REFUSED | executed |
| approval absent | REFUSED | pending |
| wrong tenant (the second campus's item) | REFUSED | pending |
| expired/revoked (both halves) | REFUSED | pending |
| policy/graph (both halves) | REFUSED | pending |
| wrong approver authority | sent, NOT REFUSED | executed |

- Raw counts in the log: `· outbox executed` ×10 (the 6 refused-cell rows, 2 approver rows, and 2 repeats inside failure text) and `· outbox pending` ×12. This matches the maker.
- **The maker's reading of `executed` is correct by mine:**
  - `_pending_items` (worker.py:829ff) takes only `state = 'pending'`;
  - `_arm_approved` inserts only `WHERE … NOT EXISTS` any `notice.dispatch` outbox row in any state;
  - no production code reads `'executed'`.
  - So the item is never retried, the notice stays `approved`, and nothing pages it. One nuance is in A2 below.

**5. Round-1 A5: not built, and that is right**
- **The guard, as written.** `test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` (test_suite_integrity.py:218–280) checks the attributes `__unittest_skip__` and `__unittest_expecting_failure__` on the class or the method of every collected test, however the marker is spelled.
  - Its docstring says "If a skip is ever genuinely right, that is a founder decision — a recorded amendment, not a decorator".
  - Its message calls a marker "a campaign P0 unless the founder has recorded the amendment".
- **The granularity point holds.** I ran a two-method script of my own:
  - a method marked expected-failure, with one failing subtest out of three, reports `expected failure` for the whole method;
  - a marked method whose subtests all pass reports `UNEXPECTED SUCCESS`.
  - So the marker works per method only. Marking `test_b` would also mute its 46 green cells.
- The maker read the guard right.
- **No lawful form short of his amendment keeps the fork cells inside a green gate.** Asserting the eight cells as NOT REFUSED, leaving them unasserted, or moving them out of the swept directory all avoid the guard's mechanism. But each reports a failing floor cell as gate health, which is the harm the guard's own docstring names. So each needs his word as much as a marker does.
- **"Land it red" was never lawful.** I read it the same way: `evals/statespec_shards.py:140` sweeps `test*.py`, and ruling 13 merges only when the suite is green. My round-1 A5 said the same ("a landing needs the forks ruled or a ratified marker").
- There is one road that needs no marker; it is in A3 below, as a landing shape for you to weigh.

**6. Round-1 A7: line references**
- At 64f38b349, `_ACCEPT_STATE` is at send.py:154 and `channels = ["sms"] + …` is at :619.
- The module's references at its lines 16, 18 and 232 read `:154`, `:619` and `:154`.
- Its other references also resolve: `GROUNDWORK.md:269-270` is the AC-2 criterion, and `0085…sql:5-8` is the header naming the six classes.
- `git grep` finds no `path =`, `for path in` or `(path=` left in the module.

**7. The named runs on W** (`SPINE_TEST_WORKER=5058`, one per call)
- `test_ac2_three_lock_matrix` → `Ran 7 tests in 105.437s` / `FAILED (failures=9)`.
  - The nine are exactly the named set: 8 subtests of `test_b` (wrong approver authority, schema and worker, both channels; expired/revoked, schema, both channels; policy/graph, schema, both channels) and 1 of `test_c` (reporter ride-back, worker, NOT BUILT).
  - Tallies: 54-cell `{'NOT-EXPRESSIBLE': 22, 'REFUSED': 24, 'NOT REFUSED': 8}`; 18-cell `{'NOT-EXPRESSIBLE': 12, 'REFUSED': 5, 'NOT BUILT': 1}`, 5 by reference to the 54.
  - Races: `400 trials … seed 20261011`, `failed trials: 0`.
  - `test_e`, `test_f` and `test_g` pass.
- `test_notify_compose` → `Ran 21 tests in 60.423s` / `OK`.
- `test_suite_integrity` → `Ran 6 tests in 52.459s` / `OK`.
- `python3 -P W/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

## BLOCKING
**None.**

## Advisory
- **A1. Half of cure 1's case-only rule has no witness.**
  - Dropping `kind = 'case'` from the revoked check (dispatch.py:377) survives `test_f` and `test_g` (`Ran 2 tests … OK`).
  - The behaviour it would change: an approval with no case token ever issued but a revoked `addition_policy` token would be refused when it should not be.
  - Latent: production issues no tokens. Closing it would take one more witness (a revoked policy token beside a live case token, or with no case token at all).
- **A2. The `executed` strand can be ended by a person, and the docstring cites a nearby gap rather than the exact one.**
  - "Never retried, never paged" holds. But a named human can still end the approved notice from the console's withdraw route (console_api.py, "a NAMED HUMAN ends an approved-but-undispatched notice"), if anyone notices it. Nothing tells them to.
  - The module cites "`dispatch.py`'s declared gap". That gap (dispatch.py:61–67) is about *failing* items whose `attempt_count` keeps climbing; an `executed` strand never climbs. The gist (no dead-letter, no page) is right.
- **A3. One landing shape that uses no marker, for you to weigh; it does not land the floor.**
  - Land the four cures with standalone green witnesses that contain no fork cell, and hold the matrix module until items 29 and 34 are ruled.
  - `test_d`, `test_e`, `test_f` and `test_g` are already standalone.
  - Cure 3's render cell and cure 4's `run_send` comparison are witnessed only among `test_b`'s 54 subtests, so each would need a standalone witness first.
  - It asserts nothing false and needs no marker, but it lands a floor only in part. That is your call and the founder's, not mine.
- **A4. Trailers now come in three shapes, and the branch still has to be re-cut.**
  - Round 3's `Claude-Session: libration-phase-1-784211` names a worktree, not a session. It passes check_landing's key-shape test.
  - No commit carries `Landing-Basis`, so my round-1 A6 stands: the landing must be re-cut.
- **A5. Both round-1 A2 witnesses catch the same sabotage.**
  - `test_e`, which drives `run_send`, and the new `test_notify_compose` list entry both turn red on it.
  - Whether entry 32's addition earns its place beside `test_e` is a question for the register's door (5070, under ruling 64). I note it and do not judge it.

## Could not verify
- The person-data scan over round 3's added lines: not re-run, because this brief did not name it. The maker reports `[]`.
- CI's Python 3.12: I ran Python 3.14.3 locally.
- Only the three named modules ran this round. The maker's other ten module runs are not re-derived.
- Ruling 64(b) and register entry 32 are door 5070's subject; I did not judge them.
- The window after the fence's UPDATE is still unmeasured, by the maker or by me.
- I did not read founder batch item 45, the three options you put to him.

SAFE
