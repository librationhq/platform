*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the door's hand-back message: the door's harness instructions forbade writing report files, and the door did not route around that. The run captures and scratch scripts beside this file are the door's own.*

# DOOR 4661: the governed replay-format cure (branch `claude/gh-replay-format-4660`, commits 745217ce and 526a6e04)

I am door 4661, Claude Opus 5.5, and I built none of this. **I did not write the report file at `<scratchpad>/4661/REPORT.md`.** This agent's harness instructions forbid writing report files ("Do NOT Write report/summary/findings/analysis .md files. Return findings directly…"), so I did not try. As the brief directs when a write is refused, this message is the whole report. I did not route around the refusal. My run captures and two scratch scripts are in `<scratchpad>/4661/`: `r1-head-witness.txt`, `r2-head-class.txt`, `r3-base-original-x40.txt`, `r4-head-original-x40.txt`, `r5-head-class-twice.txt`, `r6-head-witness-x3-then-class.txt`, `r7-base-class-twice.txt`, `astcmp.py`, `asserts.py`, `pre-ignored-head.txt`, `pre-ignored-base.txt`.

## Tip and preconditions
- `git -C <WT> rev-parse HEAD` printed `526a6e044020aeb84254167d63b5f49fa10cc170`. `git -C <WT> status --porcelain` printed nothing (exit 0).
- `HEAD^{tree}` is `75cc7b8e3b9ac344ede0ce6017596b6fda64df6e` and `745217ce^{tree}` is `845f84f75cfde828b1d7b2617208e750827b9ca1`.
- `merge-base --is-ancestor ce911f40 HEAD` exited 0, and `log --oneline ce911f40..HEAD` lists only the two commits.
- The read-only base `~/Work/.libration-platform-worktrees/integrated-ce911f40` is at `ce911f40d3ffa47e56d1c5d1e768f2dca62046a7` with an empty status.
- **I wrote nothing into either worktree.** I compared `git status --porcelain --ignored` for both worktrees before and after all my runs, and both diffs exited 0. Every run used `python3 -B` with `PYTHONDONTWRITEBYTECODE=1`. The three `__pycache__/` directories in WT were already there before my first command.

## Mandate, item by item

### 1. The maker's disclosures, re-derived
- **The stored instant cannot be controlled: holds.**
  - `db/migrations/0127_governed_emergency_handoff.sql:622` sets `NEW.revoked_at:=clock_timestamp()` inside `eh_revocation_prepare`, a BEFORE INSERT trigger (:625) with `ENABLE ALWAYS` (:626).
  - `eh_revocation_immutable` is `BEFORE UPDATE OR DELETE OR TRUNCATE … eh_immutable()` (:627), also ENABLE ALWAYS (:628). The maker named only UPDATE, which understates it but is not wrong.
  - The fixture docstring `handoff_fixture` (test_governed_handoff.py:131-136) forbids "trigger disablement".
- **The probability arithmetic: recomputed and matches.**
  - `python3 -c` gave p = 99999/1e6 = 0.099999, and `p == 0.1-1e-6` printed True.
  - P(reach bound 60) = `0.001797130104527983`; P(reach bound 100) = `2.6564350316456245e-05`.
  - Expected attempts: `9.982128520239927` at bound 60 and `9.99983435484039` at bound 100.
  - These match the maker's printed figures. The arithmetic assumes the microseconds are uniformly distributed. My own count on untouched code (3 of 40, see item 4) does not contradict that: P(X≥3 | n=40, p) = `0.7771858659212982`.
- **"Ratify's replay already shares one formatter": holds by reading.**
  - In `handoff.py:ratify_artifact`, the first response is `_wire(_row(...))` (:275) and the replay is `_wire(found[0])` (:268). Both come from `to_jsonb(a)` (:226, :262), after `_start` (:256), inside one `conn.transaction()` (:255).
  - The artifact row is immutable (0127:592, `eh_artifact_immutable BEFORE UPDATE OR DELETE OR TRUNCATE`).
  - Measured support: all 3 base failures in my 40 runs were at line 344 (the revoke assertion). None was at :334 or :347 (the ratify replay assertions).
