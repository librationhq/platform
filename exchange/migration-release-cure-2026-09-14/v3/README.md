# Migration release cure v3 — maker checkpoint

T0 fictional local candidate preparation under the parent's explicit instruction.
No product/canon/ref, historical SQL, normal-suite integration, sealed gate,
parked package, vault or deployment changes. The first two candidates and their
independent refusals remain preserved. This is not self-approval or a release.
Model/effort inherited; served identity is not independently established.

At arrival HEAD/main and actual runner still match the original supplied pins.
V2 helper is `3a9ff6b9afddd612cdad3cdfb9f963e96a0f126fd8bf647d60a2349be40ed749`.
Review two's checkpoint and exact Unicode-domain fixture have been read; its
finishing report will be read before this candidate is frozen.

Proposed complete restriction: outside comments, ordinary/E/dollar strings and
quoted identifiers, every source byte must be ASCII. Reject a non-ASCII byte at
capture, before connection. This deliberately declines unquoted Unicode SQL
identifiers rather than attempting a partial Unicode identifier grammar. UTF-8
text within supported quoted/comment regions and all historical bytes remain
unchanged. The existing E-prefix rule then operates only on its supported ASCII
unquoted token alphabet.

Current state: reproducing the exact review-two failure against preserved v2.
Next: add the bounded rule, drive its refusal/positive controls and all required
old transaction/encoding/matrix witnesses, then freeze for independent readers.
No enactment or further scheduled action is armed.

## Frozen v3 maker result

**V3 is prepared and its local suites pass. It remains an unapproved candidate
for both independent readers.** V1 and v2 retain their REFUSED dispositions; this
maker does not overturn them or lift any HOLD. The final review-two report was
read in full and is bound at SHA-256
`078b62fb531b4f8c9690cc829f756663097f5ea8b318a26280971af55e99db09`.

The complete change from v2 is in `v2-to-v3.patch`: one byte-range refusal in the
existing lexer plus its contract documentation. There is no new SQL framework,
parser dependency, transport, migration source transformation or history edit.
The complete proposed product diff remains `candidate.patch`, targeting only
`infra/migrate.sh` and the proposed `infra/migrate.py`. No maintained test-module
or normal-suite integration is included while candidate correctness awaits the
independent readers.

### Exact failure and cure

The unchanged review-two witness first ran against preserved v2 and failed:

```
Ran 1 test in 2.125s
FAILED (failures=1)
```

The captured source contains the legitimate unquoted domain/type literal
`éE'first\'; COMMIT; --';`. The old candidate exited 3 after the later SQL error,
but one effect survived, the ledger was empty, and retry exited 3 as ambiguous.
`old-unicode-results.json` retains the exact source, committed state and retry.

The identical witness source then ran unchanged against v3. V3 exits 1 during
capture with:

```
migrate: REFUSED: non-ASCII unquoted SQL tokens are unsupported; quote Unicode identifiers
```

No schema or effect survives. `unicode-final-results.json` retains that state;
`integrity-check.json` verifies that the old and new fixture source bytes match.
The witness itself remains unchanged at SHA-256
`1447bd4c42a2dfeade952b1674b61a0a56eaa9e7bccc5f83f86e3fd573c26311`.

This is a complete restriction on the admitted unquoted alphabet, not an
exception for one domain name or Unicode character. The scanner advances over
comments and supported quoted regions as whole byte spans. At every remaining
byte position it refuses a byte at or above 128 before accepting an unquoted
word or other token. The E-prefix test consequently operates only within its
stated ASCII identifier alphabet, including digits, underscore and dollar in
identifier continuations. UTF-8 is still validated globally and preserved inside
comments, ordinary/E strings, ASCII-tagged dollar bodies and quoted identifiers.
Unsupported non-ASCII tokens never reach the release connection.

`test_identifier_contract.py` exercises six unquoted identifier variants spanning
UTF-8 lengths, initial/interior Unicode, a combining mark, upper/lower E suffixes
and different scripts. Each refuses before a deliberately nonexistent target
connection. Five ASCII identifier suffix forms expose the real COMMIT and refuse
it. The positive test runs a quoted Unicode domain/type literal, quoted Unicode
function/table names, Unicode comments, Unicode ordinary string text and a
Unicode dollar body on real PostgreSQL. It observes the intended values and
compares the ledger hash with the original UTF-8 source digest. No source bytes
are normalized or replaced.

### Final verification on the frozen candidate

