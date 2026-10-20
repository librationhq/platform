# 5631 — independent ordinary review of frozen 5622 restoration

**Judgment: APPROVE the bounded restore source contract and the 5619 F1 correction in the exact composition identified below.** This is a completed independent ordinary STATIC review, including the cumulative restoration implementation and its prospective tests. I found no remaining supported restore defect within that contract.

This is **not** approval of complete startup or interruption cleanup safety. The selected old provider/retained dependencies still carry **5609 F2**, and the selected 5600 caller still has the previously identified startup ownership limitation. No later cleanup or runtime successor is silently substituted. All 33 restoration test definitions remain **AUTHORED_UNRUN**. This report establishes no runtime result, receipt, source adoption, acceptance, execution permission or readiness. Existing holds and **5214 round 4 NOT_READY** remain.

## Assignment and independence

Assignment 5631 is **T2, off cliff, STATIC**, owned only under `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5631`.

I made neither 5610 nor 5622. My earlier 5617 runtime work is excluded. My earlier review of 5620 cleanup is not evidence for this composition; 5620 was neither substituted nor consulted in this review. I did not consult root 5627's current bypass judgment, another current reviewer, or a child agent.

The complete dispatch brief matched SHA256 `be99a6871e8468761ec1381a82e471c11f3c7d73d575160422bc9e86cf54f545`. The full goal, supplied door, START_HERE and Codex adapter were read. The Card and applicable fictional-settings/authority text were read; no orientation instrument was executed. Prior whole handoff orientation was retained and its exact hash freshly checked.

Fresh pin results:

| Item | SHA256 |
| --- | --- |
| Handoff | `7a44a2fe1ff223a069ff71f40a067742cd9a39f5c7b8b32a9d013355699a0d15` |
| Card, exact marker-exclusive 3,212-byte span | `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` |
| Vision, opaque identity only | `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21` |
| Complete current goal attachment | `af51155e02452cf3364e298745c2ba51c174c80dc33041cbd1f090ef6ecfb87f` |
| Exact operator-command provisional settings section | `94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f` |

The settings section matches the unchanged implementation binding. It is fictional, provisional and unmeasured; it grants neither runtime execution nor real-campus activation.

## Exact subject and evidence identity

Let W denote `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16` and H denote `/Users/deepankerseth/.codex/worktrees/libration-hand-2026-10-16/Libration AI Platform`. These are exact roots, not alternative source choices.

Exactly three 5622 files replace the corresponding 5610 files:

| File under W/5622/candidate | Bytes | SHA256 |
| --- | ---: | --- |
| `packages/spine/triage/commands.py` | 144220 | `88204fb990cf43c12163d5a8093cf3c4a660b2fafb4e81947943db00c49efc70` |
| `packages/spine/tests/test_command_installation_restore.py` | 54508 | `aafe3642e7c2280c17f4d4203ff9c34b794942c69502870f0484d6aa7c521acc` |
| `docs/fictional-command-restoration.md` | 13635 | `2f69bd7cc73ad6174239d16a0db56fad3306a429e2a2c1747a7d31b485454ac0` |

The active installation provider is **W/5610/candidate/packages/spine/triage/command_installation_fixture.py**, 60,379 bytes, SHA256 `99793376c050b72fb7cc972d57235569e0a015ff033a962ebb157d80010be222`. The retained implementation is **W/5587/candidate/packages/spine/triage/command_retained_fixture.py**, 65,433 bytes, SHA256 `b4084074eb1da28cc1f51665d9d9133bb7d829639183c76a2f253c54ef35d429`.

All seven unchanged dependencies named in the 5622 manifest were checked, including the 5565 migration, 5595 installation helpers, 5587 command and retention tests, and 5600 runtime. The 5600 API/router/worker joins were read as caller context and separately identified. The three replaced 5610 originals were checked and preserved. The original 5619 report and F1 trace were read as the supported refusal to investigate, not as a substitute for inspecting the implementation.

