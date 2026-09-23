# Settlement variable correction

2026-09-19. Root maker; prospective T2 correction under exchange only.

The saved `rehearsal-v2/run01` applied all 139 SQL inputs and ran eight test
methods. It failed with four failure assertions and seven errors, including
subtests. Parent `7496a0405740e5dd2e5ff728e392d65dae258eb952b508e3c1836ec793cbbfe9`
and child `e1c913edc42a477db8473e75dc63e5b5235ab5b5db7c982a5656b767c3cb0dcd`
record failure; the child was reaped and the owned container removed. This
supersedes the static expectation of successful settlement, not the saved history.

Seven errors reached the actual settlement UPDATE and PostgreSQL rejected
`settle_fictional_inference_attempt.outcomes` as a missing FROM-clause reference.
`outcomes` is a local DECLARE variable, not a parameter in the function's implicit
outer block. The outer function name therefore does not qualify that local.
[PostgreSQL 18 block structure](https://www.postgresql.org/docs/18/plpgsql-structure.html)
documents that distinction.

`schema-v5.sql` renames that local to `sample_window`, which is not a column in
the UPDATE target, and uses it directly. The complete six-line source change is
`settlement-variable-v5.patch`. No branch, sample classification, rolling window,
threshold, lock, transaction, grant, probe clock, historical receipt or helper
changes. The failing existing settlement tests are the regression tests; their
expectations remain binding.

| Artifact | SHA-256 |
| --- | --- |
| Preserved schema-v4 | `32af4f415f8a617682f67b26940d622a0572ce7324a743c6166267d04167fa2f` |
| Corrected schema-v5 | `8319ed8e74565097be4d9afb388b5ce2775dd1be3a9d6640b06e069b269333a4` |
| Complete patch | `042709575baa40d6f0b4c2fdbc6821e32cd0650cd4a0d9e2bc332eebed6f784d` |

The failed half-open test separately expected both competing sessions to name
the admin holder as their immediate PostgreSQL blocker. The saved output does
not establish the second session's lock chain. Investigate and instrument that
schedule rather than claiming the probe implementation failed or deleting the
concurrency assertion. Later expired/superseded/commit subtest failures followed
failed settlements that left their probes alive; they are plausibly cascading,
and the corrected actual run must determine whether anything else remains.

Independent correction review, exact successor selection and fresh actual
execution remain required. No successful settlement, complete probe schedule,
production dispatch, landing or platform completion is claimed here.
