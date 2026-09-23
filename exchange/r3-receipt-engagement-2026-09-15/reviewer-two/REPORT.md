# Independent fold-receipt review two

15 September 2026. **Bounded technical verdict: APPROVED for the exact four-target receipt foundation.** No material candidate defect found in this review. This is T0/off-cliff, exchange-only review. I authored neither implementation nor its design and did not read the other current reviewer's files or conclusions. This is not a formal door, enactment, deployment, full R3 implementation or full-platform verdict.

## Exact subject

| Artifact | Independently verified SHA-256 |
|---|---|
| V2 manifest, 58 sources | `8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57` |
| Four-target own patch | `f7bea88a322ae6e33b273e2944be49605eda40b0b7df834c9d2525a66fc001ac` |
| Cumulative patch | `b4e4350d01f505daefab03ddce8681f3a9253b129371c6a02b3854ab6f91d06d` |
| Migration0128 | `87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517` |
| `fold.py` | `5fb4da854c874d358a07299a61e9d512944b1479f625bf430344196b2693f8c7` |
| `fold_receipts.py` | `a8306f89d67871def406672b6fb70018a2ddfdb8f988c4e5eeb17d7e676093a3` |
| Own maintained tests | `d72d14091fe7699a603261753d5fcd425296c5bfda481d1961eae733897caab0` |
| Selected server54v3 parent | `de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de` |

All 58 candidate hashes and required actual original hashes were checked. Both four-target and cumulative patches reconstructed all target bytes in separate finite copies with zero fuzz/offset. All 54 Python bodies compile. All 54 inherited parent bodies match the selected parent; that is a composition check, not fresh approval of their implementation. Source hashes and the eleven named finite original caller/schema inputs were verified after testing. The full README, interface erratum, consumer seam, copy inventory, own sources, relevant original schema and finite fold/producer call sites informed this review. Earlier failure evidence remains untouched.

## Independent actual PostgreSQL evidence

The first invocation selected **six methods: five passed and one fixture error, 16.732 seconds**. A second invocation selected **two methods: both passed, 16.804 seconds**. Thus six distinct methods have a final successful witness across the two runs, not a fabricated single six-pass run. Helpers/lifecycle were reused from the maker fixture, without inheriting its test suite. No maker 31/38-case total is counted as independent evidence.

1. **Late infrastructure failure and batch atomicity.** Three actual sources are staged: valid, missing-human poison, valid. A controlled SQL trigger raises cancellation only for the third source when two earlier outcome associations actually exist. The public fold raises fixed `FoldOutcomeWriteFailed` with P0F01 cause. Events, quarantine, outcomes, folded flags and new chain state all roll back. Removing that trigger then yields exactly two sealed and one quarantined source. This distinguishes receipt infrastructure failure from ordinary content poison and checks work completed earlier in the batch.
2. **Transaction visibility.** Inside an open transaction the caller sees its provisional sealed association, while a second actual app-role connection still sees pending. Outer rollback leaves that reader pending; a later committed fold makes both readers agree. Post-commit raw-source cleanup preserves the exact sealed receipt, while a wrong actor binding remains unavailable.
3. **Alternative staging reuse paths.** After committed fold and cleanup, COPY cannot recreate the completed source identity. INSERT with ON CONFLICT DO NOTHING cannot recreate it either. An ON CONFLICT UPDATE of another source into that completed identity also fails; the original receipt and unrelated pending source remain intact.
4. **ALWAYS guards under replica mode.** A deliberately privileged owned-fixture connection with `session_replication_role=replica` cannot insert an event with a nonexistent origin: P0F01 and zero event/association rows. After a real quarantined outcome is deleted, identity-changing UPDATE of a legacy row into its old quarantine ID is also refused under that mode. This tests the documented no-DDL trigger boundary, not malicious owner/DDL resistance.
5. **Same-statement cardinality.** One SQL INSERT attempting two outcome events for one pending source fails with P0F01 and rolls back both event rows and their association work. Ordinary folding afterward yields exactly one association. The synthetic SQL rows test association cardinality; their deliberately placeholder canonical bytes do not establish exported chain proof.
6. **Monotone quarantine evidence loss.** Changing original quarantine JSON and restoring it in the same transaction leaves the resolver unavailable after commit. Properly formed ordinary reconciliation fields remain writable, while false→true availability restoration is refused. The first version of this fixture omitted `reconciled_by` and correctly hit the existing `staging_quarantine_reconciled_together` constraint; that error is preserved, and the successor supplies the required fictional actor.

