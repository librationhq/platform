*Saved by the orchestrator from maker 4787's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4787 — OV-1-B: I built "the flood queue is never deleted from" (ruling 160) on maker 4770's witnesses

**Clock** (`date`, IST): briefs read 02:30:48 on Thu 1 Oct 2026; closure 03:54:02.

**Model.** I ran as Claude Opus 5.5 at the effort my definition pins (extra-high). I cannot read that setting back from inside the run. The founder asked for high.

**What I did not do.** I spawned no agents. I did not push, as my unit brief says, and I landed nothing. I did not write a report file.

## Summary

**The unit now does this.** As the runtime's role `spine_app`, a drained queue row is finished rather than deleted:
- it is marked, its words are removed, and it is linked to the report it became, all in the transfer's own transaction;
- every reader of the queue reads only the active set;
- the store refuses any change to a finished row, and refuses at commit a finish that has no report and no dead letter;
- a missing permission is loud, and is never filed as poison.

**Branch.** `claude/ov1-never-deleted-build-4787` in W2's object store. It is **not pushed**, so no sha has been pushed. Local tip `985fec6261d7caeb23a35f2f5d65fd6588fa0039`, tree `ec0dc36c633d1bcb6b140ceed7a406f4d9d0f122`.

**Commits**, on the base `0a948bfb`:

| # | sha | subject |
|---|---|---|
| 1 | `68bc592a` | feat: the flood queue is never deleted from — a drained row is marked and its words removed, and the runtime's role drains it (ruling 160) |
| 2 | `f033a8c0` | test: seven incumbent queue reads count ACTIVE rows, not present rows — a drained row is finished, not deleted (ruling 160) |
| 3 | `687089c3` | test: test_migrations' ENABLE ALWAYS anchor 106 → 108 — 0129's two queue triggers (ruling 160) |
| 4 | `c0247501` | test: test_migrations' ALLOWED_WEAKENINGS gains 0129's three DROP INDEX — the queue's indexes re-created partial on the active set (ruling 160) |
| 5 | `eb1f75f5` | test: test_tenant_coherence's pins — governed edges 53 → 54, internal RI triggers 456 → 460 — 0129's one composite FK (ruling 160) |
| 6 | `8bf8c4cf` | chore: ARCHITECTURE_MAP.md regenerated |
| 7 | `985fec62` | chore: 0129 and damper.py tag their two deliberate ceilings with `ponytail:` — comments only (ruling 160) |

**Files changed.** Line counts and +/− are from `git diff --numstat 0a948bfb HEAD`; digests are `git show HEAD:<f> | shasum -a 256`, first 16 hex.

| file | lines at tip | +/− | sha256 (16 hex) |
|---|---|---|---|
| `db/migrations/0129_the_flood_queue_is_never_deleted_from.sql` | 157 | +157 −0 | `5a07b8ebae0a027d` |
| `packages/spine/intake/damper.py` | 1485 | +107 −31 | `1d932d7914268b1c` |
| `packages/spine/intake/worker.py` | 272 | +18 −13 | `4088d6f27159c485` |
| `packages/spine/tests/test_console.py` | 2339 | +8 −0 | `ddbc5490cdeb7c3c` |
| `packages/spine/tests/test_damper.py` | 2265 | +24 −9 | `5b63d23b768934ef` |
| `packages/spine/tests/test_drain_worker.py` | 848 | +18 −4 | `c7baabc13a5f3715` |
| `packages/spine/tests/test_migrations.py` | 2002 | +35 −1 | `88bbd9c8f0221f22` |
| `packages/spine/tests/test_tenant_coherence.py` | 555 | +15 −4 | `c0c0f3857b782671` |
| `ARCHITECTURE_MAP.md` | 1618 | +3 −2 | `22b3014dc886b0fb` |

**Revert.** The six commits go together; an instrument move reverted without 0129 is red. Command: `git revert --no-edit 0a948bfb66e84bd4cf52710f92215afc83a19bee..985fec6261d7caeb23a35f2f5d65fd6588fa0039`. Before any landing, the branch can simply be dropped.

