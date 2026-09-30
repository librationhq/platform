*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PR-38 bounded writer prerequisite — maker 4650

Status: source complete, independent source door and parent integration owed. R-S7b.store remains RED. This report is evidence, not admission, a checker signature, or a store-fence claim.

## Frozen source and release

Assigned checkout W1: `~/.codex/worktrees/percard-sort-door/Libration AI Platform`.

Base: `ac26388c7d8173a6d0942dbbfb351a58ace913b3`, exact pinned origin/main. New branch: `codex/store-writer-order`. Final source: `dc2c34fe22d807a50fc1367cbfa1d1ba46203f83`. Its single parent is the pinned base. Entry PR36 HEAD `67b51cf5596c5657f6e7477e726bc81b3ab319ab` and all previous branches were preserved. The stale local main was not used or advanced. No worktree was created, removed or renamed. The real shared web/node_modules directory was retained.

W1 is clean and released for the independent reader. No source edits follow this freeze. No database or test process remains from this task. All resource closure below is exact-name and exact captured volume accounting; no other worker was inspected or changed.

Full narrow diff: `store-writer-order-MAKER-4650-artifacts/source.diff`, relative to this report's directory. Exact numstat: `source.numstat`; full commit: `source.commit`; per-file SHA256/size: `source-manifest.json`. These files exist beside the raw run logs and scripts. The report itself is scratchpad-only and is not in the source commit.

## Authority, instructions and actual law read

The complete bounded maker brief was read before this work. T2, near terminal/person-risk and transaction truth, was declared before editing. Root had recorded PR-38 before dispatch. This is the four-module production writer prerequisite only, not the planned database enforcement unit.

Card §0 was read first; START_HERE and the Codex adapter were read. THE_HANDOFF §8 was already read whole in this same session's preceding M5 design work and its constraints retained. The complete 47,276-byte store plan and complete 39,906-byte independent review, including final fixture appendix, were read. An initially truncated plan subsection was explicitly reread in full; the review was read in bounded complete chunks. Actual R-S7b.store, PR11, rulings 100/102, model terminals/actions and explorer I1/I5 were inspected, not inferred from the toy mechanism.

