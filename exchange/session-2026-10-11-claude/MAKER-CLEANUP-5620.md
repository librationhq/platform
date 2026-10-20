# 5620 — private maker handback: interrupted store ownership and cleanup

**Status: bounded source implementation complete; UNREVIEWED / UNRUN.** This is
maker evidence for independent review, not a sign-off, execution permission,
acceptance result, or adoption. Existing holds, including 5214r4 NOT_READY,
persist. No source was landed or published. Whole-platform completion remains
the goal; this packet addresses one concrete resource-ownership gap.

## Assignment and timing

Registered maker 5620, T2 off-cliff STATIC. Start observed from the clock:
2026-10-20 17:45:30 UTC. Allocation: 45 minutes. Deadline: 18:30:30 UTC;
mandatory early handback cutoff: 18:25:30 UTC. Final handback observation is
recorded separately in HANDOFF-TIMING.json. No children or sibling judgments
were used. This maker authored the earlier 5610 provider and cannot independently
review this successor. No target was imported, compiled, executed, tested or
connected to a database. No service refusal occurred and no retry/fallback was
attempted.

The full brief and 5609 report were read and their exact pins verified. Required
door/adapter/goal orientation and the precise additional source reads are
recorded in READ-PROVENANCE.json. Original inputs remain unchanged. All writes
belong to this numbered private directory. Exactly four files form the candidate;
intermediate design snapshots and early diffs are preserved as history, not as
alternative implementation sources.

## Concrete problem and correction

5609 F2 identified that a BaseException after a real SQLite connection or BEGIN
could escape before a provider constructor returned its owner. Exception-only
handlers then skipped explicit cleanup. An outer runtime with no returned owner
could not close the partial stores. A failing retained close also prevented the
key close, and a failed transaction cleanup could mask the primary error or skip
handler removal/lock release.

The successor protects both retained and key acquisition layers through return.
Each constructor initializes owned fields, catches BaseException, and explicitly
closes what that layer owns. An unreturned child's private evidence survives
through the outer failure. Closing the parent tries retained and key handles
independently and clears only fields whose close returned successfully. A close
that raises after its effect remains uncertain rather than being declared done.

Each transaction unwinds independent cleanup actions in order: remove the
progress handler, inspect actual transaction state, roll back an observed active
transaction when appropriate, remove read-only query mode, and release the lock.
Each action failure is retained without skipping the later actions. Actual
SQLite state covers a BEGIN that took effect before raising. COMMIT after-effect
ambiguity and a post-commit budget failure do not become fictitious rollback.
The explicit outcome is commit_observed, rollback_observed, no_transaction or
unknown. Cleanup completion and transaction outcome are separate facts.

Exclusive file creation and directory synchronization now preserve descriptor
close uncertainty and simultaneous fsync failure without resetting files or
retrying an ambiguous descriptor. The immediate genesis acquisition body also
preserves its original store interruption through secondary cursor-close and
PostgreSQL transaction-unwind errors. No PG statement, admission check, restore
order, record format or request authorization was added or relaxed.

## Exact caller contract and required later join

The full contract is the candidate document
`docs/fictional-command-store-cleanup.md`. The proposed narrow predicate is
`command_retained_fixture.acquisition_cleanup_complete(error)`.

Only call that predicate on the exception just caught from the exact trusted
fixture acquisition invocation. It validates the exact internally issued
record, module issuer, binding to that exception object, acquisition scope and
completion value. Never trust a generic cleanup_complete attribute, a record
copied onto a different exception, an arbitrary external exception, or a
transaction/close-scope record. This is a private ownership boundary, not a
security mechanism against arbitrary same-process code.

A true result means this fixture's acquired SQLite stores/descriptors were
released without unresolved cleanup failures. It does not mean work rolled
back; a transaction can be inactive and cleaned while its commit result remains
unknown. It gives no authority to retry, reconstruct/reset data, release a PG
pool, declare startup successful or release another component's ownership.
False/missing evidence is unresolved, including a nested acquisition that never
returned and could not attach trustworthy diagnostics.

Ordinary errors retain the fixed ServiceUnavailable outward message. The exact
non-Exception primary interruption is re-raised. Private evidence retains the
primary error, every observed cleanup failure, unresolved owner/descriptor
references and nested transaction outcomes. Its representation is redacted;
none of these objects, tracebacks/locals, materials or SQL are suitable for
public errors/logs. When diagnostic attachment fails, cleanup has already been
attempted and the raising traceback retains the private evidence and attachment
failure. An old certificate on a reused interruption is revoked before attempted
replacement, so failed attachment cannot resurrect stale authority.

**Runtime integration is deliberately outstanding.** Root must integrate the
trusted predicate into the separately owned runtime startup-failure path after
independent review, with independent accounting for all other owned resources.
5620 does not edit that runtime path or release its conservative startup-failed
claim. The existing restore/reconciliation route remains necessary for uncertain
work outcomes. Private evidence must stay within an accountable owner.

## Prospective witnesses and honest verification

