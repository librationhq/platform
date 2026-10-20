# 5622 — maker successor for the orphan extension admission defect

**PRIVATE SOURCE CANDIDATE / AUTHORED_UNRUN / UNINSTALLED / UNQUALIFIED / NOT_READY.** This packet prepares the bounded correction for 5619 F1. Fresh independent review is required. My original 5619 judgment cannot sign this cure, and the original 5610 packet and CHANGES REQUIRED finding remain unchanged.

Assignment classification declared before editing: **T2, off cliff, STATIC**, maker ownership confined to 5622.

## Result and exact scope

The proposed change makes explicit restore admission account for missing clocks across both the original barrier inventory and retained extension barriers. A durable extension whose PostgreSQL clock and basis rolled back can keep its exact accounting metadata without attempting a pause that violates the live-clock foreign key. The existing retained safety reconstruction can then recreate its protective accounting clock from the original identity and anchor during the same documented restore continuation.

Exactly three immutable successors exist under `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5622/candidate`:

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| `packages/spine/triage/commands.py` | 144220 | `88204fb990cf43c12163d5a8093cf3c4a660b2fafb4e81947943db00c49efc70` |
| `packages/spine/tests/test_command_installation_restore.py` | 54508 | `aafe3642e7c2280c17f4d4203ff9c34b794942c69502870f0484d6aa7c521acc` |
| `docs/fictional-command-restoration.md` | 13635 | `2f69bd7cc73ad6174239d16a0db56fad3306a429e2a2c1747a7d31b485454ac0` |

Manifest SHA256: `5fe79d122ba5a556b0dddb50c967732d9b04e418fb1007b1a164015f15e229f5`.

Complete successor patch SHA256: `1d97e9b5ef4373d9abd94dd9906879eda8e153172fa6ea22e0393f99b6e757ce`.

The frozen 5610 provider and unchanged 5587 retained provider remain the actual implementation dependencies. This packet edits no provider, retained implementation, runtime, migration, settings, canon or active checkout. Known **5609 F2 constructor/transaction cleanup remains open** here. No live sibling source was consumed or substituted.

## Minimal production change

Only `begin_command_restore` changes. Previously its absence set contained original barrier clocks whose basis rows were absent. It now contains missing registered targets from the union of original and extension clocks. The session's own accounting clock remains excluded from that union because this admission creates it before inserting its pause.

The existing live-clock check is reused for every absent registered target: a basis missing while its actual clock survives is a refusal. Both clock and basis absent allow the immutable barrier metadata to remain, while the impossible live pause insertion is skipped. Existing coordinated-authority requirements still apply.

| Observed target state | Proposed treatment |
| --- | --- |
| Original or extension clock and basis both present | Existing pause and metadata path |
| Original clock and basis both absent | Existing coordinated absent-original treatment |
| Extension clock and basis both absent | Same treatment now applies; retain exact extension metadata and defer protective clock reconstruction to existing safety logic |
| Original or extension clock survives without basis | Refuse before local admission |
| Basis survives but actual clock is absent | Existing earlier clock-lock/read check refuses |
| New session accounting clock | Existing creation and pause path, unaffected |

The change does not delete external records, replace a session or pause, move an entry time, grant a new retention interval, remove an independent hold/discovery cause or delete an association to fit a key plan. No other production function or method changes.

The unchanged finalizer first synchronizes retained barrier metadata, already tolerating absent targets, and then synchronizes retained safety. That safety path derives the accounting UUID from the original safety ID, uses the original observed timestamp as its anchor, and reuses the retained extension's exact pause and entered time. The candidate makes that existing path reachable after the previously failing admission seam; it introduces no competing recovery mechanism.

The documentation adds one paragraph explaining direct same-session continuation for a rolled-back extension and the surviving-clock refusal. Its existing limits, caller authority, three-store ordering, original-accounting behavior, pending-intent truth and unqualified runtime obligations remain unchanged.

## Prospective witnesses authored first

At **2026-10-20 18:10:16 UTC**, before the production successor existed, the test candidate and exact original command digest were frozen in `TESTS-FIRST-source.txt` and `TESTS-FIRST.json`. The final test candidate is identical to that snapshot. These are authored source and provenance facts, not executed results.

