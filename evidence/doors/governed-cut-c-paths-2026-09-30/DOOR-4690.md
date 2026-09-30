*Saved by the orchestrator from door 4690's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4690: maker 4686's five path witnesses for the Cut C performer (door 4678 A4; PR-125 (3))

I am DOOR 4690 (Claude Opus 5.5). My definition pins xhigh effort; the founder asked for high, and I ran as defined. I built none of this and spawned no agents. The harness refuses a sub-agent's report file, so this message is the whole report.

**The result in short:**
- Every σ the maker names turns its witness red at the assertion the docstring names, as a FAIL, on my own scratch worktree.
- Each witness also catches one different sabotage of my own.
- Journey 1 and the living loop stayed green under all 13 σ. That is the E\* pair only.
- Nothing blocks. Three probes found weak spots, all advisory:
  - P-W1 goes red as an ERROR, not a FAIL, when the count is taken but the row is not corrected.
  - P-W5 does not catch the loss of the fence check's artifact clause.
  - P-W3's "one commit" assertion is the guard's property; no σ of the performer can reach that assertion alone.

## Basis
- **Tip check (first command).** `git -C ".../gh-cut-c-paths-4686" rev-parse HEAD` printed `1be34465a26686865a02027b66069b2bfc4de706`, and `status --porcelain` printed 0 lines. At closure it was the same tip, still with 0 lines.
- **Scratch worktree:** `…/scratchpad/4690/wt`, detached at `1be34465`, made by `worktree add --detach` from the platform-landing checkout and later removed.
- **Worker and container:** worker 4690, container `spine-intake-test-pg-4690`, port 5501+4690 = 10191.
- **Read:**
  - maker 4686's `REPORT.md`, its brief, its σ diffs and its logs;
  - door 4678's report ("The maker's own disclosures", A4) and its `drive_4678.py`;
  - `handoff.py` (`_record`, `_recover`, `_enter`, `_uncertain`, `_unless_idle`, `_isolated`, and `sweep`'s R7 docstring) and `worker.py::_handoff`;
  - TC (rows U1:24, U5:29, U7:31, S1:52, S3:54, S5a:58, S5b:59) and contract 4650 §4–§6;
  - PR-119 A5 (`PRESUMED_RULINGS.md`:1360) and PR-125;
  - plan v2's C.2 (`investigations/governed-cut-c-PLAN-v2-4656.md`:357–365, :442);
  - `TESTING_DOCTRINE.md` whole, and THE_HANDOFF §3.14–§3.20, §8 and §8.8.
- **The void logs.** The maker's report cites the re-run σ5 logs, not the void ones:
  - it cites `w5_witness.log` `Ran 1 test in 17.212s`, journey 1 19.888 s and living loop 34.034 s;
  - the void set was 16.631 s, 19.594 s, and 34.931 s `FAILED (errors=2)`, with two `socket.gaierror` lines in `VOID_w5_living_loop.log`.
- **Network:** I saw no network failure, and no run of mine was re-run.

## 1. Shape
- **One path changed.** `git diff --numstat 276fde73 HEAD` → `301	0	packages/spine/tests/test_governed_handoff_races.py`, and nothing else. This is the whole-tree numstat, so the sealed set, every product path and `exchange/` are byte-identical. `handoff.py` has sha256 `48521c0fd316aa80…` at both `276fde73` and `1be34465`.
- **One hunk, additions only, after the last line.**
  - `diff -U0` shows one hunk, `@@ -2025,0 +2026,301 @@`.
  - `grep -c '^-[^-]'` → 0.
  - The base file has 2025 lines; HEAD's has 2326.
  - `head -n 2025` of HEAD's blob hashes to `a80c06197bfccb37…`, the base blob's own sha256. So no existing class, fixture, apparatus or method moved.
  - HEAD's file hashes to `c88026d277a6e07d`, as the maker reports. HEAD's parent is `276fde73`.
- **Trailers and manifest.** `interpret-trailers --parse` prints four lines:
  - `Landing-Basis: founder 2026-09-29 · PR125 Cut C path witnesses under live continuation`
  - `Claude-Session: 1aea38f1-…`
  - `Co-Authored-By: Claude Fable 5.1`
  - `Co-Authored-By: Claude Opus 5.5` (the disclosed fourth).

  The `Work manifest:` line equals `git show --numstat --format='' HEAD`. The tree is `e622792027cc3dce…`.
- **Forbidden constructs.** Over the appended section I grepped for `skip|SkipTest|expectedFailure|DISABLE|session_replication_role|ALTER TABLE|faketime|freeze|clock_override|acceptance_|while |sleep`. It hit only prose: R:2038 ("no skip; no clock override") and R:2053 ("while the connection").
  - No `acceptance_` method exists.
  - Every wait is `gh.cutc_leases_expired`, which is bounded at 25 s and ends in `self.fail` via `cutc_until` (`test_governed_handoff.py`:3349, :3366).
  - The new imports shadow nothing: a grep of lines 1–2025 for `datetime|timedelta|dataclasses|UUID` printed nothing.

## 2. GREEN, re-run by me
All runs were sequential, on one container, from the scratch root, as `SPINE_TEST_WORKER=4690 python3 -B -m unittest -v packages.spine.tests.<m>`.
```
class run 1       rc=0 wall=49s  | Ran 5 tests in 48.458s | OK
class run 2       rc=0 wall=50s  | Ran 5 tests in 49.148s | OK
class run 3       rc=0 wall=57s  | Ran 5 tests in 56.484s | OK
races (whole)     rc=0 wall=446s | Ran 47 tests in 444.822s | OK
living_loop       rc=0 wall=46s  | Ran 20 tests in 45.032s | OK
journey_1         rc=0 wall=23s  | Ran 1 test in 21.839s | OK
suite_integrity   rc=0 wall=40s  | Ran 6 tests in 39.878s | OK
archmap           rc=0 wall=6s   | Ran 13 tests in 5.476s | OK
archmap --check   rc=0 wall=1s   | archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```
- `grep -cE '^(FAIL|ERROR):'` → 0 in every log.
- All three class runs show 5 `... ok`. In the races log, all 47 tests are ok; one test's `ok` sits on its own line after a logged warning (E-W7b).
- There was no flake in the three class runs.

## 3. σ, applied by me
Each σ was one exact replacement in `handoff.py` on the scratch tree (script `…/4690/sigma.py`), and `-U0` showed one hunk each time. After every σ the runner printed `restored <σ>: diff_quiet_rc=0 porcelain_lines=0`.

The E\* column is **journey 1 and the living loop only**; the other 198 E\* tests were not run.

"R:n" is line n of the committed races module.

| σ | hunk | witness run | RED (all FAIL unless marked) | journey 1 | living loop |
|---|---|---|---|---|---|
| m1 (maker) `earlier < origin`→`>` | `@@ -1056 +1056 @@` | `Ran 1 test in 17.436s` FAILED (failures=1) | R:2145 `AssertionError: 0 != 1` (origin_corrected 0, failures []) — the named assertion | `Ran 1 test in 21.416s` OK | `Ran 20 tests in 35.395s` OK |
| **d1 (mine)** S1's due `+ '60 seconds'`→`'61 seconds'` | `@@ -1058 +1058 @@` | `Ran 1 test in 17.601s` FAILED (failures=1) | R:2145 `0 != 1`, failures `[{…, 'error': 'CheckViolation'}]`: the guard refused the UPDATE at statement time, so nothing was counted — **caught** | `Ran 1 test in 23.281s` OK | `Ran 20 tests in 38.879s` OK |
| d1x (mine, row-read probe) S1's UPDATE → `pass`, count kept | `@@ -1057,3 +1057 @@` | `Ran 1 test in 16.412s` **FAILED (errors=1)** | **ERROR** at R:2147 `TypeError: fromisoformat: argument must be str` — see A1 | `Ran 1 test in 20.153s` OK | `Ran 20 tests in 32.333s` OK |
| m2 (maker) drop `_uncertain(…"callback_error")` | `@@ -1291 +1290,0 @@` | `Ran 1 test in 21.643s` FAILED (failures=1) | R:2188 `Lists differ: [(0, 'prepared', None, None, None, 'claimed', 1, 1)] != [(0, 'prepared', None, 'callback_error', None, 'reconcile', 1, 1)]` — named | `Ran 1 test in 22.759s` OK | `Ran 20 tests in 35.568s` OK |
| **d2 (mine)** `raise _CallbackError(…) from exc`→`raise` (the callback's error escapes) | `@@ -1273 +1273 @@` | `Ran 1 test in 17.456s` FAILED (failures=1) | R:2185 `Lists differ: [] != [{…, 'error': 'RuntimeError'}]`, beat `errors` `{'emergency_handoff': 'RuntimeError: fictional fault inside the callback'}` — **caught** (its named mode "escapes the organ") | `Ran 1 test in 20.908s` OK | `Ran 20 tests in 34.224s` OK |
| m3 (maker) the close UPDATE → `pass` | `@@ -1105,2 +1105 @@` | `Ran 1 test in 27.234s` FAILED (failures=1) | R:2234 `Tuples differ: ([(0, 'prepared', None, 'callback_error', None, [21 chars]True) != ([(0, 'observed', 'accepted', …` with failures [CheckViolation] — named | `Ran 1 test in 22.238s` OK | `Ran 20 tests in 34.834s` OK |
| **d3 (mine)** `cur.execute("COMMIT"); cur.execute("BEGIN")` inserted before the close (two commits) | `@@ -1104,0 +1105 @@` | `Ran 1 test in 27.088s` FAILED (failures=1) | R:2234, the same Tuples differ, failures [CheckViolation]: the guard refused the first COMMIT — **caught**, but not at R:2239 (see A3) | `Ran 1 test in 20.232s` OK | `Ran 20 tests in 36.067s` OK |
| m4 (maker) `!= "eh_attempt_immutable"`→`==` | `@@ -1308 +1308 @@` | `Ran 1 test in 18.384s` FAILED (failures=1) | R:2272 `no logs of level WARNING or higher triggered on packages.spine.triage.handoff` — named | `Ran 1 test in 20.622s` OK | `Ran 20 tests in 39.160s` OK |
| m4p (maker σ′) `_unless_idle` closes any open conn | `@@ -973 +973 @@` | `Ran 1 test in 18.184s` FAILED (failures=1) | R:2274 `OperationalError('the connection closed during the emergency_handoff organ') is not an instance of <class 'dict'>` — named | `Ran 1 test in 21.666s` OK | `Ran 20 tests in 36.422s` OK |
| **d4 (mine)** `_enter`'s `if not body_done or (exc.sqlstate and not conn.closed):`→`if not body_done or not conn.closed:` (a live no-sqlstate error read as a certain rollback) | `@@ -1295 +1295 @@` | `Ran 1 test in 17.895s` FAILED (failures=1) | R:2272 no WARNING logs — **caught** | `Ran 1 test in 20.750s` OK | `Ran 20 tests in 32.873s` OK |
| m5 (maker) the check's `_fail("store_refused", …)`→`pass` | `@@ -1255 +1255 @@` | `Ran 1 test in 16.781s` FAILED (failures=1) | R:2318 `{'lookup': 1, 'accept': 1} != {'lookup': 0, 'accept': 0}` — named | `Ran 1 test in 19.597s` OK | `Ran 20 tests in 33.002s` OK |
| **d5 (mine)** drop the check's contact clause | `@@ -1253 +1252,0 @@` | `Ran 1 test in 16.567s` FAILED (failures=1) | R:2318, the same — **caught** | `Ran 1 test in 20.474s` OK | `Ran 20 tests in 34.544s` OK |
| d5x (mine, narrowness probe) drop the check's artifact id/sha clause | `@@ -1250,3 +1250 @@` | `Ran 1 test in 28.073s` **OK** | **not caught** — see A2 | `Ran 1 test in 19.851s` OK | `Ran 20 tests in 32.884s` OK |

- **The maker's σs.** All six maker σs reproduce its RED lines, at the same R lines with the same messages. Each is an assertion of the witness, not a fixture and not another test.
- **My σs.** Each of the five required σs of mine (d1–d5) is caught as a FAIL. The two extra probes (d1x, d5x) are the advisories below.

## 4. Specified, or only what the code happens to do
- **P-W1 enforces TC S1 (TC:52).** It asserts `origin_at == early`, `first_due_at == early+60 s`, one `origin_corrected`, and a second beat that writes nothing. Those rest on:
  - "New origin is strictly earlier, never later"
  - "New due is new_origin+60s"
  - "No-op repeat is empty"
  - and contract §6 (contract:108): "first-attempt deadline 60s from correlated callback staging.created_at".

  All of that is specified.
- **P-W2 enforces TC U1 (TC:24) and U5 (TC:29).** It asserts `reconcile`, P true, cause `callback_error`, zero receipts, and one call. After the lease it asserts one receipt at generation 2. Those rest on:
  - U1: "callback throws … outbox reconcile; P=true … No next contact or accept. Only same-ID real lookup/recovery follows";
  - U5: "same ID/index; new claimed generation";
  - contract §5 C (contract:93): "Callback uncertainty rolls back only this outcome transaction";
  - R7's "one per `callback_error`".

  It does not assert U1's "No lookup-array item" or "phase stays queued". Those are omissions, not unspecified assertions.
- **P-W3 enforces U7 (TC:31) and S3 (TC:54), and contract §5 D (contract:94).**
  - U7: "First known outcome emits outcome_observed. If a prior P obligation thereby closes, a second recovery_completed follows in the same transaction."
  - S3: "r+1 outcome_observed … r+2 recovery_completed … clears recovery_pending … All writes/proofs commit or roll back together."
  - Contract §5 D: "Recovery uses lookup … no new accept call".
  - Plan v2:442 names this row "U7 / S3".
- **P-W3's row: the maker is right.** The pair it witnesses is S3's.
  - S5a (TC:58) needs a receipt "already immutable" while P is still open, and requires "No second outcome_observed".
  - `_recover` cannot be handed such an attempt. Its row read requires `o.state IN ('claimed','reconcile')` (handoff.py:1078), and 0127:1751 refuses an `observed` attempt whose outbox is not `observed`/`cancelled`.
  - So the comment at `handoff.py`:1104, "S5a: the known outcome and the close of its recovery, one commit", mislabels the branch. That is a records finding for the orchestrator (A4).
- **P-W3's "one commit".**
  - **What equal `created_at` proves.** Equal values are necessary for one transaction: `now()` is transaction start (0096:9). They are sufficient only by timing. Two transactions on one connection share a microsecond only if the second's BEGIN lands inside the same microsecond as the first's, and each move runs about fifteen statements of prelude (PRE, ROWS). By timing that is implausible; it is not a proof.
  - **The structural proof is the guard's.** The deferred `zz_eh_exact_transition` (0127:1913 ff.) runs `eh_validate_capture`, which at 0127:1730–1732 refuses `eh_recovery_consistency` whenever `recovery_pending` disagrees with the existence of a reconcile row. My d3 split was refused at its first COMMIT (CheckViolation). So once the witness sees the attempt observed and accepted with P false and `failures == []`, one commit is already implied.
  - **A sounder direct read without editing product code:** the module's own `CutCWatch.cutc_at_commit(seen)` (R:294–325). It sees the statements of each COMMIT, so the witness can assert that the COMMIT carrying the `lookup_observations||` append also carries `SET recovery_pending=false`.
  - **`xmin` is unsound, as the maker says.** The beat's chain organ runs `fold_staging` (worker.py:1235), which rewrites staging rows (fold.py:466, :492).
- **P-W4 enforces PR-119 A5 (PRESUMED_RULINGS.md:1360).** "A refusal `eh_attempt_immutable` proves the fence committed (log one line of record ids; nothing more) … Never a second accept". The witness asserts exactly one log line naming the attempt, no failure, the connection still open, one accept, and no call on a second beat. The open connection is the converse of PR-125 R6. All of this is specified.
- **P-W5 enforces contract §5 C (contract:93) and plan v2's C.2 (plan:357–363).**
  - Contract §5 C: "re-read every guard … Perform authoritative fake lookup before accept".
  - Plan v2 C.2 puts "request vs capability" before `lk = fake.lookup(…)`, so "zero lookups" is specified by the plan, not merely what the code does.
  - The `failures` entry rests on PR-119 A4 and R7.

## 5. The counts, against R7 (handoff.py:1438–1477) and the code
- **`origin_corrected`** (R7 :1461 "S1 origin corrections written"; incremented at :1060, after the UPDATE).
  - d1 confirms R7's preamble (:1438–1441), "taken when its statement ran": a statement-time guard refusal left it at 0.
  - The witness pairs the count with the row read-back. With the count kept and the row not written (d1x), the witness errors (A1).
- **`failures`** (R7 :1471–1474).
  - P-W2's `'RuntimeError'` is the callback's own type name: `_CallbackError(type(exc).__name__)` at :1273, appended as `str(exc)` at :1292, per "one per `callback_error`".
  - P-W5's `'HandoffRefused'` comes from `_isolated`'s last arm (:1400): `store_refused` is not in `_MOVED`, per "one per row move that raised any other refusal".
  - P-W1's second beat, P-W3 and P-W4 assert `[]`.
- **Fake calls.** Lookup and accept counts are the fake's instance calls (`cutc_counting`) and the store's `calls`, not organ counts.
- All count assertions match R7's definitions.

## 6. The apparatus
- **What `CutCLiveAckLoss` (R:2049–2068) does.**
  - It resets `seen` at BEGIN.
  - On the first COMMIT whose `seen` satisfies `cutc_lose`, it sets `fired`, forwards the COMMIT through `super()._exec_command` (which sends it and reads the result), then raises a no-sqlstate `OperationalError`.
  - It forwards everything else and does nothing more; its behaviour is identical to door 4678's `LiveAckLoss`.
- **The state it leaves is consistent.** psycopg 3.3.4's `_commit_gen` (transaction.py:133–140) pops the transaction bookkeeping and marks it COMMITTED before sending COMMIT. So after the raise, psycopg has no open transaction and libpq is IDLE, which `_unless_idle` must leave open. σ′ (m4p) shows the witness refuses a close.
- **It can fire only on the fence's transaction.** The predicate (R:2270) keys on `eh_validate_entry`, and the only executed text carrying it is `handoff.py`:1264 (:1230 is a docstring). `fired` limits it to once.
- **Real psycopg.** A transport failure marks the pgconn BAD, and `closed` is `pgconn.status == BAD` (`_connection_base.py`:165–167). So a real lost acknowledgment arrives closed. "COMMIT read, error raised, connection OK" is a constructed state: exactly the one PR-119 A5 specifies, and one libpq does not reach by itself (A5; disclosed by the maker).
- **P-W5's patch reaches the call.** `_enter` calls the module global `load_authority` (handoff.py:1232, its only product call). `patch.object(handoff, 'load_authority', …)` (R:2315) rebinds that global. d5 proves the reach: with the contact clause gone, the same construction looks up and accepts.
- **The patched authority is one the real function can never return.** It keeps the real `artifact_sha256` and changes `contacts`. The real function computes that sha over the canonical snapshot, which includes `contacts` (:487), and returns contacts from that same snapshot (:521). `dataclasses.replace` re-runs `__post_init__` with the real `_MINT`. So the witness is not weaker than it reads; it witnesses a defence-in-depth branch that is unreachable in production, as its docstring says.

## 7. Privacy and the register
- `pii.non_fictional_pii` over each appended line → `[]`, and over the whole section → `[]`.
- The only phone-shaped token is `555-0199` (R:2314), inside the 555-01xx range.
- An email/URL/domain grep printed nothing (rc 1).
- The literals are fictional labels (`fictional-paths-w1…w5`, `fictional-other-desk`), and there is no real name.

## 8. Runtime and shard
- **The races module at the tip:** `Ran 47 tests in 444.822s` locally.
  - The maker measured 378.929 s on the same bytes (`c88026d2…`); the cause of the difference is not established.
  - The class alone took 48.458 / 49.148 / 56.484 s.
  - The base figure, 339.736 s with 42 tests, is maker 4680's and I did not re-measure it.
- **Shards:** `partition(discover(), 6)`, imported read-only, gives 153 modules in sizes `[26, 26, 26, 25, 25, 25]`, with races in shard 1 and `test_governed_handoff` in shard 6.
  - At the base (`git archive 276fde73 packages/spine/tests` with `SPINE_TESTS_ROOT`) the result is identical.
  - Shards are equal: True. Modules that changed shard: `[]`.

## BLOCKING
**None.**

## Advisory
- **A1. P-W1 reports one form of its own named failure as an ERROR, not a FAIL.**
  - Under d1x (S1 counted, row not written), the row stays `discovery_only` with `first_due_at` null, which is exactly the "no due time" failure its docstring names.
  - The witness raises `TypeError: fromisoformat: argument must be str` at R:2147, inside the second assertion's own arguments (`Ran 1 test in 16.412s`, FAILED (errors=1)).
  - R7's preamble makes this realistic: a COMMIT refused after the statement ran leaves the count at 1 with the row uncorrected.
  - It cannot pass under this σ, so it is not a false instrument, but the red reads as a test bug.
  - The cure is test-only: compare the raw column, or guard the parse (`after['first_due_at'] and datetime.fromisoformat(…)`), so the assertion itself fails.
- **A2. P-W5 is narrow: it witnesses one of the fence check's four clauses.**
  - Its construction varies only `contacts`.
  - d5x (drop the artifact id/sha clause, `@@ -1250,3 +1250 @@`) left it `OK`, and the E\* pair was green too.
  - The index-bound and raw-hash clauses were not probed.
  - All four clauses are defence in depth that is unreachable in production by reading (§6). A second construction, for example a skewed `artifact_sha256`, would cover the artifact clause.
- **A3. P-W3's "in one commit" is the guard's property, and R:2239 cannot be reddened by any σ of `handoff.py`.**
  - d3's split into two commits was refused by 0127's deferred check (0127:1730–1732), and the red came at R:2234.
  - The `created_at` equality is corroboration by timing (§4).
  - The docstring should name the guard as the basis, or read one commit directly through `CutCWatch.cutc_at_commit` (§4).
- **A4. Records: `_recover`'s comment at `handoff.py`:1104 calls its close "S5a".**
  - TC's rows (U7:31, S3:54) and plan v2:442 ("U7 / S3") make it S3's pair.
  - S5a (TC:58) is unreachable through `_recover` (§4).
  - The same label appears in the maker's brief and in door 4678's D9 line.
  - This is the orchestrator's to correct; the witness's docstring already says it rightly.
- **A5. P-W4's state is constructed.**
  - "COMMIT read, then a no-sqlstate error on an open, IDLE connection" is PR-119 A5's specified case.
  - Real libpq reaches a lost acknowledgment as a closed connection (§6).
  - The witness proves the branch behaves as ruled, not that production reaches it.
- **A6. The E\* column covers journey 1 and the living loop only.** Under all 13 σ both stayed green. The other 198 E\* tests were not run, so "the only refuser" holds against that pair alone.

## Could not verify
- The full E\* set of 200 under any σ.
- Whether any committed test outside the E\* pair refuses d5x, or the index-bound and raw-hash clauses.
- The constraint name behind the `CheckViolation` under m3, d3 and d1: only the type name was recorded. By reading, m3 and d3 are `eh_recovery_consistency` (0127:1730–1732); d1's name I did not establish.
- Whether libpq can ever produce P-W4's state by itself: not constructed; by reading, it cannot.
- CI/Linux times, and the base races module time (not re-measured).
- `check_landing.py` on the commit: not run.
- Why my races run (444.822 s) differs from the maker's (378.929 s).

Closure (02:10 IST, from `date`):
- `docker ps -a --filter name=spine-intake-test-pg-4690 -q` → 0 lines, and no runner process of mine remains.
- The scratch worktree was clean at `1be34465` (0 porcelain lines, diff quiet rc 0). `worktree remove --force` → rc 0, the path is gone, and `worktree list` shows 0 matches.
- **Volumes, by id:** all six pre-state ids are present, and one new id, `36101579…`, belongs to `spine-intake-test-pg-4691`, another worker's live container created 02:07:53 IST, which I did not touch.
- The maker's worktree is untouched, at `1be34465`, clean.
- Scratch evidence is in `…/scratchpad/4690/` (`run.py`, `sigma.py`, `green/`, `sigma/`, the partition JSONs, `base_tree/`, the volume lists).

SAFE
