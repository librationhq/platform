# Storage-v2 independent recheck one

**BOUNDED APPROVE of the storage-v2 cure.** My earlier P1 refusal of checkpoint20 remains unchanged. This successor now refuses the two actual identity-reuse schedules I reported. I found no new material defect in this delta. This is exchange preparation evidence, not a formal landing door, full correction-workflow approval, HTTP/access qualification, P0 or approval of the current migration sequence.

I authored none of the subject implementation. I inspected the frozen README, manifest, complete behavioral/test delta, inherited guard/helper semantics and the relevant staging, receipt and caller contracts. I did not read another current review. The unchanged helper remains a qualified persistence primitive, not an authorization service.

## Subject and source verification

| Artifact | SHA-256 |
|---|---|
| README | `61872c9440df84b2bc362927b2520c2b031aae3cdd7b8e52a28a92d0dae59cd5` |
| Source manifest | `1de9a6f99dadc9490f310e51b285aec70b6e4defb4dd7db2ef18edc8f6a8d1e3` |
| Three-source candidate patch | `44e1ff411f19ed5cbed33d8a5a4d09e75b6ffb02c164df6d9677a14641e87de1` |
| Historical guard/test delta | `771f0374b7b85105b1ba794b60264acce8bb5d61bb1a69bba013735048c8791c` |
| Final allocated migration0130 | `3ebee6dbf8ef0b689c8e0ab87e2428b5babc2bd106c40830bd08167499f299a9` |
| Unchanged correction_operations.py | `e08691ed98b4748ce5f0e96293362cb72c0ba45f849f8a5cdf1601f2019631bd` |
| Maintained product test candidate | `d55e77e99c1e78f3f35dbcd1cbb02cf3afcfe42277d89b4f7621c3e06d9315d8` |

`verify_sources.py` independently checked all submitted and predecessor hashes, the parent/dependency manifest hashes, actual absence of the three submitted originals, Python syntax, and exact reconstruction of both patches without offsets or fuzz. It verified the declared final0130→historical0129 transformation exactly; the measured historical component hashes to `75db585aefb4b7f272bbb2fa0214d09210c9fd0a5f5ce43510e3e0b7f4c19cbc`. It also compared ASTs to confirm that all prior maker methods and all my original probe/helper bodies remain unchanged. The complete original probe file is separately preserved as `upstream-probes.py`.

Result: `source-verification.json`, SHA `8c34b16a9d83da132839e8280ccc48c2709f2506c01acad5c0df79e819e26a78`.

## Why the cure addresses the measured defect

The sole behavior change adds an ALWAYS AFTER INSERT OR UPDATE trigger invoking the existing `keep_correction_operation_input` function. The existing BEFORE trigger remains. The AFTER check runs after the inserting/updating statement has passed its row/key conflict wait. The PL/pgSQL function is VOLATILE, so its ownership query has fresh READ COMMITTED visibility. In the prior counterexample, committed operation ownership is therefore visible before the replacement statement can successfully finish.

The guards remain complementary: the BEFORE check refuses already-visible invalid changes early; the AFTER check catches ownership that became visible during the statement's wait. A rejected statement rolls back its attempted row/identity update. This does not require retaining raw pending input forever or changing the operation's unavailable meaning. It adds no second copy of private content, identity table, grant or permission.

For normal supported producers, the staging INSERT finishes before operation metadata is recorded. Folding inserts the actual terminal association before setting folded=true; the repeated guard accepts that order. AFTER is a row trigger, not a deferred transaction-wide grant. The caller still owns the transaction and must propagate failures as appropriate to its complete act. Same-statement custom producers that depart from the declared staging-then-operation protocol, privileged trigger bypass, and other isolation modes are not qualified by this review.

## Actual independent probes

**6/6 passed, zero failures or errors, 16.504 seconds** in unittest; 16.581 seconds including final checks. The four original probe bodies and helpers are AST-identical to the refused checkpoint review. Two newly authored neighboring controls extend them:

- Original concurrent INSERT: after the actual blocking owner's operation/deletion transaction commits, reuse returns SQLSTATE P0001. No replacement source remains, the original immutable operation still names its staging ID, and its receipt is unavailable.
- Original concurrent identity UPDATE: the same post-wait refusal and retained unavailable operation hold. It does not silently move another row onto the owned ID.
- Original foreign-tenant read/operation-lock control still refuses disclosure/use.
- Original operator-deactivation-during-row-wait control still refuses capture and rolls back operation plus staging.
- A normal caller transaction stages, records the operation and performs actual folding successfully. Later permitted raw payload cleanup and deletion do not change the exact sealed source, reason or receipt.
- Aborting the outer caller transaction **after actual folding** removes the operation and staged/sealed result and leaves the preceding event sequence/hash unchanged. A fresh retry then seals at the correct next sequence with the previous hash, establishing that neither the association nor the fold leaked past rollback.

The prior actual substituted-seal failures remain in the predecessor review. I did not rerun all 28 maker methods or count their green result as independent evidence. The original two write refusals are now directly measured; they prevent the replacement rows that had fed the false sealed receipts.

The owned runner used Python3.12.14 and existing pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Worker `spine-intake-test-pg-4319`, loopback9820, no pull, 1GiB/2CPU/256PIDs, and unique reviewer label were verified. All **273** recorded input hashes were unchanged. Container and volumes were removed only after checking the label; final absence was asserted. No runtime remains.

The runtime was explicitly the historical parent128 plus the mechanically mapped0129 storage component. Candidate sources take precedence over root's historical-original aliases. In particular the recorded selection for `test_approval_review.py` is the parent candidate SHA `01aacba4799f4b04c85dfcf3830e8724b93fd16d235947d7b2b559ebba3c871d`, not the original alias. This is a source-selection assertion, not a claim that this review ran that approval suite. Exact selected paths/hashes are in `pg01/runtime-sources.json`. No live source, numbering overlay or earlier evidence was edited.

| Evidence | SHA-256 |
|---|---|
| Own six-probe source | `b8dc88b331657f9de96aab86a44baac1ef012b72214c0f6107d072be4a9d4141` |
| Preserved original probe source | `3d19f16175b464e4f083d4de63ae129150a62d97d756b39d0192f371d8e17750` |
| Owned runner | `06da0493bc5b0d68720213598abfcb26bfe736626c51f65c9ddadac4473d3757` |
| `pg01-driver.txt` | `403448bdcaead53ee1f01b4bd6a741a57057bf3c97d039cedce61bab63f04442` |
| `pg01/summary.json` | `69180314b7ec3c1ecffb5a585381199385feb159e07ffda8f850dae2438333c0` |
| `pg01/inputs.json` | `2c5bcf409c784e27d48dc7a98d3b564e9ffc156768389b8af8ba754e7b760ef1` |
| `pg01/runtime-sources.json` | `4c77799fb99f4db32b5236e41e6463e96b09c8e602553f8a83ce8d1da0da0b49` |

## Copy and scope

The runtime delta introduces **no new diagnostic or user-facing wording**. It reuses the exact existing internal refusal in a second enforcement point. My prior D10 classification of those strings as routine validation/invariant diagnostics still applies; this is not enacted wording authority or a general privacy promise. The new technical comments and README accurately describe the bounded change and preserve the original refusal.

The checkpoint's broad READ COMMITTED write restriction is unchanged, and full caller compatibility remains outside these six probes. Current protected-record and ancestry checks, initial/final review binding, whole request/staged-content comparison, final HTTP cookie/identity checks after all waits, historical human review proof, C1c, current numbering/P0 integration, the full oracle and reserved enactment remain owed. Unavailable still proves neither absence of effects nor permission to issue a replacement operation. None of those unfinished duties is silently accepted by this storage approval.

No product/canon/Git mutation, protected or parked-source access, provider, account, spending or real-person data belongs to this review. Work stops at this frozen report; later integration and another independent review remain separate acts.

BOUNDED APPROVE — no landing authority