## Basis

**Base.** Maker 4770's tip `0a948bfb66e84bd4cf52710f92215afc83a19bee`, which sits on r17 `d3c31be4`.
- Worktree added exactly as briefed; the add printed "HEAD is now at 0a948bfb6".
- Every run printed `packages.__file__=/Users/deepankerseth/Work/.libration-platform-worktrees/ov1-never-deleted-build-4787/packages/__init__.py`.

**Read whole:**
- both briefs;
- the plan (C: `investigations/ov1-ov2-flood-queue-PLAN-INV-4754/PLAN.md`) and door 4761's report;
- maker 4770's brief and report, and its scratch: the probe diff, the probe migration, `sigma_4770.py`, `run_4770.py`, the partition script;
- ruling 160 and the hand's reading, and rulings 172–174 (in C's `exchange/RULINGS_2026-09-30.md`);
- `THE_HANDOFF.md` §2, §3 and §8 (with §8.8), `TESTING_DOCTRINE.md` whole, `STANDING_AUTHORITY.md` rules 34–38.

**Verified before designing:**
1. The witnesses were red at my base, on my run: `Ran 8 tests in 113.362s` / `FAILED (failures=4, errors=4)`. This matches 4770's red at its commit.
2. None of my nine files is among `tools/stranger_sources.json`'s bound files (grep count 0 for each), so ruling 123 does not arise.
3. Nothing sealed and nothing canon is touched. `check_landing`'s sealed-set check is clean.
4. One consequence of the new FK was checked by hand. The only `TRUNCATE spine.reports` in the tree is `TRUNCATE spine.reports CASCADE` (`test_schema_immutability:336`), which must succeed. CASCADE now also truncates the queue, and no row trigger fires on TRUNCATE; the module is green.
5. Tests that `DELETE FROM spine.reports` while a finished row names a report would be refused by the FK (NO ACTION). I ran every module that deletes reports and touches the queue (`test_console`, `test_console_quarantine`, `test_damper`, `test_drain_worker`); all are green.

**Facts in my briefs or the plan that I found wrong or moved:**
1. **The ALWAYS anchor moves 106 → 108, not the plan's 107.** A1 is a second ALWAYS trigger. 4770 found this; I measured it by the test's own rule: base 128 migrations / ALWAYS 106 / RLS 64; tip 129 / 108 / 64.
2. **W1 is not dependably blind to the backlog sabotage (s12).** Door 4761's S2 note and 4770's s12 row say W1 stays green under it. On my bytes W1 went red at its next-POST leg: `AssertionError: Tuples differ: (200, 'queued') != (200, 'admitted')`.
   - The door's arithmetic ("landed 2 + queued 2 < 20") assumes the whole fill has left the window.
   - But W1's wait ends when the *first* fill report leaves the window (headroom > 0), so most of the fill still counts as landed.
   - W1's refusal of s12 is therefore timing-dependent; W2(e) is its deterministic witness.
3. **s01 and s03 show different shapes than on 4770's probe:**
   - s01 is red at the same assertion, but `(9, 0, 59.57…)` rather than `(3, 0, …)`: without the finish, the beat re-claims the same rows until the window fills.
   - s03 is an ERROR on my bytes, not a FAIL (see The witnesses).
4. **The shard margin.** The brief says 5,836 bytes before my moves. After them it is **5,300**: `test_damper` 126,047 bytes against `test_console` 131,347 (+1,076 and +540 from my commits). The partition is unchanged.
5. **A tripwire the plan did not name.** `test_damper.test_claim_order_matches_the_law` reads **0010's** `CREATE INDEX intake_overflow_claim_by_channel` text, but the live claim index is now **0129's** re-creation. I measured the gap with an extra sabotage (below): only the plan test refuses a drift in 0129's expression.
6. **A4's line numbers** re-derived at my base as `damper.py` 914–923, 955–959, 994, 1170–1181 and `test_console.py` 1005–1011. They match the brief.
7. **Trailer.** The standing brief names two Co-Authored-By lines and my unit brief names one (Opus). I followed the unit brief, as 4770 did.
8. **EM-2 is not in my base.** `git merge-base --is-ancestor ef3c77bd HEAD` exited 1. EM-2's `damper.py` hunks (the imports, `priority_of`, `submit_report`: old lines 74–897) and mine (136, 515–557, 921 and on) do not overlap by line range. I did not attempt a merge; that is integration's.

