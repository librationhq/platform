Private full-return preservation,2026-10-16. Source WORK/5228/round3/FINAL-TEXT.md; SHA256 `9b375ec4618b4233586c9cf991581762076b6fd993c9c0aacf58325b9aba5e0a`. Report follows verbatim; no publication/acceptance claim.

---

# 5228 round 3 — independent static recheck

T2, off-cliff. Report-only design recheck against frozen MAIN `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4`. I built none of this protocol. Only this new report was written. No source edit, project import/helper/test/runtime, process probe, browser, Docker, network/install/provider/spend, live key, host change, publication, maker coordination or subagent occurred. Runtime transfer to another qualifier grants this reviewer none. The laws bind.

## Labeled input pins

| Named input | SHA256 and verification basis |
|---|---|
| Registered 5228 round-three brief | `dfe4c26e530bfc7b05b3d6c71510aa92595eaaa36793afb8a8c6831b828db01c` — directly verified this round |
| Complete WORK5226/round3/FINAL-TEXT.md | `cf50f61d776f85e21fc5be028551609ec4a851b3783cb513ee00661aef4fd7f0` — directly verified this round |
| Incorporated round-two protocol | `82c24e472074eb2a81ed07d8133a7832f2488e57d01bc7f07e89d7c204e67526` — verified in prior round; exact amended passages reread |
| Preserved 5228 round-two review | `a12c3e56c168349028aea97efd39d44cd8c5020b229e653febb29d9629675ff5` — retained prior report identity |
| Constitution Card source pin | `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` — retained orientation, not a fresh Card-span hash |
| Vision | `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21` — directly reverified before the prior round's delivery |

No current remote freshness, whole-tree byte audit or runtime instrument result is claimed. The complete round-three protocol was read, including its amendment map, retained-accounting methods, crash windows and test list.

## Verdict

**REVISE ONE REMAINING RESTORE-CONTRACT SEAM; no clean source-ready sign yet.** The earlier worker privacy defect and lifecycle/key race now have coherent concrete repairs. The accounting design also closes its principal local-commit/crash gap with pre-purge independent durable intentions. Its remaining gap is the exact reconciliation admission/epoch/clock transition: normal deletion requires ready/current epoch, while restore deliberately remains reconciling in a new epoch and must process old-epoch intentions before it can become ready.

This is an ordinary bounded engineering repair, not a new founder question or permission blocker. Narrow own-terminal discovery is settled by the reported first intake5 answer. The round-three text correctly limits it to own unacknowledged retained commands under current entitlement, including completed cards, without terminal report/history/raw access. Private provisional ruling312 is not asserted to be on main. I did not reread the unrelated second intake question.

Unknown-POST/reload protection, implementation correctness and runtime qualification remain OPEN. This report does not authorize source edits or transfer runtime.

## Prior findings, checked against actual source

| Prior finding | This round's disposition |
|---|---|
| R5228-R2-1, worker logging exposes raw failures | **Cured at design level** by round3 §5, with actual beat/log/run_forever witnesses still owed |
| R5228-R2-2, lifecycle fence and routine key retirement race | **Cured at design level** by §§3–4, within the explicitly limited synthetic single-process ring scope |
| R5228-R2-3, finite cleanup/accounting consumer | **Substantially repaired; not fully cured**: normal accounting/deletion is concrete, but reconciliation admission and clock reconstruction remain the P1 below |

The worker cure matches the real sink. `worker.py::organ` catches ordinary exceptions and `_Partial`; `_log_beat` prints their report/error strings. The proposed adapter supplies a validated closed count/boolean report and constant failure string, not a driver exception. For an unusable connection even when `conn.closed` remains false, the proposed narrow World rethrow precedes the generic catch. `damper.WORLD` actually includes `psycopg.OperationalError`, so the proposed subclass reaches `run_forever`'s class-only log/reconnect path. The ordinary cleaned-to-IDLE timeout/deadlock path may remain an organ failure. Scope is appropriately narrow: this repairs the new component's entry into existing sinks, not every old worker diagnostic.

The aggregate 100-group and 5000ms visit constraints now apply across all three cleanup kinds, including retained fixture calls. This prevents the previously ambiguous multiplication by class or by transaction. The draft honestly calls the deadline supervised rather than an OS hard timing proof. Actual driver/SQLite deadline and process-crash behavior remain qualification obligations.

The shared/exclusive control fence is now first, with no lock upgrade and no ring mutex held while waiting for the database fence. Existing ratify takes card FOR UPDATE; `_real_state` takes FOR NO KEY UPDATE. Pre-acquiring FOR UPDATE on the same connection therefore avoids a later card lock-strength upgrade, and the revised clock observation honestly defines execution admission rather than a hard commit deadline. The synthetic key lease extends through the transaction and exclusive retirement inventories retained bindings after draining prior preparations. No necessary new cycle with existing DEK→content shredding was established: the command privacy query still takes neither report nor DEK row locks. This does not establish freedom from every implementation deadlock; the exact ordered-clock/interleaving tests remain necessary.