There are **33 test definitions: 31 unchanged existing definitions plus two new definitions**. The first new definition has hold and discovery subtests; those are not counted as separate method definitions. All are **AUTHORED_UNRUN**.

`test_orphan_extension_after_protective_open_rollback_resumes_exact_admission` uses the actual existing installation and source helpers, with an old prepared human action present. Its setup:

1. Stops at the real `restore_retained_admitted` hook, proving the exact key record and retained admission exist while no local restore session exists.
2. Calls actual protective OPEN. Its wrapper calls the actual retained `register_restore_barrier` first, records the returned arrangement, and only then raises an ordinary `RuntimeError`.
3. Asserts the retained safety open and exact extension survive, while the local accounting clock, its basis, local safety row and local restore session are absent.
4. Reopens the installation and calls the documented same-source admission directly, without first repeating protective OPEN. It checks ordinary API preparation refusal both before and after local admission and before completion.
5. Visits the same session and checks full ready completion, unchanged immutable key record, retained extension, original entry and anchor, reconstructed pause identity/time, active hold/discovery pause and preserved safety open.
6. Checks that the old prepared action cannot execute and has no staging effect. A completed same-source retry must keep the ready receipt, extension, original anchor and closed local barrier unchanged.

`test_extension_surviving_clock_without_basis_refuses_admission` commits an actual protective clock/extension, deliberately removes only its basis in the fictional fixture, and requires direct reopened admission to refuse. It asserts unchanged key record, PostgreSQL inventory, retained checkpoint, safety snapshot and extension; the clock survives, the basis remains absent and no local restore session appears. The existing original-clock negative and committed-clock/absent-original positive cases are untouched.

One shared arrangement helper avoids duplicating the initial retained-pending/local-absent setup. No target helper was invoked during preparation.

A new deferred-commit trigger fixture was considered but not added to this bounded cure. The newly authored causal witness already calls the real retained transaction and reaches ordinary PostgreSQL rollback immediately afterward, with explicit external/local state assertions. A separate commit-abort arm would be a distinct eventual qualification of the protective operation's final commit boundary; it is not claimed by this packet. The existing prospective deferred **admission** commit-abort case remains unchanged, and it is not relabeled as an extension-specific test. Physical crashes, lost operating-system state and separate-process behavior remain outside these controlled witnesses.

## Verification actually performed

The eight dispatched original identities matched before authoring; final verification rechecks those originals and every unchanged dependency. The 5619 report and F1 remain original evidence, with their original digests.

Nonexecuting `ast.parse` succeeded on the two Python candidates. This is syntax analysis, not import, compile, execution or acceptance. Structural comparison found:

- `commands.py`: exactly one changed function, `begin_command_restore`; 100 other named function/method ASTs unchanged; none added or removed.
- Restore tests: all 41 existing named helper/test method ASTs unchanged, including all 31 existing test bodies and their assertions; one helper and two test definitions added; none removed.
- The entire 44,239-byte original test file remains the exact prefix of the new file.
- The final test file equals the frozen tests-first snapshot.
- The candidate contains exactly the three allowed source/document paths.

`STATIC-CHECKS.json`, `TEST-CENSUS.json`, `SOURCE-MANIFEST.json` and `SUCCESSOR.patch` make those claims inspectable. Hashes and AST preservation do not establish that the proposed fix works on a runtime. No test pass, receipt, acceptance change or readiness change is claimed.

## Limits, review and stop

Fresh independent ordinary/bypass examination must judge the complete frozen composition and the new fixture's causal arrangement. The accountable hand must verify this report and exact bytes, keep the original finding, and integrate any separately reviewed cleanup work only through an explicitly identified later composition.

All prior execution holds and **5214 round 4 NOT_READY** persist. No source adoption, target import/eval/compile/test/helper/scanner, SQL/database, Docker/native/process operation, browser/provider/network use, install, host/account change, spend, commit, push, merge or public act occurred. Only admitted file reads, hashes, nonexecuting AST/diff work and inert writes under 5622 were used. No children were spawned.

Fresh allocation started **2026-10-20 18:07:15 UTC**. The 35-minute deadline is **18:42:15 UTC** and handback is due by **18:37:15 UTC**. `HANDOFF-TIMING.json` records the final clock observation.

**Explicit stop:** frozen maker candidate for independent review; no runtime firing armed. Preserve these originals and await a separately registered assignment.