## What was built

**`db/migrations/0129_the_flood_queue_is_never_deleted_from.sql`** (plan §1.1, §1.3, §1.4). It is numbered 0129 on this branch as the brief directs; its final number is integration's. It contains:
- `report_id uuid`, with a composite FK `intake_overflow_finished_names_its_report` on (tenant_id, report_id) into `spine.reports`;
- the CHECK `intake_overflow_a_finished_row_holds_no_words`;
- a BEFORE UPDATE guard, `intake_overflow_finished_is_final`, ENABLE ALWAYS, raising the plan's sentence;
- **A1**, built as the hand decided:
  - a constraint trigger `intake_overflow_reportless_finish_is_a_dead_letter`, `AFTER INSERT OR UPDATE`, `DEFERRABLE INITIALLY DEFERRED`, `WHEN (NEW.drained_at IS NOT NULL AND NEW.report_id IS NULL)`, ENABLE ALWAYS;
  - at commit it requires an **open** dead letter with `staging_row->>'overflow_id'` equal to the row, so 0110's partial index serves the lookup;
- the three queue indexes dropped and re-created under their own names, each partial on `drained_at IS NULL`.

The header carries:
- the scrub census (A6): the content keys are an unsalted `intake_meta` digest keyed by tenant × channel × digest, never by queue row, written only below the cap and not for tripwire-held text, expiring 60 s after their last hit and swept by every tick — so they are not the queue's to scrub;
- the A1 consequences;
- the deploy line (A2): stop the intake worker AND every API process before applying the migration, and start both on the new code, because an old arrival path counts finished rows as backlog;
- that the dead letter's copy of the words survives a re-admission (A5): pre-existing, and not this unit's;
- that nothing here decides whether or when a finished row is removed. I wrote nowhere that finished rows are kept forever.

**`packages/spine/intake/damper.py`** (plan §1.2):
- **`_FINISH_SQL`**, the one definition of finish: `drained_at = now()`, `payload = '{}'`, `report_id = %s`, and `drained_at IS NULL` in the WHERE. It is used by:
  - the transfer, which checks `rowcount != 1` → `RuntimeError` (plan D8);
  - the poison arm, which **finishes first, then files** only when `rowcount == 1` (A11 accepted in writing, with 0110 named as the belt);
  - the sweep.
- **The classification** re-raises `psycopg.errors.InsufficientPrivilege` beside `WORLD`; it is not added to `WORLD`.
- **The readers** `_CLAIM_SQL` and `_BACKLOG_COUNT_SQL` gain `drained_at IS NULL`. There are two new constants: `_UNCHANNELED_CLAIM_SQL` and `_AGE_SQL`.
- **A4's dated corrections**, with the old words kept:
  - the drain's docstring ("REMOVED", "DELETED rather than stamped"); its first line is unchanged, so no map symbol line moves;
  - the "deleted moments later" comment;
  - the poison comment's "DELETES";
  - readmit's "not in the record": `enqueued_at` now stays on the finished row, and this act does not read it yet.
- **WORLD's comment** names the configuration class, and a `ponytail:` names schema skew as the residual.
- **A11's first point** is in the module's convention: any failure inside the transfer's transaction files a valid report as poison, its words kept in the dead letter.

**`packages/spine/intake/worker.py`:** `_QUEUED_CHANNELS_SQL` and `_STILL_QUEUED_SQL` are hoisted to module constants with `drained_at IS NULL`.