| Suite | Result | Capture |
|---|---|---|
| Exact new reviewer witness, unchanged | 1 test, OK, 1.376s | `unicode-final-tests.txt` |
| Previous review confirmation, unchanged | 3 tests, OK, 2.022s | `confirmation-final-tests.txt` |
| Previous review boundary suite, unchanged | 7 tests, OK, 2.841s | `boundary-final-tests.txt` |
| V2 settings/whitespace suite, unchanged | 5 tests, OK, 3.305s | `settings-final-tests.txt` |
| Original matrix, unchanged | 19 tests, OK, 23.423s | `matrix-final-tests.txt` |
| New explicit identifier contract | 3 tests, OK, 2.928s | `identifier-tests.txt` |

These are separate top-level unittest counts. Suites overlap in properties and
are not a count of independent findings or reviews. Each capture has a matching
`*-results.json` containing command outputs, state observations, container shape
and exact-name cleanup. The original matrix still records all 49 invocation
results, including actual 0001–0123 bootstrap/repeat, pending once, history and
ledger refusals, cooperating release contention across commits, SQL rollback and
retry, before/after-commit psql SIGKILL, source edit after capture, and required
final-query failure. The actual ledger's 123 version/digest rows were separately
compared by this maker with its captured source manifest, and the full repeat
ledger including applied-at timestamps was identical.

`corpus-contract.json` names the exact 123 files at main
`eb18e296d91b619dfa7359eb26694c789e6d84c7`, their digests, and the successful new
lexical check for all of them. Unlanded 0124 is excluded. Existing corpus Unicode
text is preserved; no historical unquoted Unicode token had to be admitted.

### Frozen source hashes and remaining limits

| Artifact | SHA-256 |
|---|---|
| `candidate/infra/migrate.sh` | `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c` |
| `candidate/infra/migrate.py` | `daded664f5474edbd285b13c406d642f372768bc06b98e85156fe07fd70ab27c` |
| `candidate.patch` | `37bb165b68e0f2e7bdaee1208932b2872b585e875243cdd44fa255c23755fb75` |
| `v2-to-v3.patch` | `e56c322417f776496439e52bb34c27e5ed6c32a4200a5df7da18908685905fb9` |
| `test_identifier_contract.py` | `513d97874c1108638a9ff88f95d2e00374f82737ace2ae06b5eebc83990a72d7` |

`source-manifest.json` binds those artifacts and the corpus record.
`integrity-check.json` binds every result file and unchanged reviewer input,
confirms the v1/v2 manifest files remain unchanged, confirms all actual 123 source
files and the actual runner remain unchanged, and records patch apply-check exit
0. Python AST and Bash syntax checks passed. HEAD remains
`8cdf05de0c1f59aa5f3cbb9bbba02f378873e233`; no ref operation occurred.

All owned runs used actual PostgreSQL/psql 18.6 on aarch64 via the unchanged
Docker-exec test transport, the existing immutable image with pull disabled,
unique container names, network none, no ports or host mounts, read-only root,
tmpfs database storage, 1 GiB memory, 2 CPUs and 128-process bound. Every retained
result records exact-name cleanup exit 0. The shared image was retained. No
container, query, oracle or background test remains armed by this maker.

The remaining limits of v2 apply unchanged: Python/psql release-host availability
and supported versions, eventual schema-owner permissions, RDS/IAM/TLS/network
posture, server crash/failover, backup/PITR, full oracle/CI, reserved enactment and
deployment are unqualified. The release remains explicit, owner-DSN-only and
separate from startup. UTF-8 server/client and known parsing are mechanically
required; other top-level settings remain unsupported. Reviewed routine bodies
and owner calls remain trusted; this is not a hostile-owner sandbox. Future SQL
requiring an unsupported dialect needs a reviewed contract extension. An
already-applied file must never be rewritten merely to satisfy the stricter
contract; any such preexisting history needs separate assessment. The actual
qualified 123-file corpus requires no rewrite.

To reproduce, use the earlier reviewer commands with RUNNER set to the v3
candidate wrapper and a fresh RESULTS path under v3. The additional contract
suite is `v3/test_identifier_contract.py`. Keep `PYTHONDONTWRITEBYTECODE=1` when
importing preserved witnesses. The exact scripts used are bound in the integrity
record; neither their expectations nor the existing matrix was changed.

**Recorded stop:** freeze this v3 source and evidence for both independent
readers. No self-approval, normal-suite integration, product/canon/ref edit,
sealed-gate change, parked-package or vault action, full oracle, landing,
activation, purchase, founder decision or scheduled continuation is armed.
