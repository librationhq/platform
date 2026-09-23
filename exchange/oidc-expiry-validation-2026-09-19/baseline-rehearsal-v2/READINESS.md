# Paired OIDC v2 instrument readiness

T0, off-cliff independent static review, 2026-09-19. I authored neither paired launcher, the OIDC candidate, nor the eleven tests. I authored earlier HTTP helper versions; this is an independent review of their use and the separately authored v5 host-origin amendment, not a claim of independent authorship review of every inherited helper line.

**No material execution-readiness defect found. Ready for one bounded local run of each exact selection below**, using the selected interpreter, required isolation/cache flags, and externally supplied runner/selection hashes; the cure entry additionally requires its own external hash. This is not a test pass or a landing approval.

| Artifact | SHA-256 |
| --- | --- |
| baseline-rehearsal-v2/run.py | `ff8df6eb381e69325b66a97ff777139d251a167ebc56fb968179119980d8d138` |
| baseline-rehearsal-v2/SELECTION.json | `14a29e3049dfc17a9c62d04b04933dff11ae273da0225af6fd691e3e6d573305` |
| baseline-rehearsal-v2/README.md | `21a07dc5d0f81f83b7684be3733c8e6a84cd39e7c9093e6e941df7c28ab6a2e3` |
| cure-rehearsal-v2/run.py | `d4734d466bff3f8443414e8453ff43694630fc106635a81ab0dd12f84946c2d9` |
| cure-rehearsal-v2/SELECTION.json | `7d10339bf82c366a78422e95b7cb0b203286bee43eb677c7029949eb9855e7bb` |
| cure-rehearsal-v2/README.md | `fe9f0daf3f950c928df4c1ad96029d93a67cbe188027b5df5f38be407a9cc073` |

I read both launchers and their selections/READMEs completely, rechecked all six hashes, and statically parsed both Python files without importing them. The 36 selection/preparation reference occurrences match, including two explicitly bounded provenance spans. My first generic hash pass mistakenly treated a span as a whole file; the corrected span-aware check passes. All nine selected v5 helper functions match their recorded line boundaries and source-segment digests. Both exact HTTP run04 prerequisite records contain `passed: true`; the bound independent outcome is `41dcf61cd903697a3985979de53f4e72d55f2110bbdcb5a7ca20df428f90799d`. I reuse that qualified runtime outcome rather than claim a new runtime audit.

Each variant selects seven complete modules, including three real empty package initializers, and the same eleven exact test identities. Only `packages.spine.api.oidc` changes. The cure wrapper verifies itself and the shared core before calling that core with `candidate01`; its child receives the same hash-checked core via stdin. The two selections differ only in variant and cure-entry binding. The earlier source review remains `../SOURCE-REVIEW.md`, SHA-256 `3e9c32e6230ec4bb56c8069c235becdc6b02e702e91fc0216a7d8f672962518f`.

The exact v5 manifest loader runs before the local plugin-map adjustment in each process. It retains live macOS product/kernel checks and all runtime/host-evidence bindings. The one native-helper adaptation replaces required libpq loading with refusal of every site-package image or libpq image. External OpenSSL hashes and refusal of unrecognized SSL/crypto origins remain. Both exact host image identities and both external OpenSSL images must be observed after real OIDC import; native and host observations are retained before import, after import and after tests. This preserves the explicit host-trust limitation for cache-backed system images and makes no standalone-file digest claim for them.

The selected modules have no third-party import requirement. The child removes site-packages from search, checks actual module origins, refuses all socket creation plus DNS/network/process actions, and receives only PATH in its environment. Real urllib opener initialization remains; public CA file bytes and directory identity are checked without collecting proxy configuration. No database, provider request, unused HTTP framework or replacement signature validator is introduced.

Each variant owns a fresh `run01`; both output directories and parent cache paths were absent at review. The parent enforces the 30-second child timeout through `subprocess.run`, which kills/reaps on timeout, saves outputs and checks input/observed-runtime drift. Interruption observations end at the explicit finalization signal cutoff after the child is reaped; signals after that cutoff are not represented as handled interruption evidence. Exact execution inventory, missing/skip/expected-failure checks, thread observations, cache absence and public-CA drift remain binding. Baseline failure is retained as failure, even when all eleven methods completed.

No target import, launcher execution, test, SQL, Docker or network action was performed in this review. Actual signed-token results and cleanup still require independent outcome review. These instruments do not qualify TLS verification, public CA-directory contents, IdP interoperability, callback/session integration, shared-cache authenticity, a hermetic OS sandbox or the complete platform.