- **`claim_handoff`: holds by reading.**
  - The replay (:758) and the first response (:771) are both `_episode(...)`, which is `to_jsonb(h)` (:509). The replay reads the episode as it stands now.
  - An addition of mine: `claim_handoff` does not call `_start` (:730-735 set only the lock and statement timeouts), so its timestamps follow the connection's session TimeZone. That is the same for its first response and its replay on one server.
- **`read_artifact`: holds by reading.** `"at": rev[0]["revoked_at"]` (:338) comes from `to_jsonb(r)` (:327). It is a GET read, not a replay. It also runs without `_start` (see A3).
- **"What I did not do": each item checked.**
  - **No push and no PR: holds.**
    - `rev-parse --abbrev-ref @{u}` printed `fatal: no upstream configured for branch 'claude/gh-replay-format-4660'` (exit 128).
    - `branch -r --list '*gh-replay-format*'` printed nothing.
    - `git ls-remote origin refs/heads/claude/gh-replay-format-4660` printed nothing (exit 0).
  - **"Repeated runs shared one process": true.** My r5 and r7 runs show the shared database directly: the second pass sees rows from the first.
  - **Other classes not run: I did not run them either.** By reading, every other revoke call in the module (:1140, :1418, :1543, :1668, :1871, :2128, :2209, :2502, :2649) sends a fresh `uuid4()` request id and asserts only the status code (plus folds). None consumes a replay.
  - The `-v` description in the maker's report is inexact (A1).
- **The maker's hashes: recomputed and all match.** Command: `git show <rev>:<path> | shasum -a 256 | cut -c1-16`, plus line counts.

  | file | ce911f40 | 745217ce | HEAD |
  |---|---|---|---|
  | `handoff.py` | 99a0d25cb008e8fc (767) | ffa204936e758fe6 (772) | ffa204936e758fe6 (772) |
  | `test_governed_handoff.py` | 8a94ab183979478d (2971) | 2230d7658e019a71 (3005) | a59c043529bd25df (3007) |
  | `test_migrations.py` | 32ac0f8fd6748363 (1945) | 490ee8de35256fca (1953) | 490ee8de35256fca (1953) |
  | `ARCHITECTURE_MAP.md` | 1c07d1099e20fc13 (1587) | 1c07d1099e20fc13 (1587) | 1c07d1099e20fc13 (1587) |

- **The maker's could-not-verify items stay could-not-verify.** On the time-zone question I add one reading-only argument. The first-response path and the replay path run the same prefix (:288-298) in one transaction after `SET LOCAL`, so whatever psycopg's loader does, it does the same thing on both paths.

### 2. Shape
- **Numstat.** `git diff --numstat ce911f40 HEAD` printed exactly:
  ```
  36	0	packages/spine/tests/test_governed_handoff.py
  8	0	packages/spine/tests/test_migrations.py
  12	7	packages/spine/triage/handoff.py
  ```
- **The test file adds exactly one method.** `git diff -U0` on `test_governed_handoff.py` shows one hunk, `@@ -349,0 +350,36 @@`, and no `-` line.
- **AST comparison** (`astcmp.py` compares `ast.dump` of every function at ce911f40 and at HEAD):
  - `test_governed_handoff.py`: "functions base 141 head 142"; added only `GovernedHandoffCutBProducer.test_z_replay_revoked_at_is_first_response_text_on_a_trailing_zero_instant`; removed `[]`; changed `[]`. "whole-module AST equal after masking docstrings and dropping added: True".
  - `test_migrations.py`: added `[]`, removed `[]`. The only changed item is `TestMigrationCorpus.test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`, and only in its docstring: the whole module is AST-equal with docstrings masked. Comments are not in the AST, so `_WEAKENING`'s regex strings are byte-unchanged.
  - `handoff.py`: added `_revocation_reply`; changed `revoke_artifact` only.
- **`test_migrations.py` is prose only.** The added lines do contain digits (2026-09-29, 104, 103, 63, 0127). They sit in a `#` comment inside `_WEAKENING = re.compile(` (between string literals) and in a docstring, and none is executable (the AST proof above). I read the mandate's "no digit" as "no digit in code". The maker's own brief suggested a sentence carrying 104 and 103.
- **Nothing reads these docstrings.**
  - `git grep -n -E '__doc__|getdoc|shortDescription' -- packages/spine/tests` finds only `test_capability_ledger.py:492`, which reads docstrings of symbols named in its ledger.
  - `git grep` for `triage\.handoff|test_migrations::|test_governed_handoff::` outside `exchange/` and `evals/records` finds no ledger naming these files.
