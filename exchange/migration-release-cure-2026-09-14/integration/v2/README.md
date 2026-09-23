# Migration tests: use the existing worker lifecycle

14 September 2026. Root maker, T0/off-cliff preparation under `exchange/`.
The previous integrated candidate is refused for the P2 cancellation cleanup
defect recorded in `../independent-review-two.md`, SHA-256
`7497693e521497fccec751b4db29a6cdce9916450ada415ae6eb388dfc3642fe`.
Root read that report completely. A killed worker cannot run unittest cleanup,
and the old custom UUID container name was outside the existing shard sweep.
The reviewer demonstrated a running survivor and removed that owned survivor.

This version uses `db_util.CONTAINER` and the existing per-worker reset operation
`stop_db()`. Modules run sequentially within their worker; the prior fixture is
reset under that established ownership rule before the new fixture starts.
The test's networkless, bounded container and owner-label check on normal class
cleanup remain. The psql proxy requires the same worker identity. The unchanged
shard sweep can now address that identity after forced worker death. Standalone
probes must explicitly select a checked, unused worker; the preparation driver
requires `SPINE_TEST_WORKER`. It does not allocate a worker on the caller's behalf.

The complete three-file patch is
`04ce05136bf10db9f8ebf53f0cecfacc62da2afd8797cce180814d733bb968fc`.
Test module SHA-256:
`b0fbacec4d7612ef0c14875c8e8be4e458c5c62dc0d532b9ecc7ca0319c10ff3`.
Both v4 product files remain unchanged. `lifecycle-only.patch` exposes the
small test-harness delta; all 18 test method bodies are AST-identical to the
previous candidate (`delta-verification.json`). No sharder, shared helper,
existing test, oracle selection or safeguard is changed.

Root verified the entire module on checked-unused worker 4153, Python 3.12.14
on macOS and real PostgreSQL 18.6/Linux ARM64: all 18 tests passed. The exact
time and command are retained in `tests.txt` and `tests-verification.json`;
capture SHA-256 `954664aa41032c3960f1c00344d2a68967caa624b7a2d7b6e08e64e13dfdb3b0`.
The run includes actual bootstrap/repeat of the 124 local source migrations,
including unlanded 0124; this does not qualify that feature or a deployment.
The owned container was cleaned, the temporary overlay removed, and patch
apply-check passed without applying the candidate to the repository.

Two independent rechecks, including forced-cancellation and adjacent worker
lifecycle behavior, are pending. The earlier integration refusal and all v3
failure evidence remain intact. The SQL correction, integration acceptance,
full oracle/CI, actual release qualification and founder authority are distinct
obligations. Q13 remains unanswered; Q11/Q12 remain deferred. No deployed
database, actual source, index/ref, parked package or HOLD was changed.

Both independent rechecks are now complete and accept the unchanged exact
candidate. Root read both reports in full and verified their hashes and final
verdicts: review one `860eff63c51b9a163b1f16d731e645998b2cbee47d9cc97029ad2f1f9da45a09`;
review two `b35f3cf1fd568f7b71e0919e1824aef4198d0fc475fcbb7c35a63d6610dbb043`.
The first independently verified two sequential runs on worker 4167. The
second used worker 23479 to verify predecessor replacement, actual unchanged
SIGTERM handler/sweep cleanup after worker SIGKILL, subsequent normal tests
and successor teardown. All owned containers and witness scratch directories
were removed. Forced SIGKILL still cannot perform Python temporary-directory
cleanup; the reviewed cure concerns the live container, and the witness's
manual scratch cleanup is disclosed. No full matrix was repeated by a reviewer
solely to duplicate root's 18-test count.

The maintained regression integration obligation is satisfied at candidate
level. The exact full oracle, applicable authority/enactment and release
qualification remain outstanding. No landing or deployment is armed by these
scoped approvals. Earlier refusals remain preserved against their old bytes.
