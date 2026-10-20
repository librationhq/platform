Private preserved record from 5653/REPORT.md. Original SHA256 e2ce3deb3b31ec3894e0c2021795c82c107bc651a49625fcd8b4a1672366b320; 10461 bytes. Body follows unchanged. No publication, execution or acceptance follows from this copy.

# 5653 — independent ordinary source review of the two 5647 test successors

**Verdict: ACCEPT for this bounded source correction. Both test files remain UNRUN.** I found no remaining supported defect in the changed test behavior that prevents their selection into a new candidate. This is not a signature for the complete P1/P2/P3 composition, an execution authorization, or platform acceptance. The complete composition, the accurate provisional application record and its independent ordinary/bypass reviews are still required.

Reviewer: accountable root. I authored neither 5647 test successor nor the production dependencies evaluated here. My API composition 5646 is outside this review subject; this report cannot independently sign that API or a package containing my own changes. Review began 2026-10-20 20:16:31 UTC with a 20:56:31 handback cutoff and 21:01:31 hard deadline. This is a T2, off-cliff, static review. No target code was imported, compiled, evaluated or run.

## Exact subject and preservation

The subject is frozen 5647, based on the two files selected by frozen 5640:

- `packages/spine/tests/test_command_runtime.py`: 75,043 bytes; SHA256 `fb3be1ca9526559229431168282f8e800f935d1b7e023f7302f216a96d1cc331`.
- `packages/spine/tests/test_command_installation.py`: 57,200 bytes; SHA256 `f4ed9c4e1e0ef351d89cd7257083f52633bc3e6645ec85a0651d8aa722bf06e2`.
- The complete 40,503-byte patch has SHA256 `357ce0550d652bcececc21fe9b8e730f0293a30ef10879d83fea6e5f7a1e8315`.
- The source manifest has SHA256 `e14db453782b6741833099f2afba94f17fa0c31691cb98640ea46a8fbe6b98d6`.
- The original maker report and final text are identical, 18,320 bytes; SHA256 `10fb0e34c24174fedf277893937e46a4a7ff6b28339abddee7bee1a9bf6a0d7c`.
- The 22-member output index has SHA256 `30869aed699de64c98c7cd4dc2541733bac64cd2fe0a220469aa015f82f1a2d2`.

I verified all 22 indexed members, both bases and successors, the manifest's selected dependencies, and the two installed standard-library unittest source files. The resulting audit has 40 matching file-identity checks, including deliberate overlap between indexed files and separately bound manifest members. I also verified the public `db_util.py` bytes from the exact declared Git basis, `7d9185acef112b0da5b3123350f9de6e9428066c`. These are identity checks, not behavioral passes.

Independent generation of a unified diff from the two exact bases and successors reproduces `SOURCE.patch` byte for byte. Nonexecuting AST comparison finds 37 unchanged directly declared runtime functions, eight changed functions and ten additions; the additions include the custody adapters, class setup and one new controlled witness. Installation has 50 unchanged functions, two changed functions and the explicit old/new name pair for the corrected restore-source test. No other implementation file is changed by this patch. Retained draft artifacts in the output index are not the selected patch.

## Why the prior ordinary and bypass findings are addressed

**Actual Budget and reached composition.** Runtime lines 1070–1111 now retain a real, mutable `tc.Budget` object with its actual `end`. The production definition is an ordinary dataclass, and the selected SQLite code can still read that deadline. Only the instance's remaining-time observation is faulted, after the actual `CommandRuntime.__init__` has returned. The test records the real returned store owner before construction, checks one actual construction and the same installation owner, verifies the unchanged deadline and one `Budget.start` call, and preserves both the ordinary exception and non-Exception interruption arms. Production `open_configured` calls the post-construction budget check at the intended boundary and retains the existing cleanup evidence. A missing attribute can no longer stand in for that intended failure.

**Explicit coordinated restore source.** Installation lines 234–277 now supply the actual `source_checkpoint`, `source_inventory` and `source_ready_receipt` interface. The test first proves ordinary reconciliation refuses the restored older PostgreSQL inventory. During explicit admission, its wrapper reaches the real `restore_source`, under the supplied Budget and actual exclusive control fence. The wrapper first requires acceptance of the matching older inventory and its actual ready receipt, then presents the deliberately newer inventory and requires refusal. The production source checker validates those inputs before admission writes. Ordered observations distinguish the intended mismatch from a missing argument or an unrelated failure of the matching-source precondition. PostgreSQL inventory, local key journal and retained checkpoint must remain unchanged. The unchanged dedicated restore test file remains separately required; this source-checker control is not a completed recovery.

