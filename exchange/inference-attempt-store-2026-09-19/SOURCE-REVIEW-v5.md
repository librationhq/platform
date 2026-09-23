# Independent settlement-variable correction review

2026-09-19. T0, off-cliff, source-only review of a prospective T2 correction. I authored neither this SQL nor its tests. I authored some unchanged retained-pass helpers and earlier source reviews; this is not a fresh independent approval of those helpers. Only this report was written. No target imports, SQL execution, Docker, Git, provider calls or parked-package access occurred.

**Disposition: the exact v5 correction addresses the observed settlement name-resolution defect; no material defect found in this narrow delta. Actual qualification remains outstanding.** This does not approve the independently changed concurrency observer or an execution instrument.

| Read and independently hashed artifact | SHA-256 |
| --- | --- |
| `schema-v4.sql` | `32af4f415f8a617682f67b26940d622a0572ce7324a743c6166267d04167fa2f` |
| `schema-v5.sql` | `8319ed8e74565097be4d9afb388b5ce2775dd1be3a9d6640b06e069b269333a4` |
| `settlement-variable-v5.patch` | `042709575baa40d6f0b4c2fdbc6821e32cd0650cd4a0d9e2bc332eebed6f784d` |
| `CORRECTION-v5.md` | `460d24b391b089d970dff6dd758842458ac927c26cee9495bad0e5c44ef24083` |
| `rehearsal-v2/run01/parent-results.json` | `7496a0405740e5dd2e5ff728e392d65dae258eb952b508e3c1836ec793cbbfe9` |
| `rehearsal-v2/run01/child-results.json` | `e1c913edc42a477db8473e75dc63e5b5235ab5b5db7c982a5656b767c3cb0dcd` |
| `rehearsal-v2/run01/tests.txt` | `2ca376e34f42c05669e8225c69e8fb30282788f1bfbc8918fc6d090b12590fa9` |

The preserved run applied 139 SQL inputs, then entered all eight methods and returned four failures and seven errors, including subtests, with no skips. Seven errors name the real `UPDATE spine.provider_health` and PostgreSQL's missing FROM-clause entry for `settle_fictional_inference_attempt`. Both result records remain `passed: false`. The parent records a reaped child and no input drift. My preceding static reviews missed this defect; the actual failure supersedes their expectation of successful settlement.

I read the complete settlement function, its referenced attempt/admission/settlement declarations, the selected `provider_health` definition in migration 0066 and this schema's four additional probe columns. I compared v4 and v5 mechanically: the supplied patch equals the complete diff, and applying only the six stated substitutions reproduces v5 exactly.

The defective name is a local in the function body's DECLARE block. It is not a parameter or special variable in PostgreSQL's hidden outer block, so the function name does not qualify it. The documented distinction agrees with the observed server error. [PostgreSQL 18 block structure](https://www.postgresql.org/docs/18/plpgsql-structure.html).

V5 consistently calls that local `sample_window` at declaration, aggregation assignment, validation iteration, length calculation, failure count and UPDATE use. The UPDATE target has no `sample_window` column. `outcomes` now denotes the target column or the explicitly qualified `h.outcomes` input. The other locals and parameters do not collide with columns or aliases in their affected statements: `sample`, `bad`, `count_samples`, `stamp` and `ours` are distinct; record fields remain qualified; `value`, `n`, and range alias `x` have no local declarations. The unqualified `opened_at` inside the CASE remains the existing target column, with no local of that name. I found no other local/table ambiguity in this function.

No sample classification, validation predicate, ten-sample window, four-sample floor, half-error threshold, latency threshold, row-lock acquisition, insert/update order, privilege, probe ownership comparison, release clock, exact-retry check or historical-settlement rule changes. A sampled settlement still inserts its immutable receipt and updates health in the caller's transaction; a later error still rolls both back. V5 does not add a catch or partial-commit path.

The half-open schedule's failed requirement that both waiters directly name the admin holder is a separate observation issue. The saved run does not establish its second waiter's actual blocker chain. Later probe-state failures may follow failed settlements, but are not proven cured by this rename. Those assertions and the real settlement/commit-fault tests remain necessary in a fresh reviewed run. No successful settlement, complete concurrency qualification, production dispatch, landing or platform-completion claim follows from this static correction.
