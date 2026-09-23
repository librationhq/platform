# Storage checkpoint independent review one

**REFUSED — P1: a concurrent staging write can reuse a deleted operation source and seal substituted correction content.** This is a bounded review of the historical storage checkpoint, not HTTP/access, the full correction workflow, migration-numbering integration, P0 or a landing door. I authored none of the three subject files and read no other current review.

## Exact subject

The subject is `../storage-checkpoint-20/`, whose `source-hashes.json` is `d349014b1c2db4549bf36643dbe70980969781dada8281439e09a5762f7dd406` and README is `75ef51dd5b080623b6955b39264dd4861bf4a01b0d85dbccd87322280ce12dba`.

| Source | SHA-256 |
|---|---|
| `files/db/migrations/0129_correction_operations_keep_their_input.sql` | `3e5add5976cc82fbac26c092e82aa34125c3b7b5bf3ada67f6c47a503d9e758b` |
| `files/packages/spine/notify/correction_operations.py` | `e08691ed98b4748ce5f0e96293362cb72c0ba45f849f8a5cdf1601f2019631bd` |
| `files/packages/spine/tests/test_correction_operations.py` | `14afc03e50c4b2e6be6383a1b9940c74f5dce39a2bc87c2f230f71135af0949b` |
| Preserved maker `run.py` | `576711631ca5fa54f7b6dda24b5dcec69863713e77120611c8e0be076df81a47` |

All four hashes matched before execution; the Python sources parsed. `source-verification.json` records this, SHA `4223ad9d212c2cdb8538429e5292ddeb7dd89485ffd8cc3f5fb02364747793f8`. My owned runner loads the exact 60-source correction receipt parent and these three additions. It uses only root's authorized two historical input aliases, manifest SHA `3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f`, recording actual paths/hashes in each run. The frozen files and current live numbering were not edited or normalized.

## F1 — P1: the BEFORE check can precede the commit that owns an identity

The `correction_operation_keeps_input` trigger runs **BEFORE INSERT OR UPDATE**. At migration lines 108–113 it checks whether the proposed staging identity already belongs to an operation. READ COMMITTED makes that query current when it runs; it does not make the result remain current across a later uniqueness wait.

The independent schedule uses actual producer/helper/SQL behavior:

1. Commit a genuine `stage_correction` result with the original reason.
2. In transaction A, acquire `lock_operation`, call `record_operation` for that exact pending source, then delete the pending raw staging row. The checkpoint expressly permits raw pending deletion and adds no retention hold. A remains open, so other transactions cannot yet see its new operation metadata.
3. A `spine_app` connection B starts either an INSERT with that staging ID or an UPDATE moving another staging row to that ID. Its proposed payload has the same tenant/card/literal/human actor but a different fictional reason. The BEFORE lookup sees no committed operation and passes. The conflicting original staging row is still deleted only by in-progress A, so B waits.
4. The probe asserts that A's actual backend appears in `pg_blocking_pids(B)`, then commits A. B proceeds and commits its reused identity. No post-wait check refuses the now-owned staging ID.
5. `lock_operation` still returns the original operation's immutable staging ID. Resolving the original `StagedCorrection.binding` now reports `pending` for the substituted row. In the follow-through, actual `fold_staging` seals that row and the original binding returns its sealed event, whose reason is the replacement text.

The conflicting schema key is `spine.event_staging.staging_id`, the existing PRIMARY KEY declared in `0002_sealed_store.sql`. The two writes are an INSERT of the occupied key and an UPDATE of another row to that same key. The probe directly confirms the blocking transaction relationship; it does not separately capture a `pg_locks` lock-type or constraint-name field. The key-conflict interpretation follows those exact statements and the schema. This is not a sleep-only race or a monkeypatched guard.

The deletion uses the owning database role, consistent with the checkpoint's explicit raw-cleanup allowance; the competing replacement write uses actual `spine_app`. No trigger, role restriction, constraint, source hash or isolation requirement is disabled. The operation metadata itself is unchanged. Both transactions use READ COMMITTED. A future HTTP caller's complete proposal check cannot repair a storage identity that later points to different input after the original operation has committed.

Observed substitutions were identical for INSERT and identity UPDATE: original reason `The fictional source omitted a detail.` became `A different fictional reason introduced during cleanup.`. Each follow-through produced `{'sealed': 1, 'quarantined': 0}` and a sealed receipt for the original binding. Thus this is a durable original-input/proof failure, not merely a pending-state display issue. The table preserves the operation ID but fails to preserve what its staging ID originally meant.