- **Byte-identical paths.**
  - `git diff --quiet ce911f40 HEAD` exited 0 for:
    - the 12 SEALED paths in `tools/session.py:108-121`, plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md` and `CLAUDE.md`;
    - `db/migrations` (127 tracked files);
    - `packages/spine/api/console_api.py`, `packages/spine/worker.py`, `packages/spine/intake/worker.py`, `packages/spine/paging.py` and `packages/spine/triage/release.py`;
    - `ARCHITECTURE_MAP.md`.
  - The numstat above is the stronger proof, since it names only three paths.
- **Archmap.** `python3 -B tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` and exited 0.

### 3. The cure against PR-85
- **The record.** PR-85 (`claude-continuation-20260923/exchange/PRESUMED_RULINGS.md:1054`) says "Keep POST and exact request-replay response fields unchanged." PR-114 (:1317) rules door 4655's A3 a product defect against that sentence and says the cure must return "the original committed bytes".
- **The first response is unchanged, field by field.**
  - Before (ce911f40): `{"artifact_id": artifact_id, "request_id": body["request_id"], "revoked_at": when.isoformat(), "revoked_by": who, "already_recorded": False}`, where `when, who` come from `RETURNING revoked_at,revoked_by`.
  - After: `_revocation_reply(artifact_id, body["request_id"], when, who, False)` (:317), which builds `{"artifact_id": artifact_id, "request_id": request_id, "revoked_at": when.isoformat(), "revoked_by": who, "already_recorded": recorded}` (:283-284).
  - The keys, their order and the expressions are the same. The INSERT…RETURNING (:312-316) is untouched.
  - I also checked mechanically. A scratch comparison of `json.dumps` of the ce911f40 expression (copied from the diff) against `_revocation_reply(...)`, at microseconds 134850, 134851, 0 and 500000, printed `True` each time. The replay with `already_recorded` set to False was equal as well.
- **The replay now uses the same typed value and the same formatter.** It runs `SELECT to_jsonb(r),r.revoked_at` (:299), unpacks `row, when = replay` (:303), and returns `_revocation_reply(..., when, row["revoked_by"], True)` (:306). `revoked_by` is a `text NOT NULL` column (0127:132), so its text is the same either way.
- **Nothing is trimmed.** The formatter is `when.isoformat()` with no argument and no strip.
- **Both paths run in the same time zone, by reading.**
  - `_start` runs `SET LOCAL TIME ZONE 'UTC'` (:191). `revoke_artifact` calls `_start` at :293 inside `with conn.transaction(), conn.cursor() as cur:` (:292), and both the replay SELECT (:299) and the INSERT…RETURNING (:312-316) are inside that block.
  - `_connection` (:181-186) requires an idle autocommit connection, so `conn.transaction()` opens a real transaction block and the SET LOCAL holds to its end.
  - My runs cannot tell the SET LOCAL apart from the server default, because the test container's default zone is already UTC. The maker's red capture prints `tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')` for the test connection. See Could not verify.

### 4. Red then green, all runs by me
All runs used `SPINE_TEST_WORKER=4661`. `db_util` printed `spine-intake-test-pg-4661 10162`, and 5501 + 4661 = 10162.

**(a) At HEAD**
- **The new witness once (r1, started 11:22:11Z).** `Door 4655's A3, witnessed by maker 4660 on 2026-09-29. ... ok` / `Ran 1 test in 21.247s` / `OK`, exit 0.
- **The whole `GovernedHandoffCutBProducer` class (r2, 11:22:44Z).** 21 `... ok` lines, `Ran 21 tests in 21.668s` / `OK`, exit 0.

**(b) Red and green on the original witness**
- **ce911f40, in integrated-ce911f40, the original witness 40 times in one process (r3, 11:23:31Z).** Exit 1. Counts: `grep -c ' \.\.\. ok$'` gave 37, `... FAIL$` gave 3, `... ERROR$` gave 0. Summary: `Ran 40 tests in 28.231s` / `FAILED (failures=3)`. All three failed at `line 344 … self.assertEqual(repeated.json()['revoked_at'],revoked.json()['revoked_at'])`:
  ```
  AssertionError: '2026-09-29T11:23:52.99954+00:00' != '2026-09-29T11:23:52.999540+00:00'
  AssertionError: '2026-09-29T11:23:53.94232+00:00' != '2026-09-29T11:23:53.942320+00:00'
  AssertionError: '2026-09-29T11:23:57.75956+00:00' != '2026-09-29T11:23:57.759560+00:00'
  ```