The 5622 report/identical final has SHA256 `bac635dab032b3b5b2876e4e49e9b1c092964fa5bee4f11dd0a1fff2cb11908c`; manifest `5fe79d122ba5a556b0dddb50c967732d9b04e418fb1007b1a164015f15e229f5`; output index `d212ed5ab8f2346fc881c0e5a9e36b652876b0a42b1b98cb09419db35ce459b7`.

All 15 indexed maker outputs match their recorded bytes/digests. The initial identity ledger contains 41 observations of 39 distinct files; this count includes repeated observations of the maker report and manifest. It is a file-identity count, not a test or acceptance count. Additional caller inputs are recorded separately. Every input will be rehashed before handback.

The public schema comparison used the explicit local Git object `7d9185acef112b0da5b3123350f9de6e9428066c:db/migrations/0007_retention_and_residue.sql`. Its bytes equal the actual inspected H file, SHA256 `3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92`. This asserts no remote freshness.

## Why the original refusal is addressed

The original F1 is supported. A retained restore admission can outlive rollback of local admission. A subsequent lawful protective OPEN can independently save an extension and then lose its local clock/basis in a PostgreSQL rollback. In 5610, admission checked missing original clocks but omitted missing extension clocks, then attempted an actual pause insertion for the absent extension target. The real 0007 composite pause foreign key requires that target. The later reconstruction path was unreachable because local admission could not complete.

The correction changes only `begin_command_restore`:

1. At current `commands.py` lines 1077–1080, every surviving registered basis must still have an actual clock. A basis without its clock refuses.
2. Lines 1084–1087 take original barrier clocks, excluding the newly created session accounting clock, and union them with independently saved extension clocks. The absence set now covers both kinds.
3. Lines 1088–1094 preserve the coordinated-provider requirement and explicitly query each absent-basis target under the fence. A surviving clock without its basis refuses. An absence in the basis table alone is never accepted as proof that the target disappeared.
4. Lines 1132–1134 create the new session accounting clock and session normally. Its clock is not wrongly skipped. The retained provider's `register_restore_barrier` refuses extension reuse of an original barrier clock, so an extension cannot reintroduce the deliberately excluded session-accounting identity.
5. Lines 1135–1140 always retain exact local barrier metadata. Only the live pause insertion/update is skipped when both clock and basis are absent. The migration's restore-barrier rows deliberately retain clock/pause UUIDs as accounting values without a foreign key to the shorter-lived target; the actual `retention_pauses` foreign key is unchanged.

This does not delete or rewrite the independently retained extension. It does not generate a replacement admission, target epoch, pause ID, entry time or retention anchor. It introduces no binding deletion and no exception for an unexplained surviving clock.

The unchanged continuation now becomes reachable. `_sync_session_barrier_metadata` at 1405–1427 preserves and verifies the complete original-plus-extension set, tolerating an actually absent target. `_sync_retained_safety` at 1246–1307 derives the accounting UUID from the original safety identity and uses its original observed time as the clock anchor. `_clock` at 499–531 reuses the saved extension's pause and checks its entered time against the original anchor/session entry. It does not mint a fresh interval on a retry.

Finalization calls metadata synchronization and safety reconstruction in that order at 1540–1542, includes the reconstructed clock in its state, and requires the owned pause to exist for a surviving matching clock at 1566–1567. It closes only the session's owned restore pauses. The independently retained hold or discovery OPEN and its separate pause remain active. An active exit retains the existing `exit_stayed` behavior. Accounting for a legitimately absent original target remains possible without recreating that target.

This is a source-supported recovery/liveness cure. It is not evidence that a physical crash, deployment host or runtime has behaved this way.

## Complete restoration contract

I read the complete current commands module, complete frozen installation provider, complete retained provider, complete current restore test file and guide, and the actual relevant schema/caller/test joins. The following conclusions come from those bodies.

**Explicit source and immutable history.** The provider's `_restore_context` requires the same bounded cursor/connection/budget and an actual outer transaction, reacquires the PostgreSQL control fence, compares its current row and checks the synthetic tenant, declared active owner and schema. `restore_source` compares the selected inventory and ready receipt against actual local state. `_known_source` requires a unique matching historical material snapshot; the largest revision is not treated as a source-selection rule. The record retains source, old committed inventory, exact pending intent, desired target, source ready receipt and original retained admission.

