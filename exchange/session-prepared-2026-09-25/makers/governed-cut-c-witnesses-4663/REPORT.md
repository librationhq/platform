*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file, and the maker did not route around that. The scratch files beside this file are the maker's own.*

# MAKER 4663 — Cut C unit C-W (PR-117): the performer's witnesses, written first and red on integrated B

Maker 4663, Claude Opus 5.5. The brief says my definition pins xhigh effort and the founder asked for high; I ran as defined. Written 2026-09-29.

**The harness refused the report file.** `Write` to `…/scratchpad/4663/REPORT.md` returned "Subagents should return findings as text, not write report files." Per the brief, this message is the whole report. I did not route around the refusal. Scratch evidence (logs, family texts, the σ diff) is under `…/scratchpad/4663/`.

## 0. Basis, pre-state, what moved

- `git -C "<W2>" rev-parse HEAD` → `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`, equal to the pin.
- Worktree: the brief's exact `worktree add` → "HEAD is now at d5ddb3f4 test: the replay-format witness's bound leaves a 2.7e-5 false-red tail". `status --short | wc -l` → 0.
  - WT = `~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-4663`
  - branch `claude/gh-cut-c-witnesses-4663`
  - This base already carries maker 4660's `handoff.py` cure (`60cf49f2`), so plan E-13 is met.
- Worker 4663; container `spine-intake-test-pg-4663`; port `$((5501+4663))` → 10164.
- Pre-state:
  - `docker ps -a --filter name=spine-intake-test-pg-4663` printed nothing (exit 0).
  - 7 volumes, per owner: 8c8d02cd → spine-intake-test-pg-4662 · 892c55f8 → -1019 · d8b0b02e → -732 · 7e6cf19d, 9cd26430, b68ff35d, d79c49f5 → none. None was mine.
