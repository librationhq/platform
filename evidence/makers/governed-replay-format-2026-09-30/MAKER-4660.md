*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file ("Subagents should return findings as text, not write report files"), and the maker did not route around that. The run captures beside this file are the maker's own.*

# MAKER 4660: governed replay format cure and 104-anchor prose

**The report file was not written.** The harness refused the Write to `scratchpad/4660/REPORT.md` with "Subagents should return findings as text, not write report files." As the brief directs, the whole report is here. I did not work around the refusal.

Maker: 4660, Claude Opus 5.5. My definition pins xhigh effort; the brief notes the founder asked for high. I ran as defined.

## 1. Tip, worktree, commit
- W2 pin, first command: `git -C ".../platform-landing/Libration AI Platform" rev-parse HEAD` printed `ce911f40d3ffa47e56d1c5d1e768f2dca62046a7`, which matches the brief. I re-read it after committing and it was unchanged. W2 was never edited.
- WT is `~/Work/.libration-platform-worktrees/gh-replay-format-4660` on branch `claude/gh-replay-format-4660`. `worktree add` printed "HEAD is now at ce911f40 chore: regenerate the derived architecture map for 0127 and the handoff modules".
- **Local commit: `745217ce36f59aa25bbf58b09bfde3cc42e609c3`**, tree `845f84f75cfde828b1d7b2617208e750827b9ca1`. It is the only commit on `ce911f40..HEAD`.
- **Nothing was pushed and no PR was opened**, as the brief narrows it. There is no pushed branch sha.
- `git interpret-trailers --parse` returns exactly the brief's three lines: Landing-Basis, Claude-Session and Co-Authored-By Claude Fable 5.1.
- Tests ran from WT's root through `env -C "$WT" …`. I used no `cd` and no `&`.

## 2. Files: numstat and sha256 (first 16 hex)

| file | numstat | before | after (= committed bytes, `git show HEAD:path`) |
|---|---|---|---|
| packages/spine/triage/handoff.py | 12 7 | 99a0d25cb008e8fc (767 lines) | ffa204936e758fe6 (772) |
| packages/spine/tests/test_governed_handoff.py | 34 0 | 8a94ab183979478d (2971) | 2230d7658e019a71 (3005) |
| packages/spine/tests/test_migrations.py | 8 0 | 32ac0f8fd6748363 (1945) | 490ee8de35256fca (1953) |
| ARCHITECTURE_MAP.md | unchanged | 1c07d1099e20fc13 | 1c07d1099e20fc13 |

- `git diff --name-only ce911f40 HEAD` lists only those three files.
- Migrations, worker.py, release.py, paging.py, console_api.py and the sealed set are untouched.
- test_migrations.py has one line carrying a founder mark (line 557). It is untouched: the diff removes 0 lines, and 0 added or removed lines carry a mark.

## 3. Replay paths in handoff.py, by function
- **`revoke_artifact`: the defect, cured.**
  - Before, the first response was `when.isoformat()` from `RETURNING revoked_at`, which gives six digits.
  - Before, the replay returned `row["revoked_at"]` from `SELECT to_jsonb(r)`, which is PostgreSQL's text with trailing zeros dropped.
  - Now the replay selects `to_jsonb(r),r.revoked_at`. Both paths build their response through one private constructor, `_revocation_reply`, which formats the typed instant with `isoformat()`.
  - The first response's bytes are unchanged and nothing is trimmed.
- **`ratify_artifact`: not affected.** The first response is `_wire(_row(...))` and the replay is `_wire(found[0])`. Both read `to_jsonb(a)` of the same immutable row, under `_start`'s `SET LOCAL TIME ZONE 'UTC'`. Its `valid_from` and `expires_at` therefore share one formatter.
- **`claim_handoff`: no formatter split, not cured.** The first response and the replay are both `_episode(...)`, one to_jsonb formatter. Observed but not cured: the replay reads the episode as it is now, so a later state change would make it differ from the first response. That is a different failure mode. Curing it needs a stored response, which means schema work outside this unit's paths.
- **Outside scope, noted only.** `read_artifact` is not a replay, but it returns `revocation.at` as to_jsonb text. For a trailing-zero instant that text differs from the first revoke response's `revoked_at`.

