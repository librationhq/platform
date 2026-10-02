# DL1 — exact first-integration gate preparation

**The two-file carry is structurally ready at cached main. Fresh checks, ordinary records and landing remain unperformed.** The tailored unit/standing ceremony governs this candidate; invoking `scripts/land.sh` is not a mandatory substitute for that ceremony.

T0/off-cliff investigation of a T2 protective-test candidate. I made neither DL1 source nor its witnesses. Requested GPT-6.1 Sol High; served-model telemetry is unavailable.

Read clock: **2026-10-02 15:55:06 UTC**. Closure: **2026-10-02T16:02:37.843362+00:00**.

## 1. Exact carry

The cached main ref remained:

`f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`

The reviewed range is:

`aec4670ba83f7613a85f83a33628e2034ffa5c3e..093314c0e658987828ba921c34f4f9c903385780`

Its exact six commits, in order:

1. `8d318543031aadd20317fe71134a646bdf44db74`
2. `6f2cfdaa35d791ec2e932fea6b297ed79ca1a9f7`
3. `bd16bd18dc180d2020f23884150f8c8c7920805b`
4. `c3e62e5c6114fd282169a719fa122164b8bddecb`
5. `2b47437771bb06ccd7913820f73a5529309c476c`
6. `093314c0e658987828ba921c34f4f9c903385780`

Only these two paths change:

| Path | Cached-main/range-base bytes and SHA256 | Reviewed-tip bytes and SHA256 |
|---|---|---|
| `packages/spine/tests/delivery_receipt_model.py` | 2382; `5dc37bce25f19c40447d8321bf578c06b866c5881a870b8787cf21c668cd9725` | 5923; `e9a046e450cc174262b6880b1d840929b84a67c4652f43c5aaa4e720e4149bff` |
| `packages/spine/tests/test_delivery_receipt_matrix.py` | 28568; `c464b9f85688558b8ea3b81043d57286d46fdbc62f7c2a6fa3217c2e38439afc` | 51143; `9894057e978d4623f34337d9b4cc93af08bc364fddd97d6d53c53a95675ecd52` |

**Both cached-main blobs equal their reviewed range-base blobs.** This removes the presently observable overlapping-edit conflict for this carry. It does not substitute for the later cherry-pick, patch-ID and candidate-tree checks.

The range’s binary diff is **32,454 bytes**. No migration, workflow, oracle, binding, canon or map path changes. Neither file is referenced by current `tools/stranger_sources.json`:

- 2603 bytes
- SHA256 `5ad0f49208a540157adc439c2d2c00d776074dcd4da9e7c72a93548acd16e818`

The future carry invariant is:

- Both candidate files equal the reviewed tip’s bytes.
- Every other path equals the selected fresh-main basis until the separately disclosed ordinary-record commit.
- A conflict or changed fresh-main blob is handed back; the landing maker does not improvise a merge.

FD1’s frozen worktree and every other candidate remain outside this carry.

## 2. What the candidate and prior door establish

The candidate contains:

- 64 store-origin receipt cells.
- 144 ordered state pairs: two channels × eight admissible origins × nine destinations.
- 19 guard probes at eight origins per channel: **304 probe writes**.
- 1000 seeded sequences per channel, using fake wires and real store/send/receipt boundaries.
- An explicit empty `NAMED_CONDITIONS` disclosure seam.

The independent model imports no production mover. Its edge/rung claims describe the store and current send implementation, with the canon/evidence-table distinction retained.

The complete saved recheck is **SAFE**, with no blocking finding. Its historical tip run reports **16 tests, OK**, and discriminating sabotage results. It does **not** establish:

- Fresh runtime at the integration candidate.
- Python 3.12/Linux CI.
- Runtime-role RLS.
- Doctrine S2 KEEP-versus-REDUNDANT evidence.
- Full AC-3 or the unavailable twelve named conditions.
- Measured floor attainment.

Preserve these concrete advisories:

| Advisory | Landing treatment |
|---|---|
| A1 | The twelve remain visibly owed. An AMBER move must not silently remove their contribution to the completion claim. Do not invent a replacement row/ID under the current promotion hold. |
| A5 | Record the historical sequence interpretation: 376 SMS and 610 email sequences were wholly lawful; 216 and 184 respectively carried no receipt word. These are prior measurements, not a fresh candidate result. |
| A6 | Name the empty-twelve test as a disclosure pin; its green result proves absence is disclosed. |
| A7 | Send-crash/ambiguity changes must rerun and, where required, rederive this module’s model/law/probes. |
| A12 | Remains SMS1’s debt, not a DL1 completion claim. |
| A14 | Preserve the accept comment’s provenance qualification; no source rewrite belongs in this byte-identical carry. |
| A15 | Preserve the lost-row diagnostic cascade advisory; do not silently reorder reviewed source. |
| A16 | Omit the historical “he answered it” assertion unless the supporting authority is retrievable at the landing basis. |

## 3. Genuine ceremony and required checks

The full unit brief and standing r17 were read. Their tailored ceremony is:

1. Establish the fresh main basis and its actual CI/open-PR state.
2. Carry the six commits with `-x`; prove patch IDs, trailers and two-file byte equality.
3. Prepare the allotted ordinary records.
4. Run the named checks and `check_landing` on the final candidate/message.
5. Push one branch and create one PR, preserving commit/PR equality.
6. Hand back for a different landing door and actual CI. The maker does not merge.

The standing brief explicitly permits the full oracle to be this candidate’s CI when no full local run is named. This is a declared ceremony difference from `land.sh`, **not** permission to omit CI or replace its runner.

### Required commands — prospective only

At the final candidate root, with an explicitly allotted isolated worker/environment:

```text
python3 -B -m unittest packages.spine.tests.test_delivery_receipt_matrix
python3 -B -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii
python3 -B -m unittest packages.spine.tests.test_suite_integrity
python3 -B -m unittest packages.spine.tests.test_tenancy_guard
python3 -B -m unittest packages.spine.tests.test_capability_ledger
python3 -B -m unittest packages.spine.tests.test_archmap
python3 -B tools/archmap.py --check
python3 -B -c 'import sys; sys.path.insert(0, "tools"); import stranger; print(stranger.check_source())'
python3 -B evals/check_landing.py --base origin/main --head HEAD
```

`check_landing` calls its five named checks at lines 1054–1058: sealed, append-only, trailers, digests and person-data. Its result must gate the push directly.

Current CI declares:

- Six Ubuntu/Python 3.12 oracle jobs.
- Locked declared Python dependencies and Node 22/`npm ci`.
- `python evals/run_evals.py` with the actual six-way shard partition.
- The web Vitest job.
- An always-reached aggregate refusing non-success oracle or web results.

The oracle declares canon pins, `spine-statespec`, DB apply and four active covenant checks, including the exact PII command above. No direct paid-model command is declared in these inspected rows; descendant behavior is not thereby cleared.

### Present permission versus hold

| Step | Current boundary |
|---|---|
| Local blob/range/hash/AST preparation | Completed read-only. |
| Fetch/reference checks and main synchronization | **Q36 pending**; no attempt here. |
| Carry/worktree/records/commit/push/PR | Requires the next explicit maker allocation; none performed here. |
| DL1 module, PII/tenancy checks, DB apply | Runtime and DB/container scope are not granted by this task. |
| Architecture-map execution | Held generator scope; do not invoke it. |
| Source-contract execution | Reaches the held published verifier source; not cleared here. |
| Full CI/landing acceptance | Still required; not observed or accepted here. |
| `LAND_VERIFY` | Cannot supply the real landing verdict; not used. |
| Worker219 Docker step | Specifically refused/stopped; no retry or proxy execution. |

## 4. Exact source-release needs, distinct from runtime

These are concrete consumer intersections, not a blanket block from historical metadata:

1. **Public spine-source gate preparation.**  
   `test_tenancy_guard.py` has whole-spine Python walks at lines 564, 616 and 696. The map’s declared walk includes `packages/spine`; its proof-chain read names `packages/spine/proof/verify.py`. The whole-suite gate also discovers the existing test modules. Preparing those real consumers intersects the held public:
   - `packages/spine/api/app.py`
   - `packages/spine/understand/router.py`, including `build_call`
   - held proof/verifier source scope.

   A narrow read-only gate-preparation release must name these consumer reads. This report does not release them, execute them or inspect their contents.

2. **Published verifier source-contract read.**  
   `tools/stranger.py:132–150` reads every fixed manifest member, explicitly including `verifier/verify_libration_export.py`. The two DL1 files require no rebinding, but the prescribed check still reaches that held file. Permission to prepare this source check is distinct from permission to execute the held verifier/landing sequence.

3. **Public migration consumption by the real DB fixture.**  
   `db_util.py:29` selects the public `[0-9]*.sql` migration corpus. `start_db:52–78` starts its own PostgreSQL container and feeds those migration bytes to `psql`. That is an actual migration/apply dependency, including the existing held SQL scope; it cannot be cleared merely by allocating another worker number. No held SQL bytes were opened here.

4. **Copy-helper private metadata branch.**  
   The prescribed `P/scripts/copy-report.py:16–18` discovers private metadata before copying. It was read as public source, never executed, and no referenced private source was followed. The next maker needs an exact lawful disposition for that branch before using the prescribed helper. This is not a request for general private/vault access or an invented alternate runner.

A newly allotted isolated DL1 environment would be different from worker219, but **difference alone supplies no authorization**. Its charge must separately cover the actual DB creation/apply/cleanup and required check execution. It must leave unrelated token maintenance and real-provider/account activity untouched.

Q36 covers synchronization/reference/checkout, not these gate/source/runtime releases.

## 5. Literal evidence and ordinary-record package

All six source reports and the copy helper matched their committed blobs at record pin:

`23d27791ab7799f022867aeec127230a05d31e92`

The six reports total **115,538 raw bytes**:

| Source under P | Bytes | SHA256 | Proposed landed path |
|---|---:|---|---|
| `doors/dl1-delivery-matrix-DOOR-4746/REPORT.md` | 29964 | `4fc1216eeb6f5fc8a9003475c4956264a92775c2245d400cd95851ac1b97526b` | `evidence/doors/dl1-delivery-matrix-2026-10-01/DOOR-4746.md` |
| `doors/dl1-delivery-matrix-DOOR-4746/REPORT-DELTA-C3E62E5C.md` | 17769 | `372fffd39239939ee950b3ae6cf4bfa55fdda24259084ec6a6b8a68981f9c2c4` | `evidence/doors/dl1-delivery-matrix-2026-10-01/DOOR-4746-delta-c3e62e5c.md` |
| `doors/dl1-delivery-matrix-DOOR-4746/REPORT-RECHECK-093314C0.md` | 15236 | `c54ac2f8fc0c015930e2b33f443552b1980ab3f8313665fde212fb961cd67bea` | `evidence/doors/dl1-delivery-matrix-2026-10-01/DOOR-4746-recheck.md` |
| `makers/dl1-delivery-matrix-MAKER-4733/REPORT.md` | 22638 | `0b3a8a7d441b3a0bffb99e77f01644dad047f10512f2929630c709ded38a1575` | `evidence/makers/dl1-delivery-matrix-2026-10-01/MAKER-4733.md` |
| `makers/dl1-delivery-matrix-MAKER-4733/REPORT-FOLLOWUP.md` | 11847 | `d3c7c0efdc51dedba61e3b81fbb13c752a77056e1571b240ad81c470b2cc9168` | `evidence/makers/dl1-delivery-matrix-2026-10-01/MAKER-4733-followup.md` |
| `makers/dl1-delivery-matrix-CURE-MAKER-4794/REPORT.md` | 18084 | `7a1da9d43ebe5e28054b06358f0a1c5d294445ed43bd0a923bea014ee25bed04` | `evidence/makers/dl1-delivery-matrix-2026-10-01/MAKER-4794.md` |

Copy helper: **9388 bytes**, SHA256  
`41203bad03da2d8494d44d18b9cc9c3f9ec9177351a68932f2ab80d46fd63517`.

Its existing transformations:

- Redact/disclose account-shaped paths, unregistered addresses and its derived name class.
- Refuse unmatched phone-shaped runs before writing.
- Require independently verified machine-number rows for its marked-number exception.
- Preserve an existing landed copy as a byte prefix or refuse a mismatch.

No transformed copies or machine-number attestations exist from this assignment. Source identities do not establish transformed-output acceptance.

### Ordinary records

- **CHECKER_CHANGES:** the unit brief calls for a dated no-instrument-moved note, rather than a numbered entry or rebinding. That proposed note must retain the two-file scope and unchanged four test pins. Current register-write/promotion holds require an exact allotted record action; this task creates none.
- **TESTING_DOCTRINE:** no E* admission. These are isolated store witnesses. Do not append membership or alter the E* denominator.
- **CAPABILITY_LEDGER:** cached-main line 164 still has **G-A3 RED, UNMEASURED**, with no evidence path. The historical landing brief’s RED→AMBER instruction does not override the current explicit promotion hold. Preserve RED unless a separately reviewed, precisely authorized disposition resolves A1 and the hold; invent no new authoritative condition list or ID.
- **HANDOFF_LOG:** one append-only landing record after actual carry/check facts exist.
- **Message/PR:** exact carried bytes, own-report review chain, qualifications, genuine fresh command results, hold disposition, attributable basis and merge-method disclosure. Use truthful Codex attribution; preserve historical carried trailers. Do not invent a served model/session claim.
- Measure the final complete candidate diff against the **700,000-byte** cap. The raw evidence total and carry diff above are not that final measurement.

Rule 36 requires authority predating the citing landing; rule 38 requires retrievable evidence. Rule 28’s could-not-judge treatment requires a green oracle and two non-makers, and never converts an actual refusal into approval.

## 6. Next finite actions and closure

The next maker package is:

1. Resolve Q36 and select the actual synchronized main SHA.
2. Issue the narrow gate-source/runtime and copy-helper dispositions above; retain all unrelated holds.
3. Carry exactly the six commits/two files, stopping on a conflict.
4. Create only the allotted evidence and ordinary records, with promotion scope explicit.
5. Run the genuine named checks and final `check_landing`; preserve raw outcomes.
6. Push/open the single candidate PR only under the next authorized landing charge.
7. Obtain a different landing door and actual complete CI before root’s merge act.

No new audit, product redesign or substitute runner is needed.

**Disclosure:** public historical correlation/session metadata and the copy helper’s private-location metadata were incidentally displayed before the stronger whole-line filter. Neither identifier is repeated here; no private/held source was followed. Contact-bearing fixture lines and later metadata spans were withheld. Sanitized display is not a complete raw-source reading receipt. Truncated output portions were recovered by bounded reads.

No files, refs, worktrees, records, containers or product bytes were changed. No test, import of product, network, account, provider, cost or landing action occurred. No harness refusal occurred during this assignment.

**Stopped after source preparation. DL1 carry preparedness is established at cached main; fresh gate and landing acceptance remain open.**