- **W2 moved while I worked; I never touched it.** At closure its HEAD is `f5c4a84db8a5d7e285c543225e583c67eb68f730`, one commit on top of d5ddb3f4: "test: the access-matrix total and the closed literal table meet 0127's eight tables and three literals" (`ARCHITECTURE.md`, `test_access_matrix.py`; maker 4662's unit). It shares no path with mine. My branch stays based on d5ddb3f4.

## 1. What changed

Only two files changed, append-only. `git diff --numstat d5ddb3f4 HEAD`:

| file | added / deleted | lines | sha256 (16) |
|---|---|---|---|
| `packages/spine/tests/test_governed_handoff.py` | 689 / 0 | 3696 | `5f4ee1164f9ee3d7` |
| `packages/spine/tests/test_governed_handoff_races.py` | 1314 / 0 | 1566 | `823f3450257081fc` |

- **Nothing above the appended block changed.** `git diff -U0 d5ddb3f4 HEAD | grep '^@@'` → exactly one hunk per file: `@@ -3007,0 +3008,689 @@` and `@@ -252,0 +253,1314 @@`. The originals were 3007 and 252 lines, so every existing line is untouched. That covers C-W1 (the walking test) and `GovernedFakeReceiptTest`.
- **Walled product paths are byte-identical to the base:** migrations, `worker.py`, `triage/handoff.py`, `release.py`, `paging.py`, `console_api.py`, `test_living_loop.py`. The diff stat restricted to them prints nothing. The living-loop `stopped_before` list is untouched.

## 2. The witnesses and their REDs on integrated B

**How to read this section.**
- Every RED is at d5ddb3f4 with `SPINE_TEST_WORKER=4663`, and every one is a FAIL at its named first assertion. None is an ImportError, AttributeError, TypeError or fixture error.
- Every witness drives the incumbent `worker.beat(conn, tenant_id=, adapter=, claimant=)` (via `cutc_beat`) with B-present names only.
- Role is the owner DSN unless noted. Every class calls `start_db()`.
- **H** = `test_governed_handoff.py`, **R** = `test_governed_handoff_races.py`.
- **Line numbers** are as at each family's commit. In R, every test line moves down by 11 at the final tip, because the last commit adds comments above the classes.
- **B-time** is the method body from `--durations` in the whole-module runs. Each class also pays about 16 s of setup (`start_db`, measured 15.8 s).
- **Projected waits** are the minimum real waits with the performer present. They are not measured.

**Family 1 — H, `GovernedHandoffCutCDiscoveryAndLadder` (commit 0477629f)**
- **C-W2** — bounded ladder, family 1 pair; C-W23(e) folded in with no σ of its own (A8). σ: skip the advance branch → state.
  - RED: `AssertionError: 0 != 1 : {...}` at l.3238 `assertEqual(cutc_store(path, db_util.TENANT)[1].get('accepted', 0), 1, first)`.
  - B 0.275 s; projected ≈125 s (two 60-s cadences).
- **C-W3** — F1, family 11, shadow, engaged, restart. σ: seam-gate the organ → state.
  - RED: `Lists differ: [] != [('<card>',)]` at l.3303 `assertEqual(rows, [(card,)], first)`.
  - B 0.113 s; no wait.
- **C-W4** — the fold boundary; the "no unsupported_occurrence" assertion has no C σ of its own (disclosed). σ: performer calls `fold_staging` → state.
  - RED: `AssertionError: None != 'waiting_proof'` at l.3345.
  - B 0.139 s; no wait.
- **C-W24** — R15. σ: skip the advance after a refusal → state.
  - RED: `Lists differ: [] != [('observed', 'refused')]` at l.3375.
  - B 0.148 s; projected ≈60 s.

**Family 2 — R, `GovernedHandoffCutCProcessDeath` (commit 46e8c544)**
Kill points run in a `python -c` child that `subprocess` reaps: patches of `GovernedHandoffFake.lookup` / `.accept`, or `CutCWatch`, which forwards or withholds its own COMMIT, or loses its acknowledgment.
- **C-W6** — F4/U8/A16. σ: enter a claimed row whose claimant is mine → state.
  - RED: `Lists differ: [] != [('claimed', 1)]` at l.491. B 0.653 s; projected ≥10 s.
- **C-W7** — F5, F6; F2/F3 folded with no σ of their own. σ: drop pass 3's expired-claim arm → state.
  - RED: `Lists differ: [] != [('claimed', 1)]` at l.521 (case ii). B 0.634 s; projected ≥10 s (one shared lease wait).
- **C-W8** — F7 plus family 10 (revoke, freeze). σ: D calls accept instead of lookup → state (a replay row).
  - RED: `AssertionError: 0 != 1` at l.565. B 0.617 s; projected ≥10 s.
- **C-W9** — F8. σ: retry accept after an uncertain outcome COMMIT → state.
  - RED: `0 != 1` at l.605. B 0.621 s; no wait.
- **C-W14** — R4. σ: commit the fence before the call → state.
  - RED: `0 != 1` at l.653. B 0.762 s; projected ≈12 s.
- **C-W18** — R10; A10 release. σ: call accept again after an outcome-write error → state.
  - RED: `0 != 1` at l.680. B 0.631 s; projected ≥10 s.

**Family 3 — R, `GovernedHandoffCutCConcurrency` (commit 771e715f); role spine_app via `make_conninfo(db_util.DSN, options='-c role=spine_app')`**
- **C-W10** — R1. σ: drop ON CONFLICT → failures.
  - RED: `0 != 1` at l.779 (one episode). B 0.234 s.
- **C-W11** — R2. σ (A2): trust the nomination → failures and held.
  - RED: `0 != 1` at l.818 (one receipt). B 0.312 s.
- **C-W17** — R8. σ: 55P03 treated as fatal → errors.
  - RED: `None != 1` at l.852 (contention == 1). B 0.271 s.

**Family 4 — H, `GovernedHandoffCutCOrganBoundaries` (commit 3b5ba4a6)**
- **C-W13** — R18, A5, A6. σ: drop `_connection` (cases i–iii) or the isolation_level check (case iv) → errors.
  - RED: `None != 'HandoffRefused: This act requires an idle autocommit connection.'` at l.3452, case intrans. All six subtests fail at this same line.
  - B 0.314 s.
- **C-W28** — seam recognition. σ: `isinstance` for `type is`, or recognition by `.wire` → state.
  - RED: `{'armed': 0, 'dispatched': [], 'refused': [], 'released': []} != {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}` at l.3489.
  - B 0.143 s. No ordinary notice is composed; this is disclosed in its docstring.
- **C-W30** — family 6, injected `now`. σ: use `now` for the due comparison → state.
  - RED: `0 != 1` at l.3521. B 0.159 s.

**Family 5 — H, `GovernedHandoffCutCPagingAndStarvation` (commit 090eab72)**
- **C-W15** — F9, Contract §4. σ: page pass behind `window_at` → state.
  - RED: `0 != 1` at l.3583 (one emergency page). B 0.102 s.
- **C-W15(c)** — `acceptance_C_W15c_…`, run by name. σ: omit the stale step → state.
  - RED: `0 != 1` at l.3614, before any wait. Projected ≈1800 s.
- **C-W29** — R20, both variants in one method on two campuses. σ is A9's: drop pass 4's phase filter → state.
  - RED: `Lists differ: [] != [None]` at l.3679. B 61.399 s: B's intake damper admits 20 member_web reports per 60 s per campus.

**Family 6 — R, `GovernedHandoffCutCAuthorityChange` (commit 28dc4032)**
Each change is made by `cutc_barrier` inside the performer's C.1 `load_authority` call.
- **C-W16a** — R5a invalid set: revoke, replace, newer graph, disabled operator. σ: settle pending regardless of the reason → failures and state.
  - RED: `Lists differ: [] != [('claimed', 1)]` at l.956. B 0.247 s; projected ≥10 s, shared.
- **C-W16b** — R5b drift set: campus freeze, cap +1, global freeze (thrown last). σ: skip `eh_validate_entry` → state.
  - RED: same message at l.1007. B 0.382 s; projected ≥10 s.
- **C-W16c** — R6, the opposite order.
  - RED: `0 != 1` at l.1071. B 0.163 s.
  - The plan's C-W16 row gives this order no σ, so I named one: commit the fence before the call → state (the `pg_locks` wait).
- **C-W27** — pending rail. σ: manualize without reading the reason → failures and state.
  - RED: `Lists differ: [] != [('claimed', 1)]` at l.1102. B 0.151 s; projected ≥10 s.

**Family 7 — R, `GovernedHandoffCutCSqliteBoundary` (commit da352f70)**
- **C-W19** — R11/U4. σ: re-claim without lookup → state.
  - RED: `Lists differ: [] != ['reconcile']` at l.1175. B 0.181 s; projected ≥10 s.
- **C-W20** — R12; R14 folded with no σ of its own. σ: map unavailable to not_seen → state.
  - RED: `AssertionError: None is not True` at l.1212 (P true). B 0.158 s; projected ≥10 s.

**Family 8 — R, `GovernedHandoffCutCCap` (commit ee227713)**
- **C-W21a** — RED `0 != 10` at l.1286. B 0.708 s.
- **C-W21b** — RED `0 != 9` at l.1305. B 0.627 s.
- **C-W21c** — RED `0 != 9` at l.1332. B 0.633 s.
- The σ for all three: commit what precedes the `eh_budget` refusal → state.
- **C-W22** — `acceptance_C_W22_…`, run by name. On B it fails with `0 != 10` at l.1382.
  - That failure is setup-shaped, not the witness's own RED: C-W22 witnesses B's `eh_budget`, and its schedule needs the performer.
  - Its own RED is owed under its σ (`interval '70 seconds'` → `'60 seconds'`) once the performer exists. Projected ≈72 s.

**Family 9 — R, `GovernedHandoffCutCConfirmation` (commit 7cafd31f)**
- **C-W23a** — a schedule over B and incumbent code.
  - RED on B: `0 != 1` at l.1472, only because the performer is absent. B 0.207 s.
  - Its σ (commit the fence before the call) is owed with the performer.
- **C-W23b with (d)**:
  - RED: `Lists differ: [] != ['reconcile']` at l.1506. B 0.146 s; projected ≥10 s.
  - (d)'s σ: D skips human_confirmed episodes → state.
  - (b)'s σ (remove the mirror's `claimed → reconcile` arm) needs the performer; it is owed.