**`packages/spine/tests/test_console.py`:** one dated comment (A4) under "Drainage is a DELETE". No assertion moves.

**Test and map commits:** the seven incumbent moves (commit 2), the instruments (commits 3–5) and the map (commit 6). No witness byte changed: an AST comparison of the witness sources at `0a948bfb` and at HEAD reads EQUAL for all four segments:
- `TheFloodDrainsAsTheAppRole` `2eb48520102683c0`
- `TheQueueAsTheAppRole` `4622bfdae175b3ca`
- the OV-1 header and helpers `4e31b8925051b98c`
- `test_every_QUEUE_READ…` `31d848ef6e656d54`

## The witnesses

**Red first**, at my base `0a948bfb`: `Ran 8 tests in 113.362s` / `FAILED (failures=4, errors=4)`, wall 113.7 s.

**Green:**
- on the product change: `Ran 8 tests in 111.603s` / `OK`;
- at `8bf8c4cf`, inside `test_drain_worker` and `test_damper` whole: `Ran 79 tests in 142.406s` / `OK`;
- at the tip `985fec62`: `Ran 79 tests in 141.297s` / `OK`.

**The role.** The restricted role is proven inside the witnesses: `_app_conn` asserts `('spine_app', False, False)`, and W1 asserts the beat's role before `drain_tick`. Every green run passed those assertions. W3 claims no runtime role (owner-side plans, by the plan's design).

**Sabotages.** Maker 4770's 22 sabotages were re-applied to **my committed bytes at `8bf8c4cf`**, one at a time and uncommitted. Script `<S>/4787/sigma_4787.py`; diffs in `<S>/4787/sigma/`; output `<S>/4787/sigma_all.out`, which ends `sigma_exit=0`. After every one, `restored: cmp_exit=0 porcelain=clean`.

| σ (on my bytes) | red, verbatim |
|---|---|
| s01 transfer's finish skipped | W1 FAIL `Tuples differ: (9, 0, 59.573971) != (2, 0, None)` |
| s02 `_AGE_SQL` predicate | W1 `(2, 0, 59.37514) != (2, 0, None)`; W2(e) `(0, 0, 0.01679) != (0, 0, None)`; W3 `10800.054889 not less than 60` |
| s03 the finish keeps the words (on my bytes, the shared `_FINISH_SQL` loses its scrub) | W1 ERROR `CheckViolation … "intake_overflow_a_finished_row_holds_no_words"` |
| s04 the transfer names no report | W1 ERROR `RaiseException: a queue row finished with no report must have become a dead letter` |
| s05 the poison arm's finish removed | W2(a) FAIL `Lists differ: [] != [({'source': 'spine.intake_overflow', …` |
| s06 the sweep's finish removed | W2(b) ERROR `UniqueViolation … "staging_quarantine_one_open_dead_letter_per_overflow_row"` |
| s07 the sweep claim's predicate | W2(b), W2(e), W3 ERROR, the same UniqueViolation |
| s08 the classification clause | W2(c) FAIL `InsufficientPrivilege not raised` |
| s09 the guard's RAISE | W2(d) ERROR ×2 subtests `CheckViolation … holds_no_words` |
| s10 the CHECK dropped | W2(d) ERROR `RaiseException: a queue row finished with no report …` |
| s11 the FK dropped | W2(d) FAIL `ForeignKeyViolation not raised` |
| s12 the backlog predicate | W1 FAIL `(200, 'queued') != (200, 'admitted')` (timing-dependent, see Basis 2); W2(e) FAIL `'overflowed' != 'admitted'`; the incumbent `test_a_neighbours_flood_does_not_slow_this_tenants_intake` FAIL `'Seq Scan on intake_overflow' unexpectedly found` |
| s13 A1's RAISE | W-A1 FAIL `(<class 'psycopg.errors.RaiseException'>, <class 'psycopg.IntegrityError'>) not raised` |
| s14 A1 not deferred | W2(a) ERROR `RaiseException …`; W-A1 FAIL `Lists differ: [] != [1]` |
| **s15** quarantine first, then finish (A11) | **all W2 green — uncaught** (the known A11) |
| s16 `_QUEUED_CHANNELS_SQL` predicate | W3 FAIL `Regex didn't match: 'using intake_overflow_claim_by_channel\\b'` (a Sort, no index) |
| s17 `_STILL_QUEUED_SQL` predicate | W3 FAIL, the same regex (`Seq Scan on intake_overflow`) |
| s18 the age index not partial | W3 FAIL `Regex didn't match: 'using intake_overflow_age\\b'` (the planner took `claim_by_channel`) |
| s19 the unchanneled index not partial | W3 FAIL `'using intake_overflow_unchanneled\\b'` (it used `intake_overflow_age`) |
| **s20** the claim index not partial | **all green, including the two incumbent plan tests — uncaught** (cost is size only; plan D3) |
| s21 `_CLAIM_SQL` predicate | only the incumbent `test_drain_claim_is_indexed_at_flood_scale` FAIL `'Seq Scan on intake_overflow' unexpectedly found`; my witnesses green |
| **s22** D8's rowcount check removed | **all green — uncaught** (it cannot fire) |