**Pending intent truth.** `_restore_rows`, `_state` and `_epoch_proof` require coherent source/target history and explain every `restored` transition through a completed immutable restore record. A pending rotate/retire becomes `restored` only with the separately completed target transition; the original payload, digest and intent ID remain. This does not claim that the original uncertain transaction committed in its original epoch. The format marker and explicit refusal of the uninstalled unmarked predecessor remain.

**Explicit journal extension.** `_upgrade_restore_journal` is called from explicit `restore_record`, inside the existing SQLite transaction. Open-only paths do not upgrade, generate a source, establish a baseline or repair a missing installation. Original transition rows are copied unchanged. This source inspection does not establish the runtime's SQLite DDL/crash behavior. Its existing broader interruption-cleanup defect remains a dependency.

**Three-store ordering.** The PostgreSQL fence precedes independent-store transactions. Supported coverage is checked before a new key record. The key record becomes durable before retained admission and local reconciling commit. Each bounded deletion/finalization hook reacquires and checks actual owner/schema/fence context. Local ready is committed before a fresh transaction reads its actual receipt and target key inventory. The exact retained baseline is then acknowledged; only afterward can the key inventory/journal complete and local completion be marked.

**Coverage and destructive work.** Retained coverage checks the supported floor, explicit checkpoint, source ready receipt, continuous recorded interval and coherent ancestry. An unsupported or compacted backup is not made valid by the correction. Existing deletion reconciliation requires the actual association, the captured clock facts and covered intention. Held, discovery-protected, exit-protected, foreign-restore-protected or unresolved work stays. Reconciliation excludes only the exact current session's owned restore barriers for its eligibility calculation; it preserves original anchors and committed shortening rather than aging a premature clock into eligibility.

**Material retention and retirement.** `restore_prepare` checks every surviving binding against both historical source material and desired target material, including creation identity. It changes only key metadata after existing retained reconciliation has resolved the required associations. It does not remove a binding to make retirement succeed. A covered old reference can be removed by the existing lawful deletion path; an uncovered or protected reference cannot be silently bypassed. A completed current session compares current committed key inventory, so retry cannot overwrite a later ordinary rotation/retirement with its old snapshot. A superseded historical session cannot operate on a newer restore epoch.

**Ready truth and human actions.** The finalizer requires the exact covered outcome set and actual absence of the required associations before key preparation. It preserves the complete retained safety snapshot, reads back its target baseline and checks safety has not changed before local ready. A fresh committed readback, not the pre-commit dictionary, drives acknowledgement. Ordinary provider admission refuses key-pending, retained-pending, reconciling and incompletely acknowledged states. Old prepared actions receive the existing indeterminate treatment; restore never calls the human-action performer. A lost reply remains uncertain until actual records resolve it.

**Caller and visibility boundary.** The inspected 5600 global app installs `api_lifespan`; its six authenticated command routes call the owned `CommandService`. The configured worker supplies owned maintenance to the existing beat. These paths open existing stores; they do not call explicit genesis or this restore coordinator automatically. The guide correctly requires an explicit recovery owner, bounded visitor and safe handle/connection ownership. No reader, discovery scope, setting, principal, permission or public endpoint is added by 5622.

The old 5600 startup ownership race and 5609 F2 cleanup remain outside this positive restore-source judgment. In particular, its caller's read/check/open/publish sequence is not made atomic by this three-file successor, and its old provider/retained transaction/constructor paths have not gained the later cleanup policy. Their remedies require explicit later composition and independent review. I do not sign my own 5617 work through this report.

## Prospective tests and causal discrimination

All **33 current restoration test methods** were read. The count is method definitions, not subtest arms, collected cases, executions or passes.

The old file's entire **44,239-byte content is an exact prefix** of the successor. Its 41 named class/top-level helper and test function ASTs, including all 31 test bodies and assertions, are unchanged. One helper and two test methods are appended. Commands have 101 named class/top-level function bodies: 100 unchanged, one changed (`begin_command_restore`), with none added or removed. The documentation adds the narrow recovery paragraph and preserves the preceding contract and qualification limits.