- **C-W23c** — **green on B by construction**, as the plan says. B 0.160 s.
  - I measured its σ on the incumbent `release.py`. The σ runs `confirm_handoff` on its own connection (`…/4663/sigma-c.diff`).
  - I applied it to a `git archive` scratch copy, not a worktree, and deleted the copy afterwards.
  - Result: `AssertionError: Tuples differ: ({'phase': 'human_confirmed', …}) != ({'phase': 'queued', …})` at `assertEqual((gh.cutc_episode(self, card), gh.cutc_facts(self, card)), before)`, "FAILED (failures=1)".

**Commit 10 — 3d821f52.** Three `ponytail:` comments naming the apparatus's ceilings, and no statement changed:
- `CutCWatch` rides psycopg 3.3.4's private `_exec_command`; the upgrade path is a TCP relay that withholds the COMMIT reply.
- The barrier patches the module global `load_authority`.
- The intent transaction is recognised by its permit INSERT's text.

Each ceiling fails loudly, never green. After this commit:
- `test_suite_integrity` → "OK".
- `ProcessDeath` and `AuthorityChange` re-run → "Ran 10 tests", "FAILED (failures=10)", 0 errors.

**Apparatus self-checks.** These scratch runs are not committed; they test the parts that never fire on B.
- `CutCWatch` against B's own typed prepare, claim and permit SQL:
  - `lose_ack` committed the permit (the claimed row was visible) and closed the socket;
  - `exit` before COMMIT committed nothing (child rc 31);
  - the pause-before-BEGIN point held 0 relation locks.
  - Result: "Ran 3 tests … OK".