**Hunks no witness catches:** s15 (A11, known), s20, s22, and s21 (caught only by the incumbent plan test). As the brief directs, I added no witnesses.

**Extra measurement, mine (x1).** I drifted 0129's claim-index array order. Only `test_drain_claim_is_indexed_at_flood_scale` refused it (`'Seq Scan on intake_overflow' unexpectedly found … Sort`); `test_claim_order_matches_the_law` stayed green. `Ran 2 tests in 17.270s` / `FAILED (failures=1)`; restored with `cmp_exit=0`.

**A1 on the arrival path, measured as the brief asked.** Script `<S>/4787/probe_arrival_4787.py`; runs as `spine_app`, role printed `('spine_app', False, False)`; one real 60.3 s wait.
- **Clean bytes:** the arrival answered `admitted`; the queued report and the arrival were each stored once; the queue row read `(finished, holds_words, names_report) = (True, False, True)`; `POST /api/reports` answered `200 {"disposition":"admitted",…}`.
- **Under s04:**
  - the arrival raised at its **own commit**: `psycopg.errors.RaiseException: a queue row finished with no report must have become a dead letter | in damper.WORLD: False`;
  - `stored=[]`, so the arriving report rolled back with the drained one;
  - the queue row read `(False, True, False)`: active, with its words;
  - `dead_letters=0`;
  - through the real route: `POST /api/reports: 500 Internal Server Error`, with `second arrival stored: 0`.
- Restored: `cmp_exit=0`, porcelain clean.
- For `drain_tick` the same deferral surfaces from the tick's commit (s04: W1 ERROR at `drain_tick`). The code comment and the migration header say both.

## Runs

My runner `<S>/4787/run_4787.py` records the interpreter's own exit status, HEAD, the dirty count and `packages.__file__`. `SPINE_TEST_WORKER=4787`.