Pasted pin outputs at the pinned source:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
Vision SHA256 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21
```

The future store predicate's scope remains distinct: protect_complete owes no audience, the four terminal bases carry no owed audience or live notice, and resolved_pending_proof carries no flight. This unit does not enforce those predicates against direct SQL, and does not implement all I5/I6. It does not decide zero-audience rest, add a reassessment caller, introduce a new terminal performer or change pending-proof overlays. Sparse/triaged fixtures and correction lineages are not flattened into an invented active-only law.

No agents were spawned. No external Git, remote query, deployment, installation, provider/wire/send action, vault or forbidden-lane access, migration, privilege, role policy, trigger, revision column, sealed instrument, root doctrine, ledger, actual checker register or E* admission was changed. Parent owns review, integration, record and landing.

## Work manifest and behavior

Seven paths, +631/-19:

```
10  2  ARCHITECTURE_MAP.md
21  8  packages/spine/notify/compose.py
24  7  packages/spine/notify/draft.py
5   0  packages/spine/notify/lifecycle.py
43  0  packages/spine/notify/locking.py
16  2  packages/spine/notify/reassess.py
512 0  packages/spine/tests/test_writer_order.py
```

1. `locking.py` is a cursor-level helper with no transaction boundary. Inside the caller's already-open short transaction it checks the session tenant, locates the notice by tenant/id, locks the readable located card FOR NO KEY UPDATE, then locks/re-reads the notice FOR NO KEY UPDATE. It compares card, audience index and correction lineage with the locator before returning the locked facts. Missing/hidden rows raise LookupError, changed identity raises ValueError. It does not retry an act under a different parent. Locks survive through the caller's writes/seals and its outer transaction.
2. `compose.py::record_approval` keeps early derivation/rendering outside its short writing transaction. It additionally retains the early approval id; after parent/notice acquisition it compares card/audience/lineage, state and approval. It preserves the established `moved out of draft` race refusal wording at the earlier locked state check. All existing off-span, completed, correction, discharged-slot, frozen-lineage, approval artifact/snapshot commitment, CAS and seal behavior remains. No approval row is inserted before the new checks.
3. `lifecycle.py::_end_notice` acquires/revalidates the parent and notice before its existing state CAS. The old missing versus wrong-state distinction survives: missing is LookupError; wrong state remains ValueError. Existing human reasons, serving versus draft disposal, held-row handling, frozen discharged status, approval supersession, completion evaluation and seals stay in the same transaction. Its original tenant assertion remains as well as the helper's assertion.
4. `reassess.py` changes only invalidated/retouch's short write branch. The first unlocked identity now retains audience index too. After the independent new assessment, the branch validates locked card/lineage/audience/state/baseline approval and then keeps the existing approval-specific CAS. Its original completion and reassessment seal stay atomic with that CAS. The rides branch is unchanged. A losing reassessment may retain its already-committed assessment snapshot and impact.assessed seal, but adds no impact.reassessed seal and moves no newer ceremony.
5. `draft.py` keeps assessment outside and composition after the seat transaction. For a nonempty audience, it locks/re-reads the card and existing slot zero, refuses a fresh slot when the parent is off-span or protect_complete, inserts ON CONFLICT DO NOTHING and performs the applicable protect move in that same transaction. Existing slots retain their status. A guiding rerun, a triaged fixture, and a completed card with an existing served slot retain their existing behavior; no blanket active-only guard was added. Zero-audience behavior is unchanged. The tiny pure statespec action/effect selection inside `_estimate_and_guide` remains with the short update; no assessment, recipient expansion, model/provider I/O, render/proof work or wire work was moved under the new parent lock.
6. `test_writer_order.py` adds independent real PostgreSQL controls described below. No old test file or assertion was changed.
7. The new helper made the generated architecture map stale (88 modules/403 symbols became 89/405). Root explicitly authorized only its generated refresh. `tools/archmap.py --check` now confirms byte equality. No hand-written architecture prose was edited.

Historical comments are retained with local corrective explanations, rather than silently presenting their old notice-first/four-transaction descriptions as current. Engine/discharge/confession/send implementations remain unchanged.

## Real red before production changes

The original new test source is preserved verbatim in `artifacts/test_writer_order.py`. It was copied into W1 while all production bytes still matched the pinned base. The implementation was applied only after the real red output and outcomes were inspected and sent to root. `apply_cure.py` records the first bounded source transformation; later source adjustments have separate scripts. This is one final source commit; the red measurement is a preserved runtime artifact, not a claimed historical test-only commit.

The witness uses actual connections and actual production calls. Its cursor subclass invokes real psycopg execute and only pauses immediately before/after named statements; it never substitutes a lock, row, result, guard, or producer. Bounded event barriers and pg_blocking_pids establish progress. A short event wait paces the observer, but elapsed time never proves blocking. Threads preserve each original return/exception, and durable card/slot/notice/approval/snapshot/seal state is recorded as JSON.

Before implementation the planned failure shapes were disclosed to root. I did not claim that an isolated approval/discharge pair necessarily deadlocks: existing parent-taking discharge already often serializes that pair safely.

### Card wins before initial seating

A uses the actual terminal or completion engine, pauses at its guarded card UPDATE after retaining the parent lock, while B performs actual assessment and draft orchestration.

On the old production bytes B's slot INSERT commits independently. Its protect CAS misses on a triaged or already-guiding card and does not protect that insertion. B finishes while A is paused. Then A commits its lawful previously evaluated ending, leaving an owed slot behind:

* terminal case: final `(closed_not_campus, none)`, slot `(0, unserved)`;
* completion case: final `(active, protect_complete)`, slots `(0, unserved), (1, served)`.

Both calls returned successfully in both cases. The terminal producer is actual `dispose_not_campus`; completion is actual `complete_protect`. The completion fixture deliberately has a served slot at index 1 and no slot 0, so the existing nonempty-audience completion belt is exercised without inventing a zero-audience performer. This is a valid stored sparse audience fixture, not a claim that the default initial-draft orchestration normally creates that shape. The triaged terminal race does not depend on sparse existing slots.

### Existing parent-first transaction versus each notice writer

A opens a short real transaction and calls actual complete_protect, which refuses over the owed slot while retaining its parent lock in the outer transaction. A then performs a real named notice act in that same transaction. B starts a real approval, rejection or invalidating reassessment. On the old production bytes B has already taken the child write lock when it waits for A's card lock. A's normal notice act needs that child, and PostgreSQL detects the cycle.

This is composition of real producers using their supported outer transaction behavior, not a newly introduced production caller or a fabricated state mutation. Both owner and ordinary `spine_app` exercise the same paths. All six cases retained original `psycopg.errors.DeadlockDetected`, SQLSTATE `40P01`; the logs contain full server diagnostic text. They were failures, never relabeled as an acceptable normal refusal. A completed normally after PostgreSQL selected B as victim in this measurement.

Raw red outcome: `red-first-2.log`, exit 1, **41 tests / 41.063 seconds, eight functional failures**. The initial import accidentally exposed Lifecycle's TestCase to unittest's loader, so 35 existing Lifecycle tests were also collected and all passed. The six intended new methods account for eight functional cases because the role method contains three subtests. The loader was corrected to import the fixture module under an alias; this does not erase the prior measurement.

The earlier `red-first.log` attempt stopped before any acquisition because the reservation check expected capitalized Docker missing-object wording while this daemon returned lowercase. The resource parser was changed to case-insensitive matching, preserving the failed attempt. It did not reinterpret a permissions failure as absence.

## Final witness coverage and readbacks

The initial cured run (`cure-first.log`) passed the corrected six-test/eight-case module: **6 tests / 15.950 seconds, OK**. Each losing seat waits on the parent and then refuses without a new slot/draft/approval, retaining the prior assessment. Each losing notice act waits on the parent and then gets an ordinary ValueError; durable approval/seal counts stay honest.

Final new module: 12 test methods with the original eight functional cases plus these controls:

* Seat-first, actual terminal/completion second: pg_blocking_pids confirms the real ending waits. After the seat commits, terminal throws ActionRefused and completion returns false. The owed slot and draft remain, and the parent does not claim completion/terminal.
* Notice-writer-first for approval, rejection and reassessment: the real parent evaluation waits, then returns false because the audience is still owed. Each intended notice state/approval/seal is durable, with no deadlock.
* Parent changed after the unlocked locator's actual SELECT, through ordinary SQL and existing constraints, for **all three** notice producers: the producer refuses changed identity, no new approval or act seal appears under either card, and no slot is moved or reset. Reassessment's independent assessment is explicitly part of the pre-write baseline. No trigger/RLS disabling or grant change is used. These direct-SQL identity controls demonstrate safe refusal by Python; they do not claim the direct SQL identity mutation itself is fenced by the store.
* Reassessment begins from approval A, then another real reassessment and reapproval establishes B before the first writer's short transaction. The older writer refuses; B stays approved. Two approvals and three snapshots are retained, exactly one impact.reassessed seal belongs to the winning relook, and the losing write phase changes nothing.
* Rollback after the **actual slot INSERT and actual protect UPDATE**: a deliberately raised caller exception at the real SQL boundary aborts both writes. No slot, notice or approval remains; parent remains impact_assessing; the independently committed assessment and its seal remain. This is an explicit exception-path control, not one of the normal-operation red witnesses.
* Under the ordinary app role, a completed parent refuses a missing initial slot. Once an already-served slot exists, the old lawful rerun behavior remains: the draft may be composed, protect remains complete, and both existing served statuses stay frozen.

Application-role runs use a real owner-created session followed by `SET ROLE spine_app`, assert current_user is spine_app, and use the actual existing grants/RLS. This proves the effective role path, not a separate password-authenticated login or new privilege grant. Test data is fictional.

The observer has bounded statement timeouts, event waits and thread joins. Cleanup first releases owned barriers, joins, cancels a still-running owned connection if needed, joins again and closes only owned connections. Acquisition cleanup is registered before starting the database. No sleeping elapsed-time assertion is used to claim a lock was acquired.

## Complete existing suite selection and results

The full selected modules were chosen from actual source callers and engine inventory:

| Module | Tests | Relevant boundary |
|---|---:|---|
| test_lifecycle | 35 | all notice ends; completion, frozen slots, reruns, zero audience, missing/wrong state; existing concurrency |
| test_reassess | 4 | rides, invalidation, retouch, refusal and baseline behavior |
| test_notify_compose | 21 | approval/artifact binding, failed ceremony atomicity, approval/reject race |
| test_walk_join | 1 | ordinary walking join/orchestration |
| test_console_approve | 11 | typed approve route and named operator behavior |
| test_console_reject | 14 | typed ending routes and seals |
| test_console_holds | 25 | audience/notice hold reads and legal console acts |
| test_confession | 53 | nested correction transactions, freezes and frozen audience lineage |
| test_correction | 7 | correction arc preservation |
| test_route | 29 | actual parent-first engine, state/seal atomicity and effects |
| test_triage_exits | 36 | actual terminal producers, reasons, refusal and route atomicity |

These are 236 existing tests. All eleven existing files are byte-identical to the pinned base, verified mechanically in `old-tests-equality.txt`; no assertion or fixture was weakened.

`targeted-first.log`: full eleven modules plus then-current 11-method new module, **247 tests / 247.131 seconds**, exit 1 for exactly one existing assertion: the approval-race refusal expected `moved out of draft`, but my earlier locked state check said `changed under this approval`. There was no approval/slot/seal behavioral failure in that run. I corrected production wording, not the assertion. All other tests in that run passed, including the full nine modules other than compose/reassess. The run loaded source at process start; it is not falsely labeled an all-green final aggregate.

While that run was in progress I completed additional controls in the new test module and tightened reassessment's early audience identity comparison. Those edits do not retroactively change what the running process loaded. Consequently the affected complete modules were rerun after all source changes:

`final-affected.log`: **37 tests / 65.073 seconds, OK, exit 0** — final 12 new methods, all 21 compose tests and all 4 reassessment tests. This includes the previously failing unchanged assertion. The broad pass results for the other nine modules and this fresh final affected run cover **248 distinct selected tests**; this is not a claim of one 248-test final run. A redundant rerun of all nine green unaffected modules was not performed.

No full oracle, db/apply_harness, installation, unrelated fixed-worker harness or instrument change was used. No stress/fairness or arbitrary multi-parent transaction deadlock freedom is claimed. Parent's combined integration and full unchanged oracle remain separate work.

## Reproduction commands and fixtures

All runtime launches used `PYTHONDONTWRITEBYTECODE=1` and `artifacts/run_owned.py`, which selects only worker4650 before importing fixtures. Its command arguments are ordinary unittest module names, not altered test selection infrastructure. It wraps db_util.start_db solely to record resources and clean an earlier owned fixture before the next class. It never wraps a production function or lock. Existing fixture migrations run through db_util unchanged; no production database is addressed.

The broad run arguments, in order:

```
packages.spine.tests.test_writer_order
packages.spine.tests.test_lifecycle
packages.spine.tests.test_reassess
packages.spine.tests.test_notify_compose
packages.spine.tests.test_walk_join
packages.spine.tests.test_console_approve
packages.spine.tests.test_console_reject
packages.spine.tests.test_console_holds
packages.spine.tests.test_confession
packages.spine.tests.test_correction
packages.spine.tests.test_route
packages.spine.tests.test_triage_exits
```

Final affected arguments: test_writer_order, test_notify_compose, test_reassess under the same `packages.spine.tests` prefix. The original red and first cured runs used test_writer_order only, with the disclosed loader difference.

Scripts retained: initial test source, run_owned.py, apply_cure.py, add_tests.py and extra_tests.txt, final_controls.py, preserve_refusal.py, reassessment_identity.py, final_accounting.py, and the exact commit-message file. The first script requires the intended pinned source and is evidence of the transformation, not a blind replay instruction against arbitrary trees. The final committed test source is authoritative for rerunning final coverage.

## Final mechanical checks and resource closure

`git diff --check` passed. Architecture map is byte-equal to regeneration. The all-five checker was run after commit and again with an explicitly recorded subprocess exit on the full final SHA:

```
check_landing: base ac26388c7d81  head dc2c34fe22d807a50fc1367cbfa1d1ba46203f83
sealed set: clean; none of 12 sealed paths touched
append-only: clean; 2 standing paths untouched
trailers: clean; 1 commit
 digests: clean; 0 new claims