The repair must close the post-wait identity-ownership window for both INSERT and identity-changing UPDATE while preserving allowed raw cleanup. A new retention hold or accepting the substituted row as a retry would change the contract rather than cure this defect. I made no implementation changes. The maker should retain these failing witnesses, add the corrected boundary to the maintained tests, and obtain independent rechecks on a new explicitly bound successor.

## Independent execution and controls

| Run | Outcome | unittest duration |
|---|---|---|
| `pg01` — four own cases | Two expected-refusal failures above; two healthy controls pass; zero errors | 16.763 s |
| `fold-followup01` — two own follow-through cases | Both reuse refusals fail and both substituted inputs actually seal; zero errors | 16.631 s |

The passing controls establish that a foreign tenant session cannot read the retained operation or invoke the tenant-bound operation lock, and that an operator deactivation winning an actual row wait refuses operation capture and rolls back the staged correction and operation together. They do not qualify protected-record access, current HTTP cookies, ancestry or the complete access matrix.

Both runs used Python 3.12.14, the exact historical 129-migration composition and pinned existing PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. The exclusively assigned worker was `spine-intake-test-pg-4317`, loopback port 9818, no pull, 1 GiB memory, 2 CPUs, 256 PIDs, uniquely labeled. Both measured 268 unchanged inputs and ended with label-checked container/volume removal and an absence assertion. Total run wall times including checks were 16.812 s and 16.705 s. No runtime remains.

| Evidence | SHA-256 |
|---|---|
| `probes.py` | `3d19f16175b464e4f083d4de63ae129150a62d97d756b39d0192f371d8e17750` |
| `pg01-driver.txt` | `94ad55b22f3ac5b9252ef96d1225333de2a3b22162d2437356db5f7a99b9cd21` |
| `pg01/summary.json` | `86661edd9c60a7960503a87fa3cb87df57ecabb265fa414d484681270d80bc7b` |
| `fold_followup.py` | `de69fbabf4bc6d45dd1dd8379002b6c635b19869d6f8f7b11ac9af3f7ceeabcb` |
| `fold-followup01-driver.txt` | `f0722f01464fac60dec6c666c6f3486d873b357acb2af6306cb751242f972a4c` |
| `fold-followup01/summary.json` | `d44398379411a76590f9f0cd1489a19b408b795f81d4041b1d4ea9a5b35e6234` |

The original checkpoint20 green and prior storage13 red remain historical maker evidence, not independent approval. I did not rerun the twenty methods or substitute their results for these failures.

## Source assessment and D10 classification

The helper's intended division is reasonable: `capture_source` qualifies the current signed artifact hash and actual snapshot/card/lineage/audience, while the SQL guard binds relational identities. Explicitly uncaptured context allows initial correction staging without fabricating a past approval. Recovery reads the immutable captured identity instead of selecting whichever approval is current later. `record_operation` is expressly a low-level primitive: the caller still owes complete request-content comparison, operation locking, current access and final post-wait authentication. These limits are material and accurately disclosed; the storage failure above remains within the narrower guarantee the checkpoint itself claims.

The sixteen unique diagnostic strings in the helper/migration are routine internal validation or invariant-refusal wording under the selected D10 category, in their exact emitting branches. They add no outward instructions, human approval power, privacy assurance or new policy. In particular, a diagnostic saying an identity cannot be reused is a refusal explanation when it fires, **not evidence that all reuse schedules are prevented**. The README's unconditional no-reuse/original-input guarantee is falsified by F1 and must not be repeated as a passing claim.

Exact classified strings: `Correction operations require an owned transaction.`; `Correction operations require READ COMMITTED.`; `The correction source notice is unavailable on this card.`; `The correction operation does not match its actual source.`; `The correction operation requires its actual human author.`; `The correction operation did not return its exact association.`; `Correction operation capture requires READ COMMITTED`; `The correction source is unavailable`; `The correction source references changed`; `The correction operation requires its actual pending source`; `The correction operator is unavailable`; `Correction operation identities are immutable`; `Staging identity and correction input writes require READ COMMITTED`; `A correction staging identity cannot be reused`; `A correction staging identity cannot be moved`; `A pending correction keeps its original input`.

This classification is not reserved enactment. The broad staging-write READ COMMITTED restriction also remains a caller-compatibility obligation, not something established for every writer by these four probes. No full HTTP/UI correction journey, historical human review proof, C1c, portable proof, real-person use, full oracle or landing approval is established here. Only owned review evidence and disposable fictional fixtures were written; canon/product/Git, parked packages, protected sources and providers were untouched.

REFUSED