The handoff.py hunk:
```
+def _revocation_reply(artifact_id, request_id, when, who, recorded):
+    # One constructor for the first response and its replay, from the typed
+    # stored instant: to_jsonb's text drops trailing zeros that isoformat()
+    # keeps, so a replay read as JSON text differed (door 4655's A3).
+    return {"artifact_id": artifact_id, "request_id": request_id,
+            "revoked_at": when.isoformat(), "revoked_by": who, "already_recorded": recorded}
-        cur.execute("SELECT to_jsonb(r) FROM spine.emergency_handoff_revocations r "
+        cur.execute("SELECT to_jsonb(r),r.revoked_at FROM spine.emergency_handoff_revocations r "
-            row = replay[0]
+            row, when = replay
-            return {"artifact_id": artifact_id, ... "revoked_at": row["revoked_at"], ... "already_recorded": True}
+            return _revocation_reply(artifact_id, body["request_id"], when, row["revoked_by"], True)
-        result = {"artifact_id": artifact_id, ... "revoked_at": when.isoformat(), ... "already_recorded": False}
+        result = _revocation_reply(artifact_id, body["request_id"], when, who, False)
```

## 4. The witness and its red-first evidence

**Failure modes I listed before writing it:**
- F1: the replay uses a different formatter from the first response.
- F2: a "cure" trims the first response instead.
- F3: the replay formats in a different time zone.
- F4: another replay field drifts.
- F5: the loop never meets a biting instant.

**A deterministic witness through the real code paths is impossible without a mock of the database.**
- The `eh_revocation_prepare` BEFORE INSERT trigger stamps `revoked_at := clock_timestamp()`, and it is ENABLE ALWAYS.
- `eh_revocation_immutable` refuses UPDATE.
- The fixture's own docstring forbids disabling triggers.
- The untouched code had no replay-formatting seam a controlled instant could be pushed through.

**So I used the brief's fallback: a bounded loop over the real route.** The new method is `GovernedHandoffCutBProducer.test_z_replay_revoked_at_is_first_response_text_on_a_trailing_zero_instant`. Each of up to 60 attempts ratifies, revokes (the first response), replays, then reads the typed stored `revoked_at`. On every attempt it asserts three things:
- the first response equals `stored.astimezone(timezone.utc).isoformat()`;
- `already_recorded` is True on the replay;
- the replay equals the first response in every other field.

It returns once the stored microseconds end in zero and are not zero. When the microseconds are exactly zero, both texts drop the fraction, so that case cannot bite. The witness never skips: reaching the bound calls `self.fail('bound reached: …')`.

**Probability:** one attempt hits with p = 0.1 − 1e-6. The bound is reached with (1−p)^60 ≈ 0.9^60 ≈ 0.0018.

**Red on untouched handoff.py:** FAIL at attempt 0.
```
-  'revoked_at': '2026-09-29T11:03:53.13485+00:00',
+  'revoked_at': '2026-09-29T11:03:53.134850+00:00',
Ran 1 test in 17.769s
FAILED (failures=1)
```

**The existing `test_z_replay_is_original…`, 8 runs on untouched code:** `Ran 8 tests in 17.721s` / `OK`. That is 0 of 8 failing, a probabilistic red that did not bite; 0.9^8 ≈ 0.43. As a supplementary run, 24 more untouched runs gave `Ran 24 tests in 21.218s` / `FAILED (failures=2)`, with pasted assertions `'2026-09-29T11:04:46.24659+00:00' != '2026-09-29T11:04:46.246590+00:00'` and `'2026-09-29T11:04:46.43469+00:00' != '2026-09-29T11:04:46.434690+00:00'`.

**Sabotage check.** I applied F2 temporarily: `_revocation_reply` trimmed the trailing zeros of both responses.
- Witness plus the existing test ×10: `Ran 11 tests in 35.239s` / `FAILED (failures=1)`. The witness failed with `'2026-09-29T11:10:45.63194+00:00' != '2026-09-29T11:10:45.631940+00:00'`, and all ten existing runs passed.
- So only the witness refuses this sabotage.
- I restored the cure; its sha returned to `ffa204936e758fe6`.