Complete source capture from the same authorization statement, composite staging-key prerequisite, and deferred placeholder-slot commit invariant are now explicit. The deferred trigger must inspect the surviving current slot at outer commit rather than mistake an earlier temporary NEW row image for the final state. That is the stated invariant's direct implementation consequence, not a new design fork.

## Open P1 — R5228-R3-1: restore replay lacks a legal admission path and reconstructible clock basis

**Claim.** The combined contract does not yet define a deletion-reconciliation path that can satisfy its own restore state and normal purge preconditions. It also does not establish how a covered deletion shortened by an in-gap acknowledgement can be replayed against an older restored retention clock.

**Exact source.** Round3 §6 command-group deletion requires every constituent clock due/unpaused, no restore/exit stay, and retention control ready/current epoch. Incorporated round2 §3/§8 makes mode other than ready block private purge and makes old-epoch commands non-executable. Round3 §7 then sets reconciling/new epoch at restore entry, restores safety first, and replays old covered intentions through the same current all-constituent-clock lawfulness predicate before ready. It names no separate reconciliation-mode admission rule, source-epoch/target-epoch relationship, or exemption for the ceremony's own temporary restore stay. `freeze_coverage` takes one epoch argument, while the narrative has already advanced the local control epoch.

This matters against the existing public law: ARCHITECTURE's retention-reconciliation passage requires in-gap destruction to be re-executed and holds restored before clocks resume; it expressly keeps shred clocks paused during reconciliation. `0007_retention_and_residue.sql` provides actual clocks and pauses, including cause=restore, but no automatic distinction between a protective substantive pause and the ceremony's temporary reconciliation barrier. A new adapter must supply that distinction explicitly; a generic due/unpaused predicate does not.

**Falsifiable consequence A.** Start with complete independent coverage for epoch E0, restore a backup containing E0 command metadata that had since been purged, and enter reconciling/E1 as specified. Invoke the ordinary purge admission: it refuses because mode is not ready, the command/covered intention is E0, and any temporary restore pause is active. If ready must wait for parity, the fully covered no-hold case cannot complete. Setting ready or resuming clocks first to get past that refusal would reverse the specified ceremony order. The draft needs a narrow reconciliation entry point, not an implicit bypass buried in an implementation.

**Falsifiable consequence B.** Prepare at day0 with a seven-day recovery deadline. Take a supported backup before acknowledgement. At day1 acknowledge, shortening recovery retention to day2; at day2 complete its lawful purge and independently retain the intention/completion. Restore that older backup at day3, with complete sequence coverage and no hold. The restored clock still expires at day7. The listed independent intention fields retain clock UUID/policy and observation/checkpoint bounds, but no explicit shortened deadline/anchor or acknowledgement-derived effective-clock state. An unchanged current-clock predicate therefore refuses reconstruction as not due. Presence of a completion UUID is not itself a specified mechanism for rebuilding the missing clock change. The corresponding test must demonstrate actual parity, not merely that the service remains safely reconciling.

**Smallest concrete cure.** Add one command-specific `reconcile_retained_deletion` contract, owned by the same module; do not create a generalized restore framework or permit normal purge during reconciling:

1. Under the exclusive control fence, capture the restored/source epoch E0 before advancing to fresh target epoch E1. Freeze and validate the required retained coverage against the explicit source epoch/store/checkpoint interval. Carry E0 and E1 separately; do not query the E0 history as if a new E1 baseline already existed.
2. Permit only that internal adapter, while control is reconciling/E1, to process an exact covered E0 deletion intention. Ordinary prepare/execute/purge remain blocked. This permission never re-enables an old human command, alters its body, or treats an old key as fresh authority.
3. Split the ordinary admission barrier from the substantive retention predicate. The reconciliation adapter may pass its own temporary restore mode/stay under exclusive ownership, while still refusing deletion under recovered or pending legal holds, substantive discovery/exit pauses, unresolved safety, wrong identity/coverage, or a genuinely premature clock. Record reconstructed_deleted/stayed_for_safety/unresolved honestly. Do not globally clear restore pauses or ignore arbitrary pause rows.
4. Make the durable intention carry the exact minimal clock basis necessary to reconstruct eligibility after restore, including class/policy version, applicable nominal deadline and effective anchor/shortening basis for each target clock, plus the protected observation and required safety/sequence references. Alternatively retain every clock-shortening transition in the existing independent safety stream. Choose one explicitly. No operator/card/content/key/digest is needed to record those clock facts. Distinguish restoring a previously effective clock change from inventing a new earlier deadline.
5. Once all required covered operations and safety state reconcile, admit an E1 baseline carrying the resolved current safety state and the E0 coverage/floor relationship; only then commit ready/E1. Missing coverage or unresolved safety keeps the explicit owned debt. Specify the crash-safe ordering of that baseline admission and local ready commit so a restart cannot claim a target-epoch baseline it never retained.

