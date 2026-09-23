# Migration cure v2 — independent recheck one

Reviewer: `/root/migration_cure_review_one`, the author of the original refusal,
not the maker of either candidate. Model/effort inherited; actual served identity
not independently established. T0 report-only review and fictional local tests
for a proposed T2/T3 release-integrity change.

**SAFE for this exact two-file candidate within its documented transactional SQL
and trusted-owner boundary.** My three findings against the original candidate
are cured in v2. The original refusal remains valid for the original bytes and
is preserved unchanged. This is neither an integrated full-oracle result nor
permission to enact a reserved change or execute a release.

## Exact binding and preservation

| Proposed artifact | SHA-256 |
| --- | --- |
| `candidate/infra/migrate.sh` | `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c` |
| `candidate/infra/migrate.py` | `3a9ff6b9afddd612cdad3cdfb9f963e96a0f126fd8bf647d60a2349be40ed749` |
| `candidate.patch` | `6cec01b7d898e65e86729f01425345c32545717bdc9d69e2c0ba42d9b05c2b4f` |

I read the v2 README, complete helper, helper diff from v1, additional test suite,
and manifest. All five v2 source-manifest members match their hashes. I applied
the finite patch only to a temporary two-file reconstruction, verified its target
set is exactly `infra/migrate.sh` and `infra/migrate.py`, and compared both result
files byte-for-byte with the candidate. The temporary reconstruction was removed.
No actual implementation, index or ref was changed.

The old source/witness manifest still matches every member. The original review
remains SHA `d1d8244fe60c9bf1615c07700b31e7c190b9b2e51499c9e6b3008e980be89c07`.
`review-one-integrity.json` records these comparisons. No historical report was
rewritten to make this result appear green.

## Findings rechecked by their original witnesses

I ran my original scripts unchanged, setting only RUNNER to the v2 wrapper,
RESULTS to new v2 evidence files, and `PYTHONDONTWRITEBYTECODE=1`.

| Original finding | Independently observed v2 result |
| --- | --- |
| R1: CR ends a PostgreSQL line comment but previously hid COMMIT from capture | Exit 1 in capture: `internal transaction control is unsupported`. No schema, effect or ledger survives. |
| R2: RESET ALL restores `standard_conforming_strings=off` and exposes an internal COMMIT | Exit 1 in capture: only the supported tenant-local SET form is allowed. No schema, effect or ledger survives. |
| R3: ambient LATIN1 execution changes UTF-8 text while checksums pass | Exit 0; the actual stored value is `café`, exactly the source text. The explicit in-migration LATIN1 variant separately refuses before connecting. |

The retained sources are the same sources that previously produced partial
commits and corrupted text. The assertions were not relaxed. The old partial
commit witnesses needed a retry because an empty ledger survived; v2 creates no
schema, so those unchanged witnesses correctly record retry as inapplicable.

My additional independent execution of the maker's settings suite confirms:

- Eleven unsupported settings forms refuse in capture even when the named target
  database does not exist; the failure is not being deferred to connection.
- Combined database defaults of LATIN1, standard strings off and backslash quoting
  off are corrected; stored text is `café|quote'|one\two`, with its original
  source digest recorded.
- Legitimate CR and CRLF comments execute, with the original source digest intact.
  The cure therefore handles the boundary without normalizing historical bytes.
- SQL_ASCII server encoding refuses before application schema creation.
- Vertical-tab and form-feed variants of an internal COMMIT refuse in capture,
  with no schema surviving. The earlier vertical-tab RED remains maker evidence,
  and my green is a fresh execution of the frozen cured candidate.

The seven-case original boundary suite also keeps its passing controls: empty
ledger and missing ledger refuse without effects; a wrong self-record rolls back
the pending migration while preserving the prior successful row; a real
connection failure returns nonzero without a final verified line.

## Minimality and supported contract

Only the proposed helper changes relative to v1. The fixes correct comment and
whitespace tokenization, restrict session controls, and select/check the parsing
and encoding environment before the release lock or any application write.
They preserve the one-session advisory lock, captured source bytes, pending
suffix, strict ledger prefix and checksum insertion before the original COMMIT.
The wrapper's gate word and separate schema-owner DSN are unchanged from v1.
No dependency beyond the already-proposed Python standard library is added.

I independently verified every source digest in `corpus-contract.json` against
the exact named-main 123-file inventory at
`eb18e296d91b619dfa7359eb26694c789e6d84c7`; unlanded 0124 is excluded. No current
file contains CR. The recorded top-level statement inventory identifies the two
tenant-local SET statements in 0001/0092 and the two `spine.harden_graph_ri()`
SELECT calls in 0046/0047. The restricted SET form fits that committed corpus.
I inspected those inventory statements; I did not independently build a second
complete SQL parser to prove its statement census.