person-data: clean over 631 added lines in 7 paths
check_landing: all five checks clean
exit 0
```

Actual full output is `all-five-final.log`; exit/base/head are in `all-five-exit.json`. The earlier all-five invocation shared a shell cell with the following map check, so that cell's final shell status belonged to the map. The explicit final subprocess exit removes that ambiguity; the earlier actual all-five output already said all five clean.

Only `spine-intake-test-pg-4650`, reserved port 10151, was used. The runner refused an occupied exact name, recorded each container id and anonymous volume immediately after acquisition (including partial-start cleanup paths), and removed only its recorded owned container id with its volumes. Every inter-fixture and end-of-run closure checked the exact name and recorded volumes absent.

Independent final read-only closure collected **22 unique owned volume names** from all acquisition logs and inspected each plus the exact worker4650 container. All 23 targets were absent. `final-resource-closure.json` retains every name, exit and original absence stderr; `final-accounting.log` records:

```
FINAL_RESOURCE_CLOSURE 22 captured volumes and exact container absent
ALL_FIVE 0
OLD_TEST_BYTES 11 unchanged
HEAD dc2c34fe22d807a50fc1367cbfa1d1ba46203f83 CLEAN True
```

The first final read-only accounting attempt was sandboxed and Docker socket access returned permission denied; it stopped without interpreting that as absence. The same exact read-only inspection was then run with the ordinary approved Docker access and succeeded. No automatic approval review rejection occurred, and no rejected action was rerouted. The prior per-run closures already had valid Docker access and retained their original results.

No shared worker, fixed spine-scratch-pg, daemon/context, host directory, dependency tree or preexisting volume was modified. Root's separately announced worker7002 remained outside this lane.

## Limits and next hand

This change makes these Python writers agree on parent-first locking and removes the seat/axis split. It neither rejects arbitrary direct-SQL contradictions nor admits R-S7b.store. A changed-parent direct-SQL fixture remains possible in storage; the new helper refuses to act under its old locator. Existing notice-state CAS and database immutability constraints remain necessary. A caller holding unrelated locks in some other order can still manufacture a deadlock; no global lock manager or transaction retry was added.

Assessment/snapshot sealing still precedes seating and composition. A losing seat or reassessment legitimately leaves its independent assessment. A later composition failure can still leave a guiding card with an owed slot. Existing served/discharged slots remain immutable through this orchestrator's ON CONFLICT behavior, and already completed existing-slot reruns retain their previous residual draft behavior. This unit does not silently erase stranded duties, end notices, implement the zero-audience ending, or tighten the triaged fixture contract beyond the independent review's accepted scope.

No nonbuilder signature or combined SAFE verdict is asserted. Source is ready for the independent door on the exact frozen SHA. Parent owns subsequent integration/oracle, any generated records, admission decision and landing. Explicit stop: maker source and runtime work complete; W1 released clean, report-only handback now, no next runtime armed in this subagent.

## Addendum A — parent structural refusal supersedes readiness, source unchanged

After this report's initial account was saved, parent independently ran the unchanged SuiteIntegrity test against frozen `dc2c34fe22d807a50fc1367cbfa1d1ba46203f83`. Parent reports `test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE` refuses `test_writer_order.py::WriterOrder`: **1 test / 1.013 seconds, exit 1**. Its actual output is retained at `scratchpad/doors/store-writer-order-parent-structural-red.log`. This result is parent-supplied evidence, not a run I performed or a file I had yet read.

The new class borrows Lifecycle.setUpClass and therefore owns a real database indirectly, but the unchanged structural rule requires its own database construction. All recorded runtime results, final closure and all-five output above stand as their measured checks; none established that this additional structural test passed. The initial report's readiness for the independent door is now qualified by this explicit blocking refusal. No SAFE, full-suite-green, admission or landing claim is made.

Parent instructed me to preserve this source/report/failure, finish the raw account, and await immediate bounded fixture correction authorization. I have made no source edit after freeze and will not add an exemption, dummy start or duplicate startup. Current stop: waiting for that bounded correction authorization. The source SHA and clean release above are unchanged.

## Addendum B — PR-41 authorized fixture correction and final handback

This addendum follows Addendum A and preserves it. Root recorded PR-41 at 09:49:17 IST and explicitly authorized only the necessary fixture extraction: Lifecycle's post-start initialization becomes a plain helper in test_lifecycle.py; each class calls real db_util.start_db directly then that helper; WriterOrder's cleanup stays registered before startup. All production bytes remain frozen at dc2c34fe. I read the actual complete parent structural-red log before the correction; its original 1-test/1.013-second refusal is retained, not discarded because the cure is now green.

New additive commit: **`4189f0503a713be01b0b48aacf3edc07e03606cc`**, parent **`dc2c34fe22d807a50fc1367cbfa1d1ba46203f83`**, same branch `codex/store-writer-order`. Neither commit was amended. Original source/diff/report/raw outputs remain as measured. All fixture-cure evidence is in `store-writer-order-MAKER-4650-artifacts/fixture-cure/`, so the original source.diff and final-accounting outputs still describe the original commit honestly.

### Exact change and mechanical preservation

Only two source files change in the corrective commit:

```
57 53 packages/spine/tests/test_lifecycle.py
2   1 packages/spine/tests/test_writer_order.py
```

`initialize_lifecycle(cls)` is a plain module helper containing exactly the prior post-start initialization, dedented four spaces. Lifecycle.setUpClass has its real start followed by initialize_lifecycle(cls). WriterOrder.setUpClass keeps addClassCleanup(db_util.stop_db) first, then its own real start followed by lifecycle_fixture.initialize_lifecycle(cls), and its original connection/client cleanup registrations. No inherited setup call remains, no duplicate start is introduced, and the helper never starts a database. No structural guard or exemption changes.

`verify_extraction.py` compares source against dc2c34fe directly, not a reconstructed expected fixture. Results in `extraction-equality.json` and rechecked after commit in `extraction-equality-final.json`:

* All **35 Lifecycle test bodies** byte-identical and AST-identical.
* All **17 other existing Lifecycle methods**, including teardown, draft/active/approved builders and race helpers, byte-identical and AST-identical.
* Initialization statement AST identical; the **actual complete initialization bytes, including comments and SQL, are equal after removing exactly four leading indentation spaces**. No literal or operation was replaced.
* Each setup has its own one real direct start; WriterOrder registers database cleanup before it.
* WriterOrder's entire source equals the old source with exactly the setup-call substitution. Its 12 test bodies and every witness assertion remain unchanged.
* All five notify production modules, the unchanged SuiteIntegrity guard and the generated architecture map are byte-identical to dc2c34fe.

The original eleven-module byte-equality claim above remains true for its earlier measurement. At this final tip, test_lifecycle.py is no longer whole-file byte-identical because of this explicitly authorized extraction; its original test bodies and helpers remain identical as just measured. The other ten existing modules retain their old bytes. There is no silent replacement of the earlier claim.

### Actual checks on the correction

1. **Whole unchanged SuiteIntegrity**: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v packages.spine.tests.test_suite_integrity` — **6 tests / 28.470 seconds, OK, exit 0**. `suite-integrity.log` contains all six named results, including the exact ownership check that refused dc2c34fe. No guard modification, fabricated call or exemption was used.
2. **Complete shared-fixture runtime**: the same preserved owned-resource runner, arguments `packages.spine.tests.test_writer_order packages.spine.tests.test_lifecycle` — **47 tests / 34.361 seconds, OK, exit 0**. `runtime.log` includes all final real races, durable readbacks and all 35 existing lifecycle assertions. This validates both independent direct startup paths and their shared unchanged initialization.
3. **Five landing checks, cumulative pinned base to final tip**: `evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD` — **all five clean, exit 0**, two commits/eight paths, no sealed paths, both standing append-only files untouched, both declarations parsed, no new digest claim, fictional-data check clean over 689 cumulative added lines. The tool call ran this checker alone, so its exit belongs to the checker. Exact output is `all-five.log`.
4. `git diff --check` passed. `tools/archmap.py --check` again reports byte equality; map bytes did not need another generation for this test-only extraction. Output retained in `map-check.log`.