- C-W16's acts applied directly on B:

| act | reason | load_authority | eh_current_epoch |
|---|---|---|---|
| revoke | artifact_revoked | artifact_already_revoked | refuses |
| replace | artifact_revoked | artifact_head_changed | refuses |
| newer graph release | release_changed | invalid_transition | refuses |
| operator disabled | owner_unavailable | owner_unavailable | refuses |
| campus freeze | none | loads | refuses |

  - Cap +1 moved cap_version 1 → 2 with no reason.
  - The global freeze refused the epoch and lifted cleanly.
- The fake alone, with no database: under a held write lock, lookup gives not_seen and accept unavailable. With the file renamed away, lookup gives unavailable and the file is not re-created. Restored, accept gives accepted.

## 3. Module and guard runs

- **`python3 -B -m unittest --durations 0 -v packages.spine.tests.test_governed_handoff`** → "Ran 84 tests in 409.553s", "FAILED (failures=15)", wall 410 s.
  - 74 ok: every pre-existing test except C-W1.
  - The 15 failures are C-W1's intended RED (`AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt`, l.769), my 9 methods, and 5 extra C-W13 subtests.
- **Same for `…test_governed_handoff_races`** → "Ran 32 tests in 103.351s", "FAILED (failures=20)", wall 104 s.
  - 12 ok: the 11 `GovernedFakeReceiptTest` tests and C-W23c.
  - 20 failures: my other methods.
- **`python3 -B -m unittest packages.spine.tests.test_suite_integrity`** → "Ran 6 tests in 34.624s", "OK". Re-run after commit 10: "OK".
- **`python3 -B tools/archmap.py --check`** → "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0. I added no module.
- **`packages.spine.tests.test_tenancy_guard`** → "Ran 11 tests in 16.952s", "OK".
  - I ran it because the SQL wall requires it. It scans product code only, and all my SQL is in tests.

## 4. Runtime budget

Nothing is moved to `acceptance_` beyond the plan's two, because the projection stays under 1500 s. The shard projection is not measured.

