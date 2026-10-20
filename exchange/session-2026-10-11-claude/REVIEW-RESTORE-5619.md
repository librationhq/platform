# 5619 — independent ordinary review of complete frozen 5610 restoration

**Complete-source judgment: CHANGES REQUIRED.** One additional P1 defect prevents the documented same-session restore continuation after a legitimate protective-clock interruption. Its exact trace and prospective regression witness are in `FINDING-F1.md`. This is a completed static review of the assigned cumulative source, not a partial handback and not a runtime result.

**Evidence/reuse judgment:** the frozen packet identities, complete diffs, method census and preservation claims checked below are supported within their stated static limits. The 31 restoration tests remain **AUTHORED_UNRUN**. They do not establish restoration, crash durability, physical-host recovery, acceptance or readiness.

**Prospective-plan judgment:** repair F1 and independently review the replacement complete composition before dependent qualification. Preserve the separately known 5609 F2 constructor/transaction cleanup dependency. Neither this report nor any positive observation below clears an execution hold, supplies a receipt, adopts source or permits a public act. Existing holds and **5214 round 4 NOT_READY** remain.

## Scope, independence and identity

Assignment 5619 is T2, off cliff, STATIC, owned only by this reviewer. I built none of 5610/5605/5595/5587. I did not consult a current sibling judgment or future 5620 implementation. My earlier 5611 installation-test work was consulted only to verify unchanged borrowed helper identity and count definitions; I do not independently approve that work here.

Let W denote `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16` and H denote `/Users/deepankerseth/.codex/worktrees/libration-hand-2026-10-16/Libration AI Platform`. All paths below resolve under those exact roots. The dispatch brief matched SHA256 `9336d7b7d0f13a951544490df9e242cbf5487b5e07d260af8b935138b1161beb`.

Frozen 5610 identity:

| Item | Bytes | SHA256 |
| --- | ---: | --- |
| `REPORT.md` / identical `FINAL-TEXT.md` | 11102 | `2a018e1e84a75e68871dc47bafde3cbe57169414eab5ceed6c02da3057b32066` |
| `SOURCE-MANIFEST.json` | 5254 | `e49d46743d769d4dce6833fb9b865db0c20b3723944d101e2a2e9119286e4c95` |
| `OUTPUT-INDEX.json` | 4276 | `68becf68c875811b44c5ac863ee3e2e5109f4e94a00fa195d1f23aca164e8aee` |
| `candidate/packages/spine/triage/command_installation_fixture.py` | 60379 | `99793376c050b72fb7cc972d57235569e0a015ff033a962ebb157d80010be222` |
| `candidate/packages/spine/triage/commands.py` | 144171 | `99971ee7d315d897e64e5b21d173cfac8fa8e07939d216b70d5d2817590f9e73` |
| `candidate/packages/spine/tests/test_command_installation_restore.py` | 44239 | `e60c386e32bb1db3eeeb87b774f5795293e90b8588c4963e0ff0648656ef427d` |
| `candidate/docs/fictional-command-restoration.md` | 12947 | `7de0da1df2dd3f26f08bf87ad4b9f9dbb5e4110bd06e5592f48927709716e095` |

The composition reviewed uses **5610 provider and commands in place of 5595 provider and commands**. The two 5595 entries under “unchanged_dependencies” identify unchanged original base/provenance files; they are not simultaneously active versions of those modules. The current implementation uses unchanged 5587 retained accounting, the 5565 candidate migration, existing public schema, and the 5600 caller ownership/admission joins. I have not accepted an implementation assembled by substituting newer cleanup source.

All 39 initial packet/base/dependency identity comparisons matched. Additional identities, including the caller modules and exact schema join, are in `ADDITIONAL-INPUT-IDENTITIES.json`. The local public basis is the explicit object `7d9185acef112b0da5b3123350f9de6e9428066c`; no fetch or remote freshness is implied.

Fresh pin verification produced the Card marker-exclusive SHA256 `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` and Vision SHA256 `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`. The complete goal attachment was read; its SHA256 is `af51155e02452cf3364e298745c2ba51c174c80dc33041cbd1f090ef6ecfb87f`.

## F1 — P1: an external extension with a rolled-back clock blocks admission

The source promises that an independently durable retained admission can be resumed after its PostgreSQL transaction rolls back. That promise fails when a protective accounting clock is created and rolled back in the interval before local restore admission.

The sequence is legitimate and uses ordinary handled exceptions:

1. `begin_command_restore` reaches `restore_retained_admitted` after persisting the key record and retained admission, then aborts before local commit (`commands.py` 1125–1129). PostgreSQL remains the selected source and has no target session.
2. `open_command_safety` retains a new protective open and begins to reconstruct its local accounting clock (1309–1341, especially 1332–1334; `_sync_retained_safety` 1260–1267).
3. `_clock` writes the clock/basis locally and independently commits a retained extension for the pending restore (499–525). A subsequent ordinary exception or local transaction abort removes the local clock/basis, while that extension and safety open survive.
4. On exact reopened admission, `absent_original` considers only initial barrier clocks (1084–1093). The missing extension is excluded from that absence set.
5. The loop over **initial barriers plus extensions** then inserts a pause for the absent extension clock (1134–1139). The actual `0007_retention_and_residue.sql` composite foreign key at 203–205 requires that clock. Admission necessarily fails before the local session exists.

The finalizer's existing absent/orphan handling at `commands.py` 1420–1421 cannot repair this: the documented caller cannot reach it before admission succeeds. Retrying the originating safety hook separately may rebuild accounting, but that is an extra prerequisite outside the documented restore continuation. This finding is failed recovery/liveness, not lost protection or a false-ready disclosure.

The retained transaction and FK are actual dependencies, not guessed interfaces. Unchanged `register_restore_barrier` at 5587 lines 779–795 commits independently through its transaction helper. The 0007 schema file is byte-identical to the named public Git object; SHA256 `3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92`.

The seven coordinator interruption cases do not interleave this aborted protective operation. The new protective-clock case commits the new clock. The absent-original-clock case does not cover an extension. A new controlled witness must establish the exact durable external / absent local arrangement before attempting same-session restore. `FINDING-F1.md` states that arrangement, correction constraints and falsifiable assertions in full. No reproduction was executed.

## Complete-source observations

These are bounded static observations, not independent acceptance of the package despite F1.

**Source selection and history.** `restore_source` re-enters the actual PostgreSQL fence/schema/owner context, compares the explicit selected public inventory and ready receipt, and uses `_known_source` to require exactly one matching historical material snapshot. It does not infer the selected backup from the largest revision. Current material determines the target; old source material is used to validate surviving references. An unknown key, conflicting lineage or contradictory source refuses.

**Pending intent truth and format.** `_restore_rows`, `_state` and `_epoch_proof` bind each pending/complete restore to its exact source, old inventory, desired inventory, target epoch and original pending transition. Completing restoration changes an original pending transition to `restored`, preserves its payload/digest/ID and requires a completed explaining restore. It does not relabel an uncertain original-epoch transaction as `applied`. Unexplained restored markers refuse. The uninstalled predecessor's unmarked experimental four-table journal is explicitly refused rather than silently reinterpreted.

**Upgrade and cleanup dependency.** The optional restore table and transition-state constraint upgrade occur only inside explicit `restore_record`, within the same existing SQLite transaction as the first record. Open-only code does not upgrade. The static AST comparison confirms `_connect`, `open_existing`, `close`, `_transaction` and `genesis` remain unchanged; `_entry` changes its epoch restriction but not its cleanup policy. This supports the maker's disclosure that 5609 F2 remains unresolved. It does not prove SQLite DDL durability or safe handling of the broader interruption class.

**Lock and authority order.** The coordinated hooks require the same budget cursor/connection, an actual outer transaction and the real current control row. They reacquire/compare the exclusive PostgreSQL fence and check active declared owner and selected schema before restore admission, each coordinated deletion group and key/finalization work. The ordinary request hook shares the control fence, compares actual committed inventory and retained ready identity, and does not reconcile a pending restore.

**Deletion, safety and key preparation.** Existing retained coverage owns destruction. Reconciliation checks actual associations, captured clock facts, coverage, protection and outcomes; unresolved or protected associations remain. `restore_prepare` requires every surviving binding key to exist in both selected source and desired target with the same material and creation identity. Only unreferenced key metadata can disappear there. It does not delete a binding to make a key plan fit. The separate absent-original-clock correction preserves original barrier accounting and refuses an unexplained surviving clock; F1 identifies the remaining extension seam.

**Ready order and uncertainty.** Finalization requires all covered outcomes and actual association absence before key preparation. It reconstructs safety, prepares/readbacks the retained target baseline, closes only this session's barriers and commits local ready. A fresh transaction then rereads actual local ready and target keys, acknowledges the exact retained baseline, atomically completes the key journal and finally marks local retained completion. Old prepared human actions become indeterminate; the finalizer dispatches no operator action. Controlled lost-commit-reply tests call the real transaction context exit before raising; they are materially different from raising before commit, but remain prospective.

**Retry and epoch cases.** For a completed current restore, preflight and preparation compare the current committed inventory, so later ordinary rotation is not overwritten by the old restore snapshot. A later restore makes the older session historical. Selecting a coherent older completed source creates a new explicit target using current material. The corresponding row fixture deliberately removes local records newer than the selected source; this is disclosed row replay, not physical-backup evidence.