No other runtime or full oracle was run. The production measurements in the main account continue to describe identical production bytes. The new fixture runtime and structural suite specifically address the extra refusal; they do not replace independent ordinary source review or parent integration.

### Actual ownership and closeout

The runtime acquired exactly **two** unique containers sequentially under worker4650, one for each TestCase class, and captured exactly two new anonymous volumes. This independently confirms no duplicate startup was hidden in the helper. The two volume names are:

```
1040a902d8f4211b60b33ae6e454cd04f74cc83bbb3a67848da5cc553867f6e3
9ed7b54c17953f23f12c13fa01e0812768b39241bc55eb152736af552f459f48
```

The runner verified exact-name absence before acquisition, registered cleanup before startup, recorded owned IDs/volumes, and verified both class closures. A separate read-only final inspection verified the exact worker4650 container and both volumes absent. `resource-closure.json` carries both full container IDs, the acquisition count and every absence exit/stderr. No other worker or volume was inspected or removed. The earlier 22-volume closure remains a separate true historical result; this correction adds two newly owned/closed volumes.

Final `closeout.log`:

```
head 4189f0503a713be01b0b48aacf3edc07e03606cc clean True
exactly two real acquisitions; exact worker and both volumes absent
production unchanged; original tests/helpers and initialization equality verified
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

Scripts and full diffs: `extract.py`, `verify_extraction.py`, `closeout.py`, exact corrective commit-message file, `source.diff` (dc2→4189), `source.numstat`, `source.commit`, and `cumulative.diff` (ac26388→4189). No earlier artifact was overwritten to pretend dc2 passed the structural check.

### Current qualification and explicit stop

The specific SuiteIntegrity blocker recorded in Addendum A is cured on 4189f050 by the unchanged guard and real shared-fixture runtime. The source is now available for independent ordinary review; I assert no maker SAFE signature, full oracle green, store enforcement or capability admission. R-S7b.store remains RED. The source-only corrective commit declares PR-41/ruling 100 and that independent review is pending.

W1 is clean, source frozen at 4189f050 and released to root/checker. All prior refs, shared dependencies, dc2 source and failure evidence remain preserved. No runtime is active and no next runtime is armed. Explicit stop: bounded PR-41 correction complete; parent owns the independent source door, integration, records and landing.