## 5. Every run's summary line, verbatim (all with `SPINE_TEST_WORKER=4660`)
- New witness after the cure: `Ran 1 test in 22.627s` / `OK`
- Existing witness ×10 after the cure: `Ran 10 tests in 24.124s` / `OK` (10 ok). Supplementary ×40: `Ran 40 tests in 34.611s` / `OK`.
- Whole `GovernedHandoffCutBProducer` class (20 existing methods plus mine): `Ran 21 tests in 24.790s` / `OK`
- `packages.spine.tests.test_migrations`: `Ran 10 tests in 0.450s` / `OK`
- `packages.spine.tests.test_tenancy_guard packages.spine.tests.test_suite_integrity`: `Ran 17 tests in 68.099s` / `OK`
- `python3 tools/archmap.py --check`: exit 0, printing `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. The helper is private, so the map did not move and was not regenerated.
- Anchor measured by command before I wrote the prose: `127 migrations; 104 stripped ALWAYS`. 0127 carries `ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER zz_eh_episode_mirrors;`.

## 6. Part B: the prose (test_migrations.py)
Two dated sentences were added, and no line was removed.

After the `_WEAKENING` note's "Both are anchored in … written down.":
```
    # Re-measured 2026-09-29 (PR-114, door 4655's A2): the current
    # stripped ALWAYS anchor is 104 after 0127's `zz_eh_episode_mirrors`;
    # the 103 above is the PR83 figure, now history. ENABLE RLS stays 63.