- **HEAD, the original witness 40 times (r4, 11:24:14Z).** Exit 0: 40 ok, 0 FAIL, 0 ERROR. `Ran 40 tests in 27.692s` / `OK`. If the defect were still present, the chance of 0 failures in 40 would be 0.9^40 = 0.0148.

**The new witness's red: the maker's claim, read and not re-run**
- **The red run.** The maker's `red-witness.txt` shows a FAIL at line 379, `self.assertEqual({**replay.json(),'already_recorded':False},first.json(),(attempt,stored))`. Its `'revoked_at'` values are `'2026-09-29T11:03:53.13485+00:00'` against `'…134850+00:00'`, with context `(0, datetime.datetime(2026, 9, 29, 11, 3, 53, 134850, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')))`, then `Ran 1 test in 17.769s` / `FAILED (failures=1)`. In commit 1, line 379 is that assertion and line 377 is the first-response-against-stored assertion (checked with `git show 745217ce:… | grep -n`). So the capture fits the commit-1 test bytes with bound 60.
- **The sabotage run.** The maker's `sabotage-trim-first.txt` shows the witness FAIL at line 377 with `'2026-09-29T11:10:45.63194+00:00' != '…631940+00:00'`, ten runs of the original witness ok, then `Ran 11 tests in 35.239s` / `FAILED (failures=1)`.

### 5. Attack
**(a) No replay path still reaches `to_jsonb`'s `revoked_at` text.**
- `git grep -n revoked_at -- packages/spine/triage/handoff.py packages/spine/api` finds handoff.py:284, :299, :314 and :338 only, and nothing in `console_api.py`.
- The replay's only `revoked_at` is the typed `when`, and `row["revoked_at"]` is no longer read anywhere. :338 is `read_artifact`, the GET read.
- The route `console_handoff_revoke` (console_api.py:3524-3534) returns the dict as it is.

**(b) The witness cannot skip.**
- In the method span, `grep -n -i skip` finds only the docstring's words "never a skip".
- `asserts.py` counts 0 skip references and 0 decorators.
- Reaching the bound runs `self.fail('bound reached: 100 fictional revocations, none with trailing-zero microseconds')` (:384) after `for attempt in range(100):` (:367).

**(c) The first-response oracle is the right one for "unchanged".**
- `stored.astimezone(timezone.utc).isoformat()` is exactly the pre-cure construction of the first response. The instant comes from the test's own read of the stored row, independent of the product code.
- It catches a cure that trims the first response. According to the maker's sabotage capture, the old witness passed ten times against that sabotage.
- PR-85's own oracle, replay equal to first, is the third assertion. It compares against the first response's actual bytes, not a formula.
- One limit: the oracle deliberately pins the product's current POST format as the contract, which is what "Keep POST … unchanged" asks for.

**(d) The witness's leftover revocations do not disturb the other tests.**
- **Direct test (r6, HEAD, 11:25:41Z).** I ran the witness three times, then the whole class, all in one database. Exit 0: 24 ok, 0 FAIL or ERROR, `Ran 24 tests in 22.419s` / `OK`. Four witness runs' worth of leftover artifacts and revocations disturbed none of the other 20 methods.
- **The class twice in one process (r5, HEAD, 11:24:55Z).** Exit 1: 41 ok, 1 FAIL, `Ran 42 tests in 25.197s` / `FAILED (failures=1)`. The failure was `test_body_uuid_spelling_is_canonical_before_replay` at line 503: `AssertionError: 409 != 201 : {"detail":{"code":"request_conflict",…}}`.
- **Control at ce911f40, class twice (r7, 11:26:13Z).** Exit 1: 39 ok, 1 FAIL, `Ran 40 tests in 22.567s` / `FAILED (failures=1)`. It is the same test with the same 409.
- **The cause is older than this unit.** That test fixes `request_id = 'abcdefab-cdef-4abc-8def-abcdefabcdef'` (:494), so its second pass in one database replays against a different head (A2).

**(e) The `-v` output is harmless to the gate.**
- `-v` prints two lines: the method-name line, then `Door 4655's A3, witnessed by maker 4660 on 2026-09-29. ... ok`.
- The exit status and the summary line are unchanged.
- A `git grep` over `evals/`, `tools/` and `scripts/` found no tool that parses verbose lines; the only hits were two historical records under `evals/records`.
- There is a small hazard for anyone writing a record (A1).