| run | HEAD, dirty | summary (verbatim) | exit | wall |
|---|---|---|---|---|
| witnesses at base | 0a948bfb, 0 | `Ran 8 tests in 113.362s` / `FAILED (failures=4, errors=4)` | 1 | 113.7 s |
| witnesses on the product change | 0a948bfb, 3 | `Ran 8 tests in 111.603s` / `OK` | 0 | 111.9 s |
| control: `test_drain_worker`+`test_damper` at commit 1 | 68bc592a, 0 | `Ran 79 tests in 134.757s` / `FAILED (failures=9)`, exactly the seven moves (r3a has 3 subtests) | 1 | 135.0 s |
| control: `test_migrations`+`test_tenant_coherence`+`test_schema_immutability` at commit 1 | 68bc592a, 0 | `Ran 21 tests in 34.862s` / `FAILED (failures=4)` | 1 | 35.1 s |
| the moves | 68bc592a, 2 | `Ran 79 tests in 142.406s` / `OK` | 0 | 142.8 s |
| group A at `8bf8c4cf`: migrations 10 + tenant_coherence 6 + schema_immutability 5 + tenancy_guard 11 + suite_integrity 6 + fictional_register 13 + rls_probe 5 + access_matrix 6 + archmap 13 + capability_ledger 3 | 8bf8c4cf, 0 | `Ran 78 tests in 186.107s` / `OK` | 0 | 187.8 s |
| group B at `8bf8c4cf`: drain_worker 21 + damper 58 + console 54 + console_quarantine 25 + console_design 20 | 8bf8c4cf, 0 | `Ran 178 tests in 209.552s` / `OK` | 0 | 210.3 s |
| group C at `8bf8c4cf`: api 23 + sms_help 4 + sms_inbound 13 + triage 19 + reason_visible 22 + deflection_channel 12 + intake 17 + journey_1 1 + living_loop 20 + governed_handoff 91 | 8bf8c4cf, 0 | `Ran 222 tests in 917.169s` / `OK` | 0 | 918.1 s |
| group A at the tip | 985fec62, 0 | `Ran 78 tests in 151.746s` / `OK` | 0 | 153.2 s |
| `test_drain_worker`+`test_damper` at the tip | 985fec62, 0 | `Ran 79 tests in 141.297s` / `OK` | 0 | 141.6 s |

**The instruments and the gate:**
- `python3 -B -P tools/archmap.py --check`, at `8bf8c4cf` and at the tip: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- `check_landing --base d3c31be4 --head HEAD` at the tip: `check_landing: base d3c31be4  head HEAD  8 commit(s)  9 path(s)` … `check_landing: ✓ all five checks clean`, exit 0. At `8bf8c4cf` it read 7 commits and was clean as well.
- The partition (`discover()` + `partition(…, 6)` imported, never `main()`), at base and at the tip: 153 modules; `test_drain_worker` shard [6], `test_damper` [5], `test_console` [4], `test_deflection_channel` [1]; partition sha256 `36018d23f226b66c96e3df6dbaff774f12a507ec49b87100359ff88ef44d4f5d` at both.

## Instruments