The first new method has separate hold and discovery arms. It:

- Uses the actual existing installation and source helpers, retaining an old prepared action.
- Stops at the real retained-admission checkpoint and asserts exact key/retained identity with no local target session.
- Calls the actual protective OPEN. Its wrapper calls the real retained `register_restore_barrier` first and raises an ordinary exception only after that call returns.
- Checks independently retained extension and safety records against the absence of local clock, basis, safety row and restore session.
- Reopens and directly resumes the original selected source/session without retrying protective OPEN.
- Checks ordinary preparation refusal before completion, coherent final ready across all stores, original anchor and entry, unchanged extension, reconstructed exact pause, independent protection still open, and no staging effect from the old human action.
- Repeats the completed continuation and checks receipt, record, extension, anchor and closed barrier identity remain unchanged.

That arrangement discriminates the original FK failure; it does not mock the database into returning a desired absent result. It calls the real independent transaction before provoking the real surrounding local rollback path. The held and discovery cases exercise the same underlying path with distinct protective causes.

The new negative commits a real protective clock/extension, removes only its basis in the explicit fictional corruption fixture and requires admission to refuse. It checks unchanged inventory, immutable key record, retained checkpoint, safety snapshot and extension; the unexplained clock survives, the basis stays absent and no local restore session appears. This specifically protects the distinction the broader absence set could otherwise erase.

Existing cases remain for missing original accounting, a committed new protective clock, pending rotation and retirement on both sides of local commit, old sources and retired references, held work, unacknowledged ready state, unknown schema/owner/source, actual deferred admission commit abort, real commit-then-lost-reply wrappers, budget identity, stale completed retry and no human replay. Relevant older retention/safety/lineage witnesses and borrowed setup/operation helpers were inspected.

The complete three-file successor patch was independently reconstructed exactly: **15,803 bytes**, SHA256 `1d97e9b5ef4373d9abd94dd9906879eda8e153172fa6ea22e0393f99b6e757ce`. The final test bytes equal the maker's frozen tests-first snapshot. Byte identity does not independently establish the asserted authorship chronology.

The new extension test is an ordinary handled rollback witness. It is not a process kill, physical restore, filesystem durability result or a protective-operation deferred-COMMIT-abort test. The existing deferred **admission** abort case is preserved and is not reclassified as extension-specific coverage. Those distinctions in the report and guide are correct.

## Evidence reuse, limits and next action

No actual test was collected, imported or run. No earlier actual result is automatically reusable for these changed restoration bytes. Identity, AST preservation and static reasoning are not acceptance. Runtime qualification must still cover the selected complete composition, real database/adapters, actual isolation and interruptions, source capture/checkpoint attestation, independent-store custody and supported restore coverage, plus the applicable host/process/resource requirements.

The next authorized step is for the accountable hand to verify and preserve this original report, compare the separately obtained independent judgment without replacing either, and explicitly compose the selected restore source with any independently reviewed startup/cleanup successors. That later composition must name its bytes and receive the required integration review before any separately authorized qualification. Neither this report nor its approval arms a runtime firing.

Fresh UTC allocation began **2026-10-20 18:36:32**. The 45-minute deadline is **19:21:32**, with mandatory handback by **19:16:32**. The final timing file records the actual completion observation.

Only admitted static reads, hashes, JSON, nonexecuting AST/diff inspection, one explicit local Git-object read and inert writes under 5631 occurred. No target import/eval/compile, tests, helper/scanner, SQL/database, Docker/native/process inspection/probe/signal, provider/network/browser, installation, host/account change, spend, source edit/adoption, receipt, commit/push/merge or public act occurred. No protected inputs or current sibling judgment were consulted. No child was spawned.

One reviewer metadata pass initially omitted the Card's leading newline from its hash span and stopped at its assertion before writing files. The exact marker-exclusive span was then inspected and verified. A few guessed read paths were absent and corrected from explicit manifests/inventory; truncated combined read output was reread in bounded ranges. These were read/metadata preparation errors, not subject executions or service retries.

**Explicit stop: review complete; bounded source APPROVE; all execution and readiness holds remain. No further work or automatic continuation is armed by this reviewer.**