```

After the docstring's PR83 paragraph:
```
        **Re-measured 2026-09-29 (PR-114, door 4655's A2):** the current
        stripped ALWAYS anchor is 104 after 0127's `zz_eh_episode_mirrors`;
        the 103 above is the PR83 figure, now history. ENABLE RLS stays 63.
        The PR83 paragraph's other counts were not re-measured here.
```

I read back both spans whole (§3.15). The last sentence was added because that paragraph says "these measurements govern the current numeric anchors", and its raw, literal and pair counts were not re-measured. No digit, assertion, regex or scanner changed.

## 7. What I did not do, and why
- **No report file**, because the harness refused it (see the top).
- **No push and no PR**, per the brief.
- **Claim replay's state drift:** not cured. It is a different failure mode, and the cure needs stored responses outside scope.
- **`read_artifact`'s to_jsonb `at`:** not touched. It is not a replay.
- **No deterministic witness.** It is impossible without a mock (§4), so I used the bounded loop.
- **The bound stays at the brief's 60, which leaves a ≈0.18% false-red chance per run.** A bound of 100 would cut that to ≈2.7e-5 with almost no change in expected runtime, since the expected number of attempts stays about 10. That choice is yours.
- **Trailers.** The harness's attribution reminder asked for `Co-Authored-By: Claude Opus 5.5`. I followed the brief's exact three trailers instead. The body names "Maker: 4660, Claude Opus 5.5".
- **Other test_governed_handoff classes were not run**, because the brief does not allow them. By reading only: their revoke calls consume first responses, whose bytes are unchanged.
- **Repeated runs shared one process.** I ran the existing witness 8, 10, 24 and 40 times as repeated test names in one process, so each batch shared one class database. They were not separate processes.
- **`-v` output** prints the witness's docstring first line instead of its method name. That is unittest behaviour and is cosmetic.

## 8. What I could not verify
- "PR-114" is taken from the brief. I did not check it independently.
- I did not print how many attempts the green witness needed. Its OK implies a trailing-zero instant was covered.
- The post-cure ×10 and ×40 tallies of the existing test do not, on their own, prove a trailing-zero instant occurred: P(none in 10) ≈ 0.35 and P(none in 40) ≈ 0.015. The green witness is the proof that one was covered.
- The claim that the replay's new typed column is loaded in UTC exactly as the first response's `RETURNING` is rests on the green runs, not on reading psycopg's source.
- I did not measure the session TimeZone of claim_handoff's connection.

## 9. Revert (append-only)
`git -C "~/Work/.libration-platform-worktrees/gh-replay-format-4660" revert --no-edit 745217ce36f59aa25bbf58b09bfde3cc42e609c3`

## 10. Resource closure
- Before any run: `docker ps -a --filter name=spine-intake-test-pg-4660` printed nothing, and `docker volume ls -q | wc -l` gave `7`.
- After the last run (11:12:52Z): the same filter printed nothing.
- Every volume was then mapped to its container. Workers 1–6 (another run in progress), 1019 and 732 each own one. Four unattached volumes were created 2026-09-09 to 09-15 and predate this work. None is `spine-intake-test-pg-4660`.
- The machine-wide count moved from 7 to 12 because of other workers on the shared daemon, so that count is not proof by itself.
- I touched no other container.

## 11. Scratch
Scratch files are in `<scratchpad>/4660/`: run captures `red-witness.txt`, `red-existing-x8.txt`, `red-existing-x24-extra.txt`, `green-witness.txt`, `green-existing-x10.txt`, `green-existing-x40-extra.txt`, `green-class.txt`, `sabotage-trim-first.txt`, `test_migrations.txt`, `guard-integrity.txt`, `archmap.txt`; the commit message `commit-msg.txt`.

---

*Second hand-back, saved verbatim by the orchestrator from the maker's message.*

# MAKER 4660: second local commit, the witness bound raised from 60 to 100

The bound is now 100, the arithmetic is in the witness's own docstring, and the three checks you named passed. Nothing was pushed and no PR was opened.

## Commit
- **sha:** `526a6e044020aeb84254167d63b5f49fa10cc170`
- **tree:** `75cc7b8e3b9ac344ede0ce6017596b6fda64df6e`
- **branch:** `claude/gh-replay-format-4660`, sitting on the first commit `745217ce36f59aa25bbf58b09bfde3cc42e609c3` (tree `845f84f75cfde828b1d7b2617208e750827b9ca1`).
- **subject:** `test: the replay-format witness's bound leaves a 2.7e-5 false-red tail`
- **body:** one paragraph with the arithmetic, naming me (maker 4660, Claude Opus 5.5).
- **Work manifest:** `7	5	packages/spine/tests/test_governed_handoff.py`
- **Trailers:** `git interpret-trailers --parse` returns exactly the brief's three lines: Landing-Basis, Claude-Session, and Co-Authored-By Claude Fable 5.1.
- **Scope:** `git show --numstat` lists only that one file.
- **File hash:** sha256 (16 hex) of `packages/spine/tests/test_governed_handoff.py` is `2230d7658e019a71` before (3005 lines) and `a59c043529bd25df` after (3007 lines). The after-hash equals `git show HEAD:…`.
- **Tree:** `git status --short` is empty.

## The hunk
```
-        drop the fraction). One attempt hits with p = 0.1 - 1e-6; the bound of
-        60 is reached with (1 - p)**60, about 0.9**60 = 0.0018, and reaching it
-        is a failure that says so, never a skip.
+        drop the fraction). One attempt hits with p = 0.1 - 1e-6, about 0.1;
+        the bound of 100 is reached with (1 - p)**100, about 0.9**100 = 2.7e-5
+        (60 would leave 0.0018, a flake the oracle would own), and reaching it
+        is a failure that says so, never a skip. Expected attempts are about
+        10 under either bound, so the higher bound costs nothing on average.
         """
         self._login_handoff()
-        for attempt in range(60):
+        for attempt in range(100):
...
-        self.fail('bound reached: 60 fictional revocations, none with trailing-zero microseconds')
+        self.fail('bound reached: 100 fictional revocations, none with trailing-zero microseconds')
```

I computed the figures with a command rather than from memory: `python3 -c 'p=0.1-1e-6; …'` printed `0.001797130104527983 2.6564350316456245e-05 9.982128520239922 9.999834354840383`. In order, those are the chance of reaching a bound of 60, the chance of reaching a bound of 100, and the expected number of attempts under each bound.

## Run lines (`SPINE_TEST_WORKER=4660`, run from the worktree root via `env -C`)
- **New witness, once:** `Door 4655's A3, witnessed by maker 4660 on 2026-09-29. ... ok` / `Ran 1 test in 25.130s` / `OK`
- **`python3 -B -m unittest packages.spine.tests.test_suite_integrity`:** `Ran 6 tests in 32.877s` / `OK`
- **`python3 tools/archmap.py --check`:** exit 0, printing `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

## Revert (append-only)
`git -C "~/Work/.libration-platform-worktrees/gh-replay-format-4660" revert --no-edit 526a6e044020aeb84254167d63b5f49fa10cc170`

## Closure
Before and after the runs, `docker ps -a --filter name=spine-intake-test-pg-4660` printed nothing. I touched no other container.
