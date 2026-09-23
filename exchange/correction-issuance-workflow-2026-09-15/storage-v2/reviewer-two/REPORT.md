# Correction storage-v2 — independent review two

**BOUNDED APPROVE of this storage cure.** I found no new material defect in the exact submitted delta. The predecessor's actual substitution refusal remains valid and unchanged; two independently authored executor probes reproduce that failure on checkpoint20 and pass on v2. This does not approve the correction HTTP workflow, current migration sequence, protected-record access, deployment or a landing.

I authored none of the candidate. As expressly assigned, I read reviewer one's report, then inspected the SQL, unchanged helper, both patches and complete candidate tests. My verdict rests on the source reconstruction and independent probes below, not the other verdict or the maker's 28 passes. Work and evidence are confined to this reviewer directory; no product, canon, Git, protected or parked resources were changed.

## Exact subject

| Artifact | SHA-256 |
|---|---|
| Source manifest | `1de9a6f99dadc9490f310e51b285aec70b6e4defb4dd7db2ef18edc8f6a8d1e3` |
| Complete three-source `candidate.patch` | `44e1ff411f19ed5cbed33d8a5a4d09e75b6ffb02c164df6d9677a14641e87de1` |
| Two-source `guard-only.patch` | `771f0374b7b85105b1ba794b60264acce8bb5d61bb1a69bba013735048c8791c` |
| Allocated migration0130 | `3ebee6dbf8ef0b689c8e0ab87e2428b5babc2bd106c40830bd08167499f299a9` |
| `correction_operations.py` | `e08691ed98b4748ce5f0e96293362cb72c0ba45f849f8a5cdf1601f2019631bd` |
| `test_correction_operations.py` | `d55e77e99c1e78f3f35dbcd1cbb02cf3afcfe42277d89b4f7621c3e06d9315d8` |

`verify.py` checked all three candidates, absent actual originals, checkpoint bindings and all60 parent sources. Both patches reconstructed exactly with zero fuzz/offset. Both candidate Python files compiled without bytecode. All33 predecessor class methods/helpers remain AST-identical; this count includes fixture methods, not33 tests. The helper is byte-identical. The runtime migration mapping is exactly the two declared numbering/comment substitutions, hashing to `75db585aefb4b7f272bbb2fa0214d09210c9fd0a5f5ce43510e3e0b7f4c19cbc`.

## Why this addresses the defect

The new ALWAYS AFTER INSERT OR UPDATE trigger invokes the existing VOLATILE guard after row/key waits. Its READ COMMITTED ownership lookup can therefore see the operation that committed during the wait. The earlier BEFORE check remains useful for already-visible ownership. The AFTER check closes the measured visibility gap without adding a second content store, digest, privilege, foreign key or retention rule.

Its ordinary ownership reads use the existing unique `(tenant_id, staging_id)` key. It introduces no new explicit row-lock order. It does add another guard invocation to every staging INSERT/UPDATE, including unrelated literals; the four functional probes are not a staging-throughput or AC-10 qualification. The unchanged write-isolation restriction and caller transaction protocol still apply.

## Actual independent PostgreSQL evidence

**Successor: 4/4 passed, zero failures/errors, 15.921 seconds.** Each concurrency probe observes the actual blocking backend before releasing it.

- **UPSERT after ownership/deletion commit:** `ON CONFLICT ... DO UPDATE` cannot reuse the deleted staging identity; it returns P0001. An earlier successfully staged sibling and its operation, both inside the same still-uncommitted caller transaction, also roll back when the failure propagates. The original operation remains and its receipt stays unavailable before/after folding; zero new outcomes seal. The test's “completed sibling” name does not mean previously committed work was undone.
- **MERGE identity update:** a real key wait followed by owner commit returns P0001. The original receipt stays unavailable. The other unowned source retains its own identity and can seal normally.
- **Current actor and tenant:** an operator-handle change committed while operation capture waits for its staging row is observed and refused. No operation remains; its preexisting source stays pending. A real operator from another fictional tenant with the same handle is also refused, proving that a matching display handle alone is insufficient.
- **Normal stage→operation→fold→cleanup:** two operations staged and recorded within one transaction produce one actual sealed outcome and one quarantined outcome under a targeted fictional canonicalization fault. Raw staging deletion preserves both receipts. Later raw quarantine redaction makes only that receipt unavailable; the good receipt and its original sealed reason remain exact.

**Discriminating predecessor run: 2 tests, 2 expected failures, zero errors, 15.657 seconds.** The exact same UPSERT and MERGE probes accepted identity replacement on checkpoint20 and subsequently returned a sealed outcome for the original binding. Those captures remain in `baseline01/`; no expected assertion was weakened for v2.

The owned runner adapts the maker's finite overlay/fixture setup and selects only my four test methods. It uses Python3.12.14, pinned existing PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, exclusive worker4317/loopback9818, no pull, 1GiB/2CPU/256PIDs and a reviewer ownership label. Successor272 inputs and predecessor271 inputs were unchanged. Both runs verified absence before startup and label-checked container/volume removal afterward. No runtime remains.

Candidate import precedence was asserted: the selected parent approval-review test remains `01aacba4799f4b04c85dfcf3830e8724b93fd16d235947d7b2b559ebba3c871d`, rather than the historical-original alias. This selection does not claim that its test suite ran. Runtime evidence is historical parent128 plus the mapped0129 storage component, not the current allocated migration/P0 composition.

## Copy and remaining scope

The runtime delta adds no text. It reuses **“A correction staging identity cannot be reused”** at the post-wait enforcement point. This is a routine internal invariant refusal under the selected D10 boundary: it describes the rejected persistence operation, grants no action/access and claims neither absence of prior effects nor permission to retry. There is no new founder-authored sentence or enacted wording/guard authority here.

The caller still owes operation locking before later locks, qualified source capture, exact prepared-input versus staged-content comparison, current record authorization and post-wait HTTP session reauthentication. This primitive does not itself provide those controls. Same-statement custom producers outside the stated staging-then-operation protocol, privileged trigger bypass, other write isolation modes, historical human-review proof, ancestry/roles, C1c, current migration compatibility, the full oracle and reserved enactment remain unqualified. An unavailable receipt is not permission to create a replacement operation. No complete issuance-workflow acceptance follows from this review.

## Evidence bindings

| Evidence | SHA-256 |
|---|---|
| `source-check.json` | `f4e8f006c96803cc1f3f6ab018cad52a44d28dfa723788ac46fb80f73caf82a0` |
| `probes.py` | `08070b9b20bbf70d8f74de7a5dfdc7455ec9d5714102705415c934a72d029e3a` |
| `run.py` | `cd21fd87a1ad15ef9cc2c588dc67e0262caa70e0af37708816b869ad63af8417` |
| `pg01/pg.txt` | `106a688bba512a4e83b818b57c47d5cd6fe2f2ff0abacfefceba05abc98013ba` |
| `pg01/summary.json` | `cd21b2e02292d9cbb7f8f0a387bc58b19914d756277a95f950a546ce0ef25efc` |
| `baseline01/pg.txt` | `09e93baa61babe99beb05cb3012b2ae8fd7d467d859c4f7fd90e06a10d76a07f` |
| `baseline01/summary.json` | `6d115fb453d30ed962d83d3e9c631e1685c6a7d9bc72266bbabcb36e4d2f79fb` |

BOUNDED APPROVE — no landing authority