Add two causal tests that use the actual private clocks, adapter and retained fixture: the complete-coverage E0→E1 no-hold case must reach parity without passing ordinary ready admission; the pre-ack-backup/shortened-clock case must erase the resurrected eligible private association, preserve the longer-lived audit as specified, and retain all held cases. No automatic human reratification, false original_completed label or early ready transition may make either test green.

This finding is P1 because it changes the claimed restore/parity verdict and can block a complete implemented ceremony. The current refusal direction is protective; no P0 or actual disclosure incident is asserted. The repair is already inside the assigned fictional command-retention adapter scope and requires no further founder word.

## Closed accounting parts and implementation interpretation

The pre-purge independent intention now precedes local deletion/commit. A crash after local commit but before completion acknowledgement therefore retains an independent deletion intention. A possible orphan is explicitly reconstructed only under current safety, and original completion is not invented. Lost acknowledgement never causes a human command to execute again. This closes the earlier local-commit/replica-gap design defect within the stated fictional durability scope.

Open is retained before its local protective commit; close is retained after local lift. Both uncertainty directions preserve safety. Root's actual ceremonies still have to call the new narrow adapter before integration can be claimed; an arbitrary direct SQL write is explicitly outside its coverage. The report does not pretend an existing complete restore runner was found.

Audit child targets now outlive the shorter recovery map without a map FK/cascade. Their 30-day requester/command association is honestly disclosed. Accounting-floor cleanup terminates metadata generations rather than recursively writing a successor journal/clock. The independent floor advances before local cleanup and may refuse to sacrifice held/pending safety. Its complete baseline/sequence/floor checks must be real SQLite transactions and persisted across the separately restored PostgreSQL fixture; no in-memory replica qualifies that promise.

For implementation, treat the binding-only subgroup's constituent set as its binding row and its own binding clock/pause metadata; it does not delete or wait for the recovery map's otherwise-future seven-day clock. Full recovery-map deletion must include every still-present binding and honor all classes it would erase. This is the natural reading of “its own command subgroup”; lock-order and test source should state the set explicitly so the general “all constituent clocks” rule does not accidentally postpone every 24-hour binding cleanup until day7. Tenant-wide legal-hold and control barriers still apply to both groups. This interpretation is not a new timer or permission.

## Terminal recovery and remaining verification

The narrow terminal extension is now concrete and consistent with the reported settled grant: discovery has no queue membership dependency, yet still filters stable owner, unacknowledged retained slot, complete current source/DEK policy and all-elevated denial. Cursor comes only from a disclosed row; there is no hidden count. The independent recovery panel may render an honest receipt when the selected queue route returns404; that404 neither supplies history nor proves failure. The permitted card link carries no command id and supplies no terminal report text. Ack/purge/revocation removes discovery normally. This grants neither a general history inbox nor access through revoked entitlement.

One backend maker remains a coherent owner for the router/store/migration, performer collector, private audit, fence/key adapter, sanitized worker hook, finite cleanup and independent fictional retained adapter. Frontend recovery depends on it. Ordinary registration of the thirteen proposed settings and the founder grant's public records process remain root's duties before consumers/landing citations; no source or registration act was performed here.

After the one restore-contract amendment, the independent recheck should focus on that delta, not reopen settled terminal authority, restart the whole architecture review or request live keys. Actual tests-first source implementation, PostgreSQL transaction/deferred constraint/race witnesses, actual worker/log/reconnect tests, retained SQLite crash/coverage tests, browser restart/two-tab/current-context behavior, design/accessibility, whole-console resource/latency qualification and oracle remain owed. No AC5, runtime green, implementation acceptance or Phase1 closure is claimed.

## Exact read limits and stop

Read registered round-three brief and complete pinned 5226 round-three report. Reread exact round-two retention/settings/restore paragraphs named by the amendment; retained the prior round-two report/context. New public reads were limited to worker WORLD import, beat/organ/_Partial/_log_beat/run_forever actual paths; intake/damper WORLD definition; route/apply card-lock/transaction/staging passages; triage/ratify actual card lock;0007 pause/hold schema; ARCHITECTURE exact restore/retention law. No unrelated source rereview, broad body search, full corpus/test/migration read, vault, protected lane, sheet, hidden resource, old writer resource, fetch, runtime/state instrument or whole-tree hash/export was used. Named input hashes only. The proposed command_retained_fixture file is future owned implementation, not an existing file inspected or executed here.

No fresh intake5 read was necessary: the first answer and its scope were already relayed by root and are stated in the pinned round-three report. No claim is made to verification of its unrelated second question or to the public landing of provisional312.

Explicit stop: durable review complete within this assigned round. Root owns the single bounded restore-contract amendment and its subsequent independent recheck, ordinary registration/records, source assignment and qualified implementation execution.