- **Partition.** `statespec_shards.partition(modules, 6)` at WT puts `test_governed_handoff` on shard 6 and `_races` on shard 1.
- **Shard 6** was 745 s (the brief's figure).
  - My three H classes measured about 115 s on B, setup included; C-W29's 60-s damper wait is inside that.
  - The performer adds at least C-W2's ≈125 s and C-W24's ≈60 s.
  - Projected about 1045 s plus bodies. That is under ~1500 and under 1800.
- **Shard 1.** Its current duration is not given to me and I did not measure it. The inventory's baseline mean of 611.6 s is from 2026-09-24, an older tree.
  - My six R classes measured about 111 s on B.
  - The performer adds eleven lease waits of about 10 s, roughly 112 s.
  - Projected additional cost about 223 s.
- **Acceptance only.** C-W15(c) (≈1800 s) and C-W22 (≈72 s) are the plan's own `acceptance_` methods. Neither is run by the shard.

## 5. Door 4659's advisories

- **A1 (C-W10's pause deadlocked).** The loser still pauses before its first `INSERT INTO spine.emergency_handoffs`. It is now released when the test polls and finds the winner's episode committed, never on the winner's whole beat.
  - C-W11 pauses before its first BEGIN, after nomination, where the self-check showed 0 relation locks are held.
  - C-W21(c) uses a `threading.Barrier` instead of any pause.
- **A2 (C-W11's σ could not redden it).** The σ is now "trust the nomination, skip the re-read under ROWS(ep)". The witness asserts `held == {'drift': 0, 'cap': 0}` as well as `failures == []` for both workers.
- **A8 (C-W23(e) had no σ).** It is folded into C-W2 and runs inside C-W2's waits: a second campus confirmed while awaiting_human never starts contact 1, and this campus confirmed after ladder_exhausted becomes human_confirmed. The C-W2 and Confirmation docstrings disclose that it has no σ of its own.
- **A10 (C-W18's lock holder).** It is released by `threading.Timer(1.5, holder.close)`, named in the docstring.

## 6. Deviations, drops and moves

- **Dropped per the plan, kept dropped:** C-W5, C-W12 (doubly enforced), C-W25, C-W26.
- **Moved to `acceptance_`:** only the plan's C-W15(c) and C-W22.
- **C-W14** sleeps 12 s, not 11, which widens the parent's window past the 10-s lease to about 2 s.
- **C-W29** carries both variants in one method, because of the damper. My first attempt failed at setup (`'queued' != 'admitted'`), and I fixed it before committing.
- **C-W16** is split into a, b and c by σ.
- **The owner-disabled case** disables `dean-rivera`, who is both ratifier and owner.
- **Global switches** (the global freeze and the cap) and campus freezes are restored by cleanups. C-W8's campus freeze dies with its throwaway campus.
- **Commit trailers** are exactly the brief's paragraph, with `Co-Authored-By: Claude Fable 5.1`. Each body names "Maker: 4663, Claude Opus 5.5.", following maker 4660's precedent. The harness's default Opus 5.5 attribution line was not added, because the brief fixes the trailer paragraph exactly.
- **Brief items not done, and why:** no push and no PR (the brief forbids both). The E\* redundancy column (plan §8.1, A12) needs the performer's σ's, and I did not measure it.
- **Merge risk:** if maker 4664 adds methods to the last existing class (FinalCases, which ends at end-of-file), its append and mine touch the same end-of-file boundary. That conflict is textual and resolvable by keeping both.

## 7. Could not verify

- **Anything after each witness's first assertion.** On B only the REDs are measurable; the GREEN paths, their sequencing assumptions and their wall times need the performer.
- **Every σ bite except C-W23(c)'s,** including C-W16c's, which I named myself.
- **Some witnesses assume specifics of the future performer:**
  - that it calls `load_authority` by the handoff-module global;
  - that C-W6's log line carries the attempt id (plan A16);
  - that C-W11's loser's first BEGIN is B's;
  - that C-W2 advances and dispatches contact 1 in one beat, as plan v2 states.

## 8. Commits (sha / tree), all local on `claude/gh-cut-c-witnesses-4663`, not pushed

1. `0477629f9abdd24ab3090c2b15ea1b1ed70f6b42` / `d3103c66d12ab705a14a8e5424809c5943624b21`
2. `46e8c5448a8a1e3c8b568d37582e586c2e2c1539` / `eccf7809b3baf4df970a1f9ff3dc8c11a384cd6a`
3. `771e715f1fd6e0f79ca31f535ac76643b85504a7` / `eee7b947804b8c298c77e45541bf0887405e70b8`
4. `3b5ba4a680234d57c554b55af58354f25fee18f3` / `03577f986239e3329cf98d379c39ac6911e51c74`
5. `090eab725d6f91760bbe33aa3d6932f15b554c5d` / `956c7da4ea31daef6444a23cbf48ee5ccceeceb0`
6. `28dc4032010b969f03c04fcd67f6614e28162fec` / `dd7ec5ae95249ee17a0ba8ab61a9ed04a946a819`
7. `da352f7080fad708fab1d571ddea79df49eb68b3` / `625a6aab57b64b90da69d2518bce96ffec2331a8`
8. `ee227713a47c15a35cac1eac0e9fd12ae5ec6e25` / `ca2a1c833b4ed899b045bba133eb94a474ab01e1`
9. `7cafd31f3b0c48cc186f6f82da16bc79a9b794d7` / `919e6b61d307885e27dcf1e94768ad1ae434b4dc`
10. `3d821f5254df2c6c38a6552b59c11e370010a165` / `9c99a788f8c3f46430e844870e603d4bb8a8504f` — the branch tip.

Branch sha pushed: **none**.

## 9. Revert

- Whole unit: `git -C "~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-4663" revert --no-edit d5ddb3f480697bb3dd35e72a67b98ec3c628c197..3d821f5254df2c6c38a6552b59c11e370010a165`
- One family: `git -C "<WT>" revert --no-edit <sha>`

## 10. Closure

- `docker ps -a --filter name=spine-intake-test-pg-4663` → empty (exit 0).
- `ps -axo pid,command | grep -E "cutc_child_main|gh-cut-c-witnesses-4663|SPINE_TEST_WORKER=4663"` → no match (exit 1). Every child was reaped by `subprocess`.
- Volumes: none is mine. 892c55f8 → -1019, d8b0b02e → -732, and four unowned (7e6cf19d, 9cd26430, b68ff35d, d79c49f5). 4662's volume is gone; I did not touch it.
- `git -C WT status --short | wc -l` → 0. The scratch σ copy was deleted.