The support boundary is intentionally conservative: other top-level SET, RESET,
DISCARD and direct set_config forms require an explicit reviewed contract
extension. Literal or identifier parser-control names may also be rejected even
where a broader SQL engine would regard them as harmless data. That restriction
is an acceptable documented tradeoff for this finite migration contract; it
avoids silently admitting a setting that invalidates the lexical proof.

Reviewed DO/function bodies and called owner routines remain trusted. The helper
does not prove that arbitrary routine code cannot change settings, release a
lock, or otherwise subvert an owner-run release. No such hostile-owner sandbox
is claimed or required by this scoped verdict. The meaningful structural checks
are now consistent with the concrete failures this review exposed.

UTF-8 server encoding is an explicit and mechanically checked prerequisite.
The test transport does not forward host `PGCLIENTENCODING` to container psql;
the ambient-default tests therefore prove the ASCII SQL preamble corrects that
environment. I inspected the additional `PGCLIENTENCODING=UTF8` startup binding,
but do not claim the Docker transport independently qualified that environment
propagation on the eventual release host.

## Execution evidence and limits

| This review's fresh suite | Result |
| --- | --- |
| Original three-case confirmation | 3 tests, OK, 2.497s |
| Original seven-case boundary suite | 7 tests, OK, 3.030s |
| Additional settings/whitespace suite | 5 tests, OK, 3.460s |

These suite counts overlap in their cases. They are not fifteen distinct findings
or independent reviewers. I did not rerun the original 19-test matrix in this
v2 recheck; my independent 19-test v1 reproduction remains historical evidence,
and the maker's reported v2 19-test result remains attributed to the maker.
No full oracle, CI or actual release was run by this reviewer.

| Fresh evidence | SHA-256 |
| --- | --- |
| `review-one-confirmation-tests.txt` | `60994ed37875168dd29e856db35b9924b8da423b664caa862c610ec6c7e6d51c` |
| `review-one-confirmation-results.json` | `b4daa4c4f5de9f508da3b130ba0a739030aae1d42fbb5e4f06e2ec504b6670d6` |
| `review-one-boundary-tests.txt` | `97dc7bb8dcd40f08d136170abd506c57e0819ba00beecb144e8257e071a890c0` |
| `review-one-boundary-results.json` | `625bbac05d24537f20d8589153ad1f00e96c710c2afc6ba380f940ab8dfdebcf` |
| `review-one-settings-tests.txt` | `d0e691ba5b72854eb9df9f8c4139995c6efb5b6aa92aab032da79b9895a83c11` |
| `review-one-settings-results.json` | `9cd3545c5645ad7b94b351d08ec07132c4992ced58c18013a76da85439f8c4e6` |

All tests used real PostgreSQL 18.6/aarch64 through the unchanged transport,
normal mode. Each owned container had no network, published port, host mount or
persistent volume, used the already-local immutable image with read-only root,
tmpfs database storage and bounded resources. Exact-name cleanup exited 0 for
`libration-migration-cure-572005784be3`,
`libration-migration-cure-c630c4d22a66`, and
`libration-migration-cure-1e205d1f51d5`. The shared image was retained.

The real release host's Python/psql installation, schema-owner permissions,
managed database settings, TLS/transport, server crash/failover, backups/PITR and
production operation still need their own qualification. Client-kill evidence is
not a server-failure proof. The full oracle, actual independent door identity,
applicable reserved enactment and deployment authority remain separate. Nothing
here answers Q11/Q12 or acts on any parked package, doctrine HOLD, vault, secret,
cloud resource or real person-data.

**Recorded stop:** this recheck is complete. The next dependent action is the
parent's separate independent review and integration/authority process. No test,
implementation, gate, landing, release or automation is left running or armed
by this reviewer.

SAFE TO LAND

## Integration obligation — explicit scope of the SAFE

The SAFE above judges the corrected runner mechanism and closes R1–R3 for the
bound candidate. It does **not** approve the current two-file patch as a complete
integration package: that patch carries no maintained product regression tests.
The standalone PostgreSQL scripts and captures are retrievable review evidence,
but evidence alone does not make future release-runner changes encounter these
regressions in the ordinary suite.

Before integration is considered ready, carry meaningful release-runner
regressions into `packages/spine/tests/test*.py` through the existing
`evals/statespec_shards.py` discovery. Preserve actual release-runner behavior
coverage: apply/repeat/pending suffix, unchanged historical ledger, transactional
failure/retry and captured checksums, plus the specific CR/reset/encoding failures
that this review found. Keep genuinely real-PostgreSQL witnesses where database
semantics matter; bootstrap-only coverage and a mock of SQL execution would not
preserve this evidence. Test transport and resource ownership must remain bounded
and independent of a developer's machine-specific psql shim paths.

This is test placement and maintenance for the product cure, not a request for a
new oracle row, acceptance rule or safeguard bypass. The integrated test/code
candidate must be reviewed and run through the existing complete oracle. I did
not implement, stage or test that future integration in this recheck.

CURRENT SCOPED VERDICT: CANDIDATE CORRECTNESS SAFE; INTEGRATION PACKAGE NOT READY