**Actual file acquisition seam.** Installation lines 537–556 patch the helper imported and used by the selected installation provider, `_create_exclusive_store_file`, rather than an obsolete direct call. Invalid relative/equal paths must refuse before that helper is called and before either store exists. The positive control wraps the real helper, requires its exact key-path invocation, and requires both resulting stores. The selected genesis implementation validates the declaration before acquiring them. No production default or validation rule is weakened.

**Both read-only admission phases.** Installation lines 767–804 retain the actual `_guard` and `_discover`. The wrapper names the restore-gate phase and the later inventory-match phase, and each actual `_state` call must observe SQLite `query_only=1` and a real `SQLITE_READONLY` write refusal. Both ordered observations must precede the real discovery body. Afterward the test requires one guard invocation, restored `query_only=0`, unchanged journal and preserved search path. This matches the selected provider's two separate read-only transactions rather than pretending there is only one observation.

## Concurrent fixture custody

I traced all six changed schedules beginning at runtime lines 542, 573, 626, 720, 761 and 805, together with the exact unchanged shutdown guard and the new runtime custody adapter.

The schedules register their release events, replacement restorers, participants and local cleanup before the relevant effects. The guard releases participants, establishes completion, and only then restores faults or closes resources. An unknown reap escapes as `_UnknownReap`, a `KeyboardInterrupt` subclass. The adapter retains the case and guard on the class, stops the result, and makes instance/class cleanup check the sticky stop before effects. The selected installed unittest source rethrows `KeyboardInterrupt`; it does not turn this condition into an ordinary test failure and continue cleanup. This is a source trace, not an observed runner termination.

The cancellation schedule separately owns completion markers for the request callable and the `entered.wait` callable before submission. The request marker follows the actual service and connection context unwinding. It establishes completion of the fixture-using callable, not death of the shared pool thread. A cancelled awaiter or missing marker cannot establish that boundary. The manually owned event loop is closed only after the guard accepts both markers. Native pool teardown, scheduling and resource-return behavior remain unqualified; I did not infer them from the marker or inspect an unavailable installed AnyIO/Starlette source tree.

The deferred-close schedule records its lifespan exit attempt before making it, prevents an ambiguous second exit, and explicitly reaps the operation before opening a later lifespan. An unknown explicit reap reaches the guard's no-second-reap branch and then the sticky outer stop. Other schedules restore their held opener/finalizer patches only after the participating thread has ended.

The new isolated unittest witness exercises the actual guard and custody adapter with a fake participant. Its two arms require the same primary assertion and a separate release failure. The known-complete arm requires restored state, local/instance/class cleanup and the next case. The unresolved arm requires the retained original primary, release and still-alive evidence, stopped result, no next case or cleanup effects, one join, and the same stop object on explicit later instance/class cleanup requests. It retains the ExitStack, restorers, resources and participant. Both arms are UNRUN and establish no native thread/process result.

## Application record and remaining limits

The maker's provisional application note accurately separates the existing two-second observation controls and 20-ms deliberately pending close from production or acceptance deadlines. I checked the selected PS-129 record and the unchanged guard constants. The added checkpoint observations use the already present 5000-ms fixture allowance, also visible in the selected restore tests; the paired source-checker calls consume the single supplied admission Budget. The accountable hand must append the precise new file-specific application when preparing the next composition. This review does not itself edit or adopt that record.

The patch preserves the existing ordinary and adversarial obligations. It neither converts test counts into coverage nor changes any acceptance floor. Complete host qualification, native dependency behavior, resource ownership, PostgreSQL execution, actual failure-path evidence, full product composition and all later acceptance work remain outstanding.

Read scope: the complete maker report and patch, both changed source regions including every changed function and the new helpers/witness, selected production interfaces and their direct control flow, borrowed setup/helper surfaces, the unchanged guard, focused installed unittest control flow, manifests, identities and the provisional note. Unchanged implementation and unchanged test bodies were not re-reviewed exhaustively; AST identity preserves the prior review scope. Failed path lookups for an inferred settings filename and absent installed dependency directories were corrected or explicitly left outside the claim. They were not security refusals and supplied no behavioral evidence.

No new P0/P1/P2 finding is asserted. Selection of these two source successors is supported; execution and complete-package acceptance are not.