The second run also strengthens the late-fault condition: the fault occurs *only if* two previous outcomes exist, rather than raising a different wrapped fixture error when that precondition is missing. Both own source versions and logs are retained. Neither refinement changed candidate code.

Runtime was existing Python3.12.14 and PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Each run checked worker4319 absent, localhost9820 free and the exact local image; used `--pull=never`, 1GiB/2CPU/256PID limits and label `r3-fold-receipt-reviewer-two-20260915-4319`; then label-checked container/volume cleanup and final absence. Each run binds 259 unchanged inputs and applies 128 finite fictional migrations. No other worker or provider was touched.

## Source conclusions and operational costs

An event with nonnull origin now invokes association creation from its own AFTER INSERT trigger. That association's BEFORE INSERT validator locks the current pending source and compares its exact tenant, nullable subject, literal, actor interpretation and payload to the inserted event. Quarantine insertion validates its original source similarly. The unique association keys enforce at most one outcome per source and prevent reusing a destination. The deferred completion check requires the folded marker at commit. There is no Python second-write window or retroactive null-origin linkage.

The destination checks on both INSERT and identity-changing UPDATE close the documented reuse route; existing event immutability prevents later origin mutation. No permanent raw-source/quarantine foreign key silently adds retention. Sealed event association survives raw cleanup; quarantine availability can only be lost after original evidence changes. The existing falsy/default and explicitly supplied actor policy is preserved rather than elevated into a human assertion.

The resolver is one tenant-scoped SQL snapshot and returns only an exactly matched internal status/ID. Its binding is not proof of the initially prepared payload or human contact, nor an access token. Callers must supply authenticated operation context, enforce current actor and record permissions after their waits, and inspect actual event content as required. Legacy folded rows without association remain unavailable. An unavailable or pending result is not no-effects evidence or retry authority.

Operationally this adds a persistent association row and index writes per folded source, an event-origin unique index, and source row locking for the whole selected batch after the existing tenant chain lock. Exact-ID checks avoid a per-source full-history search by design, but this review is **not a load benchmark or global deadlock proof**. Building the new event index and applying the transactional DDL to a populated deployment need their own migration-window rehearsal; no safe duration or production SLO is inferred from this small fixture. Default deferred constraints remain the supported mode. Immediate constraint overrides and deleting staging before the fold transaction commits remain documented unsupported modes, not silently qualified here.

## Exact diagnostic classification

Under selected D10, these unchanged/new fixed technical messages are routine factual failure diagnostics: **“A fold outcome requires its current pending staging row”; “The sealed outcome does not match its staging source”; “The quarantined outcome does not match its staging source”; “Fold outcomes are immutable”; “A completed staging identity cannot be reused”; “A recorded fold identity cannot be changed or reopened”; “A recorded quarantine identity cannot be reused”; “A quarantine origin requires its exact pending staging source”; “A recorded fold quarantine identity cannot be changed”; “An unavailable quarantine binding cannot be restored”; “A fold outcome must commit with its completed staging row”; “The exact fold outcome could not be recorded”.**

They expose no supplied private values and describe an enforced internal failure, not authority, outward instructions, contact, deletion/retention guarantees or a completed product action. The internal pending/sealed/quarantined/unavailable tokens are likewise limited by the documented resolver contract. This classification is independent; maker claims alone were not accepted. Initial D10/schema/safeguard enactment remains reserved, and no founder authorship is invented.

## Evidence and stop

- Reviewer verification: `e7061ce9e97b12219d54be3acad86db322b34399c0fb3981abf33903e1b2e87f`.
- Original probes: `dbbc67eb4f7a628951608d863afaf7075c47212de2f6a5a174bb64afe5fc66f6`.
- Corrected/refined probes: `93421c76b914e70066458158d8a6e1629db7341192e311830f13cea71607eeaf`.
- First actual PG capture: `195b52c7f9cada5c8dae233ace3e20d5e0244f4892b12c01508bdf5b5b44cfce`.
- Selected successor capture: `1647b384a1a657c6b01d5623d740a1bcdb1804c39a3d5dae9c159e2490970b23`.

Actual receipt/ground/engagement consumers, protected routing, durable operator outcome lookup, initial-payload commitment, exported historical proof, late-signal and terminal/correction acceptance remain separate work. No full oracle, protected scanner, product/canon/Git operation, parked package, secret, spend or activation occurred. Q11/Q12 deferrals and unanswered Q13 do not change this review's authority. Stop at this exact bounded report; the correction producer receives a separate review.