**Actual callers.** The 5600 API app installs the actual lifespan; that lifespan opens an explicitly configured existing installation and publishes the owned service. The six authenticated command routes dispatch through `CommandService.handle`, which reaches the current admission hook. The worker's configured owner supplies its owned maintenance seam to the actual default beat; that seam uses existing debt-first maintenance and the command World/error boundary. Neither startup nor a request automatically calls this restore coordinator. The proposed restore caller must explicitly own/drain the installation and connection and use the existing bounded visitor/worker wrapper. Source ownership and measured process behavior remain separate.

I found no additional supported restore defect in those inspected mechanisms beyond F1 and the expressly carried F2 dependency. This is not a claim of exhaustive correctness under arbitrary database-owner mutation, all possible schedules or unexecuted runtime behavior.

## Tests, preservation and evidence reuse

`METHOD-CENSUS.json` independently counts definitions:

| File/packet | Test definitions | Meaning here |
| --- | ---: | --- |
| 5595 installation tests | 43 | Unchanged original test dependency census |
| 5611 installation tests | 44 | Static context only; no self-review or source substitution |
| 5587 command tests | 55 | Unchanged dependency census |
| 5587 retention tests | 21 | Unchanged dependency census |
| 5605 restore predecessor | 14 | Historical prospective tests |
| 5610 restore candidate | 31 | All current definitions read; AUTHORED_UNRUN |

No test method was collected or executed by this assignment. Those counts are not actual-case totals, acceptance counts or inherited runtime passes.

All fourteen predecessor restore test names remain and seventeen were added. Twelve old method ASTs are unchanged. The pending-rotation test replaces the overbroad “all applied” assertion with an exact mapping: formerly pending becomes restored and all other states remain unchanged; its original payload/digest checks survive. The covered-retired-key test adds a successful current lease/nonretired-key check before asserting retired lookup refusal. No other predecessor test assertion was removed. Full details are in `ASSERTION-PRESERVATION.json`.

The complete current file uses aliases for fixture setup and helper methods, not subclass inheritance that silently recollects all predecessor test methods. Actual helpers reach the real prospective PostgreSQL/SQLite adapters. The 31 names and maker's provenance buckets sum correctly: nine plus five inherited; eight, four and two authored before their respective corrections; three additional after-production witnesses. The first-authorship chronology is maker evidence, not something AST identity alone independently proves.

The complete cumulative and successor diffs were independently reconstructed and matched exactly:

- `CUMULATIVE.patch`, 103331 bytes; SHA256 `a4fc0cd5cccf3019f585a89d70986e387bfd5582d120406667c1bb8d0bd08b83`.
- `SUCCESSOR.patch`, 60828 bytes; SHA256 `09afe26d0705c92c5c3a7429f732f88045421b2bdf32a6240637a26a6687b580`.

The structural implementation comparison found 37 unchanged, nine changed and thirteen added provider methods; 96 unchanged and five changed command methods, with none removed in either module. Complete current bodies and removed/context differences were read. These checks establish preservation/identity, not semantic acceptance.

No existing actual result is automatically reusable for the changed restore composition. The previously accepted two core actuals remain bounded to their exact subjects; this review neither reopens them nor promotes them into restore evidence. The final caller contract correctly keeps physical source capture, supported checkpoint attestation, independent process concurrency, operating-system crash durability, release-host recovery, filesystem latency, actual runtime DDL behavior and platform performance unqualified.

## Handback and next work

Return this original report unchanged to the accountable hand. Correct F1 in a newly identified source successor, retain the current packet and refusal, author the missing causal witness, and obtain independent review of the complete replacement composition. Integrate any separately reviewed F2 cure only through a fresh, explicit source identity; this report contains no opinion about unseen future bytes. Runtime preparation and qualification still require their existing authority, instruments and holds to be resolved by the accountable hand.

Fresh UTC allocation began **2026-10-20 17:45:19**. The 50-minute deadline is **18:35:19**, with mandatory handback no later than **18:30:19**. The final timing record names the actual handback-preparation observation and confirms it precedes that cutoff.

No target import, compile, eval, test, scanner, helper, SQL, database, native/process inspection, browser, provider, network, package install, host/account change, spending, source adoption, commit, push, merge or public message occurred. No children were spawned. Only admitted reads, hashes, nonexecuting AST/diff work, an explicit local Git-object read and inert report writes under 5619 were used.

**Explicit stop:** review complete; CHANGES REQUIRED; no runtime firing armed. Preserve originals and await a separately registered next assignment.