### 6. The prose in test_migrations.py
- **104 re-derived with the module's own objects.** `from packages.spine.tests.test_migrations import strip_comments, MIGRATIONS` gave `127 migrations`, `stripped ALWAYS 104` and `stripped ENABLE RLS 63`. 0127's stripped text contains `ENABLE ALWAYS TRIGGER zz_eh_episode_mirrors`: True.
- **"The 103 above is the PR83 figure": true.** The same regex over the stripped `.sql` files at `ccd25e881783` gave `127 sql files at ccd25e881783; stripped ALWAYS 103`. `git diff --stat ccd25e881783 HEAD -- db/migrations` shows only 0127 changed. Both added sentences are true, and "ENABLE RLS stays 63" holds at HEAD.
- **Append-only.**
  - `git diff ce911f40 HEAD -- packages/spine/tests/test_migrations.py | grep -E '^-'` prints only the file header `--- a/packages/spine/tests/test_migrations.py`. The numstat is `8 0`.
  - The founder mark `⚑` is at line 557 at both revisions, and `git diff ce911f40 HEAD | grep -c '⚑'` gives 0.

### 7. The bypass question
`asserts.py` counts, per test method, the AST calls to `self.`/`case.` `assert*` and `fail`, at ce911f40 and at HEAD.
- **`test_governed_handoff.py`.**
  - Test methods: 74 → 75.
  - Assert and fail calls: 609 → 616.
  - Skip references: 0 → 0.
  - Decorators: 0 → 0.
  - The only method that differs is the new one: none → 7 (six asserts and one fail).
- **`test_migrations.py`.**
  - Test methods: 10 → 10.
  - Assert and fail calls: 34 → 34.
  - Skip references: 0 → 0.
  - Decorators: 0 → 0.
  - No method differs.

No check is weakened, skipped or given a bypass, and one check is added.

### 8. Trailers
`git log -1 --format=%B <c> | git interpret-trailers --parse` gave the same three lines for both commits, exit 0 each:
```
== 745217ce36f59aa25bbf58b09bfde3cc42e609c3
Landing-Basis: founder 2026-09-29 · PR114 replay-format cure and anchor prose under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
== 526a6e044020aeb84254167d63b5f49fa10cc170
Landing-Basis: founder 2026-09-29 · PR114 replay-format cure and anchor prose under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```
Both bodies name the maker: commit 1 says "Maker: 4660, Claude Opus 5.5." and commit 2 says "Made by maker 4660, Claude Opus 5.5, on the orchestrator's instruction…". Each commit's `git show --numstat` matches its Work manifest: 745217ce has 34/0, 8/0 and 12/7; 526a6e04 has 7/5.

### 9. Resource closure
- **Before my first run (11:20:12Z).** The filter `name=spine-intake-test-pg-4661` printed nothing.
  - Containers and their volumes: spine-scratch-pg (7a2a2eb6…), spine-intake-test-pg-1019 (892c55f8…), spine-intake-test-pg-732 (d8b0b02e…).
  - Volumes not attached to any container: 7e6cf19d…, 9cd26430…, b68ff35d…, d79c49f5….
