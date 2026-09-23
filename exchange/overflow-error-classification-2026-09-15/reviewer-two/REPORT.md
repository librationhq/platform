# Independent review TWO — REFUSE

2026-09-15. T0/off-cliff, exchange-only. The frozen two-target successor needs one P2 caller-consistency correction. The narrower exception classification itself passed the independent transaction challenges below. This is no landing, door, ancestry or full-intake approval.

I authored neither changed validation/classification logic nor the new ordinary test module. I did author earlier, unchanged Quarantine receipt ancestry inside `damper.py` and the selected review helper. This review is independent of the new delta; it does not independently approve my earlier work or the entire inherited files. No current peer review or probes were read. Root suggested the caller seam; I designed and ran its actual comparison independently.

## P2 — Preparation omits the new validation and offers a known-unexecutable review

Candidate `damper.py:435–442,775–778` now rejects every non-null, non-string `reporter_ref`. That is a reasonable implementation of the existing typed input contract. But selected `console/quarantine_review.py:45–59` explicitly removes this field before calling `_validate`. `locked_quarantine_review` calls that helper before issuing its review at113–119. Final re-admission reaches the newly strict `submit_report`; selected `console_api.py:780–781` maps its ValueError-compatible exception to409.

Actual retained fictional inputs produce:

| Private reporter value | Parent review → final | Candidate review → final |
|---|---|---|
| `false`, `0`, `[]`, `{}` |200 →200, anonymous admission|200 →409|
| Fictional nonzero number or nonempty object |200 →500|200 →409|
| `null`, empty or whitespace string |200 →200, stored NULL|200 →200, stored NULL|

Every malformed candidate review says `target.readmittable=true` and supplies a normal commitment and proposal; final necessarily says `reporter_ref must be a string or None`. This gives the operator a review/confirm loop that cannot succeed on unchanged input. `quarantine_read.py:189–194` explicitly describes offering an act that cannot take the row as a false recovery affordance. The newly broken falsey forms establish delta ancestry; the truthy forms expose an older preparation gap rather than a newly introduced500. The README's signature/ValueError compatibility observation is true but insufficient to establish caller compatibility.

This is **not** an observed private-value leak, false success, reconciliation or lost-data claim. All six refused candidate finals leave the complete sampled queue, quarantine, staged events, report, envelope, content-key and card rows unchanged. Neither fictional private marker appears in GET, review or final. Preparation itself is side-effect free.

Minimum correction: validate the actual private reporter field during preparation using the same rule as final, with a permitted refusal that never echoes its value; retain final validation and anonymous/null/blank compatibility. No new allowed vocabulary, reader fields, policy or founder decision is needed. Do not restore accidental non-string anonymous admission merely to make this comparison green.

Exact independent witness: `probes.py:22–49`, SHA256 `f9f5c28f9294460d94aebba91cda588e070ec8bd12b92d40e02590c09954234b`. The assertion that preparation must refuse fails in all six candidate subcases, after the actual final and rollback/privacy checks have been recorded.

## Measured scope

- `run.py`: four methods,38.089s; three pass, one fails in six subcases, zero errors. Besides the caller controls, invalid direct entry precedes opportunistic drain and all content-key writes. A real deferred PostgreSQL23514 after two successful drain returns aborts the enclosing transaction: both queue rows and all sampled effects return to their prior state, no quarantine is created, and fault removal admits both exactly once. This is a deliberately installed constraint-trigger fault, not a naturally occurring schema defect.
- `run.py --parent`: the same two caller methods,19.007s, pass their explicit parent-characterization expectations. This is ancestry evidence, not validation of the parent's behavior.
- `check_sources.py` on Python3.12.14: all62 selected hashes,60 unchanged parent entries,59 Python compilations,28 maker-evidence bindings, and exact two-target patch reconstruction with zero fuzz/offset pass. Existing changed functions are only `_validate`, `submit_report`, `_drain_locked`; new definitions are only the exception and queued-field helper. All module assignments, including WORLD, are unchanged. Ordinary unittest module loading finds precisely7 unique locally defined methods without starting PG or running a checker/scanner. Earlier host-Python source/discovery captures remain preserved; `source-check-py312.json` is the explicit3.12 result.

Candidate run binds284 inputs; parent run285. No captured input changed. Three fixture lifetimes used only `spine-intake-test-pg-4318`, loopback9819, pinned cached PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, `--pull=never`,1GiB/2CPU/256PIDs, label `overflow-classification-review-two-20260915-4318`. Each was removed with volumes after label verification; both terminal captures confirm absence. No failed fixture launch or harness failure occurred. Quarantine/API controls use the maintained legacy fixture connection; transaction probes explicitly SET ROLE spine_app and reuse the maker's disclosed, hypothetical overflow DELETE grant. Neither qualifies production queue privileges or a hosted role.

## Exact wording classification

Under the selected D10 boundary in `BUILDOUT-WORDING-DECISION-2026-09-14.md:38–48,66`, technical strings require classification by their actual surface:

| Exact new form | Actual surface and classification |
|---|---|
| `reporter_ref must be a string or None` | Observed final409 detail, not merely internal. Its type-failure meaning is factual and eligible as routine validation wording; it contains no submitted value. That classification does not cure the preparation mismatch, authorize new exposure, or enact the initial guard. |
| `queued payload must be an object`; `queued payload is missing {field!r}` | Internal validator diagnostics. The drain persists the exception class, not these messages. No operator-copy/exposure entitlement is granted by calling them technical. |
| `undrainable intake_overflow row: InvalidIntakePayload` | Stored machine reason, read verbatim by the guarded quarantine API. Routine factual classification of an explicit input failure under this candidate; not an infrastructure-blame assertion, human acceptance, or new authority. |

Existing source/tier repr diagnostics retain their text; the selected helper's non-string guard is unchanged. Full frontend rendering was not exercised. Initial wording/guard enactment remains reserved.

## Bound subject and evidence

- Source manifest: `e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d`.
- Two-target patch: `176940266940317b10b97424c21800fbe405071a705afe38024efb5a6d747a3d`.
- Damper: `f33ae4339dd5a960e47981c1a0344b21350aa4515025c42828e71ed3827ac039`; new test: `922f9397e83e0325c55073cddfaa7c2481c5250801634c3183c0af56d73328f7`.
- Candidate result: `30cc92dba3564e0a2d41db8d2bb9070aae4e494fee5826dead69e8352096f8c6`; parent result: `abd060597d2bb5016a73d2da7f05054b4939ff99138e72a8cddd1e923c53d8ef`.
- Python3.12 source/discovery result: `2020798408dcfce9b37a108cf15fbb6a1af09e1ba0db62421cba0f754c061d0e`.

`report-manifest.json` binds these artifacts and finite supporting sources. Existing production DELETE permission, poison-fallback concurrency, retention/shred, current migration/P0 composition, role/proxy configuration, whole worker/intake behavior and full Quarantine qualification remain open. No broad test suite, oracle, browser, provider, install, protected or parked source was used. The frozen candidate and all prior evidence remain unchanged.