There are **27 test methods**, individually listed with line numbers and UNRUN
status in STATIC-CENSUS.json. They wrap actual SQLite connections and actual
operations, using the existing fictional PostgreSQL installation setup; no mock
supplies store answers. The exception and traceback remain alive through resource
assertions. A different thread checks RLock release, since same-thread reacquire
would conceal a leak.

Coverage includes both stores after connection acquisition and BEGIN; ordinary
exception and clean-reopen controls; a nested unreturned retained owner whose
close fails while the acquired key handle closes; each owned close and both
closes failing; progress, rollback, query-only, state-inspection and lock-release
failures without skipping independent cleanup; real transaction state before
and after COMMIT/ROLLBACK; post-commit deadline failures for both stores;
exclusive creation, fsync/descriptor-close uncertainty; primary genesis failure
plus each PG unwind failure; failed attachment; copied and stale same-exception
certificates.

The first 18 methods were written before production edits. The 22-method
snapshot preceded the genesis unwind correction; the 23-method snapshot preceded
stale-certificate revocation. Four final coverage methods were added after
implementation without requiring further behavior changes. Those snapshots and
hashes are retained; this report does not claim all 27 were initially tests-first.

Performed verification was limited to file identity, JSON, nonexecuting AST
parsing/comparison, and direct source reasoning. All three candidate Python files
parse as AST. **No behavioral test passed or failed, because none ran.** No
compile, helper, scanner, runtime/process inspection, SQL/DB, provider, network,
native/browser, installation, host/account or public act occurred.

The AST comparison records exactly these existing changes:

- Provider: _connect, open_existing, close, _transaction, _sync_directory,
  genesis. Its other 53 methods/functions are AST-identical.
- Retained: __init__, create_new, open_existing, close, _transaction. Its other
  34 existing methods/functions are AST-identical. Eight new narrowly scoped
  helper/representation methods implement the shared private cleanup boundary.
- Every restore-related method identified in the census is unchanged; all
  original CREATE string literals in both source files are byte-identical.
- commands.py, the restore tests, restore document, installation tests, schemas,
  migration/settings/guards/bindings and runtime/API/worker sources are not edited.

These are static scope facts, not semantic acceptance. Final identity checking
also reconfirmed all eight pinned packet/dependency inputs.

Fresh repo pin readback during final verification (not represented as a new
whole-document orientation read):

- Card marker SHA256: e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a.
- 1_Vision.md SHA256: 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21.

## Frozen artifacts

All paths below are under this packet's `candidate/`; they are private successors
and new source, not copied into the repository checkout.

| Repository path | Bytes | SHA256 |
| --- | ---: | --- |
| packages/spine/triage/command_installation_fixture.py | 61904 | 7ccabdbeea169d29b02283d5b18567d7687482b196d542826e7296cd48ba43ef |
| packages/spine/triage/command_retained_fixture.py | 71298 | 2525bd7339d4f6c2a2a5a789d3064c8c15249cda3e8a2971c868e923380cbed9 |
| packages/spine/tests/test_command_store_cleanup.py | 26703 | ad547db6985d764d04a589acde10598ff7535161995f7157f524a9ac1964f4c9 |
| docs/fictional-command-store-cleanup.md | 7601 | b381ae67e3932ebc3c859706d13c0e3777aa2818ca5a0b1360bd72682bc2f039 |

SOURCE-MANIFEST.json carries exact original/dependency paths, hashes and the four
final source identities. SHA256:
67e34dc3c63f9015c0271990622e52cbc12a2a5902fab44c77a039bb12161437.

SOURCE.patch is the complete final diff against the two pinned originals plus
the two new files. SHA256:
1f3a8cd98c7bc3e19306ceca2b3c60c77716da96e43849d6696457703f54e891.

REPORT.md and FINAL-TEXT.md are byte-identical. OUTPUT-INDEX.json labels every
owned output with its byte count and SHA256, excluding its own unavoidable
self-reference. It also identifies the parent-owned input brief.

## Limits and next action

1. Independent ordinary and bypass source review remain required. This maker
   gives no self-signature and does not certify that the 5609 finding is accepted
   as closed. Review should challenge the exact evidence-binding/revocation
   boundary, nested-owner preservation, every independent cleanup failure, and
   transaction outcomes at before/after-effect seams.
2. Shared PostgreSQL _entry/_confirm and restore/rotation bodies are unchanged.
   Their wider cursor/transaction cleanup is not certified here. The genesis
   immediate-body preservation is narrower than a complete PG cleanup guarantee.
3. Controlled faults are not physical crash/power-loss or native-library proof.
   Unobserved native acquisition/return/assignment gaps, process termination and
   interpreter failure remain unqualified. No hard wall-clock cleanup/fsync/close
   guarantee has been established.
4. The separate runtime owner must integrate this contract after review and
   preserve its own startup/global-app shutdown accounting. Existing execution
   readiness holds remain; authoring these tests does not admit running them.
5. Once source review and the separate execution prerequisites permit it, run the
   meaningful actual-store witnesses and unchanged installation/restore suites,
   then qualify their integrated runtime joins. Scope/identity/AST evidence alone
   cannot substitute for those results or whole-platform acceptance.

Handing back this bounded private candidate and stopping. No automatic resumption
or dependent execution follows this handback.