**The moves** (ruling 64; each in its own commit, each in the instrument's own dated form):
1. **The ALWAYS anchor 106 → 108** (`687089c3`): the assertion, the docstring and `_WEAKENING`'s note.
   - Measured by the test's rule: base `migrations=128 ALWAYS=106 ENABLE_RLS=64`; tip `migrations=129 ALWAYS=108 ENABLE_RLS=64`; 0129 carries `(2, 0)`.
   - The RLS anchor does not move.
2. **`ALLOWED_WEAKENINGS["0129"] = ["DROP INDEX", "DROP INDEX", "DROP INDEX"]`** (`c0247501`), in file order, on 0010's precedent.
   - The comment names the reason and the re-witnesses by name: the claim by `test_drain_claim_is_indexed_at_flood_scale`; the age by `test_queue_age_read_is_indexed_at_flood_scale` and W3; the unchanneled sweep and the worker's reads by W3.
   - It names the residual: the claim index's partiality is unwitnessed (s20).
   - It cites no `named=` probe.
3. **The tenant pins, governed 53 → 54 and RI 456 → 460** (`eb1f75f5`): one composite FK, both sides tenant-scoped, ×4.
4. **The seven incumbent moves** (`f033a8c0`), each with a dated line naming its old read and what that read measured on the build:
   - `test_drain_worker`: `40 not less than 40`, `40 != 0`, `6 != 0`;
   - `test_damper`: r3a ×3 `1 != 0`, r5a `1 != 0`, r2_1 `41 not less than 41`, and the age test's copy measured a Seq Scan (it now EXPLAINs `damper._AGE_SQL`).

**Controls:**
- At commit 1 (the base tests over the product tree): `108 != 106`, `Lists differ: ['DROP INDEX', 'DROP INDEX', 'DROP INDEX'] != []`, `460 != 456`, `54 != 53`.
- At the tip, with the base files overwritten, run and restored (`<S>/4787/control_4787.py`): `Ran 16 tests in 17.612s` / `FAILED (failures=4)`, on exactly those four lines; both files `cmp_exit= 0`, porcelain `''`.

**Draft register entry** (the landing enters it; I did not edit `exchange/CHECKER_CHANGES.md`). Ruling 64 applies; ruling 123 does not, since no bound file moved.

> **## NN · <landing date> — OV-1 (0129, the flood queue is never deleted from): the migration corpus's ALWAYS anchor 106 → 108 and three DROP INDEX allowances; the tenant-coherence pins 53 → 54 and 456 → 460; seven incumbent queue reads count the active set (rulings 64 and 89; ruling 160)**
> - **What changed:** `packages/spine/tests/test_migrations.py` (+35 −1: the ALWAYS anchor in assertion, docstring and `_WEAKENING`'s note; `ALLOWED_WEAKENINGS["0129"]` with reason, re-witnesses and a named residual); `test_tenant_coherence.py` (+15 −4: two pins, dated messages); `test_drain_worker.py` (+18 −4) and `test_damper.py` (+24 −9): seven incumbent reads from present rows to active rows (`drained_at IS NULL`), and the age plan test from a copy of the statement to `damper._AGE_SQL`.
> - **Why:** under ruling 160 a drained row is finished, not deleted. 0129 adds two ALWAYS triggers, re-creates three indexes partial on the active set, and adds one composite FK.
> - **The rule, and what moved it:** the ALWAYS count, comments stripped, is 106 at the base and 108 at the tip (0129: 2); RLS 64 at both. The L6 list for 0129 is three DROP INDEX in file order. Governed FKs 53 → 54 and RI triggers 456 → 460 (+1 edge, ×4), soft 0. The seven reads were measured red at the product commit (values above).
> - **Commits:** maker 4787's `687089c3`, `c0247501`, `eb1f75f5`, `f033a8c0` on `claude/ov1-never-deleted-build-4787` (to be carried by the landing).
> - **The doors:** ordinary: <to fill>; bypass: <to fill>. The maker's controls are the base tests over the tip, red on exactly the four pinned lines, and the seven reads red at the product commit.
> - **Disclosed ceilings:** an anchor is a count. The claim index's partiality has no witness (s20). Finish-first in the poison arm has no deterministic witness (s15; 0110 is the belt). D8's check cannot fire (s22). W1's refusal of the backlog sabotage is timing-dependent (W2(e) is its deterministic witness). `test_claim_order_matches_the_law` reads 0010's index text, not 0129's live index; a drift in 0129 is refused only by the plan test.
> - **Revert:** with 0129, never alone.
> - **Digest:** the next digest after the landing.

## Words and screens

- No member or operator sentence is added or changed.
- Two machine-voice database error texts exist, never rendered to a person:
  - the guard's, which is the plan's sentence and is pinned by W2(d): "a finished queue row does not change: its words are gone and what it became is its record";
  - A1's, which is mine and is not pinned (W-A1 accepts the class only): "a queue row finished with no report must have become a dead letter".
- No screen is touched, so no DRAFT mark is owed.

## Departures

1. **One shared `_FINISH_SQL`**, as plan §1.2 designs it. So "the transfer keeps the words" (s03) on my bytes is the shared statement losing its scrub; it hits all three finishes, and the CHECK refuses it as an ERROR.
2. **A1's trigger carries `WHEN (NEW.drained_at IS NOT NULL AND NEW.report_id IS NULL)`.** It is evaluated at event time, so it queues nothing for ordinary inserts. Its name (`…_reportless_finish_is_a_dead_letter`) differs from 4770's probe; no witness pins the name.
3. **`test_console`'s dated comment rode the product commit.** It is words only.
4. **The `ponytail:` commit came after the map commit.** It changes comments only; `archmap --check` is byte-equal at the tip, so the map commit can still be redone alone, but it is not literally last.
5. **Commit 1 alone is red** (the seven moves and four instrument lines). That is the control, by design; the brief asked for separate commits.
6. **The arrival probe used one real 60 s wait.** It rewrote no receipt.
7. **What I left untouched:**
   - `test_claim_order_matches_the_law` (a finding for the hand, not my change);
   - no witness was added for s15, s20, s21 or s22 (the brief);
   - OV-2, OV-3 and QR-1 are not mine.

**My `ponytail:` tags, each with its ceiling and upgrade path:**
- **0129:** the three index rebuilds run inside the migration's transaction and block the queue's writes while they build. The upgrade, from the first database with live traffic, is 0008's rule: CONCURRENTLY, in its own non-transactional file.
- **`damper.py` WORLD:** schema skew (42703, 42P01) still files as poison. The upgrade is plan D6's second option: re-raise SQLSTATE class 42 beside `WORLD`.

## For the ledger

This is a claim for the landing, not for this branch.
- **R-S1.overflow-delete** goes RED → AMBER at landing (plan §8 item 4).
  - Mechanism: `packages.spine.intake.damper::drain_overflow` and migration `0129_the_flood_queue_is_never_deleted_from.sql`.
  - Witness: W1 (`test_drain_worker.TheFloodDrainsAsTheAppRole`).
- It turns GREEN only after W1's dated admission to E* (ruling 159) and a door line showing it green.
- The row's "wholly lost" text is corrected by a dated line citing investigator 4650 and the plan's re-drive.

## Could not verify

- **`db/apply_harness.py` and the full oracle were not run.** The harness hard-codes the shared `spine-scratch-pg`, and the full oracle is not mine to run. Its four-name index census holds by name, by reading only.
- **CI's interpreter (3.12) was not run;** every local run was Python 3.14.3.
- **S2 against E* was not measured.** No sabotage was run against E*; I measured signal only within the eight witnesses and the named incumbent plan tests.
- **Group C (the neighbours) ran at `8bf8c4cf`, not at the tip.** The only difference to the tip is comment-only, in two files.
- **The sabotage batch and the arrival probe ran on `8bf8c4cf`'s bytes.**
- **How often W1 refuses s12 is not established:** one measured red on my bytes against 4770's one green.
- **The mixed-version harms** (an old arrival path, an owner-role old worker) are door 4761's measurements, not re-driven by me.
- **Not measured:** the deferred trigger's behaviour when a finished row is deleted inside the same transaction that finished it.
- **Not measured:** a real Gate A login (rather than `-c role`). W1's console read inherits the plan's §9 ceiling.
- **EM-2 integration was not attempted.** The hunk ranges are disjoint by reading only.

## Closure

- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/ov1-never-deleted-build-4787` is clean at `985fec62` (`git status --porcelain` count 0). I left it in place for the door.
- **Container:** `docker container inspect spine-intake-test-pg-4787` exited 1 (absent). Every stop was `db_util`'s `docker rm -f -v`, so its volume went with it. I touched no other container, and never `spine-scratch-pg`.
- **Scratch:** only under `<S>/4787/`: the runners, `sigma_4787.py` and `sigma/*.diff`, `sigma_all.out`, `probe_arrival_4787.py`, `control_4787.py`, `anchors_4787.py`, `partition_4787.py`, `witness_bytes_4787.py`, `msg1–7.txt` and `runs/*.out`.
- **Harness refusals:** none.
- **My slips, disclosed:**
  1. A Write created `anchors_4787.py"` with a stray quote in its name; I renamed it in scratch.
  2. My first `archmap --check` ran without setting the working directory. `archmap` roots itself at its own `__file__`, so it read my tree.
  3. Some read-only commands ended in `| wc -l` or `| grep`. No exit status decided an action through a pipe; every test run's status came from the interpreter via my scripts.
- **Cost:** the harness counter went from 14,937,520 (after the briefs) to 14,490,008 (at closure), about 447,512 tokens. No agents were spawned.