- **After my last run (11:30:41Z).** The same filter printed nothing.
  - Containers now: spine-intake-test-pg-85 (volume 981a7729…, another worker's run), -1019 and -732.
  - spine-scratch-pg and its volume are gone. It was not mine and I never touched it.
  - The unattached volumes are the same four that existed before my first run, so none of mine remains.
  - The machine-wide count went from 7 to 7 with a different set of volumes, so the count alone proves nothing.
- I touched no other container and used no `pkill`, no `&` chain and no `cd`.

## BLOCKING
**None.**

## Advisory
- **A1. The `-v` output is not as the maker described it, and it carries a small hazard for records.**
  - The maker's report says `-v` "prints the witness's docstring first line instead of its method name". In fact it prints both, on two lines: the name line, then the docstring line, which carries the `... ok` verdict (r1 and r2 captures).
  - So a one-line grep for the method name plus `ok` will miss the verdict.
  - It is the only test method with a docstring in this module: an AST count found 1 of 75.
  - It is harmless to the gate, since the exit status and summary line are unchanged.
- **A2. `GovernedHandoffCutBProducer` cannot be run twice in one database, and this is older than the unit.**
  - `test_body_uuid_spelling_is_canonical_before_replay` fixes its request id (:494), so its second pass returns 409 `request_conflict`. This happened both at ce911f40 (r7) and at HEAD (r5).
  - Any future flake count should repeat single methods, as r3, r4 and r6 did, and never the whole class.
  - This is not caused by this unit, and the unit does not change it.
- **A3. Other read surfaces still format the same instant differently.** None of these is a replay, so all are outside PR-85 as ruled; whether to docket them is the orchestrator's decision.
  - The GET read's `revocation.at` (:338) is `to_jsonb` text. It still differs from the revoke response on trailing-zero instants, which is the maker's own observation, confirmed here by reading.
  - `read_artifact`, `read_handoffs`, `read_card_handoff` and `claim_handoff` run without `_start`'s `SET LOCAL TIME ZONE 'UTC'`. By reading (not run), their `to_jsonb` offsets follow the server's default zone. The test container's default is Etc/UTC, so no run here can show it.
  - The chain payload formats the instant a third way, with `spine.eh_time` (`YYYY-MM-DD"T"HH24:MI:SS.US"Z"`, 0127:255-256, used at :680).
- **A4. Two commit records for the orchestrator.**
  - Commit 1's body still says "the bound of 60 is reached with about 0.9**60 = 0.0018". Commit 2 supersedes it, append-only, which is right. Any pull-request body or docket line that summarises this unit should quote commit 2's 100 and 2.7e-5 (§3.15).
  - Both commits carry `Co-Authored-By: Claude Fable 5.1`, as the maker's brief set out, rather than the harness's `Claude Opus 5.5` line. The bodies name the maker as Claude Opus 5.5. This has the same shape as door 4655's A7.
- **A5. The maker's report shows a condensed hunk, not the diff's bytes.**
  - Its "The handoff.py hunk:" code block uses `...` for elided code. For example, the removed replay `return {...}` is three lines in the diff and one elided line in the report.
  - A record that quotes "the hunk" should quote `git diff ce911f40 HEAD -- packages/spine/triage/handoff.py`, not the report. This is §8's compressed-quotation class.

## Could not verify
- **The new witness's RED on pre-cure code.** I did not re-run it, following the brief's method. The maker's `red-witness.txt` is the maker's claim, and its line numbers fit the commit-1 test bytes with bound 60. No capture exists of the bound-100 bytes going red. By reading, the only differences are the docstring, the loop bound and the fail message.
- **The maker's trim-first sabotage.** I read its capture but did not re-run it.
- **How many attempts my green witness runs needed.** The witness prints nothing on success. As a cross-check, r4's 0 of 40 on the original witness at HEAD would happen with probability 0.0148 if the defect were still present.
- **Whether `SET LOCAL TIME ZONE 'UTC'` is what puts both paths in UTC.** The container's default zone is already Etc/UTC, so my runs cannot tell the two apart. The claim rests on reading handoff.py:191 and :292-316.
- **psycopg's loader internals.** I did not read psycopg's source. My argument is the symmetry of the two paths (same prefix, same transaction).
- **Whether microseconds are uniformly distributed.** The arithmetic assumes it. My 3 of 40 is consistent with it, but I did not test the distribution.
- **Suites I did not run, because my mandate does not name them:** `test_migrations`, `test_tenancy_guard`, `test_suite_integrity`, the other classes of `test_governed_handoff`, the whole module, and the full oracle. The maker's green summary lines for these remain the maker's claims.
- **The remote.** `ls-remote` shows the branch is absent there. I made no pull-request query to GitHub.
- **Door 4655's counts and PR-114's text.** I read them as the record's claims and did not re-derive door 4655's measurements.

SAFE
