# Independent migration-cure v3 recheck — review two

2026-09-14. Reviewer: `/root/migration_cure_review_two`, author of the v2
Unicode-boundary finding, maker of none of the candidate. Model/effort inherited;
actual served identity is not independently established. T0 report-only,
fictional local verification. Only this report and `review-two-*` evidence were
written; no product, canon, historical SQL, ref, gate, protected source, parked
package or deployment was changed.

**SAFE for the bounded v3 runner correction.** My v2 P1 finding is cured by a
complete rejection of the unsupported unquoted alphabet before connecting.
This approves the inspected candidate within its declared transactional SQL
contract; it is not a statement that integration, normal-suite regression
coverage, a landing or deployment is complete. The v2 refusal remains intact.

Bound complete proposed patch:
`37bb165b68e0f2e7bdaee1208932b2872b585e875243cdd44fa255c23755fb75`.
Wrapper: `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c`.
Helper: `daded664f5474edbd285b13c406d642f372768bc06b98e85156fe07fd70ab27c`.

## Exact failure rechecked

I ran my unchanged `v2/review-two-unicode-boundary.py` against v3 using the
original normal-transport PostgreSQL harness. Its source hash remains
`1447bd4c42a2dfeade952b1674b61a0a56eaa9e7bccc5f83f86e3fd573c26311`.
The retained old and new SQL fixture strings compare exactly equal.

The old observation was a committed effect and an empty ledger after an SQL
error, followed by an ambiguous-history retry refusal. The new observation is:

```text
runner exit:     1
stdout:          empty
refusal:         non-ASCII unquoted SQL tokens are unsupported; quote Unicode identifiers
schema survives: false
ledger/effects:  no schema / no effects
```

The unchanged witness passes: one test, 1.734 seconds. No assertion was weakened
and no source value was replaced. The runner refuses during capture before
psql dispatch; the SQL state read independently confirms absence of effects.

## Implementation and positive controls

I compared the actual complete helper with v2 and independently regenerated the
unified delta: it equals `v2-to-v3.patch` exactly. The only functional addition
rejects `source[i] >= 128` before accepting an unquoted word or miscellaneous
token. The accompanying docstring states ASCII-only unquoted tokens. Comments,
supported strings, quoted identifiers and ASCII-tagged dollar bodies have
already been consumed as complete spans at that point. Invalid UTF-8 remains
rejected by the existing whole-source decode. This is a broad restriction on
the unsupported alphabet, not a special case for the failing domain name.
No transport, ledger, lock, transaction, source-slicing or hashing logic changed.

The rejection is a suitably small remedy for this release runner. It avoids
introducing a partial Unicode identifier grammar or a parser dependency. A
future migration needing an unsupported form needs a reviewed contract
extension; rewriting already-applied history to fit the rule is not acceptable.

I independently executed four unchanged test methods selected by
`review-two-controls.py`: the maker's three identifier-contract methods and the
original matrix's `test_quoted_boundaries`. All four passed in 3.400 seconds.
They establish:

- Six unquoted Unicode variants refuse before a deliberately nonexistent
  target database is contacted. They cover initial/interior Unicode, a combining
  mark, different UTF-8 lengths/scripts and upper/lower E suffixes.
- Five ASCII identifier suffix forms do not become E-string prefixes; the
  actual internal COMMIT is recognized and refused without schema writes.
- Unicode comments, quoted domain/function/table identifiers, ordinary values
  and a dollar-quoted routine body execute. The observed values are exactly
  `café — 世界 🕊|first\|café 世界`, and the stored checksum matches the original
  UTF-8 source bytes.
- A genuine E-string with an escaped quote and COMMIT-looking text succeeds,
  alongside ordinary doubled quotes, nested comments, dollar bodies and quoted
  identifiers. The two-migration ledger and returned routine text are checked.

Those are top-level test methods and their named subcases, not separate reviews.
The complete historical inventory at named main
`eb18e296d91b619dfa7359eb26694c789e6d84c7` was independently read through Git
plumbing: exactly 0001–0123, excluding unlanded 0124. All 123 captured under v3
without any source rewrite; every captured digest equals the original bytes.
This review did not rerun the whole 19-test database matrix on v3. The maker's
v3 matrix is supporting evidence attributed to the maker; my independent full
matrix and prior-failure confirmations on v2 remain recorded in the v2 report.

## Evidence and cleanup

| File | SHA-256 |
| --- | --- |
| `review-two-unicode-results.json` | `7f8c62557a60e6aad5b7f878a9f09f11a23fd16b9fa8baba33c321d15b61b192` |
| `review-two-unicode-tests.txt` | `877fbd9de5de10dc66bc1904725542907d5c9c91d7dff7cab5a7d9561f2247c2` |
| `review-two-controls.py` | `c3a2ea6914901d3620226cb74be95ec7975fd99794c96d6e0dc5955b975822f4` |
| `review-two-controls-results.json` | `7ad36ec8066f0a61e016348598c3e6f6adad00483e22a715e940d89cc22d317f` |
| `review-two-controls-tests.txt` | `1894349d801930b165a887733a7f74efde6b71c24e47194b5429c8cf439549b7` |
| `review-two-source-check.json` | `16da8f2e18382ee03652af413345657f5bc6548018c01e691ae7f37449cbb7e7` |

`review-two-integrity.json` also records the equal old/new fixture, both run
shapes, exact observations and cleanup. The owned containers were
`libration-migration-cure-b13906288e71` and
`libration-migration-cure-822eb7d1bc69`. Both used the existing immutable local
image, real PostgreSQL/psql 18.6 on aarch64, network none, no ports or host
mounts, read-only root, temporary database storage, 1 GiB memory, 2 CPUs and a
128-process limit. Both exact-name cleanup commands exited 0. Both test
processes have completed; no test or container remains armed by this reviewer.

All supplied v3 manifest hashes check. Patch apply-check exits 0. The v2 report
and exact witness hashes remain unchanged. Actual `infra/migrate.sh` is still
`051164aa1c4c539529c027b8c02de398fe4ebbafda01287cb5091e92664f9730`;
HEAD remains `8cdf05de0c1f59aa5f3cbb9bbba02f378873e233`.

## Remaining integration conditions

The two-file candidate still includes no maintained normal-suite regression
module. Before integration is complete, preserve meaningful runner tests for
repeat/history/lock/rollback/interruption and the demonstrated lexical refusal
through existing test discovery. A bootstrap-only gate cannot replace those
regressions. This needs ordinary integration work and independent review; no
new oracle row or weakened safeguard is requested.

No full oracle, CI, actual release-host Python/psql qualification, eventual
schema-owner permissions, RDS/IAM/TLS/network transport, server crash/failover,
backup/PITR, reserved enactment or deployment was established here. Python
3.14.3 was used locally. UTF-8 and the known parsing settings remain mechanical
prerequisites. Trusted routine bodies and owner SQL remain trusted; advisory
locking coordinates cooperating release runners, not hostile owner activity.
Ambiguous existing history remains a separate recovery assessment.

**Recorded stop:** return this bounded v3 recheck to the parent. The next work
is the existing integration/authority path, with maintained regression coverage
and its verification. This reviewer authorizes no further source edit,
experiment, landing, activation, purchase or parked-package action, and lifts
no HOLD.

SAFE — bounded v3 code review
